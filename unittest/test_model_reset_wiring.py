#!/usr/bin/env python3
"""The generated reset wiring of the SystemC model.

spec-model-reset.md gives the rules. One small design is generated, once with
its External in block mode and once with the External holding the DUT's peers.
The test reads the bind view and the emitted text, then builds the second one
and runs it: the External asserts each of its resets, and the level of every
reset in the design shows whether the chain of binds is right.
"""

import os
import re
import subprocess
import sys

from _addrctl_helpers import base_dir, test_dir
from _tmp_helpers import close_db, temp_dir
from pysrc.processYaml import projectOpen

DESIGN = """
blocks:
    top_tb:
        desc: "container of the DUT and its peers"
        hasVl: false
        hasMdl: false
        hasTb: false
        hasRtl: false
        clocks:
            clkRef: { default: true }
            clkB: { }
        resets:
            rstRef_n:  { clock: clkRef, default: true }
            rstB_n:    { clock: clkB }
            rstDone_n: { clock: clkRef, direction: output }
    dut:
        desc: "container under test"
        hasRtl: false
        hasTb: true
        clocks:
            clkRef: { default: true }
            clkB: { }
        resets:
            rstRef_n:  { clock: clkRef, default: true }
            rstB_n:    { clock: clkB }
            rstWarm_n: { clock: clkRef }
            rstDiv_n:  { clock: clkRef, direction: output }
    divider:
        desc: "drives three resets"
        hasRtl: false
        clocks:
            clkIn: { default: true }
        resets:
            rstIn_n:    { clock: clkIn, default: true }
            rstDiv_n:   { clock: clkIn, direction: output }
            rstRaw_n:   { clock: clkIn, direction: output }
            rstSpare_n: { clock: clkIn, direction: output }
    leaf:
        desc: "declares no clock or reset, so it has clk and rst_n"
        hasRtl: false
    freeRun:
        desc: "has no reset"
        hasRtl: false
        clocks:
            clk: { default: true }
        resets: {}
    pmu:
        desc: "peer that drives a reset of the DUT and of another peer"
        hasRtl: false
        clocks:
            clkRef: { default: true }
        resets:
            rstRef_n: { clock: clkRef, default: true }
            rstPmu_n: { clock: clkRef, direction: output }
    monitor:
        desc: "peer that takes a reset the DUT drives, and drives one of the container"
        hasRtl: false
        clocks:
            clkRef: { default: true }
        resets:
            rstDut_n:  { clock: clkRef, default: true }
            rstPeer_n: { clock: clkRef }
            rstDone_n: { clock: clkRef, direction: output }

instances:
    top_tb:   { container: top_tb, instanceType: top_tb, instGroup: top, resets: { rstDone_n: ~ } }
    u_dut:    { container: top_tb, instanceType: dut, instGroup: top,
                resets: { rstWarm_n: warm_n, rstDiv_n: div_n } }
    uPmu:     { container: top_tb, instanceType: pmu, instGroup: top, resets: { rstPmu_n: warm_n } }
    uMonitor: { container: top_tb, instanceType: monitor, instGroup: top,
                resets: { rstDut_n: div_n, rstPeer_n: warm_n, rstDone_n: rstDone_n } }
    uDivider: { container: dut, instanceType: divider, instGroup: top, clocks: { clkIn: clkRef },
                resets: { rstIn_n: rstRef_n, rstDiv_n: rstDiv_n, rstRaw_n: raw_n, rstSpare_n: ~ } }
    uSink:    { container: dut, instanceType: leaf, instGroup: top, resets: { rst_n: raw_n } }
    uWarm:    { container: dut, instanceType: leaf, instGroup: top, resets: { rst_n: rstWarm_n } }
    uFast0:   { container: dut, instanceType: leaf, instGroup: top, clocks: { clk: clkB } }
    uFast1:   { container: dut, instanceType: leaf, instGroup: top, clocks: { clk: clkB } }
    uFree:    { container: dut, instanceType: freeRun, instGroup: top }
"""

PROJECT = """
yamlFormat: 2
projectName: rstWire
topInstance: top_tb
projectFiles:
    - ../../yaml/top.yaml
clocks:
    clkRef: { default: true, period: 10, timeUnit: ns, desc: "reference clock" }
    clkB:   { period: 3, timeUnit: ns, desc: "second clock" }
resets:
    rstRef_n: { default: true, clock: clkRef, desc: "reference reset" }
    rstB_n:   { clock: clkB, desc: "reset of clkB" }
dirs:
    root: ../..
instanceGroups:
    top:
        varType: inst_top
        enumPrefix: INST_TOP_
addressObjects:
    memories:  { alignment: memsize, sizeRoundUpPowerOf2: true, sortDescending: true }
    registers: { alignment: 8, sortDescending: true }
fileGeneration:
    layout: hierarchical
    template: $a2c/templates/fileGen/fileGen.py
"""

# REPO_ROOT and A2C_ROOT come from the make command line.
MAKE_FILES = {
    'include/make/shared.mk': """
PROJECTNAME = rstWire
TB_TOP_MODULE = dut
HDL_TOP_MODULE = dut
A2C_PRJ_YAML = $(REPO_ROOT)/prj/yaml/project.yaml
include $(A2C_ROOT)/include/make/a2c-common.mk
""",
    'Makefile': "include $(REPO_ROOT)/include/make/shared.mk\n",
    'rundir/Makefile': """
include $(REPO_ROOT)/include/make/shared.mk
include $(A2C_ROOT)/include/make/a2c-systemc.mk
""",
}

EXTERNAL = 'tb/dut/dutExternal.cppm'
TESTBENCH = 'tb/dut/dutTestbench.cppm'

# The view of each instance: port, signal, srcInstance, srcPort.
VIEW = {
    'top_tb': [],
    'u_dut': [('rstRef_n', 'rstRef_n', '', 'rstRef_n'), ('rstB_n', 'rstB_n', '', 'rstB_n'),
              ('rstWarm_n', 'warm_n', 'uPmu', 'rstPmu_n')],
    'uPmu': [('rstRef_n', 'rstRef_n', '', 'rstRef_n')],
    'uMonitor': [('rstDut_n', 'div_n', 'u_dut', 'rstDiv_n'), ('rstPeer_n', 'warm_n', 'uPmu', 'rstPmu_n'),
                 ('rstDone_n', 'rstDone_n', '', '')],
    'uDivider': [('rstIn_n', 'rstRef_n', '', 'rstRef_n'), ('rstDiv_n', 'rstDiv_n', '', '')],
    'uSink': [('rst_n', 'raw_n', 'uDivider', 'rstRaw_n')],
    'uWarm': [('rst_n', 'rstWarm_n', '', 'rstWarm_n')],
    'uFast0': [('rst_n', 'rstB_n', '', 'rstB_n')],
    'uFast1': [('rst_n', 'rstB_n', '', 'rstB_n')],
    'uFree': [],
}

# Every line with a reset in it, in order, in each generated file.
DUT_LINES = """
uDivider->rstIn_n.bind(this->rstRef_n);
this->rstDiv_n.bind(uDivider->rstDiv_n);
uSink->rst_n.bind(uDivider->rstRaw_n);
uWarm->rst_n.bind(this->rstWarm_n);
uFast0->rst_n.bind(this->rstB_n);
uFast1->rst_n.bind(this->rstB_n);
"""
BASE_LINES = {
    'dut': """
a2cReset rstRef_n{ "rstRef_n", A2C_RESET_INPUT };
a2cReset rstB_n{ "rstB_n", A2C_RESET_INPUT };
a2cReset rstWarm_n{ "rstWarm_n", A2C_RESET_INPUT };
a2cReset rstDiv_n{ "rstDiv_n", A2C_RESET_OUTPUT };
""",
    'leaf': 'a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };',
    'freeRun': 'a2cNoReset noReset;',
}
BLOCK_MODE_LINES = """
a2cReset rstRef_n{ "rstRef_n", A2C_RESET_OUTPUT };
a2cReset rstB_n{ "rstB_n", A2C_RESET_OUTPUT };
a2cReset rstWarm_n{ "rstWarm_n", A2C_RESET_OUTPUT };
void bindResets(dutBase *dut)
dut->rstRef_n.bind(this->rstRef_n);
dut->rstB_n.bind(this->rstB_n);
dut->rstWarm_n.bind(this->rstWarm_n);
"""
PEER_MODE_LINES = """
a2cReset rstRef_n{ "rstRef_n", A2C_RESET_OUTPUT };
a2cReset rstB_n{ "rstB_n", A2C_RESET_OUTPUT };
a2cReset rstDone_n{ "rstDone_n", A2C_RESET_OUTPUT };
void bindResets(dutBase *u_dut)
u_dut->rstRef_n.bind(this->rstRef_n);
u_dut->rstB_n.bind(this->rstB_n);
u_dut->rstWarm_n.bind(uPmu->rstPmu_n);
uMonitor->rstDut_n.bind(u_dut->rstDiv_n);
uPmu->rstRef_n.bind(this->rstRef_n);
uMonitor->rstPeer_n.bind(uPmu->rstPmu_n);
this->rstDone_n.bind(uMonitor->rstDone_n);
"""

LEAF_CODE = """
    SC_THREAD(run);
    reset.onAssert([this] { count = 0; });
};

void leaf::run()
{
    while (true) {
        wait(1, SC_NS);
        ++count;
    }
}
"""

# Compares the set of resets asserted with the one expected after each change.
STIMULUS = r"""
void dutExternal::levels(const std::string &when, const std::set<std::string> &want)
{
    std::set<std::string> got;
    for (const char *name : { ALL_RESETS }) {
        a2cReset *rst = a2cResetFactory::find(std::string("tb.") + name);
        if (rst == nullptr) std::cout << "FAIL: no reset " << name << std::endl;
        else if (rst->asserted()) got.insert(name);
    }
    std::cout << (got == want ? "PASS: " : "FAIL: ") << when << ", asserted:";
    for (const std::string &name : got) std::cout << " " << name;
    std::cout << std::endl;
}

void dutExternal::stimulus()
{
    const std::set<std::string> ref{ REF_RESETS }, fast{ FAST_RESETS }, warm{ WARM_RESETS };
    std::set<std::string> both = ref;
    both.insert(fast.begin(), fast.end());
    wait(10, SC_NS);
    levels("released at the start", {});
    rstRef_n.assertReset();
    levels("rstRef_n asserted", ref);
    rstB_n.assertReset();
    levels("rstB_n asserted too", both);
    rstRef_n.releaseReset();
    levels("rstRef_n released", fast);
    rstB_n.releaseReset();
    levels("rstB_n released", {});
    uPmu->rstPmu_n.assertReset();
    levels("the peer asserts its own output", warm);
    uPmu->rstPmu_n.releaseReset();
    levels("the peer releases it", {});
    std::cout << "the test ran to its end" << std::endl;
}
"""
WARM_RESETS = ['external.uPmu.rstPmu_n', 'external.uMonitor.rstPeer_n', 'external.uMonitor.rstDone_n',
               'external.rstDone_n', 'dut.rstWarm_n', 'dut.uWarm.rst_n']
FAST_RESETS = ['external.rstB_n', 'dut.rstB_n', 'dut.uFast0.rst_n', 'dut.uFast1.rst_n']
# rstRef_n resets the PMU and the divider, and an output reset is asserted while
# the block that drives it is in reset.
REF_RESETS = WARM_RESETS + [
    'external.rstRef_n', 'external.uPmu.rstRef_n', 'external.uMonitor.rstDut_n',
    'dut.rstRef_n', 'dut.rstDiv_n', 'dut.uDivider.rstIn_n', 'dut.uDivider.rstDiv_n',
    'dut.uDivider.rstRaw_n', 'dut.uDivider.rstSpare_n', 'dut.uSink.rst_n']


def make(project, target, directory=''):
    result = subprocess.run(['make', '-C', os.path.join(project, directory), '-j8',
                             f'REPO_ROOT={project}', f'A2C_ROOT={base_dir}', target],
                            capture_output=True, text=True, timeout=600,
                            env={**os.environ, 'NO_COLOR': '1'})
    if result.returncode != 0:
        raise AssertionError(f"make {target} failed:\n{result.stdout[-6000:]}\n{result.stderr[-6000:]}")


def read(project, path):
    with open(os.path.join(project, path)) as f:
        return f.read()


def write(project, path, text):
    path = os.path.join(project, path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        f.write(text)


def replace(project, path, old, new):
    text = read(project, path)
    if text.count(old) != 1:
        raise AssertionError(f"{path} has {text.count(old)} of {old!r}, expected one:\n{text}")
    write(project, path, text.replace(old, new))


def resetLines(text):
    return [line.strip() for line in text.splitlines()
            if re.search(r'a2cReset |a2cNoReset|_n\.bind\(|bindResets', line)]


failures = 0


def check(what, got, want):
    global failures
    if got == want:
        print(f"PASS: {what}")
    else:
        failures += 1
        print(f"FAIL: {what}\n  got:  {got}\n  want: {want}")


def checkLines(project, what, path, want):
    check(what, resetLines(read(project, path)), want.strip().splitlines())


def checkView(project):
    prj = projectOpen(os.path.join(project, 'rstWire.db'))
    got = {row['instance']: [tuple(bind.values()) for bind in prj.getBDInstanceResetBinds(key)]
           for key, row in prj.data['instances'].items()}
    check('the bind view names what drives each reset', got, VIEW)
    close_db()


def build(project):
    """Add the state lambda and the stimulus, then build the simulation."""
    replace(project, 'model/leaf.cppm', '    // block implementation members\n',
            '    int count = 0;\n    void run();\n')
    text = read(project, 'model/leaf.cppm')
    write(project, 'model/leaf.cppm', text[:text.rindex('};')] + LEAF_CODE)

    replace(project, EXTERNAL, '    // external implementation members\n',
            '    void levels(const std::string &when, const std::set<std::string> &want);\n    void stimulus();\n')
    replace(project, EXTERNAL, '#include "systemc.h"\n', '#include "systemc.h"\n#include <iostream>\n#include <set>\n')
    text = read(project, EXTERNAL)
    names = {'ALL_RESETS': REF_RESETS + FAST_RESETS, 'REF_RESETS': REF_RESETS,
             'FAST_RESETS': FAST_RESETS, 'WARM_RESETS': WARM_RESETS}
    stimulus = re.sub('|'.join(names), lambda m: ', '.join(f'"{n}"' for n in names[m.group()]), STIMULUS)
    # The scaffold's placeholder test runs the stimulus, and its voter ends the run.
    text, count = re.subn(r'log_\.logPrint\("WARNING: test_replace_me .*', 'stimulus();', text)
    if count != 1:
        raise AssertionError(f"{EXTERNAL} has no placeholder test:\n{text}")
    write(project, EXTERNAL, text + stimulus)
    make(project, 'all', 'rundir')


def main():
    with temp_dir(prefix='reset_wiring_', dir=test_dir) as project:
        write(project, 'yaml/top.yaml', DESIGN)
        write(project, 'prj/yaml/project.yaml', PROJECT)
        for path, text in MAKE_FILES.items():
            write(project, path, text)
        for target in ('db', 'newmodule', 'gen'):
            make(project, target)

        checkView(project)
        checkLines(project, 'a container binds its children', 'model/dut.cppm', DUT_LINES)
        for block, lines in BASE_LINES.items():
            checkLines(project, f'the Base class of {block} declares its resets once', f'base/{block}Base.cppm', lines)
        checkLines(project, 'block mode: the External drives each input reset of the DUT', EXTERNAL, BLOCK_MODE_LINES)
        checkLines(project, 'block mode: the Testbench joins the two', TESTBENCH, 'external.bindResets(dut.get());')

        replace(project, EXTERNAL, '--block=dut', '--block=top_tb --excludeInst=u_dut')
        make(project, 'gen')
        checkLines(project, 'peers: the External stands for the container', EXTERNAL, PEER_MODE_LINES)
        checkLines(project, 'peers: the Testbench joins the two', TESTBENCH, 'external.bindResets(dut.get());')

        build(project)
        run = subprocess.run([os.path.join(project, 'rundir/build/run'), 'dut'],
                             capture_output=True, text=True, timeout=60)
        steps = re.findall(r'^(?:PASS|FAIL): .*', run.stdout, re.M)
        print('\n'.join(steps))
        check('the run follows each reset', (run.returncode, len(steps), run.stdout.count('FAIL: '),
                                             'the test ran to its end' in run.stdout), (0, 7, 0, True))
        if failures:
            print(run.stdout[-4000:], run.stderr[-2000:])
    return failures != 0


if __name__ == '__main__':
    sys.exit(main())
