#!/usr/bin/env python3
"""A run the launcher stops also stops the processes the run started.

The Questa run script (include/make/a2c-questa.mk) runs `{ vsim ...; } | awk`
under /bin/sh. The launcher used to kill only that shell on a timeout, so vsim
went on running and holding its licence. The launcher now runs each command in
a process group of its own and kills the group.

The stand-in run script has the same shape: a shell with a pipeline whose first
command records its pid and sleeps. Two cases, each through regrLauncher.py:
  - the run times out: the sleeping process must be gone afterwards, and the
    run must be reported as failed;
  - the launcher gets SIGINT, as from Ctrl-C at a terminal while the launcher
    runs in the background of its own process group: the sleeping process must
    be gone afterwards.
"""

import json
import os
import signal
import subprocess
import sys
import tempfile
import time

test_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.dirname(test_dir)
LAUNCHER = os.path.join(base_dir, 'regrLauncher.py')

NO_RULES = {'name': 'none', 'description': 'no filters', 'filters': {}, 'modifiers': {}}


def alive(pid):
    """True while pid exists and is not a zombie."""
    try:
        with open(f'/proc/{pid}/stat') as fh:
            return fh.read().rsplit(')', 1)[1].split()[0] != 'Z'
    except FileNotFoundError:
        return False


def wait_for(cond, seconds):
    end = time.time() + seconds
    while time.time() < end:
        if cond():
            return True
        time.sleep(0.1)
    return cond()


def setup(work, timeout):
    with open(os.path.join(work, 'none.json'), 'w') as fh:
        json.dump(NO_RULES, fh)
    pidfile = os.path.join(work, 'sim.pid')
    script = os.path.join(work, 'run.sh')
    with open(script, 'w') as fh:
        # The shape of the Questa run script: the simulator under a pipeline, no exec.
        fh.write(f"{{ sh -c 'echo $$ > {pidfile}; exec sleep 300' 2>&1; echo \"rc=$?\"; }} | cat\n")
    regression = {
        'session': {'name': 'groupKill', 'jobs': 1, 'lrp': 0},
        'build': {'command': 'true', 'timeout': 10},
        'run': {'command': f'sh {script}', 'args': '', 'timeout': timeout,
                'rules': ['none.json'], 'count': 1, 'seed': 0, 'labels': [],
                'test_group': {'sleeper': {}}},
    }
    path = os.path.join(work, 'regr_group_kill.json')
    with open(path, 'w') as fh:
        json.dump(regression, fh)
    return path, pidfile


def sim_pid(pidfile):
    try:
        with open(pidfile) as fh:
            return int(fh.read().strip() or 0) or None
    except FileNotFoundError:
        return None


def check(name, ok, detail, out=''):
    print(f"  {'PASS' if ok else 'FAIL'}: {name} ({detail})")
    if not ok and out:
        print(out)
    return ok


def case_timeout():
    with tempfile.TemporaryDirectory(prefix='a2c_regr_group_kill_') as work:
        regr, pidfile = setup(work, timeout=3)
        run = subprocess.run([sys.executable, LAUNCHER, '--dir', os.path.join(work, 'regr'), regr],
                             capture_output=True, text=True, timeout=120, cwd=work)
        pid = sim_pid(pidfile)
        gone = pid is not None and wait_for(lambda: not alive(pid), 5)
        if pid and not gone:
            os.kill(pid, signal.SIGKILL)
        out = run.stdout + run.stderr
        return check('a timed-out run leaves no process of its own behind', gone and run.returncode != 0,
                     f'launcher exit {run.returncode}, sleeper pid {pid} {"gone" if gone else "STILL RUNNING"}', out)


def case_interrupt():
    with tempfile.TemporaryDirectory(prefix='a2c_regr_group_kill_') as work:
        regr, pidfile = setup(work, timeout=600)
        launcher = subprocess.Popen([sys.executable, LAUNCHER, '--dir', os.path.join(work, 'regr'), regr],
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=work,
                                    start_new_session=True)
        started = wait_for(lambda: sim_pid(pidfile) is not None, 60)
        pid = sim_pid(pidfile)
        # Ctrl-C at a terminal signals the launcher's whole process group.
        os.killpg(launcher.pid, signal.SIGINT)
        try:
            out, _ = launcher.communicate(timeout=60)
        except subprocess.TimeoutExpired:
            os.killpg(launcher.pid, signal.SIGKILL)
            out, _ = launcher.communicate()
        gone = started and wait_for(lambda: not alive(pid), 5)
        if pid and not gone:
            os.kill(pid, signal.SIGKILL)
        return check('an interrupted launcher leaves no run process behind', gone,
                     f'sleeper pid {pid} {"gone" if gone else "STILL RUNNING"}', out)


def main():
    results = [case_timeout(), case_interrupt()]
    failed = results.count(False)
    print('\n  ' + ('ALL TESTS PASSED!' if not failed else f'SOME TESTS FAILED ({failed})'))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
