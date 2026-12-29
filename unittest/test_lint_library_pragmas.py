#!/usr/bin/env python3
"""Generated packages and library files lint clean under Verilator -Wall.

A package holds every constant of its context, and an interface declares every
signal of its protocol; a design that imports or connects them uses some. So
the package template emits its localparams inside a
`verilator lint_off UNUSEDPARAM` / `lint_on` pair, and each interface
definition wraps its signal declarations in the same pair for UNUSEDSIGNAL.

Checks:
- every interfaces/*/*_if.sv declares its signals inside the UNUSEDSIGNAL pair;
- common/systemVerilog/asserts.svh ends with a newline;
- a package rendered by templates/systemVerilog/package.py carries the
  UNUSEDPARAM pair around its localparams;
- `verilator --lint-only -Wall` of a small top that uses one constant of that
  package and two signals of apb_if, and includes asserts.svh, gives no
  warning;
- the same lint with the pragma lines taken out of copies of the package and
  apb_if.sv gives UNUSEDPARAM and UNUSEDSIGNAL, so the check would see them.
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

from templates.systemVerilog import package

PRAGMA = re.compile(r'/\* verilator lint_(off|on) (\w+) \*/')
DECL = re.compile(r'^\s*(?!localparam|parameter|typedef|modport|//|/\*)[A-Za-z_][\w:]*(\s*\[[^\]]*\])*\s+[A-Za-z_]\w*\s*;')

TOP = '''`include "asserts.svh"
module lint_top (input logic clk, input logic [7:0] a, output logic [7:0] y);
    import lint_pkg::*;
    apb_if #(.data_t(logic [7:0]), .addr_t(logic [7:0])) bus ();
    assign bus.paddr = a;
    assign bus.psel = 1'b1;
    logic [7:0] q;
    always_ff @(posedge clk) q <= bus.paddr + 8'(USED_CONST);
    assign y = q & {8{bus.psel}};
endmodule
'''


def interface_signals_wrapped(path):
    """Every signal declaration before the first modport is inside the pair."""
    state, bad = False, []
    for n, line in enumerate(open(path).read().splitlines(), 1):
        m = PRAGMA.search(line)
        if m and m.group(2) == 'UNUSEDSIGNAL':
            state = m.group(1) == 'off'
            continue
        if re.match(r'^\s*modport\b', line):
            break
        if DECL.match(line) and not state:
            bad.append(n)
    return bad


def rendered_package():
    package.importPackages = lambda *args, **kwargs: ''

    class Prj:
        contextSvPackageName = {'ctx': 'lint_pkg'}

    def const(name, value):
        return {'constant': name, 'value': value, 'maxValue': value, 'valueType': 'uint',
                'isParameterizable': False, 'desc': name}
    data = {'context': ['ctx'], 'constants': {'a': const('USED_CONST', 1), 'b': const('UNUSED_CONST', 2)},
            'types': {}, 'enums': {}, 'structures': {}}
    return package.render(None, Prj(), data) + '\n'


def lint(files, incdir):
    result = subprocess.run(['verilator', '--lint-only', '-Wall', '-Wno-fatal', f'+incdir+{incdir}',
                             '--top-module', 'lint_top', *files], capture_output=True, text=True)
    return [line for line in (result.stdout + result.stderr).splitlines() if line.startswith('%Warning')]


def main():
    failures = []

    def check(ok, message, detail=''):
        print(f"{'PASS' if ok else 'FAIL'}: {message}")
        if not ok:
            failures.append(message)
            if detail:
                print(detail)

    for path in sorted(glob.glob(os.path.join(base_dir, 'interfaces', '*', '*_if.sv'))):
        bad = interface_signals_wrapped(path)
        check(not bad, f"{os.path.relpath(path, base_dir)}: signals inside lint_off UNUSEDSIGNAL",
              f"unwrapped declarations at lines {bad}")
    asserts = os.path.join(base_dir, 'common', 'systemVerilog', 'asserts.svh')
    check(open(asserts, 'rb').read().endswith(b'\n'), "asserts.svh ends with a newline")

    pkg = rendered_package()
    lines = pkg.splitlines()
    params = [i for i, line in enumerate(lines) if line.startswith('localparam')]
    off = [i for i, line in enumerate(lines) if 'lint_off UNUSEDPARAM' in line]
    on = [i for i, line in enumerate(lines) if 'lint_on UNUSEDPARAM' in line]
    check(len(params) == 2 and len(off) == 1 and len(on) == 1 and off[0] < params[0] and params[-1] < on[0],
          "the rendered package has its localparams inside lint_off UNUSEDPARAM", pkg)

    if shutil.which('verilator') is None:
        check(False, "verilator is on PATH")
    else:
        tmp = tempfile.mkdtemp(prefix='lint_library_', dir=test_dir)
        try:
            apb = os.path.join(base_dir, 'interfaces', 'apb', 'apb_if.sv')
            incdir = os.path.join(base_dir, 'common', 'systemVerilog')
            for name, text in (('lint_pkg.sv', pkg), ('lint_top.sv', TOP)):
                with open(os.path.join(tmp, name), 'w') as fh:
                    fh.write(text)
            files = [os.path.join(tmp, 'lint_pkg.sv'), apb, os.path.join(tmp, 'lint_top.sv')]
            warnings = lint(files, incdir)
            check(not warnings, "Verilator -Wall: no warning from the package, apb_if or asserts.svh",
                  '\n'.join(warnings))

            bare = os.path.join(tmp, 'bare')
            os.mkdir(bare)
            for src, name in ((os.path.join(tmp, 'lint_pkg.sv'), 'lint_pkg.sv'), (apb, 'apb_if.sv')):
                with open(os.path.join(bare, name), 'w') as fh:
                    fh.write(''.join(line for line in open(src).readlines() if not PRAGMA.search(line)))
            warnings = lint([os.path.join(bare, 'lint_pkg.sv'), os.path.join(bare, 'apb_if.sv'),
                             os.path.join(tmp, 'lint_top.sv')], incdir)
            check(any('UNUSEDPARAM' in w for w in warnings) and any('UNUSEDSIGNAL' in w for w in warnings),
                  "without the pragmas the same lint reports UNUSEDPARAM and UNUSEDSIGNAL", '\n'.join(warnings))
        finally:
            remove_tree(tmp)

    if failures:
        print(f"\n{len(failures)} check(s) failed")
        return 1
    print("\nAll lint-library checks passed")
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
