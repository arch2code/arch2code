#!/usr/bin/env python3
"""svInterfaceNames: the SystemVerilog names of the interface types a2c ships.

Works on a private copy of examples/twoClk, a root project that builds the RTL
of its child project ip:
- unset (legacy): the generated RTL names apb_if and rdy_vld_if, rtl.f carries
  no define, and the RTL lints;
- a2c in both project files: a2c_apb_if and a2c_rdy_vld_if, rtl.f defines
  A2C_NS_IF_NAMES, and the RTL lints;
- a2c in the root only: make db rejects the child's different value;
- a value other than legacy or a2c fails make db;
- with a third-party module named ahb_if in the compile, an RTL module with an
  AHB port lints under a2c and fails under legacy, the clash a2c avoids.
"""

import os
import shutil
import subprocess
import sys
import tempfile

from _addrctl_helpers import base_dir, test_dir
from _tmp_helpers import close_db, remove_tree


SOURCE = os.path.join(base_dir, 'examples', 'twoClk')
PROJECT_FILES = {'.': 'prj/yaml/project.yaml', 'ip': 'prj/yaml/twoClkIpProject.yaml'}


def run(cmd, cwd=None):
    close_db()
    env = dict(os.environ, NO_COLOR='1')
    return subprocess.run(cmd, capture_output=True, text=True, timeout=3600, env=env, cwd=cwd)


def make(directory, *targets):
    result = run(['make', '-C', directory, '-j8', *targets])
    if result.returncode != 0:
        raise AssertionError(f"make {' '.join(targets)} failed in {directory}:\n{result.stdout}\n{result.stderr}")
    return result.stdout + result.stderr


def copy_two_clk(modes):
    """A copy of examples/twoClk with svInterfaceNames set per project ('.' or
    'ip' -> value; a missing project leaves the key unset)."""
    work = tempfile.mkdtemp(prefix='sv_intf_names_', dir=test_dir)
    try:
        shutil.copytree(SOURCE, work, dirs_exist_ok=True, ignore=shutil.ignore_patterns(
            'build*', '.gen', '*.db', '*.db-*', 'compile_commands.json'))
        for project in PROJECT_FILES:
            root = os.path.normpath(os.path.join(work, project))
            for relpath in ('Makefile', 'rundir/Makefile', 'rtl/Makefile', 'include/make/shared.mk'):
                path = os.path.join(root, relpath)
                if not os.path.exists(path):
                    continue
                with open(path) as f:
                    lines = f.read().splitlines(keepends=True)
                hits = [i for i, line in enumerate(lines) if line.startswith('REPO_ROOT = ')]
                if len(hits) != 1:
                    raise AssertionError(f"{path} has no single REPO_ROOT assignment")
                lines[hits[0]] = f'REPO_ROOT = {root}\n'
                with open(path, 'w') as f:
                    f.write(''.join(lines))
        for project, mode in modes.items():
            with open(os.path.join(work, project, PROJECT_FILES[project]), 'a') as f:
                f.write(f'\nsvInterfaceNames: {mode}\n')
    except BaseException:
        remove_tree(work)
        raise
    return work


def read(work, relpath):
    with open(os.path.join(work, relpath)) as f:
        return f.read()


def generate_and_lint(modes, names, define):
    work = copy_two_clk(modes)
    try:
        for project in ('ip', '.'):
            make(os.path.join(work, project), 'db')
            make(os.path.join(work, project), 'gen')
        top, ip = read(work, 'rtl/twoClk.sv'), read(work, 'ip/rtl/twoClkIpSrc.sv')
        missing = [n for n in (f'{names["apb"]}.dst twoClkReg', f'{names["rdy_vld"]} #') if n not in top]
        missing += [n for n in (f'{names["rdy_vld"]}.',) if n not in ip]
        if missing:
            print(f"FAIL {modes}: generated RTL lacks {missing}")
            return False
        defines = [line for line in read(work, 'rtl/rtl.f').splitlines() if 'A2C_' in line and 'define' in line]
        if defines != ([f'+define+{define}'] if define else []):
            print(f"FAIL {modes}: rtl.f defines {defines}")
            return False
        make(os.path.join(work, 'rtl'), 'lint')
        print(f"PASS {modes or 'unset'}: {names['apb']}, {names['rdy_vld']}, rtl.f {defines}, lint clean")
        return True
    finally:
        remove_tree(work)


def check_unset_is_legacy():
    return generate_and_lint({}, {'apb': 'apb_if', 'rdy_vld': 'rdy_vld_if'}, None)


def check_a2c_both():
    return generate_and_lint({'.': 'a2c', 'ip': 'a2c'}, {'apb': 'a2c_apb_if', 'rdy_vld': 'a2c_rdy_vld_if'},
                             'A2C_NS_IF_NAMES')


def db_fails(modes, expect):
    work = copy_two_clk(modes)
    try:
        result = run(['make', '-C', work, 'db'])
        out = result.stdout + result.stderr
        if result.returncode == 0 or expect not in out:
            print(f"FAIL {modes}: make db rc={result.returncode}, expected an error with {expect!r}\n{out[-2000:]}")
            return False
        print(f"PASS {modes}: make db fails with {expect!r}")
        return True
    finally:
        remove_tree(work)


def check_child_mismatch():
    return db_fails({'.': 'a2c'}, "'legacy' in child project 'twoClkIp'")


def check_bad_value():
    return db_fails({'.': 'short', 'ip': 'short'}, "must be one of legacy, a2c")


def check_third_party_clash():
    # A third party's module ahb_if, as caliptra-ss i3c-core ships, beside RTL
    # with an AHB port of the name its mode gives.
    work = tempfile.mkdtemp(prefix='sv_intf_clash_', dir=test_dir)
    try:
        files = {
            'tp_ahb_if.sv': "module ahb_if (input logic hclk_i, output logic [7:0] dummy_o);\n"
                            "  assign dummy_o = 8'h0;\nendmodule\n",
            'tp_i3c.sv': "module tp_i3c (input logic clk, output logic [7:0] d);\n"
                         "  ahb_if u_ahb (.hclk_i(clk), .dummy_o(d));\nendmodule\n",
            'top.sv': '`include "a2c_if_names.svh"\n'
                      "module user (`A2C_IF(ahb).dst bus, output logic [31:0] r);\n"
                      "  assign bus.hreadyout = 1'b1; assign bus.hresp = 1'b0; assign bus.hrdata = '0;\n"
                      "  assign r = bus.haddr;\nendmodule\n"
                      "module top (input logic clk, output logic [7:0] d, output logic [31:0] r);\n"
                      "  `A2C_IF(ahb) bus();\n  tp_i3c u_i3c (.clk(clk), .d(d));\n"
                      "  user u_user (.bus(bus), .r(r));\nendmodule\n",
        }
        for name, text in files.items():
            with open(os.path.join(work, name), 'w') as f:
                f.write(text)
        cmd = ['verilator', '--lint-only', '-Wno-fatal', '--top-module', 'top',
               '-F', os.path.join(base_dir, 'common', 'systemVerilog', 'a2c.f'), *files]
        a2c = run([*cmd, '+define+A2C_NS_IF_NAMES'], cwd=work)
        legacy = run([*cmd, '+define+A2C_LEGACY_IF_NAMES'], cwd=work)
        if a2c.returncode != 0 or legacy.returncode == 0 or "'ahb_if'" not in legacy.stderr:
            print(f"FAIL third-party ahb_if: a2c rc={a2c.returncode}\n{a2c.stderr[-1500:]}\n"
                  f"legacy rc={legacy.returncode}\n{legacy.stderr[-1500:]}")
            return False
        print("PASS third-party module ahb_if: lints beside a2c_ahb_if, clashes with legacy ahb_if")
        return True
    finally:
        remove_tree(work)


def main():
    checks = (check_unset_is_legacy, check_a2c_both, check_child_mismatch, check_bad_value,
              check_third_party_clash)
    failed = [check.__name__ for check in checks if not check()]
    if failed:
        print(f"SOME TESTS FAILED: {', '.join(failed)}")
        return 1
    print("ALL TESTS PASSED")
    return 0


if __name__ == '__main__':
    sys.exit(main())
