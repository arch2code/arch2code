#!/usr/bin/env python3
"""Positive and negative regression tests for vl_ico_gate.py (V1/V2/V3/V4,
localization, atomicity, safety rejections) and a2c_vl_pins.h (wide-vector
partial-word bounds, write-skip, and custom non-sc_signal sc_signal_in_if)."""

import os
import re
import shutil
import subprocess
import sys
import tempfile

from _addrctl_helpers import base_dir

sys.path.insert(0, os.path.join(base_dir, 'common', 'verilator'))
import vl_ico_gate as gate  # noqa: E402

GATE_PY = os.path.join(base_dir, 'common', 'verilator', 'vl_ico_gate.py')
PINS_H = os.path.join(base_dir, 'common', 'verilator', 'a2c_vl_pins.h')
VL_FLAGS = [
    '-sc', '-sv', '--trace', '--trace-structs', '--trace-params', '--pins-bv', '2',
    '--no-timing', '-Wno-fatal', '-Werror-USERFATAL', '-Werror-USERERROR', '-DVL_DUT', '-MMD',
]
VL_CFLAGS = (
    '-std=c++17 -DSC_CPLUSPLUS=201703L -DSC_INCLUDE_DYNAMIC_PROCESSES -I'
    + os.path.join(base_dir, 'common', 'systemc')
)
JOBS = '4'

FAILURES = []


def check(ok, msg, detail=''):
    print(f"{'PASS' if ok else 'FAIL'}: {msg}")
    if not ok:
        if detail:
            print(detail)
        FAILURES.append(msg)


def run(cmd, cwd, env=None):
    return subprocess.run(
        cmd, cwd=cwd, capture_output=True, text=True, timeout=300,
        env=dict(os.environ, **(env or {})),
    )


def test_v1_v2_micro_transforms():
    # V1 positive: adjacent VL_SFORMAT_NX + VL_WRITEF_NX sunk with unique names
    fn_pos = (
        'void Vfoo___024root___nba(Vfoo___024root* vlSelf) {\n'
        '    // Locals\n'
        '    std::string __Vtemp_1;\n'
        '    // Body\n'
        '    if (x) {\n'
        '        VL_SFORMAT_NX(__Vtemp_1, "a=%0d", 1, 32, y);\n'
        '        VL_WRITEF_NX("%@\\n", 0, -1, &(__Vtemp_1));\n'
        '    }\n'
        '    if (z) {\n'
        '        VL_SFORMAT_NX(__Vtemp_1, "b=%0d", 1, 32, y);\n'
        '        VL_WRITEF_NX("%@\\n", 0, -1, &(__Vtemp_1));\n'
        '    }\n'
        '}\n'
    )
    out, ns, _ = gate._transform_root_cpp_micro(fn_pos, 'Vfoo')
    check(ns == 1 and 'std::string __Vtemp_1;' not in out and '_a2c_s_0' in out and '_a2c_s_1' in out,
          'V1 positive: sinks adjacent VL_SFORMAT_NX+VL_WRITEF_NX with unique temp names', out)

    # V1 negative: non-adjacent / brace-spanning statements must NOT be sunk
    fn_neg = (
        'void Vfoo___024root___nba(Vfoo___024root* vlSelf) {\n'
        '    // Locals\n'
        '    std::string __Vtemp_1;\n'
        '    // Body\n'
        '    if (x) { VL_SFORMAT_NX(__Vtemp_1, "a=%0d", 1, 32, y); }\n'
        '    VL_WRITEF_NX("%@\\n", 0, -1, &(__Vtemp_1));\n'
        '}\n'
    )
    out_n, ns_n, _ = gate._transform_root_cpp_micro(fn_neg, 'Vfoo')
    check(ns_n == 0 and out_n == fn_neg,
          'V1 negative: does not sink std::string across braces/control flow', out_n)

    # V2 positive: pure function hoists repeated assertCtlGet
    v2_pos = (
        'void Vfoo___024root___ico(Vfoo___024root* vlSelf) {\n'
        '    // Body\n'
        '    if (vlSymsp->_vm_contextp__->assertCtlGet(VerilatedAssertCtlQuery::ASSERT_CTL_ON, 2, 1)) { a = 1; }\n'
        '    if (vlSymsp->_vm_contextp__->assertCtlGet(VerilatedAssertCtlQuery::ASSERT_CTL_ON, 2, 1)) { b = 2; }\n'
        '}\n'
    )
    out2, _, nh2 = gate._transform_root_cpp_micro(v2_pos, 'Vfoo')
    check(nh2 == 1 and 'const uint32_t _a2c_actl_0 =' in out2,
          'V2 positive: hoists repeated assertCtlGet in pure function', out2)

    # V2 negative: function with DPI, V* helper call, or Verilator assertCtl()/assertOnSet() mutator must NOT hoist
    for label, extra in (
        ('DPI call', '    Vfoo____Vdpiimwrap_fn(1);\n'),
        ('V* helper call', '    Vfoo___024root___helper(vlSelf);\n'),
        ('assertCtl', '    vlSymsp->_vm_contextp__->assertCtl(4, 2, 1);\n'),
        ('assertOnSet', '    vlSymsp->_vm_contextp__->assertOnSet(2, 1);\n'),
    ):
        v2_neg = (
            'void Vfoo___024root___nba(Vfoo___024root* vlSelf) {\n'
            '    // Body\n'
            '    if (vlSymsp->_vm_contextp__->assertCtlGet(VerilatedAssertCtlQuery::ASSERT_CTL_ON, 2, 1)) { a = 1; }\n'
            + extra
            + '    if (vlSymsp->_vm_contextp__->assertCtlGet(VerilatedAssertCtlQuery::ASSERT_CTL_ON, 2, 1)) { b = 2; }\n'
            '}\n'
        )
        out_k, _, nh_k = gate._transform_root_cpp_micro(v2_neg, 'Vfoo')
        check(nh_k == 0 and out_k == v2_neg,
              f'V2 negative: does not hoist assertCtlGet when {label} is present', out_k)


def test_localization_and_strip_soundness():
    rh = (
        '    CData/*0:0*/ ok_top;\n'
        '    CData/*0:0*/ ok_nested;\n'
        '    CData/*0:0*/ bad_cond_read;\n'
        '    CData/*0:0*/ bad_ext;\n'
    )
    prolog = '    // Locals\n    // Body\n'
    stmts = [
        '    vlSelfRef.ok_top = vlSelfRef.a;\n',
        '    vlSelfRef.out1 = vlSelfRef.ok_top;\n',
        '    if (vlSelfRef.a) {\n        vlSelfRef.ok_nested = 1U;\n        vlSelfRef.out2 = vlSelfRef.ok_nested;\n    }\n',
        '    if (vlSelfRef.a) {\n        vlSelfRef.bad_cond_read = 1U;\n    }\n',
        '    vlSelfRef.out3 = vlSelfRef.bad_cond_read;\n',
        '    vlSelfRef.bad_ext = vlSelfRef.a;\n',
        '    VL_ASSIGN_SII(1, vlSelfRef.uncond_out, vlSelfRef.a);\n',
        '    if (vlSelfRef.a) {\n        VL_ASSIGN_SII(1, vlSelfRef.cond_out, vlSelfRef.a);\n    }\n',
    ]
    info, safe = gate._analyze_stmts(stmts, set(), 'Vfoo')
    check(safe, 'analyze_stmts accepts plain statements')

    nba0_body = (
        '    // Body\n'
        '    VL_ASSIGN_SII(1, vlSelfRef.uncond_out, vlSelfRef.q);\n'
        '    if (vlSelfRef.en) {\n'
        '        VL_ASSIGN_SII(1, vlSelfRef.cond_out, vlSelfRef.q);\n'
        '    }\n'
    )
    overwritten = gate._uncond_top_level_outs(nba0_body)
    check(overwritten == {'uncond_out'},
          'uncond_top_level_outs includes only brace-depth-0 unconditional writes', str(overwritten))

    fn_code, n_loc, n_strip = gate._build_fast_nba_prep(
        'Vfoo', prolog, info, {'bad_ext'}, rh, overwritten
    )
    check('_a2cL_ok_top' in fn_code and '_a2cL_ok_nested' in fn_code,
          'localization accepts top-level and strictly scoped nested write-before-read scalars', fn_code)
    check('_a2cL_bad_cond_read' not in fn_code,
          'localization rejects conditional-write followed by read (H3)', fn_code)
    check('_a2cL_bad_ext' not in fn_code,
          'localization rejects member referenced outside ico0 (H3)', fn_code)
    check(n_strip == 1 and 'vlSelfRef.uncond_out' not in fn_code and 'vlSelfRef.cond_out' in fn_code,
          'dead output stripping removes only top-level unconditionally overwritten output (H3)', fn_code)

    # Mutating VL_* helper (VL_ASSIGNBIT_II) destination tracking vs unrecognized helper fail-closed
    stmts_mut = [
        '    VL_ASSIGNBIT_II(0, vlSelfRef.bit_dst, vlSelfRef.src_a);\n',
        '    VL_ASSIGN_SII(1, vlSelfRef.out_y, vlSelfRef.bit_dst);\n',
    ]
    info_m, safe_m = gate._analyze_stmts(stmts_mut, set(), 'Vfoo')
    idx_m, _ = gate._backward_slice(info_m, keep_se=False)
    check(safe_m and idx_m == {0, 1},
          'VL_ASSIGNBIT_II destination tracked in backward slice (prevents dead-code drop)', str((safe_m, idx_m)))

    # Critical 2 & High 13: wide/string mutating helpers verified against verilated_funcs.h
    for label, stmt, out_stmt in (
        ('VL_DIV_WWW (dst idx 1)', '    VL_DIV_WWW(96, vlSelfRef.tmp_w, vlSelfRef.a_w, vlSelfRef.b_w);\n',
         '    VL_ASSIGN_SWW(96, vlSelfRef.out_w, vlSelfRef.tmp_w);\n'),
        ('VL_SHIFTL_WWI (dst idx 3)', '    VL_SHIFTL_WWI(96, 96, 32, vlSelfRef.tmp_w, vlSelfRef.a_w, vlSelfRef.sh);\n',
         '    VL_ASSIGN_SWW(96, vlSelfRef.out_w, vlSelfRef.tmp_w);\n'),
        ('VL_CONCAT_WWI (dst idx 3)', '    VL_CONCAT_WWI(96, 64, 32, vlSelfRef.tmp_w, vlSelfRef.a_w, vlSelfRef.b_i);\n',
         '    VL_ASSIGN_SWW(96, vlSelfRef.out_w, vlSelfRef.tmp_w);\n'),
        ('VL_REPLICATE_WII (dst idx 1)', '    VL_REPLICATE_WII(96, vlSelfRef.tmp_w, vlSelfRef.a_i, 3U);\n',
         '    VL_ASSIGN_SWW(96, vlSelfRef.out_w, vlSelfRef.tmp_w);\n'),
        ('H13 VL_SFORMAT_NX wide (dst idx 1)', '    VL_SFORMAT_NX(96, vlSelfRef.tmp_w, "v=%0d", 1, 32, vlSelfRef.a_i);\n',
         '    VL_ASSIGN_SWW(96, vlSelfRef.out_w, vlSelfRef.tmp_w);\n'),
        ('H13/L24 VL_SFORMAT_NX string (dst idx 0)', '    VL_SFORMAT_NX(vlSelfRef.tmp_s, "v=%0d", 1, 32, vlSelfRef.a_i);\n',
         '    VL_ASSIGN_SII(32, vlSelfRef.out_i, vlSelfRef.tmp_s.size());\n'),
        ('H13 VL_SCOPED_RAND_RESET_W (dst idx 1)', '    VL_SCOPED_RAND_RESET_W(96, vlSelfRef.tmp_w, __VscopeHash, 1ULL);\n',
         '    VL_ASSIGN_SWW(96, vlSelfRef.out_w, vlSelfRef.tmp_w);\n'),
        ('L24 VL_CVT_UNPACK_TO_Q pure (1-arg return)', '    vlSelfRef.tmp_q = VL_CVT_UNPACK_TO_Q(vlSelfRef.a_u);\n',
         '    VL_ASSIGN_SII(32, vlSelfRef.out_i, vlSelfRef.tmp_q.size());\n'),
        ('L24 VL_EXTEND_WI (dst idx 2)', '    VL_EXTEND_WI(96, 32, vlSelfRef.tmp_w, vlSelfRef.a_i);\n',
         '    VL_ASSIGN_SWW(96, vlSelfRef.out_w, vlSelfRef.tmp_w);\n'),
        ('H13 VL_ZERO_RESET_W (dst idx 1)', '    VL_ZERO_RESET_W(96, vlSelfRef.tmp_w);\n',
         '    VL_ASSIGN_SWW(96, vlSelfRef.out_w, vlSelfRef.tmp_w);\n'),
    ):
        st_pair = [stmt, out_stmt]
        inf_w, ok_w = gate._analyze_stmts(st_pair, set(), 'Vfoo')
        idx_w, _ = gate._backward_slice(inf_w, keep_se=False)
        check(ok_w and idx_w == {0, 1}, f'{label} keeps computation in backward slice', str((ok_w, idx_w)))

    stmts_unk = [
        '    VL_UNKNOWN_CUSTOM_HELPER(vlSelfRef.bit_dst, vlSelfRef.src_a);\n',
        '    VL_ASSIGN_SII(1, vlSelfRef.out_y, vlSelfRef.bit_dst);\n',
    ]
    _, safe_u = gate._analyze_stmts(stmts_unk, set(), 'Vfoo')
    check(not safe_u, 'unrecognized VL_* helper fails closed in _analyze_stmts')


def test_quiesce_purity_rejections():
    texts_time = {
        'r0.cpp': (
            'void Vfoo___024root___nba_sequent__TOP__0(Vfoo___024root* vlSelf) {\n'
            '    // Body\n'
            '    if (VL_TIME_UNITED_Q(1) > 100ULL) vlSelfRef.q = 1U;\n'
            '}\n'
        )
    }
    ok_t, _, _ = gate._check_quiesce_purity('Vfoo', texts_time, ['Vfoo___024root___nba_sequent__TOP__0'])
    check(not ok_t, 'C3 negative: rejects quiescence when VL_TIME is used in control/data flow')

    texts_time_sfmt = {
        'r0.cpp': (
            'void Vfoo___024root___nba_sequent__TOP__0(Vfoo___024root* vlSelf) {\n'
            '    // Body\n'
            '    if (VL_SFORMATF_N_NX("%0t", 0, 64, VL_TIME_UNITED_Q(1)) == "20") vlSelfRef.q = 1U;\n'
            '}\n'
        )
    }
    ok_ts, _, _ = gate._check_quiesce_purity('Vfoo', texts_time_sfmt, ['Vfoo___024root___nba_sequent__TOP__0'])
    check(not ok_ts, 'C3/H21 negative: rejects quiescence when VL_TIME is formatted via VL_SFORMATF_N_NX in NBA predicate')

    texts_rand = {
        'r0.cpp': (
            'void Vfoo___024root___nba_sequent__TOP__0(Vfoo___024root* vlSelf) {\n'
            '    // Body\n'
            '    vlSelfRef.q = VL_RANDOM_I();\n'
            '}\n'
        )
    }
    ok_r, _, _ = gate._check_quiesce_purity('Vfoo', texts_rand, ['Vfoo___024root___nba_sequent__TOP__0'])
    check(not ok_r, 'C3 negative: rejects quiescence when VL_RANDOM is called')

    texts_msg_time = {
        'r0.cpp': (
            'void Vfoo___024root___nba_sequent__TOP__0(Vfoo___024root* vlSelf) {\n'
            '    // Body\n'
            '    if (vlSelfRef.bad) {\n'
            '        VL_WRITEF_NX("[%0t] err\\n", 0, 64, VL_TIME_UNITED_Q(1));\n'
            '    }\n'
            '}\n'
        )
    }
    ok_m, se_m, _ = gate._check_quiesce_purity('Vfoo', texts_msg_time, ['Vfoo___024root___nba_sequent__TOP__0'])
    check(ok_m and len(se_m) == 1,
          'C3 positive: allows quiescence when VL_TIME appears only inside VL_WRITEF_NX and records side effect')

    # VL_FWRITEF_NX statement-head instrumentation succeeds; inline expression side effect rejects quiescence
    texts_fw = {
        'r0.cpp': (
            'void Vfoo___024root___nba_sequent__TOP__0(Vfoo___024root* vlSelf) {\n'
            '    // Body\n'
            '    if (vlSelfRef.bad) {\n'
            '        VL_FWRITEF_NX(vlSelfRef.fd, "log\\n", 0);\n'
            '    }\n'
            '}\n'
        )
    }
    ok_fw, se_fw, _ = gate._check_quiesce_purity('Vfoo', texts_fw, ['Vfoo___024root___nba_sequent__TOP__0'])
    ok_inst, _ = gate._instrument_side_effects(texts_fw, se_fw)
    check(ok_fw and len(se_fw) == 1 and ok_inst,
          'C3: VL_FWRITEF_NX detected as side effect and instrumented cleanly')

    texts_inline_se = {
        'r0.cpp': (
            'void Vfoo___024root___nba_sequent__TOP__0(Vfoo___024root* vlSelf) {\n'
            '    // Body\n'
            '    vlSelfRef.fd = VL_FOPEN_NN("a.txt", "w");\n'
            '}\n'
        )
    }
    ok_in, se_in, _ = gate._check_quiesce_purity('Vfoo', texts_inline_se, ['Vfoo___024root___nba_sequent__TOP__0'])
    ok_in_inst, _ = gate._instrument_side_effects(texts_inline_se, se_in)
    check(ok_in and not ok_in_inst,
          'C3: non-statement-head side effect (VL_FOPEN_NN in RHS) rejects quiescence')

    # C1 compound ico0 side-effect guard: guards only read-only leaf SE calls while preserving state writes
    comp_se = (
        '    if (vlSelfRef.st) {\n'
        '        if (VL_UNLIKELY(vlSelfRef.bad)) {\n'
        '            VL_WRITEF_NX("err %x\\n", 8, vlSelfRef.x);\n'
        '            VL_STOP_MT("foo.sv", 10, "", false);\n'
        '        }\n'
        '        vlSelfRef.next_st = 0U;\n'
        '    }\n'
    )
    g_ok = gate._guard_ico_se_stmt(comp_se)
    check(g_ok is not None
          and '{ if (_a2cInChg) { VL_WRITEF_NX("err %x\\n", 8, vlSelfRef.x); } }' in g_ok
          and '{ if (_a2cInChg) { VL_STOP_MT("foo.sv", 10, "", false); } }' in g_ok
          and '        vlSelfRef.next_st = 0U;\n' in g_ok,
          'C1: _guard_ico_se_stmt guards read-only SE leaves while keeping state writes unguarded', str(g_ok))
    comp_fopen = '    if (vlSelfRef.st) {\n        vlSelfRef.fd = VL_FOPEN_NN("a", "r");\n    }\n'
    check(gate._guard_ico_se_stmt(comp_fopen) is None,
          'C1: _guard_ico_se_stmt fails closed on non-read-only/non-head side effect (VL_FOPEN_NN)')

    # H12 SE-only pruner: drops pure non-SE else branch & dead trailing writes while preserving V1-sunk _a2c_s_0
    prunable_se = (
        '    if (vlSelfRef.st) {\n'
        '        std::string _a2c_s_0;\n'
        '        VL_SFORMAT_NX(_a2c_s_0, "bad=%0d", 1, 32, vlSelfRef.x);\n'
        '        VL_WRITEF_NX("%@\\n", 0, -1, &(_a2c_s_0));\n'
        '        vlSelfRef.next_st = 0U;\n'
        '    } else {\n'
        '        vlSelfRef.next_st = vlSelfRef.heavy_in;\n'
        '    }\n'
    )
    pruned_out = gate._prune_to_se_only(prunable_se, {'_a2c_s_0'}, 'Vfoo')
    check('std::string _a2c_s_0;' in pruned_out and 'VL_SFORMAT_NX(_a2c_s_0' in pruned_out
          and 'VL_WRITEF_NX' in pruned_out and 'heavy_in' not in pruned_out and 'next_st' not in pruned_out,
          'H12: _prune_to_se_only drops dead else/next-state writes while keeping V1-sunk std::string temp', pruned_out)

    # H19: _strip_ico_se_stmt removes pure SE leaves while keeping output/dependency writes
    stripped_h19 = gate._strip_ico_se_stmt(comp_se)
    check(stripped_h19 is not None and 'VL_WRITEF_NX' not in stripped_h19 and 'VL_STOP_MT' not in stripped_h19
          and 'vlSelfRef.next_st = 0U;' in stripped_h19,
          'H19: _strip_ico_se_stmt strips SE leaves from compound statement while preserving state writes', str(stripped_h19))

    # H20: _build_ico_se_fn AND recursive _prune_block_to_se preserve earlier SE writes needed by later SEs
    stmts_h20 = [
        '    if (vlSelfRef.a) {\n        vlSelfRef.shared_tmp = vlSelfRef.x;\n        VL_WRITEF_NX("first\\n", 0);\n    }\n',
        '    if (vlSelfRef.shared_tmp) {\n        VL_WRITEF_NX("second\\n", 0);\n    }\n',
    ]
    info_h20, safe_h20 = gate._analyze_stmts(stmts_h20, set(), 'Vfoo')
    se_fn_h20, se_vars_h20, se_term_h20 = gate._build_ico_se_fn('Vfoo', '    // Locals\n    // Body\n', info_h20, set())
    check(safe_h20 and se_fn_h20 is not None and 'vlSelfRef.shared_tmp = vlSelfRef.x;' in se_fn_h20
          and 'x' in se_vars_h20 and se_term_h20 == 'none',
          'H20: _build_ico_se_fn preserves earlier top-level SE-statement write read by later SE statement', str(se_fn_h20))

    nested_h20 = (
        '    if (vlSelfRef.en) {\n'
        '        vlSelfRef.tmp = 0U;\n'
        '        if (vlSelfRef.a) {\n'
        '            vlSelfRef.tmp = vlSelfRef.x;\n'
        '            VL_WRITEF_NX("first\\n", 0);\n'
        '        }\n'
        '        if (vlSelfRef.tmp) {\n'
        '            VL_WRITEF_NX("second\\n", 0);\n'
        '        }\n'
        '    }\n'
    )
    pruned_nested = gate._prune_to_se_only(nested_h20, set(), 'Vfoo')
    check('vlSelfRef.tmp = 0U;' in pruned_nested and 'vlSelfRef.tmp = vlSelfRef.x;' in pruned_nested
          and '"first\\n"' in pruned_nested and '"second\\n"' in pruned_nested,
          'H20 nested: _prune_block_to_se preserves nested SE write read by sibling SE', pruned_nested)

    # H21: _classify_ico_se_termination & _extract_ico_se_assert_ctls predicate stability
    check(gate._classify_ico_se_termination('    VL_FATAL_MT("f.sv", 1, "", "boom");\n') == 'fatal',
          'H21: VL_FATAL_MT classifies as fatal')
    check(gate._classify_ico_se_termination('    VL_WRITEF_NX("e\\n", 0);\n    VL_STOP_MT("f.sv", 1, "", false);\n') == 'stop_uncond',
          'H21: 4-arg VL_STOP_MT(..., false) classifies as stop_uncond')
    check(gate._classify_ico_se_termination('    VL_WRITEF_NX("e\\n", 0);\n    VL_STOP_MT("f.sv", 1, "");\n') == 'stop_maybe',
          'H21: 3-arg VL_STOP_MT(...) (maybe=true default) classifies as stop_maybe')
    check(gate._classify_ico_se_termination('    VL_WRITEF_NX("e\\n", 0);\n    VL_STOP_MT("f.sv", 1, "", true);\n') == 'stop_maybe',
          'H21: 4-arg VL_STOP_MT(..., true) classifies as stop_maybe')
    check(gate._classify_ico_se_termination('    VL_WRITEF_NX("info\\n", 0);\n') == 'none',
          'H21: standalone VL_WRITEF_NX classifies as none')
    check(gate._classify_ico_se_termination('    VL_FINISH_MT("f.sv", 1, "");\n') == 'none',
          'H21: VL_FINISH_MT classifies as none')
    check(gate._extract_ico_se_assert_ctls(
          'if (vlSymsp->_vm_contextp__->assertCtlGet(VerilatedAssertCtlQuery::ASSERT_CTL_ON, 2, 1)) '
          '{ VL_WRITEF_NX("[%0t] err", 0, 64, VL_TIME_UNITED_Q(1)); VL_STOP_MT("f.sv", 1, ""); }'
          ) == ['contextp()->assertCtlGet(VerilatedAssertCtlQuery::ASSERT_CTL_ON, 2, 1)'],
          'H21: _extract_ico_se_assert_ctls captures 3-arg constant assertCtlGet and ignores VL_TIME inside void VL_WRITEF_NX')
    check(gate._extract_ico_se_assert_ctls(
          'if (VL_TIME_UNITED_Q(1) > 10ULL) { VL_FATAL_MT("f.sv", 1, "", "boom"); }'
          ) is None,
          'H21: _extract_ico_se_assert_ctls returns None when VL_TIME is in predicate (forces wide gating)')
    check(gate._extract_ico_se_assert_ctls(
          'if (VL_SFORMATF_N_NX("%0t", 0, 64, VL_TIME_UNITED_Q(1)) == "20") { VL_FATAL_MT("f.sv", 1, "", "boom"); }'
          ) is None,
          'H21: _extract_ico_se_assert_ctls does NOT strip VL_SFORMATF_N_NX (time-formatted predicate widens gating)')

    # High 5: C stdio file ops (fgetc/ungetc) emitted by Verilator reject quiescence
    for fn_call in ('fgetc(vlSelfRef.fd)', 'ungetc(0x41, vlSelfRef.fd)'):
        texts_stdio = {
            'r0.cpp': (
                'void Vfoo___024root___nba_sequent__TOP__0(Vfoo___024root* vlSelf) {\n'
                '    // Body\n'
                f'    vlSelfRef.ch = {fn_call};\n'
                '}\n'
            )
        }
        ok_io, _, _ = gate._check_quiesce_purity('Vfoo', texts_stdio, ['Vfoo___024root___nba_sequent__TOP__0'])
        check(not ok_io, f'H5 negative: {fn_call} rejects quiescence')

    # Recursive POD type check rejects VlUnpacked<std::string, 2> and accepts nested POD arrays
    check(gate._is_pod_type('VlUnpacked<VlWide<3>, 4>'), 'POD check accepts nested VlUnpacked<VlWide<3>, 4>')
    check(not gate._is_pod_type('VlUnpacked<std::string, 2>'), 'POD check rejects VlUnpacked<std::string, 2>')
    check(not gate._is_pod_type('VlQueue<IData>'), 'POD check rejects VlQueue<IData>')

    # Trigger-domain & postponed-region proofs: positive AND negative (correct arg order: r0, V, clk_var, prev_var)
    eval_act_ok = (
        'void Vfoo___024root___eval_act(Vfoo___024root* vlSelf) {\n'
        '    // Body\n'
        '    { vlSelfRef.__VactTriggered[0U] = (QData)((IData)(((IData)(vlSelfRef.clk) & (~ (IData)(vlSelfRef.__Vtrigprevexpr___TOP__clk__0)))));\n'
        '      vlSelfRef.__Vtrigprevexpr___TOP__clk__0 = vlSelfRef.clk; }\n'
        '    Vfoo___024root___trigger_orInto__act_vec_vec(vlSelfRef.__VnbaTriggered, vlSelfRef.__VactTriggered);\n'
        '    return (0U);\n'
        '}\n'
    )
    eval_post_ok = (
        'void Vfoo___024root___eval_postponed(Vfoo___024root* vlSelf) {\n'
        '    VL_DEBUG_IF(VL_DBG_MSGF("+    Vfoo___024root___eval_postponed\\n"); );\n'
        '    Vfoo__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;\n'
        '    auto& vlSelfRef = std::ref(*vlSelf).get();\n'
        '}\n'
    )
    eval_act_extra = (
        'void Vfoo___024root___eval_act(Vfoo___024root* vlSelf) {\n'
        '    // Body\n'
        '    { vlSelfRef.__VactTriggered[0U] = (QData)((IData)(((IData)(vlSelfRef.clk) & (~ (IData)(vlSelfRef.__Vtrigprevexpr___TOP__clk__0)))));\n'
        '      vlSelfRef.__Vtrigprevexpr___TOP__clk__0 = vlSelfRef.clk; }\n'
        '    vlSelfRef.side_state = 1U;\n'
        '    Vfoo___024root___trigger_orInto__act_vec_vec(vlSelfRef.__VnbaTriggered, vlSelfRef.__VactTriggered);\n'
        '    return (0U);\n'
        '}\n'
    )
    eval_post_bad = (
        'void Vfoo___024root___eval_postponed(Vfoo___024root* vlSelf) {\n'
        '    Vfoo__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;\n'
        '    auto& vlSelfRef = std::ref(*vlSelf).get();\n'
        '    VL_WRITEF_NX("postponed\\n", 0);\n'
        '}\n'
    )
    eval_sample_bad = (
        'void Vfoo___024root___eval_sample(Vfoo___024root* vlSelf) {\n'
        '    Vfoo__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;\n'
        '    auto& vlSelfRef = std::ref(*vlSelf).get();\n'
        '    vlSelfRef.__Vsampled_TOP__rst_n = vlSelfRef.rst_n;\n'
        '}\n'
    )
    check(gate._verify_single_clock_trigger_domain(eval_act_ok + eval_post_ok, 'Vfoo', 'clk', '__Vtrigprevexpr___TOP__clk__0'),
          'trigger-domain proof positive: clean single-clock _eval_act + empty _eval_postponed accepted')
    check(not gate._verify_single_clock_trigger_domain(eval_act_extra + eval_post_ok, 'Vfoo', 'clk', '__Vtrigprevexpr___TOP__clk__0'),
          'trigger-domain proof negative: extra statement in _eval_act rejected')
    check(not gate._verify_single_clock_trigger_domain(eval_act_ok + eval_post_bad, 'Vfoo', 'clk', '__Vtrigprevexpr___TOP__clk__0'),
          'H6 negative: standalone VL_WRITEF_NX in _eval_postponed rejected')
    check(not gate._verify_single_clock_trigger_domain(eval_act_ok + eval_post_ok + eval_sample_bad, 'Vfoo', 'clk', '__Vtrigprevexpr___TOP__clk__0'),
          'SVA negative: non-empty _eval_sample rejected')


def test_verilated_rejections_atomicity_and_runtime():
    with tempfile.TemporaryDirectory(prefix='vl_ico_gate_fast_') as work:
        # 1. Async reset designs:
        # 1a) pure async reset (clocks=clk,rst_n) rejects fast-eval due to multiple clocks
        # 1b) async reset ALSO used in comb logic (clocks=clk only) rejects fast-eval in _verify_single_clock_trigger_domain (C2!)
        async_sv = (
            'module inner(input clk, input rst_n, input bit d, output bit q, output bit rst_comb);\n'
            '    always_ff @(posedge clk or negedge rst_n) if (!rst_n) q <= 0; else q <= d;\n'
            '    assign rst_comb = rst_n & d;\n'
            'endmodule\n'
            'module async_hdl_sv_wrapper(input clk, input rst_n, input bit d, output bit q, output bit rst_comb);\n'
            '    inner u(.clk(clk), .rst_n(rst_n), .d(d), .q(q), .rst_comb(rst_comb));\n'
            'endmodule\n'
        )
        open(os.path.join(work, 'async.sv'), 'w').write(async_sv)
        mdir_a = os.path.join(work, 'obj_async')
        v = run(['verilator', *VL_FLAGS, '--Mdir', mdir_a, 'async.sv', '-top', 'async_hdl_sv_wrapper'], work)
        check(v.returncode == 0, 'verilate async reset design', v.stderr)
        g = run([sys.executable, GATE_PY, mdir_a, 'async_hdl_sv_wrapper'], work, env={'A2C_VL_ICO_VERBOSE': '1'})
        check(g.returncode == 0 and 'no fast-eval (extra trigger/async-reset/active/sample region)' in g.stdout,
              'C2 negative: async reset top rejects V3/V4 fast-eval while keeping fall skip', g.stdout)

        # 2. Synchronous design with non-trivial combinational cone (forces Verilator to emit out-of-line
        # _ico_sequent__TOP__0 and _nba_sequent__TOP__1 so V3 fast-eval + quiescence both engage!)
        sync_sv = (
            'module inner(\n'
            '    input clk, input rst_n, input bit en, input bit [7:0] din,\n'
            '    output bit [7:0] q, output bit [7:0] comb_out\n'
            ');\n'
            '    bit [7:0] pipe [0:15];\n'
            '    always_ff @(posedge clk) begin\n'
            '        if (!rst_n) begin\n'
            '            q <= 8\'h0;\n'
            '            for (int i = 0; i < 16; i++) pipe[i] <= 8\'h0;\n'
            '        end else if (en) begin\n'
            '            q <= q + din;\n'
            '            pipe[0] <= din;\n'
            '            for (int i = 1; i < 16; i++) pipe[i] <= pipe[i-1] ^ q;\n'
            '        end\n'
            '    end\n'
            '    bit [7:0] acc;\n'
            '    always_comb begin\n'
            '        acc = din;\n'
            '        for (int i = 0; i < 16; i++) acc = ((acc << 1) ^ {7\'b0, acc[7]}) + (pipe[i] ^ din);\n'
            '        comb_out = (acc ^ acc) ^ (q ^ din);\n'
            '    end\n'
            'endmodule\n'
            'module sync_hdl_sv_wrapper(\n'
            '    input clk, input rst_n, input bit en, input bit [7:0] din,\n'
            '    output bit [7:0] q, output bit [7:0] comb_out\n'
            ');\n'
            '    inner u(.clk(clk), .rst_n(rst_n), .en(en), .din(din), .q(q), .comb_out(comb_out));\n'
            'endmodule\n'
        )
        open(os.path.join(work, 'sync.sv'), 'w').write(sync_sv)
        mdir_s = os.path.join(work, 'obj_sync_cov')
        v = run(['verilator', *VL_FLAGS, '--coverage-line', '--Mdir', mdir_s, 'sync.sv', '-top', 'sync_hdl_sv_wrapper'], work)
        check(v.returncode == 0, 'verilate sync design with --coverage-line', v.stderr)
        g = run([sys.executable, GATE_PY, mdir_s, 'sync_hdl_sv_wrapper'], work, env={'A2C_VL_ICO_VERBOSE': '1'})
        check(g.returncode == 0 and 'no fast-eval (VM_COVERAGE != 0)' in g.stdout,
              'C3 negative: VM_COVERAGE != 0 rejects fast-eval/quiescence', g.stdout)

        # 3. Atomic staging check (H4): corrupt SC_CTOR anchor -> ZERO files modified on disk
        mdir_atom = os.path.join(work, 'obj_atomic')
        v = run(['verilator', *VL_FLAGS, '--Mdir', mdir_atom, 'sync.sv', '-top', 'sync_hdl_sv_wrapper'], work)
        check(v.returncode == 0, 'verilate sync design for atomicity test', v.stderr)
        vh = os.path.join(mdir_atom, 'Vsync_hdl_sv_wrapper.h')
        vh_orig = open(vh).read()
        check('SC_CTOR(Vsync_hdl_sv_wrapper);' in vh_orig, 'SC_CTOR anchor present before corruption')
        open(vh, 'w').write(vh_orig.replace('SC_CTOR(Vsync_hdl_sv_wrapper);', '// removed ctor'))
        before = {fn: open(os.path.join(mdir_atom, fn), 'rb').read() for fn in os.listdir(mdir_atom) if os.path.isfile(os.path.join(mdir_atom, fn))}
        g = run([sys.executable, GATE_PY, mdir_atom, 'sync_hdl_sv_wrapper'], work, env={'A2C_VL_ICO_VERBOSE': '1'})
        after = {fn: open(os.path.join(mdir_atom, fn), 'rb').read() for fn in os.listdir(mdir_atom) if os.path.isfile(os.path.join(mdir_atom, fn))}
        check(g.returncode == 0 and 'not patched: no SC_CTOR in header' in g.stdout and before == after,
              'H4 atomicity: missing SC_CTOR anchor fails cleanly and leaves every file in Mdir byte-identical', g.stdout)

        # 4. End-to-end runtime test across fast-eval+quiesce, NO_QUIESCE, NO_FAST_EVAL, FALL_EVAL
        sync_main = r'''
#include <systemc.h>
#include <cstdio>
#include "Vsync_hdl_sv_wrapper.h"
SC_MODULE(tb) {
    sc_signal<bool> clk{"clk"}, rst_n{"rst_n", false}, en{"en", false};
    sc_signal<sc_bv<8>> din{"din"}, q{"q"}, comb_out{"comb_out"};
    Vsync_hdl_sv_wrapper *dut;
    int bad = 0;
    bool saw_quiescent = false;
    void tick() { while (true) { wait(5, SC_NS); clk.write(!clk.read()); } }
    void stim() {
        wait(12, SC_NS);
        rst_n.write(true);
        // Active accumulation phase
        uint8_t exp_q = 0;
        for (int i = 1; i <= 5; ++i) {
            en.write(true);
            din.write(sc_bv<8>(i * 3));
            wait(1, SC_NS); // mid-cycle comb check
            if (comb_out.read().to_uint() != (unsigned)(exp_q ^ (i * 3))) {
                ++bad; std::printf("MID COMB MISMATCH i=%d got=%u exp=%u\n", i, comb_out.read().to_uint(), (unsigned)(exp_q ^ (i * 3)));
            }
            wait(clk.posedge_event());
            exp_q = (uint8_t)(exp_q + i * 3);
            wait(1, SC_NS);
            if (q.read().to_uint() != exp_q) {
                ++bad; std::printf("Q MISMATCH i=%d got=%u exp=%u\n", i, q.read().to_uint(), (unsigned)exp_q);
            }
        }
        // Idle phase: allow quiescence to engage
        en.write(false);
        for (int i = 0; i < 6; ++i) {
            wait(clk.posedge_event());
            wait(1, SC_NS);
            if (dut->a2cQuiescent && !dut->a2cNbaCombDirty) saw_quiescent = true;
            if (q.read().to_uint() != exp_q) ++bad;
        }
        // Wake from quiescence: mid-cycle comb update AND next rising edge accumulation
        din.write(sc_bv<8>(0x5a));
        wait(1, SC_NS);
        if (comb_out.read().to_uint() != (unsigned)(exp_q ^ 0x5a)) {
            ++bad; std::printf("WAKE COMB MISMATCH got=%u exp=%u\n", comb_out.read().to_uint(), (unsigned)(exp_q ^ 0x5a));
        }
        en.write(true);
        wait(clk.posedge_event());
        exp_q = (uint8_t)(exp_q + 0x5a);
        wait(1, SC_NS);
        if (q.read().to_uint() != exp_q) {
            ++bad; std::printf("WAKE Q MISMATCH got=%u exp=%u\n", q.read().to_uint(), (unsigned)exp_q);
        }
        std::printf("QUIESCENT=%d BAD=%d\n", saw_quiescent ? 1 : 0, bad);
        sc_stop();
    }
    SC_CTOR(tb) {
        dut = new Vsync_hdl_sv_wrapper("dut");
        dut->clk(clk); dut->rst_n(rst_n); dut->en(en);
        dut->din(din); dut->q(q); dut->comb_out(comb_out);
        SC_THREAD(tick); SC_THREAD(stim);
    }
};
int sc_main(int, char **) { tb t("t"); sc_start(); return t.bad ? 1 : 0; }
'''
        open(os.path.join(work, 'sync_main.cpp'), 'w').write(sync_main)
        mdir_run = os.path.join(work, 'run_sync')
        b = run(
            ['verilator', *VL_FLAGS, '--inline-mult', '0', '--output-split', '0', '--output-split-cfuncs', '0',
             '--compiler-include', PINS_H, '--build', '--exe', '-j', JOBS,
             '-CFLAGS', VL_CFLAGS, '--Mdir', mdir_run, 'sync.sv', 'sync_main.cpp',
             '-top', 'sync_hdl_sv_wrapper'],
            work,
            env={'MAKE': f'{sys.executable} {GATE_PY} --make', 'A2C_VL_ICO_VERBOSE': '1', 'CCACHE_DISABLE': '1'},
        )
        check(b.returncode == 0 and 'fast-eval (ico_out=' in b.stdout and 'no fast-eval' not in b.stdout and 'quiesce=yes' in b.stdout,
              'V3/V4 end-to-end build enables fast-eval + quiescence with a2c_vl_pins.h', b.stdout[-2000:] + b.stderr[-2000:])
        # Verify Critical 1 / Medium 15 ordering inside eval_step() body (never matching forward decl)
        if b.returncode == 0:
            vcpp = open(os.path.join(mdir_run, 'Vsync_hdl_sv_wrapper.cpp')).read()
            efn = gate._extract_fn(vcpp, 'Vsync_hdl_sv_wrapper::eval_step')
            ebody = efn[3] if efn else ''
            if '___a2c_nba_out(' in ebody:
                pos_out = ebody.find('___a2c_nba_out(')
                pos_unch = ebody.find('a2cStateUnchanged()')
                check(0 <= pos_out < pos_unch,
                      'C1/M15 ordering: _a2c_nba_out runs BEFORE a2cStateUnchanged() inside eval_step()',
                      f'pos_out={pos_out} pos_unch={pos_unch}')
        if b.returncode == 0:
            exe = os.path.join(mdir_run, 'Vsync_hdl_sv_wrapper')
            for label, env_ov, want_q in (
                ('default (fast+quiesce)', {}, 'QUIESCENT=1'),
                ('A2C_VL_NO_QUIESCE=1', {'A2C_VL_NO_QUIESCE': '1'}, 'QUIESCENT=0'),
                ('A2C_VL_NO_FAST_EVAL=1', {'A2C_VL_NO_FAST_EVAL': '1'}, 'QUIESCENT=0'),
                ('A2C_VL_FALL_EVAL=1', {'A2C_VL_FALL_EVAL': '1'}, 'QUIESCENT=0'),
            ):
                e = {k: v for k, v in os.environ.items() if not k.startswith('A2C_VL_')}
                e.update(env_ov)
                r = subprocess.run([exe], cwd=mdir_run, capture_output=True, text=True, timeout=60, env=e)
                check(r.returncode == 0 and 'BAD=0' in r.stdout and want_q in r.stdout,
                      f'V3/V4 runtime ({label}): cycle-accurate outputs & {want_q}', r.stdout + r.stderr)

        # 5. Critical 1 / Medium 15 end-to-end test: force Verilator to emit out-of-line
        #    _nba_sequent__TOP__1 (via an SV interface with flop) so _a2c_nba_out is
        #    UNCONDITIONALLY emitted and executes BEFORE a2cStateUnchanged() even when flops do NOT change!
        nba1_se_sv = (
            'interface q_if(input logic clk);\n'
            '    logic [7:0] d;\n'
            '    logic [7:0] q;\n'
            '    always_ff @(posedge clk) q <= d;\n'
            'endinterface\n'
            'module inner(\n'
            '    input clk, input rst_n, input bit en, input bit [7:0] din,\n'
            '    output bit [7:0] q, output bit [7:0] comb_out\n'
            ');\n'
            '    q_if qif(.clk(clk));\n'
            '    bit [7:0] pipe [0:15];\n'
            '    assign qif.d = !rst_n ? 8\'h0 : (en ? din : qif.q);\n'
            '    always_ff @(posedge clk) begin\n'
            '        if (!rst_n) begin\n'
            '            for (int i = 0; i < 16; i++) pipe[i] <= 8\'h0;\n'
            '        end else if (en) begin\n'
            '            pipe[0] <= din;\n'
            '            for (int i = 1; i < 16; i++) pipe[i] <= pipe[i-1] ^ qif.q;\n'
            '        end\n'
            '    end\n'
            '    assign q = qif.q;\n'
            '    bit [7:0] acc;\n'
            '    always_comb begin\n'
            '        acc = din ^ qif.q;\n'
            '        for (int i = 0; i < 16; i++) acc = ((acc << 1) ^ {7\'b0, acc[7]}) + (pipe[i] ^ din ^ qif.q);\n'
            '        comb_out = (acc ^ acc) ^ (qif.q ^ din);\n'
            '        if (rst_n && !en && qif.q == 8\'h42) $display("NBA1_SE_HIT");\n'
            '    end\n'
            'endmodule\n'
            'module nba1se_hdl_sv_wrapper(\n'
            '    input clk, input rst_n, input bit en, input bit [7:0] din,\n'
            '    output bit [7:0] q, output bit [7:0] comb_out\n'
            ');\n'
            '    inner u(.clk(clk), .rst_n(rst_n), .en(en), .din(din), .q(q), .comb_out(comb_out));\n'
            'endmodule\n'
        )
        nba1_se_main = r'''
#include <systemc.h>
#include "Vnba1se_hdl_sv_wrapper.h"
SC_MODULE(tb) {
    sc_signal<bool> clk{"clk"}, rst_n{"rst_n", false}, en{"en", false};
    sc_signal<sc_bv<8>> din{"din"}, q{"q"}, comb_out{"comb_out"};
    Vnba1se_hdl_sv_wrapper *dut;
    void tick() { while (true) { wait(5, SC_NS); clk.write(!clk.read()); } }
    void stim() {
        wait(12, SC_NS);
        rst_n.write(true);
        en.write(true);
        din.write(sc_bv<8>(0x42));
        wait(clk.posedge_event());
        wait(1, SC_NS);
        // Disable en so flops DO NOT change on the next 3 rising edges:
        // nba1 $display("NBA1_SE_HIT") MUST still fire on EVERY edge and prevent quiescence!
        en.write(false);
        for (int i = 0; i < 3; ++i) wait(clk.posedge_event());
        wait(1, SC_NS);
        sc_stop();
    }
    SC_CTOR(tb) {
        dut = new Vnba1se_hdl_sv_wrapper("dut");
        dut->clk(clk); dut->rst_n(rst_n); dut->en(en);
        dut->din(din); dut->q(q); dut->comb_out(comb_out);
        SC_THREAD(tick); SC_THREAD(stim);
    }
};
int sc_main(int, char **) { tb t("t"); sc_start(); return 0; }
'''
        open(os.path.join(work, 'nba1se.sv'), 'w').write(nba1_se_sv)
        open(os.path.join(work, 'nba1se_main.cpp'), 'w').write(nba1_se_main)
        mdir_se = os.path.join(work, 'run_nba1se')
        b_se = run(
            ['verilator', *VL_FLAGS, '--inline-mult', '0', '--output-split', '0', '--output-split-cfuncs', '0',
             '--compiler-include', PINS_H, '--build', '--exe', '-j', JOBS,
             '-CFLAGS', VL_CFLAGS, '--Mdir', mdir_se, 'nba1se.sv', 'nba1se_main.cpp',
             '-top', 'nba1se_hdl_sv_wrapper'],
            work,
            env={'MAKE': f'{sys.executable} {GATE_PY} --make', 'A2C_VL_ICO_VERBOSE': '1', 'CCACHE_DISABLE': '1'},
        )
        check(b_se.returncode == 0 and 'fast-eval (ico_out=' in b_se.stdout and 'no fast-eval' not in b_se.stdout and 'quiesce=yes' in b_se.stdout,
              'C1 nba1 side-effect build enables V3 fast-eval + quiescence', b_se.stdout[-1500:] + b_se.stderr[-1500:])
        if b_se.returncode == 0:
            vse_cpp = open(os.path.join(mdir_se, 'Vnba1se_hdl_sv_wrapper.cpp')).read()
            efn_se = gate._extract_fn(vse_cpp, 'Vnba1se_hdl_sv_wrapper::eval_step')
            ebody_se = efn_se[3] if efn_se else ''
            pos_out = ebody_se.find('___a2c_nba_out(')
            pos_unch = ebody_se.find('a2cStateUnchanged()')
            check(0 <= pos_out < pos_unch,
                  'C1/M15 ordering: Vnba1se_hdl_sv_wrapper unconditionally emits _a2c_nba_out BEFORE a2cStateUnchanged() inside eval_step()',
                  f'pos_out={pos_out} pos_unch={pos_unch}')
        if b_se.returncode == 0:
            exe_se = os.path.join(mdir_se, 'Vnba1se_hdl_sv_wrapper')
            e_def = {k: v for k, v in os.environ.items() if not k.startswith('A2C_VL_')}
            e_ref = dict(e_def, A2C_VL_NO_FAST_EVAL='1')
            r_def = subprocess.run([exe_se], cwd=mdir_se, capture_output=True, text=True, timeout=60, env=e_def)
            r_ref = subprocess.run([exe_se], cwd=mdir_se, capture_output=True, text=True, timeout=60, env=e_ref)
            n_def = r_def.stdout.count('NBA1_SE_HIT')
            n_ref = r_ref.stdout.count('NBA1_SE_HIT')
            check(r_def.returncode == 0 and r_ref.returncode == 0 and n_def >= 3 and n_def == n_ref,
                  f'C1 runtime: nba1 side effect fires on every flop-unchanged edge (fast={n_def}, ref={n_ref})',
                  f'fast:\n{r_def.stdout}\nref:\n{r_ref.stdout}')

        # 6. High 12 / High 19 end-to-end test: ico0 combinational side effect inside a compound
        #    if-block that ALSO writes comb_out (exercises H19 stripping from _a2c_ico_out so it
        #    never double-executes!) across transient mid-cycle pulse, sustained level across clkRise,
        #    and clkRise-simultaneous input change — must match stock Verilator line-for-line.
        ico_se_sv = (
            'module inner(\n'
            '    input clk, input rst_n, input bit en, input bit err, input bit [7:0] din,\n'
            '    output bit [7:0] q, output bit [7:0] comb_out\n'
            ');\n'
            '    bit [7:0] pipe [0:15];\n'
            '    always_ff @(posedge clk) begin\n'
            '        if (!rst_n) begin\n'
            '            q <= 8\'h0;\n'
            '            for (int i = 0; i < 16; i++) pipe[i] <= 8\'h0;\n'
            '        end else if (en) begin\n'
            '            q <= q + din;\n'
            '            pipe[0] <= din;\n'
            '            for (int i = 1; i < 16; i++) pipe[i] <= pipe[i-1] ^ q;\n'
            '        end\n'
            '    end\n'
            '    bit [7:0] acc;\n'
            '    always_comb begin\n'
            '        acc = din;\n'
            '        for (int i = 0; i < 16; i++) acc = ((acc << 1) ^ {7\'b0, acc[7]}) + (pipe[i] ^ din);\n'
            '        comb_out = (acc ^ acc) ^ (q ^ din);\n'
            '        if (err && din == 8\'h5a) begin\n'
            '            comb_out = comb_out ^ 8\'hff;\n'
            '            $display("ICO_SE t=%0t din=%0h", $time, din);\n'
            '        end\n'
            '    end\n'
            'endmodule\n'
            'module icose_hdl_sv_wrapper(\n'
            '    input clk, input rst_n, input bit en, input bit err, input bit [7:0] din,\n'
            '    output bit [7:0] q, output bit [7:0] comb_out\n'
            ');\n'
            '    inner u(.clk(clk), .rst_n(rst_n), .en(en), .err(err), .din(din), .q(q), .comb_out(comb_out));\n'
            'endmodule\n'
        )
        ico_se_main = r'''
#include <systemc.h>
#include "Vicose_hdl_sv_wrapper.h"
SC_MODULE(tb) {
    sc_signal<bool> clk{"clk"}, rst_n{"rst_n", false}, en{"en", false}, err{"err", false};
    sc_signal<sc_bv<8>> din{"din"}, q{"q"}, comb_out{"comb_out"};
    Vicose_hdl_sv_wrapper *dut;
    void tick() { while (true) { wait(5, SC_NS); clk.write(!clk.read()); } }
    void stim() {
        wait(12, SC_NS);
        rst_n.write(true);
        // Case A: transient mid-cycle pulse (17ns -> 19ns, before clkRise at 25ns)
        wait(5, SC_NS); // t = 17 ns
        din.write(sc_bv<8>(0x5a));
        err.write(true);
        wait(2, SC_NS); // t = 19 ns (deassert BEFORE next clkRise at 25 ns!)
        err.write(false);
        wait(clk.posedge_event()); // t = 25 ns
        // Case B: sustained level across 2 rising edges (27 ns, held past 35 ns and 45 ns)
        wait(2, SC_NS); // t = 27 ns
        err.write(true);
        wait(clk.posedge_event()); // t = 35 ns (no input change at 35 ns -> must NOT double-fire!)
        wait(clk.posedge_event()); // t = 45 ns
        wait(2, SC_NS); // t = 47 ns
        err.write(false);
        // Case C: input changes in the exact same delta as clkRise (t = 55 ns)
        wait(8, SC_NS); // t = 55 ns (same timestep/delta as tick's rising edge)
        err.write(true);
        wait(2, SC_NS);
        err.write(false);
        wait(10, SC_NS);
        sc_stop();
    }
    SC_CTOR(tb) {
        dut = new Vicose_hdl_sv_wrapper("dut");
        dut->clk(clk); dut->rst_n(rst_n); dut->en(en); dut->err(err);
        dut->din(din); dut->q(q); dut->comb_out(comb_out);
        SC_THREAD(tick); SC_THREAD(stim);
    }
};
int sc_main(int, char **) { tb t("t"); sc_start(); return 0; }
'''
        open(os.path.join(work, 'icose.sv'), 'w').write(ico_se_sv)
        open(os.path.join(work, 'icose_main.cpp'), 'w').write(ico_se_main)
        mdir_ico = os.path.join(work, 'run_icose')
        b_ico = run(
            ['verilator', *VL_FLAGS, '--inline-mult', '0', '--output-split', '0', '--output-split-cfuncs', '0',
             '--compiler-include', PINS_H, '--build', '--exe', '-j', JOBS,
             '-CFLAGS', VL_CFLAGS, '--Mdir', mdir_ico, 'icose.sv', 'icose_main.cpp',
             '-top', 'icose_hdl_sv_wrapper'],
            work,
            env={'MAKE': f'{sys.executable} {GATE_PY} --make', 'A2C_VL_ICO_VERBOSE': '1', 'CCACHE_DISABLE': '1'},
        )
        check(b_ico.returncode == 0 and 'fast-eval (ico_out=' in b_ico.stdout and 'no fast-eval' not in b_ico.stdout,
              'H12/M22 ico0 side-effect build enables V3 fast-eval', b_ico.stdout[-1500:] + b_ico.stderr[-1500:])
        if b_ico.returncode == 0:
            vico_cpp = open(os.path.join(mdir_ico, 'Vicose_hdl_sv_wrapper.cpp')).read()
            efn_ico = gate._extract_fn(vico_cpp, 'Vicose_hdl_sv_wrapper::eval_step')
            ebody_ico = efn_ico[3] if efn_ico else ''
            check('___a2c_ico_se(' in ebody_ico,
                  'M22: Vicose_hdl_sv_wrapper::eval_step calls ___a2c_ico_se()')
            r0_ico = open(os.path.join(mdir_ico, 'Vicose_hdl_sv_wrapper___024root__0.cpp')).read()
            ico_out_ext = gate._extract_fn(r0_ico, 'Vicose_hdl_sv_wrapper___024root___a2c_ico_out')
            check(ico_out_ext is not None and 'VL_WRITEF_NX' not in ico_out_ext[3],
                  'H19: ___a2c_ico_out strips VL_WRITEF_NX from compound output+SE block (no double execution)')
            exe_ico = os.path.join(mdir_ico, 'Vicose_hdl_sv_wrapper')
            e_def = {k: v for k, v in os.environ.items() if not k.startswith('A2C_VL_')}
            e_ref = dict(e_def, A2C_VL_NO_FAST_EVAL='1')
            r_def = subprocess.run([exe_ico], cwd=mdir_ico, capture_output=True, text=True, timeout=60, env=e_def)
            r_ref = subprocess.run([exe_ico], cwd=mdir_ico, capture_output=True, text=True, timeout=60, env=e_ref)
            lines_def = [ln for ln in r_def.stdout.splitlines() if 'ICO_SE' in ln]
            lines_ref = [ln for ln in r_ref.stdout.splitlines() if 'ICO_SE' in ln]
            check(r_def.returncode == 0 and r_ref.returncode == 0 and len(lines_def) >= 3 and lines_def == lines_ref,
                  f'H12/H19/M22 runtime: ico0 compound output+SE matches stock Verilator exactly ({lines_def})',
                  f'fast={lines_def}\nref={lines_ref}')

        # 6b. High 21 runtime test: 3-arg VL_STOP_MT (SV assert -> stop_maybe) with errorLimit(5):
        #     changing an UNRELATED input while assertion holds MUST still re-fire just like stock Verilator!
        h21_sv = (
            'module inner(\n'
            '    input clk, input rst_n, input bit en, input bit err, input bit unrelated, input bit [7:0] din,\n'
            '    output bit [7:0] q, output bit [7:0] comb_out\n'
            ');\n'
            '    bit [7:0] pipe [0:15];\n'
            '    always_ff @(posedge clk) begin\n'
            '        if (!rst_n) begin\n'
            '            q <= 8\'h0;\n'
            '            for (int i = 0; i < 16; i++) pipe[i] <= 8\'h0;\n'
            '        end else if (en) begin\n'
            '            q <= q + din;\n'
            '            pipe[0] <= din;\n'
            '            for (int i = 1; i < 16; i++) pipe[i] <= pipe[i-1] ^ q;\n'
            '        end\n'
            '    end\n'
            '    bit [7:0] acc;\n'
            '    always_comb begin\n'
            '        acc = din;\n'
            '        for (int i = 0; i < 16; i++) acc = ((acc << 1) ^ {7\'b0, acc[7]}) + (pipe[i] ^ din);\n'
            '        comb_out = (acc ^ acc) ^ (q ^ din ^ {7\'b0, unrelated});\n'
            '        assert (!err);\n'
            '    end\n'
            'endmodule\n'
            'module h21_hdl_sv_wrapper(\n'
            '    input clk, input rst_n, input bit en, input bit err, input bit unrelated, input bit [7:0] din,\n'
            '    output bit [7:0] q, output bit [7:0] comb_out\n'
            ');\n'
            '    inner u(.clk(clk), .rst_n(rst_n), .en(en), .err(err), .unrelated(unrelated), .din(din), .q(q), .comb_out(comb_out));\n'
            'endmodule\n'
        )
        h21_main = r'''
#include <systemc.h>
#include <cstdio>
#include <cstring>
#include "verilated.h"
#include "Vh21_hdl_sv_wrapper.h"
SC_MODULE(tb) {
    sc_signal<bool> clk{"clk"}, rst_n{"rst_n", false}, en{"en", false}, err{"err", false}, unrelated{"unrelated", false};
    sc_signal<sc_bv<8>> din{"din"}, q{"q"}, comb_out{"comb_out"};
    Vh21_hdl_sv_wrapper *dut;
    bool toggle_mode = false;
    void tick() { while (true) { wait(5, SC_NS); clk.write(!clk.read()); } }
    void stim() {
        wait(12, SC_NS);
        rst_n.write(true);
        wait(5, SC_NS);
        if (toggle_mode) {
            // H21 assertOn(false -> true) scenario with fatalOnError=true, errorLimit=1:
            // Also cross a clock-only rising edge (t=25 ns) after re-enabling assertions to prove
            // fast-eval matches A2C_VL_NO_FAST_EVAL=1 on clock-only edges AND still fires on the
            // subsequent unrelated input toggle (t=27 ns)!
            Verilated::assertOn(false);
            err.write(true);         // t=17 ns: suppressed while assertOn==false
            wait(2, SC_NS);          // t=19 ns
            std::printf("SURVIVED_DISABLED t=%s\n", sc_time_stamp().to_string().c_str());
            std::fflush(stdout);
            Verilated::assertOn(true);
            wait(clk.posedge_event()); // t=25 ns: clock-only edge (no input change) -> must survive like ref
            wait(2, SC_NS);          // t=27 ns
            std::printf("SURVIVED_CLK_ONLY t=%s\n", sc_time_stamp().to_string().c_str());
            std::fflush(stdout);
            unrelated.write(true);   // t=27 ns: unrelated input change MUST trigger now-enabled assertion!
            wait(2, SC_NS);
            std::printf("MISSED_ASSERT\n");
            sc_stop();
            return;
        }
        err.write(true);         // 1st assertion failure
        wait(2, SC_NS);
        unrelated.write(true);   // unrelated input toggles while err stays high -> 2nd failure!
        wait(2, SC_NS);
        unrelated.write(false);  // unrelated input toggles again -> 3rd failure!
        wait(2, SC_NS);
        err.write(false);
        wait(10, SC_NS);
        std::printf("ERR_COUNT=%d\n", Verilated::threadContextp()->errorCount());
        sc_stop();
    }
    SC_CTOR(tb) {
        dut = new Vh21_hdl_sv_wrapper("dut");
        dut->clk(clk); dut->rst_n(rst_n); dut->en(en); dut->err(err); dut->unrelated(unrelated);
        dut->din(din); dut->q(q); dut->comb_out(comb_out);
        SC_THREAD(tick); SC_THREAD(stim);
    }
};
int sc_main(int argc, char **argv) {
    bool toggle_mode = (argc > 1 && std::strcmp(argv[1], "assert_toggle") == 0);
    if (!toggle_mode) {
        Verilated::errorLimit(10);
        Verilated::fatalOnError(false);
    }
    tb t("t");
    t.toggle_mode = toggle_mode;
    sc_start();
    return 0;
}
'''
        open(os.path.join(work, 'h21.sv'), 'w').write(h21_sv)
        open(os.path.join(work, 'h21_main.cpp'), 'w').write(h21_main)
        mdir_h21 = os.path.join(work, 'run_h21')
        b_h21 = run(
            ['verilator', *VL_FLAGS, '--assert', '--inline-mult', '0', '--output-split', '0', '--output-split-cfuncs', '0',
             '--compiler-include', PINS_H, '--build', '--exe', '-j', JOBS,
             '-CFLAGS', VL_CFLAGS, '--Mdir', mdir_h21, 'h21.sv', 'h21_main.cpp',
             '-top', 'h21_hdl_sv_wrapper'],
            work,
            env={'MAKE': f'{sys.executable} {GATE_PY} --make', 'A2C_VL_ICO_VERBOSE': '1', 'CCACHE_DISABLE': '1'},
        )
        check(b_h21.returncode == 0 and 'fast-eval (ico_out=' in b_h21.stdout and 'no fast-eval' not in b_h21.stdout,
              'H21 assert build enables V3 fast-eval', b_h21.stdout[-1500:] + b_h21.stderr[-1500:])
        if b_h21.returncode == 0:
            vh21_cpp = open(os.path.join(mdir_h21, 'Vh21_hdl_sv_wrapper.cpp')).read()
            check('errorLimit() <= 1' in vh21_cpp and 'fatalOnError()' in vh21_cpp,
                  'H21: generated eval_step gates stop_maybe on runtime fatalOnError() && errorLimit() <= 1')
            exe_h21 = os.path.join(mdir_h21, 'Vh21_hdl_sv_wrapper')
            e_def = {k: v for k, v in os.environ.items() if not k.startswith('A2C_VL_')}
            e_ref = dict(e_def, A2C_VL_NO_FAST_EVAL='1')
            r_def = subprocess.run([exe_h21], cwd=mdir_h21, capture_output=True, text=True, timeout=60, env=e_def)
            r_ref = subprocess.run([exe_h21], cwd=mdir_h21, capture_output=True, text=True, timeout=60, env=e_ref)
            m_def = re.search(r'ERR_COUNT=(\d+)', r_def.stdout)
            m_ref = re.search(r'ERR_COUNT=(\d+)', r_ref.stdout)
            c_def = int(m_def.group(1)) if m_def else -1
            c_ref = int(m_ref.group(1)) if m_ref else -1
            check(r_def.returncode == 0 and r_ref.returncode == 0 and c_def >= 3 and c_def == c_ref,
                  f'H21 runtime: errorLimit(10) widens seGate to match stock Verilator exact errorCount ({c_def} vs {c_ref})',
                  f'fast:\n{r_def.stdout}\nref:\n{r_ref.stdout}')
            rt_def = subprocess.run([exe_h21, 'assert_toggle'], cwd=mdir_h21, capture_output=True, text=True, timeout=60, env=e_def)
            rt_ref = subprocess.run([exe_h21, 'assert_toggle'], cwd=mdir_h21, capture_output=True, text=True, timeout=60, env=e_ref)
            out_def = rt_def.stdout + rt_def.stderr
            out_ref = rt_ref.stdout + rt_ref.stderr
            check(rt_def.returncode != 0 and rt_ref.returncode != 0
                  and 'MISSED_ASSERT' not in out_def and 'MISSED_ASSERT' not in out_ref
                  and 'SURVIVED_DISABLED t=19 ns' in out_def and 'SURVIVED_DISABLED t=19 ns' in out_ref
                  and 'SURVIVED_CLK_ONLY t=27 ns' in out_def and 'SURVIVED_CLK_ONLY t=27 ns' in out_ref
                  and '[27000]' in out_def and '[27000]' in out_ref
                  and 'Assertion failed' in out_def and 'Assertion failed' in out_ref,
                  'H21 runtime: assertOn(false->true) survives disabled (19ns) & clock-only edge (25ns) and fails at exact 27ns identically to ref',
                  f'fast rc={rt_def.returncode}:\n{out_def}\nref rc={rt_ref.returncode}:\n{out_ref}')

        # 7. Medium 17 publication-failure rollback test: monkeypatch os.replace to fail on 2nd file
        mdir_pub = os.path.join(work, 'obj_pub_fail')
        v = run(['verilator', *VL_FLAGS, '--Mdir', mdir_pub, 'sync.sv', '-top', 'sync_hdl_sv_wrapper'], work)
        check(v.returncode == 0, 'verilate sync design for M17 publication rollback test', v.stderr)
        snap_before = {
            fn: open(os.path.join(mdir_pub, fn), 'rb').read()
            for fn in os.listdir(mdir_pub) if os.path.isfile(os.path.join(mdir_pub, fn))
        }
        orig_replace = os.replace
        calls = {'n': 0}

        def fail_on_second(src, dst):
            if src.endswith('.a2c_tmp'):
                calls['n'] += 1
                if calls['n'] == 2:
                    raise OSError('injected replace failure on 2nd staged file')
            return orig_replace(src, dst)

        gate.os.replace = fail_on_second
        pub_raised = False
        try:
            gate.patch(mdir_pub, 'sync_hdl_sv_wrapper')
        except OSError:
            pub_raised = True
        finally:
            gate.os.replace = orig_replace
        snap_after = {
            fn: open(os.path.join(mdir_pub, fn), 'rb').read()
            for fn in os.listdir(mdir_pub) if os.path.isfile(os.path.join(mdir_pub, fn))
        }
        check(pub_raised and calls['n'] == 2 and snap_before == snap_after,
              'M17 rollback: failure on 2nd os.replace restores all files byte-for-byte with zero leftovers')

        # Now inject rollback failure too -> MUST raise RuntimeError loudly (never silently swallow!)
        calls['n'] = 0

        def fail_pub_and_rb(src, dst):
            if src.endswith('.a2c_tmp'):
                calls['n'] += 1
                if calls['n'] == 2:
                    raise OSError('injected 2nd staged failure')
            elif src.endswith('.a2c_rb'):
                raise OSError('injected rollback failure')
            return orig_replace(src, dst)

        gate.os.replace = fail_pub_and_rb
        rb_runtime_err = ''
        try:
            gate.patch(mdir_pub, 'sync_hdl_sv_wrapper')
        except RuntimeError as e:
            rb_runtime_err = str(e)
        finally:
            gate.os.replace = orig_replace
        check('rollback failed' in rb_runtime_err,
              'M17 rollback error surfacing: failed rollback raises RuntimeError loudly', rb_runtime_err)

        # 9. SVA _eval_sample regression: a single-clock top with assert property / $past
        #    generates a non-empty ___eval_sample(); V3 fast-eval MUST decline so sampled
        #    preponed values are never stale and the SVA assertion still fires.
        sva_sv = (
            'module sva_sample_hdl_sv_wrapper(\n'
            '    input clk, input rst_n, input bit bad_rst, output bit [7:0] data\n'
            ');\n'
            '    bit [7:0] q;\n'
            '    always_ff @(posedge clk) q <= rst_n ? (q + 8\'d1) : 8\'d0;\n'
            '    assign data = (!rst_n && bad_rst) ? 8\'hff : q;\n'
            '    assert property (@(posedge clk) (!rst_n && $past(!rst_n)) |-> data == 8\'d0)\n'
            '        else $display("SVA_R8_FIRED");\n'
            'endmodule\n'
        )
        sva_main = r'''
#include <systemc.h>
#include "Vsva_sample_hdl_sv_wrapper.h"
SC_MODULE(tb) {
    sc_signal<bool> clk{"clk", true}, rst_n{"rst_n", false}, bad_rst{"bad_rst", true};
    sc_signal<sc_bv<8>> data{"data"};
    Vsva_sample_hdl_sv_wrapper *dut;
    void tick() { while (true) { wait(5, SC_NS); clk.write(!clk.read()); } }
    void stim() {
        for (int i = 0; i < 4; ++i) wait(clk.posedge_event());
        rst_n.write(true);
        wait(clk.posedge_event());
        sc_stop();
    }
    SC_CTOR(tb) {
        dut = new Vsva_sample_hdl_sv_wrapper("dut");
        dut->clk(clk); dut->rst_n(rst_n); dut->bad_rst(bad_rst); dut->data(data);
        SC_THREAD(tick); SC_THREAD(stim);
    }
};
int sc_main(int, char **) { tb t("t"); sc_start(); return 0; }
'''
        open(os.path.join(work, 'sva_sample.sv'), 'w').write(sva_sv)
        open(os.path.join(work, 'sva_main.cpp'), 'w').write(sva_main)
        mdir_sva = os.path.join(work, 'run_sva_sample')
        b_sva = run(
            ['verilator', *VL_FLAGS, '--assert', '--output-split', '0', '--output-split-cfuncs', '0',
             '--compiler-include', PINS_H, '--build', '--exe', '-j', JOBS,
             '-CFLAGS', VL_CFLAGS, '--Mdir', mdir_sva, 'sva_sample.sv', 'sva_main.cpp',
             '-top', 'sva_sample_hdl_sv_wrapper'],
            work,
            env={'MAKE': f'{sys.executable} {GATE_PY} --make', 'A2C_VL_ICO_VERBOSE': '1', 'CCACHE_DISABLE': '1'},
        )
        check(b_sva.returncode == 0 and 'no fast-eval' in b_sva.stdout,
              'V3 rejects non-empty _eval_sample (SVA assert property / $past)', b_sva.stdout[-1500:] + b_sva.stderr[-1500:])
        if b_sva.returncode == 0:
            r_sva = subprocess.run([os.path.join(mdir_sva, 'Vsva_sample_hdl_sv_wrapper')],
                                   cwd=mdir_sva, capture_output=True, text=True, timeout=60)
            check(r_sva.returncode == 0 and 'SVA_R8_FIRED' in r_sva.stdout,
                  'SVA assert property with $past still fires when patched by vl_ico_gate', r_sva.stdout + r_sva.stderr)


def test_a2c_vl_pins_bounds_and_custom_channel():
    """Compile and run a SystemC binary testing a2c_vl_pins.h wide-vector bounds
    (including rbits=96, obits=8, lsb=92), write-skip, and custom non-sc_signal channel."""
    sc_inc = os.environ.get('SYSTEMC_INCLUDE', '')
    sc_lib = os.environ.get('SYSTEMC_LIBDIR', '')
    vl_root = subprocess.check_output(['verilator', '--getenv', 'VERILATOR_ROOT'], text=True).strip()
    if not sc_inc or not sc_lib or not vl_root:
        check(False, 'a2c_vl_pins test environment (SYSTEMC_INCLUDE/SYSTEMC_LIBDIR/VERILATOR_ROOT)')
        return
    src = r'''
#include <systemc.h>
#include "verilated.h"
#include "verilated_sc.h"
#include "a2c_vl_pins.h"
#include <cstdio>
#include <cstring>

// Custom non-sc_signal channel implementing sc_signal_in_if<sc_bv<96>>
struct CustomBvIn : sc_core::sc_prim_channel, sc_core::sc_signal_in_if<sc_dt::sc_bv<96>> {
    sc_dt::sc_bv<96> val;
    sc_core::sc_event ev;
    explicit CustomBvIn(const char *n) : sc_core::sc_prim_channel(n) { val = 0; }
    const sc_core::sc_event& value_changed_event() const override { return ev; }
    const sc_dt::sc_bv<96>& read() const override { return val; }
    const sc_dt::sc_bv<96>& get_data_ref() const override { return val; }
    bool event() const override { return false; }
};

// Custom sc_signal<bool> subclass overriding read() AND spoofing kind()=="a2c_clock_signal",
// returning references to TWO distinct storage members (valA vs valB): if a2cInRefInit
// erroneously cached &valA on the first call, the second call through the SAME call-site
// macro expansion would read stale valA instead of valB (M14).
struct OverrideBoolSig : sc_core::sc_signal<bool> {
    bool valA = false;
    bool valB = true;
    bool useB = false;
    mutable int reads = 0;
    explicit OverrideBoolSig(const char *n) : sc_core::sc_signal<bool>(n, false) {}
    const char* kind() const override { return "a2c_clock_signal"; }
    const bool& read() const override { ++reads; return useB ? valB : valA; }
};

static CData readBoolSingleSite(const sc_in<bool> &port) {
    CData out = 0;
    VL_ASSIGN_ISI(1, out, port);
    return out;
}

// Custom sc_signal<sc_bv<96>> counting actual write() calls to prove VL_ASSIGN_SWW write-skip
struct CountingBvOut : sc_core::sc_signal<sc_dt::sc_bv<96>> {
    int writeCalls = 0;
    explicit CountingBvOut(const char *n) : sc_core::sc_signal<sc_dt::sc_bv<96>>(n) {}
    void write(const sc_dt::sc_bv<96>& v) override { ++writeCalls; sc_core::sc_signal<sc_dt::sc_bv<96>>::write(v); }
};

static int failures = 0;
static void expect(bool ok, const char *what) {
    std::printf("%s: %s\n", ok ? "PASS" : "FAIL", what);
    if (!ok) ++failures;
}

SC_MODULE(PinsDut) {
    sc_in<sc_bv<96>> in_custom{"in_custom"};
    sc_in<sc_bv<96>> in_sig{"in_sig"};
    sc_in<bool> in_sub{"in_sub"};
    sc_out<sc_bv<96>> out_sig{"out_sig"};
    OverrideBoolSig *sub_ptr = nullptr;
    CountingBvOut *out_ptr = nullptr;
    void run() {
        // 1. C1 exact partial-word and completely-OOB boundary tests:
        //    a) rbits=96, obits=8, lsb=92 (hbit=99 >= 96)
        //    b) rbits=96, obits=8, lsb=96 (completely OOB! must NOT touch canary word [3])
        VlWide<5> buf_a{}, buf_b{};
        buf_a[0] = buf_b[0] = 0x11111111u; buf_a[1] = buf_b[1] = 0x22222222u;
        buf_a[2] = buf_b[2] = 0x33333333u; buf_a[3] = buf_b[3] = 0xdeadbeefu; buf_a[4] = buf_b[4] = 0xcafebabeu;
        a2cAssignSelWQ(96, 8, 92, buf_a, 0xabULL);
        _vl_insert_WI(buf_b, 0xabU, 99, 92, 96);
        expect(std::memcmp(buf_a.m_storage, buf_b.m_storage, sizeof(buf_a.m_storage)) == 0 && buf_a[3] == 0xdeadbeefu,
               "C1 a2cAssignSelWQ partial-word tail (rbits=96, obits=8, lsb=92) matches bounded insert & zero OOB");

        VlWide<5> buf_c{}, buf_d{};
        buf_c[0] = buf_d[0] = 0x11111111u; buf_c[1] = buf_d[1] = 0x22222222u;
        buf_c[2] = buf_d[2] = 0x33333333u; buf_c[3] = buf_d[3] = 0xdeadbeefu; buf_c[4] = buf_d[4] = 0xcafebabeu;
        a2cAssignSelWI(96, 8, 92, buf_c, 0xcdU);
        _vl_insert_WI(buf_d, 0xcdU, 99, 92, 96);
        expect(std::memcmp(buf_c.m_storage, buf_d.m_storage, sizeof(buf_c.m_storage)) == 0 && buf_c[3] == 0xdeadbeefu,
               "C1 a2cAssignSelWI partial-word tail (rbits=96, obits=8, lsb=92) matches stock & zero OOB");

        VlWide<5> buf_oob{};
        buf_oob[0] = 0x11111111u; buf_oob[1] = 0x22222222u; buf_oob[2] = 0x33333333u;
        buf_oob[3] = 0xdeadbeefu; buf_oob[4] = 0xcafebabeu;
        a2cAssignSelWI(96, 8, 96, buf_oob, 0xffU);
        a2cAssignSelWQ(96, 8, 96, buf_oob, 0xffULL);
        expect(buf_oob[0] == 0x11111111u && buf_oob[1] == 0x22222222u && buf_oob[2] == 0x33333333u &&
               buf_oob[3] == 0xdeadbeefu && buf_oob[4] == 0xcafebabeu,
               "C1 a2cAssignSelWI/WQ completely OOB (rbits=96, obits=8, lsb=96) preserves all words and canaries");

        // 2. Odd widths: 65, 96, 129
        VlWide<4> w65_a{}, w65_b{};
        w65_a[3] = w65_b[3] = 0xfeedfaceu;
        a2cAssignSelWI(65, 1, 64, w65_a, 0x1u);
        _vl_insert_WI(w65_b, 0x1u, 64, 64, 65);
        expect(std::memcmp(w65_a.m_storage, w65_b.m_storage, sizeof(w65_a.m_storage)) == 0 && w65_a[3] == 0xfeedfaceu,
               "a2cAssignSelWI width=65 top bit exact & zero OOB");

        // 3. VL_ASSIGN_WSW on real sc_signal & custom non-sc_signal, plus sc_signal subclass read() override
        VlWide<3> dst_c{}, dst_s{};
        VL_ASSIGN_WSW(96, dst_c, in_custom);
        VL_ASSIGN_WSW(96, dst_s, in_sig);
        expect(dst_c[0] == 0x12345678u && dst_c[1] == 0x9abcdef0u && dst_c[2] == 0x55aa33ccu,
               "M2 VL_ASSIGN_WSW custom non-sc_signal sc_signal_in_if fallback reads accurately");
        expect(dst_s[0] == 0xa1b2c3d4u && dst_s[1] == 0x11223344u && dst_s[2] == 0x77889900u,
               "VL_ASSIGN_WSW standard sc_signal cached-pointer path reads accurately");
        // M14: single VL_ASSIGN_ISI call site switching between TWO distinct storage members (valA=false, valB=true):
        // if a2cInRefInit erroneously cached &valA on call 1, call 2 would return 0 instead of 1!
        sub_ptr->useB = false;
        CData sub_v1 = readBoolSingleSite(in_sub);
        sub_ptr->useB = true;
        CData sub_v2 = readBoolSingleSite(in_sub);
        expect(sub_v1 == 0U && sub_v2 == 1U && sub_ptr->reads >= 2,
               "M7/M14 a2cInRefInit rejects spoofed kind()==a2c_clock_signal subclass across same call-site alternating storage");

        // 4. VL_ASSIGN_SWW write-skip verified directly via CountingBvOut::writeCalls
        VlWide<3> v1{}; v1[0] = 0x1111u; v1[1] = 0x2222u; v1[2] = 0x3333u;
        VL_ASSIGN_SWW(96, out_sig, v1);
        wait(1, SC_NS);
        int w1 = out_ptr->writeCalls;
        VL_ASSIGN_SWW(96, out_sig, v1); // unchanged -> must NOT call write()!
        wait(1, SC_NS);
        int w2 = out_ptr->writeCalls;
        v1[2] = 0x4444u;
        VL_ASSIGN_SWW(96, out_sig, v1); // changed -> calls write()!
        wait(1, SC_NS);
        int w3 = out_ptr->writeCalls;
        expect(w1 == 1 && w2 == 1 && w3 == 2 && out_sig.read().get_word(2) == 0x4444u,
               "VL_ASSIGN_SWW skips unchanged writes (writeCalls 1->1->2) and propagates changed writes");

        sc_stop();
    }
    SC_CTOR(PinsDut) {
        SC_THREAD(run);
    }
};

int sc_main(int, char **) {
    CustomBvIn cust("cust");
    cust.val.set_word(0, 0x12345678u); cust.val.set_word(1, 0x9abcdef0u); cust.val.set_word(2, 0x55aa33ccu);
    sc_signal<sc_bv<96>> sig("sig");
    CountingBvOut out("out");
    sc_bv<96> sv; sv.set_word(0, 0xa1b2c3d4u); sv.set_word(1, 0x11223344u); sv.set_word(2, 0x77889900u);
    sig.write(sv);
    OverrideBoolSig sub("sub");
    PinsDut dut("dut");
    dut.sub_ptr = &sub;
    dut.out_ptr = &out;
    dut.in_custom(cust);
    dut.in_sig(sig);
    dut.in_sub(sub);
    dut.out_sig(out);
    sc_start();
    return failures ? 1 : 0;
}
'''
    with tempfile.TemporaryDirectory(prefix='a2c_vl_pins_test_') as td:
        cpp = os.path.join(td, 'pins_test.cpp')
        exe = os.path.join(td, 'pins_test')
        open(cpp, 'w').write(src)
        cmd = [
            'clang++', '-std=c++17', '-O2', '-DSC_CPLUSPLUS=201703L', '-DSC_INCLUDE_DYNAMIC_PROCESSES',
            f'-I{sc_inc}', f'-I{vl_root}/include', f'-I{vl_root}/include/vltstd',
            f'-I{os.path.join(base_dir, "common", "verilator")}',
            f'-I{os.path.join(base_dir, "common", "systemc")}',
            cpp, f'{vl_root}/include/verilated.cpp', f'{vl_root}/include/verilated_threads.cpp',
            f'-L{sc_lib}', f'-Wl,-rpath,{sc_lib}', '-lsystemc', '-lpthread', '-o', exe,
        ]
        b = run(cmd, td)
        check(b.returncode == 0, 'compile a2c_vl_pins.h bounds & custom-channel probe', b.stdout + b.stderr)
        if b.returncode == 0:
            r = run([exe], td)
            check(r.returncode == 0 and 'FAIL:' not in r.stdout,
                  'a2c_vl_pins.h bounds, write-skip, and custom sc_signal_in_if probe passes', r.stdout + r.stderr)


def main():
    test_v1_v2_micro_transforms()
    test_localization_and_strip_soundness()
    test_quiesce_purity_rejections()
    test_verilated_rejections_atomicity_and_runtime()
    test_a2c_vl_pins_bounds_and_custom_channel()
    if FAILURES:
        print(f"SOME TESTS FAILED ({len(FAILURES)})")
        return 1
    print("ALL TESTS PASSED")
    return 0


if __name__ == '__main__':
    sys.exit(main())
