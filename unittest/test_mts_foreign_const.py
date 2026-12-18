#!/usr/bin/env python3
"""A maxTransferSize that names a constant of a context the block imports
nothing else from.

The channel constructors spell a named maxTransferSize by its name: the
interface's in each port block's Base, a connection's override in the
container. The constant's context was not imported unless the block used a
structure or type of it, so the generated unit did not compile.

`mts-foreign-const`: mtsLinkIf (context mtsLink) sizes its transfers with
MTS_LINK_BYTES and carries a structure of mtsShared. mtsUser (own context) and
mtsSink (context mtsLink) use only that interface; mtsTop connects them with
the override MTS_ALT_BYTES from the constants-only context mtsAlt. The suite
checks the imports, then builds and elaborates the model.
"""

import os
import shutil
import subprocess
import sys
import tempfile

from _addrctl_helpers import base_dir, test_dir
from _tmp_helpers import remove_tree


FIXTURE = os.path.join(test_dir, 'fixtures', 'mts-foreign-const')
BUILD_JOBS = '8'
# (generated unit, constant it spells, context module it must import)
SITES = (
    (os.path.join('base', 'mtsUserBase.cppm'), 'MTS_LINK_BYTES', 'mts_mtsLink'),
    (os.path.join('base', 'mtsSinkBase.cppm'), 'MTS_LINK_BYTES', 'mts_mtsLink'),
    (os.path.join('model', 'mtsTop.cppm'), 'MTS_ALT_BYTES', 'mts_mtsAlt'),
)
INSTANCES = ('tb.mtsTop.uUser', 'tb.mtsTop.uSink')


def toolchain_env():
    env = os.environ.copy()
    required = ('SYSTEMC_INCLUDE', 'SYSTEMC_LIBDIR', 'BOOST_INCLUDE') + (() if env.get('BOOST_LIBS') else ('LD_BOOST',))
    for var in required:
        if not env.get(var):
            raise RuntimeError(f"{var} is not set; the SystemC toolchain variables "
                               f"the arch2code makefiles require must be set to run "
                               f"this suite")
    env['NO_COLOR'] = '1'
    return env


def make(target, project, env, directory=None):
    cmd = ['make', '-C', directory or project, f'REPO_ROOT={project}',
           f'A2C_ROOT={base_dir}', f'-j{BUILD_JOBS}', target]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=3600, env=env)
    return result.returncode, result.stdout + result.stderr


def check_imports(project):
    ok = True
    for unit, constant, module in SITES:
        with open(os.path.join(project, unit)) as f:
            lines = f.read().splitlines()
        spelled = any(constant in line for line in lines if not line.startswith('import '))
        if spelled and f'import {module};' not in lines:
            print(f"FAIL: {unit} spells {constant} but does not import {module}")
            ok = False
    if ok:
        print("PASS: no unit spells a named maxTransferSize without importing the "
              "constant's context")
    return ok


def check_build_and_run(project, env):
    rundir = os.path.join(project, 'rundir')
    returncode, text = make('all', project, env, rundir)
    if returncode != 0:
        print(f"FAIL: the model build failed (rc={returncode}):\n{text}")
        return False
    binary = os.path.join(rundir, 'build', 'run')
    result = subprocess.run([binary, 'mtsTop', '--scTimeLimit', '1'],
                            capture_output=True, text=True, timeout=600, env=env, cwd=rundir)
    output = result.stdout + result.stderr
    missing = [inst for inst in INSTANCES if f"Instance {inst} initialized" not in output]
    if missing:
        print(f"FAIL: the run did not elaborate {missing}:\n{output}")
        return False
    print("PASS: the model builds and elaborates")
    return True


def main():
    env = toolchain_env()
    tmp = tempfile.mkdtemp(prefix='mts_foreign_const_', dir=test_dir)
    try:
        project = os.path.join(tmp, 'mts')
        shutil.copytree(FIXTURE, project,
                        ignore=shutil.ignore_patterns('*.db', '*.db-*', '.gen', 'build'))
        for target in ('clean', 'db', 'newmodule', 'gen'):
            returncode, text = make(target, project, env)
            if returncode != 0:
                print(f"FAIL: make {target} failed (rc={returncode}):\n{text}")
                return 1
        results = [check_imports(project), check_build_and_run(project, env)]
    finally:
        remove_tree(tmp)
    if all(results):
        print("All mts-foreign-const checks passed")
        return 0
    return 1


if __name__ == '__main__':
    sys.exit(main())
