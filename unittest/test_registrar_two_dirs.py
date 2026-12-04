#!/usr/bin/env python3
"""One parameterized child assembled by two containers in different directories.

The project's registrar for the child is one (project, child) aggregate whose
C++ module name has no parent in it, and its content already holds every
parent's factory domain. Written once per assembler directory it gave two
units exporting the same module, and the C++ module scan stopped the build.

`registrar-two-dirs` puts rtdContA in node a/ and rtdContB in node b/, each
assembling rtdLeaf at its own variant. The suite checks that:
  - the aggregate (Registrar and VlRegistrar) is written once, beside the
    lowest-sorted assembler, where the child's Config module also sits;
  - it registers both parents' factory domains;
  - the model build passes the module scan and elaborates both leaves, and a
    Verilated build swaps the leaf under the other directory's parent;
  - a copy left in the second directory by an older generator is reported by
    `gen` and removed by `newmodule`.
"""

import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile

from _addrctl_helpers import base_dir, test_dir
from _tmp_helpers import remove_tree


FIXTURE = os.path.join(test_dir, 'fixtures', 'registrar-two-dirs')
BUILD_JOBS = '8'
REGISTRAR_FILES = ('rtdLeafRegistrar.cppm', 'rtdLeafVlRegistrar.cpp')
DOMAINS = (('algoA', 'rtd.rtd_rtdContA.rtd_rtdLeaf'), ('algoB', 'rtd.rtd_rtdContB.rtd_rtdLeaf'))
LEAVES = ('tb.rtdTop.uContA.uLeafA', 'tb.rtdTop.uContB.uLeafB')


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


def make(target, project, env, directory=None, extra=()):
    cmd = ['make', '-C', directory or project, f'REPO_ROOT={project}',
           f'A2C_ROOT={base_dir}', f'-j{BUILD_JOBS}', *extra, target]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=3600, env=env)
    return result.returncode, result.stdout + result.stderr


def require(target, project, env, directory=None, extra=()):
    returncode, text = make(target, project, env, directory, extra)
    if returncode != 0:
        raise RuntimeError(f"make {target} failed (rc={returncode}):\n{text}")
    return text


def registrar_copies(project, name):
    return sorted(os.path.relpath(path, project)
                  for path in glob.glob(os.path.join(project, '*', 'registrar', name)))


def check_one_aggregate(project):
    ok = True
    for name in REGISTRAR_FILES:
        copies = registrar_copies(project, name)
        if copies != [os.path.join('a', 'registrar', name)]:
            print(f"FAIL: expected one {name}, in a/registrar beside the lowest-sorted "
                  f"assembler rtdContA, found {copies}")
            ok = False
    config = registrar_copies(project, 'rtd_rtdLeafVariantConfig.cppm')
    if config != [os.path.join('a', 'registrar', 'rtd_rtdLeafVariantConfig.cppm')]:
        print(f"FAIL: the Config module should sit in a/registrar, found {config}")
        ok = False
    if not ok:
        return False
    for name in REGISTRAR_FILES:
        with open(os.path.join(project, 'a', 'registrar', name)) as f:
            text = f.read()
        for variant, domain in DOMAINS:
            if not re.search(rf'"{variant}", "{re.escape(domain)}"\);', text):
                print(f"FAIL: a/registrar/{name} does not register variant {variant} "
                      f"under {domain}")
                ok = False
    if ok:
        print("PASS: the aggregate is written once, in a/registrar, and registers both "
              "parents' factory domains")
    return ok


def check_build_and_run(project, env):
    rundir = os.path.join(project, 'rundir')
    ok = True
    # The Verilated run swaps in the leaf under rtdContB, whose registrations
    # come from the aggregate in a/registrar; that leaf is then RTL, so only
    # the other one elaborates as a model.
    for label, extra, run, models in (('model', (), (), LEAVES),
                                      ('Verilated', ('VL_DUT=1',), ('--vlInst', LEAVES[1]), LEAVES[:1])):
        returncode, text = make('all', project, env, rundir, extra)
        if returncode != 0:
            print(f"FAIL: the {label} build failed (rc={returncode}):\n{text}")
            ok = False
            continue
        binary = os.path.join(rundir, 'build', 'run')
        result = subprocess.run([binary, 'rtdTop', '--scTimeLimit', '1', *run],
                                capture_output=True, text=True, timeout=600, env=env, cwd=rundir)
        output = result.stdout + result.stderr
        elaborated = [leaf for leaf in LEAVES if f"Instance {leaf} initialized" in output]
        if elaborated != list(models) or 'unregistered block type' in output \
                or 'Enumeration End' not in output:
            print(f"FAIL: the {label} run elaborated the models {elaborated}, expected "
                  f"{list(models)}:\n{output}")
            ok = False
        else:
            print(f"PASS: the {label} build passes the module scan and elaborates both leaves")
    return ok


def check_stale_copy(project, env):
    # The second directory's copy an older generator wrote.
    stale = os.path.join(project, 'b', 'registrar', REGISTRAR_FILES[0])
    os.makedirs(os.path.dirname(stale), exist_ok=True)
    shutil.copy(os.path.join(project, 'a', 'registrar', REGISTRAR_FILES[0]), stale)
    text = ''.join(require(target, project, env) for target in ('clean', 'db', 'gen'))
    if 'stale registrar file' not in text or stale not in text:
        print(f"FAIL: gen does not report {stale} as stale:\n{text}")
        return False
    require('newmodule', project, env)
    if os.path.exists(stale):
        print(f"FAIL: newmodule left {stale} in place")
        return False
    print("PASS: gen reports the second directory's old copy and newmodule removes it")
    return True


def main():
    env = toolchain_env()
    tmp = tempfile.mkdtemp(prefix='registrar_two_dirs_', dir=test_dir)
    try:
        project = os.path.join(tmp, 'rtd')
        shutil.copytree(FIXTURE, project,
                        ignore=shutil.ignore_patterns('*.db', '*.db-*', '.gen', 'build'))
        for target in ('clean', 'db', 'newmodule', 'gen'):
            require(target, project, env)
        results = [check_one_aggregate(project)]
        results.append(check_build_and_run(project, env))
        results.append(check_stale_copy(project, env))
    finally:
        remove_tree(tmp)
    if all(results):
        print("All registrar-two-dirs checks passed")
        return 0
    return 1


if __name__ == '__main__':
    sys.exit(main())
