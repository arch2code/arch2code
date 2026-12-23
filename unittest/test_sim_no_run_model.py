#!/usr/bin/env python3
"""No simulator flow builds the models alone: model tests run on the native build.

Dry runs (make -n) in a private copy of examples/simple_ip, with placeholder
VCS, Xcelium and Questa paths, so they need no simulator install. For each of
USE_VCS=1, USE_XCELIUM=1 and USE_QUESTA=1:
- `all VL_DUT=` (a model-only build) stops with a make error that names the
  switch and says model tests run on the native build;
- `all VL_INST=` (run_model in a VL_DUT build) stops with the same reason;
- vcs_snapshots, xrun_snapshots and questa_snapshots with
  DUT_TOPOLOGIES=simple_ip:verif,model:tandem make no run_model: no sub-make
  with an empty VL_INST, no run_model target, no model snapshot or design,
  and one sub-make per listed topology;
- the native build (no switch, VL_DUT unset) still builds build/run.
"""

import os
import re
import subprocess
import sys

from _make_helpers import shell_make_env, with_scripts
from _tmp_helpers import close_db, remove_tree
from test_file_prefix import copy_simple_ip

BOOST = 'BOOST_LIBS=-lboost_program_options -L/hook/boost'
FLOWS = {
    'USE_VCS=1': (['USE_VCS=1', 'VCS_HOME=/hook/vcs', BOOST], 'vcs_snapshots'),
    'USE_XCELIUM=1': (['USE_XCELIUM=1', 'XCELIUM_TOOLS=/hook/xcelium', 'XRUN_GCC_VERS=hook', BOOST],
                      'xrun_snapshots'),
    'USE_QUESTA=1': (['USE_QUESTA=1', 'QUESTA_HOME=/hook/questa', BOOST], 'questa_snapshots'),
}
REASON = 'model tests run on the native build (make regr, build/run), not under VCS, Xcelium or Questa'
TOPOLOGIES = 'DUT_TOPOLOGIES=simple_ip:verif,model:tandem'
# Names a model-only snapshot would carry in each flow's commands.
MODEL_NAMES = ('run_model', 'xcelium_model.d', 'a2c_opt_model', 'opt_model ')


def env():
    e = shell_make_env()
    e['BOOST_INCLUDE'] = '/hook/boost/include'
    for name in ('USE_GCC', 'USE_VCS', 'USE_XCELIUM', 'USE_QUESTA', 'USE_UVM', 'UVM_COV', 'VL_DUT', 'VL_INST',
                 'LD_BOOST', 'BOOST_LIBS', 'DUT_TOPOLOGIES'):
        e.pop(name, None)
    return e


def dryRun(rundir, *args):
    close_db()
    return subprocess.run(['make', '-C', rundir, '--no-print-directory', '-n', *args],
                          capture_output=True, text=True, timeout=3600, env=env())


def checkFlow(rundir, switch, args, target):
    problems = []
    for label, extra, words in (('VL_DUT=', ['VL_DUT='], 'with VL_DUT= builds the models alone'),
                                ('VL_INST=', ['VL_INST='], 'with no VL_INST builds run_model, the models alone')):
        result = dryRun(rundir, 'all', *args, *extra)
        text = result.stdout + result.stderr
        if result.returncode == 0 or f'{switch} {words}: {REASON}' not in text:
            problems.append(f"{switch} all {label}: expected a make error '{switch} {words}: {REASON}', "
                            f"got exit {result.returncode}:\n{text[-1500:]}")
    result = dryRun(rundir, target, *args, TOPOLOGIES)
    if result.returncode != 0:
        return problems + [f"{switch} {target}: dry run failed:\n{(result.stdout + result.stderr)[-3000:]}"]
    output = with_scripts(result.stdout)
    subs = [line for line in output.splitlines() if re.search(r'make\S* .*VL_INST=', line)]
    empty = [s for s in subs if re.search(r'VL_INST=(\s|$)', s)]
    if empty:
        problems.append(f"{switch} {target}: a sub-make with an empty VL_INST: {empty}")
    for name in MODEL_NAMES:
        if name in output:
            problems.append(f"{switch} {target}: the dry run names {name.strip()}")
    for want in ('VL_INST=simple_ip VL_TYPE=verif VL_TANDEM=0', 'VL_INST=simple_ip VL_TYPE=model VL_TANDEM=1'):
        if not any(want in s for s in subs):
            problems.append(f"{switch} {target}: no sub-make '{want}': {subs}")
    if not problems:
        print(f"{switch}: VL_DUT= and VL_INST= stop the build; {target} makes {len(subs)} topologies and no run_model")
    return problems


def checkNative(rundir):
    result = dryRun(rundir, 'all', BOOST)
    if result.returncode != 0 or not re.search(r'-o \S*/build/run(\s|$)', result.stdout):
        return [f"native all: expected a link of build/run, got exit {result.returncode}:\n"
                f"{(result.stdout + result.stderr)[-1500:]}"]
    print("native: make all links build/run")
    return []


def main():
    work = copy_simple_ip()
    try:
        rundir = os.path.join(work, 'rundir')
        problems = []
        for switch, (args, target) in FLOWS.items():
            problems += checkFlow(rundir, switch, args, target)
        problems += checkNative(rundir)
    finally:
        remove_tree(work)
    if problems:
        for p in problems:
            print(f"FAIL: {p}")
        print("SOME TESTS FAILED")
        return 1
    print("PASS: no simulator flow builds run_model; model-only builds stop with the native-build message")
    print("ALL TESTS PASSED")
    return 0


if __name__ == '__main__':
    sys.exit(main())
