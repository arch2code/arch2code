#!/usr/bin/env python3
"""Register access types: every regType name the schema accepts is generated
as the type pysrc/regAccessTypes.py names, and only the register
specification shows the authored name, except for wo, w1 and wo1, which the
register handler builds natively on rw storage.

- The schema's regType values and the regAccessTypes table name the same types.
- A copy of examples/uvmRegs with one register of each type the generators
  build as ext, a w1c array of two, an rc register whose structure is
  parameterizable, and the firmware header file map added, is generated with
  make db, newmodule and gen. The same copy with each of those registers
  declared regType: ext must generate byte-identical files: the model, the
  RTL, the UVM package, the address header model/regAddresses.h, the context
  header fw/uvmRegsIncludesFW.h and .gen. The address header, the model, the
  RTL handler and the UVM package must name every one of the registers.
- Both copies also hold one wo, one w1 and one wo1 register, and a wo
  register whose structure is parameterizable. Each reaches its block on a
  status port the handler drives, as rw does. The model handler and the RTL
  handler return 0 on a read of wo and wo1 and give each field of w1 and wo1
  its own written flag, the UVM package names the WO, W1 and WO1 policies,
  and the copy's RTL passes Verilator lint. A directed Verilator bench shows,
  with synchronous and asynchronous reset, that the w1 register drops a second
  write and that a reset clears its written flag.
- A copy of examples/mixed holds a wo register, a w1 register whose
  structure has a Reserved field from align padding and one that crosses a
  bus word, and a wo1 array on its register handler, whose model holds them
  in hwRegisterIf. Every field, Reserved ones included, has a written flag in
  the model and the RTL; the copy's RTL lints, and its model builds and runs
  firmware checks that the Reserved bits keep their first write.
- The database row keeps the authored name in accessType and the implemented
  type in regType.
- The register specification shows each authored name on its badge and in the
  legend, with the behavior text, and builds with Antora at warn level when
  antora is on PATH.
- make db stops on a regType outside the table, listing every accepted name;
  on a row that writes accessType; on a w1c register wider than the bus,
  naming w1c and the type it is built as; on a w1 register with a field that
  crosses a bus word; and on a w1 register whose structure is
  parameterizable. A bad regAccess lists true and
  false in lower case.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile

from ruamel.yaml import YAML

from _addrctl_helpers import base_dir, projectOpen
from test_regspec import antora_errors

sys.path.insert(0, base_dir)
from pysrc.regAccessTypes import ACCESS_TYPES  # noqa: E402

EXAMPLE = os.path.join(base_dir, 'examples', 'uvmRegs')
PRJ_YAML = os.path.join('prj', 'yaml', 'uvmRegsProject.yaml')
DESIGN_YAML = os.path.join('yaml', 'uvmRegs.yaml')
NEW_TYPES = [name for name, accessType in ACCESS_TYPES.items() if accessType.regType != name]
# Types the generators build as ext until they support them natively.
EXT_TYPES = [name for name in NEW_TYPES if ACCESS_TYPES[name].regType == 'ext']
# Types the register handler builds natively on rw storage.
NATIVE_TYPES = [name for name in NEW_TYPES if ACCESS_TYPES[name].regType == 'rw']

FILE_MAP = """    fileMap:
        includeFW: { name: "IncludesFW", ext: {hdr: "h", src: "cpp"}, cond: {smartInclude: true}, mode: context, basePath: fwInc, langDomain: fw, desc: "yaml based fw include file" }
        regAddresses: { name: "regAddresses", ext: {hdr: "h"}, mode: project, basePath: model, langDomain: sc, desc: "Per-project instance and register address defines" }
"""


# Registers beyond one scalar per type: an array, and a register on a
# parameterized block whose structure is parameterizable.
EXTRA_REGISTERS = {'acc_arr': 'w1c', 'acc_param': 'rc'}
# Natively built registers, written the same in both copies: one scalar per
# type, and a parameterizable one on uvmRegsScale.
NATIVE_REGISTERS = {f'acc_{name}': name for name in NATIVE_TYPES} | {'acc_nat_param': 'wo'}


def register_rows(regType):
    """One uvmRegsStat register per ext-built type plus EXTRA_REGISTERS, then
    NATIVE_REGISTERS; regType replaces the type of the ext-built ones, None
    keeps each written type."""
    rows = ''.join(f'    - {{ register: acc_{name}, regType: {regType or name}, block: uvmRegsStat, '
                   f'structure: uvmRegsScratchSt, desc: "Register declared {name}" }}\n' for name in EXT_TYPES)
    rows += (f'    - {{ register: acc_arr, regType: {regType or EXTRA_REGISTERS["acc_arr"]}, block: uvmRegsStat, '
             f'structure: uvmRegsScratchSt, count: 2, desc: "Array of two" }}\n')
    rows += (f'    - {{ register: acc_param, regType: {regType or EXTRA_REGISTERS["acc_param"]}, block: uvmRegsScale, '
             f'structure: uvmRegsScaleSt, desc: "Parameterizable structure" }}\n')
    return rows + native_rows()


def native_rows():
    """The NATIVE_REGISTERS rows."""
    return ''.join(f'    - {{ register: {register}, regType: {name}, '
                   f'block: {"uvmRegsScale" if register == "acc_nat_param" else "uvmRegsStat"}, '
                   f'structure: {"uvmRegsScaleSt" if register == "acc_nat_param" else "uvmRegsScratchSt"}, '
                   f'desc: "Register declared {name}" }}\n' for register, name in NATIVE_REGISTERS.items())


def written_types():
    """Every added register built as ext and the type it is written with."""
    return {f'acc_{name}': name for name in EXT_TYPES} | EXTRA_REGISTERS


def make(project, target, subdir=''):
    env = dict(os.environ, NO_COLOR='1')
    cmd = ['make', '-j8', '-C', os.path.join(project, subdir), f'REPO_ROOT={project}', f'A2C_ROOT={base_dir}',
           f'A2C_PRJ_YAML={os.path.join(project, PRJ_YAML)}', target]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=600, env=env)


def copy_example(project, rows, edit=None):
    """Copy uvmRegs to project with the firmware header file map and the extra registers."""
    shutil.copytree(EXAMPLE, project, ignore=shutil.ignore_patterns('build', 'build_xrun', 'regr', '*.db', '.gen'))
    prj = os.path.join(project, PRJ_YAML)
    with open(prj) as f:
        text = f.read()
    anchor = 'fileGeneration:\n'
    assert text.count(anchor) == 1 and text.count('    root: ../..\n') == 1
    text = text.replace(anchor, anchor + FILE_MAP).replace('    root: ../..\n',
                                                         '    root: ../..\n    fwInc: $root/fw/include\n')
    with open(prj, 'w') as f:
        f.write(text)
    design = os.path.join(project, DESIGN_YAML)
    with open(design) as f:
        text = f.read()
    anchor = '\nmemories:\n'
    assert text.count(anchor) == 1
    text = text.replace(anchor, rows + anchor)
    if edit:
        text = edit(text)
    with open(design, 'w') as f:
        f.write(text)


def generate(project, rows):
    """Generate a fresh copy; returns {relative path: bytes} of every file but the database."""
    copy_example(project, rows)
    for target in ('db', 'newmodule', 'gen'):
        result = make(project, target)
        if result.returncode != 0:
            raise AssertionError(f"make {target} failed:\n{result.stdout}\n{result.stderr}")
    files = dict()
    for root, _, names in os.walk(project):
        for name in names:
            if name.endswith('.db'):
                continue
            path = os.path.join(root, name)
            with open(path, 'rb') as f:
                files[os.path.relpath(path, project)] = f.read()
    return files


def check_table():
    with open(os.path.join(base_dir, 'config', 'schema.yaml')) as f:
        schema = YAML(typ='safe').load(f)
    values = schema['registers']['regType']['_validate']['values']
    if sorted(values) != sorted(ACCESS_TYPES):
        return [f"config/schema.yaml accepts regType {sorted(values)}, but pysrc/regAccessTypes.py names "
                f"{sorted(ACCESS_TYPES)}; every accepted name needs a row that says how it is built and shown"]
    with open(os.path.join(base_dir, 'templates', 'doc', 'regspec', 'supplemental-ui', 'css', 'regspec.css')) as f:
        styled = set(re.findall(r'\.rs-acc-(\w+)\b', f.read()))
    unstyled = sorted(set(ACCESS_TYPES) - styled)
    if unstyled:
        return [f"regspec.css has no .rs-acc-<name> rule for {unstyled}; the register specification colors each "
                f"badge by its access type, so give each name a color"]
    return []


def check_database(db):
    errors = []
    rows = {row['register']: row for row in projectOpen(db).data['registers'].values()}
    for register, name in written_types().items():
        row = rows[register]
        if (row['accessType'], row['regType']) != (name, 'ext'):
            errors.append(f"register {register}: accessType {row['accessType']!r}, regType {row['regType']!r}; "
                          f"expected {name!r} and 'ext'")
    for register, name in NATIVE_REGISTERS.items():
        row = rows[register]
        if (row['accessType'], row['regType']) != (name, 'rw'):
            errors.append(f"register {register}: accessType {row['accessType']!r}, regType {row['regType']!r}; "
                          f"expected {name!r} and 'rw'")
    for name in ('offset', 'count', 'scratch', 'tab'):
        if rows[name]['accessType'] != rows[name]['regType']:
            errors.append(f"register {name}: accessType {rows[name]['accessType']!r} differs from regType "
                          f"{rows[name]['regType']!r}")
    return errors


def check_site(project, db, tmp):
    out = os.path.join(tmp, 'regspec')
    result = subprocess.run([sys.executable, os.path.join(base_dir, 'arch2code.py'), '--db', db, '-r',
                             '--regspec', '--regspecOut', out],
                            capture_output=True, text=True, timeout=300, cwd=project, env=dict(os.environ, NO_COLOR='1'))
    if result.returncode != 0:
        return [f"--regspec failed:\n{result.stdout}\n{result.stderr}"]
    pages = os.path.join(out, 'docs', 'modules', 'ROOT', 'pages')
    with open(os.path.join(pages, 'index.adoc')) as f:
        overview = f.read()
    with open(os.path.join(pages, 'register-index.adoc')) as f:
        index = f.read()
    with open(os.path.join(pages, 'blocks', 'uvmRegsStat.adoc')) as f:
        block = f.read()
    errors = []
    for name in NEW_TYPES:
        badge = f'<span class="rs-acc rs-acc-{name}">{name.upper()}</span>'
        note = ("Reads do not reach the owning block yet, so the clear or set on read does not happen; "
                "the block implements the rest as ext") if name in ('rc', 'rs', 'wrc', 'wrs') else \
            "The owning block implements it as ext until the generators support it natively"
        legend = (f'<dt>{badge}</dt><dd>{ACCESS_TYPES[name].behavior}</dd>' if name in NATIVE_TYPES else
                  f'<dt>{badge}</dt><dd>{ACCESS_TYPES[name].behavior}. {note}</dd>')
        if legend not in overview:
            errors.append(f"the legend has no row {legend!r}")
        if not re.search(rf'<code>acc_{name}</code></a></td><td class="rs-acc-col">{re.escape(badge)}</td>', index):
            errors.append(f"the register index does not show acc_{name} as {name.upper()}")
        if not re.search(rf'<code>acc_{name}</code></a></td><td class="rs-acc-col">{re.escape(badge)}</td>', block):
            errors.append(f"the uvmRegsStat register summary does not show acc_{name} as {name.upper()}")
    legendTypes = re.findall(r'<dt><span class="rs-acc rs-acc-\w+">(\w+)</span></dt>', overview)
    expected = ['RW', 'RO', 'EXT', 'MEM'] + [name.upper() for name in NEW_TYPES]
    if legendTypes != expected:
        errors.append(f"the legend lists {legendTypes}, expected the types uvmRegs uses: {expected}")
    if shutil.which('antora'):
        errors += antora_errors(out, 'uvmRegs with every access type')
    return errors


def check_generation(tmp):
    project = os.path.join(tmp, 'uvmRegs')
    authored = generate(project, register_rows(None))
    db = os.path.join(tmp, 'authored.db')
    shutil.copy(os.path.join(project, 'uvmRegs.db'), db)
    errors = check_database(db) + check_site(project, db, tmp)
    shutil.rmtree(project)
    asExt = generate(project, register_rows('ext'))
    yamlFiles = {PRJ_YAML, DESIGN_YAML}
    if authored.keys() != asExt.keys():
        errors.append(f"the file sets differ: only with the authored types {sorted(authored.keys() - asExt.keys())}, "
                      f"only with ext {sorted(asExt.keys() - authored.keys())}")
    differ = sorted(rel for rel in authored.keys() & asExt.keys() - yamlFiles if authored[rel] != asExt[rel])
    if differ:
        errors.append(f"generated files differ between the authored types and ext: {differ}")
    # The comparison proves something only if every generator wrote the registers.
    owners = {name: 'uvmRegsScale' if name == 'acc_param' else 'uvmRegsStat' for name in written_types()}
    for name, block in owners.items():
        for rel in (os.path.join('model', 'regAddresses.h'), os.path.join('uvm', 'uvmRegs_uvm_pkg.sv'),
                    os.path.join('model', f'{block}.cppm'), os.path.join('rtl', f'{block}_regs.sv')):
            if name.encode() not in authored.get(rel, b'').lower():
                errors.append(f"{rel} does not name register {name}")
    return errors, len(authored)


# Text each native register must generate: the handler's status port, the
# write strobe, the read data, the model register and the UVM field policy.
NATIVE_TEXT = {
    os.path.join('rtl', 'uvmRegsStat_regs.sv'): [
        'status_if.src acc_wo,', 'status_if.src acc_w1,', 'status_if.src acc_wo1,',
        "acc_wo_reg_update_0 = 1'b1;",
        "`DFFREN_DOM(clk, rst_n, acc_wo_reg[15:0], apbReg.pwdata[15:0], acc_wo_reg_update_0, 16'h00000000)",
        "acc_w1_reg_update_0 = 1'b1;",
        'logic acc_w1_reg_written_0; // write-once: field value written since reset',
        '`DFF_DOM(clk, rst_n, acc_w1_reg_written_0, acc_w1_reg_written_0 | acc_w1_reg_update_0)',
        "`DFFREN_DOM(clk, rst_n, acc_w1_reg[15:0], apbReg.pwdata[15:0], acc_w1_reg_update_0 & ~acc_w1_reg_written_0, "
        "16'h00000000)",
        '`DFF_DOM(clk, rst_n, acc_wo1_reg_written_0, acc_wo1_reg_written_0 | acc_wo1_reg_update_0)',
        "nxt_rd_data = uvmRegsDataSt'(acc_w1_reg[15:0]);",
    ],
    os.path.join('rtl', 'uvmRegsScale_regs.sv'): [
        'status_if.src acc_nat_param,',
        "acc_nat_param_update[0] = 1'b1;",
    ],
    os.path.join('model', 'uvmRegsStat.cppm'): [
        'hwRegister< uvmRegsScratchSt, 4, false, true > acc_wo;',
        'hwRegister< uvmRegsScratchSt, 4, false, false, true > acc_w1;',
        'hwRegister< uvmRegsScratchSt, 4, false, true, true > acc_wo1;',
        ',acc_wo(uvmRegsScratchSt::_packedSt(0x0))',
        ',acc_w1(uvmRegsScratchSt::_packedSt(0x0), std::string(this->name()) + ".acc_w1", {{"value", 15, 0}})',
    ],
    os.path.join('model', 'uvmRegsScale.cppm'): [
        'hwRegister< uvmRegsScaleSt<Config>, 4, false, true > acc_nat_param;',
    ],
    os.path.join('uvm', 'uvmRegs_uvm_pkg.sv'): [
        'default_map.add_reg(acc_wo, ', 'default_map.add_reg(acc_nat_param, ',
    ],
}
# Registers whose firmware reads return 0, with the file whose read decode serves them.
READS_ZERO = {'acc_wo': ('uvmRegsStat_regs.sv', 'REG_UVMREGSSTAT_ACC_WO'),
              'acc_wo1': ('uvmRegsStat_regs.sv', 'REG_UVMREGSSTAT_ACC_WO1'),
              'acc_nat_param': ('uvmRegsScale_regs.sv', 'REG_UVMREGSSCALE_ACC_NAT_PARAM')}


# A directed Verilator bench on uvmRegsStat: acc_w1 drops a second write,
# and after a reset takes a write again, so reset clears its written flag.
RESET_BENCH = """module wo_reset_tb;
    localparam logic [31:0] ADDR = 32'h{addr};
    import uvmRegs_package::*;
    logic clk = 0;
    logic rst_n = 0;
    always #5 clk = ~clk;
    apb_if #(.data_t(uvmRegsDataSt), .addr_t(uvmRegsAddrSt)) apbReg();
    rdy_vld_if #(.data_t(uvmRegsWordSt)) in();
    rdy_vld_if #(.data_t(uvmRegsWordSt)) out();
    uvmRegsStat dut(.in(in), .apbReg(apbReg), .out(out), .clk(clk), .rst_n(rst_n));
    assign in.vld = 1'b0;
    assign in.data = '0;
    assign out.rdy = 1'b1;
    int errors = 0;

    task automatic apbWrite(input logic [31:0] data);
        @(negedge clk);
        apbReg.paddr = ADDR;
        apbReg.pwdata = data;
        apbReg.pwrite = 1'b1;
        apbReg.psel = 1'b1;
        @(negedge clk);
        apbReg.penable = 1'b1;
        do @(posedge clk); while (!apbReg.pready);
        @(negedge clk);
        apbReg.psel = 1'b0;
        apbReg.penable = 1'b0;
    endtask

    task automatic check(input logic [15:0] want, input string what);
        @(negedge clk);
        if (dut.acc_w1.data != want) begin
            $display("FAIL: %s: acc_w1 holds %h, want %h", what, dut.acc_w1.data, want);
            errors++;
        end else begin
            $display("PASS: %s", what);
        end
    endtask

    task automatic pulseReset();
        @(negedge clk);
        rst_n = 1'b0;
        repeat (2) @(negedge clk);
        rst_n = 1'b1;
    endtask

    initial begin
        apbReg.psel = 1'b0;
        apbReg.penable = 1'b0;
        apbReg.pwrite = 1'b0;
        apbReg.paddr = '0;
        apbReg.pwdata = '0;
        repeat (3) @(negedge clk);
        rst_n = 1'b1;
        apbWrite('h1111);
        apbWrite('h2222);
        check('h1111, "a second write after reset is dropped");
        pulseReset();
        check('h0000, "reset restores the reset value");
        apbWrite('h3333);
        check('h3333, "the first write after a second reset takes effect, so reset cleared the written flag");
        apbWrite('h4444);
        check('h3333, "a second write after that reset is dropped");
        $display("errors=%0d", errors);
        $finish;
    end
endmodule
"""
RESET_BENCH_PASSES = 4


def check_reset_bench(project):
    """Build and run RESET_BENCH on the copy's RTL with the default
    synchronous reset and with A2C_RESET_ASYNC."""
    rtl = os.path.join(project, 'rtl')
    with open(os.path.join(rtl, 'uvmRegsStat_regs.sv')) as f:
        addr = re.search(r"REG_UVMREGSSTAT_ACC_W1 = 32'h([0-9a-f]+);", f.read()).group(1)
    with open(os.path.join(project, 'wo_reset_tb.sv'), 'w') as f:
        f.write(RESET_BENCH.format(addr=addr))
    sources = sorted(name for name in os.listdir(rtl) if name.endswith('.sv'))
    errors = []
    for define in ([], ['+define+A2C_RESET_ASYNC']):
        mdir = os.path.join(project, 'obj_reset' + ''.join(define).replace('+', '_'))
        build = subprocess.run(['verilator', '--binary', '--timing', '-Wno-fatal', '-j', '4', *define, '--Mdir', mdir,
                                '--top-module', 'wo_reset_tb', '-F', os.path.join(base_dir, 'common', 'systemVerilog', 'a2c.f'),
                                '-F', 'rtl.f', *sources, os.path.join('..', 'wo_reset_tb.sv'), '-o', 'tb'],
                               cwd=rtl, capture_output=True, text=True, timeout=600)
        if build.returncode != 0:
            errors.append(f"the reset bench {define} did not build:\n{build.stdout}\n{build.stderr}")
            continue
        run = subprocess.run([os.path.join(mdir, 'tb')], capture_output=True, text=True, timeout=60)
        if run.returncode != 0 or run.stdout.count('PASS: ') != RESET_BENCH_PASSES or 'errors=0' not in run.stdout:
            errors.append(f"the reset bench {define} failed:\n{run.stdout}\n{run.stderr}")
    return errors


def check_native(tmp):
    """Generate a uvmRegs copy holding only NATIVE_REGISTERS, check the text
    each must generate, and lint the copy's RTL."""
    project = os.path.join(tmp, 'native')
    files = generate(project, native_rows())
    errors = []
    for rel, texts in NATIVE_TEXT.items():
        text = files[rel].decode()
        errors += [f"{rel} has no {want!r}" for want in texts if want not in text]
    for register, (rel, define) in READS_ZERO.items():
        text = files[os.path.join('rtl', rel)].decode()
        if not re.search(rf"{define} : begin\s+nxt_rd_ready = 1'b1;\s+nxt_rd_data = '0;", text):
            errors.append(f"rtl/{rel} does not read {register} as 0")
    uvm = files[os.path.join('uvm', 'uvmRegs_uvm_pkg.sv')].decode()
    for register, name in NATIVE_REGISTERS.items():
        if not re.search(rf'class \w+_reg_{register} extends uvm_reg;(?:(?!endclass).)*?\.configure\(this, \d+, \d+, "{name.upper()}", 0,',
                         uvm, re.DOTALL):
            errors.append(f"the UVM package does not give {register} the field policy {name.upper()} with volatile 0")
        if f'default_map.add_reg({register}, ' in uvm and not re.search(
                rf'default_map\.add_reg\({register}, \S+, "RW"\);', uvm):
            errors.append(f"the UVM package maps {register} with rights other than RW")
    result = make(project, 'lint', 'rtl')
    if result.returncode != 0:
        errors.append(f"make lint failed on the RTL of the native registers:\n{result.stdout}\n{result.stderr}")
    return errors + check_reset_bench(project), len(files)


MIXED = os.path.join(base_dir, 'examples', 'mixed')
# A w1 register whose structure has a Reserved field from align padding and
# a Reserved field that crosses a bus word, a wo register and a wo1 array, on
# the register handler of examples/mixed, whose model holds them in
# hwRegisterIf.
HANDLER_STRUCTURE = """  accOnceSt:
    hi: {varType: sevenBitT, generator: register}
    rsvd: {entryType: Reserved, width: 30}
    mid: {varType: sevenBitT, align: 8, generator: register}
    lo: {varType: sevenBitT, generator: register}
"""
HANDLER_REGISTERS = """  - {register: accWo, regType: wo, block: blockB, structure: dRegSt, desc: A wo register}
  - {register: accW1, regType: w1, block: blockB, structure: accOnceSt, desc: A w1 register with Reserved fields}
  - {register: accWo1Arr, regType: wo1, block: blockB, structure: dRegSt, count: 2, desc: A wo1 array}
"""
HANDLER_CONNECTIONS = ''.join(f"  - {{register: {name}, block: blockB, instance: uBlockD }}\n"
                              for name in ('accWo', 'accW1', 'accWo1Arr'))
# Firmware checks the copy's cpu runs: wo and wo1 read 0, and every bit of
# accW1, the Reserved ones included, keeps its first write.
HANDLER_TEST = """    {
        auto wr = [&](uint64_t off, uint32_t v) { addr.address = BASE_ADDR_UBLOCKB + off; data.data = v; cpu_main->request(true, addr, data); };
        auto rd = [&](uint64_t off) { addr.address = BASE_ADDR_UBLOCKB + off; cpu_main->request(false, addr, data); return (uint32_t)data.data; };
        wr(REG_BLOCKB_ACCWO, 0x33);
        Q_ASSERT(rd(REG_BLOCKB_ACCWO) == 0, "accWo reads 0");
        wr(REG_BLOCKB_ACCW1, 0xffffffff);
        wr(REG_BLOCKB_ACCW1, 0);
        Q_ASSERT(rd(REG_BLOCKB_ACCW1) == 0xffffffff, std::format("accW1 word 0 got {:#x}", rd(REG_BLOCKB_ACCW1)));
        wr(REG_BLOCKB_ACCW1 + 4, 0xfffff);
        wr(REG_BLOCKB_ACCW1 + 4, 0);
        Q_ASSERT(rd(REG_BLOCKB_ACCW1 + 4) == 0xfffff, std::format("accW1 word 1 got {:#x}", rd(REG_BLOCKB_ACCW1 + 4)));
        wr(REG_BLOCKB_ACCWO1ARR + REG_BLOCKB_ACCWO1ARR_STRIDE, 0x7);
        wr(REG_BLOCKB_ACCWO1ARR + REG_BLOCKB_ACCWO1ARR_STRIDE, 0x9);
        Q_ASSERT(rd(REG_BLOCKB_ACCWO1ARR + REG_BLOCKB_ACCWO1ARR_STRIDE) == 0, "accWo1Arr[1] reads 0");
        log_.logPrint("handler model access type checks success", LOG_ALWAYS);
    }
"""
HANDLER_TEST_ANCHOR = '    valHigh = data.data;\n\n    if (valLow == wrLow && valHigh == wrHigh) {\n'
ONCE_FIELDS = ('{{"hi", 51, 45}, {"rsvd[44:32]", 44, 32}, {"rsvd[31:15]", 31, 15}, {"mid", 14, 8}, '
               '{"reserved0", 7, 7}, {"lo", 6, 0}}')
HANDLER_TEXT = {
    os.path.join('model', 'blockBRegs.cppm'): [
        'hwRegisterIf< dRegSt, status_out<dRegSt>, 4, false, true> accWo_reg;',
        'hwRegisterIf< accOnceSt, status_out<accOnceSt>, 8, false, false, true> accW1_reg;',
        'std::array< hwRegisterIf< dRegSt, status_out<dRegSt>, 4, false, true, true>, 2 > accWo1Arr_reg;',
        f',accW1_reg(&accW1, accOnceSt::_packedSt(0x0), std::string(this->name()) + ".accW1", {ONCE_FIELDS})',
        '{&accWo1Arr[1], dRegSt::_packedSt(0x0), std::string(this->name()) + ".accWo1Arr[1]", {{"d", 6, 0}}}',
    ],
    os.path.join('rtl', 'blockBRegs.sv'): [
        'logic accW1_reg_written_1; // write-once: field rsvd[44:32] written since reset',
        'logic accW1_reg_written_2; // write-once: field rsvd[31:15] written since reset',
        'logic accW1_reg_written_4; // write-once: field reserved0 written since reset',
        "accW1_reg[7:7], apbReg.pwdata[7:7], accW1_reg_update_0 & ~accW1_reg_written_4, 1'h00000000)",
    ],
}


def make_mixed(project, target, subdir=''):
    env = dict(os.environ, NO_COLOR='1')
    cmd = ['make', '-j8', '-C', os.path.join(project, subdir), f'REPO_ROOT={project}', f'A2C_ROOT={base_dir}', target]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=1200, env=env)


def check_handler_model(tmp):
    """Generate a copy of examples/mixed with HANDLER_REGISTERS on its register
    handler, check the hwRegisterIf members and the written flags of the
    Reserved fields, build the model and run HANDLER_TEST in it."""
    project = os.path.join(tmp, 'mixed')
    shutil.copytree(MIXED, project, ignore=shutil.ignore_patterns('build', 'regr', '*.db', '.gen'))
    design = os.path.join(project, 'arch', 'yaml', 'mixed.yaml')
    with open(design) as f:
        text = f.read()
    assert text.count('  dRegSt:\n') == 1 and text.count('\nregisterConnections:\n') == 1
    text = text.replace('  dRegSt:\n', HANDLER_STRUCTURE + '  dRegSt:\n')
    text = text.replace('\nregisterConnections:\n', '\n' + HANDLER_REGISTERS + '\nregisterConnections:\n' + HANDLER_CONNECTIONS)
    with open(design, 'w') as f:
        f.write(text)
    cpu = os.path.join(project, 'model', 'cpu.cppm')
    with open(cpu) as f:
        text = f.read()
    assert text.count(HANDLER_TEST_ANCHOR) == 1
    with open(cpu, 'w') as f:
        f.write(text.replace(HANDLER_TEST_ANCHOR, '    valHigh = data.data;\n' + HANDLER_TEST +
                             HANDLER_TEST_ANCHOR[len('    valHigh = data.data;\n'):]))
    for target in ('db', 'gen'):
        result = make_mixed(project, target)
        if result.returncode != 0:
            return [f"make {target} failed:\n{result.stdout}\n{result.stderr}"]
    errors = []
    for rel, texts in HANDLER_TEXT.items():
        with open(os.path.join(project, rel)) as f:
            text = f.read()
        errors += [f"{rel} has no {want!r}" for want in texts if want not in text]
    result = make_mixed(project, 'lint', 'rtl')
    if result.returncode != 0:
        errors.append(f"make lint failed on the copy's RTL:\n{result.stdout}\n{result.stderr}")
    result = make_mixed(project, 'run', 'rundir')
    out = result.stdout + result.stderr
    if result.returncode != 0 or 'handler model access type checks success' not in out:
        errors.append(f"the model build or run failed ({result.returncode}):\n{out[-4000:]}")
    return errors


REJECTED = (
    ('an unknown regType',
     '    - { register: accBad, regType: w2c, block: uvmRegsStat, structure: uvmRegsScratchSt, desc: "Not a type" }\n',
     None, ['field regType, w2c is not in the allowed values: ']),
    ('a written accessType',
     '    - { register: accSet, regType: w1c, accessType: w1c, block: uvmRegsStat, structure: uvmRegsScratchSt, '
     'desc: "Sets accessType" }\n',
     None, ["register 'accSet' sets accessType. accessType is derived from regType and must not be written"]),
    ('a w1c register wider than the bus',
     '    - { register: accWide, regType: w1c, block: uvmRegsStat, structure: uvmRegsTabSt, desc: "Up to 40 bits" }\n',
     None, ["w1c register 'accWide' of block 'uvmRegsStat' can be up to 40 bits wide",
            "The generators build w1c registers as ext."]),
    ('a w1 register with a field that crosses a bus word',
     '    - { register: accSpan, regType: w1, block: uvmRegsStat, structure: accSpanSt, desc: "Field a spans" }\n',
     lambda text: text.replace('\nstructures:\n', '\nstructures:\n    accSpanSt:\n'
                               '        a: { varType: uvmRegsWordT, desc: "Bits 39:24" }\n'
                               '        b: { varType: uvmRegsByteT, desc: "Bits 23:16" }\n'
                               '        c: { varType: uvmRegsWordT, desc: "Bits 15:0" }\n', 1),
     ["w1 register 'accSpan' of block 'uvmRegsStat' has field 'a' at bits [39:24], which crosses the 32-bit bus "
      "word boundary at bit 32"]),
    ('a w1 register whose structure is parameterizable',
     '    - { register: accOnceParam, regType: w1, block: uvmRegsScale, structure: uvmRegsScaleSt, desc: "Param" }\n',
     None, ["w1 register 'accOnceParam' of block 'uvmRegsScale' has the parameterizable structure 'uvmRegsScaleSt'"]),
    ('a bad regAccess', '', lambda text: text.replace('regAccess: ro,', 'regAccess: rx,'),
     ['field regAccess, rx is not in the allowed values: true, false, rw, ro, wo']),
)


def check_rejected(tmp):
    errors = []
    for i, (label, rows, edit, expected) in enumerate(REJECTED):
        project = os.path.join(tmp, f'rejected{i}')
        copy_example(project, rows, edit)
        result = make(project, 'db')
        out = result.stdout + result.stderr
        if result.returncode == 0 or not all(text in out for text in expected):
            errors.append(f"make db with {label} returned {result.returncode}; expected an error with {expected}:\n{out}")
            continue
        if label == 'an unknown regType':
            listed = re.search(r'field regType, w2c is not in the allowed values: ([\w, ]+)', out).group(1)
            if sorted(listed.split(', ')) != sorted(ACCESS_TYPES):
                errors.append(f"the error lists {listed}, expected every name in {sorted(ACCESS_TYPES)}")
    return errors


def run_case(label, check, *args):
    try:
        result = check(*args)
    except AssertionError as exc:
        result = [str(exc)]
    errors = result[0] if isinstance(result, tuple) else result
    for error in errors:
        print(f"FAIL: {label}: {error}")
    if not errors:
        print(f"PASS: {label}" + (f" ({result[1]} files)" if isinstance(result, tuple) else ""))
    return not errors


def run_all_tests():
    tmp = tempfile.mkdtemp(prefix='a2c_access_types_')
    try:
        results = [
            run_case("the schema, pysrc/regAccessTypes.py and regspec.css name the same regType values", check_table),
            run_case("each ext-built type keeps its name in accessType, is generated as ext and shows its name "
                     "on the register specification" + ("" if shutil.which('antora') else " (adoc source only)"),
                     check_generation, tmp),
            run_case("wo, w1 and wo1 reach their block on a status port, generate the read-zero logic and one "
                     "written flag per field in the model and the RTL handler, name their UVM field policy, "
                     "the RTL lints, and a reset clears the RTL written flags",
                     check_native, tmp),
            run_case("on a register handler model, wo, w1 and wo1 build as hwRegisterIf with their access "
                     "arguments, the Reserved fields of a w1 register get written flags in the model and the "
                     "RTL, and the model run keeps every bit's first write",
                     check_handler_model, tmp),
            run_case("make db stops on an unknown regType, a written accessType, a w1c register wider than the "
                     "bus, a w1 field across a bus word and a parameterizable w1 register, naming the type as "
                     "written", check_rejected, tmp),
        ]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0 if all(results) else 1


if __name__ == '__main__':
    sys.exit(run_all_tests())
