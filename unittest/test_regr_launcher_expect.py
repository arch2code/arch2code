#!/usr/bin/env python3
"""expect_exit and expect_lines decide a run's verdict.

A misuse control run passes only when the check it provokes fires. A test
sets expect_exit to "nonzero" when the check ends the simulation, and lists
expect_lines when the check logs a line, each with the exact number of lines
its regex must match. A rule failure raised on a line that an expect_lines
regex matches does not fail the run. Every other rule failure still does, and
a timeout always fails.

One regression holds every case. Each test sets its own shell command, and
the check reads each run's verdict and failure message from junit.xml.
A second regression with a bad expect_exit must stop the launcher.
"""

import glob
import json
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

test_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.dirname(test_dir)
LAUNCHER = os.path.join(base_dir, 'regrLauncher.py')

RULES = {'name': 'expectRules', 'description': 'Error: lines fail the run', 'modifiers': {},
         'filters': {'error_line': {'re': '^Error: (?P<msg>.*)', 'msg': '\\g<msg>', 'file': None, 'sev': 'error'}}}

LOWERED = [{'regex': 'HDL lowered ready', 'count': 1}]
DROPPED = [{'regex': 'HDL dropped or changed a request', 'count': 1}]


def sh(script):
    return f"sh -c '{script}'"


# test path -> (test attributes, expected verdict, text the failure message must hold)
CASES = {
    '/cases/nonzeroPass': (
        {'command': sh('echo Error: HDL lowered ready; exit 1'), 'expect_exit': 'nonzero', 'expect_lines': LOWERED},
        True, None),
    '/cases/zeroExitFails': (
        {'command': sh('echo Error: HDL lowered ready; exit 0'), 'expect_exit': 'nonzero', 'expect_lines': LOWERED},
        False, 'expected a non-zero exit, observed exit 0'),
    '/cases/countPass': (
        {'command': sh('echo HDL dropped or changed a request'), 'expect_lines': DROPPED},
        True, None),
    '/cases/countMiss': (
        {'command': sh('echo HDL dropped or changed a request; echo HDL dropped or changed a request'),
         'expect_lines': DROPPED},
        False, "expected 1 line(s) matching 'HDL dropped or changed a request', observed 2"),
    '/cases/countMissNone': (
        {'command': sh('echo nothing'), 'expect_lines': DROPPED},
        False, "expected 1 line(s) matching 'HDL dropped or changed a request', observed 0"),
    '/cases/countZeroAbsent': (
        {'command': sh('echo nothing'), 'expect_lines': [{'regex': 'HDL lowered ready', 'count': 0}]},
        True, None),
    '/cases/countZeroPresent': (
        {'command': sh('echo HDL lowered ready'), 'expect_lines': [{'regex': 'HDL lowered ready', 'count': 0}]},
        False, "expected 0 line(s) matching 'HDL lowered ready', observed 1"),
    '/cases/unrelatedError': (
        {'command': sh('echo Error: HDL lowered ready; echo Error: something else; exit 1'),
         'expect_exit': 'nonzero', 'expect_lines': LOWERED},
        False, '[error_line] something else'),
    '/cases/unexpectedNonzero': (
        {'command': sh('echo HDL dropped or changed a request; exit 1'), 'expect_lines': DROPPED},
        False, 'Test execution error'),
    '/cases/timedOut': (
        {'command': sh('echo Error: HDL lowered ready; sleep 5'), 'timeout': 1,
         'expect_exit': 'nonzero', 'expect_lines': LOWERED},
        False, 'Test execution error'),
    '/inherit/nested/inherited': (
        {'command': sh('echo Error: HDL lowered ready; echo HDL dropped or changed a request; exit 1')},
        True, None),
    '/inherit/nested/appended': (
        {'command': sh('echo Error: HDL lowered ready; echo HDL dropped or changed a request; exit 1'),
         'expect_lines+': [{'regex': 'HDL dropped', 'count': 2}]},
        False, "expected 2 line(s) matching 'HDL dropped', observed 1"),
    '/inherit/nested/overridden': (
        {'command': sh('echo Error: HDL lowered ready; echo HDL dropped or changed a request; exit 1'),
         'expect_exit': 0},
        False, 'Test execution error'),
}

# The inherit section sets both attributes, so its tests inherit them, append
# with expect_lines+, or override expect_exit.
INHERIT = {'expect_exit': 'nonzero', 'expect_lines': LOWERED + DROPPED}


def regression(name, run):
    return {'session': {'name': name, 'jobs': 8, 'lrp': 0},
            'build': {'command': 'true', 'timeout': 10},
            'run': {'command': 'true', 'args': '', 'timeout': 10, 'rules': ['rules.json'],
                    'count': 1, 'seed': 0, 'labels': [], **run}}


def launch(work, name, regr):
    path = os.path.join(work, f'{name}.json')
    with open(path, 'w') as fh:
        json.dump(regr, fh)
    return subprocess.run([sys.executable, LAUNCHER, '--dir', os.path.join(work, 'regr', name), path],
                          capture_output=True, text=True, timeout=120, cwd=work)


def build_run_tree():
    run = {'cases': {'test_group': {}}, 'inherit': {**INHERIT, 'nested': {'test_group': {}}}}
    for path, (attrs, _, _) in CASES.items():
        group, test = os.path.split(path)
        node = run
        for part in group.strip('/').split('/'):
            node = node[part]
        node['test_group'][test] = attrs
    return run


def junit_verdicts(work, name):
    (junit,) = glob.glob(os.path.join(work, 'regr', name, '*', 'test-reports', 'junit.xml'))
    verdicts = {}
    for tc in ET.parse(junit).getroot().iter('testcase'):
        bad = tc.find('failure')
        if bad is None:
            bad = tc.find('error')
        verdicts[tc.get('classname')] = None if bad is None else bad.get('message') + ' ' + (bad.text or '')
    return verdicts


def main():
    failed = 0
    with tempfile.TemporaryDirectory(prefix='a2c_regr_expect_') as work:
        with open(os.path.join(work, 'rules.json'), 'w') as fh:
            json.dump(RULES, fh)

        run = launch(work, 'expect', regression('expect', build_run_tree()))
        verdicts = junit_verdicts(work, 'expect')
        for path, (_, passes, text) in CASES.items():
            got = verdicts[path]
            ok = got is None if passes else (got is not None and text in got)
            failed += not ok
            print(f"  {'PASS' if ok else 'FAIL'}: {path} {'passes' if passes else 'fails'}"
                  f"{'' if passes else f' with {text!r}'} (junit: {got!r})")
        ok = run.returncode == 1
        failed += not ok
        print(f"  {'PASS' if ok else 'FAIL'}: the session with failing cases exits 1 (exit {run.returncode})")
        if failed:
            print(run.stdout + run.stderr)

        bad = launch(work, 'badExpect', regression('badExpect', {
            'test_group': {'badExit': {'command': 'true', 'expect_exit': 1}}}))
        ok = bad.returncode == 1 and 'expect_exit is 1, must be 0 or "nonzero"' in bad.stdout \
            and not glob.glob(os.path.join(work, 'regr', 'badExpect', '*'))
        failed += not ok
        print(f"  {'PASS' if ok else 'FAIL'}: expect_exit 1 stops the launcher before the session starts "
              f"(exit {bad.returncode})")
        if not ok:
            print(bad.stdout + bad.stderr)

    if failed:
        print(f"\n  SOME TESTS FAILED ({failed})")
        return 1
    print("\n  ALL TESTS PASSED!")
    return 0


if __name__ == '__main__':
    sys.exit(main())
