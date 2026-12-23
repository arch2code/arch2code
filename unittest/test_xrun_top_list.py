#!/usr/bin/env python3
"""The Xcelium snapshot names only a2c_xrun_root with -top, so a unit nothing instantiates is never elaborated.

Dry runs (make -n) with placeholder XCELIUM_TOOLS and XRUN_GCC_VERS, so they
need no Xcelium install, in private copies whose include/make/shared.mk adds
stray.sv on EXTRA_HDL_FILES: a module with two interface ports that nothing
instantiates, and a port-less module of the project's own. In each snapshot's
xrun command:
- stray.sv, a2c_xrun_root.sv and every wrapper file of the manifest
  (A2C_VL_SV_<top>) are compiled, between -makelib a2c_dut and -endlib;
- the only -top is a2c_dut.a2c_xrun_root, after -endlib: no wrapper top, not
  sc_main, not the stray module;
- the snapshot's opts record holds the same -top list, so a change to the list
  elaborates the snapshot again.
The snapshots are those of examples/simple_ip's
`xrun_snapshots DUT_TOPOLOGIES=simple_ip:verif,verif:tandem,model:tandem`
(run_model, verif, verif:tandem, model:tandem) and the UVM snapshots of
examples/uvmMem (UVM_DUT=model, rtl and both, and rtl with UVM_COV=1).
A -top of the project's own unit on EXTRA_XRUN_OPTS is given once, beside
a2c_xrun_root. A -top on EXTRA_XRUN_OPTS naming a2c_xrun_root or sc_main
(bare, with a library or with a view) stops the build with a make error; a
near name (a2c_dut.my_sc_main) and sc_main as another option's value do not.
A VL_DUT= build compiles no HDL, names no -top and makes no such check. The VCS analysis
(USE_VCS=1) leaves a2c_xrun_root.sv out and keeps the other common units.
A bind file that shared.mk adds to EXTRA_XRUN_LIB_OPTS only for the snapshots
whose DUT_TOPOLOGY it names (the form manage-build gives for compilation-unit
binds) is compiled in those snapshots, inside the DUT library, and in no other,
run_model included.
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
OWN_TOP = 'projOwnTop'
ROOT_TOP = 'a2c_xrun_root'
STRAY_SV = f"""interface strayAxiIf;
    logic a;
    modport r_sub(input a);
    modport w_sub(output a);
endinterface

module {STRAY_MODULE} (strayAxiIf.r_sub axi_r, strayAxiIf.w_sub axi_w);
endmodule

module {OWN_TOP};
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


def manifestWrappers(project):
    """Each wrapper top's file, from A2C_VL_TOPS and A2C_VL_SV_<top> in .gen/build.mk."""
    with open(os.path.join(project, '.gen', 'build.mk')) as f:
        text = f.read()
    found = re.findall(r'^A2C_VL_TOPS := (.*)$', text, flags=re.M)
    if len(found) != 1 or not found[0].split():
        raise AssertionError(f"{project}/.gen/build.mk has no A2C_VL_TOPS")
    files = {}
    for top in found[0].split():
        sv = re.findall(rf'^A2C_VL_SV_{top} := (\S+)$', text, flags=re.M)
        if len(sv) != 1:
            raise AssertionError(f"{project}/.gen/build.mk has not one A2C_VL_SV_{top}: {sv}")
        files[top] = sv[0]
    return files


def topArgs(tokens):
    return [tokens[i + 1] for i, t in enumerate(tokens) if t == '-top']


def wantTops(extra=()):
    return sorted([f'{DUT_LIB}.{ROOT_TOP}'] + list(extra))


def checkSnapshot(label, tokens, wrappers, stray, extra=()):
    problems = []
    if '-makelib' not in tokens or '-endlib' not in tokens:
        return [f"{label}: no -makelib ... -endlib section: {' '.join(tokens)}"]
    start, end = tokens.index('-makelib'), tokens.index('-endlib')
    if tokens[start + 1] != DUT_LIB:
        problems.append(f"{label}: the HDL library is {tokens[start + 1]}, not {DUT_LIB}")
    section = tokens[start:end]
    root = os.path.join(base_dir, 'common', 'systemVerilog', f'{ROOT_TOP}.sv')
    for unit in [stray, root] + sorted(wrappers.values()):
        if unit not in section:
            problems.append(f"{label}: {unit} is not compiled inside -makelib {DUT_LIB} ... -endlib")
    want = wantTops(extra)
    got = topArgs(tokens)
    if sorted(got) != want:
        problems.append(f"{label}: -top names {got}, expected exactly {want}")
    if '-top' in section:
        problems.append(f"{label}: a -top sits inside the -makelib section")
    return problems


def checkRecord(label, rundir, topology):
    paths = glob.glob(os.path.join(rundir, 'build_xrun', '*.build', 'xrun', f'xcelium_{topology}.d', 'opts'))
    if len(paths) != 1:
        return [f"{label}: no single opts record for xcelium_{topology}.d: {paths}"]
    with open(paths[0]) as f:
        got = topArgs(shlex.split(f.read()))
    if sorted(got) != wantTops():
        return [f"{label}: the opts record names -top {got}, expected {wantTops()}"]
    return []


def dryRunFails(rundir, *args):
    close_db()
    result = subprocess.run(['make', '-C', rundir, '--no-print-directory', '-n', *XRUN_ARGS, *args],
                            capture_output=True, text=True, timeout=3600, env=env())
    return result.returncode != 0, result.stdout + result.stderr


def checkVcsList(rundir):
    """The VCS analysis leaves a2c_xrun_root.sv out and keeps the other common units."""
    close_db()
    result = subprocess.run(['make', '-C', rundir, '--no-print-directory', '-n', 'USE_VCS=1', 'VCS_HOME=/hook/vcs',
                             'BOOST_LIBS=-lboost_program_options -L/hook/boost', 'all'],
                            capture_output=True, text=True, timeout=3600, env=env())
    if result.returncode != 0:
        return [f"USE_VCS=1 make -n failed:\n{result.stdout[-2000:]}\n{result.stderr[-2000:]}"]
    analysis = [line for line in with_scripts(result.stdout).splitlines()
                if 'vlogan' in line and '-sc_model' not in line and 'memory_dp.sv' in line]
    if not analysis:
        return ["USE_VCS=1: no vlogan analysis command that lists memory_dp.sv"]
    if any(f'{ROOT_TOP}.sv' in line for line in analysis):
        return [f"USE_VCS=1: the vlogan analysis lists {ROOT_TOP}.sv"]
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
        wrappers = manifestWrappers(work)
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
                problems += checkSnapshot(f"simple_ip {topology}", byTopology[topology], wrappers, stray)
                problems += checkRecord(f"simple_ip {topology}", rundir, topology)
        own = f'{DUT_LIB}.{OWN_TOP}'
        ownCommands = snapshotCommands(dryRun(rundir, 'xrun_snapshots', 'DUT_TOPOLOGIES=simple_ip:verif',
                                              f'EXTRA_XRUN_OPTS=-top {own}'))
        if len(ownCommands) != 2:
            problems.append(f"EXTRA_XRUN_OPTS=-top {own}: {len(ownCommands)} snapshot commands, expected 2")
        for tokens in ownCommands:
            problems += checkSnapshot(f"simple_ip EXTRA_XRUN_OPTS=-top {own}", tokens, wrappers, stray, [own])
        for named in (f'{DUT_LIB}.{ROOT_TOP}', 'worklib.sc_main:sc_module', 'sc_main'):
            failed, text = dryRunFails(rundir, 'all', f'EXTRA_XRUN_OPTS=-top {named}')
            if not failed or 'a top the build names already' not in text:
                problems.append(f"EXTRA_XRUN_OPTS=-top {named}: expected a make error naming it as a builder top, "
                                f"got rc {'!=0' if failed else '0'}")
        for opts, extra in ((f'-top {DUT_LIB}.my_sc_main', [f'{DUT_LIB}.my_sc_main']), ('-input sc_main', [])):
            failed, text = dryRunFails(rundir, 'all', f'EXTRA_XRUN_OPTS={opts}')
            if failed:
                problems.append(f"EXTRA_XRUN_OPTS={opts}: the build stopped, expected it to go on:\n{text[-2000:]}")
            else:
                near = snapshotCommands(with_scripts(text))
                if len(near) != 1:
                    problems.append(f"EXTRA_XRUN_OPTS={opts}: {len(near)} snapshot commands, expected 1")
                for tokens in near:
                    problems += checkSnapshot(f"simple_ip EXTRA_XRUN_OPTS={opts}", tokens, wrappers, stray, extra)
        failed, text = dryRunFails(rundir, 'all', 'VL_DUT=', f'EXTRA_XRUN_OPTS=-top {DUT_LIB}.{ROOT_TOP}')
        if failed:
            problems.append(f"VL_DUT= with EXTRA_XRUN_OPTS=-top {DUT_LIB}.{ROOT_TOP}: the build stopped; the check applies to VL_DUT builds only")
        problems += checkVcsList(rundir)
        model = snapshotCommands(dryRun(rundir, 'all', 'VL_DUT='))
        if len(model) != 1 or '-makelib' in model[0] or '-top' in model[0]:
            problems.append(f"VL_DUT=: expected one xrun command with no -makelib and no -top: {model}")
        problems += checkTopologyBind(work, rundir)
        print(f"simple_ip: {len(commands)} snapshot commands, {len(wrappers)} wrapper files compiled")
    finally:
        remove_tree(work)
    return problems


def checkTopologyBind(work, rundir):
    """A bind file selected by DUT_TOPOLOGY reaches only the snapshots it names."""
    problems = []
    bind = os.path.join(work, 'stray', 'bind.sv')
    named = ['simple_ip_verif', 'simple_ip_verif_tandem']
    with open(os.path.join(work, 'include', 'make', 'shared.mk'), 'a') as f:
        f.write(f"EXTRA_XRUN_LIB_OPTS += $(if $(filter {' '.join(named)},$(DUT_TOPOLOGY)),{bind})\n")
    byTopology = {}
    for tokens in snapshotCommands(dryRun(rundir, 'xrun_snapshots', 'DUT_TOPOLOGIES=simple_ip:verif,verif:tandem')):
        name = tokens[tokens.index('-xmlibdirname') + 1]
        byTopology[name[len('xcelium_'):-len('.d')]] = tokens
    if sorted(byTopology) != sorted(['model'] + named):
        problems.append(f"bind by DUT_TOPOLOGY: snapshots {sorted(byTopology)}, expected {sorted(['model'] + named)}")
    for topology, tokens in sorted(byTopology.items()):
        section = tokens[tokens.index('-makelib'):tokens.index('-endlib')] if '-makelib' in tokens and '-endlib' in tokens else []
        if topology in named and section.count(bind) != 1:
            problems.append(f"bind by DUT_TOPOLOGY: {topology} compiles bind.sv {section.count(bind)} times inside "
                            f"-makelib {DUT_LIB} ... -endlib, expected once")
        if topology not in named and bind in tokens:
            problems.append(f"bind by DUT_TOPOLOGY: {topology} compiles bind.sv, which shared.mk gives only to {named}")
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
            wrappers = manifestWrappers(work)
            if len(commands) != 1:
                problems.append(f"uvmMem {label}: {len(commands)} snapshot commands, expected 1")
                continue
            problems += checkSnapshot(f"uvmMem {label}", commands[0], wrappers, stray)
            problems += checkRecord(f"uvmMem {label}", rundir, f"uvm_uvmMem_{extra[0].split('=')[1]}")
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
    print("PASS: every xrun snapshot names only a2c_xrun_root with -top and compiles every wrapper; "
          "EXTRA_XRUN_OPTS naming a builder top stops the build; a stray EXTRA_HDL_FILES unit is compiled but not a top")
    print("ALL TESTS PASSED")
    return 0


if __name__ == '__main__':
    sys.exit(main())
