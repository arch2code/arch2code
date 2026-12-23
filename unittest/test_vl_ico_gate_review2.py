#!/usr/bin/env python3
"""Reproducers for six review findings against the Verilator fast-eval patcher
(common/verilator/vl_ico_gate.py) and the generated HDL wrapper's clock sleep.

Each case FAILS while its defect is present. A case whose scenario the gate refuses
(the design is not patched for fast eval) passes: a refused design is a refutation.

  sleep           finding 1:  a non-clock input change leaves a sleeping clock asleep
  latch           finding 2:  fast eval loses state held in an input-enabled latch
  nested_index    finding 3:  _analyze_stmts drops a write whose subscript holds a subscript
  assert_ctl      finding 4:  the quiescent return ignores Verilated::assertOn(true)
  assert_hoist    finding 9:  the assertCtlGet hoist stores a uint32_t result in a bool
  printtimescale  finding 11: quiescence suppresses $printtimescale
  purity          the quiescence purity check passes a call it does not know, such as
                  VL_PRINTF_MT or a C function from $c

The end-to-end cases verilate a fixture from unittest/fixtures/vl-ico-gate-review2 twice,
patched by the gate (as the wrapper flow builds it) and unpatched, and drive both with one
sc_main. usage: test_vl_ico_gate_review2.py [--only sleep,2,nested_index,...]
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

from _addrctl_helpers import base_dir, test_dir
from _hdl_clock_gen import write_clock_header
from test_vl_ico_gate_fast import GATE_PY, PINS_H, VL_FLAGS, VL_CFLAGS, JOBS, run

sys.path.insert(0, os.path.join(base_dir, 'common', 'verilator'))
import vl_ico_gate as gate  # noqa: E402

FIXTURE = os.path.join(test_dir, 'fixtures', 'vl-ico-gate-review2')


def clean_env(**extra):
    e = {k: v for k, v in os.environ.items() if not k.startswith('A2C_') and k != 'MAKE'}
    e.update(extra)
    return e


def build(work, name, top, gated, extra_flags=()):
    """Verilates FIXTURE/<name>.sv + <name>.cpp. gated=True builds as the wrapper flow does
    (a2c_vl_pins.h, vl_ico_gate.py as verilator --build's make); returns (exe, gate message)."""
    out = os.path.join(work, name + ('_gated' if gated else '_plain'))
    cmd = ['verilator', *VL_FLAGS, '--inline-mult', '0', '--output-split', '0', '--output-split-cfuncs', '0',
           *extra_flags]
    env = {'CCACHE_DISABLE': '1'}
    if gated:
        cmd += ['--compiler-include', PINS_H]
        env.update(MAKE=f'{sys.executable} {GATE_PY} --make', A2C_VL_ICO_VERBOSE='1')
    cmd += ['--build', '--exe', '-j', JOBS, '-CFLAGS', VL_CFLAGS, '--Mdir', out,
            os.path.join(FIXTURE, name + '.sv'), os.path.join(FIXTURE, name + '.cpp'), '-top', top]
    b = run(cmd, work, env=env)
    msg = ''.join(l for l in b.stdout.splitlines(True) if l.startswith('vl_ico_gate:'))
    if b.returncode != 0:
        return None, f'build rc={b.returncode}\n{b.stdout[-2500:]}{b.stderr[-2500:]}'
    return os.path.join(out, 'V' + top), msg


def execute(exe, **env):
    r = subprocess.run([exe], cwd=os.path.dirname(exe), capture_output=True, text=True, timeout=120,
                       env=clean_env(**env))
    return r.stdout + r.stderr


def fast_eval_engaged(msg):
    return 'fast-eval (' in msg and 'quiesce=yes' in msg


def case_sleep(work):
    top = 'twoclk_hdl_sv_wrapper'
    inc = os.path.join(work, 'twoclk_inc')
    os.makedirs(inc, exist_ok=True)
    write_clock_header(os.path.join(inc, 'a2c_gen_clock.h'), 'ClockA', [('clka', 10, 'ns')], socket_stubs=True)
    exe, msg = build(work, 'twoclk', top, True, ['-CFLAGS', '-I' + inc])
    if not exe:
        return [(False, 'sleep: build', msg)]
    if not fast_eval_engaged(msg):
        return [(True, 'sleep: REFUTED, the gate refuses this two-clock design', msg)]
    # clka's clock_step() sleeps once the DUT is quiescent; en then rises on clkb's domain.
    runs = {label: execute(exe, **env) for label, env in (
        ('fast', {}), ('A2C_NO_CLK_SLEEP', {'A2C_NO_CLK_SLEEP': '1'}), ('A2C_VL_NO_FAST_EVAL', {'A2C_VL_NO_FAST_EVAL': '1'}))}
    pat = re.compile(r'clka sleeping before en rises: (\d)\nclka sleeping after en rises: (\d)\n'
                     r'clka rises after en: nominal 20, observed (\d+); q=(\d+)')
    got = {k: pat.search(v) for k, v in runs.items()}
    detail = msg + '\n' + '\n'.join(f'--- {k}\n{v}' for k, v in runs.items())
    if not all(got.values()):
        return [(False, 'sleep: the runs printed no result', detail)]
    slept = got['fast'].group(1) == '1'
    fast, ref = got['fast'].groups()[2:], got['A2C_VL_NO_FAST_EVAL'].groups()[2:]
    return [(slept, 'sleep: precondition, clka sleeps before en rises', detail),
            (fast == ref and ref == ('20', '20'),
             f'sleep: clka runs 20 edges and q counts 20 after en rises, as without fast eval (fast {fast}, reference {ref})',
             detail)]


def case_latch(work):
    top = 'latch_hdl_sv_wrapper'
    exe_g, msg = build(work, 'latch', top, True)
    exe_p, msg_p = build(work, 'latch', top, False)
    if not exe_g or not exe_p:
        return [(False, 'latch: build', msg + msg_p)]
    if not fast_eval_engaged(msg):
        return [(True, 'latch: REFUTED, the gate refuses this latch design', msg)]
    g, p = execute(exe_g), execute(exe_p)
    qg, qp = re.search(r'Q=(\d+)', g), re.search(r'Q=(\d+)', p)
    return [(bool(qg and qp and qg.group(1) == qp.group(1) == '90'),
             f'latch: q holds the latched d = 90 after the edge, gated {qg and qg.group(1)}, unpatched {qp and qp.group(1)}',
             msg + '\n' + g + p)]


def case_assert_ctl(work):
    top = 'assertctl_hdl_sv_wrapper'
    exe_g, msg = build(work, 'assertctl', top, True, ['--assert'])
    exe_p, msg_p = build(work, 'assertctl', top, False, ['--assert'])
    if not exe_g or not exe_p:
        return [(False, 'assert_ctl: build', msg + msg_p)]
    if not fast_eval_engaged(msg):
        return [(True, 'assert_ctl: REFUTED, the gate refuses this assertion design', msg)]
    g, p = execute(exe_g), execute(exe_p)
    ng, np_ = g.count('ASSERT_FAIL'), p.count('ASSERT_FAIL')
    return [(np_ > 0 and ng == np_,
             f'assert_ctl: failures reported after assertOn(true), gated {ng}, unpatched {np_}', msg + '\n' + g)]


def case_printtimescale(work):
    top = 'printts_hdl_sv_wrapper'
    exe_g, msg = build(work, 'printts', top, True)
    exe_p, msg_p = build(work, 'printts', top, False)
    if not exe_g or not exe_p:
        return [(False, 'printtimescale: build', msg + msg_p)]
    out = []
    if fast_eval_engaged(msg):
        g, p = execute(exe_g), execute(exe_p)
        ng, np_ = g.count('Time scale of'), p.count('Time scale of')
        out.append((np_ > 0 and ng == np_,
                    f'printtimescale: one message per rising edge, gated {ng}, unpatched {np_}', msg + '\n' + g))
    else:
        out.append((True, 'printtimescale: REFUTED, the gate refuses this design', msg))
    # The call as Verilator emits it, through the purity check on its own.
    mdir = os.path.join(work, 'printts_plain')
    r0 = os.path.join(mdir, 'Vprintts_hdl_sv_wrapper___024root__0.cpp')
    texts = {r0: open(r0).read()}
    nba = [m for m in re.findall(r'(Vprintts_hdl_sv_wrapper___024root___nba_sequent__TOP__\d+)\(', texts[r0])]
    nba = sorted(set(nba)) or ['Vprintts_hdl_sv_wrapper___024root___eval_nba']
    ok, se_fns, _ = gate._check_quiesce_purity('Vprintts_hdl_sv_wrapper', texts, nba)
    has_call = 'VL_PRINTTIMESCALE(' in texts[r0]
    out.append((has_call and ((not ok) or bool(se_fns)),
                f'printtimescale: _check_quiesce_purity rejects VL_PRINTTIMESCALE or records it as a side effect (ok={ok}, side-effect fns={len(se_fns)})',
                f'nba functions {nba}, call present: {has_call}'))
    return out


def case_purity(work):
    def nba(stmt):
        return ('void Vfoo___024root___nba_sequent__TOP__0(Vfoo___024root* vlSelf) {\n'
                '    Vfoo__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;\n'
                '    auto& vlSelfRef = std::ref(*vlSelf).get();\n'
                '    // Body\n' + stmt + '    vlSelfRef.q = VL_SHIFTL_III(8,8,32, vlSelfRef.d, 1U);\n}\n')
    out = []
    for stmt, want_ok in (('', True), ('    VL_PRINTF_MT("x");\n', False), ('    my_c_func();\n', False)):
        ok, se_fns, _ = gate._check_quiesce_purity('Vfoo', {'a.cpp': nba(stmt)}, ['Vfoo___024root___nba_sequent__TOP__0'])
        out.append(((ok, se_fns) == (want_ok, []),
                    f'purity: {stmt.strip() or "a flop update alone"} gives ok={want_ok} (got ok={ok}, side-effect fns={se_fns})', ''))
    return out


def case_nested_index(work):
    stmts = [
        '    vlSelfRef.tmp[0U] = 0U;\n',
        '    vlSelfRef.tmp[1U] = 0U;\n',
        '    vlSelfRef.tmp[(1U & vlSelfRef.idx[0U])] = vlSelfRef.d;\n',
        '    VL_ASSIGN_SII(1, vlSelfRef.out, vlSelfRef.tmp[0U]);\n',
    ]
    info, safe = gate._analyze_stmts(stmts, set(), 'Vfoo')
    if not safe:
        return [(True, 'nested_index: the analyzer fails closed (safe=False)', '')]
    needed, vars_ = gate._backward_slice(info, keep_se=False)
    # With idx[0] = 0 and d = 1 the output must be 1, so the nested write has to stay in the slice.
    return [(2 in needed and {'idx', 'd'} <= vars_,
             f'nested_index: safe=True, so the slice must keep the nested write (kept statements {sorted(needed)}, needed vars {sorted(vars_)})',
             f'write sets {[sorted(i[3]) for i in info]}')]


def verilator_return_type():
    root = subprocess.run(['verilator', '-V'], capture_output=True, text=True).stdout
    root = re.search(r'VERILATOR_ROOT\s+=\s+(\S+)', root).group(1)
    hdr = open(os.path.join(root, 'include', 'verilated.h')).read()
    return re.search(r'(\w+)\s+assertCtlGet\(VerilatedAssertCtlQuery', hdr).group(1), root


def case_assert_hoist(work):
    rtype, root = verilator_return_type()
    call = 'vlSymsp->_vm_contextp__->assertCtlGet(VerilatedAssertCtlQuery::ASSERT_CTL_KILL, 2, 1)'
    fn = ('void Vfoo___024root___ico(Vfoo___024root* vlSelf) {\n    // Body\n'
          f'    a = {call};\n    b = {call};\n}}\n')
    out, _, nh = gate._transform_root_cpp_micro(fn, 'Vfoo')
    decl = re.search(r'const (\w+) _a2c_actl_0', out)
    src = ('#include <cstdint>\n#include <cstdio>\n'
           'enum class VerilatedAssertCtlQuery : uint8_t { ASSERT_CTL_ON, ASSERT_CTL_KILL };\n'
           f'struct Ctx {{ uint32_t gen = 0; {rtype} assertCtlGet(VerilatedAssertCtlQuery, uint8_t, uint8_t) const {{ return gen; }} }};\n'
           'struct Syms { Ctx* _vm_contextp__; };\nSyms* vlSymsp;\nstruct Vfoo___024root;\nuint32_t a, b;\n'
           + out +
           'int main() { Ctx c; c.gen = 2; Syms s{&c}; vlSymsp = &s; Vfoo___024root___ico(nullptr);\n'
           '    std::printf("a=%u b=%u\\n", a, b); return !(a == 2 && b == 2); }\n')
    cpp = os.path.join(work, 'hoist.cpp')
    open(cpp, 'w').write(src)
    cxx = os.environ.get('CXX', 'clang++')
    c = subprocess.run([cxx, '-std=c++17', cpp, '-o', os.path.join(work, 'hoist')], capture_output=True, text=True)
    r = subprocess.run([os.path.join(work, 'hoist')], capture_output=True, text=True) if c.returncode == 0 else c
    return [(nh == 1 and r.returncode == 0,
             f'assert_hoist: assertCtlGet returns {rtype} (installed verilated.h); the hoist declares {decl and decl.group(1)} and a KILL generation of 2 reads back as '
             + (r.stdout.strip() if c.returncode == 0 else 'a compile error'),
             out + (r.stdout + r.stderr))]


CASES = {'sleep': case_sleep, 'latch': case_latch, 'nested_index': case_nested_index,
         'assert_ctl': case_assert_ctl, 'assert_hoist': case_assert_hoist, 'printtimescale': case_printtimescale,
         'purity': case_purity}
BY_FINDING = {'1': 'sleep', '2': 'latch', '3': 'nested_index', '4': 'assert_ctl', '9': 'assert_hoist', '11': 'printtimescale'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', default='', help='comma-separated cases or finding numbers: ' + ','.join(f'{k}={v}' for k, v in BY_FINDING.items()))
    names = [BY_FINDING.get(n, n) for n in ap.parse_args().only.split(',') if n] or list(CASES)
    failures = []
    with tempfile.TemporaryDirectory(prefix='vl_ico_gate_review2_') as work:
        for name in names:
            for ok, message, detail in CASES[name](work):
                print(f"{'PASS' if ok else 'FAIL'}: {message}")
                if not ok:
                    if detail:
                        print(detail)
                    failures.append(message)
    if failures:
        print(f'SOME TESTS FAILED ({len(failures)})')
        return 1
    print('ALL TESTS PASSED')
    return 0


if __name__ == '__main__':
    sys.exit(main())
