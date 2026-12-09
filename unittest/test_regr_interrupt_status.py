#!/usr/bin/env python3
"""An interrupted run session is reported as interrupted and fails.

regrLauncher catches KeyboardInterrupt around the run pool, stops the pool and
goes on to the report. It used to judge the session only by the runs that had
finished, so an interrupt before any run finished, or after passing runs only,
printed "Run session completed succesfully" and exited 0.

Each case goes through regrLauncher.py with a stand-in run that sleeps until it
is stopped (after a passing run, in one case), and SIGINT once the sleeping run
has started:
  - Ctrl-C at a terminal (SIGINT to the launcher's process group), no run finished;
  - SIGINT to the launcher's main process only, no run finished;
  - Ctrl-C after a run passed.
Each must exit 130 and print "Run session interrupted", with the junit.xml
written. A session that is not interrupted must still pass with exit 0.
"""

import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time

test_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.dirname(test_dir)
LAUNCHER = os.path.join(base_dir, 'regrLauncher.py')

NO_RULES = {'name': 'none', 'description': 'no filters', 'filters': {}, 'modifiers': {}}
ANSI = re.compile(r'\x1b\[[0-9;]*m')


def wait_for(cond, seconds):
    end = time.time() + seconds
    while time.time() < end:
        if cond():
            return True
        time.sleep(0.1)
    return cond()


def setup(work, count, sleeper=True):
    """Run 0 passes at once when count is 2; the last run sleeps (or passes, without sleeper)."""
    with open(os.path.join(work, 'none.json'), 'w') as fh:
        json.dump(NO_RULES, fh)
    pidfile = os.path.join(work, 'sim.pid')
    with open(os.path.join(work, 'run.sh'), 'w') as fh:
        fh.write(f'case "$RL_RUN_DIR" in */run_{count - 1}) ;; *) exit 0 ;; esac\n'
                 + ('' if sleeper else 'exit 0\n')
                 + f'echo $$ > {pidfile}; exec sleep 300\n')
    regression = {
        'session': {'name': 'interrupt', 'jobs': 1, 'lrp': 0},
        'build': {'command': 'true', 'timeout': 10},
        'run': {'command': f'sh {work}/run.sh', 'args': '', 'timeout': 600, 'rules': ['none.json'],
                'count': count, 'seed': 0, 'labels': [], 'test_group': {'t': {}}},
    }
    path = os.path.join(work, 'regr.json')
    with open(path, 'w') as fh:
        json.dump(regression, fh)
    return path, pidfile


def launch(work, regr):
    def preexec():
        # A terminal job's dispositions, set explicitly: a batch job can inherit SIGINT ignored.
        signal.signal(signal.SIGINT, signal.SIG_DFL)
    return subprocess.Popen([sys.executable, LAUNCHER, '--dir', os.path.join(work, 'regr'), regr],
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=work,
                            start_new_session=True, preexec_fn=preexec)


def finish(launcher):
    try:
        out, _ = launcher.communicate(timeout=120)
    except subprocess.TimeoutExpired:
        os.killpg(launcher.pid, signal.SIGKILL)
        out, _ = launcher.communicate()
        out += '\n[launcher still running after 120 s: killed]'
    return launcher.returncode, ANSI.sub('', out)


def junit_written(work):
    return any('junit.xml' in files for _, _, files in os.walk(os.path.join(work, 'regr')))


def check(name, ok, detail, out=''):
    print(f"  {'PASS' if ok else 'FAIL'}: {name} ({detail})")
    if not ok and out:
        print(out)
    return ok


def summary(out):
    return next((l for l in out.splitlines() if l.startswith('Run session')), 'no "Run session" line')


def case_interrupted(name, count, send):
    with tempfile.TemporaryDirectory(prefix='a2c_regr_interrupt_') as work:
        regr, pidfile = setup(work, count)
        launcher = launch(work, regr)
        started = wait_for(lambda: os.path.exists(pidfile), 60)
        time.sleep(0.5)
        send(launcher.pid)
        rc, out = finish(launcher)
        try:
            os.kill(int(open(pidfile).read()), signal.SIGKILL)
        except (FileNotFoundError, ValueError, ProcessLookupError):
            pass
        ok = started and rc == 130 and 'Run session interrupted' in out and junit_written(work)
        return check(name, ok, f'exit {rc}: {summary(out)}', out)


def case_not_interrupted():
    with tempfile.TemporaryDirectory(prefix='a2c_regr_interrupt_') as work:
        regr, _ = setup(work, 2, sleeper=False)
        rc, out = finish(launch(work, regr))
        ok = rc == 0 and 'Run session completed succesfully' in out
        return check('a session that is not interrupted passes', ok, f'exit {rc}: {summary(out)}', out)


def main():
    results = [
        case_interrupted('Ctrl-C before any run finished', 1, lambda p: os.killpg(p, signal.SIGINT)),
        case_interrupted('SIGINT to the launcher alone before any run finished', 1, lambda p: os.kill(p, signal.SIGINT)),
        case_interrupted('Ctrl-C after a run passed', 2, lambda p: os.killpg(p, signal.SIGINT)),
        case_not_interrupted(),
    ]
    failed = results.count(False)
    print('\n  ' + ('ALL TESTS PASSED!' if not failed else f'SOME TESTS FAILED ({failed})'))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
