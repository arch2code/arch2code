#!/usr/bin/env python3
"""A step that times out leaves no process behind.

A build or run step starts its own children, such as make starting a
simulator. When the step reaches its timeout the launcher must end every
process the step started, not only the one it ran. Otherwise a hung simulator
outlives the session and holds its host and licence.

Each case runs a step that starts a background sleep and records its pid,
then waits past the step's timeout. The check reads the pid and asserts that
the process is gone once the launcher returns.
"""

import json
import os
import subprocess
import sys
import tempfile
import time

test_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.dirname(test_dir)
LAUNCHER = os.path.join(base_dir, 'regrLauncher.py')

RULES = {'name': 'timeoutRules', 'description': 'no filters', 'modifiers': {}, 'filters': {}}


def step(pidfile):
    """A step that starts a grandchild sleep, records its pid, and hangs."""
    return f"sh -c 'sleep 300 & echo $! > {pidfile}; sleep 300'"


def regression(name, build, run_command):
    return {'session': {'name': name, 'jobs': 1, 'lrp': 0},
            'build': {'command': build, 'timeout': 2},
            'run': {'command': run_command, 'args': '', 'timeout': 2, 'rules': ['rules.json'],
                    'count': 1, 'seed': 0, 'labels': [], 'test_group': {'hang': {}}}}


def launch(work, name, regr, build):
    path = os.path.join(work, f'{name}.json')
    with open(path, 'w') as fh:
        json.dump(regr, fh)
    args = [sys.executable, LAUNCHER, '--dir', os.path.join(work, 'regr', name)]
    if build:
        args.append('--build')
    return subprocess.run(args + [path], capture_output=True, text=True, timeout=120, cwd=work)


def alive(pid):
    """True while pid runs. A killed orphan stays a zombie when PID 1 does not reap it, as in a CI job
    container, so a zombie counts as gone."""
    try:
        with open(f'/proc/{pid}/stat') as fh:
            state = fh.read().rsplit(')', 1)[1].split()[0]
    except FileNotFoundError:
        return False
    return state != 'Z'


def check(work, name, build):
    pidfile = os.path.join(work, f'{name}.pid')
    regr = regression(name, step(pidfile) if build else 'true', 'true' if build else step(pidfile))
    run = launch(work, name, regr, build)
    with open(pidfile) as fh:
        pid = int(fh.read())
    # The kill is asynchronous; give the kernel a moment to reap.
    for _ in range(20):
        if not alive(pid):
            break
        time.sleep(0.1)
    ok = not alive(pid)
    if not ok:
        os.kill(pid, 9)
        print(run.stdout + run.stderr)
    print(f"  {'PASS' if ok else 'FAIL'}: a {'build' if build else 'run'} step that times out leaves no "
          f"grandchild (pid {pid} {'gone' if ok else 'still running'})")
    return ok


def main():
    failed = 0
    with tempfile.TemporaryDirectory(prefix='a2c_regr_timeout_') as work:
        with open(os.path.join(work, 'rules.json'), 'w') as fh:
            json.dump(RULES, fh)
        failed += not check(work, 'buildHang', build=True)
        failed += not check(work, 'runHang', build=False)
    if failed:
        print(f"\n  SOME TESTS FAILED ({failed})")
        return 1
    print("\n  ALL TESTS PASSED!")
    return 0


if __name__ == '__main__':
    sys.exit(main())
