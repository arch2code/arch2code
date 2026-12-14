#!/usr/bin/env python3
"""Each variant package holds a register model that reads and writes the bits
the RTL decoder serves, and an env that wires every port's agent.

A register class that disagrees with the decoder on its width, a field's
position or its access fails every register test against the RTL, and a
uvm_mem that steps by a different stride from the decoder reads the wrong row.
A memory's n_bits is its row width at the variant, since a wider n_bits makes
a full-width write read back masked. The decoder sizes its row stride for the
widest variant's row, which UVM 1.2 cannot derive from n_bits, so the default
map is an a2c_reg_map and each memory gets set_mem_stride() with the decoder's
stride. The decoder flops padding like any field, so padding fields are
modelled with the register's access and reset. The design drives ro and ext
registers, so both are volatile.

uvm_mem accepts only RW or RO, so a write-only memory is RW with WO map
rights. With one map UVM reports its access as RW, and the built-in memory
sequences would read it back, so the register block must set NO_MEM_TESTS on
it, and on no other memory.

The fixture is the two-variant register fixture of test_uvm_register_view.py,
plus a default value on the padded register, an ext register with a default
value, two memories whose worst-case row is 40 bits, so their stride is 8
bytes while both variants' rows are at most 32 bits: wtbl is write-only and
ptbl is rw, and qtbl, whose worst-case row is 72 bits, so its stride is 16
bytes while its rows are 48 and 64 bits, two bus words. ubDut also masters a
second APB bus through port mst. Offsets
come from the view, which test_uvm_register_view.py checks against the
firmware header. Everything else is worked out here from the YAML.

The env must create one agent per port with its config, one transaction
counter for the DUT stream output, one for mst, an APB data path the DUT
masters, and none for the input or the APB register bus,
and an explicit predictor on the register bus agent's monitor with
auto-predict off. Every port's monitor also feeds a transaction digest of
its own. Its register model starts at its reset values, and write_reg()
writes a register and reads it back. Every
agent's config carries the role opposite its port's direction, so the agent
on mst, where the DUT is the master, is A2C_DST and the register bus agent
A2C_SRC, and the env sets no agent passive. The AXI port rdM binds no id_t,
so its config sets id_unbound. rdS binds one, and no other port's config sets
it.

In paired mode, which the env reads from the testbench's a2c_dual_dut, the env
also fetches every port's <port>_model interface into its config's model_vif,
gives each counter and each digest the model monitor's stream, lists every
agent's model_cmp
that is set and gives it to the port's digest, which asks it at the end
whether it paired every item, marks the counted ports' comparators as
counted, and creates the
midstream guard over the counters and comparators. The guard hears every
write on the DUT lane's register bus through a2c_reg_write_subscriber, which
resolves it against the register map. The guard gets the map, and the bus
agent's comparator gets the guard, which judges each read it compares. None
of this happens outside paired mode:
the vif fetches, the guard and everything connect_phase adds sit under
dual_dut, so a single-mode or rtl run builds and connects what it did before.
The env's model_stable_point() calls stable_point() on each listed comparator
with auto_stable set.

Each register samples its fields at the bits the decoder serves them on, and
the block samples each register's offset by direction, with no write bin for a
read-only register. Both covergroups exist only when the env's
include_coverage() call allows them, which a UVM_COV=1 build does, and the env
turns sampling on after building the model.

An agent whose port binds no parameter is spelled with no #(), which no port
of the fixture exercises, so the typedef lines are also checked on a port
built here.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile

from _addrctl_helpers import base_dir, test_dir
from _tmp_helpers import remove_tree
from pysrc.processYaml import projectOpen
import test_uvm_register_view as regView
from templates.systemVerilog import uvmPkg


EXTRA_EDITS = [
    ('    ubAlignBaseSt:\n',
     '    ubMemSt:\n'
     '        x: { varType: ubPT, desc: "First parameter-width member" }\n'
     '        y: { varType: ubPT, desc: "Second parameter-width member" }\n'
     '        z: { varType: ubDataT, desc: "Fixed member" }\n'
     '    ubQuadSt:\n'
     '        w: { varType: ubWordT, desc: "Fixed word" }\n'
     '        z: { varType: ubDataT, desc: "Fixed member" }\n'
     '        x: { varType: ubPT, desc: "First parameter-width member" }\n'
     '        y: { varType: ubPT, desc: "Second parameter-width member" }\n'
     '    ubAlignBaseSt:\n'),
    ('register: aligned, regType: rw, block: ubDut, structure: ubAlignSt,',
     'register: aligned, regType: rw, block: ubDut, structure: ubAlignSt, defaultValue: 0x030201,'),
    ('\nmemories:\n',
     '    - { register: ext, regType: ext, block: ubDut, structure: ubSt, defaultValue: 3, desc: "External" }\n'
     '\nmemories:\n'
     '    - { memory: wtbl, block: ubDut, structure: ubMemSt, wordLines: 4, addressStruct: ubIdxSt, '
     'regAccess: wo, desc: "Write-only table on an 8-byte stride" }\n'
     '    - { memory: ptbl, block: ubDut, structure: ubMemSt, wordLines: 4, addressStruct: ubIdxSt, '
     'regAccess: rw, desc: "Table on an 8-byte stride" }\n'
     '    - { memory: qtbl, block: ubDut, structure: ubQuadSt, wordLines: 4, addressStruct: ubIdxSt, '
     'regAccess: rw, desc: "Two-word table on a 16-byte stride" }\n'),
]

# ubDut masters a second APB bus, port mst, served by uSlave.
MASTER_EDITS = [
    ('            out: { interface: ubStream, direction: src }\n',
     '            out: { interface: ubStream, direction: src }\n'
     '            mst: { interface: ubRegs, direction: src }\n'),
    ('    ubRouter:\n        desc: "APB register decoder"',
     '    ubSlave:\n'
     '        desc: "APB slave the DUT masters"\n'
     '        hasMdl: true\n'
     '        hasTb: false\n'
     '        hasRtl: false\n'
     '        hasVl: false\n'
     '    ubRouter:\n        desc: "APB register decoder"'),
    ('    uRouter: { container: ubTb',
     '    uSlave:  { container: ubTb, instanceType: ubSlave,  instGroup: top }\n'
     '    uRouter: { container: ubTb'),
    ('    - { interface: ubRegs, src: uCpu, dst: uRouter }',
     '    - { interface: ubRegs, src: uCpu, dst: uRouter }\n'
     '    - { interface: ubRegs, src: uDut, srcport: mst, dst: uSlave, name: mstLink }'),
]

EXTRA_EDITS = EXTRA_EDITS + MASTER_EDITS

UB_W = regView.UB_W
UB_D = regView.UB_D


def edit_fixture(project):
    regView.edit_fixture(project)
    path = os.path.join(project, regView.ARCH)
    with open(path) as f:
        text = f.read()
    for old, new in EXTRA_EDITS:
        if text.count(old) != 1:
            raise RuntimeError(f"fixture no longer carries the single anchor {old!r}")
        text = text.replace(old, new)
    with open(path, 'w') as f:
        f.write(text)


def make(project, target):
    env = os.environ.copy()
    env['NO_COLOR'] = '1'
    cmd = ['make', '-j8', '-C', project, f'REPO_ROOT={project}', f'A2C_ROOT={base_dir}',
           f'A2C_PRJ_YAML={os.path.join(project, regView.PROJECT)}', target]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=600, env=env)


def configure(field, width, lsb, access, volatile, reset, isRand):
    return (f'{field}.configure(this, {width}, {lsb}, "{access}", {volatile}, '
            f"{width}'h{reset:x}, 1, {isRand}, 0);")


def expected_regmodel(variant, offsets):
    w = UB_W[variant]
    lines = [
        'class ubDut_reg_ctrl extends uvm_reg;',
        'super.new(name, 8, build_coverage(UVM_CVR_FIELD_VALS));',
        'data: coverpoint data[7:0];',
        configure('data', 8, 0, 'RW', 0, 0, 1),
        'class ubDut_reg_cfg extends uvm_reg;',
        f'super.new(name, {8 + w}, build_coverage(UVM_CVR_FIELD_VALS));',
        f'hi: coverpoint data[{7 + w}:{w}];',
        f'lo: coverpoint data[{w - 1}:0];',
        configure('hi', 8, w, 'RW', 0, 0, 1),
        configure('lo', w, 0, 'RW', 0, 5, 1),
        'class ubDut_reg_wide extends uvm_reg;',
        'super.new(name, 40, build_coverage(UVM_CVR_FIELD_VALS));',
        'word: coverpoint data[39:8];',
        'tag: coverpoint data[7:0];',
        configure('word', 32, 8, 'RO', 1, 0, 0),
        configure('tag', 8, 0, 'RO', 1, 0, 0),
        'class ubDut_reg_aligned extends uvm_reg;',
        'super.new(name, 24, build_coverage(UVM_CVR_FIELD_VALS));',
        configure('a', 8, 16, 'RW', 0, 3, 1),
        configure('reserved0', 8, 8, 'RW', 0, 2, 1),
        configure('b', 8, 0, 'RW', 0, 1, 1),
        'class ubDut_reg_ext extends uvm_reg;',
        'super.new(name, 8, build_coverage(UVM_CVR_FIELD_VALS));',
        configure('data', 8, 0, 'RW', 1, 3, 1),
        'class ubDut_reg_block extends uvm_reg_block;',
        'covergroup cg_map with function sample(uvm_reg_addr_t map_offset, bit is_read);',
    ] + [f"bins {name} = {{'h{offsets[name]:x}}};" for name in ('ctrl', 'cfg', 'wide', 'aligned', 'ext')] + [
        # Only wide is read-only, so only its write is out of reach.
        'reg_x_dir: cross reg_addr, dir {',
        'ignore_bins wide_write = binsof(reg_addr.wide) && binsof(dir.write);',
        'super.new(name, build_coverage(UVM_CVR_ADDR_MAP));',
        'a2c_uvm_pkg::a2c_reg_map a2c_map;',
        'lut = new("lut", 8, 8, "RW", UVM_NO_COVERAGE);',
        f'tbl = new("tbl", {UB_D[variant]}, {8 + w}, "RO", UVM_NO_COVERAGE);',
        # Rows of 2 * UB_W + 8 bits, at most 32, on an 8-byte stride. uvm_mem
        # takes no WO, so the map rights say write-only and NO_MEM_TESTS keeps
        # the memory sequences off it.
        f'wtbl = new("wtbl", 4, {8 + 2 * w}, "RW", UVM_NO_COVERAGE);',
        'uvm_resource_db#(bit)::set({"REG::", wtbl.get_full_name()}, "NO_MEM_TESTS", 1, this);',
        f'ptbl = new("ptbl", 4, {8 + 2 * w}, "RW", UVM_NO_COVERAGE);',
        # Rows of 40 + 2 * UB_W bits, two bus words, on a 16-byte stride.
        f'qtbl = new("qtbl", 4, {40 + 2 * w}, "RW", UVM_NO_COVERAGE);',
        'a2c_map = a2c_uvm_pkg::a2c_reg_map::type_id::create("default_map", , get_full_name());',
        "a2c_map.configure(this, 'h0, 4, UVM_LITTLE_ENDIAN, 1);",
        'add_map(a2c_map);',
    ]
    for name, rights in (('ctrl', 'RW'), ('cfg', 'RW'), ('wide', 'RO'), ('aligned', 'RW'), ('ext', 'RW')):
        lines.append(f"default_map.add_reg({name}, 'h{offsets[name]:x}, \"{rights}\");")
    for name, rights, rowBytes in (('lut', 'RW', 4), ('tbl', 'RO', 4), ('wtbl', 'WO', 8), ('ptbl', 'RW', 8),
                                   ('qtbl', 'RW', 16)):
        lines += [f"default_map.add_mem({name}, 'h{offsets[name]:x}, \"{rights}\");",
                  f"a2c_map.set_mem_stride({name}, {rowBytes});"]
    return lines


PORTS = ('in', 'out', 'rdM', 'rdS', 'mst', 'ubRegs')

ENV_LINES = [
    'class ubDut_env extends uvm_env;',
    'in_agent_t in_agent;',
    'out_agent_t out_agent;',
    'ubRegs_agent_t ubRegs_agent;',
    'a2c_uvm_pkg::a2c_txn_counter #(out_item_t) out_counter;',
    'virtual a2c_clk_if clk_vif;',
    'mst_agent_t mst_agent;',
    'ubDut_reg_block regmodel;',
    'apb_reg_adapter adapter;',
    'uvm_reg_predictor #(ubRegs_item_t) predictor;',
    'if (!uvm_config_db#(virtual a2c_clk_if)::get(this, "", "clk", clk_vif)) begin',
    'if (!uvm_config_db#(in_vif_t)::get(this, "", "in", in_cfg.vif)) begin',
    'in_cfg.clk_vif = clk_vif;',
    'in_cfg.role = a2c_uvm_pkg::A2C_SRC;',
    'in_cfg.no_backpressure = 0;',
    'uvm_config_db#(in_config_t)::set(this, "in_agent", "cfg", in_cfg);',
    'in_agent = in_agent_t::type_id::create("in_agent", this);',
    'out_cfg.role = a2c_uvm_pkg::A2C_DST;',
    'out_counter = a2c_uvm_pkg::a2c_txn_counter#(out_item_t)::type_id::create("out_counter", this);',
    'out_counter.port_name = "out";',
    'ubRegs_cfg.role = a2c_uvm_pkg::A2C_SRC;',
    'ubRegs_cfg.port_name = "ubRegs";',
    'mst_cfg.role = a2c_uvm_pkg::A2C_DST;',
    'mst_counter = a2c_uvm_pkg::a2c_txn_counter#(mst_item_t)::type_id::create("mst_counter", this);',
    'mst_counter.port_name = "mst";',
    'rdM_cfg.id_unbound = 1;',
    'uvm_reg::include_coverage("*", a2c_uvm_pkg::a2c_reg_cov);',
    'regmodel = ubDut_reg_block::type_id::create("regmodel");',
    'regmodel.build();',
    'void\'(regmodel.set_coverage(UVM_CVR_ALL));',
    'regmodel.reset();',
    'predictor = uvm_reg_predictor#(ubRegs_item_t)::type_id::create("predictor", this);',
    'out_agent.mon.ap.connect(out_counter.analysis_export);',
    'regmodel.default_map.set_sequencer(ubRegs_agent.sqr, adapter);',
    'regmodel.default_map.set_auto_predict(0);',
    'ubRegs_agent.mon.ap.connect(predictor.bus_in);',
    'task write_reg(uvm_reg rg, uvm_reg_data_t value);',
    'rg.write(status, value);',
    'rg.read(status, readback);',
    'if (status != UVM_IS_OK || readback != value) begin',
] + [line for port in PORTS for line in (
    f'a2c_uvm_pkg::a2c_txn_digest #({port}_item_t) {port}_digest;',
    f'{port}_digest = a2c_uvm_pkg::a2c_txn_digest#({port}_item_t)::type_id::create("{port}_digest", this);',
    f'{port}_digest.port_name = "{port}";',
    f'{port}_digest.watch({port}_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);')]


# connect_phase's paired-mode branch, whole and in order.
PAIRED_CONNECT = [
    'out_agent.model_mon.ap.connect(out_counter.model_export);',
    'rdM_agent.model_mon.ap.connect(rdM_counter.model_export);',
    'mst_agent.model_mon.ap.connect(mst_counter.model_export);',
] + [f'{port}_digest.watch({port}_agent.model_mon, a2c_uvm_pkg::A2C_MODEL_LANE);' for port in PORTS] + [
    line for agent in PORTS
    for line in (f'if ({agent}_agent.model_cmp != null) begin', f'comparators.push_back({agent}_agent.model_cmp);',
                 f'{agent}_digest.cmp = {agent}_agent.model_cmp;', 'end')] + [
    'out_agent.model_cmp.counted = 1;',
    'rdM_agent.model_cmp.counted = 1;',
    'mst_agent.model_cmp.counted = 1;',
    'reg_writes.map     = regmodel.default_map;',
    'reg_writes.adapter = adapter;',
    'ubRegs_agent.mon.ap.connect(reg_writes.analysis_export);',
    'reg_writes.ap.connect(guard.analysis_export);',
    'guard.map = regmodel.default_map;',
    'ubRegs_agent.model_cmp.guard = guard;',
    'guard.counters.push_back(out_counter);',
    'guard.counters.push_back(rdM_counter);',
    'guard.counters.push_back(mst_counter);',
    'guard.comparators = comparators;',
]

PAIRED_MEMBERS = [
    'bit dual_dut;',
    'a2c_uvm_pkg::a2c_comparator_base comparators[$];',
    'a2c_uvm_pkg::a2c_midstream_guard guard;',
    'a2c_uvm_pkg::a2c_reg_write_subscriber #(ubRegs_item_t) reg_writes;',
    'if (!uvm_config_db#(bit)::get(this, "", "a2c_dual_dut", dual_dut)) begin',
    'out_counter.dual = dual_dut;',
    'rdM_counter.dual = dual_dut;',
    'mst_counter.dual = dual_dut;',
] + [f'{port}_digest.dual = dual_dut;' for port in PORTS]

STABLE_POINT = [
    'function void model_stable_point();',
    'foreach (comparators[i]) begin',
    'if (comparators[i].auto_stable) begin',
    'comparators[i].stable_point();',
    'end',
    'end',
    'endfunction',
]


def block_after(lines, start, opener):
    """The lines of the begin/end block that opens at the first opener at or
    after start, without the opener and its closing end."""
    i = lines.index(opener, start)
    depth = 1
    for j in range(i + 1, len(lines)):
        if lines[j].endswith(' begin') or lines[j] == 'begin' or lines[j] == 'fork':
            depth += 1
        elif lines[j] in ('end', 'join') or lines[j].startswith('end else'):
            depth -= 1
            if depth == 0:
                return lines[i + 1:j]
    raise ValueError(f"no end for {opener!r} at line {i}")


def check_paired(pkg, lines):
    problems = [f"{pkg}.sv lacks the line {line!r}" for line in PAIRED_MEMBERS if line not in lines]
    connect = lines.index('virtual function void connect_phase(uvm_phase phase);')
    branch = block_after(lines, connect, 'if (dual_dut) begin')
    if branch != PAIRED_CONNECT:
        problems.append(f"{pkg}.sv connect_phase's dual_dut branch is\n    {branch}\n  expected\n    {PAIRED_CONNECT}")
    # Each model vif fetch, and the guard and its feeder, exist only under dual_dut.
    build = lines.index('virtual function void build_phase(uvm_phase phase);')
    for port, intf in (('in', 'rdy_vld'), ('out', 'rdy_vld'), ('rdM', 'axi_read'), ('rdS', 'axi_read'),
                       ('mst', 'apb'), ('ubRegs', 'apb')):
        fetch = f'if (!uvm_config_db#({port}_vif_t)::get(this, "", "{port}_model", {port}_cfg.model_vif)) begin'
        if fetch not in lines or lines[lines.index(fetch) - 1] != 'if (dual_dut) begin':
            problems.append(f"{pkg}.sv does not fetch {port}_model under dual_dut")
        elif lines[lines.index(fetch) + 1] != f'`uvm_fatal("A2C_CFG", "no virtual a2c_{intf}_if \'{port}_model\'")':
            problems.append(f"{pkg}.sv does not stop with A2C_CFG when {port}_model is missing")
    guardBranch = block_after(lines, lines.index('predictor = uvm_reg_predictor#(ubRegs_item_t)::type_id::create("predictor", this);', build),
                              'if (dual_dut) begin')
    wantGuard = ['guard = a2c_uvm_pkg::a2c_midstream_guard::type_id::create("guard", this);',
                 'reg_writes = a2c_uvm_pkg::a2c_reg_write_subscriber#(ubRegs_item_t)::type_id::create("reg_writes", this);']
    if guardBranch != wantGuard:
        problems.append(f"{pkg}.sv creates under dual_dut\n    {guardBranch}\n  expected\n    {wantGuard}")
    if not in_order(lines, STABLE_POINT):
        problems.append(f"{pkg}.sv has no model_stable_point() over the auto_stable comparators")
    return problems


def class_build(lines, opener):
    """The body of build() in the class that opens with opener."""
    start = lines.index('virtual function void build();', lines.index(opener)) + 1
    return lines[start:lines.index('endfunction', start)]


# The register block's whole build(): a leaf's model holds no submap and
# leaves its overlap check to the first lookup.
def expected_root_build(variant, offsets):
    w = UB_W[variant]
    lines = ['a2c_uvm_pkg::a2c_reg_map a2c_map;',
             'if (cg_map != null) cg_map.set_inst_name({get_full_name(), ".cg_map"});']
    for name in ('ctrl', 'cfg', 'wide', 'aligned', 'ext'):
        lines += [f'{name} = ubDut_reg_{name}::type_id::create("{name}");', f'{name}.configure(this);',
                  f'{name}.build();']
    lines += ['lut = new("lut", 8, 8, "RW", UVM_NO_COVERAGE);', 'lut.configure(this);',
              f'wtbl = new("wtbl", 4, {8 + 2 * w}, "RW", UVM_NO_COVERAGE);', 'wtbl.configure(this);',
              'uvm_resource_db#(bit)::set({"REG::", wtbl.get_full_name()}, "NO_MEM_TESTS", 1, this);',
              f'ptbl = new("ptbl", 4, {8 + 2 * w}, "RW", UVM_NO_COVERAGE);', 'ptbl.configure(this);',
              f'qtbl = new("qtbl", 4, {40 + 2 * w}, "RW", UVM_NO_COVERAGE);', 'qtbl.configure(this);',
              f'tbl = new("tbl", {UB_D[variant]}, {8 + w}, "RO", UVM_NO_COVERAGE);', 'tbl.configure(this);',
              '// UVM would step each memory by its n_bits rounded up to bus words;',
              "// a2c_reg_map steps it by the decoder's row stride.",
              'a2c_map = a2c_uvm_pkg::a2c_reg_map::type_id::create("default_map", , get_full_name());',
              "a2c_map.configure(this, 'h0, 4, UVM_LITTLE_ENDIAN, 1);",
              'add_map(a2c_map);']
    for name, rights in (('ctrl', 'RW'), ('cfg', 'RW'), ('wide', 'RO'), ('aligned', 'RW'), ('ext', 'RW')):
        lines.append(f"default_map.add_reg({name}, 'h{offsets[name]:x}, \"{rights}\");")
    for name, rights, rowBytes in (('lut', 'RW', 4), ('wtbl', 'WO', 8), ('ptbl', 'RW', 8), ('qtbl', 'RW', 16),
                                   ('tbl', 'RO', 4)):
        lines += [f"default_map.add_mem({name}, 'h{offsets[name]:x}, \"{rights}\");",
                  f"a2c_map.set_mem_stride({name}, {rowBytes});"]
    return lines + ['if (get_parent() == null) begin', 'lock_model();', 'end']


def in_order(lines, expected):
    position = 0
    for line in expected:
        if line not in lines[position:]:
            return False
        position = lines.index(line, position) + 1
    return True


def check(project):
    prj = projectOpen(os.path.join(project, regView.DB))
    (qualBlock,) = [key for key, row in prj.data['blocks'].items() if row['block'] == 'ubDut']
    uvm = prj.getBlockData(qualBlock)['uvm']
    (root,) = uvm['registerBlocks']
    offsets = {row['name']: row['offset'] for row in root['registers'] + root['memories']}
    rowBytes = {row['name']: row['rowBytes'] for row in root['memories']}
    problems = []
    for name, want in (('wtbl', 8), ('ptbl', 8), ('qtbl', 16)):
        if rowBytes[name] != want:
            problems.append(f"{name}'s decoder stride is {rowBytes[name]} bytes, the fixture means it to be {want}")
    for variant, pkg in regView.PKG.items():
        path = os.path.join(project, 'uvm', f'{pkg}.sv')
        with open(path) as f:
            lines = [line.strip() for line in f]
        expected = expected_regmodel(variant, offsets) + ENV_LINES
        problems += [f"{pkg}.sv lacks the line {line!r}" for line in expected if line not in lines]
        unexpected = [line for line in lines
                      if re.match(r'(in|ubRegs)_counter\b|.*_cfg\.ready_pct\b|(ubRegs|mst)_cfg\.no_backpressure\b'
                                  r'|.*_cfg\.is_active\b|(in|out|rdS|ubRegs|mst)_cfg\.id_unbound\b', line)]
        problems += [f"{pkg}.sv has the line {line!r}" for line in unexpected]
        problems += check_paired(pkg, lines)
        rootBuild = class_build(lines, 'class ubDut_reg_block extends uvm_reg_block;')
        if rootBuild != expected_root_build(variant, offsets):
            problems.append(f"{pkg}.sv's register block build() is\n    " + "\n    ".join(rootBuild)
                            + "\n  expected\n    " + "\n    ".join(expected_root_build(variant, offsets)))
        # The resources come after their memory's configure() call, which
        # gives the memory the full name they are keyed by.
        configured = lines.index('wtbl.configure(this);')
        resource = [i for i, line in enumerate(lines) if line.startswith('uvm_resource_db') and ' wtbl.' in line]
        if resource != [configured + 1]:
            problems.append(f"{pkg}.sv sets wtbl's resource at lines {resource}, expected just after "
                            f"its configure() at line {configured}")
        resources = [line for line in lines if line.startswith('uvm_resource_db')]
        if len(resources) != 1:
            problems.append(f"{pkg}.sv sets {len(resources)} resources, expected 1: {resources}")
        strides = [line for line in lines if line.startswith('a2c_map.set_mem_stride(')]
        if len(strides) != 5:
            problems.append(f"{pkg}.sv sets {len(strides)} row strides, expected one per memory: {strides}")
        if any(line.startswith('default_map = create_map(') for line in lines):
            problems.append(f"{pkg}.sv also creates a uvm_reg_map default_map")
        # The fields' configure calls sit in their own register's build(), in
        # declaration order.
        configures = [line for line in lines if '.configure(this, ' in line]
        wantConfigures = [line for line in expected if '.configure(this, ' in line]
        if configures != wantConfigures:
            problems.append(f"{pkg}.sv configures fields\n    {configures}\n  expected\n    {wantConfigures}")
    return problems


def check_typedefs():
    bound = {'structureType': 'data_t', 'structure': 'ubSt', 'isNull': False}
    unbound = {'structureType': 'user_t', 'structure': None, 'isNull': True}
    cases = [
        ({'name': 'p', 'interfaceType': 'rdy_vld', 'svInterface': 'a2c_rdy_vld_if', 'paramBindings': [bound, unbound]},
         ['typedef rdy_vld_agent #(.data_t(ubSt)) p_agent_t;',
          'typedef p_agent_t::item_t p_item_t;',
          'typedef p_agent_t::config_t p_config_t;',
          'typedef virtual a2c_rdy_vld_if #(.data_t(ubSt)) p_vif_t;']),
        ({'name': 'q', 'interfaceType': 'notify_ack', 'svInterface': 'a2c_notify_ack_if', 'paramBindings': [unbound]},
         ['typedef notify_ack_agent q_agent_t;',
          'typedef q_agent_t::item_t q_item_t;',
          'typedef q_agent_t::config_t q_config_t;',
          'typedef virtual a2c_notify_ack_if q_vif_t;']),
    ]
    return [f"port {port['name']} typedefs\n    {uvmPkg.agent_typedefs(port)}\n  expected\n    {want}"
            for port, want in cases if uvmPkg.agent_typedefs(port) != want]


def run_all_tests():
    print("\n" + "=" * 70)
    print("UVM VARIANT PACKAGE REGISTER MODEL AND ENV")
    print("=" * 70)
    tmp = tempfile.mkdtemp(prefix='uvm_pkg_regmodel_', dir=test_dir)
    try:
        project = os.path.join(tmp, 'prj')
        shutil.copytree(regView.FIXTURE, project)
        edit_fixture(project)
        for target in ('db', 'newmodule', 'gen'):
            result = make(project, target)
            if result.returncode != 0:
                print(f"FAIL: make {target} rejected the fixture (rc={result.returncode})")
                print(result.stdout + result.stderr)
                return 1
        problems = check(project) + check_typedefs()
    finally:
        remove_tree(tmp)
    if problems:
        for problem in problems:
            print(f"  FAIL: {problem}")
        print("\nFAIL: a variant package's register model or env disagrees with the block")
        return 1
    print("  PASS: register classes, fields, memories and map offsets at v0 and v1")
    print("  PASS: memories at their row width, each with the decoder's row stride, 8 and 16 bytes included")
    print("  PASS: NO_MEM_TESTS on the write-only memory and no resource on any other")
    print("  PASS: the leaf register block's whole build(), with no submap and no overlap check")
    print("  PASS: agent typedefs with and without bound parameters")
    print("  PASS: env agents with their roles, the output transaction counter, a digest per port and the register predictor")
    print("  PASS: env paired-mode wiring under dual_dut: model vifs, counter and digest model streams, comparators, digest pairing, guard")
    print("\nPASS: the variant packages hold the register model and the env")
    return 0


if __name__ == '__main__':
    try:
        sys.exit(run_all_tests())
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
