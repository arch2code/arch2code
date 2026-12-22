#!/usr/bin/env python3
"""The Xcelium snapshot names its HDL tops, so a unit nothing instantiates is never elaborated.

xmelab makes every unit it compiles and nothing instantiates a top-level unless
xrun names the tops. A stray module with interface ports then has nothing to
bind them to, and Xcelium 26.03 reported the failure elsewhere (*E,URRNG in
memory_dp). The xrun snapshot command therefore passes -top a2c_dut.<top> for
every wrapper top in the manifest (A2C_VL_TOPS), and none for sc_main, which
-sc_main makes a top already (a second one is *F,CUSCTOP).

Dry runs (make -n) with placeholder XCELIUM_TOOLS and XRUN_GCC_VERS, so they
need no Xcelium install, in private copies whose include/make/shared.mk adds
stray.sv on EXTRA_HDL_FILES: a module with two interface ports that nothing
instantiates. In each snapshot's xrun command:
- stray.sv is compiled, between -makelib a2c_dut and -endlib;
- every A2C_VL_TOPS entry is named once, as -top a2c_dut.<top>, after -endlib;
- no other -top is given: not sc_main, not the stray module;
- the snapshot's opts record holds the same -top list, so a change to the list
  elaborates the snapshot again.
The snapshots are those of examples/simple_ip's
`xrun_snapshots DUT_TOPOLOGIES=simple_ip:verif,verif:tandem,model:tandem`
(run_model, verif, verif:tandem, model:tandem) and the UVM snapshots of
examples/uvmMem (UVM_DUT=model, rtl and both, and rtl with UVM_COV=1).
A VL_DUT= build compiles no HDL and names no -top.
"""

import glob
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

from _addrctl_helpers import base_dir, test_dir
from _make_helpers import shell_make_env, with_scripts
from _tmp_helpers import close_db, remove_tree
from test_file_prefix import copy_simple_ip

XRUN_ARGS = ['USE_XCELIUM=1', 'XCELIUM_TOOLS=/hook/xcelium', 'XRUN_GCC_VERS=hook',
             'BOOST_LIBS=-lboost_program_options -L/hook/boost']
DUT_LIB = 'a2c_dut'
STRAY_MODULE = 'strayIfTop'
STRAY_SV = f"""interface strayAxiIf;
    logic a;
    modport r_sub(input a);
    modport w_sub(output a);
endinterface

module {STRAY_MODULE} (strayAxiIf.r_sub axi_r, strayAxiIf.w_sub axi_w);
endmodule
"""


def env():
    e = shell_make_env()
    e['BOOST_INCLUDE'] = '/hook/boost/include'
    for name in ('USE_GCC', 'USE_VCS', 'USE_XCELIUM', 'USE_QUESTA', 'USE_UVM', 'UVM_COV', 'VL_DUT',
                 'LD_BOOST', 'BOOST_LIBS', 'EXTRA_HDL_FILES'):
        e.pop(name, None)
    return e


def dryRun(rundir, *args):
    close_db()
    result = subprocess.run(['make', '-C', rundir, '--no-print-directory', '-n', *XRUN_ARGS, *args],
                            capture_output=True, text=True, timeout=3600, env=env())
    if result.returncode != 0:
        raise AssertionError(f"make -n {' '.join(args)} failed in {rundir}:\n{result.stdout}\n{result.stderr}")
    return with_scripts(result.stdout)


def snapshotCommands(output):
    """Each xrun snapshot command (xrun ... -elaborate ...) as a token list."""
    found = []
    for line in output.splitlines():
        for part in re.split(r'\s*&&\s*', line):
            words = part.split()
            if words and os.path.basename(words[0]) == 'xrun' and '-elaborate' in words:
                found.append(shlex.split(part))
    return found


def manifestTops(project):
    with open(os.path.join(project, '.gen', 'build.mk')) as f:
        found = re.findall(r'^A2C_VL_TOPS := (.*)$', f.read(), flags=re.M)
    if len(found) != 1 or not found[0].split():
        raise AssertionError(f"{project}/.gen/build.mk has no A2C_VL_TOPS")
    return found[0].split()


def topArgs(tokens):
    return [tokens[i + 1] for i, t in enumerate(tokens) if t == '-top']


def checkSnapshot(label, tokens, tops, stray):
    problems = []
    if '-makelib' not in tokens or '-endlib' not in tokens:
        return [f"{label}: no -makelib ... -endlib section: {' '.join(tokens)}"]
    start, end = tokens.index('-makelib'), tokens.index('-endlib')
    if tokens[start + 1] != DUT_LIB:
        problems.append(f"{label}: the HDL library is {tokens[start + 1]}, not {DUT_LIB}")
    if stray not in tokens[start:end]:
        problems.append(f"{label}: {stray} is not compiled inside -makelib {DUT_LIB} ... -endlib")
    want = sorted(f'{DUT_LIB}.{t}' for t in tops)
    got = topArgs(tokens)
    if sorted(got) != want:
        problems.append(f"{label}: -top names {got}, expected each of {want} once")
    if any(STRAY_MODULE in g or 'sc_main' in g for g in got):
        problems.append(f"{label}: -top names the stray module or sc_main: {got}")
    if any(i < end for i, t in enumerate(tokens) if t == '-top'):
        problems.append(f"{label}: a -top sits inside the -makelib section")
    return problems


def checkRecord(label, rundir, topology, tops):
    paths = glob.glob(os.path.join(rundir, 'build_xrun', '*.build', 'xrun', f'xcelium_{topology}.d', 'opts'))
    if len(paths) != 1:
        return [f"{label}: no single opts record for xcelium_{topology}.d: {paths}"]
    with open(paths[0]) as f:
        got = topArgs(shlex.split(f.read()))
    want = sorted(f'{DUT_LIB}.{t}' for t in tops)
    if sorted(got) != want:
        return [f"{label}: the opts record names -top {got}, expected {want}"]
    return []


def addStray(project, shared):
    stray = os.path.join(project, 'stray', 'stray.sv')
    os.makedirs(os.path.dirname(stray))
    with open(stray, 'w') as f:
        f.write(STRAY_SV)
    with open(shared, 'a') as f:
        f.write(f'EXTRA_HDL_FILES += {stray}\n')
    return stray


def checkSimpleIp():
    problems = []
    work = copy_simple_ip()
    try:
        stray = addStray(work, os.path.join(work, 'include', 'make', 'shared.mk'))
        rundir = os.path.join(work, 'rundir')
        output = dryRun(rundir, 'xrun_snapshots', 'DUT_TOPOLOGIES=simple_ip:verif,verif:tandem,model:tandem')
        tops = manifestTops(work)
        commands = snapshotCommands(output)
        byTopology = {}
        for tokens in commands:
            name = tokens[tokens.index('-xmlibdirname') + 1]
            byTopology[name[len('xcelium_'):-len('.d')]] = tokens
        expected = ['model', 'simple_ip_verif', 'simple_ip_verif_tandem', 'simple_ip_model_tandem']
        if sorted(byTopology) != sorted(expected):
            problems.append(f"xrun_snapshots: snapshots {sorted(byTopology)}, expected {sorted(expected)}")
        for topology in expected:
            if topology in byTopology:
                problems += checkSnapshot(f"simple_ip {topology}", byTopology[topology], tops, stray)
                problems += checkRecord(f"simple_ip {topology}", rundir, topology, tops)
        model = snapshotCommands(dryRun(rundir, 'all', 'VL_DUT='))
        if len(model) != 1 or '-makelib' in model[0] or '-top' in model[0]:
            problems.append(f"VL_DUT=: expected one xrun command with no -makelib and no -top: {model}")
        print(f"simple_ip: {len(commands)} snapshot commands, {len(tops)} wrapper tops {tops}")
    finally:
        remove_tree(work)
    return problems


def checkUvmMem():
    problems = []
    work = tempfile.mkdtemp(prefix='xrun_top_list_', dir=test_dir)
    try:
        shutil.copytree(os.path.join(base_dir, 'examples', 'uvmMem'), work, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns('.gen', 'build', 'build_xrun', '*.db', '.*.db'))
        stray = addStray(work, os.path.join(work, 'include', 'make', 'shared.mk'))
        rundir = os.path.join(work, 'rundir')
        roots = [f'A2C_ROOT={base_dir}', f'REPO_ROOT={work}', 'USE_UVM=1']
        for label, extra in (('model', ['UVM_DUT=model']), ('rtl', ['UVM_DUT=rtl']),
                             ('both', ['UVM_DUT=both']), ('rtl UVM_COV=1', ['UVM_DUT=rtl', 'UVM_COV=1'])):
            commands = snapshotCommands(dryRun(rundir, 'all', *roots, *extra))
            tops = manifestTops(work)
            if len(commands) != 1:
                problems.append(f"uvmMem {label}: {len(commands)} snapshot commands, expected 1")
                continue
            problems += checkSnapshot(f"uvmMem {label}", commands[0], tops, stray)
            if 'UVM_COV=1' in extra and '-covdut' not in commands[0]:
                problems.append(f"uvmMem {label}: the coverage build lost -covdut")
            print(f"uvmMem {label}: -top {topArgs(commands[0])}")
    finally:
        remove_tree(work)
    return problems


def main():
    problems = checkSimpleIp() + checkUvmMem()
    if problems:
        for p in problems:
            print(f"FAIL: {p}")
        print("SOME TESTS FAILED")
        return 1
    print("PASS: every xrun snapshot names each wrapper top with -top and nothing else; "
          "a stray EXTRA_HDL_FILES unit is compiled but not a top")
    print("ALL TESTS PASSED")
    return 0


if __name__ == '__main__':
    sys.exit(main())
