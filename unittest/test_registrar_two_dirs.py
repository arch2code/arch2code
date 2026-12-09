#!/usr/bin/env python3
"""One parameterized child assembled by two containers in different directories.

The project's registrar for the child is one (project, child) aggregate, and its
content already holds every parent's factory domain. It is written beside each
assembler directory. With the module name `<project>.<child>.registrar` in every
copy, two directories gave two units exporting the same module, and the C++
module scan stopped the build (#230).

`registrar-two-dirs` puts rtdContA in node a/ and rtdContB in node b/, each
assembling rtdLeaf at its own variant. The suite checks that:
  - the aggregate (Registrar and VlRegistrar) is written beside both assemblers,
    each Registrar's module name carries its directory
    (`rtd.a.rtd_rtdLeaf.registrar`, `rtd.b.rtd_rtdLeaf.registrar`), and each
    copy registers both parents' factory domains;
  - the child's Config module is written once, in a/registrar;
  - the model build passes the module scan and elaborates both leaves, and a
    Verilated build swaps the leaf under the other directory's parent.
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
NODES = ('a', 'b')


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


def check_per_directory(project):
    ok = True
    for name in REGISTRAR_FILES:
        copies = registrar_copies(project, name)
        wanted = [os.path.join(node, 'registrar', name) for node in NODES]
        if copies != wanted:
            print(f"FAIL: expected {name} beside both assemblers, {wanted}, found {copies}")
            ok = False
    config = registrar_copies(project, 'rtd_rtdLeafVariantConfig.cppm')
    if config != [os.path.join('a', 'registrar', 'rtd_rtdLeafVariantConfig.cppm')]:
        print(f"FAIL: the Config module should sit in a/registrar only, found {config}")
        ok = False
    if not ok:
        return False
    for node in NODES:
        module = f'rtd.{node}.rtd_rtdLeaf.registrar'
        with open(os.path.join(project, node, 'registrar', REGISTRAR_FILES[0])) as f:
            if not re.search(rf'^export module {re.escape(module)};$', f.read(), re.M):
                print(f"FAIL: {node}/registrar/{REGISTRAR_FILES[0]} does not export {module}")
                ok = False
        for name in REGISTRAR_FILES:
            with open(os.path.join(project, node, 'registrar', name)) as f:
                text = f.read()
            for variant, domain in DOMAINS:
                if not re.search(rf'"{variant}", "{re.escape(domain)}"\);', text):
                    print(f"FAIL: {node}/registrar/{name} does not register variant "
                          f"{variant} under {domain}")
                    ok = False
    if ok:
        print("PASS: the aggregate is written beside both assemblers, each Registrar "
              "module name carries its directory, and each copy registers both "
              "parents' factory domains")
    return ok


def check_build_and_run(project, env):
    rundir = os.path.join(project, 'rundir')
    ok = True
    # The Verilated run swaps in the leaf under rtdContB; that leaf is then
    # RTL, so only the other one elaborates as a model.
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


def main():
    env = toolchain_env()
    tmp = tempfile.mkdtemp(prefix='registrar_two_dirs_', dir=test_dir)
    try:
        project = os.path.join(tmp, 'rtd')
        shutil.copytree(FIXTURE, project,
                        ignore=shutil.ignore_patterns('*.db', '*.db-*', '.gen', 'build'))
        for target in ('clean', 'db', 'newmodule', 'gen'):
            require(target, project, env)
        results = [check_per_directory(project)]
        results.append(check_build_and_run(project, env))
    finally:
        remove_tree(tmp)
    if all(results):
        print("All registrar-two-dirs checks passed")
        return 0
    return 1


if __name__ == '__main__':
    sys.exit(main())
