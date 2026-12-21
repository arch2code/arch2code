#!/usr/bin/env python3
"""Coverage for clock and reset PORT EMISSION.

The multi-domain spellings are pinned here on small fixtures; a single-domain
block module emits the default `input clk, rst_n`.

One fixture is built and generated, then the emitted text is read back:
  - a leaf living wholly in a non-default domain, whose port list names neither
    `clk` nor `rst_n`;
  - a leaf in three domains authoring a reset in each, which is the only shape
    where the canonical order, the per-clock period/timeUnit, the per-reset
    release count, and the pairing of a reset with its OWN clock are all
    distinguishable;
  - a leaf in two domains that authors no resets: and therefore derives the reset
    of each;
  - the container instantiating all three, which must bind each child's OWN
    clock and reset port names;
  - a fourth leaf owned by a VENDORED CHILD PROJECT whose default clock and reset
    are named ipClk / ipRst_n. The two sides of a bind are two spellings of one
    domain, and within a single project they always coincide, so the composed
    child is the only shape in which the child's port name and the container's
    signal name are distinguishable at all.

A second fixture covers the two generators of a decode tree — the `<block>_regs`
register handler and the `apbDecode` router — built twice: with the register-bus
feed in a non-default domain and with no feed clock at all. A generated decode
tree inherits the feed's domain, so those two builds are the non-default-domain
and default-domain shapes of both generators, and each module must spell the same
clock in its port list and in every flop. The non-default-domain build is a real
one, not a shape that collapses to `clk`: its handler declares `clkSlow` and no
`clk` at all, so an emitter left on the bare macro (which captures the identifier
`clk`) fails there, and its router keeps its declared `clk` bound onto `clkSlow`.

The flop macro library itself is checked as library content, discovered rather
than listed, so a family added to `common/systemVerilog/flops.sv` is covered
without editing this suite.

The port style belongs to the GENERATOR, not to the kind of module it emits: the
block module generator joins clocks and resets onto one `input`, the verilated SV
wrapper generator declares one per line, and `<block>_regs` is a third generator
declaring one per line in an RTL module. The two generators under test here are
therefore asserted with disjoint patterns, each named for the generator it
covers, so neither helper can be pointed at a third one. What is shared, and what
these cases really pin, is the ORDER.

Assertions are on emitted text, never on generation merely succeeding: a
generator that emits an empty port list succeeds too.

Fixtures are written OUTSIDE the repository working tree: git does not track
empty directories, so a fixture left under unittest/ is a stray directory
`git status` never reports. Cleanup deliberately does not suppress errors.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile

import yaml

test_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.dirname(test_dir)
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

from pysrc.intf_gen_utils import sc_hdl_member_names
from templates.systemc.module_hdl_wrapper import SC_TIME_UNIT
from _addrctl_helpers import (APB_PREAMBLE, render_leaf, render_plain_block,
                              render_router)
from _tmp_helpers import remove_tree

ARCH2CODE = os.path.join(base_dir, 'arch2code.py')
FLOPS_SV = os.path.join(base_dir, 'common', 'systemVerilog', 'flops.sv')
# The downstream fork this file is a drop-in replacement for: default sync
# reset on `~rst_n`, no `_CLK`/`_DOM`, `FPGA_INIT_FLOPS` for the initial-only
# branch, and `DFF_KEEP_INST`.
FORK_SV = os.path.join(test_dir, 'fixtures', 'debayer_flops.sv')
# A flops.sv without the reset-style selector: FPGA `initial` default, ASIC opt-in.
PRE_SELECTOR_SV = os.path.join(test_dir, 'fixtures', 'flops_pre_selector.sv')
ASSERTS_SVH = os.path.join(base_dir, 'common', 'systemVerilog', 'asserts.svh')
MEMORY_IF_DIR = os.path.join(base_dir, 'interfaces', 'memory')

# Three clocks whose periods and units all differ, and one reset per clock, two
# of them with different release counts. This is the TESTBENCH's own clocks:/
# resets:, which is not bound to the design; it exists here only so a design
# authoring nothing still declares SOMETHING to build against and so the
# standalone/period fields below have a project to read defaults from. Every
# block below declares its own clocks:/resets:
# directly: nothing is inferred from connections or containment, and a block's
# declared order - clocks then resets - is what a port list reads, so the
# blocks are authored default-first to keep the emitted order this suite pins.
PROJECT = """yamlFormat: 2
projectName: emitTest
topInstance: top_tb

projectFiles:
    - ../../ip/prj/yaml/ipProject.yaml
    - ../../yaml/top.yaml

clocks:
    clk:     { desc: "the default clock", default: true, period: 1, timeUnit: ns }
    clkSlow: { desc: "a slower, non-commensurate clock", period: 3, timeUnit: ns }
    clkPico: { desc: "a clock declared in a unit other than ns", period: 500, timeUnit: ps }
    ipClk:   { desc: "this assembler's own testbench entry for top_tb's ipClk port, carried down to uIpLeaf by name at every level", period: 7, timeUnit: ns }

resets:
    rst_n:     { desc: "the default reset", default: true, clock: clk }
    rstSlow_n: { desc: "the slow-domain reset", clock: clkSlow, releaseCycles: 5 }
    rstPico_n: { desc: "the pico-domain reset", clock: clkPico }
    ipRst_n:   { desc: "this assembler's own testbench entry for top_tb's ipRst_n port", clock: ipClk }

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

# The child half of the composed fixture: a reusable leaf owned by another
# project whose default clock and reset are named ipClk / ipRst_n. Its own
# derived set is spelled in ITS project (name-else-default), so the assembler
# instantiating it has to bind ipClk / ipRst_n to its own clk / rst_n.
# No topInstance: the assembling project owns every instance.
IP_PROJECT = """yamlFormat: 2
projectName: emitIp

projectFiles:
    - ../../yaml/emitIp.yaml

clocks:
    ipClk: { desc: "the child project's default clock, named nothing the assembler declares", default: true, period: 7, timeUnit: ns }

resets:
    ipRst_n: { desc: "the child project's default reset", default: true, clock: ipClk }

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

IP_DESIGN = """types:
    ipDataT: { width: 8, desc: "payload word" }

structures:
    ipDataSt:
        data: { varType: ipDataT, desc: "payload word" }

interfaces:
    ipDataIf:
        desc: "child IP producer stream"
        interfaceType: push_ack
        structures:
            - { structure: ipDataSt, structureType: data_t }

blocks:
    ipLeaf:
        desc: "reusable producer owned by the child project"
        hasVl: false
        hasMdl: false
        hasTb: false
        hasRtl: true
        clocks:
            ipClk: { }
        resets:
            ipRst_n: { clock: ipClk }
        ports:
            ipOut: { interface: ipDataIf, direction: src }
"""

# The container generates RTL: its instantiation of each child is the emission
# site that has to bind the child's OWN clock and reset port names, and the
# module header and the child binds sit in ONE generated region, so nothing here
# can be patched by hand.
DESIGN = """include:
    - ../ip/yaml/emitIp.yaml

ipParameters:
  constants:
    depth: { value: 8, maxValue: 8, desc: "per-instance depth of the slow producer" }

types:
    dataT: { width: 8, desc: "payload word" }

structures:
    dataSt:
        data: { varType: dataT, desc: "payload word" }

interfaces:
    dataIf:
        desc: "producer to consumer stream"
        interfaceType: push_ack
        structures:
            - { structure: dataSt, structureType: data_t }

blocks:
    # top_tb and dut each declare all four clocks (and the fourth, ipClk, only
    # because uIpLeaf's own port needs a container clock of that literal name
    # to bind to by name match - there is no instance clocks:/resets: map, so
    # a name other than clk/rst_n binds only by being declared under that
    # same name at every level up to the root). Authored default-first so
    # the emitted port list keeps the order this suite pins; emission follows
    # declaration order, not a default-first reordering.
    top_tb:
        desc: "testbench container"
        hasVl: false
        hasMdl: false
        hasTb: false
        hasRtl: false
        clocks:
            clk:     { default: true }
            clkSlow: { }
            clkPico: { }
            ipClk:   { }
        resets:
            rst_n:     { clock: clk }
            rstSlow_n: { clock: clkSlow }
            rstPico_n: { clock: clkPico }
            ipRst_n:   { clock: ipClk }
    dut:
        desc: "container of the leaves"
        hasVl: false
        hasMdl: false
        hasTb: false
        hasRtl: true
        clocks:
            clk:     { default: true }
            clkSlow: { }
            clkPico: { }
            ipClk:   { }
        resets:
            rst_n:     { clock: clk }
            rstSlow_n: { clock: clkSlow }
            rstPico_n: { clock: clkPico }
            ipRst_n:   { clock: ipClk }
    slowProd:
        desc: "producer living wholly in the slow domain, with the slow reset"
        hasVl: true
        hasMdl: true
        hasTb: false
        hasRtl: true
        params: [depth]
        clocks:
            clkSlow: { period: 3, timeUnit: ns }
        resets:
            rstSlow_n: { clock: clkSlow }
    fastProd:
        desc: "producer in three domains carrying a reset in each"
        hasVl: true
        hasMdl: true
        hasTb: false
        hasRtl: true
        clocks:
            clk:     { default: true }
            clkSlow: { period: 3, timeUnit: ns }
            clkPico: { period: 500, timeUnit: ps }
        resets:
            rst_n:     { clock: clk }
            rstSlow_n: { clock: clkSlow }
            rstPico_n: { clock: clkPico }
    cons:
        desc: "consumer reached from both domains, with the default reset"
        hasVl: true
        hasMdl: true
        hasTb: false
        hasRtl: true
        clocks:
            clk:     { default: true }
            clkSlow: { period: 3, timeUnit: ns }
        resets:
            rst_n:     { clock: clk }
            rstSlow_n: { clock: clkSlow }

instances:
    top_tb: { container: top_tb, instanceType: top_tb,   instGroup: top }
    u_dut:  { container: top_tb, instanceType: dut,      instGroup: top }
    uSlow:  { container: dut,    instanceType: slowProd, instGroup: top, variant: slowVariant }
    uFast:  { container: dut,    instanceType: fastProd, instGroup: top }
    uCons:  { container: dut,    instanceType: cons,     instGroup: top }
    uIpLeaf: { container: dut,   instanceType: ipLeaf,   instGroup: top }

connections:
    - { interface: dataIf, src: uSlow, srcport: out, dst: uCons, dstport: slowIn, clock: clkSlow }
    - { interface: dataIf, src: uFast, srcport: out, dst: uCons, dstport: fastIn }
    - { interface: ipDataIf, src: uIpLeaf, srcport: ipOut, dst: uCons, dstport: ipIn }

parameters:
    slowProd:
        slowVariant:
            depth: 8
"""

# The SV wrapper body per block. slowProd is parameterizable, so its body is the
# include-only .svh and a per-variant trampoline top wires the flattened ports
# through to it - a second emission site for the same clock/reset list.
SV_WRAPPER = {'slowProd': 'verif/slowProd_hdl_sv_wrapper.svh',
              'fastProd': 'verif/fastProd_hdl_sv_wrapper.sv',
              'cons': 'verif/cons_hdl_sv_wrapper.sv'}
SV_TRAMPOLINE = 'verif/slowProd_slowVariant_hdl_sv_wrapper.sv'

# Every generated file this suite reads, relative to the fixture root, keyed by
# the arch2code language switch that renders it.
CONTAINER = 'rtl/dut.sv'
# The child project scaffolds and renders through its OWN database, exactly as a
# vendored IP does in tree: the assembler's --newmodule does not scaffold another
# project's files. The standalone build is also what makes the assertion mean
# something - the leaf's port list has to be the same emitted standalone as the
# spelling the assembler binds (a block's boundary is fixed by its own
# declaration alone).
IP_LEAF = 'ip/rtl/ipLeaf.sv'

GENERATED = {
    '--systemVerilog': ['rtl/top_package.sv',
                        'rtl/slowProd.sv', 'rtl/fastProd.sv', 'rtl/cons.sv',
                        CONTAINER,
                        *SV_WRAPPER.values(), SV_TRAMPOLINE],
    '--systemc': ['verif/slowProd_hdl_sc_wrapper.h',
                  'verif/fastProd_hdl_sc_wrapper.h',
                  'verif/cons_hdl_sc_wrapper.h'],
}


# ------------------------------------------------- <block>_regs fixture --
#
# The default reset is deliberately NOT named rst_n and the bus clock is not the
# default clock, so neither name in the handler's emitted text could have come
# from a literal in the template. The bus domain carries its own reset, which is
# the only reset a generated handler or router in that domain can take: neither
# can author a resets: list, so each takes the reset of the clock it carries.
REGS_PROJECT = """yamlFormat: 2
projectName: regsEmit
topInstance: uTop

projectFiles:
    - ../../yaml/shared.yaml
    - ../../yaml/top.yaml

clocks:
    clk:     {{ desc: "the default clock", default: true, period: 1, timeUnit: ns }}{clkSlowDecl}

resets:
    rstMain_n: {{ desc: "the default reset, deliberately not spelled rst_n", default: true, clock: clk }}{rstBusDecl}

dirs:
    root: ../..

instanceGroups:
    top:
        varType: inst_top
        enumPrefix: INST_TOP_

addressObjects:
    memories:  {{ alignment: memsize, sizeRoundUpPowerOf2: true, sortDescending: true }}
    registers: {{ alignment: 8, sortDescending: true }}

fileGeneration:
    layout: hierarchical
    template: $a2c/templates/fileGen/fileGen.py
"""

# The routed leaf carries a fixed-width and a parameterizable register, and a
# fixed-width and a parameterizable firmware-accessible memory, which is what it
# takes to reach every flop-emitting path the handler generator has: the direct
# per-segment register flop, the generate-guarded per-word flop shared by
# parameterizable registers and memories, the two memory access sequences, and
# the APB ready pipeline.
#
# regAccessor, a child of the leaf, reaches the register from the DEFAULT
# domain, so the leaf spans two clocks while its handler spans one - which is
# what separates the handler's own derived set from its owning block's.
REGS_DESIGN = """include:
    - shared.yaml

ipParameters:
    constants:
        CFG_WIDTH: {{ value: 40, maxValue: 64, desc: "per-instance payload width" }}
    types:
        wideT:
            width: CFG_WIDTH
            maxBitwidth: 64
            desc: "parameterizable payload word"

constants:
    TBL_WORDS: {{ value: 8, desc: "memory wordlines" }}

types:
    memAddrT: {{ width: 3, desc: "memory address" }}

structures:
    memAddrSt:
        address: {{ varType: memAddrT, generator: address, desc: "memory address" }}
    memSt:
        data: {{ varType: wideT, generator: memory, desc: "parameterizable memory payload" }}
    fixedMemSt:
        data: {{ varType: cfgT, generator: memory, desc: "fixed-width memory payload" }}
    wideRegSt:
        value: {{ varType: wideT, generator: register, desc: "parameterizable register payload" }}

blocks:
{blocks}
instances:
    uTop:         {{ container: top, instanceType: top }}
    uCPU:         {{ container: top, instanceType: cpu }}
    uAPBDecode:   {{ container: top, instanceType: apbDecode{routerMap} }}
    uLeafA:       {{ container: top, instanceType: leafA, addressGroup: top, variant: wide{leafMap} }}
    uRegAccessor: {{ container: leafA, instanceType: regAccessor }}

connections:
    - {{ interface: apbReg, src: uCPU, dst: uAPBDecode{feed_clock} }}

registers:
    - {{ register: cfgA, regType: rw, block: leafA, structure: cfgRegSt, desc: "leafA fixed-width configuration" }}
    - {{ register: cfgWide, regType: rw, block: leafA, structure: wideRegSt, desc: "leafA parameterizable configuration" }}

memories:
    - {{ memory: tbl, block: leafA, structure: memSt, addressStruct: memAddrSt, wordLines: TBL_WORDS, ports: [p], regAccess: true, desc: "leafA parameterizable table"{memClock} }}
    - {{ memory: tblFixed, block: leafA, structure: fixedMemSt, addressStruct: memAddrSt, wordLines: TBL_WORDS, ports: [p], regAccess: true, desc: "leafA fixed-width table"{memClock} }}

registerConnections:
    - {{ register: cfgA, block: leafA, instance: uRegAccessor }}

parameters:
    leafA:
        wide:
            CFG_WIDTH: 40
"""

REGS_HANDLER = 'rtl/leafA_regs.sv'
REGS_LEAF = 'rtl/leafA.sv'
# The generated router of the same decode tree. It is a second generator
# (templates/systemVerilog/regBusDecodeModule.py) reading the same bus domain, and
# its own emission site for every flop in the dispatch path.
REGS_ROUTER = 'rtl/apbDecode.sv'
# The container instantiating both, whose binds carry each module's own port
# names onto the bus nets.
REGS_CONTAINER = 'rtl/top.sv'


# --------------------------------------------------- clk-member fixture --
#
# Standalone and connection-free, so no cross-project name resolution can add
# `clk` to a block's set behind the fixture's back. The default clock is not
# named `clk`; the leaf authors `clk` as its SECOND clock (see
# check_alias_clk_member_not_first_skips_alias).
CLK_MEMBER_PROJECT = """yamlFormat: 2
projectName: clkMember
topInstance: leaf

projectFiles:
    - ../../yaml/top.yaml

clocks:
    mainClk: { desc: "default clock, not named clk", default: true, period: 1, timeUnit: ns }
    clk: { desc: "non-default clock literally named clk", period: 2, timeUnit: ns }

resets:
    rst_n:      { desc: "the default reset, clk domain", default: true, clock: mainClk }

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

CLK_MEMBER_DESIGN = """blocks:
    leaf:
        desc: "leaf carrying the default clock plus a second clock literally named clk, not first in canonical order"
        hasVl: false
        hasMdl: false
        hasTb: false
        hasRtl: true
        clocks:
            mainClk: { default: true }
            clk: { }
    periphLeaf:
        desc: "leaf wholly in the periphClk domain, so its alias pins a clock value DIFFERENT from leaf's own domain"
        hasVl: false
        hasMdl: false
        hasTb: false
        hasRtl: true
        clocks:
            periphClk: { }
        resets:
            periphRst_n: { clock: periphClk }

instances:
    leaf: { container: leaf, instanceType: leaf, instGroup: top }
"""

CLK_MEMBER_LEAF = 'rtl/leaf.sv'
CLK_MEMBER_PERIPH_LEAF = 'rtl/periphLeaf.sv'

# A hasVl leaf with one clock, an explicitly empty resets: {} (opting out of
# the derived reset, not merely omitting resets:), and no ports at all - the
# shape in which the constructor's bfm and reset initialiser sections are
# both empty and only the clock section has anything to say. topBlock itself
# declares no clocks:/resets:, so it derives the implicit clk/rst_n the
# testbench binds to.
NO_RESET_PROJECT = """yamlFormat: 2
projectName: noResetCtorInit
topInstance: topInst

projectFiles:
    - ../../yaml/top.yaml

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

NO_RESET_DESIGN = """blocks:
    topBlock:
        desc: "container for bareLeaf"
        hasVl: false
        hasMdl: false
        hasTb: false
        hasRtl: true
    bareLeaf:
        desc: "hasVl leaf with a clock, no resets, and no ports"
        hasVl: true
        hasMdl: true
        hasTb: false
        hasRtl: true
        clocks:
            clk: { }
        resets: { }

instances:
    topInst:  { container: topBlock, instanceType: topBlock, instGroup: top }
    uBareLeaf: { container: topBlock, instanceType: bareLeaf, instGroup: top }
"""

NO_RESET_WRAPPER = 'verif/bareLeaf_hdl_sc_wrapper.h'


def _arch2code(*args, cwd):
    env = os.environ.copy()
    env['NO_COLOR'] = '1'
    return subprocess.run([sys.executable, ARCH2CODE, *args],
                          capture_output=True, text=True, timeout=300,
                          cwd=cwd, env=env)


def _generate():
    """Build the fixture, scaffold it, render every file this suite reads.

    Returns (fixture_dir, {relative path: emitted text}).
    """
    fixture = tempfile.mkdtemp(prefix='clkemit_')
    try:
        os.makedirs(os.path.join(fixture, 'prj', 'yaml'))
        os.makedirs(os.path.join(fixture, 'yaml'))
        os.makedirs(os.path.join(fixture, 'ip', 'prj', 'yaml'))
        os.makedirs(os.path.join(fixture, 'ip', 'yaml'))
        with open(os.path.join(fixture, 'prj', 'yaml', 'project.yaml'), 'w') as f:
            f.write(PROJECT)
        with open(os.path.join(fixture, 'yaml', 'top.yaml'), 'w') as f:
            f.write(DESIGN)
        with open(os.path.join(fixture, 'ip', 'prj', 'yaml', 'ipProject.yaml'), 'w') as f:
            f.write(IP_PROJECT)
        with open(os.path.join(fixture, 'ip', 'yaml', 'emitIp.yaml'), 'w') as f:
            f.write(IP_DESIGN)

        db = os.path.join(fixture, 'emit.db')
        built = _arch2code('--yaml', os.path.join(fixture, 'prj', 'yaml', 'project.yaml'),
                           '--db', db, cwd=fixture)
        if built.returncode != 0:
            raise AssertionError(f"database build failed:\n{built.stdout}\n{built.stderr}")
        # --newmodule scaffolds the files; it does not fill the generated regions.
        made = _arch2code('--db', db, '-r', '--newmodule', cwd=fixture)
        if made.returncode != 0:
            raise AssertionError(f"newmodule failed:\n{made.stdout}\n{made.stderr}")

        ipDb = os.path.join(fixture, 'ip', 'emitIp.db')
        ipBuilt = _arch2code('--yaml', os.path.join(fixture, 'ip', 'prj', 'yaml',
                                                    'ipProject.yaml'),
                             '--db', ipDb, cwd=fixture)
        if ipBuilt.returncode != 0:
            raise AssertionError(
                f"child project build failed:\n{ipBuilt.stdout}\n{ipBuilt.stderr}")
        ipMade = _arch2code('--db', ipDb, '-r', '--newmodule', cwd=fixture)
        if ipMade.returncode != 0:
            raise AssertionError(
                f"child project newmodule failed:\n{ipMade.stdout}\n{ipMade.stderr}")

        emitted = dict()
        for switch, paths in GENERATED.items():
            for rel in paths:
                gen = _arch2code('--db', db, '-r', switch,
                                 '--file', os.path.join(fixture, rel), cwd=fixture)
                if gen.returncode != 0:
                    raise AssertionError(
                        f"generating {rel} failed:\n{gen.stdout}\n{gen.stderr}")
                with open(os.path.join(fixture, rel)) as f:
                    emitted[rel] = f.read()
        for rel in ('ip/rtl/emitIp_package.sv', IP_LEAF):
            gen = _arch2code('--db', ipDb, '-r', '--systemVerilog',
                             '--file', os.path.join(fixture, rel), cwd=fixture)
            if gen.returncode != 0:
                raise AssertionError(
                    f"generating {rel} failed:\n{gen.stdout}\n{gen.stderr}")
            with open(os.path.join(fixture, rel)) as f:
                emitted[rel] = f.read()
        return fixture, emitted
    except BaseException:
        remove_tree(fixture)
        raise


def _build_regs(feed_clock, router_clocks=None, memories_off_bus=False):
    """Write the register-handler fixture and attempt its database build.

    feed_clock is the clock authored on the register-bus feed, or None to leave
    it unstated so the decode tree falls to the project default. router_clocks is
    an authored `clocks:` list on the ROUTER block, which is additive and so is
    the one way ordinary YAML can widen a router past its bus domain.
    memories_off_bus, only meaningful with feed_clock set, leaves the memories'
    own clock: unstated so both fall to leafA's default clk instead of the bus
    clock.

    The build result is RETURNED rather than asserted, so a case can require the
    build to fail.

    Returns (fixture_dir, db path, database build result).
    """
    fixture = tempfile.mkdtemp(prefix='regsemit_')
    try:
        os.makedirs(os.path.join(fixture, 'prj', 'yaml'))
        os.makedirs(os.path.join(fixture, 'yaml'))
        # The short list form admits only one clock (a multi-clock block has
        # nowhere to mark the default); more than one entry needs the
        # mapping form, with the first marked default so the block builds at all.
        if router_clocks and len(router_clocks) > 1:
            routerLines = '        clocks:\n' + ''.join(
                f"            {c}: {{ default: true }}\n" if i == 0 else f"            {c}: {{ }}\n"
                for i, c in enumerate(router_clocks))
        elif router_clocks:
            routerLines = f"        clocks: [{', '.join(router_clocks)}]\n"
        else:
            routerLines = ''
        # 'top' also declares leafA's own reset name (rstMain_n), so uLeafA's
        # non-rst_n-named reset binds by name match with no instance map. In the
        # non-default-domain case 'top' additionally declares the bus clock and
        # its own reset (a container clock exists only where some block declares
        # it): the router's instance map binds onto it directly, and leafA's
        # registerPorts: entry names it as the register port's own clock, with
        # leafA declaring that same clock itself and an instance
        # map placing it on the same container net as the router.
        # 'top' also declares clkSlow whenever the router's OWN extra clocks:
        # name it (router_clocks), independently of feed_clock: a router
        # declaring clkSlow needs a container clock of that name to bind to by
        # name match, or it is a plain unbound-clock error rather than the
        # single-domain-router rejection these cases are actually testing.
        needsClkSlow = bool(feed_clock) or 'clkSlow' in (router_clocks or [])
        if needsClkSlow:
            topLines = ('        clocks:\n'
                        '            clk:     { default: true }\n'
                        '            clkSlow: { }\n'
                        '        resets:\n'
                        '            rst_n:     { default: true }\n'
                        '            rstMain_n: { }\n'
                        '            rstBus_n:  { clock: clkSlow }\n')
        else:
            topLines = ('        resets:\n'
                        '            rst_n:     { default: true }\n'
                        '            rstMain_n: { }\n')
        if feed_clock:
            leafClockLines = ('        clocks:\n'
                             '            clk: { default: true }\n'
                             f'            {feed_clock}: {{ }}\n'
                             '        resets:\n'
                             '            rstMain_n: { clock: clk }\n'
                             f'            rstBus_n:  {{ clock: {feed_clock} }}\n')
            leafPortExtra = f', clock: {feed_clock}, reset: rstBus_n'
            routerMap = f", clocks: {{ clk: {feed_clock} }}, resets: {{ rst_n: rstBus_n }}"
            leafMap = ''
            # The memories are regAccess (firmware-only, reached through the
            # generated handler); a memory's own clock: is otherwise the owning
            # block's default. Declaring it on the bus clock directly
            # keeps the handler and its memories in one domain; leaving clock:
            # unstated (memories_off_bus) puts them on leafA's own default clk.
            memClock = '' if memories_off_bus else f", clock: {feed_clock}"
        else:
            leafClockLines = ('        clocks:\n'
                             '            clk: { }\n'
                             '        resets:\n'
                             '            rstMain_n: { clock: clk }\n')
            leafPortExtra = ''
            # A router whose FIRST (so default, absent an explicit mark - here
            # each of router_clocks bar the first is marked default: true only
            # via routerLines' own construction) declared clock is clkSlow gets
            # no name match for its own implicit rst_n against 'top's rst_n (on
            # clk): only an explicit map reaches rstBus_n instead. This is
            # authoring a router on a non-default clock, the same shape a real
            # design uses, not a fixture artifact these two rejection cases
            # need to avoid.
            # leafA (a reusable IP, registerPorts: unstated here) takes its own
            # default clock, 'clk'; when the router's own bus clock is clkSlow
            # instead, leafA's instance needs the same explicit map, or its
            # register port genuinely sits in a different domain than the
            # router's bus - a real mismatch these two cases are not
            # testing.
            if router_clocks and router_clocks[0] == 'clkSlow':
                routerMap = ", resets: { rst_n: rstBus_n }"
                leafMap = ", clocks: { clk: clkSlow }, resets: { rstMain_n: rstBus_n }"
            else:
                routerMap = ''
                leafMap = ''
            memClock = ''
        blocks = (render_plain_block('top', extra_block_lines=topLines) + render_plain_block('cpu')
                  + render_router('apbDecode', 'top', extra_block_lines=routerLines)
                  + render_leaf('leafA',
                                extra_block_lines='        params: [CFG_WIDTH]\n' + leafClockLines,
                                port_extra=leafPortExtra)
                  + render_plain_block('regAccessor'))
        with open(os.path.join(fixture, 'yaml', 'shared.yaml'), 'w') as f:
            f.write(APB_PREAMBLE)
        with open(os.path.join(fixture, 'yaml', 'top.yaml'), 'w') as f:
            # The feed connection itself states no clock:: 'cpu' stays on the
            # default clock (each end takes its own default
            # independently), and the router's instance map alone is what puts
            # the bus in a non-default domain - a connection clock: states the
            # SAME container clock for both ends, which 'cpu' and the bus would
            # not agree on here, and is not what this fixture is testing.
            f.write(REGS_DESIGN.format(blocks=blocks, feed_clock="", routerMap=routerMap,
                                       memClock=memClock, leafMap=leafMap))
        with open(os.path.join(fixture, 'prj', 'yaml', 'project.yaml'), 'w') as f:
            # 'top' only declares clkSlow (and thus needs a testbench binding
            # for it) when needsClkSlow says so; the testbench declares it
            # to match, never unconditionally.
            clkSlowDecl = ('\n    clkSlow: { desc: "the register-bus clock", period: 3, timeUnit: ns }'
                          if needsClkSlow else '')
            rstBusDecl = ('\n    rstBus_n:  { desc: "the register-bus reset, the only one in the bus domain", clock: clkSlow }'
                         if needsClkSlow else '')
            f.write(REGS_PROJECT.format(clkSlowDecl=clkSlowDecl, rstBusDecl=rstBusDecl))

        db = os.path.join(fixture, 'regs.db')
        built = _arch2code('--yaml', os.path.join(fixture, 'prj', 'yaml', 'project.yaml'),
                           '--db', db, cwd=fixture)
        return fixture, db, built
    except BaseException:
        remove_tree(fixture)
        raise


def _generate_regs(feed_clock, memories_off_bus=False):
    """Build the register-handler fixture and render the handler and its leaf.

    Returns (fixture_dir, {relative path: emitted text}).
    """
    fixture, db, built = _build_regs(feed_clock, memories_off_bus=memories_off_bus)
    if built.returncode != 0:
        raise AssertionError(f"database build failed:\n{built.stdout}\n{built.stderr}")
    made = _arch2code('--db', db, '-r', '--newmodule', cwd=fixture)
    if made.returncode != 0:
        raise AssertionError(f"newmodule failed:\n{made.stdout}\n{made.stderr}")

    emitted = dict()
    for rel in ('rtl/top_package.sv', REGS_LEAF, REGS_HANDLER, REGS_ROUTER,
                REGS_CONTAINER):
        gen = _arch2code('--db', db, '-r', '--systemVerilog',
                         '--file', os.path.join(fixture, rel), cwd=fixture)
        if gen.returncode != 0:
            raise AssertionError(f"generating {rel} failed:\n{gen.stdout}\n{gen.stderr}")
        with open(os.path.join(fixture, rel)) as f:
            emitted[rel] = f.read()
    return fixture, emitted


def _generate_clk_member(project=CLK_MEMBER_PROJECT, design=CLK_MEMBER_DESIGN,
                         files=(CLK_MEMBER_LEAF, CLK_MEMBER_PERIPH_LEAF),
                         switch='--systemVerilog', prefix='clkmember_',
                         db_name='clkmember.db'):
    """Build a fixture and render the given files.

    Returns (fixture_dir, {relative path: emitted text}).
    """
    fixture = tempfile.mkdtemp(prefix=prefix)
    try:
        os.makedirs(os.path.join(fixture, 'prj', 'yaml'))
        os.makedirs(os.path.join(fixture, 'yaml'))
        with open(os.path.join(fixture, 'prj', 'yaml', 'project.yaml'), 'w') as f:
            f.write(project)
        with open(os.path.join(fixture, 'yaml', 'top.yaml'), 'w') as f:
            f.write(design)

        db = os.path.join(fixture, db_name)
        built = _arch2code('--yaml', os.path.join(fixture, 'prj', 'yaml', 'project.yaml'),
                           '--db', db, cwd=fixture)
        if built.returncode != 0:
            raise AssertionError(f"database build failed:\n{built.stdout}\n{built.stderr}")
        made = _arch2code('--db', db, '-r', '--newmodule', cwd=fixture)
        if made.returncode != 0:
            raise AssertionError(f"newmodule failed:\n{made.stdout}\n{made.stderr}")

        emitted = dict()
        for rel in files:
            gen = _arch2code('--db', db, '-r', switch,
                             '--file', os.path.join(fixture, rel), cwd=fixture)
            if gen.returncode != 0:
                raise AssertionError(f"generating {rel} failed:\n{gen.stdout}\n{gen.stderr}")
            with open(os.path.join(fixture, rel)) as f:
                emitted[rel] = f.read()
        return fixture, emitted
    except BaseException:
        remove_tree(fixture)
        raise


def _run_case(label, fn):
    try:
        ok = fn()
    except Exception as exc:
        print(f"FAIL: {label}: {exc}")
        return False
    print(f"{'PASS' if ok else 'FAIL'}: {label}")
    return ok


def _bfm(port):
    return sc_hdl_member_names(port)[1]


def _expect(text, needle, why, where):
    if needle not in text:
        raise AssertionError(f"{where} does not contain {needle!r}: {why}")
    return True


def _refute(text, needle, why, where):
    if needle in text:
        raise AssertionError(f"{where} contains {needle!r}: {why}")
    return True


# The two port styles, as DISJOINT patterns, so a case written for one cannot be
# satisfied by the other - a pattern admitting both would stop detecting a
# generator that adopted the wrong style, which is the confusion these two exist
# to catch. JOINED requires at least one comma; PER_LINE requires exactly one
# name. Every block holds at least one clock (the derivation floor) and at least
# one reset (one per clock it carries, or the list it authored), so the joined form
# always carries a comma and the two patterns can never both match the same port
# list. A flattened interface port matches neither: it always names a type.
JOINED_INPUT = re.compile(r'^input [A-Za-z_]\w*(?:, [A-Za-z_]\w*)+$')
PER_LINE_INPUT = re.compile(r'^input [A-Za-z_]\w*,?$')


def _strip(text):
    return [line.strip() for line in text.splitlines()]


# The two readers below are named for the GENERATOR whose style they enforce, not
# for the kind of module it emits. Neither is a rule about RTL modules or about
# SystemVerilog: `<block>_regs` is an RTL module declaring one clock/reset per
# line (templates/systemVerilog/moduleRegs.py), which the block-module reader
# would reject as wrongly styled.

def _block_module_input_line(text, where):
    """The one joined clock/reset `input` of a block module port list.

    The block module generator (intf_gen_utils.sv_clock_reset_input) joins them,
    and that is what this enforces - for that generator's output only."""
    joined = [line for line in _strip(text) if JOINED_INPUT.match(line)]
    perLine = [line for line in _strip(text) if PER_LINE_INPUT.match(line)]
    if perLine:
        raise AssertionError(
            f"{where} declares clocks/resets one per line ({perLine}); the block "
            f"module generator joins them onto one `input`")
    if len(joined) != 1:
        raise AssertionError(
            f"{where} has {len(joined)} joined `input` declarations, expected "
            f"exactly one ({joined})")
    return joined[0]


def _sv_wrapper_input_lines(text, where):
    """The per-line clock/reset `input` declarations of a verilated SV wrapper.

    The wrapper generator (intf_gen_utils.sv_clock_reset_input_lines) declares one
    per line, and that is what this enforces - for that generator's output only.
    Returned verbatim, commas included, so the trailing-comma placement that
    makes the port list legal SystemVerilog is part of what is asserted."""
    joined = [line for line in _strip(text) if JOINED_INPUT.match(line)]
    perLine = [line for line in _strip(text) if PER_LINE_INPUT.match(line)]
    if joined:
        raise AssertionError(
            f"{where} joins clocks/resets onto one `input` ({joined}); the "
            f"verilated SV wrapper generator declares them one per line")
    if not perLine:
        raise AssertionError(f"{where} declares no clock/reset `input` at all")
    return perLine


def _names(declarations):
    """The port names of either style, so the two can be compared for content."""
    return [word.strip(',') for line in declarations
            for word in line.removeprefix('input ').split(', ')]


# A child instantiation head: a module name, an optional parameter override list,
# the instance name, then the open paren the bind list follows.
_INSTANCE_HEAD = re.compile(r'^(\w+)\s+(?:#\(.*\)\s+)?(\w+) \($')
_BIND = re.compile(r'^\.(\w+) \((\w+)\)$')


def _instance_binds(text, where):
    """{instance name: [(port, signal), ...]} for every child instantiation.

    In emitted order and covering EVERY bind, interface binds included, so a case
    can assert both the clock/reset names and that they are the last ones - the
    order the child's port list declares them in."""
    binds = dict()
    current = None
    for line in _strip(text):
        head = _INSTANCE_HEAD.match(line)
        if head:
            current = head.group(2)
            binds[current] = list()
        elif current is not None:
            if line == ');':
                current = None
            elif line:
                bind = _BIND.match(line.rstrip(','))
                if not bind:
                    raise AssertionError(
                        f"{where} binds {line!r} on instance {current}, which is "
                        f"not a `.port (signal)` bind")
                binds[current].append(bind.groups())
    if not binds:
        raise AssertionError(f"{where} instantiates nothing at all")
    return binds


def _assert_instance_tail(binds, where, expected):
    """Each named instance's LAST binds are exactly the expected clock/reset pairs.

    Asserted as a tail rather than by searching, so an emitter that also emitted
    a fixed `.clk`/`.rst_n` literal, or that put the clock/reset binds somewhere other than
    the end of the list, fails."""
    for instance, tail in expected.items():
        found = binds[instance][-len(tail):]
        if found != tail:
            raise AssertionError(
                f"{where} instance {instance} ends its bind list with {found}, "
                f"expected {tail}")
        if len(binds[instance]) != len(set(binds[instance])):
            raise AssertionError(
                f"{where} instance {instance} binds something twice: "
                f"{binds[instance]}")
    return True


# ------------------------------------------------------------ port lists --

def check_non_default_domain_port_list(emitted):
    """A leaf wholly in the slow domain names neither clk nor rst_n.

    The declared name is the emitted port name verbatim, so a block that no
    default-domain connection touches must not also carry the default clock."""
    line = _block_module_input_line(emitted['rtl/slowProd.sv'], 'slowProd module')
    if line != 'input clkSlow, rstSlow_n':
        raise AssertionError(f"slowProd port list is {line!r}, expected "
                             f"'input clkSlow, rstSlow_n'")
    return True


def check_multi_domain_port_list(emitted):
    """Three clocks and three resets on one `input`, clocks first, canonical order.

    Canonical order is the declaring project's declaration order with the default
    first, which is a churn-avoidance contract: a set-iteration order would
    reshuffle port lists on unrelated edits. The block authors its resets: in that
    same order, so what this pins is the CLOCKS-then-RESETS grouping and the
    absence of any interleaving."""
    line = _block_module_input_line(emitted['rtl/fastProd.sv'], 'fastProd module')
    if line != 'input clk, clkSlow, clkPico, rst_n, rstSlow_n, rstPico_n':
        raise AssertionError(
            f"fastProd port list is {line!r}, expected "
            f"'input clk, clkSlow, clkPico, rst_n, rstSlow_n, rstPico_n'")
    return True


def check_two_clock_port_list(emitted):
    """A block reached from two domains carries both clocks and BOTH resets.

    cons declares clk and clkSlow with one reset on each; the port list carries
    all four, clocks first."""
    line = _block_module_input_line(emitted['rtl/cons.sv'], 'cons module')
    if line != 'input clk, clkSlow, rst_n, rstSlow_n':
        raise AssertionError(f"cons port list is {line!r}, expected "
                             f"'input clk, clkSlow, rst_n, rstSlow_n'")
    return True


# -------------------------------------------------- default-domain alias --

def _generated_region(text, where):
    """The text of the moduleInterfacesInstances generated region alone.

    The alias is asserted to sit INSIDE this region, not merely anywhere in the
    file, so a hand-edit of the user region could never satisfy the case."""
    begin = text.find('GENERATED_CODE_BEGIN --template=moduleInterfacesInstances')
    end = text.find('GENERATED_CODE_END', begin)
    if begin == -1 or end == -1:
        raise AssertionError(f"{where} has no moduleInterfacesInstances generated region")
    return text[begin:end]


def check_alias_non_default_domain(emitted):
    """A leaf wholly in the slow domain aliases both clk and rst_n, inside the
    generated region, onto its own resolved clock and reset.

    slowProd's port list names neither clk nor rst_n, so this is the shape that
    proves the alias exists at all: without it, slowProd's hand-written RTL
    could not use the bare flop macro family."""
    text = emitted['rtl/slowProd.sv']
    region = _generated_region(text, 'slowProd module')
    for line in ('wire clk = clkSlow;', 'wire rst_n = rstSlow_n;'):
        _expect(region, line, "the alias names slowProd's own clock/reset",
                'slowProd generated region')
    return True


def check_alias_absent_default_domain(emitted):
    """A block already carrying clk and rst_n as members gets no alias at all.

    fastProd's set is [clk, clkSlow, clkPico] / [rst_n, rstSlow_n, rstPico_n],
    so both names are already real ports; an alias here would redeclare them."""
    text = emitted['rtl/fastProd.sv']
    _refute(text, 'wire clk =', 'fastProd already declares a port named clk',
            'fastProd module')
    _refute(text, 'wire rst_n =', 'fastProd already declares a port named rst_n',
            'fastProd module')
    return True


def check_alias_absent_multi_domain_clk_first(emitted):
    """A multi-domain block whose FIRST clock is clk emits no clk alias.

    cons's set is [clk, clkSlow] / [rst_n, rstSlow_n]; clk and rst_n are both
    already members, so neither alias line belongs here."""
    text = emitted['rtl/cons.sv']
    _refute(text, 'wire clk =', 'cons already declares a port named clk',
            'cons module')
    _refute(text, 'wire rst_n =', 'cons already declares a port named rst_n',
            'cons module')
    return True


def check_alias_reset_independent_of_clock(emitted):
    """The two alias decisions are independent: leafA's default reset is
    rstMain_n, not rst_n, while its clock IS named clk.

    So leafA aliases rst_n onto rstMain_n and emits no clk alias at all - proof
    that a project renaming only its reset does not also trigger a clock alias,
    and vice versa."""
    text = emitted[REGS_LEAF]
    region = _generated_region(text, 'leafA module')
    _expect(region, 'wire rst_n = rstMain_n;',
            "leafA's default reset is rstMain_n, not rst_n", 'leafA generated region')
    _refute(text, 'wire clk =', 'leafA already declares a port named clk',
            'leafA module')
    return True


def check_alias_clk_member_not_first_skips_alias(emitted):
    """A clock literally named `clk` skips the alias wherever it sits in the set.

    clkMember's leaf carries mainClk (the project's default, canonically first)
    then clk (authored second), so a rule keyed on POSITION rather than
    MEMBERSHIP would wrongly alias over the block's own clk port."""
    text = emitted[CLK_MEMBER_LEAF]
    _refute(text, 'wire clk =',
            "the leaf already declares a port named clk, even though it is "
            "not the block's first clock", 'clkMember leaf module')
    return True


def check_alias_value_is_not_a_shared_literal(emitted):
    """The alias RHS is the block's OWN clock/reset, not a fixed spelling that
    happens to satisfy every fixture.

    periphLeaf's only clock is periphClk, a name no other fixture's alias uses,
    so this is what pins the RHS to a per-block lookup rather than a literal
    that coincidentally matches slowProd's clkSlow everywhere else."""
    text = emitted[CLK_MEMBER_PERIPH_LEAF]
    region = _generated_region(text, 'periphLeaf module')
    for line in ('wire clk = periphClk;', 'wire rst_n = periphRst_n;'):
        _expect(region, line, "the alias names periphLeaf's own clock/reset",
                'periphLeaf generated region')
    return True


def _ctor_init_list(text, blockname, where):
    """The member-initialiser list text of the generated SC wrapper
    constructor, from the ':' after the parameter list through the line
    before the constructor body's opening brace."""
    marker = f"{blockname}_hdl_sc_wrapper(sc_module_name modulename"
    start = text.find(marker)
    if start == -1:
        raise AssertionError(f"{where} has no {blockname}_hdl_sc_wrapper constructor")
    colon = text.find(':', start)
    brace = text.find('\n    {', colon)
    if colon == -1 or brace == -1:
        raise AssertionError(f"{where} constructor has no initialiser list")
    return text[colon + 1:brace]


def check_ctor_init_no_stray_comma(emitted):
    """A hasVl block with a clock but no resets and no ports must not render a
    bare ',' element in the constructor's member-initialiser list."""
    text = emitted[NO_RESET_WRAPPER]
    init = _ctor_init_list(text, 'bareLeaf', 'bareLeaf SC wrapper')
    lines = [line for line in _strip(init) if line]
    if any(line == ',' for line in lines):
        raise AssertionError(
            f"bareLeaf constructor init list has a bare ',' element: {lines}")
    return True


# ------------------------------------------------------ container binds --

def check_container_port_list(emitted):
    """The container declares its own complete set: nothing is inferred from
    its children, so 'dut' carries clkSlow, clkPico and
    ipClk only because it declares them itself - the same as any leaf.

    This is what makes every bind below legal: a bound signal has to be a port
    of the container itself. ipClk / ipRst_n are declared here under the SAME
    names uIpLeaf's own module uses, which is what lets that instance bind by
    plain name match with no instance map."""
    line = _block_module_input_line(emitted[CONTAINER], 'dut module')
    expected = 'input clk, clkSlow, clkPico, ipClk, rst_n, rstSlow_n, rstPico_n, ipRst_n'
    if line != expected:
        raise AssertionError(f"dut port list is {line!r}, expected {expected!r}")
    return True


def check_container_binds_child_port_names(emitted):
    """A container binds each child's OWN clock and reset port names.

    uSlow's module declares clkSlow and rstSlow_n and nothing else, so a
    literal `.clk`/`.rst_n` ending every instantiation would name ports that
    child does not have - RTL that does not elaborate. uFast is
    the shape that pins the ORDER and the CARDINALITY together: three clocks then
    three resets, position for position against its port list, so dropping the
    resets or emitting them before the clocks is visible."""
    binds = _instance_binds(emitted[CONTAINER], 'dut module')
    return _assert_instance_tail(binds, 'dut module', {
        'uSlow': [('clkSlow', 'clkSlow'), ('rstSlow_n', 'rstSlow_n')],
        'uFast': [('clk', 'clk'), ('clkSlow', 'clkSlow'), ('clkPico', 'clkPico'),
                  ('rst_n', 'rst_n'), ('rstSlow_n', 'rstSlow_n'),
                  ('rstPico_n', 'rstPico_n')],
        'uCons': [('clk', 'clk'), ('clkSlow', 'clkSlow'), ('rst_n', 'rst_n'),
                  ('rstSlow_n', 'rstSlow_n')],
    })


def check_container_binds_are_the_child_port_lists(emitted):
    """Every bind names a port the child module actually declares, in its order.

    The two texts come from two separate generator runs over the same block, so
    comparing them is what pins the contract rather than restating one literal
    twice: the child's port list is the authority and the bind list has to be it,
    name for name and position for position."""
    binds = _instance_binds(emitted[CONTAINER], 'dut module')
    for instance, block in (('uSlow', 'slowProd'), ('uFast', 'fastProd'),
                            ('uCons', 'cons')):
        ports = _names([_block_module_input_line(emitted[f'rtl/{block}.sv'],
                                                 f'{block} module')])
        bound = [port for port, _signal in binds[instance][-len(ports):]]
        if bound != ports:
            raise AssertionError(
                f"dut binds {bound} on {instance} but {block} declares {ports}; "
                f"a bind naming a port the child does not have is an elaboration "
                f"error")
    return True


def check_container_binds_foreign_child(emitted):
    """A container binds a vendored child's own clock/reset port names by
    plain name match, the same as any other instance (there is no instance
    clocks:/resets: map, so a name other than clk/rst_n binds only by the
    container declaring a clock or reset of that same name itself - see
    check_container_port_list). ipLeaf's port list is spelled in the clocks
    emitIp declares; the container declares a clock and a reset of those same
    two names, so the two sides read identically here, unlike a differently-
    named cross-project rebind, which needs an instance map."""
    line = _block_module_input_line(emitted[IP_LEAF], 'ipLeaf module')
    if line != 'input ipClk, ipRst_n':
        raise AssertionError(f"ipLeaf port list is {line!r}, expected "
                             f"'input ipClk, ipRst_n'")
    binds = _instance_binds(emitted[CONTAINER], 'dut module')
    return _assert_instance_tail(binds, 'dut module', {
        'uIpLeaf': [('ipClk', 'ipClk'), ('ipRst_n', 'ipRst_n')],
    })


def check_container_binds_no_literal_clk(emitted):
    """No instantiation in the container binds a literal `.clk`/`.rst_n` pair
    that the child does not declare.

    uSlow and uIpLeaf have no port named clk or rst_n, so either name anywhere in
    those two bind lists binds a port the child lacks. Stated as a refutation so
    an emitter cannot satisfy the tail assertions above by appending fixed
    `.clk`/`.rst_n` literals after them."""
    binds = _instance_binds(emitted[CONTAINER], 'dut module')
    for instance in ('uSlow', 'uIpLeaf'):
        stale = [bind for bind in binds[instance] if bind[0] in ('clk', 'rst_n')]
        if stale:
            raise AssertionError(
                f"dut binds {stale} on {instance}, which declares no such port")
    return True


def check_wrapper_port_list_matches_module(emitted):
    """The verilated SV wrapper reconstructs the DUT, so its clock/reset port
    list must be the DUT's, name for name and position for position.

    Same list, different local style: the module joins, the wrapper declares one
    per line. Only the names and their order have to agree."""
    for block, wrap in SV_WRAPPER.items():
        module = _names([_block_module_input_line(emitted[f'rtl/{block}.sv'],
                                            f'{block} module')])
        wrapper = _names(_sv_wrapper_input_lines(emitted[wrap], f'{block} SV wrapper'))
        if module != wrapper:
            raise AssertionError(
                f"{block}: the module declares {module} but its wrapper declares "
                f"{wrapper}; the wrapper drives the module, so a mismatch is an "
                f"unbound port")
    return True


def check_wrapper_keeps_per_line_style(emitted):
    """The verilated SV wrapper declares one clock/reset per line, verbatim.

    This is the wrapper generator's own style. The ordering rule is shared with the RTL module port list; the spelling is not."""
    expected = {'slowProd': ['input clkSlow,', 'input rstSlow_n'],
                'fastProd': ['input clk,', 'input clkSlow,', 'input clkPico,',
                             'input rst_n,', 'input rstSlow_n,',
                             'input rstPico_n'],
                'cons': ['input clk,', 'input clkSlow,', 'input rst_n,',
                         'input rstSlow_n']}
    for block, lines in expected.items():
        found = _sv_wrapper_input_lines(emitted[SV_WRAPPER[block]],
                                 f'{block} SV wrapper')
        if found != lines:
            raise AssertionError(
                f"{block} SV wrapper declares {found}, expected {lines}")
    return True


def check_wrapper_dut_bindings(emitted):
    """The wrapper binds every clock and reset it declares, in the same order.
    The X/Z checkers bind only their port's own domain, so their lines are
    left out."""
    expected = {'slowProd': ['.clkSlow(clkSlow)', '.rstSlow_n(rstSlow_n)'],
                'fastProd': ['.clk(clk)', '.clkSlow(clkSlow)', '.clkPico(clkPico)',
                             '.rst_n(rst_n)', '.rstSlow_n(rstSlow_n)',
                             '.rstPico_n(rstPico_n)'],
                'cons': ['.clk(clk)', '.clkSlow(clkSlow)', '.rst_n(rst_n)',
                         '.rstSlow_n(rstSlow_n)']}
    for block, binds in expected.items():
        text = '\n'.join(line for line in emitted[SV_WRAPPER[block]].splitlines()
                         if '_xcheck ' not in line)
        found = [b for b in re.findall(r'\.\w+\(\w+\)', text)
                 if b in set(binds)]
        if found != binds:
            raise AssertionError(
                f"{block} wrapper binds {found}, expected {binds}")
    return True


def check_variant_trampoline(emitted):
    """A parameterizable block's per-variant top declares and forwards the same
    clock/reset list as the canonical body it instantiates.

    The trampoline is its own emission site, and no shipped example exercises it
    with anything but the default domain, so its list is otherwise unasserted."""
    text = emitted[SV_TRAMPOLINE]
    lines = _sv_wrapper_input_lines(text, 'slowProd variant trampoline')
    if lines != ['input clkSlow,', 'input rstSlow_n']:
        raise AssertionError(f"the trampoline declares {lines}, expected "
                             f"['input clkSlow,', 'input rstSlow_n']")
    binds = ['.clkSlow(clkSlow)', '.rstSlow_n(rstSlow_n)']
    found = [b for b in re.findall(r'\.\w+\(\w+\)', text) if b in set(binds)]
    if found != binds:
        raise AssertionError(
            f"the trampoline forwards {found} to the canonical body, expected "
            f"{binds}; an unforwarded clock leaves the body's port undriven")
    return True


# --------------------------------------------------------- sc_clock / rst --

def check_sc_clock_per_declared_period(emitted):
    """One gated clock signal per resolved clock, each with its OWN half period
    from its declared period and unit.

    A single hardcoded half period is only meaningful while every clock runs at
    1 ns. The clock is an sc_signal, not an sc_clock, because socket lockstep
    must be able to stop it."""
    text = emitted['verif/fastProd_hdl_sc_wrapper.h']
    for decl in ('a2c_clock_signal clk;', 'a2c_clock_signal clkSlow;',
                 'a2c_clock_signal clkPico;'):
        _expect(text, decl, 'each resolved clock is its own gated signal',
                'fastProd SC wrapper')
    for half in ('clk_half_(sc_time(1, SC_NS) / 2)',
                 'clkSlow_half_(sc_time(3, SC_NS) / 2)',
                 'clkPico_half_(sc_time(500, SC_PS) / 2)'):
        _expect(text, half, 'the period and the unit both come from the declaration',
                'fastProd SC wrapper')
    _refute(text, 'sc_clock', 'a free-running sc_clock cannot be gated',
            'fastProd SC wrapper')
    return True


def check_one_clock_thread_per_clock(emitted):
    """Each clock has its own generator thread over the one shared gated toggler,
    so every clock stops together under lockstep and each keeps its own period."""
    text = emitted['verif/fastProd_hdl_sc_wrapper.h']
    threads = re.findall(r'SC_METHOD\((clock_gen_\w+?)__m\);', text)
    gated = re.findall(r'if \(clock_gen_gatable\(\)\) \{ SC_THREAD\((clock_gen_\w+)\); \}', text)
    if sorted(threads) != sorted(['clock_gen_clk', 'clock_gen_clkSlow',
                                  'clock_gen_clkPico']) or sorted(gated) != sorted(threads):
        raise AssertionError(
            f"fastProd SC wrapper registers clock methods {threads}, expected one "
            f"per clock with a distinct name")
    for thunk in ('void clock_gen_clk() { clock_gen(clk, clk_half_, clock_gen_clk_fall_); }',
                  'void clock_gen_clkSlow() { clock_gen(clkSlow, clkSlow_half_, clock_gen_clkSlow_fall_); }',
                  'void clock_gen_clkPico() { clock_gen(clkPico, clkPico_half_, clock_gen_clkPico_fall_); }'):
        _expect(text, thunk, 'each thread toggles its own signal at its own half period',
                'fastProd SC wrapper')
    if text.count('socketSyncWaitClockEdge()') != 1:
        raise AssertionError(
            "fastProd SC wrapper must gate every clock through the one shared "
            "clock_gen body")
    return True


def check_gated_clock_rejects_off_step_half_period(emitted):
    """Gated lockstep toggles a clock only on lockstep step boundaries, so a half
    period that is not a whole number of steps would run at the wrong edges.

    The check sits where the free-running loop ends and gated mode begins, ahead
    of the first gated edge, so the free-running loop carries no check, and it
    compares integer sc_time ticks so the check is exact."""
    text = emitted['verif/fastProd_hdl_sc_wrapper.h']
    start = text.index('void clock_gen(sc_signal<bool> &sig, const sc_time &half, const bfmDirectFall::rec *fall)')
    body = text[start:text.index('\n    }\n', start)]
    free = body.index('while (!socketSyncTimeGated()) {')
    free_toggle = body.index('wait(half);')
    check = body.index('Q_ASSERT(half.value() % step.value() == 0,')
    edge = body.index('socketSyncWaitClockEdge();')
    if not free < free_toggle < check < edge:
        raise AssertionError(
            "fastProd SC wrapper clock_gen must check the half period after the "
            "free-running loop and before its first gated edge")
    for needle in ('const sc_time step = socketSyncClockHalfPeriod();',
                   'sig.name()', 'half.to_string()', 'step.to_string()',
                   'is not a whole multiple of the lockstep step',
                   'lockstep co-simulation cannot represent it',
                   'Declare a period that is a whole multiple of ',
                   '(step + step).to_string()',
                   'or set PYSOCKET_LOCKSTEP=0 to run free-running.'):
        _expect(body, needle, 'the fatal names the clock, its half period and '
                'the step, and says how to recover', 'fastProd SC wrapper clock_gen')
    if body.count('Q_ASSERT(') != 1:
        raise AssertionError("fastProd SC wrapper clock_gen must assert once")
    return True


def check_gated_clock_free_runs_after_link_loss(emitted):
    """Losing the sync link clears gating and wakes the gated wait once, so a
    clock that only waits for the next edge request would stop for the rest of
    the run. The gated loop re-checks gating after every wake, before counting
    the wake as an edge, and leaves for a free-running loop that never returns
    to gated mode."""
    text = emitted['verif/fastProd_hdl_sc_wrapper.h']
    start = text.index('void clock_gen(sc_signal<bool> &sig, const sc_time &half, const bfmDirectFall::rec *fall)')
    body = text[start:text.index('\n    }\n', start)]
    edge = body.index('socketSyncWaitClockEdge();')
    recheck = body.index('if (!socketSyncTimeGated()) {', edge)
    leave = body.index('break;', recheck)
    count = body.index('gated += step;', edge)
    if not edge < recheck < leave < count:
        raise AssertionError(
            "fastProd SC wrapper clock_gen must re-check socketSyncTimeGated() "
            "after each gated wake and leave before counting it as an edge")
    tail = body[count:]
    free = tail.index('while (true) {\n            wait(half);\n'
                      '            toggle_clock(sig, fall);')
    if 'socketSyncWaitClockEdge' in tail[free:]:
        raise AssertionError(
            "fastProd SC wrapper clock_gen must free-run after gating ends")
    return True


def check_reset_signal_per_reset(emitted):
    """One sc_signal<bool> per resolved reset, born released under Verilator."""
    text = emitted['verif/fastProd_hdl_sc_wrapper.h']
    for decl in ('sc_signal<bool> rst_n;', 'sc_signal<bool> rstSlow_n;',
                 'sc_signal<bool> rstPico_n;'):
        _expect(text, decl, 'each resolved reset is its own signal',
                'fastProd SC wrapper')
    for init in ('rst_n("rst_n", A2C_HDL_RESET_BORN)',
                 'rstSlow_n("rstSlow_n", A2C_HDL_RESET_BORN)',
                 'rstPico_n("rstPico_n", A2C_HDL_RESET_BORN)'):
        _expect(text, init, "a reset is born released under Verilator (the "
                "driver's first assertion is a real negedge) and asserted "
                "under VCS / Xcelium / Questa", 'fastProd SC wrapper')
    return True


def check_time_zero_levels_per_simulator(emitted):
    """Each input clock starts at A2C_HDL_CLOCK_START. VCS, Xcelium and Questa
    start the clocks low and the resets asserted, so no 4-state flop is clocked
    at time 0 while its reset is X. Verilator keeps a rising edge and a reset negedge at
    time 0, which its 2-state flops need to be reset then."""
    text = emitted['verif/fastProd_hdl_sc_wrapper.h']
    for clock in ('clk', 'clkSlow', 'clkPico'):
        _expect(text, f'{clock}.write(A2C_HDL_CLOCK_START);',
                'each input clock starts at the simulator\'s time-0 level',
                'fastProd SC wrapper')
        _refute(text, f'{clock}.write(true);', 'a clock starts at '
                'A2C_HDL_CLOCK_START, not high under every simulator',
                'fastProd SC wrapper')
    block = ('#if defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)\n'
             '#define A2C_HDL_CLOCK_START false\n'
             '#define A2C_HDL_RESET_BORN false\n'
             '#else\n'
             '#define A2C_HDL_CLOCK_START true\n'
             '#define A2C_HDL_RESET_BORN true\n'
             '#endif\n')
    _expect(text, block, 'VCS, Xcelium and Questa start clocks low and resets '
            'asserted; Verilator starts clocks high and resets released',
            'fastProd SC wrapper')
    if text.index(block) > text.index(': public sc_module, public blockBase'):
        raise AssertionError("fastProd SC wrapper must define the time-0 macros "
                             "before the class that uses them")
    return True


def check_release_counts_own_clock(emitted):
    """Each reset is released after its OWN releaseCycles edges of its OWN clock.

    fastProd is the shape that separates the two rules: rstSlow_n's clock
    (clkSlow) is not the block's first clock, and its count (5) is not the
    schema default, so an emitter that used the block's primary clock or one
    shared count is visible here and nowhere else."""
    text = emitted['verif/fastProd_hdl_sc_wrapper.h']
    for name, cycles, clock in (('rst_n', 3, 'clk'), ('rstSlow_n', 5, 'clkSlow')):
        driver = re.search(
            rf'void reset_driver_{name}\(\) \{{ reset_driver\({name}, (\w+), (\d+)\); \}}',
            text)
        if not driver:
            raise AssertionError(
                f"fastProd SC wrapper has no cycle-counting driver for {name}")
        if (driver.group(1), int(driver.group(2))) != (clock, cycles):
            raise AssertionError(
                f"{name} is released after {driver.group(2)} edges of "
                f"{driver.group(1)}, expected {cycles} edges of {clock}")
    if text.count('wait(reset_driver_clk.posedge_event());') != 1:
        raise AssertionError(
            "fastProd SC wrapper must count release edges in the one shared "
            "reset_driver body")
    return True


def check_release_is_not_absolute_time(emitted):
    """No wrapper waits an absolute time: that would be a period-coupled release,
    which would deassert after a single edge at period 10."""
    for rel, text in emitted.items():
        if rel.endswith('_hdl_sc_wrapper.h'):
            _refute(text, 'wait(5, SC_NS)',
                    'the release is counted in cycles of the reset clock', rel)
    return True


def check_one_driver_thread_per_reset(emitted):
    """Resets in different domains cannot share one thread: they are released
    at different times, so each needs its own SC_THREAD."""
    text = emitted['verif/fastProd_hdl_sc_wrapper.h']
    threads = re.findall(r'SC_THREAD\((reset_driver_\w+)\);', text)
    if sorted(threads) != sorted(['reset_driver_rst_n', 'reset_driver_rstSlow_n',
                                  'reset_driver_rstPico_n']):
        raise AssertionError(
            f"fastProd SC wrapper registers reset threads {threads}, expected one "
            f"per reset with a distinct name")
    return True


def check_sc_wrapper_binds_every_domain(emitted):
    """The verilated DUT carries a port per clock and reset, so the SC wrapper
    must bind all of them."""
    text = emitted['verif/slowProd_hdl_sc_wrapper.h']
    for bind in ('dut_hdl->clkSlow(clkSlow);', 'dut_hdl->rstSlow_n(rstSlow_n);'):
        _expect(text, bind, 'every declared domain reaches the DUT',
                'slowProd SC wrapper')
    _refute(text, 'dut_hdl->clk(clk);',
            'slowProd has no clk port, so binding one would not compile',
            'slowProd SC wrapper')
    return True


def check_bfm_binds_names_the_wrapper_declares(emitted):
    """A BFM's clock and reset both name a member of THIS wrapper.

    slowProd holds one of each and neither is the project default, so a literal
    `clk` / `rst_n` - or any name taken from somewhere other than this block's
    own resolved sets - would not compile here."""
    text = emitted['verif/slowProd_hdl_sc_wrapper.h']
    _expect(text, _bfm('out') + '.clk(clkSlow);',
            "the block's only clock is clkSlow", 'slowProd SC wrapper')
    _expect(text, _bfm('out') + '.rst_n(rstSlow_n);',
            "the block's only reset is rstSlow_n", 'slowProd SC wrapper')
    # slowProd has both a BFM port and a reset, so its constructor joins
    # sec_bfm_ctor_init and sec_reset_ctor_init: a stray trailing comma on
    # either would show up here as ',,' or a bare ',' element.
    if ',,' in text:
        raise AssertionError(
            "slowProd SC wrapper has a ',,' from a doubled ctor-init comma")
    init = _ctor_init_list(text, 'slowProd', 'slowProd SC wrapper')
    lines = [line for line in _strip(init) if line]
    if any(line == ',' for line in lines):
        raise AssertionError(
            f"slowProd constructor init list has a bare ',' element: {lines}")
    return True


def check_bfm_binds_its_own_connection_domain(emitted):
    """A BFM's clock AND reset are both the domain of the connection it drives.

    cons is the shape that separates that from the block's primary domain: it is
    reached from both domains, so its set is [clk, clkSlow] and slowIn's
    connection is in the SECOND one. Bindings taken from the set's first entry
    would clock slowIn's BFM from clk and hold it in reset off a clk edge - both
    are real members of this wrapper, so it still compiles and still runs, and the
    BFM simply drives the slow interface at the fast rate against a reset released
    in another domain. Nothing else in the toolchain reports that, which is why
    each is asserted on both ports and refuted on the wrong one."""
    text = emitted['verif/cons_hdl_sc_wrapper.h']
    for bind in (_bfm('slowIn') + '.clk(clkSlow);', _bfm('fastIn') + '.clk(clk);',
                 _bfm('slowIn') + '.rst_n(rstSlow_n);', _bfm('fastIn') + '.rst_n(rst_n);'):
        _expect(text, bind, "each BFM takes its own connection's clock and the "
                            'reset released on that clock', 'cons SC wrapper')
    _refute(text, _bfm('slowIn') + '.clk(clk);',
            "slowIn's connection is in the clkSlow domain, so binding clk "
            "clocks that BFM from the wrong domain",
            'cons SC wrapper')
    _refute(text, _bfm('slowIn') + '.rst_n(rst_n);',
            "rst_n is released on a clk edge, so binding it resets slowIn's BFM "
            "from the wrong domain - and it is the block's FIRST reset, which is "
            "what a reset taken per block rather than per port would give",
            'cons SC wrapper')
    # fastProd holds a reset in each of its three domains and its only connection
    # is in the default one, which is the FIRST of its set, so a BFM reset taken
    # from anywhere but the port's domain - the block's last reset, or the reset of
    # a clock the block merely carries - is visible here and not on cons.
    fast = emitted['verif/fastProd_hdl_sc_wrapper.h']
    _expect(fast, _bfm('out') + '.rst_n(rst_n);',
            "out's connection is in the clk domain and rst_n is the reset "
            'declared on clk', 'fastProd SC wrapper')
    _refute(fast, _bfm('out') + '.rst_n(rstSlow_n);',
            'rstSlow_n is released on clkSlow, which out does not run in',
            'fastProd SC wrapper')
    _refute(fast, _bfm('out') + '.rst_n(rstPico_n);',
            "rstPico_n is released on clkPico and is the block's LAST reset, so "
            'binding it is what a reset taken from the end of the set gives',
            'fastProd SC wrapper')
    return True


# ------------------------------------------------------- library contract --

def check_time_unit_map_covers_schema():
    """Every timeUnit the schema admits has an sc_time spelling.

    Library content, so it is checked here rather than on every generator run: a
    unit added to the schema with no spelling would otherwise fail only in the
    project unlucky enough to author it."""
    with open(os.path.join(base_dir, 'config', 'schema.yaml')) as f:
        schema = yaml.safe_load(f)
    declared = set(schema['clocks']['timeUnit']['_validate']['values'])
    missing = declared - set(SC_TIME_UNIT)
    if missing:
        raise AssertionError(
            f"clocks.timeUnit admits {sorted(missing)} with no SC_TIME_UNIT "
            f"spelling, so a project authoring one fails at generation")
    return True


_DEFINE = re.compile(r'^`define (\w+)\((.*?)\)\s*(.*)$')
_DIRECTIVE = re.compile(r'^`(ifdef|ifndef|elsif|else|endif)\b\s*(\w+)?')
_RESET_STYLE_CHAIN = ['A2C_RESET_SYNC', 'A2C_RESET_ASYNC', 'A2C_RESET_NONE']


def _flops_sections():
    """flops.sv split into its three reset-style branches (A2C_RESET_SYNC,
    A2C_RESET_ASYNC, A2C_RESET_NONE) and the text outside all three.

    Found structurally: the one `ifdef/`elsif/`elsif/`endif chain whose three
    conditions are exactly the three reset-style macros, in order. Not by a
    name search alone, because the alias, default-selection, and
    duplicate-definition guard blocks all reference the same three macro names
    without ever being that chain, and not by line number, so a moved chain is
    still found."""
    with open(FLOPS_SV) as f:
        lines = f.read().splitlines()
    stack = []  # open `ifdef/`ifndef frames; each is a list of (name, lines)
    outer = []
    style_frame = None

    def sink():
        return stack[-1][-1][1] if stack else outer

    for line in lines:
        found = _DIRECTIVE.match(line)
        if found:
            kind, name = found.group(1), found.group(2)
            if kind in ('ifdef', 'ifndef'):
                stack.append([(name, [])])
                continue
            if kind == 'elsif':
                stack[-1].append((name, []))
                continue
            if kind == 'else':
                stack[-1].append((None, []))
                continue
            if kind == 'endif':
                frame = stack.pop()
                if [name for name, _ in frame] == _RESET_STYLE_CHAIN:
                    style_frame = frame
                else:
                    for _, body in frame:
                        sink().extend(body)
                continue
        sink().append(line)
    if style_frame is None:
        raise AssertionError(
            f"{FLOPS_SV} has no single `ifdef A2C_RESET_SYNC / `elsif "
            f"A2C_RESET_ASYNC / `elsif A2C_RESET_NONE chain; the three reset "
            f"styles are what the branch split exists to hold")
    sections = {'outer': outer}
    for name, body in style_frame:
        sections[name[len('A2C_RESET_'):]] = body
    return sections


def _flops_defines(lines):
    """{macro name: (argument list, body)} for every parameterized `define."""
    out = dict()
    for index, line in enumerate(lines):
        found = _DEFINE.match(line)
        if found:
            args = [a.strip() for a in found.group(2).split(',')]
            # A body continued with a trailing backslash spans further lines.
            body, cursor = found.group(3), index
            while lines[cursor].endswith('\\'):
                cursor += 1
                body += '\n' + lines[cursor]
            out[found.group(1)] = (args, body)
    return out


def check_flops_clk_variant_per_family():
    """Every flop family defined in a branch is the clock+reset-parameterized
    _DOM variant, and every family exists in ALL THREE reset-style branches.

    The families are discovered from the file, not listed here: a family added
    to one branch only, or added without a _DOM form, fails without this case
    being edited. The three branches are the three reset styles, and a design
    that compiles any of the other two must find the same macro set."""
    sections = _flops_sections()
    styles = {style: _flops_defines(sections[style])
              for style in ('SYNC', 'ASYNC', 'NONE')}
    bare = sorted(name for defines in styles.values() for name in defines
                  if not name.endswith('_DOM'))
    if bare:
        raise AssertionError(
            f"{bare} are defined inside a reset-style branch without a _DOM "
            f"form; a branch holds the parameterized bodies only")
    names = {style: set(defines) for style, defines in styles.items()}
    allNames = names['SYNC'] | names['ASYNC'] | names['NONE']
    commonNames = names['SYNC'] & names['ASYNC'] & names['NONE']
    onlySome = sorted(allNames - commonNames)
    if onlySome:
        raise AssertionError(
            f"{onlySome} do not exist in all three reset-style branches, so a "
            f"design compiling one of the other styles has no such flop")
    if not commonNames:
        raise AssertionError("flops.sv defines no flop family at all")
    sync, async_, none_ = styles['SYNC'], styles['ASYNC'], styles['NONE']
    differ = sorted(name for name in commonNames
                     if sync[name][0] != async_[name][0]
                     or sync[name][0] != none_[name][0])
    if differ:
        raise AssertionError(
            f"{differ} take different arguments across reset-style branches, "
            f"so one call site cannot serve all three")
    # Every parameterized macro takes the clock then the reset, wherever it is
    # defined: the bodies in the branches and the _INST wrappers outside them.
    everywhere = dict(sync, **_flops_defines(sections['outer']))
    everywhere.update(async_)
    everywhere.update(none_)
    wrong = sorted(f"{name}{tuple(args)}" for name, (args, _) in everywhere.items()
                   if name.endswith('_DOM') and (args[0] != 'clkSig' or args[1] != 'rstSig'))
    if wrong:
        raise AssertionError(
            f"{wrong} do not take the clock 'clkSig' and the reset 'rstSig' as "
            f"their first two arguments")
    return True


def _normalize(body):
    """A `define body, joined to one line: backslash continuations and
    incidental whitespace carry no meaning for an exact-text comparison."""
    return ' '.join(body.replace('\\', ' ').split())


# A clocked flop body in any reset style's spelling.
_FLOP_BODY = re.compile(r'always(?:_ff)? @\(posedge')


def check_flops_bare_macro_is_an_alias():
    """Each `_CLK` macro is a one-line alias onto its `_DOM` form passing
    `rst_n`, and each bare macro a one-line alias onto its `_CLK` form passing
    `clk`.

    This is what keeps one body per family per reset style. A `_CLK` or bare
    macro carrying its own always body is a second definition of what a flop is,
    and the two can then silently diverge; the argument-for-argument
    comparison also kills an alias that reorders or drops one. The `_INST`
    and `KEEP_INST` wrappers are not walked here; the expansion identity
    cases cover them end to end."""
    sections = _flops_sections()
    outer = _flops_defines(sections['outer'])
    # The SYNC branch stands for all three; check_flops_clk_variant_per_family
    # pins that they agree.
    doms = {name for name in _flops_defines(sections['SYNC']) if name.endswith('_DOM')
            and not name.endswith(('INST_DOM', 'KEEP_INST_DOM'))}
    clks = {name for name in outer if name.endswith('_CLK')
            and not name.endswith(('INST_CLK', 'KEEP_INST_CLK'))}
    bares = {name for name in outer if name in
             {c[:-len('_CLK')] for c in clks}}
    # Each pairing is a bijection, checked in both directions: a _DOM or _CLK
    # with no alias breaks an existing call site, and an alias with no
    # variant is a macro that expands to an undefined one.
    domFamilies = {name[:-len('_DOM')] for name in doms}
    clkFamilies = {name[:-len('_CLK')] for name in clks}
    unpaired = sorted(domFamilies ^ clkFamilies)
    if unpaired:
        raise AssertionError(
            f"{unpaired} has no counterpart; every _DOM flop body must have a "
            f"_CLK alias and every _CLK alias a _DOM body")
    unpaired = sorted({f"{name}_CLK" for name in bares} ^ clks)
    if unpaired:
        raise AssertionError(
            f"{unpaired} has no counterpart; every flop macro exists both as a "
            f"bare alias and as a _CLK variant")
    for clk in sorted(clks):
        args, body = outer[clk]
        expected = f"`{clk[:-len('_CLK')]}_DOM({args[0]}, rst_n, {', '.join(args[1:])})"
        if _normalize(body) != expected:
            raise AssertionError(
                f"`{clk}` expands to {body!r}, expected exactly {expected!r}; "
                f"a _CLK macro that is not a pure alias onto _DOM is a second "
                f"flop body")
    for bare in sorted(bares):
        args, body = outer[bare]
        expected = f"`{bare}_CLK(clk, {', '.join(args)})"
        if _normalize(body) != expected:
            raise AssertionError(
                f"`{bare}` expands to {body!r}, expected exactly {expected!r}; "
                f"a bare macro that is not a pure alias onto _CLK is a second "
                f"flop body")
    # One body per family per reset style, in that style's spelling: counted,
    # so a duplicated body fails even if it is spelled somewhere this case does
    # not read. NONE's body is a plain always, so its initial may also write it.
    for style, spelling in (('SYNC', r'\balways_ff @\(posedge'),
                            ('ASYNC', r'\balways_ff @\(posedge'),
                            ('NONE', r'\balways @\(posedge')):
        branch = '\n'.join(sections[style])
        bodies = len(re.findall(spelling, branch))
        expected = len(_flops_defines(sections[style]))
        if bodies != expected:
            raise AssertionError(
                f"the A2C_RESET_{style} branch of flops.sv holds {bodies} "
                f"{spelling!r} bodies for {expected} clock-parameterized macros; "
                f"each family has exactly one body per reset-style branch")
    if re.search(r'\balways_ff\b', '\n'.join(sections['NONE'])):
        raise AssertionError(
            "the A2C_RESET_NONE branch of flops.sv holds an always_ff; its "
            "initial statement writes the flop too, so the body is a plain always")
    with open(FLOPS_SV) as f:
        text = f.read()
    # No flop body may leak outside all three branches: only the alias layers
    # and the _INST/_KEEP wrappers are allowed there.
    strayBodies = sorted(name for name, (_, body) in outer.items()
                          if _FLOP_BODY.search(body))
    if strayBodies:
        raise AssertionError(
            f"{strayBodies} are defined outside every reset-style branch but "
            f"hold a flop body; only a branch may define a flop body")
    for needle in ('`RST', 'rstN'):
        if needle in text:
            raise AssertionError(
                f"{FLOPS_SV} still contains {needle!r}; the reset is an "
                f"explicit _DOM argument, not a per-compilation macro")
    return True


# ------------------------------------------- flops.sv expansion identity --

# One module exercising every bare macro once, plus every _INST wrapper the
# pre-change file also defined. No _CLK/_DOM: the fork this proves
# compatibility with declares neither.
_IDENTITY_MODULE_CORE = """\
`include "flops.sv"

module flopsIdentity (
    input logic clk,
    input logic rst_n,
    input logic d,
    input logic en,
    input logic s,
    input logic c,
    output logic dff_q,
    output logic dffr_q,
    output logic dffnr_q,
    output logic dffen_q,
    output logic dffren_q,
    output logic scff_q
);

    logic nxt_dff_q, nxt_dffr_q, nxt_dffnr_q, nxt_dffen_q, nxt_dffren_q;
    assign nxt_dff_q = d;
    assign nxt_dffr_q = d;
    assign nxt_dffnr_q = d;
    assign nxt_dffen_q = d;
    assign nxt_dffren_q = d;

    `DFF(dff_q, nxt_dff_q)
    `DFFR(dffr_q, nxt_dffr_q, 1'b0)
    `DFFNR(dffnr_q, nxt_dffnr_q)
    `DFFEN(dffen_q, nxt_dffen_q, en)
    `DFFREN(dffren_q, nxt_dffren_q, en, 1'b0)
    `SCFF(scff_q, s, c)

    `DFF_INST(logic, instDff)
    `DFFR_INST(logic, instDffr, 1'b0)
    `DFFNR_INST(logic, instDffnr)
    `DFFEN_INST(logic, instDffen, en)
{keep_inst}
endmodule : flopsIdentity
"""


def _identity_module(with_keep_inst):
    """The identity module text, with `DFF_KEEP_INST` only when the flops.sv
    under test defines it (the pre-change file this proves compatibility with
    does not)."""
    keep = "    `DFF_KEEP_INST(logic, instDffKeep)\n" if with_keep_inst else ""
    return _IDENTITY_MODULE_CORE.format(keep_inst=keep)


def _verilator_preprocess(flops_dir, module_text, defines, where):
    """What verilator's preprocessor expands `module_text` to, with `line
    directives and blank lines dropped so only the macro expansion itself is
    compared."""
    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, 'identity.sv'), 'w') as f:
            f.write(module_text)
        cmd = ['verilator', '-E', f'-I{flops_dir}'] + \
              [f'+define+{d}' for d in defines] + ['identity.sv']
        result = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True)
    if result.returncode != 0:
        raise AssertionError(
            f"verilator -E failed for {where}:\n{result.stdout}{result.stderr}")
    lines = [line.rstrip() for line in result.stdout.splitlines()
             if line.strip() and not line.startswith('`line')]
    return '\n'.join(lines)


def check_flops_none_matches_pre_change_fpga_default():
    """A2C_RESET_NONE on the new file expands identically to no-define on the
    pre-selector file, kept as a fixture: the compatibility proof for existing
    FPGA flows, which relied on that being the unconditional default. The one
    difference is the clocked process: A2C_RESET_NONE spells it as a plain
    always, since the initial is a second writer an always_ff may not have.

    DFF_KEEP_INST is left out of this module: the pre-selector file predates it,
    so it would pass through unexpanded rather than diverge, and the mismatch
    would be meaningless."""
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy(PRE_SELECTOR_SV, os.path.join(tmp, 'flops.sv'))
        module_text = _identity_module(with_keep_inst=False)
        pre_change = _verilator_preprocess(tmp, module_text, ['A2C_RESET_NONE'],
                                           'the pre-selector file')
    pre_change = pre_change.replace('always_ff @(posedge', 'always @(posedge')
    new = _verilator_preprocess(os.path.dirname(FLOPS_SV), module_text,
                                ['A2C_RESET_NONE'], 'the new file')
    if pre_change != new:
        raise AssertionError(
            f"A2C_RESET_NONE on the new flops.sv does not expand identically "
            f"to the pre-change file's default:\n--- pre-change ---\n"
            f"{pre_change}\n--- new (A2C_RESET_NONE) ---\n{new}")
    return True


def check_flops_default_matches_fork():
    """No define on the new file expands identically to no define on the
    fork: the drop-in proof. DFF_KEEP_INST is included, since the fork defines
    it and this is the shape that motivated bringing it into this file."""
    module_text = _identity_module(with_keep_inst=True)
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy(FORK_SV, os.path.join(tmp, 'flops.sv'))
        fork = _verilator_preprocess(tmp, module_text, [], 'the fork file')
    new = _verilator_preprocess(os.path.dirname(FLOPS_SV), module_text, [],
                                'the new file')
    if fork != new:
        raise AssertionError(
            f"no define on the new flops.sv does not expand identically to "
            f"no define on the fork:\n--- fork ---\n{fork}\n--- new "
            f"(no define) ---\n{new}")
    return True


# ------------------------------------------- flops.sv lint per reset style --

# What each flop-macro argument name is bound to in the lint and simulation
# modules. `q` and `name` get a fresh signal per call. `d` and `s` carry the
# same value, which differs from both reset values, so a flop that ignored
# its reset holds D_VALUE where its reset value was expected.
_FLOP_ARG_VALUES = {'clkSig': 'clkB', 'rstSig': 'rstB_n', 'd': 'd', 'en': 'en',
                    's': 's', 'c': 'c', 'rval': 'RVAL', 'type': 'logic [7:0]'}
_RVAL = "8'hA5"
_D_VALUE = "8'h5A"


def _flop_instances():
    """One call of every parameterized macro flops.sv defines, discovered from
    the file, as dicts: `sig`, the call `lines`, `resets` and `resetValue`
    (RVAL when the macro takes `rval`, else zero). A family resets when any
    style's body for it reads the reset or sets an initial value, so a style
    that drops one family's reset cannot also reclassify that family as
    reset-less. A macro is resolved to the branch body it expands to by
    following its first call of another defined macro."""
    sections = _flops_sections()
    branches = {style: _flops_defines(sections[style])
                for style in ('SYNC', 'ASYNC', 'NONE')}
    defined = dict(_flops_defines(sections['outer']), **branches['SYNC'])

    def resets(macro):
        while macro not in branches['SYNC']:
            calls = [m for m in re.findall(r'`(\w+)\s*\(', defined[macro][1])
                     if m in defined]
            if not calls:
                raise AssertionError(f"`{macro}` expands to no flop body")
            macro = calls[0]
        return ('rstSig' in branches['SYNC'][macro][1]
                or 'rstSig' in branches['ASYNC'][macro][1]
                or 'initial' in branches['NONE'][macro][1])

    out = []
    for index, (macro, (args, _)) in enumerate(sorted(defined.items())):
        sig = f'f{index}_{macro}'
        unknown = [a for a in args if a not in _FLOP_ARG_VALUES and a not in ('q', 'name')]
        if unknown:
            raise AssertionError(
                f"`{macro}` takes {unknown}, which the flop test modules have no "
                f"value for; add it to _FLOP_ARG_VALUES")
        values = [sig if a in ('q', 'name') else _FLOP_ARG_VALUES[a] for a in args]
        lines = [] if 'name' in args else [f'    logic [7:0] {sig};']
        lines.append(f'    `{macro}({", ".join(values)})')
        if 'name' in args:
            lines.append(f'    assign n_{sig} = d;')
        out.append({'sig': sig, 'lines': lines, 'resets': resets(macro),
                    'resetValue': 'RVAL' if 'rval' in args else "8'h00"})
    return out


def _all_flops_module():
    """The lint module: every flops.sv macro once, driven from ports."""
    flops = _flop_instances()
    return (
        '`include "flops.sv"\n\n'
        'module allFlops (\n'
        '    input logic clk, rst_n, clkB, rstB_n, en,\n'
        '    input logic [7:0] d, s, c,\n'
        f'    output logic [{8 * len(flops) - 1}:0] flops\n'
        ');\n'
        f"    localparam logic [7:0] RVAL = {_RVAL};\n"
        # Only a style without reset may leave the resets unread.
        '`ifdef A2C_RESET_NONE\n'
        '    logic unused_rst;\n'
        '    assign unused_rst = rst_n ^ rstB_n;\n'
        '`endif\n'
        + '\n'.join(line for f in flops for line in f['lines']) + '\n'
        f"    assign flops = {{{', '.join(f['sig'] for f in flops)}}};\n"
        'endmodule : allFlops\n')


def _all_flops_sim_module(style):
    """A self-checking simulation of every flops.sv macro under `style`
    (SYNC, ASYNC or NONE). Both clocks and both resets move together, and
    reset edges fall while the clocks are low. Every flop is first clocked to
    D out of reset, so the reset checks below do not depend on start values.
    `c` clears every SCFF bit, so an SCFF loads s (= D) whatever it held."""
    flops = _flop_instances()
    resetting = [f for f in flops if f['resets']]
    holding = [f for f in flops if not f['resets']]

    def expect(phase, group, value):
        return [f"        if ({f['sig']} !== {value(f)}) begin "
                f"$display(\"FAIL {phase} {f['sig']} = %h\", {f['sig']}); fails++; end"
                for f in group]

    reset_value = lambda f: f['resetValue']
    loaded = lambda f: 'D'
    steps = ['        #1;']
    if style == 'NONE':
        steps += expect('initial', resetting, reset_value)
    steps += ['        clk = 1; clkB = 1;', '        #1;',
              '        clk = 0; clkB = 0;', '        #1;']
    steps += expect('loaded', flops, loaded)
    steps += ['        rst_n = 0; rstB_n = 0;', '        #1;']
    steps += expect('reset-fell', resetting, reset_value if style == 'ASYNC' else loaded)
    steps += ['        clk = 1; clkB = 1;', '        #1;']
    steps += expect('reset-edge', resetting, loaded if style == 'NONE' else reset_value)
    steps += expect('reset-edge', holding, loaded)
    return (
        '`include "flops.sv"\n\n'
        'module allFlopsSim;\n'
        f"    localparam logic [7:0] RVAL = {_RVAL};\n"
        f"    localparam logic [7:0] D = {_D_VALUE};\n"
        '    logic clk = 0, clkB = 0, rst_n = 1, rstB_n = 1, en = 1;\n'
        "    logic [7:0] d = D, s = D, c = 8'hFF;\n"
        '    int fails = 0;\n'
        + '\n'.join(line for f in flops for line in f['lines']) + '\n'
        '    initial begin\n'
        + '\n'.join(steps) + '\n'
        '        if (fails == 0) $display("ALLFLOPS PASS");\n'
        '        $finish;\n'
        '    end\n'
        'endmodule : allFlopsSim\n')


def _simulate_all_flops(defines, style):
    """(returncode, output) of building and running the simulation module.
    Uninitialised variables start random, from a fixed seed, so under NONE a
    flop missing its initial value does not happen to read zero."""
    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, 'allFlopsSim.sv'), 'w') as f:
            f.write(_all_flops_sim_module(style))
        env = dict(os.environ, CCACHE_DISABLE='1')
        build = subprocess.run(
            ['verilator', '--binary', '--timing', '--x-initial', 'unique',
             f'-I{os.path.dirname(FLOPS_SV)}', '-Mdir', 'obj'] +
            [f'+define+{d}' for d in defines] + ['allFlopsSim.sv'],
            cwd=tmp, capture_output=True, text=True, env=env)
        if build.returncode != 0:
            return build.returncode, build.stdout + build.stderr
        run = subprocess.run(
            [os.path.join(tmp, 'obj', 'VallFlopsSim'),
             '+verilator+rand+reset+2', '+verilator+seed+7'],
            cwd=tmp, capture_output=True, text=True)
    return run.returncode, run.stdout + run.stderr


def check_flops_reset_behaviour_every_style():
    """Each reset style does what it names. Every flop is first clocked to D
    out of reset; then reset falls with the clocks low, then one edge comes
    under reset. SYNC: a resetting flop still holds D when reset falls and
    holds its reset value after the edge. ASYNC: it holds its reset value as
    soon as reset falls. NONE: it starts at its reset value, and holds D
    through both. A flop without reset holds D throughout."""
    for defines, style in (([], 'SYNC'), (['A2C_RESET_SYNC'], 'SYNC'),
                           (['A2C_RESET_ASYNC'], 'ASYNC'), (['A2C_RESET_NONE'], 'NONE'),
                           (['ASIC'], 'SYNC'), (['FPGA_INIT_FLOPS'], 'NONE')):
        code, out = _simulate_all_flops(defines, style)
        if code != 0 or 'ALLFLOPS PASS' not in out:
            raise AssertionError(
                f"flops.sv with defines {defines or 'none'} does not behave as "
                f"A2C_RESET_{style}:\n{out}")
    return True


def _lint_all_flops(defines):
    """(returncode, output) of verilator --lint-only -Wall on the module."""
    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, 'allFlops.sv'), 'w') as f:
            f.write(_all_flops_module())
        cmd = ['verilator', '--lint-only', '-Wall', '--no-timing',
               f'-I{os.path.dirname(FLOPS_SV)}'] + \
              [f'+define+{d}' for d in defines] + ['allFlops.sv']
        result = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True)
    return result.returncode, result.stdout + result.stderr


def check_flops_lint_clean_every_reset_style():
    """Every flops.sv macro lints clean under -Wall in each reset style and
    through each compatibility alias, and each alias expands to its style."""
    for defines in ([], ['A2C_RESET_SYNC'], ['A2C_RESET_ASYNC'], ['A2C_RESET_NONE'],
                    ['ASIC'], ['FPGA_INIT_FLOPS'],
                    ['ASIC', 'A2C_RESET_SYNC'], ['FPGA_INIT_FLOPS', 'A2C_RESET_NONE']):
        code, out = _lint_all_flops(defines)
        if code != 0 or '%Warning' in out or '%Error' in out:
            raise AssertionError(
                f"flops.sv with defines {defines or 'none'} does not lint clean "
                f"under verilator -Wall:\n{out}")
    module_text = _all_flops_module()
    flops_dir = os.path.dirname(FLOPS_SV)
    expanded = {d: _verilator_preprocess(flops_dir, module_text, [d], d)
                for d in ('A2C_RESET_SYNC', 'A2C_RESET_ASYNC', 'A2C_RESET_NONE',
                          'ASIC', 'FPGA_INIT_FLOPS')}
    for alias, style in (('ASIC', 'A2C_RESET_SYNC'),
                         ('FPGA_INIT_FLOPS', 'A2C_RESET_NONE')):
        if expanded[alias] != expanded[style]:
            raise AssertionError(f"`{alias}` does not expand the same as `{style}`")
    styles = [expanded[s] for s in ('A2C_RESET_SYNC', 'A2C_RESET_ASYNC', 'A2C_RESET_NONE')]
    if len(set(styles)) != 3:
        raise AssertionError("two reset styles expand to the same text, so the "
                             "selector does not select")
    return True


def check_flops_reset_style_conflicts_fail():
    """Two reset styles at once, or a define of RST, fails to compile and
    names the cause."""
    for defines, needle in (
            (['A2C_RESET_SYNC', 'A2C_RESET_ASYNC'], 'A2C_RESET_STYLE_CONFLICT_SYNC_ASYNC'),
            (['A2C_RESET_SYNC', 'A2C_RESET_NONE'], 'A2C_RESET_STYLE_CONFLICT_SYNC_NONE'),
            (['A2C_RESET_ASYNC', 'A2C_RESET_NONE'], 'A2C_RESET_STYLE_CONFLICT_ASYNC_NONE'),
            (['ASIC', 'FPGA_INIT_FLOPS'], 'A2C_RESET_STYLE_CONFLICT_SYNC_NONE'),
            (['ASIC', 'A2C_RESET_ASYNC'], 'A2C_RESET_STYLE_CONFLICT_SYNC_ASYNC'),
            (['RST'], 'A2C_RST_IS_UNSUPPORTED')):
        code, out = _lint_all_flops(defines)
        if code == 0 or needle not in out:
            raise AssertionError(
                f"flops.sv with defines {defines} should fail naming {needle}; "
                f"got rc={code}:\n{out}")
    return True


# --------------------------------------------------- <block>_regs handler --

_FLOP_CALL = re.compile(r'`(\w+)\s*\(\s*([^,)]*)')


_FLOP_CALL_DOM = re.compile(r'`(\w+)\s*\(\s*([^,)]*)\s*,\s*([^,)]*)')


def _flop_calls(text):
    """Every flop-macro invocation in emitted RTL, as (macro name, first arg)."""
    return [(m.group(1), m.group(2).strip())
            for m in _FLOP_CALL.finditer(text)
            if m.group(1).startswith(('DFF', 'SCFF'))]


def _flop_dom_calls(text):
    """Every flop-macro invocation in emitted RTL, as (macro name, clock, reset)."""
    return [(m.group(1), m.group(2).strip(), m.group(3).strip())
            for m in _FLOP_CALL_DOM.finditer(text)
            if m.group(1).startswith(('DFF', 'SCFF'))]


def _flops_dom_families():
    """Every clock+reset-parameterized macro flops.sv defines, discovered not
    listed.

    An emitter naming a family the library does not define produces RTL that does
    not preprocess, and a family renamed in flops.sv has to move its call sites
    with it; both are caught by comparing against the file instead of a literal."""
    sections = _flops_sections()
    defined = dict(_flops_defines(sections['outer']),
                   **_flops_defines(sections['SYNC']))
    return {name for name in defined if name.endswith('_DOM')}


def _assert_flops_clocked_by(text, clock, reset, where):
    """Every flop uses the _DOM macro naming `clock` and `reset` as its first
    two arguments."""
    calls = _flop_dom_calls(text)
    if not calls:
        raise AssertionError(f"{where} emits no flop macro at all")
    wrong = sorted({(name, c, r) for name, c, r in calls
                    if not name.endswith('_DOM') or c != clock or r != reset})
    if wrong:
        raise AssertionError(
            f"{where} emits {wrong}; every flop must use the _DOM macro naming "
            f"{clock!r} and {reset!r}. A `_CLK` or bare macro captures the "
            f"identifier `rst_n`/`clk`, which is not a port of a module in "
            f"another domain")
    families = {name for name, _, _ in calls}
    undefined = sorted(families - _flops_dom_families())
    if undefined:
        raise AssertionError(
            f"{where} emits {undefined}, which {FLOPS_SV} does not define; the "
            f"emitted macro name has to be one the flop library ships")
    return families


def check_regs_handler_non_default_domain(emitted):
    """The handler of a bus in a non-default domain declares that clock and uses
    it in every flop.

    Port list and flop bodies are asserted together on purpose: emitting
    @(posedge clkSlow) in a module whose port list omits clkSlow does not
    elaborate, and declaring it without using it is a dead port."""
    text = emitted[REGS_HANDLER]
    lines = _sv_wrapper_input_lines(text, 'leafA_regs module')
    if lines != ['input clkSlow,', 'input rstBus_n']:
        raise AssertionError(f"leafA_regs declares {lines}, expected "
                             f"['input clkSlow,', 'input rstBus_n']")
    families = _assert_flops_clocked_by(text, 'clkSlow', 'rstBus_n', 'leafA_regs')
    for family in ('DFFREN_DOM', 'DFF_DOM', 'DFFEN_DOM', 'DFFR_DOM'):
        if family not in families:
            raise AssertionError(
                f"leafA_regs emits no {family}; the fixture's registers, memories "
                f"and ready pipeline should each produce one")
    # The generator has five flop-emitting paths and they are separate code, so
    # each is pinned by a shape only that path produces. Without this the fixture
    # could quietly stop reaching one and the case would still pass.
    for why, pattern in (
            ('the per-segment register flop', r"`DFFREN_DOM\(clkSlow, rstBus_n, cfgA_reg\[\d+:\d+\]"),
            ('the generate-guarded parameterizable register word',
             r"`DFFREN_DOM\(clkSlow, rstBus_n, cfgWide_reg\[32\*gi"),
            ('the parameterizable memory word', r"`DFFEN_DOM\(clkSlow, rstBus_n, tbl_reg\[32\*gi"),
            ('the fixed-width memory word', r"`DFFEN_DOM\(clkSlow, rstBus_n, tblFixed_data\["),
            ('the memory access sequence', r"`DFF_DOM\(clkSlow, rstBus_n, tbl_addr,")):
        if not re.search(pattern, text):
            raise AssertionError(
                f"leafA_regs emits nothing matching {pattern!r}, so {why} is not "
                f"covered by this fixture")
    return True


def check_regs_handler_reset_term(emitted):
    """The select terms are qualified by the handler's own resolved reset name."""
    text = emitted[REGS_HANDLER]
    for select in ('wr_select', 'rd_select'):
        _expect(text, f"{select} = ", 'the handler qualifies its selects',
                'leafA_regs')
    if text.count('& rstBus_n;') != 2:
        raise AssertionError(
            "leafA_regs does not qualify both select terms with rstBus_n; the "
            "handler's reset is the one declared on its own bus clock, and a "
            "literal rst_n is not a port of a project that renamed its resets")
    _refute(text, 'rst_n;', 'the project declares no reset named rst_n',
            'leafA_regs')
    return True


def check_leaf_binds_its_generated_handler(emitted):
    """The routed leaf binds its GENERATED handler's own clock and reset names.

    leafA spans clk and clkSlow and carries the reset of each, while its handler
    spans only clkSlow and carries only that domain's reset, so both sets
    genuinely differ here: a container that bound its own first clock or first
    reset, or a fixed literal `clk`, names a port the handler does not declare."""
    binds = _instance_binds(emitted[REGS_LEAF], 'leafA module')
    handler = next(name for name in binds if name.endswith('leafA_regs'))
    return _assert_instance_tail(binds, 'leafA module', {
        handler: [('clkSlow', 'clkSlow'), ('rstBus_n', 'rstBus_n')]})


def _memory_instance_binds(emitted, where):
    """The bind list of every memory primitive instantiated in leafA."""
    binds = _instance_binds(emitted[REGS_LEAF], where)
    memories = {name: bound for name, bound in binds.items()
                if name.startswith('uTbl')}
    if len(memories) != 2:
        raise AssertionError(
            f"{where} instantiates {sorted(memories)}, expected the fixture's two "
            f"memories; the fixture does not cover the memory bind")
    return memories


def check_memory_instance_binds_the_accessor_domain(emitted):
    """A memory primitive is clocked by the domain of the channels reaching it.

    Both of leafA's memories are regAccess and are reached only by the generated
    handler, which is on the register bus (clkSlow). leafA's own set is
    [clk, clkSlow], so the bus clock is NOT the block's first one - an emitter
    taking the block's primary clock, or a fixed literal `clk`, would clock a
    memory that clkSlow flops in the handler write, and nothing else in the
    toolchain reports that. Port B is the handler's port, on the register
    clock clkSlow, and port A is the block-side port, on the memory's own
    clock, also clkSlow here, so the memory has the one clock clkSlow."""
    expected = [('clk', 'clkSlow')]
    for name, bound in _memory_instance_binds(emitted, 'leafA module').items():
        clocks = [bind for bind in bound if bind[0].startswith('clk')]
        if clocks != expected or bound[-1:] != expected:
            raise AssertionError(
                f"leafA memory {name} binds clocks {clocks}, expected {expected} "
                f"last; both ports run on clkSlow in this fixture, so the memory "
                f"takes the single clock")
    return True


def check_memory_instance_default_domain(emitted):
    """The same memory bind in the DEFAULT domain names the default clock.

    In a single-domain project the memory's accessor domain is the default
    clock, so memory_dp's one clock bind reads `clk`."""
    expected = [('clk', 'clk')]
    for name, bound in _memory_instance_binds(
            emitted, 'default-domain leafA module').items():
        clocks = [bind for bind in bound if bind[0].startswith('clk')]
        if clocks != expected or bound[-1:] != expected:
            raise AssertionError(
                f"leafA memory {name} binds clocks {clocks}, expected {expected} last")
    return True


def check_regs_handler_is_not_its_owning_block(emitted):
    """The handler carries the BUS domain, not the served block's set.

    leafA spans two clocks - the bus clock of its generated decode and the
    default clock of the logic reaching its register - while its handler spans
    only the bus clock. An emitter reading the owning block's set instead would
    declare a port the handler never clocks anything with, and could pick the
    wrong one for the flops."""
    leaf = _block_module_input_line(emitted[REGS_LEAF], 'leafA module')
    if leaf != 'input clk, clkSlow, rstMain_n, rstBus_n':
        raise AssertionError(
            f"leafA port list is {leaf!r}, expected 'input clk, clkSlow, "
            f"rstMain_n, rstBus_n'; the fixture does not separate the two sets")
    handler = _names(_sv_wrapper_input_lines(emitted[REGS_HANDLER],
                                            'leafA_regs module'))
    if handler != ['clkSlow', 'rstBus_n']:
        raise AssertionError(
            f"leafA_regs declares {handler}, expected ['clkSlow', 'rstBus_n']")
    return True


def check_regs_handler_default_domain(emitted):
    """A handler in the DEFAULT domain uses the same parameterized spelling.

    One spelling, unconditionally: an emitter that fell back to the bare macro
    whenever the clock happens to be named `clk` would leave two forms in the
    tree and the domain-correct one exercised by nothing shipped.

    leafA_regs is synthesised with no clocks:/resets: of its own; its domain
    is leafA's own registerPorts: entry, which names no clock:/reset: here,
    so it takes leafA's own block default clock and ITS selected reset -
    leafA's own rstMain_n, not the generic rst_n floor, since
    rstMain_n is leafA's sole declared candidate on its default clock."""
    text = emitted[REGS_HANDLER]
    lines = _sv_wrapper_input_lines(text, 'default-domain leafA_regs module')
    if lines != ['input clk,', 'input rstMain_n']:
        raise AssertionError(f"leafA_regs declares {lines}, expected "
                             f"['input clk,', 'input rstMain_n']")
    _assert_flops_clocked_by(text, 'clk', 'rstMain_n', 'default-domain leafA_regs')
    return True


# --------------------------------------------------- apbDecode router --

def check_router_non_default_domain(emitted):
    """The generated router of a bus in a non-default domain keeps its declared
    clk/rst_n ports, uses them in every flop, and is bound onto the bus nets by
    its container.

    Port list, flop bodies and the container's binds are asserted together: they
    are separate emission sites naming the same ports, and only comparing them
    catches one moving without the others."""
    text = emitted[REGS_ROUTER]
    line = _block_module_input_line(text, 'apbDecode module')
    if line != 'input clk, rst_n':
        raise AssertionError(f"apbDecode port list is {line!r}, expected "
                             f"'input clk, rst_n'")
    _assert_flops_clocked_by(text, 'clk', 'rst_n', 'apbDecode')
    _assert_instance_tail(_instance_binds(emitted[REGS_CONTAINER], 'top module'),
                          'top module',
                          {'uAPBDecode': [('clk', 'clkSlow'), ('rst_n', 'rstBus_n')]})
    # The generator has three flop-emitting sites in separate code - the parent
    # request capture template, the per-child select template, and the response
    # path appended by hand - so each is pinned by a shape only that site
    # produces. Without this the fixture could quietly stop reaching one.
    for why, pattern in (
            ('the parent request capture',
             r"`DFF_DOM\(clk, rst_n, paddr_q, apbReg\.paddr\)"),
            ('the transaction-active flop',
             r"`SCFF_DOM\(clk, rst_n, trans_active, set_trans_active, pready\)"),
            ('the per-child select flop',
             r"`SCFF_DOM\(clk, rst_n, apbReg_uLeafA_psel, apbReg_uLeafA_next_psel,"),
            ('the parent response path',
             r"`DFF_DOM\(clk, rst_n, pready, apbReg_next_pready\)")):
        if not re.search(pattern, text):
            raise AssertionError(
                f"apbDecode emits nothing matching {pattern!r}, so {why} is not "
                f"covered by this fixture")
    return True


def check_router_and_handler_share_the_bus_domain(emitted):
    """The router and the handler of one decode tree are clocked by one domain.

    They are the two ends of one APB segment, so a mismatch would put a clock
    crossing on the handshake itself. Two generators read the domain separately,
    and this is the only case that compares their answers. Each module's flop
    clock is its own port name, so it is followed through the binds up to the
    net of the container both sit in: the router's own instance in top, the
    handler's through its leaf."""
    topBinds = {inst: dict(binds) for inst, binds in
                _instance_binds(emitted[REGS_CONTAINER], 'top module').items()}
    leafBinds = {inst: dict(binds) for inst, binds in
                 _instance_binds(emitted[REGS_LEAF], 'leafA module').items()}
    handler = next(name for name in leafBinds if name.endswith('leafA_regs'))
    domains = {
        'apbDecode': {topBinds['uAPBDecode'][arg]
                      for _name, arg in _flop_calls(emitted[REGS_ROUTER])},
        'leafA_regs': {topBinds['uLeafA'][leafBinds[handler][arg]]
                       for _name, arg in _flop_calls(emitted[REGS_HANDLER])},
    }
    if domains['apbDecode'] != domains['leafA_regs'] or len(domains['apbDecode']) != 1:
        raise AssertionError(
            f"the router is clocked by {sorted(domains['apbDecode'])} and its "
            f"handler by {sorted(domains['leafA_regs'])}; one decode tree is one "
            f"bus domain, and each module must carry exactly that one")
    return True


def check_regs_handler_pslverr_tied_low(emitted):
    """The handler never asserts pslverr: every access ACKs, and an unmapped
    read returns 32'hBADD_C0DE."""
    text = emitted[REGS_HANDLER]
    _expect(text, "pslverr = 1'b0;", 'the handler never asserts pslverr',
            'leafA_regs')
    _expect(text, 'Every access completes without', 'the handler '
            'keeps its APB-ready comment', 'leafA_regs')
    _refute(text, 'slverr;', 'the handler drives pslverr from no slverr signal',
            'leafA_regs')
    return True


def check_regs_handler_off_bus_port_list(emitted):
    """A handler serving memories on another clock still declares only the
    bus pair: the memories' block-side ports carry their own clock."""
    lines = _sv_wrapper_input_lines(emitted[REGS_HANDLER], 'leafA_regs module')
    if lines != ['input clkSlow,', 'input rstBus_n']:
        raise AssertionError(f"leafA_regs declares {lines}, expected "
                             f"['input clkSlow,', 'input rstBus_n']")
    return True


def check_regs_handler_off_bus_flops_on_bus_domain(emitted):
    """Every flop in a handler serving memories on another clock is on the
    bus clock/reset."""
    _assert_flops_clocked_by(emitted[REGS_HANDLER], 'clkSlow', 'rstBus_n',
                             'leafA_regs')
    return True


def check_memory_instance_off_bus_binds(emitted):
    """A regAccess memory on leafA's clk, off the clkSlow register bus, binds
    the handler's port B to clkSlow and the block-side port A to clk."""
    expected = (('clkA', 'clk'), ('clkB', 'clkSlow'))
    for name, bound in _memory_instance_binds(emitted, 'leafA module').items():
        if tuple(bound[-2:]) != expected:
            raise AssertionError(
                f"leafA memory {name} ends with {tuple(bound[-2:])}, expected "
                f"{expected}")
    return True


# The handler's own `apb_if.dst`/`memory_if.src`/`status_if.src` ports carry
# no parameter override, so linting rtl/leafA_regs.sv standalone elaborates
# every one of those interfaces at its type's default (`logic`, 1 bit). The
# lint therefore elaborates the emitted leaf, which binds the memory_if and
# status_if ports to real structs, under a wrapper supplying the APB
# interface from the fixture's shared package.
_LEAF_LINT_WRAPPER = """\
module leafA_regs_lint_top
    import shared_package::*;
(
    input clk, clkSlow, rstMain_n, rstBus_n
);
    apb_if #(.addr_t(apbAddrSt), .data_t(apbDataSt)) apbReg();

    {leaf_module} #(.CFG_WIDTH(40)) dut (
        .regs(apbReg),
        .clk(clk), .clkSlow(clkSlow),
        .rstMain_n(rstMain_n), .rstBus_n(rstBus_n)
    );
endmodule
"""


def check_regs_handler_off_bus_lints_clean(fixture, emitted):
    """The emitted handler, and the leaf instantiating it, its memories and
    regAccessor, lint clean under verilator (--lint-only --no-timing, no -Wall, the
    default reset style). CFG_WIDTH is bound in the wrapper because the
    wrapper is the elaborated top."""
    db = os.path.join(fixture, 'regs.db')
    shared_pkg = os.path.join(fixture, 'rtl', 'shared_package.sv')
    accessor = os.path.join(fixture, 'rtl', 'regAccessor.sv')
    for path in (shared_pkg, accessor):
        gen = _arch2code('--db', db, '-r', '--systemVerilog', '--file', path,
                         cwd=fixture)
        if gen.returncode != 0:
            raise AssertionError(
                f"generating {os.path.relpath(path, fixture)} failed:\n{gen.stdout}\n{gen.stderr}")

    leaf_module_match = re.search(r'(?m)^module\s+(\w+)', emitted[REGS_LEAF])
    if not leaf_module_match:
        raise AssertionError(f"{REGS_LEAF} declares no module; cannot lint the "
                             f"handler through it")
    leaf_module = leaf_module_match.group(1)
    common_dir = os.path.dirname(FLOPS_SV)
    apb_if_dir = os.path.join(base_dir, 'interfaces', 'apb')
    status_if_dir = os.path.join(base_dir, 'interfaces', 'status')

    with tempfile.TemporaryDirectory() as tmp:
        wrapper_path = os.path.join(tmp, 'leafA_regs_lint_top.sv')
        with open(wrapper_path, 'w') as f:
            f.write(_LEAF_LINT_WRAPPER.format(leaf_module=leaf_module))

        cmd = (['verilator', '--lint-only', '--no-timing',
                '--top-module', 'leafA_regs_lint_top', '+libext+.sv',
                '-y', common_dir, '-y', MEMORY_IF_DIR, '-y', apb_if_dir,
                '-y', status_if_dir,
                f'+incdir+{common_dir}', f'+incdir+{MEMORY_IF_DIR}',
                f'+incdir+{apb_if_dir}', f'+incdir+{status_if_dir}',
                FLOPS_SV, ASSERTS_SVH, shared_pkg,
                os.path.join(fixture, 'rtl', 'top_package.sv'),
                os.path.join(fixture, REGS_HANDLER),
                accessor,
                os.path.join(fixture, REGS_LEAF),
                wrapper_path])
        result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise AssertionError(
            f"the handler fails to lint:\n{result.stdout}{result.stderr}")
    return True


def check_router_default_domain(emitted):
    """A router in the DEFAULT domain uses the same parameterized spelling.

    One spelling, unconditionally: an emitter that fell back to the bare macro
    whenever the clock happens to be named `clk` would leave two forms in the
    tree and the domain-correct one exercised by nothing shipped.

    apbDecode declares no clocks:/resets: of its own here (its bus domain is
    derived from the register-bus feed elsewhere), so absent that
    derivation it takes the implicit clk/rst_n floor - not leafA's
    rstMain_n, which only leafA itself declares."""
    text = emitted[REGS_ROUTER]
    line = _block_module_input_line(text, 'default-domain apbDecode module')
    if line != 'input clk, rst_n':
        raise AssertionError(f"apbDecode port list is {line!r}, expected "
                             f"'input clk, rst_n'")
    _assert_flops_clocked_by(text, 'clk', 'rst_n', 'default-domain apbDecode')
    return True


# ------------------------------------------- router bound onto bus nets --
#
# A hasVl router whose implicit clk/rst_n the instance map binds onto
# container nets of other names (busClk/busRst_n). The router module, its
# verilated SV wrapper and the container instantiating it are three emission
# sites for the same port names, and each pair must agree for the result to
# elaborate, so the fixture is linted rather than only read. With
# extra_reset the router also declares rstExtra_n, mapped onto the same
# busRst_n net as rst_n: two ports on one net, each needing its own bind.
ROUTER_PORTS_PROJECT = """yamlFormat: 2
projectName: routerPorts
topInstance: uTop

projectFiles:
    - ../../yaml/top.yaml

clocks:
    busClk: { desc: "the register bus clock", default: true, period: 1, timeUnit: ns }

resets:
    busRst_n: { desc: "the register bus reset", default: true, clock: busClk }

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

ROUTER_PORTS_ROUTER = 'rtl/apbDecode.sv'
ROUTER_PORTS_WRAPPER = 'verif/apbDecode_hdl_sv_wrapper.sv'
ROUTER_PORTS_CONTAINER = 'rtl/top.sv'
# Every RTL file the container's elaboration reaches, in dependency order.
ROUTER_PORTS_RTL = ('rtl/top_package.sv', 'rtl/cpu.sv', ROUTER_PORTS_ROUTER,
                    'rtl/leafA_regs.sv', 'rtl/leafA.sv', ROUTER_PORTS_CONTAINER)


def _router_ports_design(extra_reset):
    busDomain = ('        clocks:\n            busClk: { default: true }\n'
                 '        resets:\n            busRst_n: { clock: busClk }\n')
    routerLines = '        hasVl: true\n'
    extraMap = ''
    if extra_reset:
        routerLines += ('        resets:\n'
                        '            rst_n:      { default: true }\n'
                        '            rstExtra_n: { }\n')
        extraMap = ', rstExtra_n: busRst_n'
    busMap = 'clocks: { clk: busClk }, resets: { rst_n: busRst_n }'
    return (APB_PREAMBLE + "\nblocks:\n"
            + render_plain_block('top', extra_block_lines=busDomain)
            + render_plain_block('cpu')
            + render_router('apbDecode', 'top', extra_block_lines=routerLines)
            + render_leaf('leafA')
            + f"""
instances:
    uTop:       {{ container: top, instanceType: top }}
    uCPU:       {{ container: top, instanceType: cpu, {busMap} }}
    uAPBDecode: {{ container: top, instanceType: apbDecode,
                  clocks: {{ clk: busClk }}, resets: {{ rst_n: busRst_n{extraMap} }} }}
    uLeafA:     {{ container: top, instanceType: leafA, addressGroup: top, {busMap} }}

connections:
    - {{ interface: apbReg, src: uCPU, dst: uAPBDecode }}

registers:
    - {{ register: cfgA, regType: rw, block: leafA, structure: cfgRegSt, desc: "leafA configuration" }}
""")


def _generate_router_ports(extra_reset):
    return _generate_clk_member(
        project=ROUTER_PORTS_PROJECT, design=_router_ports_design(extra_reset),
        files=(*ROUTER_PORTS_RTL, ROUTER_PORTS_WRAPPER),
        prefix='routerports_', db_name='routerPorts.db')


def _lint(fixture, top_module, files, where):
    """verilator --lint-only of `files` elaborated from `top_module`, with the
    flag shape of check_regs_handler_off_bus_lints_clean."""
    common_dir = os.path.dirname(FLOPS_SV)
    intf_dirs = [os.path.join(base_dir, 'interfaces', name) for name in ('apb', 'status')]
    cmd = (['verilator', '--lint-only', '--no-timing',
            '--top-module', top_module, '+libext+.sv', '-y', common_dir,
            f'+incdir+{common_dir}']
           + [arg for d in intf_dirs for arg in ('-y', d, f'+incdir+{d}')]
           + [FLOPS_SV, ASSERTS_SVH]
           + [os.path.join(fixture, rel) for rel in files])
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise AssertionError(f"{where} fails to lint:\n{result.stdout}{result.stderr}")
    return True


def _check_router_bound_onto_bus_nets(fixture, emitted, port_line, binds):
    text = emitted[ROUTER_PORTS_ROUTER]
    line = _block_module_input_line(text, 'apbDecode module')
    if line != port_line:
        raise AssertionError(f"apbDecode port list is {line!r}, expected {port_line!r}")
    _assert_flops_clocked_by(text, 'clk', 'rst_n', 'apbDecode')
    _assert_instance_tail(
        _instance_binds(emitted[ROUTER_PORTS_CONTAINER], 'top module'), 'top module',
        {'uAPBDecode': binds})
    _lint(fixture, 'apbDecode_hdl_sv_wrapper',
          ('rtl/top_package.sv', ROUTER_PORTS_ROUTER, ROUTER_PORTS_WRAPPER),
          'the router through its verilated SV wrapper')
    return _lint(fixture, 'top', ROUTER_PORTS_RTL,
                 'the container instantiating the router')


def check_router_keeps_declared_ports(fixture, emitted):
    """A router whose clk/rst_n its instance binds to busClk/busRst_n declares
    clk/rst_n like any other block, so its verilated SV wrapper, which binds the
    declared names, and its container both elaborate."""
    return _check_router_bound_onto_bus_nets(
        fixture, emitted, 'input clk, rst_n',
        [('clk', 'busClk'), ('rst_n', 'busRst_n')])


def check_router_two_resets_on_one_net(fixture, emitted):
    """Two router resets bound to the same bus net each get their own bind:
    no pin is bound twice and neither reset is left unconnected."""
    return _check_router_bound_onto_bus_nets(
        fixture, emitted, 'input clk, rst_n, rstExtra_n',
        [('clk', 'busClk'), ('rst_n', 'busRst_n'), ('rstExtra_n', 'busRst_n')])


# A router declaring neither clk nor rst_n: its one clock regClk carries two
# resets, and addressBlock: clock:/reset: name regClk and the non-default
# regBusRst_n as the register bus's own.
ROUTER_BUS_PORTS_ROUTER = render_router(
    'apbDecode', 'top', extra_block_lines=(
        '        hasVl: true\n'
        '        clocks:\n'
        '            regClk: { default: true }\n'
        '        resets:\n'
        '            regRst_n:    { default: true, clock: regClk }\n'
        '            regBusRst_n: { clock: regClk }\n')) + (
    '            clock: regClk\n'
    '            reset: regBusRst_n\n')


def _router_bus_ports_design():
    busDomain = ('        clocks:\n            busClk: { default: true }\n'
                 '        resets:\n            busRst_n: { clock: busClk }\n')
    busMap = 'clocks: { clk: busClk }, resets: { rst_n: busRst_n }'
    return (APB_PREAMBLE + "\nblocks:\n"
            + render_plain_block('top', extra_block_lines=busDomain)
            + render_plain_block('cpu')
            + ROUTER_BUS_PORTS_ROUTER
            + render_leaf('leafA')
            + f"""
instances:
    uTop:       {{ container: top, instanceType: top }}
    uCPU:       {{ container: top, instanceType: cpu, {busMap} }}
    uAPBDecode: {{ container: top, instanceType: apbDecode,
                  clocks: {{ regClk: busClk }},
                  resets: {{ regRst_n: busRst_n, regBusRst_n: busRst_n }} }}
    uLeafA:     {{ container: top, instanceType: leafA, addressGroup: top, {busMap} }}

connections:
    - {{ interface: apbReg, src: uCPU, dst: uAPBDecode }}

registers:
    - {{ register: cfgA, regType: rw, block: leafA, structure: cfgRegSt, desc: "leafA configuration" }}
""")


def check_router_runs_on_its_addressblock_bus_ports(fixture, emitted):
    """A router whose addressBlock: names regClk/regBusRst_n as its bus clock
    and reset declares its own ports and runs every flop on that pair: not
    on clk/rst_n, which it does not declare, nor on its default reset
    regRst_n, nor on the container nets busClk/busRst_n its instance binds
    them to."""
    text = emitted[ROUTER_PORTS_ROUTER]
    line = _block_module_input_line(text, 'apbDecode module')
    if line != 'input regClk, regRst_n, regBusRst_n':
        raise AssertionError(f"apbDecode port list is {line!r}, expected "
                             f"'input regClk, regRst_n, regBusRst_n'")
    _assert_flops_clocked_by(text, 'regClk', 'regBusRst_n', 'apbDecode')
    for name in ('clk', 'rst_n'):
        if re.search(rf'\b{name}\b', text):
            raise AssertionError(
                f"apbDecode names {name!r}, which it does not declare; its bus "
                f"clock and reset are regClk and regBusRst_n")
    _assert_instance_tail(
        _instance_binds(emitted[ROUTER_PORTS_CONTAINER], 'top module'), 'top module',
        {'uAPBDecode': [('regClk', 'busClk'), ('regRst_n', 'busRst_n'),
                        ('regBusRst_n', 'busRst_n')]})
    _lint(fixture, 'apbDecode_hdl_sv_wrapper',
          ('rtl/top_package.sv', ROUTER_PORTS_ROUTER, ROUTER_PORTS_WRAPPER),
          'the router through its verilated SV wrapper')
    return _lint(fixture, 'top', ROUTER_PORTS_RTL,
                 'the container instantiating the router')


def _assert_router_rejected(feed_clock, router_clocks, expected_clocks):
    """A router declaring more than one clock is an ERROR.

    A router's clock set is exactly its declared clocks: (or the implicit clk),
    and a router is single-clock: every flop runs on the register bus clock, so
    a second declared clock would be emitted as a port nothing clocks. Both the
    exit status and the message are asserted. The message has to name the
    router, both clocks, and the condition - telling the author to merge the two
    domains is a dead end, because the router does not own the bus clock it is
    given.

    No remedy is asserted: these cases pin the rule, not the wording of its
    fix."""
    fixture, _db, built = _build_regs(feed_clock, router_clocks=router_clocks)
    try:
        if built.returncode == 0:
            raise AssertionError(
                f"a router carrying clocks: {router_clocks} with the feed on "
                f"{feed_clock} built successfully; a multi-domain router is not "
                f"supported and must be rejected")
        report = built.stdout + built.stderr
        for needle in ["'apbDecode'", 'single-domain module',
                       *[f"'{clock}'" for clock in expected_clocks]]:
            if needle not in report:
                raise AssertionError(
                    f"the rejection does not mention {needle!r}, so the author "
                    f"cannot tell which block or which clocks to fix:\n{report}")
    finally:
        remove_tree(fixture)
    return True


def check_router_extra_clock_rejected():
    """A router explicitly declaring two clocks is rejected: a block's own
    clocks: declaration is exhaustive, so nothing but the block's own YAML
    can widen its set past one domain, and
    declaring a second clock: entry is the measured shape of that."""
    return _assert_router_rejected(None, ['clk', 'clkSlow'], ('clk', 'clkSlow'))


def check_router_extra_clock_rejected_bus_first():
    """The same rejection when declaration order happens to put a DIFFERENT
    clock first than the register bus's own.

    This pins the rule as being about the CARDINALITY of the router's
    declared clocks rather than their order: the router still declares a
    second clock port that nothing clocks, and the supported shape is one
    domain."""
    return _assert_router_rejected(None, ['clkSlow', 'clk'], ('clk', 'clkSlow'))


def check_release_cycles_default():
    """The schema default is the count that leaves an existing 1 ns project's
    release where an absolute 5 ns put it (edges at 3, 4, 5 ns)."""
    with open(os.path.join(base_dir, 'config', 'schema.yaml')) as f:
        schema = yaml.safe_load(f)
    if schema['resets']['releaseCycles'] != 'optional(3)':
        raise AssertionError(
            f"resets.releaseCycles is {schema['resets']['releaseCycles']!r}, "
            f"expected 'optional(3)'")
    return True


def main():
    print("=" * 72)
    print("Clock / reset port emission")
    print("=" * 72)
    ok = [_run_case('every timeUnit the schema admits has an sc_time spelling',
                    check_time_unit_map_covers_schema),
          _run_case('resets.releaseCycles defaults to 3',
                    check_release_cycles_default),
          _run_case('every flop family has a _DOM variant in all three reset styles',
                    check_flops_clk_variant_per_family),
          _run_case('every bare flop macro is an alias, not a second body',
                    check_flops_bare_macro_is_an_alias),
          _run_case('A2C_RESET_NONE matches the pre-change file\'s FPGA default',
                    check_flops_none_matches_pre_change_fpga_default),
          _run_case('the default reset style matches the fork, unconditionally',
                    check_flops_default_matches_fork),
          _run_case('every flop macro lints clean in every reset style and alias',
                    check_flops_lint_clean_every_reset_style),
          _run_case('conflicting reset styles and RST fail to compile',
                    check_flops_reset_style_conflicts_fail),
          _run_case('every flop macro resets as its reset style names',
                    check_flops_reset_behaviour_every_style),
          _run_case('a router explicitly declaring two clocks is rejected',
                    check_router_extra_clock_rejected),
          _run_case('a two-clock router is rejected however declaration order '
                    'sorts the bus clock',
                    check_router_extra_clock_rejected_bus_first)]

    fixture, emitted = _generate()
    try:
        cases = [
            ('a leaf in a non-default domain names neither clk nor rst_n',
             check_non_default_domain_port_list),
            ('three clocks and two resets on one input line, canonical order',
             check_multi_domain_port_list),
            ('a block reached from two domains carries both clocks',
             check_two_clock_port_list),
            ('the container declares the union of its children',
             check_container_port_list),
            ("a container binds each child's own clock and reset port names",
             check_container_binds_child_port_names),
            ("a container's bind list is the child's port list",
             check_container_binds_are_the_child_port_lists),
            ("a container binds a foreign child's spelling to its own signals",
             check_container_binds_foreign_child),
            ('no instantiation binds a literal clk/rst_n the child lacks',
             check_container_binds_no_literal_clk),
            ('the SV wrapper port list is the module port list',
             check_wrapper_port_list_matches_module),
            ('the SV wrapper keeps its own one-per-line port style',
             check_wrapper_keeps_per_line_style),
            ('the SV wrapper binds every clock and reset in order',
             check_wrapper_dut_bindings),
            ('a variant trampoline declares and forwards the same list',
             check_variant_trampoline),
            ('one gated clock signal per clock, at its own period and unit',
             check_sc_clock_per_declared_period),
            ('one clock thread per clock over the shared gated toggler',
             check_one_clock_thread_per_clock),
            ('a gated clock rejects a half period off the lockstep step',
             check_gated_clock_rejects_off_step_half_period),
            ('a gated clock free-runs once the sync link is lost',
             check_gated_clock_free_runs_after_link_loss),
            ('one sc_signal per reset, born released',
             check_reset_signal_per_reset),
            ('clocks and resets start at each simulator\'s time-0 level',
             check_time_zero_levels_per_simulator),
            ('each reset releases after its own releaseCycles edges of its '
             'own clock', check_release_counts_own_clock),
            ('no wrapper releases a reset at an absolute time',
             check_release_is_not_absolute_time),
            ('one driver thread per reset, distinctly named',
             check_one_driver_thread_per_reset),
            ('the SC wrapper binds every domain the DUT declares',
             check_sc_wrapper_binds_every_domain),
            ('a BFM binds names the wrapper declares',
             check_bfm_binds_names_the_wrapper_declares),
            ("a BFM is clocked by its own connection's domain",
             check_bfm_binds_its_own_connection_domain),
            ('a leaf wholly in a non-default domain aliases clk and rst_n',
             check_alias_non_default_domain),
            ('a leaf already carrying clk and rst_n gets no alias',
             check_alias_absent_default_domain),
            ('a multi-domain leaf whose first clock is clk gets no alias',
             check_alias_absent_multi_domain_clk_first),
        ]
        ok += [_run_case(label, lambda fn=fn: fn(emitted)) for label, fn in cases]
    finally:
        remove_tree(fixture)

    fixture, emitted = _generate_regs(None)
    try:
        ok += [_run_case(label, lambda fn=fn: fn(emitted)) for label, fn in (
            ('a default-domain register handler uses the same parameterized macro',
             check_regs_handler_default_domain),
            ('a default-domain router uses the same parameterized macro',
             check_router_default_domain),
            ('a default-domain memory primitive binds the default clock',
             check_memory_instance_default_domain),
            ('a renamed default reset aliases rst_n independently of the clock',
             check_alias_reset_independent_of_clock),
        )]
    finally:
        remove_tree(fixture)

    fixture, emitted = _generate_regs('clkSlow')
    try:
        ok += [_run_case(label, lambda fn=fn: fn(emitted)) for label, fn in (
            ('a non-default-domain register handler uses the same '
             'parameterized macro', check_regs_handler_non_default_domain),
            ('the handler qualifies its select terms with its own resolved reset',
             check_regs_handler_reset_term),
            ("a routed leaf binds its generated handler's own clock/reset names",
             check_leaf_binds_its_generated_handler),
            ('a memory primitive is clocked by the domain of the channels '
             'reaching it', check_memory_instance_binds_the_accessor_domain),
            ('the handler carries the bus domain, not the served block\'s set',
             check_regs_handler_is_not_its_owning_block),
            ('a non-default-domain router uses the same parameterized macro',
             check_router_non_default_domain),
            ('the router and its handler share one bus domain',
             check_router_and_handler_share_the_bus_domain),
            ("the handler keeps pslverr 1'b0",
             check_regs_handler_pslverr_tied_low),
        )]
    finally:
        remove_tree(fixture)

    fixture, emitted = _generate_regs('clkSlow', memories_off_bus=True)
    try:
        ok += [_run_case(label, lambda fn=fn: fn(emitted)) for label, fn in (
            ('a handler serving memories on another clock declares only the '
             'bus pair', check_regs_handler_off_bus_port_list),
            ('every flop in that handler is on the bus domain',
             check_regs_handler_off_bus_flops_on_bus_domain),
            ("the leaf binds that handler's bus pair only",
             check_leaf_binds_its_generated_handler),
            ("that handler keeps pslverr 1'b0",
             check_regs_handler_pslverr_tied_low),
            ('the memory binds port B to the register clock and port A to its '
             'own clock', check_memory_instance_off_bus_binds),
            ('that handler and its leaf lint clean under verilator',
             lambda emitted, fixture=fixture: check_regs_handler_off_bus_lints_clean(
                 fixture, emitted)),
        )]
    finally:
        remove_tree(fixture)

    for label, extra_reset, check in (
            ('a router bound onto bus nets keeps its declared clk/rst_n and '
             'lints clean with its wrapper and container',
             False, check_router_keeps_declared_ports),
            ('a router with two resets on one bus net binds each reset once',
             True, check_router_two_resets_on_one_net)):
        fixture, emitted = _generate_router_ports(extra_reset)
        try:
            ok.append(_run_case(label, lambda: check(fixture, emitted)))
        finally:
            remove_tree(fixture)

    fixture, emitted = _generate_clk_member(
        project=ROUTER_PORTS_PROJECT, design=_router_bus_ports_design(),
        files=(*ROUTER_PORTS_RTL, ROUTER_PORTS_WRAPPER),
        prefix='routerbusports_', db_name='routerPorts.db')
    try:
        ok.append(_run_case(
            "a router runs on its addressBlock: bus clock and reset ports, "
            "not clk/rst_n", lambda: check_router_runs_on_its_addressblock_bus_ports(
                fixture, emitted)))
    finally:
        remove_tree(fixture)

    fixture, emitted = _generate_clk_member()
    try:
        ok += [_run_case('a clock named clk that is not first still skips the alias',
                         lambda: check_alias_clk_member_not_first_skips_alias(emitted)),
              _run_case('the alias RHS is the block\'s own clock/reset, not a shared literal',
                         lambda: check_alias_value_is_not_a_shared_literal(emitted))]
    finally:
        remove_tree(fixture)

    fixture, emitted = _generate_clk_member(
        project=NO_RESET_PROJECT, design=NO_RESET_DESIGN,
        files=(NO_RESET_WRAPPER,), switch='--systemc',
        prefix='noresetctor_', db_name='noreset.db')
    try:
        ok += [_run_case('a hasVl block with a clock, no resets, and no ports '
                         'renders no stray comma in its constructor init list',
                         lambda: check_ctor_init_no_stray_comma(emitted))]
    finally:
        remove_tree(fixture)

    print()
    if all(ok):
        print("RESULT: all clock/reset emission checks passed")
        return 0
    print(f"RESULT: {ok.count(False)} of {len(ok)} clock/reset emission checks failed")
    return 1


if __name__ == '__main__':
    sys.exit(main())
