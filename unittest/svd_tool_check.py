#!/usr/bin/env python3
"""Tool check of the CMSIS-SVD file: Arm SVDConv, svd2rust and cargo accept
what arch2code.py --svd writes. The tools are not part of CI, so the unit
suite does not run this script. Run it by hand:

    PATH=~/.cargo/bin:<svdconv folder>:$PATH python3 unittest/svd_tool_check.py

svdconv, svd2rust and cargo must be on PATH; a missing tool fails the check.
cargo fetches the vcell crate from crates.io on the first run.

For apbDecode (register arrays, 37- and 48-bit registers split into words), mixed,
ip_test (enumerated values, registers wider than 64 bits, derived
peripherals) and the uvmRegs copy test_svd.py builds (every access type, a
one-bit w1c register, an enum register array, enum fields split across
words of a 34-bit and a 70-bit register, an array of 64-bit registers, a
memory-only instance, and a wrapper placed twice), it checks:

- svdconv --strict reports no error.
- svd2rust --target none writes the crate source, and cargo build of the
  crate has no warning (RUSTFLAGS=-D warnings).
- In the uvmRegs crate, the w1c field writer has clear_bit_by_one(), a
  modify of a w1c register writes 0 to its w1c bits and keeps the rest, and
  the u32 words of the 34-bit svd_mid and of the second element of the
  64-bit array svd_arr64 read the memory at the offsets the register map view
  gives (cargo test of a host test that maps the register block onto memory).

twoClk is not checked: its only window holds only a memory, so --svd writes
no file for it (test_svd.py checks that it stops). The uvmRegs copy covers a
memory-only instance beside peripherals.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile

from _addrctl_helpers import base_dir, projectOpen, run_arch2code
from test_svd import copy_fixture

TOOLS = ('svdconv', 'svd2rust', 'cargo')
PROJECTS = {
    'apbDecode': os.path.join(base_dir, 'examples', 'apbDecode', 'arch', 'yaml', 'project.yaml'),
    'mixed': os.path.join(base_dir, 'examples', 'mixed', 'arch', 'yaml', 'project.yaml'),
    'ip_test': os.path.join(base_dir, 'examples', 'ip_test', 'prj', 'yaml', 'ip_testProject.yaml'),
}

CARGO_TOML = """[package]
name = "pac"
version = "0.1.0"
edition = "2021"

[dependencies]
critical-section = { version = "1.0", optional = true }
vcell = "0.1.2"

[features]
rt = []
"""

# USTAT (module ustat) is the uvmRegsStat window. acc_w1c has one 16-bit
# field, acc_w1cbit the 1-bit field invert, so modify must write 0 to bits
# [15:0] and to bit 0. offset_constants() gives the offsets of svd_mid and
# svd_arr64 from the register map view.
W1C_TEST = """use pac::ustat::RegisterBlock;

fn block(memory: &mut [u32]) -> &RegisterBlock {
    unsafe { &*(memory.as_mut_ptr() as *const RegisterBlock) }
}

#[test]
fn modify_writes_zero_to_w1c_bits() {
    let mut memory = vec![0u32; 0x1000 / 4];
    let regs = block(&mut memory);
    unsafe {
        regs.acc_w1c().write(|w| w.bits(0xFFFF_FFFF));
        regs.acc_w1cbit().write(|w| w.bits(0xFFFF_FFFF));
    }
    regs.acc_w1c().modify(|_, w| w);
    regs.acc_w1cbit().modify(|_, w| w);
    assert_eq!(regs.acc_w1c().read().bits(), 0xFFFF_0000);
    assert_eq!(regs.acc_w1cbit().read().bits(), 0xFFFF_FFFE);
}

#[test]
fn clear_bit_by_one_writes_one() {
    let mut memory = vec![0u32; 0x1000 / 4];
    let regs = block(&mut memory);
    regs.acc_w1cbit().write(|w| w.invert().clear_bit_by_one());
    assert_eq!(regs.acc_w1cbit().read().bits(), 1);
}

#[test]
fn split_words_sit_at_their_offsets() {
    let mut memory = vec![0u32; 0x1000 / 4];
    memory[SVD_MID / 4] = 0x1111_1111;
    memory[SVD_MID / 4 + 1] = 0x2222_2222;
    memory[(SVD_ARR64 + SVD_ARR64_STRIDE) / 4] = 0x3333_3333;
    memory[(SVD_ARR64 + SVD_ARR64_STRIDE) / 4 + 1] = 0x4444_4444;
    let regs = block(&mut memory);
    let low: u32 = regs.svd_mid_0().read().bits();
    let high: u32 = regs.svd_mid_1().read().bits();
    assert_eq!((low, high), (0x1111_1111, 0x2222_2222));
    let low: u32 = regs.svd_arr64_0(1).read().bits();
    let high: u32 = regs.svd_arr64_1(1).read().bits();
    assert_eq!((low, high), (0x3333_3333, 0x4444_4444));
    assert_eq!(regs.svd_arr64_0(0).read().bits(), 0);
}
"""


def run(cmd, cwd, env=None):
    result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=900,
                            env=dict(os.environ, NO_COLOR='1', **(env or {})))
    print(f"  {' '.join(cmd)}: exit {result.returncode}")
    return result


def offset_constants(db):
    """Rust constants of the view's offsets of svd_mid and svd_arr64 in uStat."""
    inst = next(i for i in projectOpen(db).getRegisterMapView()['instances'] if i['headerPath'] == ['uStat'])
    regs = {reg['name']: reg for reg in inst['registers']}
    return (f"const SVD_MID: usize = {regs['svd_mid']['offset']:#x};\n"
            f"const SVD_ARR64: usize = {regs['svd_arr64']['offset']:#x};\n"
            f"const SVD_ARR64_STRIDE: usize = {regs['svd_arr64']['stride']:#x};\n")


def write_svd(project_yaml, work):
    db = os.path.join(work, 'project.db')
    result = run_arch2code(project_yaml, db, timeout=300)
    if result.returncode != 0:
        raise AssertionError(f"database build failed:\n{result.stdout}\n{result.stderr}")
    out = os.path.join(work, 'svd')
    result = run([sys.executable, os.path.join(base_dir, 'arch2code.py'), '--db', db, '-r', '--svd', '--svdOut', out],
                 base_dir)
    if result.returncode != 0:
        raise AssertionError(f"--svd failed:\n{result.stdout}\n{result.stderr}")
    names = os.listdir(out)
    if len(names) != 1:
        raise AssertionError(f"--svd wrote {names}, expected one file")
    return os.path.join(out, names[0])


def check_tools(label, project_yaml, work, w1cTest=False):
    os.makedirs(work)
    svdFile = write_svd(project_yaml, work)
    errors = []
    # SVDConv exits 0 when clean, 1 with warnings only, 2 or more with errors.
    result = run(['svdconv', os.path.basename(svdFile), '--strict'], os.path.dirname(svdFile))
    found = re.search(r'Found (\d+) Error\(s\) and (\d+) Warning\(s\)', result.stdout)
    if result.returncode > 1 or not found or found.group(1) != '0':
        return [f"svdconv reports errors:\n{result.stdout}{result.stderr}"]
    print(f"  svdconv: {found.group(0)}")
    crate = os.path.join(work, 'crate')
    os.makedirs(os.path.join(crate, 'src'))
    result = run(['svd2rust', '--target', 'none', '-i', svdFile, '-o', os.path.join(crate, 'src')], crate)
    if result.returncode != 0:
        return [f"svd2rust failed:\n{result.stdout}{result.stderr}"]
    with open(os.path.join(crate, 'Cargo.toml'), 'w') as f:
        f.write(CARGO_TOML)
    strict = {'RUSTFLAGS': '-D warnings'}
    result = run(['cargo', 'build'], crate, strict)
    if result.returncode != 0 or 'warning' in result.stderr:
        return [f"cargo build failed or warned:\n{result.stderr}"]
    if w1cTest:
        os.makedirs(os.path.join(crate, 'tests'))
        with open(os.path.join(crate, 'tests', 'w1c.rs'), 'w') as f:
            f.write(W1C_TEST + offset_constants(os.path.join(work, 'project.db')))
        result = run(['cargo', 'test', '--test', 'w1c'], crate, strict)
        passed = re.search(r'test result: ok\. (\d+) passed', result.stdout)
        if result.returncode != 0 or not passed or passed.group(1) != '3':
            errors.append(f"the w1c test failed:\n{result.stdout}{result.stderr}")
        else:
            print(f"  cargo test: {passed.group(0)}")
    return errors


def run_case(label, check, *args):
    print(f"{label}:")
    try:
        errors = check(*args)
    except AssertionError as exc:
        errors = [str(exc)]
    for error in errors:
        print(f"FAIL: {label}: {error}")
    if not errors:
        print(f"PASS: {label}")
    return not errors


def run_all_tests():
    missing = [tool for tool in TOOLS if not shutil.which(tool)]
    if missing:
        print(f"FAIL: {', '.join(missing)} not on PATH; put ~/.cargo/bin and the svdconv folder on PATH")
        return 1
    tmp = tempfile.mkdtemp(prefix='a2c_svd_tools_')
    try:
        results = [run_case(f"{label}: SVDConv, svd2rust and cargo accept the SVD file", check_tools,
                            label, project_yaml, os.path.join(tmp, label))
                   for label, project_yaml in PROJECTS.items()]
        project_yaml = copy_fixture(os.path.join(tmp, 'uvmRegs_src'))
        results.append(run_case("uvmRegs with every access type, enums, a count, split registers, a memory-only "
                                "instance and uWrap placed twice: SVDConv, svd2rust and cargo accept the SVD file, "
                                "and a modify writes 0 to w1c bits",
                                check_tools, 'uvmRegs', project_yaml, os.path.join(tmp, 'uvmRegs'), True))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0 if all(results) else 1


if __name__ == '__main__':
    sys.exit(run_all_tests())
