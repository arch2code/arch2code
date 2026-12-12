#!/usr/bin/env python3
"""A project reusing another project's child through one of its two assemblers.

In `registrar-reuse`, project `rtd` assembles the Verilated leaf rtdLeaf (no
params, so it gets only a VlRegistrar) in rtdContA in node a/ and in rtdContB in
node b/. Project `use` lists rtdProject.yaml in its projectFiles and reaches only
rtdContB. Its build compiles the registrar beside rtdContB, so the owning
project must keep a registrar in every assembler directory, whichever of its
assemblers another build reaches (#230). The suite checks that:
  - `rtd` keeps rtdLeafVlRegistrar.cpp in a/registrar and in b/registrar;
  - `use`'s manifest names b/registrar's copy;
  - `use`'s model build elaborates the leaf under rtdContB;
  - `use`'s Verilated build swaps that leaf for its HDL with no unregistered
    block type.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile

from _addrctl_helpers import base_dir, test_dir
from _tmp_helpers import remove_tree


FIXTURE = os.path.join(test_dir, 'fixtures', 'registrar-reuse')
BUILD_JOBS = '8'
VL_REGISTRAR = 'rtdLeafVlRegistrar.cpp'
LEAF = 'tb.useTop.uContB.uLeafB'


def toolchain_env():
    env = os.environ.copy()
    required = ('SYSTEMC_INCLUDE', 'SYSTEMC_LIBDIR', 'BOOST_INCLUDE') + (() if env.get('BOOST_LIBS') else ('LD_BOOST',))
    for var in required:
        if not env.get(var):
            raise RuntimeError(f"{var} is not set; the SystemC toolchain variables "
                               f"the arch2code makefiles require must be set to run "
                               f"this suite")
    if shutil.which('verilator') is None:
        raise RuntimeError("verilator is not on PATH; this suite verilates its "
                           "fixture and cannot run without it")
    env['NO_COLOR'] = '1'
    return env


def make(work, target, env, subdir, extra=()):
    cmd = ['make', '-C', os.path.join(work, subdir), f'A2C_ROOT={base_dir}',
           f'FIXTURE_ROOT={work}', f'-j{BUILD_JOBS}', *extra, target]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=3600, env=env)
    return result.returncode, result.stdout + result.stderr


def require(work, target, env, subdir):
    returncode, text = make(work, target, env, subdir)
    if returncode != 0:
        raise RuntimeError(f"make {target} in {subdir} failed (rc={returncode}):\n{text}")


def check_copies(work):
    copies = sorted(os.path.relpath(os.path.join(node, 'registrar', VL_REGISTRAR), work)
                    for node in (os.path.join(work, 'rtd', 'a'), os.path.join(work, 'rtd', 'b'))
                    if os.path.exists(os.path.join(node, 'registrar', VL_REGISTRAR)))
    expected = [os.path.join('rtd', 'a', 'registrar', VL_REGISTRAR),
                os.path.join('rtd', 'b', 'registrar', VL_REGISTRAR)]
    if copies != expected:
        print(f"FAIL: rtd should keep {VL_REGISTRAR} beside both assemblers, found {copies}")
        return False
    manifest = os.path.join(work, 'use', '.gen', 'build.mk')
    with open(manifest) as f:
        text = f.read()
    named = sorted(set(re.findall(r'\S*/registrar/' + re.escape(VL_REGISTRAR), text)))
    wanted = os.path.join(work, 'rtd', 'b', 'registrar', VL_REGISTRAR)
    if named != [wanted]:
        print(f"FAIL: use's manifest should name {wanted} only, it names {named}")
        return False
    print("PASS: rtd keeps the VlRegistrar beside both assemblers, and use names b/'s copy")
    return True


def check_runs(work, env):
    rundir = os.path.join(work, 'use', 'rundir')
    ok = True
    for label, extra, run, model in (('model', (), (), True),
                                     ('Verilated', ('VL_DUT=1',), ('--vlInst', LEAF), False)):
        returncode, text = make(work, 'all', env, os.path.join('use', 'rundir'), extra)
        if returncode != 0:
            print(f"FAIL: use's {label} build failed (rc={returncode}):\n{text}")
            ok = False
            continue
        binary = os.path.join(rundir, 'build', 'run')
        result = subprocess.run([binary, 'useTop', '--scTimeLimit', '1', *run],
                                capture_output=True, text=True, timeout=600, env=env, cwd=rundir)
        output = result.stdout + result.stderr
        elaborated = f"Instance {LEAF} initialized" in output
        # The fixture has no test, so the run ends at the time limit with
        # "Premature end of test"; the check is on elaboration.
        if elaborated != model or 'unregistered block type' in output \
                or 'Enumeration End' not in output:
            print(f"FAIL: use's {label} run {'did not elaborate' if model else 'elaborated'} "
                  f"the leaf model, or stopped before the end of enumeration:\n{output}")
            ok = False
        else:
            print(f"PASS: use's {label} run elaborates with the leaf "
                  f"{'as a model' if model else 'as HDL'}")
    return ok


def main():
    env = toolchain_env()
    tmp = tempfile.mkdtemp(prefix='registrar_reuse_', dir=test_dir)
    try:
        work = os.path.join(tmp, 'registrar-reuse')
        shutil.copytree(FIXTURE, work,
                        ignore=shutil.ignore_patterns('*.db', '*.db-*', '.gen', 'build'))
        for subdir in ('rtd', 'use'):
            for target in ('clean', 'db', 'newmodule', 'gen'):
                require(work, target, env, subdir)
        results = [check_copies(work), check_runs(work, env)]
    finally:
        remove_tree(tmp)
    if all(results):
        print("All registrar-reuse checks passed")
        return 0
    return 1


if __name__ == '__main__':
    sys.exit(main())
