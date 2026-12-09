#!/usr/bin/env python3
"""regrLauncher stops the processes a build or run started, however it stops.

regrLauncher runs each build and run command in a process group (and session)
of its own and passes a timeout or a signal on to that group: SIGINT for an
interrupt (Ctrl-C), SIGTERM for a timeout, SIGTERM or SIGHUP; whatever is left
after a short grace gets SIGKILL. The Questa run script
(include/make/a2c-questa.mk) runs `{ vsim ...; } | awk` under /bin/sh, so
stopping only the shell would leave vsim running and holding its licence.

The stand-in run script has that shape: a shell with a pipeline whose first
command records its pid and sleeps. The stand-in build is make writing its
target, then sleeping. Each case goes through regrLauncher.py:
  - timeout: a run times out; the sleeper must be gone and the run failed;
  - interrupt: Ctrl-C at a terminal (SIGINT to the launcher's process group);
  - interrupt-launcher: SIGINT to the launcher's main process only, which then
    stops its workers with Pool.terminate() (SIGTERM);
  - hangup: the terminal hangs up (SIGHUP to the launcher's process group);
  - hangup-nohup: the same with SIGHUP ignored, as under nohup: the run must
    go on;
  - build-interrupt and build-timeout: make must get the signal and delete the
    target it was writing, so that a later make does not take a truncated file
    as up to date.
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
LAUNCHER_LIMIT_S = 120


def alive(pid):
    """True while pid exists and is not a zombie. Without /proc a zombie counts as alive."""
    if os.path.isdir('/proc/self'):
        try:
            with open(f'/proc/{pid}/stat') as fh:
                return fh.read().rsplit(')', 1)[1].split()[0] != 'Z'
        except FileNotFoundError:
            return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        pass
    return True


def wait_for(cond, seconds):
    end = time.time() + seconds
    while time.time() < end:
        if cond():
            return True
        time.sleep(0.1)
    return cond()


def setup(work, run_timeout=600, build_timeout=600):
    with open(os.path.join(work, 'none.json'), 'w') as fh:
        json.dump(NO_RULES, fh)
    pidfile = os.path.join(work, 'sim.pid')
    script = os.path.join(work, 'run.sh')
    with open(script, 'w') as fh:
        # The shape of the Questa run script: the simulator under a pipeline, no exec.
        fh.write(f"{{ sh -c 'echo $$ > {pidfile}; exec sleep 300' 2>&1; echo \"rc=$?\"; }} | cat\n")
    with open(os.path.join(work, 'build.mk'), 'w') as fh:
        # A recipe that has written part of its target when it is stopped.
        fh.write(f"target:\n\techo partial > $@; echo $$$$ > {pidfile}; exec sleep 300\n")
    regression = {
        'session': {'name': 'groupKill', 'jobs': 1, 'lrp': 0},
        'build': {'command': f'make -C {work} -f build.mk target', 'timeout': build_timeout},
        'run': {'command': f'sh {script}', 'args': '', 'timeout': run_timeout,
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
    except (FileNotFoundError, ValueError):
        return None


def launch(work, regr, build=False, ignore_hup=False):
    args = [sys.executable, LAUNCHER, '--dir', os.path.join(work, 'regr')] + (['--build'] if build else []) + [regr]
    def preexec():
        # The dispositions of a terminal job, set explicitly: a test run in the background of a non-interactive
        # shell or under nohup (a batch job) would otherwise pass SIGINT or SIGHUP on to the launcher ignored.
        signal.signal(signal.SIGINT, signal.SIG_DFL)
        signal.signal(signal.SIGHUP, signal.SIG_IGN if ignore_hup else signal.SIG_DFL)
    # A session of its own, as a terminal job: its process group gets the terminal's signals.
    return subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=work,
                            start_new_session=True, preexec_fn=preexec)


def finish(launcher):
    """The launcher's exit code and output; a launcher still running after LAUNCHER_LIMIT_S is killed."""
    try:
        out, _ = launcher.communicate(timeout=LAUNCHER_LIMIT_S)
    except subprocess.TimeoutExpired:
        os.killpg(launcher.pid, signal.SIGKILL)
        out, _ = launcher.communicate()
        out += f'\n[launcher still running after {LAUNCHER_LIMIT_S} s: killed]'
    return launcher.returncode, out


def reap(pid):
    """True if pid is gone within 5 s; otherwise kills it and returns False."""
    gone = pid is not None and wait_for(lambda: not alive(pid), 5)
    if pid and not gone:
        os.kill(pid, signal.SIGKILL)
    return gone


def check(name, ok, detail, out=''):
    print(f"  {'PASS' if ok else 'FAIL'}: {name} ({detail})")
    if not ok and out:
        print(out)
    return ok


def state(pid, gone):
    return f'sleeper pid {pid} {"gone" if gone else "STILL RUNNING"}'


def case_timeout():
    with tempfile.TemporaryDirectory(prefix='a2c_regr_group_kill_') as work:
        regr, pidfile = setup(work, run_timeout=3)
        rc, out = finish(launch(work, regr))
        pid = sim_pid(pidfile)
        gone = reap(pid)
        return check('timeout: a timed-out run leaves no process behind', gone and rc != 0,
                     f'launcher exit {rc}, {state(pid, gone)}', out)


def run_signalled(name, send, ignore_hup=False):
    """Start a run, signal the launcher once the sleeper runs, and check that the sleeper is gone."""
    with tempfile.TemporaryDirectory(prefix='a2c_regr_group_kill_') as work:
        regr, pidfile = setup(work)
        launcher = launch(work, regr, ignore_hup=ignore_hup)
        started = wait_for(lambda: sim_pid(pidfile) is not None, 60)
        pid = sim_pid(pidfile)
        send(launcher.pid)
        rc, out = finish(launcher)
        gone = started and reap(pid)
        return check(name, gone, state(pid, gone), out)


def case_hangup_nohup():
    with tempfile.TemporaryDirectory(prefix='a2c_regr_group_kill_') as work:
        regr, pidfile = setup(work)
        launcher = launch(work, regr, ignore_hup=True)
        started = wait_for(lambda: sim_pid(pidfile) is not None, 60)
        pid = sim_pid(pidfile)
        os.killpg(launcher.pid, signal.SIGHUP)
        time.sleep(2)
        going_on = started and alive(pid) and launcher.poll() is None
        os.killpg(launcher.pid, signal.SIGINT)
        rc, out = finish(launcher)
        gone = reap(pid)
        return check('hangup-nohup: with SIGHUP ignored the run goes on', going_on and gone,
                     f'after SIGHUP the run {"went on" if going_on else "STOPPED"}; '
                     f'after SIGINT {state(pid, gone)}', out)


def build_signalled(name, send=None, build_timeout=600):
    """Stop a build while make writes its target; make must delete the target."""
    with tempfile.TemporaryDirectory(prefix='a2c_regr_group_kill_') as work:
        regr, pidfile = setup(work, build_timeout=build_timeout)
        launcher = launch(work, regr, build=True)
        started = wait_for(lambda: sim_pid(pidfile) is not None, 60)
        pid = sim_pid(pidfile)
        if send:
            send(launcher.pid)
        rc, out = finish(launcher)
        gone = started and reap(pid)
        kept = os.path.exists(os.path.join(work, 'target'))
        return check(name, gone and not kept and rc != 0,
                     f'launcher exit {rc}, {state(pid, gone)}, target {"KEPT" if kept else "deleted"}', out)


def main():
    results = [
        case_timeout(),
        run_signalled('interrupt: Ctrl-C at the terminal leaves no run process behind',
                      lambda p: os.killpg(p, signal.SIGINT)),
        run_signalled('interrupt-launcher: SIGINT to the launcher alone (Pool.terminate) leaves no run process behind',
                      lambda p: os.kill(p, signal.SIGINT)),
        run_signalled('hangup: a terminal hangup leaves no run process behind',
                      lambda p: os.killpg(p, signal.SIGHUP)),
        case_hangup_nohup(),
        build_signalled('build-interrupt: Ctrl-C during the build makes make delete its target',
                        send=lambda p: os.killpg(p, signal.SIGINT)),
        build_signalled('build-timeout: a timed-out build makes make delete its target', build_timeout=3),
    ]
    failed = results.count(False)
    print('\n  ' + ('ALL TESTS PASSED!' if not failed else f'SOME TESTS FAILED ({failed})'))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
