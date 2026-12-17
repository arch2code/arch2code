import multiprocessing
import argparse
import pathlib
import json
import os
import pwd
import datetime
import re

from .queue import rlJobQueuer
from .runner import sessionBuildExecutor, sessionRunExecutor
from .report import JUnitXMLReport
from .utils import cstr, RED, GREEN, MAGENTA
from .utils import convert_value

def propagate_attributes(dictionary):
    attributes = dict(filter(lambda item: not isinstance(item[1], dict), dictionary.items()))
    subhier = dict(filter(lambda item: isinstance(item[1], dict), dictionary.items()))
    for key, value in subhier.items():
        value = merge_parent_attributes(value, attributes)
        dictionary[key] = propagate_attributes(value)
    return dictionary

def append_attribute(base, value):
    if isinstance(base, list) and isinstance(value, list):
        return base + value
    if isinstance(base, str) and isinstance(value, list):
        return base + ' ' + ' '.join(value)
    return str(base) + ' ' + str(value)

def merge_parent_attributes(dictionary, attributes):
    for key_ in list(dictionary):
        key = key_[:-1] if key_[-1] == '+' else key_
        if key != key_ and key in attributes:
            dictionary[key] = append_attribute(attributes[key], dictionary.pop(key_))
    return { **attributes, **dictionary }

def resolve_rules_paths(dictionary, regr_dir):
    for key, value in dictionary.items():
        if key == 'rules':
            dictionary[key] = [os.path.join(regr_dir, rules) for rules in value]
        elif isinstance(value, dict):
            resolve_rules_paths(value, regr_dir)

def merge_append_attributes(dictionary):
    # The build container has no parent, so <attr>+ appends to the sibling
    # <attr> of the same container; a list value is joined with spaces so a
    # long command can be written one entry per line.
    for key_ in list(dictionary):
        if key_[-1] == '+':
            key = key_[:-1]
            dictionary[key] = append_attribute(dictionary[key], dictionary.pop(key_))

def queue_run_commands(level, dictionary, test_commands):
    for key, value in dictionary.items():
        if isinstance(value, dict) and key != 'test_group':
            next_level = level + key + '/'
            queue_run_commands(next_level, value, test_commands)
        elif key == 'test_group':
            test_commands += [(level, k, v['command']+' '+v['args'], v['timeout'], v['rules']) for k,v in value.items() if isinstance(v, dict)]

# expect_exit and expect_lines come from the regression file, so a bad value
# stops the launcher before the build.
def check_expect_attributes(level, dictionary):
    for key, value in dictionary.items():
        if key == 'test_group':
            for test, attrs in filter(lambda item: isinstance(item[1], dict), value.items()):
                if attrs['expect_exit'] not in (0, 'nonzero'):
                    print(cstr(f"Error : {level}{test} expect_exit is {attrs['expect_exit']!r}, must be 0 or \"nonzero\"", RED))
                    exit(1)
                for item in attrs['expect_lines']:
                    if set(item) != {'regex', 'count'} or not isinstance(item['count'], int) or item['count'] < 0:
                        print(cstr(f"Error : {level}{test} expect_lines entry {item!r} needs exactly \"regex\" and a \"count\" of 0 or more", RED))
                        exit(1)
                    re.compile(item['regex'])
        elif isinstance(value, dict):
            check_expect_attributes(level + key + '/', value)

def get_username():
    return pwd.getpwuid(os.getuid()).pw_name

def setup_session(session_db, args):

    session_db['session']['start_date'] = datetime.datetime.now()
    session_db['session']['uid'] = '.'.join([session_db['session']['name'], str(get_username()),
                                             session_db['session']['start_date'].strftime("%Y-%d-%m-%H%M%S"), str(os.getpid())])
    session_db['session']['dir'] = args.dir.joinpath(session_db['session']['uid'])

    session_db['session']['dir'].mkdir(parents=True)

    session_db['session']['junit_xml'] = session_db['session']['dir'].joinpath('test-reports/junit.xml')

    session_db['session']['junit_xml'].parent.mkdir(parents=True)

    # Set defaults if not specified in session file
    session_db['session'].setdefault('jobs', 1)
    session_db['session'].setdefault('scheduler', 'rr')

    # Labels extract from cmd lines
    label_set = set(args.labels.split(',') if args.labels else [])

    session_db['session']['filters'] = dict()
    session_db['session']['filters']['group'] = args.group
    session_db['session']['filters']['labels'] = {
        'pos' : [item for item in label_set if not item.startswith('~')],
        'neg' : [item[1:] for item in label_set if item.startswith('~') and item[1:]]
    }

    session_db['session']['stats'] = {
        'prefilter' : { 'num_tests': None, 'num_runs': None},
        'postfilter' : { 'num_tests': None, 'num_runs': None },
        'postrun' : { 'exec': None, 'pass': None, 'fail': None, 'skip': None }
    }

def fmt_postrun_stats(session_db):
    return 'runs: {exec}, passed: {pass}, failed: {fail}, skipped: {skip}'.format_map(session_db['session']['stats']['postrun'])

def session_attr_args(args, session_db):
    for sect, key, is_append, value  in args.attr:
        if not sect in session_db or not key in session_db[sect]:
            print(cstr(f"Warning : illegal attribute {sect}.{key} is ignored", MAGENTA))
            continue
        attr = session_db[sect][key]
        attr_ = list(map(lambda x: convert_value(x), value.split(',')))
        # rules is always a list of files, even with one entry
        if len(attr_) == 1 and key != 'rules':
            attr_ = attr_[0]
        if is_append and isinstance(attr_, (int, str, list)):
            if isinstance(attr, int):
                attr = attr + attr_
            elif isinstance(attr, str):
                attr = str(attr) + ' ' + str(attr_)
            elif isinstance(attr, list):
                attr = attr + attr_
            else:
                print(cstr(f"Warning : illegal append on {sect}.{key} attribute is ignored", MAGENTA))
        else:
            attr = attr_

        session_db[sect][key] = attr

def main():

    #Arguments Parser
    def parse_args():

        # 'attr' handling action class
        class attrAction(argparse.Action):

            def __call__(self, parser, namespace, values, option_string=None):

                # attributes are expected to be of the form <section>.<attr>[+]=<value>
                m = re.fullmatch(r"(\w+)\.(\w+)(\+?)=(.*)", values[0])
                if not m:
                    print(cstr('Warning : malformed attribute {}'.format(values[0]), MAGENTA))
                    return
                else:
                    sect, key, is_append, value = m.group(1), m.group(2), m.group(3) == '+', m.group(4)
                    getattr(namespace, self.dest).append((sect, key, is_append, value))

        parser = argparse.ArgumentParser(
            description='submit regression jobs in batch, log failure analysis and status reporting'
        )
        parser.add_argument('--dir', help='session output directory', type=pathlib.Path, required=False, default='regr/')
        parser.add_argument('--build', help='execute session build', action='store_true')
        parser.add_argument('-j', '--jobs', help='concurrent run jobs', nargs='?', const=0, type=int, default=None)
        parser.add_argument('--count', help='overidde default run count', type=int, required=False, default=None)
        parser.add_argument('--labels', type=str, help='Labels to include or exclude tests from regression', required=False, default='')
        parser.add_argument('--seq', help='sequential run scheduler', action='store_true')
        parser.add_argument('--attr', help='overwrite session attribute', nargs='+', action=attrAction, required=False, default=[])
        parser.add_argument('file', help="regression file", type=argparse.FileType('rt'))
        parser.add_argument('group', type=str, nargs='?', default='', help='Optional hierarchical group')

        if __name__ == "__main__":
            parser.prog = 'regrLauncher.py'

        return parser.parse_args()

    args = parse_args()

    #---------------------------------------------------
    # Setup
    #---------------------------------------------------

    # Session db from json file
    with args.file as file:
        session_db = json.load(file)

    # Resolve build.command+ before the command line overrides: --attr
    # build.command+=... appends after it and --attr build.command=... replaces
    # the resolved command. --attr splits its value on commas, so a comma-
    # separated topology entry must be given one configuration per --attr.
    merge_append_attributes(session_db['build'])

    # Number of concurrent jobs from command line
    if args.jobs is not None:
        session_db['session']['jobs'] = args.jobs if args.jobs > 0 else None

    # Job queuing scheduler behavior
    if args.seq:
        session_db['session']['scheduler'] = 'seq'

    # Override default count from command line
    if args.count is not None:
        session_db['run']['count'] = args.count if args.count > 0 else None

    # Set count to default if not defined in the session file
    session_db['run'].setdefault('count', 1)

    # Set seed to default if not defined in the session file
    session_db['run'].setdefault('seed', None)

    # A run passes on exit 0 and expects no particular log lines unless a test
    # sets expect_exit or expect_lines
    session_db['run'].setdefault('expect_exit', 0)
    session_db['run'].setdefault('expect_lines', [])

    # Override session attribues from the command line
    session_attr_args(args, session_db)

    # Propagate session attributes top-down
    session_db = propagate_attributes(session_db)

    check_expect_attributes('/', session_db['run'])

    # Relative rules files are named relative to the regression file
    resolve_rules_paths(session_db['run'], os.path.dirname(os.path.abspath(args.file.name)))

    # Prepare execution based on parameters from session attributes
    setup_session(session_db, args)

    # Initialize the job queueing mechanism for execution stage
    job_queuer = rlJobQueuer(session_db)

    # Run execution queue should not be empty
    if not session_db['session']['stats']['postfilter']['num_runs']:
        print(cstr('Run session execution queue is empty', RED))
        exit(1)

    #---------------------------------------------------
    # Build
    #---------------------------------------------------

    if args.build:
        print(f"Execute build session in {session_db['session']['dir']}")
        bx = sessionBuildExecutor(session_db)
        try:
            bx()
            bx.close_exec()
            print(cstr("Build session done [{}]".format(bx.get_exec_time('seconds')), GREEN))
        except Exception as e:
            bx.close_exec()
            print(e)
            print(cstr("Build session failed [{}]".format(bx.get_exec_time('seconds')), RED))
            exit(1)

    #---------------------------------------------------
    # Run
    #---------------------------------------------------

    print(f"Execute run session in {session_db['session']['dir']}")

    rx = sessionRunExecutor(session_db)
    interrupted = False

    with multiprocessing.get_context("spawn").Pool(session_db['session']['jobs']) as p:
        try:
            rx.tests_status += p.imap_unordered(rx, job_queuer.run_command_gen())
        except KeyboardInterrupt:
            interrupted = True
            p.close()
            p.terminate()
            p.join()

    rx.close_exec()
    exec_time = rx.get_exec_time('seconds')

    #---------------------------------------------------
    # Report
    #---------------------------------------------------

    # Generate junit.xml
    with session_db['session']['junit_xml'].open('w') as fp:
        rpt = JUnitXMLReport(session_db, rx.tests_status)
        rpt.write_junit_xml(fp)

    # Session run summary
    run_status_s = fmt_postrun_stats(session_db)

    # Exit Status: an interrupted session fails whatever the runs that finished did (128 + SIGINT, as a shell reports)
    if interrupted:
        print(cstr(f'Run session interrupted ({run_status_s}) [{exec_time}]', RED))
        exit(130)
    if not rx.check_status():
        print(cstr(f'Run session completed with failures ({run_status_s}) [{exec_time}]', RED))
        exit(1)
    else:
        print(cstr(f'Run session completed succesfully ({run_status_s}) [{exec_time}]', GREEN))

if __name__ == "__main__":
    main()
