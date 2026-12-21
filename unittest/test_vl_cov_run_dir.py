#!/usr/bin/env python3
"""A VL_COV run writes its coverage file in its own run directory.

With VL_COV, main.cpp writes the Verilated model's coverage when a --vlInst run
ends. It wrote build/coverage.dat relative to the working directory, and
regrLauncher starts every run of a regression in rundir, so parallel runs
overwrote one file. A run now writes coverage.dat in RL_RUN_DIR, the run
directory regrLauncher names in each run's environment, and a second Verilated
binary in the same run directory writes coverage_<pid>.dat beside it.

On a private copy of examples/simple built with VL_DUT=1 VL_COV=1, runs of
`--vlInst simple.u_producer` check that:
  - runs with RL_RUN_DIR set to two directories each write coverage.dat there;
  - a second run in the first directory writes coverage_<pid>.dat and leaves
    coverage.dat as it was;
  - a run without RL_RUN_DIR writes build/coverage.dat, as before.
"""

import glob
import os
import shutil
import subprocess
import sys
import tempfile

from _addrctl_helpers import base_dir, test_dir
from _make_helpers import shell_make_env
from _tmp_helpers import remove_tree

SOURCE = os.path.join(base_dir, 'examples', 'simple')
BUILD_JOBS = '8'
VL_INST = 'simple.u_producer'


def toolchain_env():
    env = shell_make_env()
    required = ('SYSTEMC_INCLUDE', 'SYSTEMC_LIBDIR', 'BOOST_INCLUDE') + (() if env.get('BOOST_LIBS') else ('LD_BOOST',))
    for var in required:
        if not env.get(var):
            raise RuntimeError(f"{var} is not set; the SystemC toolchain variables "
                               f"the arch2code makefiles require must be set to run "
                               f"this suite")
    if shutil.which('verilator') is None:
        raise RuntimeError("verilator is not on PATH; this suite verilates its "
                           "fixture and cannot run without it")
    env.pop('RL_RUN_DIR', None)
    return env


def make(project, directory, target, env, extra=()):
    cmd = ['make', '-C', directory, f'REPO_ROOT={project}', f'A2C_ROOT={base_dir}',
           f'-j{BUILD_JOBS}', *extra, target]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=3600, env=env)
    if result.returncode != 0:
        raise RuntimeError(f"make {target} failed (rc={result.returncode}):\n"
                           f"{result.stdout}\n{result.stderr}")


def run(rundir, env, runDir=None):
    runEnv = dict(env)
    if runDir is not None:
        runEnv['RL_RUN_DIR'] = runDir
    result = subprocess.run([os.path.join(rundir, 'build', 'run'), 'simple', '--vlInst', VL_INST],
                            capture_output=True, text=True, timeout=600, env=runEnv, cwd=rundir)
    if result.returncode != 0:
        raise RuntimeError(f"the run with RL_RUN_DIR={runDir} failed (rc={result.returncode}):\n"
                           f"{result.stdout}\n{result.stderr}")


def names(directory):
    return sorted(os.path.basename(path) for path in glob.glob(os.path.join(directory, 'coverage*.dat')))


def main():
    env = toolchain_env()
    tmp = tempfile.mkdtemp(prefix='vl_cov_run_dir_', dir=test_dir)
    try:
        project = os.path.join(tmp, 'simple')
        shutil.copytree(SOURCE, project,
                        ignore=shutil.ignore_patterns('build', '.gen', '*.db', '*.db-*'))
        rundir = os.path.join(project, 'rundir')
        make(project, project, 'db', env)
        make(project, rundir, 'all', env, ('VL_DUT=1', 'VL_COV=1'))
        first, second = os.path.join(tmp, 'run_0'), os.path.join(tmp, 'run_1')
        for directory in (first, second):
            os.makedirs(directory)
        failures = []

        run(rundir, env, first)
        run(rundir, env, second)
        for directory in (first, second):
            if names(directory) != ['coverage.dat']:
                failures.append(f"{directory}: expected coverage.dat, found {names(directory)}")
        firstCov = os.path.join(first, 'coverage.dat')
        before = open(firstCov, 'rb').read() if os.path.exists(firstCov) else None

        run(rundir, env, first)
        extra = [name for name in names(first) if name != 'coverage.dat']
        if len(extra) != 1 or not extra[0].startswith('coverage_') or extra[0] == 'coverage_.dat':
            failures.append(f"{first}: a second run should add coverage_<pid>.dat, found {names(first)}")
        if before is not None:
            with open(firstCov, 'rb') as f:
                if f.read() != before:
                    failures.append(f"{first}: the second run rewrote coverage.dat")

        buildCov = os.path.join(rundir, 'build', 'coverage.dat')
        if os.path.exists(buildCov):
            failures.append(f"{buildCov} written by a run that had RL_RUN_DIR")
        run(rundir, env)
        if not os.path.exists(buildCov):
            failures.append(f"a run without RL_RUN_DIR did not write {buildCov}")
    finally:
        remove_tree(tmp)
    if failures:
        for failure in failures:
            print(f"FAIL: {failure}")
        print("SOME TESTS FAILED")
        return 1
    print("PASS: each run writes coverage.dat in its RL_RUN_DIR, a second binary in one run "
          "directory adds coverage_<pid>.dat, and a run outside the launcher writes "
          "build/coverage.dat")
    print("ALL TESTS PASSED")
    return 0


if __name__ == '__main__':
    sys.exit(main())
