#!/usr/bin/env python3
"""vl_ico_gate.py keeps a patched Verilated top exact in the cases its review found.

Each case verilates a small counter (unittest/fixtures/vl-ico-gate-findings)
with the wrapper flow's speed-ups (a2c_vl_pins.h, and vl_ico_gate.py run as
verilator --build's make), drives it from a small sc_main and checks the RTL
result:

- order: a rising clk edge and a data change in one delta, in both write
  orders, and the data one delta after the edge. The counter counts every
  edge (a gate that let a data change hide an edge lost counts).
- hist: d glitches while clk is low, then clk rises and d changes in the same
  delta. q2 <= q holds the value q had before the edge, never the glitch.
- fall: the falling edge and an input change in one delta, with
  A2C_VL_FALL_EVAL=1 and with a trace on (both put the falling edge back into
  eval). The run ends without E115: eval is the top's only writer.
- two: two traced tops of one type elaborate without W505 (no process name
  shared between them).
- crafted: the script is run on generated C++ edited the way Verilator can
  emit it. A clock read by an ico_comb function is not a pure clock (not
  patched); a clock with a second copy keeps that copy current on the light
  path (or the top is refused); an ico function with no closing brace is
  refused (not patched).

usage: test_vl_ico_gate_findings.py [--only order,hist,...]
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

from _addrctl_helpers import base_dir, test_dir

GATE = os.path.join(base_dir, 'common', 'verilator', 'vl_ico_gate.py')
PINS = os.path.join(base_dir, 'common', 'verilator', 'a2c_vl_pins.h')
FIXTURE = os.path.join(test_dir, 'fixtures', 'vl-ico-gate-findings')
VL_FLAGS = ['-sc', '-sv', '--trace', '--pins-bv', '2', '--no-timing', '-Wno-fatal', '-O3',
            '--x-assign', 'fast', '--x-initial', 'fast', '--output-split', '0', '--output-split-cfuncs', '0',
            '--inline-cfuncs', '0', '--inline-cfuncs-product', '0', '--top-module', 'cnt']
# a2c-vl-wrap.mk adds the common/systemc include path for a patched top.
VL_CFLAGS = ('-std=c++17 -DSC_CPLUSPLUS=201703L -DSC_INCLUDE_DYNAMIC_PROCESSES -I' +
             os.path.join(base_dir, 'common', 'systemc'))
JOBS = '4'


def run(cmd, cwd, env=None, timeout=600):
    e = {k: v for k, v in os.environ.items() if k not in ('A2C_VL_FALL_EVAL', 'TRACE')}
    e.update(env or {})
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=e)


def build(work, name, sv, main):
    """A patched top built as the wrapper flow builds it; returns (binary, diagnostic)."""
    mdir = os.path.join(work, name)
    b = run(['verilator', *VL_FLAGS, '--compiler-include', PINS, '--build', '--exe', '-j', JOBS,
             '-CFLAGS', VL_CFLAGS, '--Mdir', mdir, os.path.join(FIXTURE, sv), os.path.join(FIXTURE, main)],
            # Each build has its own temporary directory, and the precompiled header
            # --compiler-include makes records that directory: a ccache hit from an
            # earlier run hands back a header that names a removed directory.
            work, env={'MAKE': f'{sys.executable} {GATE} --make', 'CCACHE_DISABLE': '1'})
    if b.returncode != 0 or 'vl_ico_gate: cnt patched:' not in b.stdout:
        return None, f'build rc={b.returncode}\n{b.stdout[-3000:]}{b.stderr[-3000:]}'
    return os.path.join(mdir, 'Vcnt'), ''


def case_order(work):
    exe, diag = build(work, 'order', 'cnt.sv', 'order.cpp')
    if not exe:
        return [(False, 'order: build', diag)]
    out = []
    for mode in ('clkfirst', 'dfirst', 'dlate'):
        r = run([exe, mode], work)
        rows = [(int(a), int(b)) for a, b in re.findall(r'i=(\d+) .* n=0d(\d+)', r.stdout)]
        ok = r.returncode == 0 and len(rows) == 6 and all(i == n for i, n in rows)
        out.append((ok, f'order, {mode}: the counter counts every rising edge (n = i)',
                    ' '.join(f'{i}:{n}' for i, n in rows) + '\n' + r.stdout + r.stderr))
    return out


def case_hist(work):
    exe, diag = build(work, 'hist', 'cnt_hist.sv', 'hist.cpp')
    if not exe:
        return [(False, 'hist: build', diag)]
    r = run([exe], work)
    return [(r.returncode == 0 and 'RESULT PASS' in r.stdout,
             'hist: q2 holds the value q had before each edge, never the glitch', r.stdout + r.stderr)]


def case_fall(work):
    exe, diag = build(work, 'fall', 'cnt.sv', 'fall.cpp')
    if not exe:
        return [(False, 'fall: build', diag)]
    out = []
    for env in ({'A2C_VL_FALL_EVAL': '1'}, {'TRACE': '1'}):
        for order in ('cfirst', 'dfirst'):
            r = run([exe, order], work, env=env)
            text = r.stdout + r.stderr
            out.append((r.returncode == 0 and 'E115' not in text and text.count('order=') == 4,
                        f'fall, {list(env)[0]}=1, {order}: the run ends without E115 (eval is the only writer)', text))
    return out


def case_two(work):
    exe, diag = build(work, 'two', 'cnt.sv', 'two.cpp')
    if not exe:
        return [(False, 'two: build', diag)]
    r = run([exe], work)
    text = r.stdout + r.stderr
    return [(r.returncode == 0 and 'W505' not in text and 'done t=' in text,
             'two: two traced tops of one type elaborate without W505', text)]


def seed(work):
    """The C++ of an unpatched Verilated cnt top, the input the crafted cases edit."""
    d = os.path.join(work, 'seed')
    v = run(['verilator', *VL_FLAGS, '--Mdir', d, os.path.join(FIXTURE, 'cnt.sv')], work)
    return d if v.returncode == 0 else None


def craft(work, name, edit):
    src = seed(work) if not os.path.isdir(os.path.join(work, 'seed')) else os.path.join(work, 'seed')
    if src is None:
        return None
    d = os.path.join(work, name)
    os.makedirs(d)
    for f in os.listdir(src):
        if f.endswith(('.cpp', '.h')):
            shutil.copy(os.path.join(src, f), d)
    edit(d)
    r = run([sys.executable, GATE, d, 'cnt'], work)
    return r.stdout + r.stderr, open(os.path.join(d, 'Vcnt.cpp')).read()


def root0(d):
    return os.path.join(d, 'Vcnt___024root__0.cpp')


def case_crafted(work):
    out = []

    def comb_reads_clock(d):
        with open(root0(d), 'a') as f:
            f.write('\nvoid Vcnt___024root___ico_comb__TOP__1(Vcnt___024root* vlSelf) {\n'
                    '    auto& vlSelfRef = std::ref(*vlSelf).get();\n    vlSelfRef.y = vlSelfRef.__Vcellinp__cnt__clk;\n}\n')
    r = craft(work, 'comb', comb_reads_clock)
    out.append((r is not None and 'not patched' in r[0],
                'crafted: a clock read by an ico_comb function is not a pure clock (not patched)', r and r[0]))

    def second_copy(d):
        p = root0(d)
        s = open(p).read()
        line = [l for l in s.split('\n') if 'VL_ASSIGN_ISI(1, vlSelfRef.__Vcellinp__cnt__clk, vlSelfRef.clk)' in l][0]
        s = s.replace(line, line.replace('__Vcellinp__cnt__clk,', '__Vcellinp__cnt__clk2,') + '\n' + line, 1)
        open(p, 'w').write(s)
    r = craft(work, 'copy', second_copy)
    ok = False
    if r is not None:
        patched = 'patched:' in r[0] and 'not patched' not in r[0]
        light = r[1].split('bool Vcnt::evalIco')[1].split('return Vcnt___024root___eval_ico')[0] if 'bool Vcnt::evalIco' in r[1] else ''
        ok = (not patched) or '__Vcellinp__cnt__clk2' in light
    out.append((ok, 'crafted: a second copy of the clock is kept current by the light path (or the top is refused)',
                r and r[0]))

    def unterminated(d):
        p = root0(d)
        s = open(p).read()
        i = s.index('___ico_sequent__TOP__0(Vcnt___024root* vlSelf) {')
        i = s.rfind('\nvoid ', 0, i) if s.rfind('\nvoid ', 0, i) >= 0 else i
        body = s[i:]
        end = body.find('\n}\n', 10)
        open(p, 'w').write(s[:i] + body[:end] + '\n')
    r = craft(work, 'brace', unterminated)
    out.append((r is not None and 'not patched' in r[0] and 'no closing brace' in r[0],
                'crafted: an ico function with no closing brace is refused (not patched)', r and r[0]))
    return out


CASES = {'order': case_order, 'hist': case_hist, 'fall': case_fall, 'two': case_two, 'crafted': case_crafted}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', default='', help='comma-separated cases: ' + ','.join(CASES))
    names = [n for n in ap.parse_args().only.split(',') if n] or list(CASES)
    failures = []
    with tempfile.TemporaryDirectory(prefix='vl_ico_gate_findings_') as work:
        for name in names:
            for ok, message, detail in CASES[name](work):
                print(f"{'PASS' if ok else 'FAIL'}: {message}")
                if not ok:
                    if detail:
                        print(detail)
                    failures.append(message)
    if failures:
        print('SOME TESTS FAILED')
        return 1
    print('ALL TESTS PASSED')
    return 0


if __name__ == '__main__':
    sys.exit(main())
