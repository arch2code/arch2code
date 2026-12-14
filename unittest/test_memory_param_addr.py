#!/usr/bin/env python3
"""The memory models on an address type sized by a parameter of the
instantiating module.

unittest/fixtures/memory_param_addr_tb.sv puts memory_sp, memory_sp_ext,
memory_dp, memory_dp_2clk and memory_dp_ext on a a2c_memory_if whose address type is
a packed struct sized by a parameter the parent overrides, as a parameterized
block's generated RTL declares it. Questa 2026.3 stopped loading such a design
when a model took $bits of the port member directly in a typedef (vsim-12078);
the models now pass the width through a localparam.

Only Questa rejects the old form, so the suite needs it: it runs when
$QUESTA_HOME/bin/vsim exists, as for USE_QUESTA=1, and is skipped otherwise,
with the reason. A vsim found only on PATH is not used: it can be another
release or a site wrapper. The bench then runs under Questa (vlog, vopt, vsim)
and under Verilator; each run must print TB_PASS and exit 0, and the Questa run
must report no "** Error" or "** Fatal" line.
"""

import os
import subprocess
import sys
import tempfile

test_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.dirname(test_dir)
SV_DIR = os.path.join(base_dir, 'common', 'systemVerilog')
MODELS = [os.path.join(SV_DIR, f'{m}.sv') for m in
          ('memory_sp', 'memory_sp_ext', 'memory_dp', 'memory_dp_2clk', 'memory_dp_ext')]
MEMORY_IF = os.path.join(base_dir, 'interfaces', 'memory', 'a2c_memory_if.sv')
TB_SV = os.path.join(test_dir, 'fixtures', 'memory_param_addr_tb.sv')
TOP = 'memory_param_addr_tb'


def run(cmd, cwd, env=None):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=600, env=env)
    return p.returncode, p.stdout + p.stderr


def verilator():
    with tempfile.TemporaryDirectory() as tmp:
        obj = os.path.join(tmp, 'obj')
        # Timed binaries built through Verilator's ccache wrapper in a fresh
        # temporary directory abort at startup; build without the cache.
        rc, out = run(['verilator', '--binary', '--timing', '-j', '4', '--top-module', TOP, '-Mdir', obj,
                       MEMORY_IF] + MODELS + [TB_SV], tmp, dict(os.environ, CCACHE_DISABLE='1'))
        if rc != 0:
            raise AssertionError(f'build failed:\n{out}')
        rc, out = run([os.path.join(obj, f'V{TOP}')], tmp)
        if rc != 0 or 'TB_PASS' not in out:
            raise AssertionError(f'run failed (exit {rc}):\n{out}')


def questa_bin():
    home = os.environ.get('QUESTA_HOME')
    if home and os.access(os.path.join(home, 'bin', 'vsim'), os.X_OK):
        return os.path.join(home, 'bin')
    return None


def questa(qbin):
    with tempfile.TemporaryDirectory() as tmp:
        steps = [[os.path.join(qbin, 'vlib'), 'work'],
                 [os.path.join(qbin, 'vlog'), '-sv', MEMORY_IF] + MODELS + [TB_SV],
                 [os.path.join(qbin, 'vopt'), TOP, '-o', 'opt'],
                 [os.path.join(qbin, 'vsim'), '-c', 'opt', '-do', 'run -all; quit -f']]
        out = ''
        for cmd in steps:
            rc, o = run(cmd, tmp)
            out += o
            if rc != 0:
                raise AssertionError(f'{os.path.basename(cmd[0])} failed (exit {rc}):\n{out}')
        if 'TB_PASS' not in out or '** Error' in out or '** Fatal' in out:
            raise AssertionError(f'run failed:\n{out}')


def main():
    print('=' * 72)
    print('memory models with a parameter-sized packed-struct address')
    print('=' * 72)
    qbin = questa_bin()
    if not qbin:
        print('SKIP: no $QUESTA_HOME/bin/vsim, and only Questa rejects the old form (vsim-12078). '
              'Set QUESTA_HOME to a Questa install to run this suite.')
        print('RESULT: skipped')
        return 0
    ok = True
    for name, fn in (('Questa', lambda: questa(qbin)), ('Verilator', verilator)):
        try:
            fn()
            print(f'PASS: {name}')
        except Exception as exc:
            print(f'FAIL: {name}: {exc}')
            ok = False
    print('RESULT: ' + ('all checks passed' if ok else 'failures above'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
