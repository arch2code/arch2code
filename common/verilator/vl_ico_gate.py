#!/usr/bin/env python3
"""Post-process a Verilator -sc top for simulation performance:
1. ico gate + fall skip: skip ico when only a pure clock changed; skip falling-edge eval for
   single rising-edge pure-clock synchronous models (unless traced or A2C_VL_FALL_EVAL=1).
2. Sink std::string __Vtemp_N locals into cold VL_SFORMAT_NX / VL_WRITEF_NX sites so hot
   clock-edge functions do not construct/destroy hundreds of std::strings every cycle.
3. Hoist repeated VerilatedContext::assertCtlGet(...) queries once per pure function.
4. Deferred NBA_CONE / OUT_CONE split (when not traced and not A2C_VL_NO_FAST_EVAL=1):
   mid-cycle input changes run only the backward slice to sc_out ports (OUT_CONE_ICO), or
   nothing at all if no OUT_CONE input changed; the full NBA_CONE runs at most once right
   before the rising clock edge; post-clock combinational eval runs only OUT_CONE_NBA
   (outputs + flop-only delta + side-effecting assertions).
5. Adaptive flop quiescence skip (unless A2C_VL_NO_QUIESCE=1): when inputs stop changing and
   flops + touched POD subcells reach a fixed point with no side effects, subsequent clock
   edges skip eval completely until a non-clock input changes.

All edits are staged in memory and written atomically only if every invariant holds.

usage: vl_ico_gate.py <mdir> <top>     idempotent; exits 0 without change if a pattern is missing.
       vl_ico_gate.py --make <make args>   as verilator --build's $MAKE: patches the top named by
                                           -C <mdir> -f V<top>.mk, then runs make <make args>."""
import re, sys, glob, os

class Done(Exception):
    pass

_SIDE_EFFECT_NAMES = (
    r'VL_WRITEF_NX|VL_FWRITEF_NX|VL_FDISPLAY\w*|VL_FSTROBE\w*|'
    r'VL_FOPEN\w*|VL_FCLOSE\w*|VL_FFLUSH\w*|VL_FGET\w*|VL_FSCAN\w*|'
    r'VL_FREAD\w*|VL_FERROR\w*|VL_FEOF\w*|VL_FTELL\w*|VL_FSEEK\w*|'
    r'VL_READMEM\w*|VL_WRITEMEM\w*|VL_DUMP\w*|VL_SYSTEM\w*|'
    r'VL_STOP_MT|VL_FINISH_MT|VL_FATAL_MT|VL_PRINTTIMESCALE|\w+____Vdpiimwrap_\w+'
)
_SIDE_EFFECT_RE = re.compile(r'\b(?:' + _SIDE_EFFECT_NAMES + r')\s*\(')
_SIDE_EFFECT_NAME_RE = re.compile(r'^(?:' + _SIDE_EFFECT_NAMES + r')$')
_SIDE_EFFECT_STMT_RE = re.compile(r'^([ \t]+)((?:' + _SIDE_EFFECT_NAMES + r')\()', re.M)
_NON_IDEMPOTENT_RE = re.compile(
    r'\b(?:VL_TIME\w*|sc_time_stamp|VL_RAND\w*|VL_URAND\w*|VL_SRAND\w*|VL_SCOPED_RAND\w*|vl_rand\w*|timeInc|'
    r'fgetc|ungetc|fgets|fread|fwrite|fputc|fputs|fprintf|fscanf|fopen|fclose|fflush|'
    r'fseek|ftell|feof|ferror|getc|putc|printf|puts|putchar|system)\b|'
    r'->\s*(?:time|assert(?:Ctl(?!Get\b)\w*|On(?:Set|Clear)?|Off|CtlsLocked))\s*\('
)
_ASSERT_MUT_RE = re.compile(r'\bassert(?:Ctl(?!Get\b)\w*|On(?:Set|Clear)?|Off|CtlsLocked)\s*\(')

def functions(text, fname):
    """(name, body) of each ico function defined in text."""
    out = []
    for m in re.finditer(r'^(?:VL_ATTR_COLD |static |VL_INLINE_OPT )*(?:void|bool) (\w*_ico\w*)\([^)]*\) \{', text, re.M):
        e = text.find('\n}\n', m.end())
        if e < 0 and text.endswith('\n}'):
            e = len(text) - 2
        if e < 0:
            raise Done('not patched: ico function %s in %s has no closing brace' % (m.group(1), fname))
        out.append((m.group(1), text[m.end():e]))
    return out

def _split_top_stmts(body_text):
    """Split a Verilator function '// Body' section into top-level statements."""
    stmts = []
    cur = []
    depth = 0
    for line in body_text.splitlines(True):
        cur.append(line)
        depth += line.count('{') - line.count('}')
        st = line.rstrip()
        if depth == 0 and (st.endswith(';') or st.endswith('}')):
            stmts.append(''.join(cur))
            cur = []
    if cur:
        stmts.append(''.join(cur))
    return stmts

def _strip_writef_sformat_calls(body, pat=None):
    """Remove void VL_WRITEF_NX(...) / VL_FWRITEF_NX(...) display calls so timestamps
    inside diagnostic display statements are distinguished from control/data-flow time
    queries (never strips value-returning VL_SFORMATF_N_NX or VL_SFORMAT_NX)."""
    out = []
    i = 0
    n = len(body)
    if pat is None:
        pat = re.compile(r'\bVL_F?WRITEF_NX\s*\(')
    while i < n:
        m = pat.search(body, i)
        if not m:
            out.append(body[i:])
            break
        out.append(body[i:m.start()])
        # Walk balanced parentheses, skipping string literals
        p = m.end()
        depth = 1
        in_str = False
        esc = False
        while p < n and depth > 0:
            ch = body[p]
            if in_str:
                if esc:
                    esc = False
                elif ch == '\\':
                    esc = True
                elif ch == '"':
                    in_str = False
            else:
                if ch == '"':
                    in_str = True
                elif ch == '(':
                    depth += 1
                elif ch == ')':
                    depth -= 1
            p += 1
        i = p
    return ''.join(out)

def _transform_root_cpp_micro(text, V):
    """Apply V1 (sink std::string __Vtemp_N) and V2 (hoist assertCtlGet) per function."""
    sunk_total = 0
    hoist_total = 0
    fn_re = re.compile(r'^(?:VL_ATTR_COLD |static |VL_INLINE_OPT )*(?:void|bool|CData|IData|QData)\s+\w+\([^)]*\)\s*\{', re.M)
    v_call_re = re.compile(r'\b' + re.escape(V) + r'\w*\s*\(')
    out = []
    pos = 0
    for m in fn_re.finditer(text):
        e = text.find('\n}\n', m.end())
        if e < 0:
            continue
        out.append(text[pos:m.end()])
        fn_body = text[m.end():e]
        bidx = fn_body.find('// Body\n')
        if bidx >= 0:
            prolog = fn_body[:bidx + len('// Body\n')]
            body = fn_body[bidx + len('// Body\n'):]

            # V1: Sink std::string __Vtemp_N locals used solely in adjacent single-statement
            # VL_SFORMAT_NX(v, ...); + VL_WRITEF_NX(...&(v)...); pairs (no braces/control-flow spanning).
            str_vars = re.findall(r'^\s*std::string (__Vtemp_\d+);\s*$', prolog, re.M)
            if str_vars:
                site_idx = 0
                for v in str_vars:
                    pair_re = re.compile(
                        r'([ \t]*)VL_SFORMAT_NX\(' + re.escape(v) + r',([^;{}]*)\);\n'
                        r'([ \t]*)VL_WRITEF_NX\(([^;{}]*&\(' + re.escape(v) + r'\)[^;{}]*)\);'
                    )
                    def _repl(pm):
                        nonlocal site_idx
                        sname = '_a2c_s_%d' % site_idx
                        site_idx += 1
                        return (
                            pm.group(1) + '{ std::string %s; VL_SFORMAT_NX(%s,' % (sname, sname)
                            + pm.group(2) + ');\n'
                            + pm.group(3) + 'VL_WRITEF_NX('
                            + re.sub(r'\b' + re.escape(v) + r'\b', sname, pm.group(4)) + '); }'
                        )
                    replaced, n = pair_re.subn(_repl, body)
                    if n > 0 and not re.search(r'\b' + re.escape(v) + r'\b', replaced):
                        body = replaced
                        prolog = re.sub(r'^[ \t]*std::string ' + re.escape(v) + r';\n', '', prolog, count=1, flags=re.M)
                        sunk_total += 1

            # V2: Hoist repeated assertCtlGet(...) calls ONLY when the function cannot
            # mutate assertion control (no assertCtl/assertOn/assertOnSet/assertOnClear/assertCtlsLocked,
            # no DPI, no V* helper calls).
            if ('assertCtlGet(' in body
                    and not _ASSERT_MUT_RE.search(body)
                    and '____Vdpiimwrap_' not in body
                    and not v_call_re.search(body)):
                expr_re = re.compile(r'vlSymsp->_vm_contextp__->assertCtlGet\([^()]+\)')
                exprs = expr_re.findall(body)
                if len(exprs) >= 2:
                    uniq = []
                    for ex in exprs:
                        if ex not in uniq:
                            uniq.append(ex)
                    hoist_lines = []
                    for idx, ex in enumerate(uniq):
                        var = '_a2c_actl_%d' % idx
                        # assertCtlGet returns uint32_t: ASSERT_CTL_KILL is a generation count, not a flag.
                        hoist_lines.append('    const uint32_t %s = %s;\n' % (var, ex))
                        body = body.replace(ex, var)
                    body = ''.join(hoist_lines) + body
                    hoist_total += len(exprs) - len(uniq)

            fn_body = prolog + body
        out.append(fn_body)
        pos = e
    out.append(text[pos:])
    return ''.join(out), sunk_total, hoist_total

def _extract_fn(text, full_name):
    m = re.search(r'^(?:VL_ATTR_COLD |static |VL_INLINE_OPT )*(?:void|bool|CData)\s+' + re.escape(full_name) + r'\([^)]*\)\s*\{', text, re.M)
    if not m:
        return None
    e = text.find('\n}\n', m.end())
    if e < 0 and text.endswith('\n}'):
        e = len(text) - 2
    if e < 0:
        return None
    return m.start(), m.end(), e, text[m.end():e]

def _find_fn_in_texts(texts, full_name):
    for f, t in texts.items():
        if full_name + '(' in t:
            res = _extract_fn(t, full_name)
            if res is not None:
                return f, res
    return None, None

def _strip_debug_and_comments(text):
    """Strip #ifdef VL_DEBUG ... #endif blocks and C/C++ comments for structural verification."""
    t = re.sub(r'#ifdef\s+VL_DEBUG\b.*?#endif[^\n]*', '', text, flags=re.S)
    t = re.sub(r'/\*.*?\*/', '', t, flags=re.S)
    t = re.sub(r'//[^\n]*', '', t)
    return t

def _norm_ws(text):
    t = re.sub(r'\s+', ' ', text).strip()
    t = re.sub(r'\(\s+', '(', t)
    t = re.sub(r'\s+\)', ')', t)
    return t

def _extract_body_after_marker(fn_body):
    bidx = fn_body.find('// Body\n')
    return fn_body[bidx + len('// Body\n'):] if bidx >= 0 else fn_body

def _verify_ico_convergence_shape(fn_body, V):
    """Prove _eval_ico sets ONLY __VicoTriggered[0U] bit 0 from firstIteration, executes a single
    (1ULL & vlSelfRef.__VicoTriggered[0U]) block, has no other trigger/control statements, and returns __VicoExecute."""
    norm = _norm_ws(_strip_debug_and_comments(_extract_body_after_marker(fn_body)))
    pat = (
        r'vlSelfRef\.__VicoTriggered\[0U\] = \(\(0xfffffffffffffffeULL & vlSelfRef\.__VicoTriggered\[0U\]\) '
        r'\| \(IData\)\(\(IData\)\(firstIteration\)\)\); '
        r'__VicoExecute = ' + re.escape(V) + r'___024root___trigger_anySet__ico\(vlSelfRef\.__VicoTriggered\); '
        r'if \(__VicoExecute\) \{ \{ if \(\(1ULL & vlSelfRef\.__VicoTriggered\[0U\]\)\) \{ (.*) \} \} \} '
        r'return \(__VicoExecute\);'
    )
    m = re.fullmatch(pat, norm)
    if not m:
        return None
    # Reject any nested __VicoTriggered check inside the block
    if '__VicoTriggered' in m.group(1):
        return None
    return m.group(1)

def _parse_single_trigger_calls(fn_body, trig_var, V=None):
    """Prove fn_body's ENTIRE body matches Verilator's exact single-trigger dispatch template
    for __VicoTriggered or __VnbaTriggered, with only single-line function calls or traceActivity writes."""
    norm = _norm_ws(_strip_debug_and_comments(_extract_body_after_marker(fn_body)))
    if trig_var == '__VicoTriggered':
        vpat = re.escape(V) if V else r'\w+'
        pat = (
            r'vlSelfRef\.__VicoTriggered\[0U\] = \(\(0xfffffffffffffffeULL & vlSelfRef\.__VicoTriggered\[0U\]\) '
            r'\| \(IData\)\(\(IData\)\(firstIteration\)\)\); '
            r'__VicoExecute = ' + vpat + r'___024root___trigger_anySet__ico\(vlSelfRef\.__VicoTriggered\); '
            r'if \(__VicoExecute\) \{ \{ if \(\(1ULL & vlSelfRef\.__VicoTriggered\[0U\]\)\) \{ ([^\{\}]+) \} \} \} '
            r'return \(__VicoExecute\);'
        )
    elif trig_var == '__VnbaTriggered':
        vpat = re.escape(V) if V else r'\w+'
        pat = (
            r'__VnbaExecute = ' + vpat + r'___024root___trigger_anySet__act\(vlSelfRef\.__VnbaTriggered\); '
            r'if \(__VnbaExecute\) \{ \{ if \(\(1ULL & vlSelfRef\.__VnbaTriggered\[0U\]\)\) \{ ([^\{\}]+) \} \} '
            + vpat + r'___024root___trigger_clear__act\(vlSelfRef\.__VnbaTriggered\); \} '
            r'return \(__VnbaExecute\);'
        )
    else:
        return None
    m = re.fullmatch(pat, norm)
    if not m:
        return None
    inner = m.group(1)
    if trig_var in inner:
        return None
    calls = []
    call_re = re.compile(r'^(\w+)\(([^()]*|\(&[^()]+\))\)$')
    for part in inner.split(';'):
        l = part.strip()
        if not l:
            continue
        if re.fullmatch(r'vlSelfRef\.__Vm_traceActivity\[\d+U?\]\s*=\s*1U?', l):
            continue
        cm = call_re.fullmatch(l)
        if not cm:
            return None
        calls.append((l + ';', cm.group(1), cm.group(2)))
    if not calls:
        return None
    return calls

def _find_eval_fn_in_root(r0, texts, fn_name):
    ef = _extract_fn(r0, fn_name)
    if ef:
        return ef
    if texts:
        _, ef = _find_fn_in_texts(texts, fn_name)
        if ef:
            return ef
    return None

def _is_empty_void_eval_fn(body, V):
    # Strip only exact Verilator boilerplate lines and require an empty executable body.
    tail = re.sub(r'VL_DEBUG_IF\(VL_DBG_MSGF\("[^"]*"\);\);', '', body)
    tail = re.sub(r'\(void\)\s*vlSelf\s*;', '', tail)
    tail = re.sub(r'\b' + re.escape(V) + r'__Syms\*\s+const\s+__restrict\s+vlSymsp\s+VL_ATTR_UNUSED\s*=\s*vlSelf->vlSymsp\s*;', '', tail)
    tail = re.sub(r'auto&\s+vlSelfRef\s*=\s*std::ref\(\*vlSelf\)\.get\(\)\s*;', '', tail)
    tail = re.sub(r'\(void\)\s*vlSymsp\s*;', '', tail)
    return not tail.strip()

def _verify_single_clock_trigger_domain(r0, V, clk_var, prev_var, cpp=None, texts=None):
    """Prove _eval_sample, _eval_act, _eval_inact, _eval_obs, _eval_react, _eval_postponed define
    ONLY ONE sequential trigger bit: bit 0 of __VactTriggered driven solely by posedge of clk_var,
    with zero sampled-value updates, active-region statements, or additional triggers."""
    eact = _extract_fn(r0, V + '___024root___eval_act')
    if not eact:
        return False
    norm = _norm_ws(_strip_debug_and_comments(_extract_body_after_marker(eact[3])))
    expected = (
        r'\{ vlSelfRef\.__VactTriggered\[0U\] = \(QData\)\(\(IData\)\(\(\(IData\)\(vlSelfRef\.'
        + re.escape(clk_var)
        + r'\) & \(~ \(IData\)\(vlSelfRef\.'
        + re.escape(prev_var)
        + r'\)\)\)\)\); vlSelfRef\.'
        + re.escape(prev_var)
        + r' = vlSelfRef\.'
        + re.escape(clk_var)
        + r'; \} '
        + re.escape(V)
        + r'___024root___trigger_orInto__act_vec_vec\(vlSelfRef\.__VnbaTriggered, vlSelfRef\.__VactTriggered\); '
        + r'return \(0U\);'
    )
    if not re.fullmatch(expected, norm):
        return False
    for opt_fn in ('_eval_inact', '_eval_obs', '_eval_react'):
        fn_name = V + '___024root__' + opt_fn
        ef = _find_eval_fn_in_root(r0, texts, fn_name)
        if ef:
            body = _norm_ws(_strip_debug_and_comments(_extract_body_after_marker(ef[3])))
            if not re.fullmatch(r'return \(?0U?\)?;', body):
                return False
        elif cpp and fn_name in cpp:
            return False
    for void_fn in ('_eval_sample', '_eval_postponed'):
        fn_name = V + '___024root__' + void_fn
        ef = _find_eval_fn_in_root(r0, texts, fn_name)
        if ef:
            body = _norm_ws(_strip_debug_and_comments(_extract_body_after_marker(ef[3])))
            if not _is_empty_void_eval_fn(body, V):
                return False
        elif cpp and fn_name in cpp:
            return False
    return True

def _split_call_args(arg_str):
    """Split top-level comma-separated C++ call arguments respecting nested (), [], <> and quotes."""
    args = []
    cur = []
    depth = 0
    in_str = None
    esc = False
    for ch in arg_str:
        if esc:
            cur.append(ch); esc = False; continue
        if in_str:
            cur.append(ch)
            if ch == '\\': esc = True
            elif ch == in_str: in_str = None
            continue
        if ch in ('"', "'"):
            in_str = ch; cur.append(ch); continue
        if ch in '([':
            depth += 1; cur.append(ch); continue
        if ch in ')]':
            depth -= 1; cur.append(ch); continue
        if ch == ',' and depth == 0:
            args.append(''.join(cur).strip()); cur = []; continue
        cur.append(ch)
    if cur or args:
        args.append(''.join(cur).strip())
    return args

def _iter_func_calls(stmt):
    """Yield (fn_name, arg_list) for every C++ function/macro call in stmt (skipping strings/control keywords)."""
    kw = {'if', 'else', 'for', 'while', 'do', 'switch', 'return', 'sizeof', 'static_cast', 'reinterpret_cast', 'const_cast', 'dynamic_cast', 'decltype'}
    n = len(stmt)
    i = 0
    in_str = None
    esc = False
    while i < n:
        ch = stmt[i]
        if esc:
            esc = False; i += 1; continue
        if in_str:
            if ch == '\\': esc = True
            elif ch == in_str: in_str = None
            i += 1; continue
        if ch in ('"', "'"):
            in_str = ch; i += 1; continue
        if ch.isalpha() or ch == '_':
            j = i + 1
            while j < n and (stmt[j].isalnum() or stmt[j] == '_'):
                j += 1
            name = stmt[i:j]
            k = j
            while k < n and stmt[k].isspace():
                k += 1
            if k < n and stmt[k] == '(' and name not in kw:
                # Skip type casts like (IData)(x), (QData)(x), (CData)(x), (SData)(x)
                prev_nonws = stmt[:i].rstrip()
                if not (prev_nonws.endswith('(') and name in ('IData', 'QData', 'CData', 'SData', 'EData', 'WData', 'VlWide')):
                    # Find matching ')'
                    d = 1
                    p = k + 1
                    s2 = None
                    e2 = False
                    while p < n and d > 0:
                        c2 = stmt[p]
                        if e2: e2 = False
                        elif s2:
                            if c2 == '\\': e2 = True
                            elif c2 == s2: s2 = None
                        elif c2 in ('"', "'"):
                            s2 = c2
                        elif c2 == '(':
                            d += 1
                        elif c2 == ')':
                            d -= 1
                        p += 1
                    if d == 0:
                        yield name, _split_call_args(stmt[k + 1:p - 1])
            i = j
            continue
        i += 1

# Mutating Verilator helpers -> index (or tuple of indices) of destination arguments mutated in-place
# (verified against installed verilated_funcs.h WDataOutP / non-const ref signatures).
# Checked BEFORE _PURE_VL_RE so no mutating wide helper can ever be misclassified as pure.
_MUTATE_ARG_IDX = (
    (re.compile(r'^(?:VL_SET_W[IQ]|VL_MEMSET_(?:ZERO|ONES)_W|VL_MEMCPY_W|_vl_insert_\w+)$'), (0,)),
    (re.compile(r'^VL_SFORMAT_NX$'), (0, 1)),
    (re.compile(r'^(?:VL_ASSIGN_[IQWS]\w*|VL_ASSIGNCLEAN_W|VL_ASSIGNBIT_\w+|VL_ZERO_W|VL_ZERO_RESET_W|'
                r'VL_ALLONES_W|VL_CLEAN_WW|VL_COND_WIWW|VL_CONST_W_\d+X|VL_CONSTLO_W_\d+X|'
                r'VL_ADD_W|VL_SUB_W|VL_AND_W|VL_OR_W|VL_XOR_W|VL_NOT_W|VL_MUL_W|VL_MULS_WWW|'
                r'VL_DIV_WWW|VL_DIVS_WWW|VL_MODDIV_WWW|VL_MODDIVS_WWW|VL_NEGATE_(?:INPLACE_)?W|'
                r'VL_REPLICATE_W[IQW]I|VL_RTOIROUND_W_D|VL_STREAML_WWI|VL_STREAML_FAST_RQI|'
                r'VL_STREAMR_(?:[IQ]RI|R[IQWR]I)|VL_NTOI_W|'
                r'VL_SCOPED_RAND_RESET_(?:ASSIGN_)?W)$'), (1,)),
    (re.compile(r'^(?:VL_ASSIGNSEL_IIIW|VL_CONSTHI_W_\d+X|VL_EXTEND(?:S)?_W[IQW]|'
                r'VL_SEL_WWII|VL_SELASSIGN_\w+|VL_STREAML_R[IW]I|'
                r'VL_PACK_W_R[IQW]|VL_UNPACK_R[IQW]_[IQW])$'), (2,)),
    (re.compile(r'^(?:VL_ASSIGNSEL_(?:II|QI|QQ|WI|WQ|WW)|a2cAssignSelW[IQ]|'
                r'VL_CONCAT_W[IQW]{2}|VL_POW(?:SS)?_WWI|VL_SHIFTL_WW[IQW]|VL_SHIFTR(?:S)?_WW[IQW])$'), (3,)),
)
# Pure read-only Verilator / C++ helpers (scalar return values only; never mutate any argument)
_PURE_VL_RE = re.compile(
    r'^(?:VL_LIKELY|VL_UNLIKELY|VL_CLEAN_[IQ]+|VL_MASK_[IQEC]|VL_WORDS_I|VL_BITSEL_\w+|'
    r'VL_SEL_[IQ]\w+|VL_SHIFTR_[IQ]\w+|VL_SHIFTRS_[IQ]\w+|VL_SHIFTL_[IQ]\w+|'
    r'VL_EXTENDS_[IQ]\w+|VL_EXTEND_[IQ]\w+|VL_REDXOR_\w+|VL_REDOR_\w+|VL_REDAND_\w+|'
    r'VL_COUNTONES_\w+|VL_CLZ_\w+|VL_CTZ_\w+|VL_DIV_[IQ]\w+|VL_DIVS_[IQ]\w+|VL_MODDIV_[IQ]\w+|'
    r'VL_MODDIVS_[IQ]\w+|VL_MUL_[IQ]\w+|VL_MULS_[IQ]\w+|VL_POW_[IQ]\w+|VL_POWSS_[IQ]\w+|'
    r'VL_GTS_\w+|VL_LTS_\w+|VL_GTES_\w+|VL_LTES_\w+|VL_GT_W|VL_GTE_W|VL_LT_W|VL_LTE_W|'
    r'VL_EQ_W|VL_NEQ_W|VL_COND_BOUND|VL_REPLICATE_[IQ]\w+|VL_CONCAT_[IQ]\w+|'
    r'VL_SFORMATF_\w+|VL_WRITEF_NX|VL_FWRITEF_NX|VL_STOP_MT|VL_FINISH_MT|VL_FATAL_MT|'
    r'VL_DEBUG_IF|VL_DBG_MSGF|VL_CVT_\w+|VL_SIGNED_\w+|'
    r'VL_TO_STRING\w*|VL_UNPACKED_CMP|'
    r'VL_NEGATE_[IQ]|VL_CLOG2_\w+|VL_ONEHOT0?_W|VL_MOSTSETBITP1_W|VL_CHANGEXOR_W|'
    r'VL_TIME_UNITED_[QD]|VL_TIME_[QD]|'
    r'VL_SCOPED_RAND_RESET_(?:ASSIGN_)?[IQ]|assertCtlGet|name|c_str|empty|size|length|read|ref|get)$'
)

def _extract_var_from_expr(expr, locals_set):
    out = set()
    for m in re.finditer(r'(?:vlSelfRef\.|vlSymsp->)(\w+)', expr):
        out.add(m.group(1))
    for lv in re.findall(r'\b(__V\w+|_a2c_actl_\d+|_a2c_s_\d+)\b', expr):
        if lv in locals_set:
            out.add(lv)
    return out

_ASSIGN_OP_RE = re.compile(r'(?<![<>!=])(?:<<|>>|[+\-*/%&|^])?=(?!=)')
_LITERAL_OR_COMMENT_RE = re.compile(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|/\*.*?\*/|//[^\n]*', re.S)

def _analyze_stmts(stmts, locals_set, V):
    """Analyze top-level statements for read/write sets, outputs, side effects, and slice safety.
    Fails closed (safe=False) if any unrecognized function/helper call appears, or if an
    assignment's destination is not one the write patterns below capture (a subscript that
    holds a subscript, say), because its write set would be missing from the slice."""
    info = []
    v_call_re = re.compile(r'\b' + re.escape(V) + r'\w*\s*\(')
    assign_op = r'(?:[+\-*/%&|^]|<<|>>)?=(?!=)'
    for s in stmts:
        # Reject V3 slicing if a statement calls another V<top> helper (could mutate state invisibly)
        if v_call_re.search(s):
            return None, False
        is_out = bool(re.search(r'\bVL_ASSIGN_S[IWQ]', s))
        is_se = bool(_SIDE_EFFECT_RE.search(s))
        w = set()
        captured = set()
        for m in re.finditer(r'(?:vlSelfRef\.|vlSymsp->)(\w+)(?:\.\w+)?(?:\[[^\]]*\])*\s*' + assign_op, s):
            w.add(m.group(1))
            captured.add(m.end())
        for m in re.finditer(r'(?:\+\+|--)\s*(?:vlSelfRef\.|vlSymsp->)(\w+)|(?:vlSelfRef\.|vlSymsp->)(\w+)(?:\.\w+)?(?:\[[^\]]*\])*\s*(?:\+\+|--)', s):
            w.add(m.group(1) or m.group(2))
        for m in re.finditer(r'(?:vlSelfRef\.|vlSymsp->)(\w+)\.data\(\)', s):
            w.add(m.group(1))
        for m in re.finditer(r'(?:[(,=?:]\s*)&(?!&)\s*(?:vlSelfRef\.|vlSymsp->)(\w+)', s):
            w.add(m.group(1))
        for m in re.finditer(r'\b(__V\w+|_a2c_actl_\d+|_a2c_s_\d+)(?:\[[^\]]*\])*\s*' + assign_op, s):
            if m.group(1) in locals_set:
                w.add(m.group(1))
                captured.add(m.end())
        masked = _LITERAL_OR_COMMENT_RE.sub(lambda mm: ' ' * len(mm.group(0)), s)
        if any(m.end() not in captured for m in _ASSIGN_OP_RE.finditer(masked)):
            return None, False
        # Validate EVERY function/macro call explicitly: check mutating helpers FIRST, then pure allowlist, else fail closed.
        for fn_name, args in _iter_func_calls(s):
            matched_mut = False
            for pat, dst_idxs in _MUTATE_ARG_IDX:
                if pat.match(fn_name):
                    if max(dst_idxs) >= len(args):
                        return None, False
                    # VL_ASSIGN_S* writes an sc_out port (already tracked via is_out)
                    if not re.match(r'^VL_ASSIGN_S[IWQ]', fn_name):
                        for dst_idx in dst_idxs:
                            w |= _extract_var_from_expr(args[dst_idx], locals_set)
                    matched_mut = True
                    break
            if matched_mut:
                continue
            if _PURE_VL_RE.match(fn_name):
                continue
            # Fail closed on any unrecognized helper/function call
            return None, False
        r = set(re.findall(r'(?:vlSelfRef\.|vlSymsp->)(\w+)', s))
        for lv in re.findall(r'\b(__V\w+|_a2c_actl_\d+|_a2c_s_\d+)\b', s):
            if lv in locals_set:
                r.add(lv)
        info.append((s, is_out, is_se, w, r, s.count('\n')))
    return info, True

def _backward_slice(info, extra_roots=None, keep_se=True):
    extra_roots = extra_roots or set()
    needed_vars = set(extra_roots)
    needed_idx = set()
    for i, (s, is_out, is_se, w, r, ln) in enumerate(info):
        if is_out or (keep_se and is_se) or (w & extra_roots):
            needed_idx.add(i)
            needed_vars |= r
    changed = True
    while changed:
        changed = False
        for i in range(len(info) - 1, -1, -1):
            if i in needed_idx:
                continue
            s, is_out, is_se, w, r, ln = info[i]
            if w & needed_vars:
                needed_idx.add(i)
                needed_vars |= r
                changed = True
    return needed_idx, needed_vars

def _build_sliced_fn(V, new_name, prolog, info, needed_idx, instrument_se=False):
    body = ''.join(info[i][0] for i in sorted(needed_idx))
    se_ok = True
    if instrument_se:
        se_total = len(_SIDE_EFFECT_RE.findall(body))
        if se_total > 0:
            body, n_sub = _SIDE_EFFECT_STMT_RE.subn(r'\1vlSelfRef.__a2cSideEffect = 1U;\n\1\2', body)
            if n_sub != se_total:
                se_ok = False
    used_locals = set(re.findall(r'\b(__V\w+|_a2c_actl_\d+)\b', body))
    new_prolog_lines = []
    in_locals = False
    for line in prolog.splitlines(True):
        if '// Locals' in line:
            in_locals = True
            new_prolog_lines.append(line)
            continue
        if '// Body' in line:
            in_locals = False
            new_prolog_lines.append(line)
            continue
        if in_locals:
            lm = re.search(r'\b(__V\w+)\b', line)
            if lm and lm.group(1) not in used_locals:
                continue
        am = re.search(r'\b(_a2c_actl_\d+)\s*=', line)
        if am and am.group(1) not in used_locals:
            continue
        new_prolog_lines.append(line)
    p_txt = ''.join(new_prolog_lines)
    p_txt = re.sub(
        r'VL_DBG_MSGF\("\+\s+\w+\\n"\)',
        lambda _: 'VL_DBG_MSGF("+    %s___024root__%s\\n")' % (V, new_name),
        p_txt
    )
    return 'void %s___024root__%s(%s___024root* vlSelf) {%s%s}\n' % (V, new_name, V, p_txt, body), se_ok

def _is_quiesce_safe_call(name, V):
    """A call quiescence may skip on an unchanged edge: one of the design's own functions (walked
    in turn), a recorded side effect, or a Verilator helper known to touch only its arguments."""
    return (name.startswith(V) or bool(_SIDE_EFFECT_NAME_RE.match(name)) or bool(_PURE_VL_RE.match(name))
            or any(pat.match(name) for pat, _ in _MUTATE_ARG_IDX))

def _check_quiesce_purity(V, texts, nba_call_names):
    """Transitively walk every function reachable from _eval_nba.
    Returns (ok, root_fn_names_with_se, sub_fn_entries_with_se, combined_bodies).
    Rejects quiescence if any reachable function is missing, contains non-idempotent
    time/random queries outside VL_WRITEF_NX/VL_SFORMAT_NX messages, or calls anything
    _is_quiesce_safe_call() does not know, such as VL_PRINTF_MT or a C function from $c."""
    visited = set()
    work = list(nba_call_names)
    v_call_re = re.compile(r'\b(' + re.escape(V) + r'\w+)\s*\(')
    combined = []
    se_fns = []  # (filepath, fn_name, is_root)
    while work:
        fn = work.pop(0)
        if fn in visited:
            continue
        visited.add(fn)
        if '____Vdpiimwrap_' in fn:
            # DPI call itself is tracked as a side effect at its call site
            continue
        f, res = _find_fn_in_texts(texts, fn)
        if res is None:
            return False, [], ''
        body = res[3]
        combined.append(body)
        # Check for non-idempotent time/random sources outside format/writef strings
        stripped = _strip_writef_sformat_calls(body)
        if _NON_IDEMPOTENT_RE.search(stripped):
            return False, [], ''
        if not all(_is_quiesce_safe_call(name, V) for name, _ in _iter_func_calls(_strip_debug_and_comments(body))):
            return False, [], ''
        if _SIDE_EFFECT_RE.search(body):
            is_root = fn.startswith(V + '___024root__')
            se_fns.append((f, fn, is_root))
        for callee in v_call_re.findall(body):
            if callee not in visited and callee != fn:
                work.append(callee)
    return True, se_fns, '\n'.join(combined)

def _is_pod_type(typ):
    """Recursively verify a Verilator member type is pure POD (no std::string, VlQueue, pointers, etc.)."""
    t = re.sub(r'/\*.*?\*/', '', typ).strip()
    if '*' in t or 'sc_core::' in t:
        return False
    if t in ('CData', 'SData', 'IData', 'QData', 'float', 'double'):
        return True
    if re.fullmatch(r'VlWide<\s*\d+\s*>', t):
        return True
    if t.startswith('VlUnpacked<') and t.endswith('>'):
        inner = t[len('VlUnpacked<'):-1].strip()
        # Split on last top-level comma (element type, array size)
        depth = 0
        split_at = -1
        for i, ch in enumerate(inner):
            if ch == '<': depth += 1
            elif ch == '>': depth -= 1
            elif ch == ',' and depth == 0: split_at = i
        if split_at < 0:
            return False
        elem = inner[:split_at].strip()
        cnt = inner[split_at + 1:].strip()
        return bool(re.fullmatch(r'\d+', cnt)) and _is_pod_type(elem)
    return False

def _is_pod_decl(line):
    """Verify a member declaration line is `<pod_type> <ident>;`."""
    l = re.sub(r'/\*.*?\*/', '', line).strip()
    m = re.fullmatch(r'(.+?)\s+([A-Za-z_]\w*)\s*(?:=\s*[^;]+)?;', l)
    if not m:
        return False
    return _is_pod_type(m.group(1))

def _is_known_nonstate_member(line):
    """Verify a post-POD member in TOP is strictly a known Verilator trigger/trace/SC-port member."""
    l = re.sub(r'/\*.*?\*/', '', line).strip()
    if re.fullmatch(r'VlTriggerVec<\s*\d+\s*>\s+__V\w+;', l):
        return True
    if re.fullmatch(r'VlUnpacked<\s*QData\s*,\s*\d+\s*>\s+__V(?:stl|ico|act|nba|obs)Triggered;', l):
        return True
    if re.fullmatch(r'VlUnpacked<\s*CData\s*,\s*\d+\s*>\s+__Vm_traceActivity;', l):
        return True
    if re.fullmatch(r'sc_core::sc_(?:in|out|inout)<.+>\s+[A-Za-z_]\w*;', l):
        return True
    if re.fullmatch(r'(?:CData|IData|QData)\s+__V(?:stl|ico|act|nba|obs)\w*;', l):
        return True
    return False

def _check_pod_root_and_subcells(mdir, V, combined_nba_bodies, nba_calls_lines):
    """Verify ALL of TOP's design-specific state is contiguous pure POD (recursively validating
    VlUnpacked elements and rejecting any unrecognized mutable state), and verify ALL touched
    TOP__* subcells resolve to final standard-layout pure-POD classes."""
    rh_path = os.path.join(mdir, V + '___024root.h')
    sh_path = os.path.join(mdir, V + '__Syms.h')
    if not os.path.exists(rh_path) or not os.path.exists(sh_path):
        return False, None, []
    rh = open(rh_path).read()
    m = re.search(r'(// DESIGN SPECIFIC STATE\n)(.*?)(// INTERNAL VARIABLES)', rh, re.S)
    if not m:
        return False, None, []
    sec = m.group(2)
    lines = sec.splitlines(True)
    pod_end_idx = None
    pod_end_in_anon = False
    seen_pod = False
    in_anon_struct = False
    for idx, raw in enumerate(lines):
        l = re.sub(r'/\*.*?\*/', '', raw).strip()
        if not l or l.startswith('//'):
            continue
        if l.startswith('struct '):
            if in_anon_struct:
                return False, None, []
            in_anon_struct = True
            continue
        if l == '};':
            if not in_anon_struct:
                return False, None, []
            in_anon_struct = False
            continue
        is_nonstate = _is_known_nonstate_member(l)
        is_pod = (not is_nonstate) and _is_pod_decl(l)
        if is_pod:
            if pod_end_idx is not None:
                return False, None, []  # non-contiguous POD
            seen_pod = True
        elif is_nonstate:
            if seen_pod and pod_end_idx is None:
                pod_end_idx = idx
                pod_end_in_anon = in_anon_struct
        else:
            # Unrecognized member (e.g. std::string, VlQueue, VlClassRef): unsafe to snapshot
            return False, None, []
    if not seen_pod or pod_end_idx is None or in_anon_struct:
        return False, None, []

    sh = open(sh_path).read()
    sub_types = {name: typ for typ, name in re.findall(r'^\s*(V\w+)\s+(TOP__\w+);', sh, re.M)}
    raw_touched = sorted(set(re.findall(r'(?<!_)\b(TOP__\w+)\b', combined_nba_bodies + '\n' + '\n'.join(nba_calls_lines))))
    # Reject quiescence if ANY referenced TOP__* subcell cannot be resolved in __Syms.h
    for sub in raw_touched:
        if sub not in sub_types:
            return False, None, []
    state_subs = []  # list of (sub_member_name, sub_cpp_type)
    for sub in raw_touched:
        sub_type = sub_types[sub]
        sub_h = os.path.join(mdir, sub_type + '.h')
        if not os.path.exists(sub_h):
            return False, None, []
        st = open(sub_h).read()
        if 'vlSymsp;' not in st:
            return False, None, []
        # Verify final class with no inheritance, no virtual methods, and only public POD state before INTERNAL VARIABLES
        if not re.search(r'\bclass\s+(?:alignas\([^)]+\)\s+)?' + re.escape(sub_type) + r'\s+final\s*\{', st):
            return False, None, []
        if re.search(r'\bvirtual\b', st):
            return False, None, []
        sm = re.search(r'// DESIGN SPECIFIC STATE\n(.*?)// INTERNAL VARIABLES', st, re.S)
        if not sm:
            if '// DESIGN SPECIFIC STATE' in st:
                return False, None, []
            m_pub = re.search(r'\bpublic:\s*\n(.*?)// INTERNAL VARIABLES', st, re.S)
            if not m_pub:
                return False, None, []
            extra = [re.sub(r'/\*.*?\*/', '', r).strip() for r in m_pub.group(1).splitlines()]
            if any(l and not l.startswith('//') for l in extra):
                return False, None, []
            continue
        if re.search(r'\b(?:private|protected)\s*:', st[:sm.end()]):
            return False, None, []
        for raw in sm.group(1).splitlines():
            l = re.sub(r'/\*.*?\*/', '', raw).strip()
            if not l or l.startswith('//'):
                continue
            if not _is_pod_decl(l):
                return False, None, []
        state_subs.append((sub, sub_type))

    if pod_end_in_anon:
        mid_marker = '    };\n    char __a2cStateEnd;\n    CData/*0:0*/ __a2cSideEffect = 0;\n    struct {\n'
    else:
        mid_marker = '    char __a2cStateEnd;\n    CData/*0:0*/ __a2cSideEffect = 0;\n'
    new_sec = (
        '    char __a2cStateBeg;\n'
        + ''.join(lines[:pod_end_idx])
        + mid_marker
        + ''.join(lines[pod_end_idx:])
    )
    new_rh = rh[:m.start(2)] + new_sec + rh[m.end(2):]
    return True, (rh_path, new_rh), state_subs

def _instrument_side_effects(texts_copy, se_fns):
    """Instrument EVERY side-effecting call in reachable NBA functions so quiescence
    never suppresses assertions/displays/file-IO/DPI. Rejects quiescence if ANY match
    cannot be instrumented."""
    out = dict(texts_copy)
    for f, fn_name, is_root in se_fns:
        txt = out[f]
        res = _extract_fn(txt, fn_name)
        if res is None:
            return False, texts_copy
        _, body_start, body_end, body = res
        flag_stmt = 'vlSelfRef.__a2cSideEffect = 1U;' if is_root else 'vlSymsp->TOP.__a2cSideEffect = 1U;'
        if not is_root and 'vlSymsp' not in body:
            return False, texts_copy
        total_se = len(_SIDE_EFFECT_RE.findall(body))
        new_body, n_sub = _SIDE_EFFECT_STMT_RE.subn(r'\1' + flag_stmt + r'\n\1\2', body)
        if total_se == 0 or n_sub != total_se:
            # At least one side effect was not at statement head (e.g. inline inside an expression):
            # cannot safely instrument without changing control flow, so reject quiescence.
            return False, texts_copy
        out[f] = txt[:body_start] + new_body + txt[body_end:]
    return True, out

def _parse_if_stmt(st):
    """Parse `if (COND) { THEN }` or `if (COND) { THEN } else { ELSE }` with balanced delimiters.
    Returns (cond, then_body, else_body_or_None) or None."""
    if not st.startswith('if'):
        return None
    mi = re.match(r'if\s*\(', st)
    if not mi:
        return None
    d = 0; p = mi.end() - 1
    while p < len(st):
        if st[p] == '(': d += 1
        elif st[p] == ')':
            d -= 1
            if d == 0: break
        p += 1
    if d != 0:
        return None
    cond = st[mi.end():p]
    rest = st[p + 1:].lstrip()
    if not rest.startswith('{'):
        return None
    bd = 0; bp = 0
    while bp < len(rest):
        if rest[bp] == '{': bd += 1
        elif rest[bp] == '}':
            bd -= 1
            if bd == 0: break
        bp += 1
    if bd != 0:
        return None
    then_body = rest[1:bp]
    tail = rest[bp + 1:].strip()
    if not tail:
        return cond, then_body, None
    me = re.match(r'else\s*\{', tail)
    if not me:
        return None
    erest = tail[me.end() - 1:]
    bd = 0; ep = 0
    while ep < len(erest):
        if erest[ep] == '{': bd += 1
        elif erest[ep] == '}':
            bd -= 1
            if bd == 0: break
        ep += 1
    if bd != 0 or erest[ep + 1:].strip():
        return None
    return cond, then_body, erest[1:ep]

def _must_def_before_use(stmts, var, vpat):
    """Sound path-sensitive check: returns (safe, must_defined) where:
    - safe=True iff on EVERY control-flow path through stmts, var is unconditionally
      assigned before any read of var;
    - must_defined=True iff EVERY path through stmts unconditionally defines var."""
    defined = False
    for idx, s in enumerate(stmts):
        if not re.search(vpat, s):
            continue
        if defined:
            continue
        st = s.lstrip()
        # Unconditional pure assignment `vlSelfRef.VAR = RHS;` (no self-read on RHS)
        if not re.match(r'(?:if|for|while|switch|do|\{)\b', st):
            mm = re.match(r'vlSelfRef\.' + re.escape(var) + r'\s*=\s*([^=].*);\s*$', st, re.S)
            if mm and not re.search(vpat, mm.group(1)):
                defined = True
                continue
            return False, False
        # Nested bare block `{ ... }`
        if st.startswith('{') and st.rstrip().endswith('}'):
            inner = _split_top_stmts(st.rstrip()[1:-1])
            ok, mdef = _must_def_before_use(inner, var, vpat)
            if not ok:
                return False, False
            if mdef:
                defined = True
            continue
        # Structured `if (COND) { THEN } [else { ELSE }]`
        parsed = _parse_if_stmt(st)
        if parsed is None:
            return False, False
        cond, then_body, else_body = parsed
        if re.search(vpat, cond):
            return False, False
        t_ok, t_def = _must_def_before_use(_split_top_stmts(then_body), var, vpat)
        if not t_ok:
            return False, False
        if else_body is not None:
            e_ok, e_def = _must_def_before_use(_split_top_stmts(else_body), var, vpat)
            if not e_ok:
                return False, False
            if t_def and e_def:
                defined = True
        else:
            # Without an else branch, var is NOT must-defined after this if;
            # subsequent statements may only read var if they first unconditionally write it
            # (which continuing with defined=False enforces automatically!).
            pass
    return True, defined

def _uncond_top_level_outs(fn_body):
    """Return set of sc_out port names unconditionally written at brace depth 0 in fn_body."""
    bidx = fn_body.find('// Body\n')
    body = fn_body[bidx + len('// Body\n'):] if bidx >= 0 else fn_body
    outs = set()
    for s in _split_top_stmts(body):
        st = s.lstrip()
        if re.match(r'(?:if|for|while|switch|do|\{)\b', st):
            continue
        mm = re.fullmatch(r'VL_ASSIGN_S\w+\([^,]+,\s*vlSelfRef\.(\w+),[^;]+\);', st.strip(), re.S)
        if mm:
            outs.add(mm.group(1))
    return outs

def _ico_held_members(info, locals_set):
    """Members whose value carries from one ico pass to the next, as a latch's does: read before
    their first write, read by their own first write, or written under a condition that does not
    assign them on every path. Deferring such a write to the clock edge replays it with the last
    input values only, so a value stored by an earlier input change is lost."""
    written = set()
    for x in info:
        written |= x[3] - locals_set
    touched = set()
    held = set()
    for s, _, _, w, r, _ in info:
        ctrl = re.match(r'(?:if|for|while|switch|do|\{)\b', s.lstrip())
        for var in sorted((r & written) - touched - held):
            vpat = r'(?:vlSelfRef\.|vlSymsp->)' + re.escape(var) + r'\b'
            if var not in w:
                held.add(var)
            elif ctrl:
                ok, mdef = _must_def_before_use([s], var, vpat)
                if not (ok and mdef):
                    held.add(var)
            elif len(re.findall(vpat, s)) > 1:
                held.add(var)
        touched |= w
    return held

_PURE_SE_STMT_RE = re.compile(
    r'^([ \t]+)((?:VL_WRITEF_NX|VL_FWRITEF_NX|VL_STOP_MT|VL_FINISH_MT|VL_FATAL_MT)\()',
    re.M,
)

def _wrap_ico_se_stmt(stmt, wrap_fn):
    """Wrap every pure read-only side-effect leaf statement (display/assert/stop/finish/fatal)
    inside an ico0 statement using wrap_fn(call_stmt). Returns None (fail closed) if ANY
    side effect is non-read-only or not at statement head."""
    total_se = len(_SIDE_EFFECT_RE.findall(stmt))
    if total_se == 0:
        return stmt
    out = []
    pos = 0
    n_guarded = 0
    n = len(stmt)
    for m in _PURE_SE_STMT_RE.finditer(stmt):
        start = m.start(2)
        if start < pos:
            return None
        # Scan from '(' to the terminating ';' at paren/brace depth 0
        i = m.end(2) - 1
        d = 0
        bd = 0
        in_str = None
        semi = -1
        while i < n:
            ch = stmt[i]
            if in_str is not None:
                if ch == '\\':
                    i += 2
                    continue
                if ch == in_str:
                    in_str = None
            else:
                if ch in ('"', "'"):
                    in_str = ch
                elif ch == '(':
                    d += 1
                elif ch == ')':
                    d -= 1
                    if d < 0:
                        return None
                elif ch == '{':
                    bd += 1
                elif ch == '}':
                    bd -= 1
                    if bd < 0:
                        return None
                elif ch == ';' and d == 0 and bd == 0:
                    semi = i
                    break
            i += 1
        if semi < 0:
            return None
        call_stmt = stmt[start:semi + 1]
        if len(_SIDE_EFFECT_RE.findall(call_stmt)) != 1:
            return None
        out.append(stmt[pos:start])
        out.append(wrap_fn(call_stmt))
        pos = semi + 1
        n_guarded += 1
    if n_guarded != total_se:
        return None
    out.append(stmt[pos:])
    return ''.join(out)

def _guard_ico_se_stmt(stmt):
    """Guard every pure read-only side-effect leaf statement inside an ico0 statement with
    `{ if (_a2cInChg) { ... } }` while preserving all state/output assignments."""
    return _wrap_ico_se_stmt(stmt, lambda cs: '{ if (_a2cInChg) { ' + cs + ' } }')

def _hit_ico_se_stmt(stmt):
    """Instrument every pure read-only side-effect leaf statement inside _a2c_ico_se to set
    `_a2cSeHit = true;` so Verilated::endOfEval is called only when a side effect fires."""
    return _wrap_ico_se_stmt(stmt, lambda cs: '{ _a2cSeHit = true; ' + cs + ' }')

def _strip_ico_se_stmt(stmt):
    """Strip pure read-only side-effect leaf statements from a compound statement retained in
    _a2c_ico_out for its output dependency, preventing double-execution with _a2c_ico_se (H19)."""
    return _wrap_ico_se_stmt(stmt, lambda _: '{}')

def _scan_balanced(s, idx, open_ch, close_ch):
    """Return index of matching close_ch for open_ch at s[idx], or -1."""
    n = len(s)
    if idx >= n or s[idx] != open_ch:
        return -1
    depth = 0
    i = idx
    in_str = None
    while i < n:
        ch = s[i]
        if in_str is not None:
            if ch == '\\':
                i += 2
                continue
            if ch == in_str:
                in_str = None
        else:
            if ch in ('"', "'"):
                in_str = ch
            elif ch == '/' and i + 1 < n and s[i + 1] == '/':
                nl = s.find('\n', i + 2)
                i = n if nl < 0 else nl
                continue
            elif ch == '/' and i + 1 < n and s[i + 1] == '*':
                end = s.find('*/', i + 2)
                if end < 0:
                    return -1
                i = end + 2
                continue
            elif ch == open_ch:
                depth += 1
            elif ch == close_ch:
                depth -= 1
                if depth == 0:
                    return i
        i += 1
    return -1

def _skip_ws(s, i):
    n = len(s)
    while i < n and s[i] in ' \t\r\n':
        i += 1
    return i

def _parse_if_chain(stmt):
    """Parse a clean `if (...) { ... } [else if (...) { ... }]* [else { ... }]` statement.
    Returns list of (cond_str_or_None, body_inner_str) or None if not a clean brace-delimited if-chain."""
    n = len(stmt)
    i = _skip_ws(stmt, 0)
    if not stmt[i:].startswith('if') or (i + 2 < n and (stmt[i + 2].isalnum() or stmt[i + 2] == '_')):
        return None
    branches = []
    while True:
        i = _skip_ws(stmt, i + 2)
        if i >= n or stmt[i] != '(':
            return None
        cp = _scan_balanced(stmt, i, '(', ')')
        if cp < 0:
            return None
        cond = stmt[i:cp + 1]
        i = _skip_ws(stmt, cp + 1)
        if i >= n or stmt[i] != '{':
            return None
        cb = _scan_balanced(stmt, i, '{', '}')
        if cb < 0:
            return None
        branches.append((cond, stmt[i + 1:cb]))
        i = _skip_ws(stmt, cb + 1)
        if i >= n:
            return branches
        if not stmt[i:].startswith('else') or (i + 4 < n and (stmt[i + 4].isalnum() or stmt[i + 4] == '_')):
            return None
        i = _skip_ws(stmt, i + 4)
        if stmt[i:].startswith('if') and (i + 2 >= n or not (stmt[i + 2].isalnum() or stmt[i + 2] == '_')):
            continue
        if i < n and stmt[i] == '{':
            cb2 = _scan_balanced(stmt, i, '{', '}')
            if cb2 < 0:
                return None
            branches.append((None, stmt[i + 1:cb2]))
            i = _skip_ws(stmt, cb2 + 1)
            return branches if i >= n else None
        return None

def _prune_to_se_only(stmt, l0, V):
    """Prune pure non-SE branches/assignments out of a compound `if/else` ico0 statement so
    _a2c_ico_se executes only the side-effect checks and their true dependencies.
    Fail-safe: returns stmt unchanged if any construct isn't a clean brace-delimited if-chain."""
    if not _SIDE_EFFECT_RE.search(stmt):
        return ''
    st = stmt.strip()
    if st.startswith('{') and _scan_balanced(st, 0, '{', '}') == len(st) - 1:
        inner = _prune_block_to_se(st[1:-1], l0, V)
        return ('{\n' + inner + '}\n') if inner else ''
    branches = _parse_if_chain(stmt)
    if branches is None:
        return stmt
    if any(cond and _SIDE_EFFECT_RE.search(cond) for cond, _ in branches):
        return stmt
    pruned_branches = [(cond, _prune_block_to_se(body, l0, V)) for cond, body in branches]
    # Drop trailing empty else/else-if branches (earlier empty if/else-if conditions are kept
    # with empty `{}` bodies to preserve exact mutual-exclusion semantics for later SE branches).
    while pruned_branches and not pruned_branches[-1][1]:
        pruned_branches.pop()
    if not pruned_branches:
        return ''
    parts = []
    for idx, (cond, body) in enumerate(pruned_branches):
        prefix = '    if ' if idx == 0 else (' else if ' if cond is not None else ' else ')
        if cond is not None:
            parts.append(prefix + cond + ' {\n' + body + '    }' if body else prefix + cond + ' {}')
        else:
            parts.append(prefix + '{\n' + body + '    }')
    return ''.join(parts) + '\n'

def _prune_block_to_se(inner, l0, V):
    """Prune a `{ ... }` block body to statements with side effects plus any earlier statements
    in the same block that write a variable read by a kept statement. Uses a monotonic fixpoint
    over unprunable SE statements so writes inside an earlier nested SE statement that are live
    for a later SE statement in the same block are never discarded (H20)."""
    if not _SIDE_EFFECT_RE.search(inner):
        return ''
    subs = _split_top_stmts(inner)
    if not subs:
        return inner
    orig_writes = []
    is_se_flags = []
    for sub in subs:
        is_se = bool(_SIDE_EFFECT_RE.search(sub))
        is_se_flags.append(is_se)
        if is_se:
            oi, ok = _analyze_stmts([sub], l0, V)
            if not ok:
                return inner
            orig_writes.append(oi[0][3])
        else:
            orig_writes.append(set())

    unprunable = set()
    while True:
        pruned = []
        for idx, sub in enumerate(subs):
            if is_se_flags[idx]:
                pruned.append((True, sub if idx in unprunable else _prune_to_se_only(sub, l0, V)))
            else:
                pruned.append((False, sub))
        # Backward slice within this block so local/member temps (including V1-sunk std::string _a2c_s_*)
        # written or declared earlier in the block remain intact.
        keep = [flag for flag, _ in pruned]
        needed = set()
        newly_unprunable = set()
        for i in range(len(pruned) - 1, -1, -1):
            is_kept, txt = pruned[i]
            info_one, ok = _analyze_stmts([txt], l0, V)
            if is_kept:
                if not ok:
                    return inner
                if i not in unprunable and (orig_writes[i] & needed):
                    newly_unprunable.add(i)
                needed |= info_one[0][4]
            elif needed:
                m_decl = re.match(r'\s*std::string\s+(_a2c_s_\d+)\s*;\s*$', txt)
                if m_decl and m_decl.group(1) in needed:
                    keep[i] = True
                    continue
                if not ok:
                    keep[i] = True
                    needed |= set(re.findall(r'\bvlSelfRef\.(\w+)', txt)) | (set(re.findall(r'\b(\w+)\b', txt)) & l0)
                else:
                    _, _, _, w, r, _ = info_one[0]
                    if w & needed:
                        keep[i] = True
                        needed |= r
        if not newly_unprunable:
            return ''.join(txt for k, (_, txt) in zip(keep, pruned) if k)
        unprunable |= newly_unprunable

_ICO_SE_UNSTABLE_RE = re.compile(
    r'\b(?:VL_TIME\w*|sc_time_stamp|VL_RAND\w*|VL_URAND\w*|VL_SRAND\w*|VL_SCOPED_RAND\w*|vl_rand\w*|timeInc)\b|->\s*time\s*\('
)

def _extract_ico_se_assert_ctls(ico_se_fn):
    """Verify predicate stability of _a2c_ico_se outside void display calls (H21).
    Strips ONLY void VL_WRITEF_NX/VL_FWRITEF_NX display calls (never value-returning
    VL_SFORMATF_N_NX or VL_SFORMAT_NX so formatted timestamps cannot hide time-dependent
    predicates). Returns sorted list of constant contextp()->assertCtlGet(...)/assertOn()
    expressions to track at runtime, or None if the predicate depends on time/randomness
    or any untracked mutable VerilatedContext state."""
    stripped = _strip_writef_sformat_calls(ico_se_fn, re.compile(r'\bVL_F?WRITEF_NX\s*\('))
    if _ICO_SE_UNSTABLE_RE.search(stripped):
        return None
    ctls = set()
    # Scan every _vm_contextp__->method(...) call in stripped
    for m in re.finditer(r'_vm_contextp__->(\w+)\s*\(', stripped):
        meth = m.group(1)
        if meth not in ('assertCtlGet', 'assertOn'):
            return None
        paren_pos = m.end() - 1
        close = _scan_balanced(stripped, paren_pos, '(', ')')
        if close < 0:
            return None
        args_str = stripped[paren_pos + 1:close].strip()
        if meth == 'assertOn':
            if args_str:
                return None
            ctls.add('contextp()->assertOn()')
        else:
            # Allow only constant expressions (enums/identifiers/ints/operators), no vlSelf/locals/derefs
            if re.search(r'\b(?:vlSelf\w*|vlSymsp|__V\w+|_a2c\w*)\b|->|\.|\[', args_str):
                return None
            if not re.fullmatch(r'[A-Za-z0-9_:, \t\n|&~()+-]+', args_str):
                return None
            ctls.add('contextp()->assertCtlGet(' + re.sub(r'\s+', ' ', args_str) + ')')
    if len(ctls) > 64:
        return None
    return sorted(ctls)

_TERM_RANK = {'none': 0, 'stop_maybe': 1, 'stop_uncond': 2, 'fatal': 3}

def _classify_ico_se_termination(stmt):
    """Classify the strongest runtime termination guarantee of every SE in stmt (H21):
      - 'fatal': every SE ends with VL_FATAL_MT (unconditional exit/abort)
      - 'stop_uncond': every SE ends with VL_FATAL_MT or 4-arg VL_STOP_MT(..., false)
        (terminates iff VerilatedContext::fatalOnError() is true)
      - 'stop_maybe': every SE ends with VL_FATAL_MT or VL_STOP_MT(...) (maybe defaults to true;
        terminates iff fatalOnError() && errorLimit() <= 1)
      - 'none': at least one SE may continue execution ($display, warning, $finish, etc.)"""
    if not _SIDE_EFFECT_RE.search(stmt):
        return 'none'
    calls = []
    n = len(stmt)
    for m in _PURE_SE_STMT_RE.finditer(stmt):
        start = m.start(2)
        fn = m.group(2)[:-1]
        paren_pos = m.end(2) - 1
        i = paren_pos
        d = bd = 0
        in_str = None
        close_paren = -1
        semi = -1
        while i < n:
            ch = stmt[i]
            if in_str is not None:
                if ch == '\\':
                    i += 2
                    continue
                if ch == in_str:
                    in_str = None
            else:
                if ch in ('"', "'"):
                    in_str = ch
                elif ch == '(':
                    d += 1
                elif ch == ')':
                    d -= 1
                    if d == 0 and close_paren < 0:
                        close_paren = i
                elif ch == '{':
                    bd += 1
                elif ch == '}':
                    bd -= 1
                elif ch == ';' and d == 0 and bd == 0:
                    semi = i
                    break
            i += 1
        if semi < 0 or close_paren < 0:
            return 'none'
        args = _split_call_args(stmt[paren_pos + 1:close_paren])
        calls.append((fn, start, semi + 1, args))
    if len(calls) != len(_SIDE_EFFECT_RE.findall(stmt)):
        return 'none'
    weakest = 'fatal'
    for idx, (fn, _, end_p, args) in enumerate(calls):
        if fn == 'VL_FATAL_MT':
            cls = 'fatal'
        elif fn == 'VL_STOP_MT':
            # VL_STOP_MT(filename, linenum, hier, maybe=true): only explicit 4th arg false/0 ignores errorLimit
            if len(args) >= 4 and args[3].strip() in ('false', '0', '0U'):
                cls = 'stop_uncond'
            else:
                cls = 'stop_maybe'
        elif fn in ('VL_WRITEF_NX', 'VL_FWRITEF_NX', 'VL_WARNING_MT'):
            if idx + 1 >= len(calls):
                return 'none'
            nxt_fn, nxt_start, _, _ = calls[idx + 1]
            if nxt_fn not in ('VL_STOP_MT', 'VL_FATAL_MT') or stmt[end_p:nxt_start].strip() not in ('', '}'):
                return 'none'
            continue
        else:
            return 'none'
        if _TERM_RANK[cls] < _TERM_RANK[weakest]:
            weakest = cls
    return weakest

def _build_ico_se_fn(V, prolog, i0, l0):
    """Build bool V___024root___a2c_ico_se(V___024root* vlSelf) executing ONLY the pruned
    combinational side effects in ico0 and their minimal backward slice. Propagates live-after
    dependencies via a fixpoint over unprunable SE statements so no write needed by a later SE
    is ever discarded (H20). Returns (fn_src, se_vars, term_class) or (None, set(), 'none')."""
    unprunable = set()
    while True:
        se_txt = {}
        se_reads = {}
        for idx, (s, is_out, is_se, w, r, ln) in enumerate(i0):
            if not is_se:
                continue
            if idx in unprunable:
                ps, p_reads = s, r
            else:
                ps = _prune_to_se_only(s, l0, V)
                pinfo, pok = _analyze_stmts([ps], l0, V)
                if not pok:
                    ps, p_reads = s, r
                else:
                    p_reads = pinfo[0][4]
            se_txt[idx] = ps
            se_reads[idx] = p_reads
        # Single backward pass computes exact live-after variables for every statement in i0
        keep = set(se_txt.keys())
        needed = set()
        newly_unprunable = set()
        for idx in range(len(i0) - 1, -1, -1):
            if idx in se_txt:
                if idx not in unprunable and (i0[idx][3] & needed):
                    newly_unprunable.add(idx)
                needed |= se_reads[idx]
            elif i0[idx][3] & needed:
                keep.add(idx)
                needed |= i0[idx][4]
        if not newly_unprunable:
            break
        unprunable |= newly_unprunable

    term_class = 'fatal'
    se_hit = {}
    for idx, ps in se_txt.items():
        cls = _classify_ico_se_termination(ps)
        if _TERM_RANK[cls] < _TERM_RANK[term_class]:
            term_class = cls
        hit_ps = _hit_ico_se_stmt(ps)
        if hit_ps is None:
            return None, set(), 'none'
        se_hit[idx] = hit_ps
    body = ''.join(se_hit[idx] if idx in se_hit else i0[idx][0] for idx in sorted(keep))
    used_locals = set(re.findall(r'\b(__V\w+|_a2c_actl_\d+)\b', body))
    new_prolog_lines = []
    in_locals = False
    for line in prolog.splitlines(True):
        if '// Locals' in line:
            in_locals = True
            new_prolog_lines.append(line)
            new_prolog_lines.append('    bool _a2cSeHit = false;\n')
            continue
        if '// Body' in line:
            in_locals = False
            new_prolog_lines.append(line)
            continue
        if in_locals:
            lm = re.search(r'\b(__V\w+)\b', line)
            if lm and lm.group(1) not in used_locals:
                continue
        am = re.search(r'\b(_a2c_actl_\d+)\s*=', line)
        if am and am.group(1) not in used_locals:
            continue
        new_prolog_lines.append(line)
    p_txt = ''.join(new_prolog_lines)
    p_txt = re.sub(
        r'VL_DBG_MSGF\("\+\s+\w+\\n"\)',
        lambda _: 'VL_DBG_MSGF("+    %s___024root___a2c_ico_se\\n")' % V,
        p_txt, count=1,
    )
    if 'bool _a2cSeHit = false;' not in p_txt:
        p_txt = p_txt.replace('// Body\n', '    bool _a2cSeHit = false;\n    // Body\n', 1)
    hdr = '\nbool %s___024root___a2c_ico_se(%s___024root* vlSelf) {\n' % (V, V)
    return hdr + p_txt + body + '    return _a2cSeHit;\n}\n', needed, term_class

def _build_fast_nba_prep(V, prolog, info, ext_used, rh_txt, overwritten_outs):
    """Build a localized, dead-output-stripped _a2c_ico_prep_core from _ico_sequent__TOP__0.
    Every localized variable is proven never referenced anywhere outside _ico_sequent__TOP__0
    and unconditionally written before any read in every execution path."""
    scalar_types = {}
    for mm in re.finditer(r'^\s*(CData|SData|IData|QData)(?:/\*[^*]*\*/)?\s+(\w+);\s*$', rh_txt, re.M):
        scalar_types[mm.group(2)] = mm.group(1)
    array_types = {}
    for mm in re.finditer(r'^\s*(VlWide<(\d+)>)(?:/\*[^*]*\*/)?\s+(\w+);\s*$', rh_txt, re.M):
        n = int(mm.group(2))
        if 1 <= n <= 16:
            array_types[mm.group(3)] = (mm.group(1), n)
    for mm in re.finditer(r'^\s*(VlUnpacked<(?:CData|SData|IData|QData)(?:/\*[^*]*\*/)?,\s*(\d+)>)\s+(\w+);\s*$', rh_txt, re.M):
        n = int(mm.group(2))
        if 1 <= n <= 32:
            array_types[mm.group(3)] = (mm.group(1), n)

    # Strip ONLY top-level unconditional single VL_ASSIGN_S* statements targeting an
    # output that is unconditionally overwritten at top level in nba0 or _a2c_nba_out.
    # Guard pure combinational side-effect statements with `if (_a2cInChg)` so they run
    # only when inputs changed (matching stock Verilator's ico gate) and never double-fire
    # on !inChg clock edges.
    kept_stmts = []
    stripped_outs = 0
    for s, is_out, is_se, w, r, ln in info:
        if is_out and not is_se and len(w) == 0:
            st = s.lstrip()
            if not re.match(r'(?:if|for|while|switch|do|\{)\b', st):
                mm = re.fullmatch(r'VL_ASSIGN_S\w+\([^,]+,\s*vlSelfRef\.(\w+),[^;]+\);', st.strip(), re.S)
                if mm and mm.group(1) in overwritten_outs:
                    stripped_outs += 1
                    continue
        if is_se:
            guarded = _guard_ico_se_stmt(s)
            if guarded is None:
                return None, 0, 0
            s = guarded
        kept_stmts.append((s, is_out, is_se, w, r, ln))

    # Pass 1: scalar POD vars whose first mention is a top-level unconditional pure write,
    # and small VlWide/VlUnpacked arrays whose every index 0..N-1 is unconditionally written
    # at top level before any read.
    seen_any = set()
    localizable = {}
    localizable_arr = {}
    arr_written = {}
    arr_poisoned = set()
    for s, is_out, is_se, w, r, ln in kept_stmts:
        st = s.lstrip()
        is_uncond = not re.match(r'(?:if|for|while|switch|do|\{)\b', st)
        if is_uncond:
            mm = re.match(r'vlSelfRef\.(\w+)\s*=\s*([^=].*);\s*$', st, re.S)
            if mm:
                var, rhs = mm.group(1), mm.group(2)
                if (var in scalar_types and var not in seen_any and var not in ext_used
                        and not var.startswith('__V') and not re.search(r'\bvlSelfRef\.' + re.escape(var) + r'\b', rhs)):
                    localizable[var] = scalar_types[var]
            else:
                ma = re.match(r'vlSelfRef\.(\w+)\[(\d+)U?\]\s*=\s*([^=].*);\s*$', st, re.S)
                if ma:
                    var, idx_s, rhs = ma.group(1), ma.group(2), ma.group(3)
                    if (var in array_types and var not in ext_used and var not in arr_poisoned
                            and not var.startswith('__V') and not re.search(r'\bvlSelfRef\.' + re.escape(var) + r'\b', rhs)):
                        idx_i = int(idx_s)
                        cpp_t, n_el = array_types[var]
                        if 0 <= idx_i < n_el:
                            ws = arr_written.setdefault(var, set())
                            ws.add(idx_i)
                            if len(ws) == n_el:
                                localizable_arr[var] = cpp_t
                            for v in re.findall(r'\bvlSelfRef\.(\w+)', rhs):
                                seen_any.add(v)
                                if v in array_types and v not in localizable_arr:
                                    arr_poisoned.add(v)
                            continue
        for v in re.findall(r'\bvlSelfRef\.(\w+)', s):
            seen_any.add(v)
            if v in array_types and v not in localizable_arr:
                arr_poisoned.add(v)

    # Pass 2: sound path-sensitive must-def-before-use check for block-local scalar POD vars
    # (including __Vfunc_* / *__Vle[mf]Call_* temporaries) never in ext_used.
    body_scan = ''.join(x[0] for x in kept_stmts)
    cand_block_scalars = set()
    for var in set(re.findall(r'\bvlSelfRef\.(\w+)\b', body_scan)):
        if var in scalar_types and var not in localizable and var not in ext_used:
            if not var.startswith('__V') or var.startswith('__Vfunc_') or '__Vle' in var:
                cand_block_scalars.add(var)
    if cand_block_scalars:
        kept_raw = [x[0] for x in kept_stmts]
        for var in sorted(cand_block_scalars):
            vpat = r'\bvlSelfRef\.' + re.escape(var) + r'\b'
            ok, _ = _must_def_before_use(kept_raw, var, vpat)
            if ok:
                localizable[var] = scalar_types[var]

    body = body_scan
    local_decls = []
    all_loc = sorted(set(localizable) | set(localizable_arr))
    if all_loc:
        pat = re.compile(r'\bvlSelfRef\.(' + '|'.join(re.escape(v) for v in all_loc) + r')\b')
        body = pat.sub(lambda mm: '_a2cL_' + mm.group(1), body)
        for v in sorted(localizable):
            local_decls.append('    %s _a2cL_%s = 0;\n' % (localizable[v], v))
        for v in sorted(localizable_arr):
            local_decls.append('    %s _a2cL_%s;\n' % (localizable_arr[v], v))

    used_locals = set(re.findall(r'\b(__V\w+|_a2c_actl_\d+)\b', body))
    new_prolog_lines = []
    in_locals = False
    for line in prolog.splitlines(True):
        if '// Locals' in line:
            in_locals = True
            new_prolog_lines.append(line)
            new_prolog_lines.extend(local_decls)
            continue
        if '// Body' in line:
            in_locals = False
            new_prolog_lines.append(line)
            continue
        if in_locals:
            lm = re.search(r'\b(__V\w+)\b', line)
            if lm and lm.group(1) not in used_locals:
                continue
        am = re.search(r'\b(_a2c_actl_\d+)\s*=', line)
        if am and am.group(1) not in used_locals:
            continue
        new_prolog_lines.append(line)
    if '// Locals' not in prolog and local_decls:
        p_txt = ''.join(new_prolog_lines).replace('// Body\n', '// Locals\n' + ''.join(local_decls) + '// Body\n', 1)
    else:
        p_txt = ''.join(new_prolog_lines)
    p_txt = re.sub(
        r'VL_DBG_MSGF\("\+\s+\w+\\n"\)',
        lambda _: 'VL_DBG_MSGF("+    %s___024root___a2c_ico_prep_core\\n")' % V,
        p_txt
    )
    fn_code = 'static void %s___024root___a2c_ico_prep_core(%s___024root* vlSelf, bool _a2cInChg) {\n    (void)_a2cInChg;%s%s}\n' % (V, V, p_txt, body)
    return fn_code, len(all_loc), stripped_outs

_ASSERT_CTL_READ_RE = re.compile(r'vlSymsp->_vm_contextp__->assert(?:CtlGet|OnGet)\([^()]*\)')

def _quiesce_assert_ctls(bodies):
    """Assertion-control reads in the NBA functions. A quiescent DUT skips its NBA, so a new value
    of any of them (Verilated::assertOn(true), say) has to end quiescence. None when a read has a
    form the pattern does not match."""
    exprs = _ASSERT_CTL_READ_RE.findall(bodies)
    if len(exprs) != len(re.findall(r'\bassert(?:CtlGet|OnGet)\s*\(', bodies)):
        return None
    return sorted(set(exprs))

def _emit_ctl_def(V, ctls):
    if not ctls:
        return ''
    save = ''.join('    a2cQuiesceCtl[%d] = %s;\n' % (i, e) for i, e in enumerate(ctls))
    same = ' &&\n           '.join('a2cQuiesceCtl[%d] == %s' % (i, e) for i, e in enumerate(ctls))
    return ('void %s::a2cCtlSave() {\n%s}\n'
            'bool %s::a2cCtlSame() const {\n    return %s;\n}\n') % (V, save, V, same)

def _ctl_members(ctls):
    if not ctls:
        return []
    return ['    uint32_t a2cQuiesceCtl[%d] = {};' % len(ctls),
            '    void a2cCtlSave();',
            '    bool a2cCtlSame() const;']

def _emit_sleep_init(clk_port, ctls):
    """Registers the DUT with its clock's sleep record. Nothing wakes a sleeping clock when
    assertion control changes, so a DUT whose NBA reads it keeps its clock awake."""
    sig = 'dynamic_cast<const sc_core::sc_interface*>(%s.get_interface())' % clk_port
    if ctls:
        return '        bfmDirectFall::blockSleep(%s);\n' % sig
    return ('        if (a2cFastActive && a2cCanQuiesce) {\n'
            '            bfmDirectFall::registerDut(%s, &a2cQuiescent, &a2cFallOn);\n'
            '            a2cClkRec = bfmDirectFall::find(%s);\n'
            '        } else {\n'
            '            bfmDirectFall::blockSleep(%s);\n'
            '        }\n') % (sig, sig, sig)

# A non-clock input change ends quiescence. A sleeping clock delivers no edge to report it, so
# eval_step wakes the clock here.
_WAKE_CLOCK = '            if (a2cClkRec && a2cClkRec->sleeping) a2cClkRec->wake();\n'

def _emit_snap_def(V, state_subs):
    """Emit UB-free snapshot/compare helpers using uintptr_t for TOP and offsetof + static_assert for POD subcells."""
    copy_lines = [
        '    const unsigned char* p0 = reinterpret_cast<const unsigned char*>(&vlSymsp->TOP.__a2cStateBeg);',
        '    const size_t n0 = static_cast<size_t>(reinterpret_cast<std::uintptr_t>(&vlSymsp->TOP.__a2cStateEnd)'
        ' - reinterpret_cast<std::uintptr_t>(&vlSymsp->TOP.__a2cStateBeg));',
    ]
    total_expr = ['n0']
    asserts = []
    for idx, (sub, sub_type) in enumerate(state_subs, 1):
        asserts.append('    static_assert(std::is_standard_layout_v<%s>, "subcell must be standard-layout");' % sub_type)
        copy_lines.append('    const unsigned char* p%d = reinterpret_cast<const unsigned char*>(&vlSymsp->%s);' % (idx, sub))
        copy_lines.append('    const size_t n%d = offsetof(%s, vlSymsp);' % (idx, sub_type))
        total_expr.append('n%d' % idx)
    snap_body = list(asserts) + list(copy_lines) + [
        '    const size_t tot = %s;' % ' + '.join(total_expr),
        '    if (a2cSnap.size() != tot) a2cSnap.resize(tot);',
        '    unsigned char* dst = a2cSnap.data();',
    ] + ['    std::memcpy(dst, p%d, n%d); dst += n%d;' % (i, i, i) for i in range(len(state_subs) + 1)]
    cmp_body = list(copy_lines) + [
        '    const unsigned char* src = a2cSnap.data();',
    ] + ['    if (std::memcmp(src, p%d, n%d) != 0) return false; src += n%d;' % (i, i, i) for i in range(len(state_subs) + 1)] + ['    return true;']
    return (
        'void %s::a2cSnapshotState() {\n%s\n}\n'
        'bool %s::a2cStateUnchanged() const {\n%s\n}\n'
    ) % (V, '\n'.join(snap_body), V, '\n'.join(cmp_body))

def _patch_quiesce_only(mdir, V, h_in, c_in, r0_path, texts_in, clk_port, others):
    """Fallback V4-only fast eval (quiescence skip + direct eval_step) when V3 OUT_CONE split does not apply.
    Staged atomically: returns untouched originals on any failure."""
    r0 = texts_in[r0_path]
    eico = _extract_fn(r0, V + '___024root___eval_ico')
    enba = _extract_fn(r0, V + '___024root___eval_nba')
    if not (eico and enba):
        return h_in, c_in, texts_in, None, 'no fast-eval (missing eval_ico/eval_nba)'
    # Prove _eval_ico converges in one iteration (only bit 0 driven by firstIteration)
    # and _eval_nba dispatches solely on bit 0 of __VnbaTriggered.
    if _verify_ico_convergence_shape(eico[3], V) is None:
        return h_in, c_in, texts_in, None, 'no fast-eval (non-standard ico trigger/convergence)'
    nba_parsed = _parse_single_trigger_calls(enba[3], '__VnbaTriggered', V)
    if not nba_parsed:
        return h_in, c_in, texts_in, None, 'no fast-eval (non-standard nba trigger dispatch)'

    nba_calls = [x[0] for x in nba_parsed]
    nba_fn_names = [x[1] for x in nba_parsed]
    pure_ok, se_fns, combined_bodies = _check_quiesce_purity(V, texts_in, nba_fn_names)
    if not pure_ok:
        return h_in, c_in, texts_in, None, 'no fast-eval (non-idempotent or unresolved nba callee)'
    can_quiesce, rh_patch, state_subs = _check_pod_root_and_subcells(mdir, V, combined_bodies, nba_calls)
    if not can_quiesce:
        return h_in, c_in, texts_in, None, 'no fast-eval (non-POD state)'
    ctls = _quiesce_assert_ctls(combined_bodies)
    if ctls is None:
        return h_in, c_in, texts_in, None, 'no fast-eval (unparsed assertion-control read)'

    ok_se, texts_new = _instrument_side_effects(texts_in, se_fns)
    if not ok_se:
        return h_in, c_in, texts_in, None, 'no fast-eval (uninstrumentable side effect)'

    anchor = 'bool %s___024root___eval_nba(%s___024root* vlSelf);\n' % (V, V)
    old_step = (
        'void %s::eval_step() {\n'
        '    VL_DEBUG_IF(VL_DBG_MSGF("+++++TOP Evaluate %s::eval_step\\n"); );\n'
        '    m_evalLoop.eval();\n'
        '}\n'
    ) % (V, V)
    beo_old = '    void before_end_of_elaboration() override {\n'
    if anchor not in c_in or old_step not in c_in or beo_old not in h_in or ('    SC_CTOR(%s);' % V) not in h_in:
        return h_in, c_in, texts_in, None, 'no fast-eval (missing anchor)'

    r0_new = texts_new[r0_path]
    nba_direct_fn = (
        '\nvoid %s___024root___a2c_nba_direct(%s___024root* vlSelf) {\n'
        '    %s__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;\n'
        '    vlSelf->__a2cSideEffect = 0U;\n'
        '    %s\n'
        '}\n'
    ) % (V, V, V, '\n    '.join(nba_calls))
    texts_new[r0_path] = r0_new + '\n// a2c quiesce-only helper (vl_ico_gate.py)\n' + nba_direct_fn

    c = c_in.replace(anchor, anchor + 'void %s___024root___a2c_nba_direct(%s___024root* vlSelf);\n' % (V, V), 1)
    snap_def = _emit_snap_def(V, state_subs) + _emit_ctl_def(V, ctls)
    new_step = snap_def + (
        'void %s::eval_step() {\n'
        '    VL_DEBUG_IF(VL_DBG_MSGF("+++++TOP Evaluate %s::eval_step\\n"); );\n'
        '    if (VL_LIKELY(a2cFastActive)) {\n'
        '        const sc_dt::uint64 now = sc_core::sc_get_curr_simcontext()->change_stamp();\n'
        '        const bool clkRise = (*a2cStamp_%s == now) && (a2cClkVal ? *a2cClkVal : %s.read());\n'
        '        if (!clkRise) {\n'
        '            a2cQuiescent = false;\n'
        + _WAKE_CLOCK +
        '            %s___024root___eval_ico(&(vlSymsp->TOP), 1U);\n'
        '            return;\n'
        '        }\n'
        '        const bool inChg = a2cOtherInputsChanged(now);\n'
        '        if (inChg) {\n'
        '            a2cQuiescent = false;\n'
        '            %s___024root___eval_ico(&(vlSymsp->TOP), 1U);\n'
        '        } else if (a2cQuiescent) {\n'
        + ('            if (a2cCtlSame()) return;\n'
           '            a2cQuiescent = false;\n' if ctls else '            return;\n') +
        '        }\n'
        '        if (!inChg && a2cCanQuiesce) {\n'
        '            a2cSnapshotState();\n'
        '            %s___024root___a2c_nba_direct(&(vlSymsp->TOP));\n'
        '            if (!vlSymsp->TOP.__a2cSideEffect && a2cStateUnchanged()) {\n'
        '                a2cQuiescent = true;\n'
        + ('                a2cCtlSave();\n' if ctls else '') +
        '                return;\n'
        '            }\n'
        '        } else {\n'
        '            %s___024root___a2c_nba_direct(&(vlSymsp->TOP));\n'
        '        }\n'
        '        if (VL_UNLIKELY(vlSymsp->TOP.__a2cSideEffect)) {\n'
        '            Verilated::endOfEval(vlSymsp->__Vm_evalMsgQp);\n'
        '        }\n'
        '        return;\n'
        '    }\n'
        '    m_evalLoop.eval();\n'
        '    if (!a2cInitDone) {\n'
        '        a2cInitDone = true;\n'
        '        if (a2cIcoFirst) (void)a2cInputsChanged();\n'
        '        {\n'
        '            const auto *_clkIf = %s.get_interface();\n'
        '            if (_clkIf && (typeid(*_clkIf) == typeid(sc_core::sc_signal<bool>) || typeid(*_clkIf) == typeid(a2c_clock_signal))) {\n'
        '                a2cClkVal = &(%s.read());\n'
        '            }\n'
        '        }\n'
        '        a2cInitStampArrays();\n'
        '        a2cFastActive = a2cGated && !a2cFallOn && !a2cNoFastEval;\n'
        '%s'
        '    }\n'
        '}\n'
    ) % (V, V, clk_port, clk_port, V, V, V, V, clk_port, clk_port, _emit_sleep_init(clk_port, ctls))
    c = c.replace(old_step, new_step, 1)
    for inc in ('#include <cstddef>\n', '#include <cstdint>\n', '#include <cstring>\n', '#include <type_traits>\n', '#include <typeinfo>\n', '#include "bfmClockEdge.h"\n'):
        if inc not in c:
            c = c.replace('#include <cstdio>\n', '#include <cstdio>\n' + inc, 1)

    fast_mem = [
        '    // a2c quiescence skip (vl_ico_gate.py)',
        '    bool a2cInitDone = false;',
        '    bool a2cFastActive = false;',
        '    bool a2cNoFastEval = false;',
        '    bool a2cCanQuiesce = true;',
        '    bool a2cQuiescent = false;',
        '    const bool *a2cClkVal = nullptr;',
        '    const sc_dt::uint64 *a2cOtherStamps[%d] = {};' % max(1, len(others)),
        '    void a2cInitStampArrays() {',
    ]
    for idx, p in enumerate(others):
        fast_mem.append('        a2cOtherStamps[%d] = a2cStamp_%s;' % (idx, p))
    fast_mem.append('    }')
    if others:
        fast_mem.extend([
            '    bool a2cOtherInputsChanged(sc_dt::uint64 now) const {',
            '        for (int i = 0; i < %d; ++i) {' % len(others),
            '            if (*a2cOtherStamps[i] == now) return true;',
            '        }',
            '        return false;',
            '    }',
        ])
    else:
        fast_mem.append('    bool a2cOtherInputsChanged(sc_dt::uint64) const { return false; }')
    fast_mem.extend([
        '    std::vector<unsigned char> a2cSnap;',
        '    void a2cSnapshotState();',
        '    bool a2cStateUnchanged() const;',
        '    bfmDirectFallRec *a2cClkRec = nullptr;',
    ] + _ctl_members(ctls))
    beo_add = (
        '        a2cNoFastEval = a2cEnvOn("A2C_VL_NO_FAST_EVAL");\n'
        '        if (a2cEnvOn("A2C_VL_NO_QUIESCE")) a2cCanQuiesce = false;\n'
    )
    h = h_in.replace(beo_old, beo_old + beo_add, 1)
    k = h.find('    SC_CTOR(%s);' % V)
    h = h[:k] + '\n'.join(fast_mem) + '\n' + h[k:]
    if '#include <vector>' not in h:
        h = h.replace('#include <cstdio>\n', '#include <cstdio>\n#include <vector>\n', 1)
    h = h.replace('#include <cstdio>\n', '#include <cstdio>\nstruct bfmDirectFallRec;\n', 1)
    return h, c, texts_new, rh_patch, 'quiesce-only (quiesce=yes[%d subs]%s)' % (len(state_subs), ', no sleep (assertion control)' if ctls else '')

def _patch_fast_eval(mdir, V, h_in, c_in, r0_path, files, texts_in, clk_port, others):
    """Add V3 (Deferred NBA_CONE / OUT_CONE split) and V4 (Adaptive Flop Quiescence Skip).
    Staged atomically: on any rejected invariant, falls back cleanly to _patch_quiesce_only."""
    # Verify no fast cpp file other than r0_path contains VL_ASSIGN_S*
    for f in files:
        bn = os.path.basename(f)
        if f == r0_path or 'Slow' in bn or '__Trace__' in bn:
            continue
        if re.search(r'\bVL_ASSIGN_S[IWQ]', texts_in[f]):
            return _patch_quiesce_only(mdir, V, h_in, c_in, r0_path, texts_in, clk_port, others)

    r0 = texts_in[r0_path]
    eico = _extract_fn(r0, V + '___024root___eval_ico')
    enba = _extract_fn(r0, V + '___024root___eval_nba')
    ico0 = _extract_fn(r0, V + '___024root___ico_sequent__TOP__0')
    nba0 = _extract_fn(r0, V + '___024root___nba_sequent__TOP__0')
    if not (eico and enba and ico0 and nba0):
        return _patch_quiesce_only(mdir, V, h_in, c_in, r0_path, texts_in, clk_port, others)

    ico_parsed = _parse_single_trigger_calls(eico[3], '__VicoTriggered', V)
    nba_parsed = _parse_single_trigger_calls(enba[3], '__VnbaTriggered', V)
    if not (ico_parsed and nba_parsed):
        return _patch_quiesce_only(mdir, V, h_in, c_in, r0_path, texts_in, clk_port, others)

    ico_calls = [x[0] for x in ico_parsed]
    ico_fn_names = [x[1] for x in ico_parsed]
    nba_calls = [x[0] for x in nba_parsed]
    nba_fn_names = [x[1] for x in nba_parsed]

    # ico_calls must start with _ico_sequent__TOP__0, and none of ico_calls[1:] may write sc_out or call DPI
    if ico_fn_names[0] != V + '___024root___ico_sequent__TOP__0':
        return _patch_quiesce_only(mdir, V, h_in, c_in, r0_path, texts_in, clk_port, others)
    for fn_name in ico_fn_names[1:]:
        _, fres = _find_fn_in_texts(texts_in, fn_name)
        if fres is None or re.search(r'\bVL_ASSIGN_S[IWQ]', fres[3]) or '____Vdpiimwrap_' in fres[3] or _SIDE_EFFECT_RE.search(fres[3]):
            return _patch_quiesce_only(mdir, V, h_in, c_in, r0_path, texts_in, clk_port, others)

    # Split nba_calls into flop-update prefix and post-comb suffix
    nba_flop_calls = []
    nba_flop_names = []
    nba_post_calls = []
    nba_post_names = []
    seen_post = False
    for call, fn_name, _ in nba_parsed:
        if fn_name == V + '___024root___nba_sequent__TOP__1' or '_ico_sequent' in fn_name:
            seen_post = True
        if not seen_post:
            nba_flop_calls.append(call)
            nba_flop_names.append(fn_name)
        else:
            nba_post_calls.append(call)
            nba_post_names.append(fn_name)
    if (V + '___024root___nba_sequent__TOP__0') not in nba_flop_names:
        return _patch_quiesce_only(mdir, V, h_in, c_in, r0_path, texts_in, clk_port, others)

    # Validate post-NBA call shape strictly:
    # Must be empty, [nba1], ico_calls[1:], or [nba1] + ico_calls[1:] (no unrecognized post-NBA calls or nba2).
    ico_tail = ico_calls[1:]
    nba1_call = V + '___024root___nba_sequent__TOP__1(vlSelf);'
    valid_post = (
        nba_post_calls == []
        or nba_post_calls == [nba1_call]
        or nba_post_calls == ico_tail
        or nba_post_calls == [nba1_call] + ico_tail
    )
    if not valid_post:
        return _patch_quiesce_only(mdir, V, h_in, c_in, r0_path, texts_in, clk_port, others)

    # Slice OUT_CONE_ICO from _ico_sequent__TOP__0
    b0 = ico0[3].find('// Body\n')
    if b0 < 0:
        return _patch_quiesce_only(mdir, V, h_in, c_in, r0_path, texts_in, clk_port, others)
    p0, s0_txt = ico0[3][:b0 + len('// Body\n')], ico0[3][b0 + len('// Body\n'):]
    l0 = set(re.findall(r'\b(__V\w+)\b', p0)) | set(re.findall(r'\b(_a2c_(?:actl|s)_\d+)\b', s0_txt))
    s0 = _split_top_stmts(s0_txt)
    i0, safe0 = _analyze_stmts(s0, l0, V)
    if not safe0:
        return _patch_quiesce_only(mdir, V, h_in, c_in, r0_path, texts_in, clk_port, others)
    ico_info, ico_locals = list(i0), set(l0)
    for fn_name in ico_fn_names[1:]:
        fres = _find_fn_in_texts(texts_in, fn_name)[1]
        bk = fres[3].find('// Body\n')
        if bk < 0:
            return h_in, c_in, texts_in, None, 'no fast-eval (no body marker in %s)' % fn_name
        pk, sk_txt = fres[3][:bk], fres[3][bk + len('// Body\n'):]
        lk = set(re.findall(r'\b(__V\w+)\b', pk)) | set(re.findall(r'\b(_a2c_(?:actl|s)_\d+)\b', sk_txt))
        ik, safek = _analyze_stmts(_split_top_stmts(sk_txt), lk, V)
        if not safek:
            return h_in, c_in, texts_in, None, 'no fast-eval (unanalyzable %s)' % fn_name
        ico_info += ik
        ico_locals |= lk
    held = _ico_held_members(ico_info, ico_locals)
    if held:
        return h_in, c_in, texts_in, None, 'no fast-eval (ico holds state in %d members, first %s)' % (len(held), min(held))
    # Slice pure outputs into _a2c_ico_out (keep_se=False so unrelated next-state if/else trees
    # containing assertions do NOT bloat _a2c_ico_out), and build a separate pruned _a2c_ico_se
    # for combinational side effects so mid-cycle transient pulses fire at their exact timestamp
    # without double-firing on clkRise (where _a2c_nba_prep guards SEs with edgeInChg).
    has_ico_se = any(x[2] for x in i0)
    idx0, vars0 = _backward_slice(i0, keep_se=False)
    w0_out = set()
    for i in idx0:
        w0_out |= i0[i][3]
    ico_se_fn = ''
    se_vars = set()
    ico_se_term = 'none'
    assert_ctl_exprs = []
    if has_ico_se:
        ico_se_fn, se_vars, ico_se_term = _build_ico_se_fn(V, p0, i0, l0)
        if ico_se_fn is None:
            return _patch_quiesce_only(mdir, V, h_in, c_in, r0_path, texts_in, clk_port, others)
        if ico_se_term != 'none':
            ctls = _extract_ico_se_assert_ctls(ico_se_fn)
            if ctls is None:
                ico_se_term = 'none'
            else:
                assert_ctl_exprs = ctls
    ext_reads = ((vars0 | se_vars) - l0) - w0_out
    # Sound out_ins: ANY non-clock sc_in port appearing anywhere in the pure output backward slice
    out_ins = [p for p in others if p in vars0]
    se_ins = [p for p in others if p in se_vars] if ico_se_term != 'none' else list(others)

    # Check quiescence eligibility across ALL reachable NBA functions
    pure_ok, se_fns, combined_bodies = _check_quiesce_purity(V, texts_in, nba_fn_names)
    can_quiesce, rh_patch, state_subs = (
        _check_pod_root_and_subcells(mdir, V, combined_bodies, nba_calls) if pure_ok else (False, None, [])
    )
    ctls = _quiesce_assert_ctls(combined_bodies) if can_quiesce else []
    if ctls is None:
        can_quiesce, rh_patch, state_subs, ctls = False, None, [], []
    texts_new = dict(texts_in)
    if can_quiesce:
        # Instrument side effects in nba_flop_names (nba1 side effects are instrumented inside _a2c_nba_out)
        flop_se_fns = [x for x in se_fns if x[1] != V + '___024root___nba_sequent__TOP__1']
        ok_se, texts_new = _instrument_side_effects(texts_new, flop_se_fns)
        if not ok_se:
            can_quiesce, rh_patch, state_subs = False, None, []
            texts_new = dict(texts_in)

    # Slice OUT_CONE_NBA from _nba_sequent__TOP__1 (MUST resolve if present in nba_post_calls)
    nba1 = None
    has_nba_out = False
    nba_out_fn = ''
    nba1_tot_ln, nba1_out_ln = 0, 0
    if nba1_call in nba_post_calls:
        nba1 = _extract_fn(r0, V + '___024root___nba_sequent__TOP__1')
        if nba1 is None:
            return _patch_quiesce_only(mdir, V, h_in, c_in, r0_path, texts_in, clk_port, others)
        if '____Vdpiimwrap_' in nba1[3]:
            return _patch_quiesce_only(mdir, V, h_in, c_in, r0_path, texts_in, clk_port, others)
        b1 = nba1[3].find('// Body\n')
        if b1 < 0:
            return _patch_quiesce_only(mdir, V, h_in, c_in, r0_path, texts_in, clk_port, others)
        p1, s1_txt = nba1[3][:b1 + len('// Body\n')], nba1[3][b1 + len('// Body\n'):]
        l1 = set(re.findall(r'\b(__V\w+)\b', p1)) | set(re.findall(r'\b(_a2c_(?:actl|s)_\d+)\b', s1_txt))
        s1 = _split_top_stmts(s1_txt)
        i1, safe1 = _analyze_stmts(s1, l1, V)
        if not safe1:
            return _patch_quiesce_only(mdir, V, h_in, c_in, r0_path, texts_in, clk_port, others)
        w0_all = set()
        for _, _, _, w, _, _ in i0:
            w0_all |= (w - l0)
        w1_all = set()
        for _, _, _, w, _, _ in i1:
            w1_all |= (w - l1)
        flop_only_delta = w1_all - w0_all
        # Keep outputs, ext_reads, flop_only_delta, AND ALL side-effect/assertion statements in nba1 unconditionally.
        idx1, _ = _backward_slice(i1, ext_reads | flop_only_delta, keep_se=True)
        nba1_tot_ln = sum(x[5] for x in i1)
        nba1_out_ln = sum(i1[i][5] for i in idx1)
        if idx1:
            has_nba_out = True
            nba_out_fn, nba1_se_ok = _build_sliced_fn(V, '_a2c_nba_out', p1, i1, idx1, instrument_se=can_quiesce)
            if can_quiesce and not nba1_se_ok:
                can_quiesce, rh_patch, state_subs = False, None, []
                texts_new = dict(texts_in)
                nba_out_fn, _ = _build_sliced_fn(V, '_a2c_nba_out', p1, i1, idx1, instrument_se=False)

    ico0_tot_ln = sum(x[5] for x in i0)
    ico0_out_ln = sum(i0[i][5] for i in idx0)
    has_ico_out = len(idx0) > 0
    if has_ico_out and has_ico_se and any(i0[i][2] for i in idx0):
        # H19: strip pure SE leaves from compound statements kept in _a2c_ico_out for output
        # dependencies so _a2c_ico_out never double-executes side effects owned by _a2c_ico_se.
        i0_out = []
        for idx_i, entry in enumerate(i0):
            if idx_i in idx0 and entry[2]:
                stripped = _strip_ico_se_stmt(entry[0])
                if stripped is None:
                    return _patch_quiesce_only(mdir, V, h_in, c_in, r0_path, texts_in, clk_port, others)
                i0_out.append((stripped, entry[1], False, entry[3], entry[4], entry[5]))
            else:
                i0_out.append(entry)
    else:
        i0_out = i0
    ico_out_fn = _build_sliced_fn(V, '_a2c_ico_out', p0, i0_out, idx0)[0] if has_ico_out else ''

    # Validate anchors in h_in and c_in before building code
    anchor = 'bool %s___024root___eval_nba(%s___024root* vlSelf);\n' % (V, V)
    old_step = (
        'void %s::eval_step() {\n'
        '    VL_DEBUG_IF(VL_DBG_MSGF("+++++TOP Evaluate %s::eval_step\\n"); );\n'
        '    m_evalLoop.eval();\n'
        '}\n'
    ) % (V, V)
    beo_old = '    void before_end_of_elaboration() override {\n'
    if anchor not in c_in or old_step not in c_in or beo_old not in h_in or ('    SC_CTOR(%s);' % V) not in h_in:
        return h_in, c_in, texts_in, None, 'no fast-eval (missing anchor)'

    # Build localized, dead-output-stripped _a2c_ico_prep_core for large ico0 (> 200 lines).
    # Scan ALL of r0 OUTSIDE ico0 PLUS all other non-Slow/non-Trace files PLUS sliced fns for ext_used.
    prep_core_fn = ''
    n_loc, n_strip = 0, 0
    prep_calls = list(ico_calls)
    rh_path = os.path.join(mdir, V + '___024root.h')
    if (ico0_tot_ln > 200 or has_ico_se) and os.path.exists(rh_path):
        rh_txt = open(rh_path).read()
        # Exclude ico0 and nba1 (neither runs once a2cFastActive is true; _a2c_ico_out and
        # _a2c_nba_out are included below instead) while scanning every other function in r0.
        excl = [ico0] + ([nba1] if nba1 else [])
        excl.sort(key=lambda x: x[0])
        parts = []
        cur_p = 0
        for fn_s, _, fn_e, _ in excl:
            parts.append(r0[cur_p:fn_s])
            cur_p = fn_e
        parts.append(r0[cur_p:])
        r0_outside = '\n'.join(parts)
        other_fast_txt = r0_outside + '\n' + '\n'.join(
            texts_in[f] for f in files
            if f != r0_path and 'Slow' not in os.path.basename(f) and '__Trace__' not in os.path.basename(f)
        ) + '\n' + ico_out_fn + '\n' + ico_se_fn + '\n' + nba_out_fn
        ext_used = set(re.findall(r'\bvlSelfRef\.(\w+)', other_fast_txt))
        overwritten_outs = _uncond_top_level_outs(nba0[3]) | _uncond_top_level_outs(nba_out_fn)
        prep_core_fn, n_loc, n_strip = _build_fast_nba_prep(
            V, p0, i0, ext_used, rh_txt, overwritten_outs
        )
        if prep_core_fn is None:
            return _patch_quiesce_only(mdir, V, h_in, c_in, r0_path, texts_in, clk_port, others)
        if n_loc > 0 or n_strip > 0 or has_ico_se:
            prep_calls = [
                call.replace('_ico_sequent__TOP__0(vlSelf)', '_a2c_ico_prep_core(vlSelf, _a2cInChg)') for call in ico_calls
            ]
        else:
            prep_core_fn = ''
    if has_ico_se and (not prep_core_fn or not any('_a2c_ico_prep_core(vlSelf, _a2cInChg)' in call for call in prep_calls)):
        return _patch_quiesce_only(mdir, V, h_in, c_in, r0_path, texts_in, clk_port, others)

    # Emit helper functions at end of r0
    prep_fn = (
        '\nvoid %s___024root___a2c_nba_prep(%s___024root* vlSelf, bool _a2cInChg) {\n'
        '    (void)_a2cInChg;\n'
        '    %s__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;\n'
        '    %s\n'
        '}\n'
    ) % (V, V, V, '\n    '.join(prep_calls))

    flops_fn = (
        '\nvoid %s___024root___a2c_nba_flops(%s___024root* vlSelf) {\n'
        '    %s__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;\n'
        '%s'
        '    %s\n'
        '}\n'
    ) % (V, V, V, '    vlSelf->__a2cSideEffect = 0U;\n' if can_quiesce else '', '\n    '.join(nba_flop_calls))

    texts_new[r0_path] = (
        texts_new[r0_path]
        + '\n// a2c fast-eval helpers (vl_ico_gate.py)\n'
        + ico_out_fn + ico_se_fn + nba_out_fn + prep_core_fn + prep_fn + flops_fn
    )

    decls = [
        'void %s___024root___a2c_nba_prep(%s___024root* vlSelf, bool _a2cInChg);' % (V, V),
        'void %s___024root___a2c_nba_flops(%s___024root* vlSelf);' % (V, V),
    ]
    if has_ico_out:
        decls.append('void %s___024root___a2c_ico_out(%s___024root* vlSelf);' % (V, V))
    if has_ico_se:
        decls.append('bool %s___024root___a2c_ico_se(%s___024root* vlSelf);' % (V, V))
    if has_nba_out:
        decls.append('void %s___024root___a2c_nba_out(%s___024root* vlSelf);' % (V, V))

    c = c_in.replace(anchor, anchor + '\n'.join(decls) + '\n', 1)

    snap_decl = ''
    snap_def = ''
    if can_quiesce:
        snap_decl = (
            '    std::vector<unsigned char> a2cSnap;\n'
            '    void a2cSnapshotState();\n'
            '    bool a2cStateUnchanged() const;\n'
        )
        snap_def = _emit_snap_def(V, state_subs) + _emit_ctl_def(V, ctls)

    ico_out_call = (
        '            if (a2cOutInputsChanged(now)) {\n'
        '                %s___024root___a2c_ico_out(&(vlSymsp->TOP));\n'
        '            }\n' % V
    ) if (has_ico_out and out_ins) else ''
    _term_exprs = {
        'stop_uncond': 'vlSymsp->_vm_contextp__->fatalOnError()',
        'stop_maybe': '(vlSymsp->_vm_contextp__->fatalOnError() && vlSymsp->_vm_contextp__->errorLimit() <= 1)',
    }
    if has_ico_se:
        if ico_se_term == 'fatal':
            if others:
                ico_out_call += (
                    '            if (a2cOtherInputsChanged(now) && a2cSeTriggerOnIn(now, true) && VL_UNLIKELY(%s___024root___a2c_ico_se(&(vlSymsp->TOP)))) {\n'
                    '                Verilated::endOfEval(vlSymsp->__Vm_evalMsgQp);\n'
                    '            }\n' % V
                )
        elif ico_se_term in _term_exprs:
            if others:
                ico_out_call += (
                    '            if (a2cOtherInputsChanged(now) && a2cSeTriggerOnIn(now, %s) && VL_UNLIKELY(%s___024root___a2c_ico_se(&(vlSymsp->TOP)))) {\n'
                    '                Verilated::endOfEval(vlSymsp->__Vm_evalMsgQp);\n'
                    '            }\n' % (_term_exprs[ico_se_term], V)
                )
        elif others:
            ico_out_call += (
                '            if (a2cOtherInputsChanged(now) && VL_UNLIKELY(%s___024root___a2c_ico_se(&(vlSymsp->TOP)))) {\n'
                '                Verilated::endOfEval(vlSymsp->__Vm_evalMsgQp);\n'
                '            }\n' % V
            )
    nba_out_call = ('        %s___024root___a2c_nba_out(&(vlSymsp->TOP));\n' % V) if has_nba_out else ''

    if can_quiesce:
        quiesce_block = (
            '        if (!inChg && a2cCanQuiesce) {\n'
            '            a2cSnapshotState();\n'
            '            %s___024root___a2c_nba_flops(&(vlSymsp->TOP));\n'
            '%s'
            '            if (!vlSymsp->TOP.__a2cSideEffect && a2cStateUnchanged()) {\n'
            '                a2cQuiescent = true;\n'
            + ('                a2cCtlSave();\n' if ctls else '') +
            '                return;\n'
            '            }\n'
            '            a2cNbaCombDirty = true;\n'
            '        } else {\n'
            '            %s___024root___a2c_nba_flops(&(vlSymsp->TOP));\n'
            '            a2cNbaCombDirty = true;\n'
            '%s'
            '        }\n'
        ) % (V, ('    ' + nba_out_call if nba_out_call else ''), V, ('    ' + nba_out_call if nba_out_call else ''))
    else:
        quiesce_block = (
            '        %s___024root___a2c_nba_flops(&(vlSymsp->TOP));\n'
            '        a2cNbaCombDirty = true;\n'
            '%s'
        ) % (V, nba_out_call)

    if has_ico_se and ico_se_term == 'fatal':
        edge_decl = (
            '        const bool edgeOtherChg = a2cOtherInputsChanged(now);\n'
            '        const bool edgeSeChg = edgeOtherChg && a2cSeTriggerOnIn(now, true);\n'
            '        const bool inChg = a2cInputsPending || edgeOtherChg;\n'
        )
        prep_arg = 'edgeSeChg'
        eoe_cond = 'vlSymsp->TOP.__a2cSideEffect || edgeSeChg'
        init_se_state = (
            '        a2cLastAssertCtl = a2cReadAssertCtl();\n'
            '        a2cLastSeTerm = true;\n'
        )
    elif has_ico_se and ico_se_term in _term_exprs:
        edge_decl = (
            '        const bool edgeOtherChg = a2cOtherInputsChanged(now);\n'
            '        const bool edgeSeChg = edgeOtherChg && a2cSeTriggerOnIn(now, %s);\n'
            '        const bool inChg = a2cInputsPending || edgeOtherChg;\n'
        ) % _term_exprs[ico_se_term]
        prep_arg = 'edgeSeChg'
        eoe_cond = 'vlSymsp->TOP.__a2cSideEffect || edgeSeChg'
        init_se_state = (
            '        a2cLastAssertCtl = a2cReadAssertCtl();\n'
            '        a2cLastSeTerm = %s;\n'
        ) % _term_exprs[ico_se_term]
    elif has_ico_se:
        edge_decl = (
            '        const bool edgeInChg = a2cOtherInputsChanged(now);\n'
            '        const bool inChg = a2cInputsPending || edgeInChg;\n'
        )
        prep_arg = 'edgeInChg'
        eoe_cond = 'vlSymsp->TOP.__a2cSideEffect || edgeInChg'
        init_se_state = ''
    else:
        edge_decl = '        const bool inChg = a2cInputsPending || a2cOtherInputsChanged(now);\n'
        prep_arg = 'false'
        eoe_cond = 'vlSymsp->TOP.__a2cSideEffect'
        init_se_state = ''

    end_eval_call = (
        '        if (VL_UNLIKELY(%s)) {\n'
        '            Verilated::endOfEval(vlSymsp->__Vm_evalMsgQp);\n'
        '        }\n' % eoe_cond
    ) if can_quiesce else '        Verilated::endOfEval(vlSymsp->__Vm_evalMsgQp);\n'

    new_step = snap_def + (
        'void %s::eval_step() {\n'
        '    VL_DEBUG_IF(VL_DBG_MSGF("+++++TOP Evaluate %s::eval_step\\n"); );\n'
        '    if (VL_LIKELY(a2cFastActive)) {\n'
        '        const sc_dt::uint64 now = sc_core::sc_get_curr_simcontext()->change_stamp();\n'
        '        const bool clkRise = (*a2cStamp_%s == now) && (a2cClkVal ? *a2cClkVal : %s.read());\n'
        '        if (!clkRise) {\n'
        '            a2cInputsPending = true;\n'
        '            a2cNbaCombDirty = true;\n'
        '            a2cQuiescent = false;\n'
        + _WAKE_CLOCK +
        '%s'
        '            return;\n'
        '        }\n'
        '%s'
        '        if (inChg) {\n'
        '            a2cQuiescent = false;\n'
        '        } else if (a2cQuiescent && !a2cNbaCombDirty) {\n'
        + ('            if (a2cCtlSame()) return;\n'
           '            a2cQuiescent = false;\n' if ctls else '            return;\n') +
        '        }\n'
        '        if (a2cNbaCombDirty || inChg) {\n'
        '            %s___024root___a2c_nba_prep(&(vlSymsp->TOP), %s);\n'
        '            a2cInputsPending = false;\n'
        '            a2cNbaCombDirty = false;\n'
        '        }\n'
        '%s'
        '%s'
        '        return;\n'
        '    }\n'
        '    m_evalLoop.eval();\n'
        '    if (!a2cInitDone) {\n'
        '        a2cInitDone = true;\n'
        '        if (a2cIcoFirst) (void)a2cInputsChanged();\n'
        '        {\n'
        '            const auto *_clkIf = %s.get_interface();\n'
        '            if (_clkIf && (typeid(*_clkIf) == typeid(sc_core::sc_signal<bool>) || typeid(*_clkIf) == typeid(a2c_clock_signal))) {\n'
        '                a2cClkVal = &(%s.read());\n'
        '            }\n'
        '        }\n'
        '        a2cInitStampArrays();\n'
        '%s'
        '        a2cFastActive = a2cGated && !a2cFallOn && !a2cNoFastEval;\n'
        '%s'
        '    }\n'
        '}\n'
    ) % (V, V, clk_port, clk_port, ico_out_call, edge_decl, V, prep_arg, quiesce_block, end_eval_call, clk_port, clk_port, init_se_state,
         _emit_sleep_init(clk_port, ctls))

    c = c.replace(old_step, new_step, 1)
    for inc in ('#include <cstddef>\n', '#include <cstdint>\n', '#include <cstring>\n', '#include <type_traits>\n', '#include <typeinfo>\n', '#include "bfmClockEdge.h"\n'):
        if inc not in c:
            c = c.replace('#include <cstdio>\n', '#include <cstdio>\n' + inc, 1)

    fast_mem = [
        '    // a2c deferred NBA_CONE + quiescence skip (vl_ico_gate.py)',
        '    bool a2cInitDone = false;',
        '    bool a2cFastActive = false;',
        '    bool a2cNoFastEval = false;',
        '    bool a2cCanQuiesce = %s;' % ('true' if can_quiesce else 'false'),
        '    bool a2cInputsPending = false;',
        '    bool a2cNbaCombDirty = false;',
        '    bool a2cQuiescent = false;',
        '    const bool *a2cClkVal = nullptr;',
        '    bfmDirectFallRec *a2cClkRec = nullptr;',
        '    const sc_dt::uint64 *a2cOtherStamps[%d] = {};' % max(1, len(others)),
        '    const sc_dt::uint64 *a2cOutStamps[%d] = {};' % max(1, len(out_ins)),
        '    const sc_dt::uint64 *a2cSeStamps[%d] = {};' % max(1, len(se_ins)),
        '    void a2cInitStampArrays() {',
    ]
    for idx, p in enumerate(others):
        fast_mem.append('        a2cOtherStamps[%d] = a2cStamp_%s;' % (idx, p))
    for idx, p in enumerate(out_ins):
        fast_mem.append('        a2cOutStamps[%d] = a2cStamp_%s;' % (idx, p))
    for idx, p in enumerate(se_ins):
        fast_mem.append('        a2cSeStamps[%d] = a2cStamp_%s;' % (idx, p))
    fast_mem.append('    }')
    if others:
        fast_mem.extend([
            '    bool a2cOtherInputsChanged(sc_dt::uint64 now) const {',
            '        for (int i = 0; i < %d; ++i) {' % len(others),
            '            if (*a2cOtherStamps[i] == now) return true;',
            '        }',
            '        return false;',
            '    }',
        ])
    else:
        fast_mem.append('    bool a2cOtherInputsChanged(sc_dt::uint64) const { return false; }')
    if out_ins:
        fast_mem.extend([
            '    bool a2cOutInputsChanged(sc_dt::uint64 now) const {',
            '        for (int i = 0; i < %d; ++i) {' % len(out_ins),
            '            if (*a2cOutStamps[i] == now) return true;',
            '        }',
            '        return false;',
            '    }',
        ])
    else:
        fast_mem.append('    bool a2cOutInputsChanged(sc_dt::uint64) const { return false; }')
    if se_ins:
        fast_mem.extend([
            '    bool a2cSeInputsChanged(sc_dt::uint64 now) const {',
            '        for (int i = 0; i < %d; ++i) {' % len(se_ins),
            '            if (*a2cSeStamps[i] == now) return true;',
            '        }',
            '        return false;',
            '    }',
        ])
    else:
        fast_mem.append('    bool a2cSeInputsChanged(sc_dt::uint64) const { return false; }')
    if has_ico_se and ico_se_term != 'none':
        fast_mem.extend([
            '    bool a2cLastSeTerm = false;',
            '    sc_dt::uint64 a2cLastAssertCtl = 0ULL;',
            '    sc_dt::uint64 a2cReadAssertCtl() const {',
            '        sc_dt::uint64 m = 0ULL;',
        ])
        for bit_i, expr in enumerate(assert_ctl_exprs):
            fast_mem.append('        if (%s) m |= (1ULL << %d);' % (expr, bit_i))
        fast_mem.extend([
            '        return m;',
            '    }',
            '    bool a2cAssertCtlChanged() {',
            '        const sc_dt::uint64 cur = a2cReadAssertCtl();',
            '        if (cur == a2cLastAssertCtl) return false;',
            '        a2cLastAssertCtl = cur;',
            '        return true;',
            '    }',
            '    bool a2cSeTriggerOnIn(sc_dt::uint64 now, bool seTerm) {',
            '        const bool ctlChg = a2cAssertCtlChanged();',
            '        const bool termChg = seTerm && !a2cLastSeTerm;',
            '        a2cLastSeTerm = seTerm;',
            '        if (!seTerm) return true;',
            '        return ctlChg || termChg || a2cSeInputsChanged(now);',
            '    }',
        ])
    if snap_decl:
        fast_mem.append(snap_decl.rstrip())
    fast_mem.extend(_ctl_members(ctls))

    beo_add = (
        '        a2cNoFastEval = a2cEnvOn("A2C_VL_NO_FAST_EVAL");\n'
        '        if (a2cEnvOn("A2C_VL_NO_QUIESCE")) a2cCanQuiesce = false;\n'
    )
    h = h_in.replace(beo_old, beo_old + beo_add, 1)
    k = h.find('    SC_CTOR(%s);' % V)
    h = h[:k] + '\n'.join(fast_mem) + '\n' + h[k:]
    if '#include <vector>' not in h:
        h = h.replace('#include <cstdio>\n', '#include <cstdio>\n#include <vector>\n', 1)
    h = h.replace('#include <cstdio>\n', '#include <cstdio>\nstruct bfmDirectFallRec;\n', 1)

    msg = 'fast-eval (ico_out=%d/%dL %d/%d in, nba_out=%d/%dL, loc=%d, strip=%d, quiesce=%s[%d subs]%s)' % (
        ico0_out_ln, ico0_tot_ln, len(out_ins), len(others),
        nba1_out_ln, nba1_tot_ln, n_loc, n_strip, 'yes' if can_quiesce else 'no', len(state_subs),
        ', no sleep (assertion control)' if ctls else ''
    )
    return h, c, texts_new, rh_patch, msg

def patch(mdir, top):
    V = 'V' + top
    hpath, cpath = os.path.join(mdir, V + '.h'), os.path.join(mdir, V + '.cpp')
    orig_h, orig_c = open(hpath).read(), open(cpath).read()
    h, c = orig_h, orig_c
    if 'a2cIcoFirst' in h:
        raise Done('already patched')
    ins = re.findall(r'sc_core::sc_in<[^;]*?>\s*&(\w+);', h)
    if not ins:
        raise Done('not patched: no sc_in ports')
    files = sorted(f for f in glob.glob(os.path.join(mdir, V + '*.cpp')) if not f.endswith('__ALL.cpp'))
    orig_texts = {f: open(f).read() for f in files}
    texts = dict(orig_texts)

    # V1 + V2: sink std::string __Vtemp_N and hoist assertCtlGet in all fast root cpp files
    sunk_all, hoist_all = 0, 0
    for f in files:
        bn = os.path.basename(f)
        if 'Slow' in bn or '__Trace__' in bn or '___024root__' not in bn:
            continue
        nt, ns, nh = _transform_root_cpp_micro(texts[f], V)
        if ns or nh:
            texts[f] = nt
            sunk_all += ns
            hoist_all += nh

    slow = ''.join(t for f, t in texts.items() if 'Slow' in os.path.basename(f))
    fast = '\n'.join(t for f, t in texts.items() if not re.search(r'Slow|__Trace__', os.path.basename(f)))
    bodies = []
    for f, t in texts.items():
        bodies += [b for _, b in functions(t, os.path.basename(f))]
    ico = '\n'.join(bodies)
    copies = {}
    for m in re.finditer(r'^\s*(VL_ASSIGN_IS\w*\(.*?vlSelfRef\.(__Vcellinp__\w+), vlSelfRef\.(\w+)\);)\s*$', ico, re.M):
        copies.setdefault(m.group(3), []).append((m.group(1), m.group(2)))
    edge_vars = set(re.findall(r'@\((?:pos|neg)edge (__Vcellinp__\w+)\)', slow))
    pos_vars = set(re.findall(r'@\(posedge (__Vcellinp__\w+)\)', slow))
    clocks = []
    for p in ins:
        if p not in copies: continue
        if not any(var in edge_vars for _, var in copies[p]): continue
        if any(len(re.findall(r'\b' + var + r'\b', ico)) != 1 for _, var in copies[p]): continue
        clocks.append(p)
    if not clocks:
        raise Done('not patched: no pure clock input')
    others = [p for p in ins if p not in clocks]
    m = re.search(r'(    SC_METHOD\(eval\);\n)((?:    sensitive << \w+;\n)+)', c)
    if not m:
        raise Done('not patched: no SC_METHOD(eval) sensitivity block')
    sens = re.findall(r'sensitive << (\w+);', m.group(2))
    if set(sens) != set(ins):
        raise Done('not patched: eval sensitivity is not exactly the input ports')
    old = '    return %s___024root___eval_ico(&(vlSymsp->TOP), firstIteration);\n' % V
    if old not in c:
        raise Done('not patched: evalIco body not found')
    light = ''.join('        %s\n' % line for p in clocks for line, _ in copies[p])
    for k in sorted(set(re.findall(r'__Vm_traceActivity\[(\d+)U?\] = 1U?;', ico)), key=int):
        light += '        vlSelfRef.__Vm_traceActivity[%sU] = 1U;\n' % k
    gate = ('    if (firstIteration && !a2cInputsChanged()) {\n'
            '        auto& vlSelfRef = vlSymsp->TOP;\n' + light +
            '        return false;\n    }\n')
    c = c.replace(old, gate + old)
    mem = ['    // a2c ico gate (vl_ico_gate.py): ico runs on eval\'s first run, on a run no clock',
           '    // change woke, and on a clock edge that came with a non-clock input change',
           '    struct a2cStamp : sc_core::sc_signal_channel {',
           '        static const sc_dt::uint64 *of(const sc_core::sc_interface *p) {',
           '            const auto *ch = dynamic_cast<const sc_core::sc_signal_channel *>(p);',
           '            return ch ? &(ch->*(&a2cStamp::m_change_stamp)) : nullptr;',
           '        }',
           '    };',
           '    bool a2cIcoFirst = true;',
           '    bool a2cGated = false;']
    for p in ins:
        mem.append('    const sc_dt::uint64 *a2cStamp_%s = nullptr;' % p)
    mem.append('    bool a2cInputsChanged() {')
    mem.append('        if (a2cIcoFirst) {')
    mem.append('            a2cIcoFirst = false;')
    for p in ins:
        mem.append('            a2cStamp_%s = a2cStamp::of(%s.operator->());' % (p, p))
    mem.append('            a2cGated = %s;' % ' && '.join('a2cStamp_%s' % p for p in ins))
    mem.append('            if (!a2cGated) std::fprintf(stderr, "vl_ico_gate: %s is not gated: an input is bound to a channel '
               'that is not an sc_signal, so ico runs on every eval\\n", name());')
    mem.append('            return true;')
    mem.append('        }')
    mem.append('        if (!a2cGated) return true;')
    mem.append('        const sc_dt::uint64 now = sc_core::sc_get_curr_simcontext()->change_stamp();')
    mem.append('        if (!(%s)) return true;' % ' || '.join('*a2cStamp_%s == now' % p for p in clocks))
    mem.append('        return %s;' % (' || '.join('*a2cStamp_%s == now' % p for p in others) or 'false'))
    mem.append('    }')
    k = h.find('    SC_CTOR(%s);' % V)
    if k < 0:
        raise Done('not patched: no SC_CTOR in header')
    h = h[:k] + '\n'.join(mem) + '\n' + h[k:]
    k = h.find('#include ')
    if k < 0:
        raise Done('not patched: no #include in header')
    h = h[:k] + '#include <cstdio>\n' + h[k:]

    fall = ''
    fast_msg = ''
    rh_patch = None
    rising = [p for p in clocks if any(var in pos_vars for _, var in copies[p])]
    classes = os.path.join(mdir, V + '_classes.mk')
    classes_txt = open(classes).read() if os.path.exists(classes) else ''
    vm_timing = re.search(r'^VM_TIMING\s*=\s*(\d+)\s*$', classes_txt, re.M)
    vm_threads = re.search(r'^VM_THREADS\s*=\s*(\d+)\s*$', classes_txt, re.M)
    if not os.path.exists(classes):
        fall = ', no fall skip (no %s to tell a timing model)' % os.path.basename(classes)
    elif not vm_timing or int(vm_timing.group(1)) != 0:
        fall = ', no fall skip (timing model, VM_TIMING = %s)' % (vm_timing.group(1) if vm_timing else '?')
    elif vm_threads and int(vm_threads.group(1)) != 0:
        fall = ', no fall skip (threaded model, VM_THREADS = %s)' % vm_threads.group(1)
    elif len(rising) == 1 and len(copies[rising[0]]) == 1:
        p = rising[0]; var = copies[p][0][1]
        prev = '__Vtrigprevexpr___TOP__%s__0' % var
        trig = re.findall(r'\(IData\)\(vlSelfRef\.%s\)\s*&\s*\(~\s*\(IData\)\(vlSelfRef\.%s\)\)' % (var, prev), fast)
        uses = len(re.findall(r'\b%s\b' % var, fast))
        prevuses = len(re.findall(r'\b%s\b' % prev, fast))
        tb = re.search(r'(VL_ATTR_COLD void %s::traceBaseModel\(VerilatedTraceBaseC\* tfp, int levels, int options\) \{\n)' % V, c)
        if len(trig) == 1 and uses == 3 and prevuses == 2 and tb:
            c = c.replace('    SC_METHOD(eval);\n', '    SC_METHOD(eval);\n    a2cEval = sc_core::sc_get_current_process_handle();\n', 1)
            c = c.replace('    sensitive << %s;\n' % p, '    sensitive << %s.pos();\n' % p, 1)
            c = c.replace(gate, '    if (firstIteration && !a2cFallOn && %s.posedge()) {\n'
                                '        vlSymsp->TOP.%s = 0;\n    }\n' % (p, prev) + gate, 1)
            tb = re.search(r'(VL_ATTR_COLD void %s::traceBaseModel\(VerilatedTraceBaseC\* tfp, int levels, int options\) \{\n)' % V, c)
            c = c[:tb.end()] + ('    if (!a2cFallOn) std::fprintf(stderr, "vl_ico_gate: %%s is traced but its eval skips the falling edges of %s; '
                                'call Verilated::traceEverOn(true) before sc_start() or set A2C_VL_FALL_EVAL=1\\n", name());\n' % p) + c[tb.end():]
            pch = '#include "%s__pch.h"\n' % V
            c = c.replace(pch, pch + '#include <cstdio>\n', 1) if pch in c else '#include <cstdio>\n' + c
            k = h.find('#include ')
            h = h[:k] + '#include "a2cEnv.h"\n' + h[k:]
            k = h.find('    SC_CTOR(%s);' % V)
            h = h[:k] + ('    // a2c fall skip (vl_ico_gate.py): eval runs on rising edges of %s only, unless a trace\n'
                         '    // or A2C_VL_FALL_EVAL=1 keeps both edges\n'
                         '    sc_core::sc_process_handle a2cEval;\n'
                         '    bool a2cFallOn = false;\n'
                         '    void before_end_of_elaboration() override {\n'
                         '        if (a2cEnvOn("A2C_VL_FALL_EVAL") || contextp()->calcUnusedSigs()) {\n'
                         '            a2cFallOn = true;\n'
                         '            sensitive << a2cEval;\n'
                         '            sensitive << %s.neg();\n'
                         '        }\n'
                         '    }\n' % (p, p)) + h[k:]
            fall = ', fall skip on ' + p

            # V3 + V4: Deferred NBA_CONE / OUT_CONE split + adaptive quiescence skip.
            # Requires VM_COVERAGE = 0 and a proven single sequential trigger domain (posedge p only).
            r0_path = os.path.join(mdir, V + '___024root__0.cpp')
            if not re.search(r'^VM_COVERAGE\s*=\s*0\s*$', classes_txt, re.M):
                fast_msg = ', no fast-eval (VM_COVERAGE != 0)'
            elif len(clocks) != 1 or r0_path not in texts:
                fast_msg = ', no fast-eval (multiple clocks or missing root__0)'
            elif not _verify_single_clock_trigger_domain(texts[r0_path], V, var, prev, cpp=c, texts=texts):
                fast_msg = ', no fast-eval (extra trigger/async-reset/active/sample region)'
            else:
                h, c, texts, rh_patch, fmsg = _patch_fast_eval(
                    mdir, V, h, c, r0_path, files, texts, p, others
                )
                fast_msg = ', ' + fmsg
        else:
            fall = ', no fall skip (trigger %d uses %d prev %d trace %s)' % (len(trig), uses, prevuses, bool(tb))
    elif len(rising) == 1:
        fall = ', no fall skip (%d copies of %s)' % (len(copies[rising[0]]), rising[0])
    else:
        fall = ', no fall skip (%d clocks with a rising-edge trigger)' % len(rising)

    # Staged publication with rollback: write all modified files to temporary siblings first,
    # then os.replace(); if any write or replace fails, unlink all temps and restore any replaced files.
    staged = []
    for f, nt in texts.items():
        if nt != orig_texts[f]:
            staged.append((f, nt, orig_texts[f]))
    if rh_patch:
        orig_rh = open(rh_patch[0]).read() if os.path.exists(rh_patch[0]) else None
        staged.append((rh_patch[0], rh_patch[1], orig_rh))
    if h != orig_h:
        staged.append((hpath, h, orig_h))
    if c != orig_c:
        staged.append((cpath, c, orig_c))
    tmps = []
    replaced = []
    try:
        for path, content, orig_content in staged:
            tmp = path + '.a2c_tmp'
            tmps.append((tmp, path, orig_content))
            with open(tmp, 'w') as fp:
                fp.write(content)
        for tmp, path, orig_content in tmps:
            os.replace(tmp, path)
            replaced.append((path, orig_content))
    except Exception as pub_err:
        for tmp, _, _ in tmps:
            try:
                if os.path.exists(tmp):
                    os.unlink(tmp)
            except OSError:
                pass
        rb_errors = []
        for path, orig_content in reversed(replaced):
            if orig_content is not None:
                try:
                    rb = path + '.a2c_rb'
                    with open(rb, 'w') as fp:
                        fp.write(orig_content)
                    os.replace(rb, path)
                except OSError as rb_err:
                    rb_errors.append('%s: %s' % (path, rb_err))
        if rb_errors:
            raise RuntimeError(
                'vl_ico_gate publication failed (%s) AND rollback failed for %s' % (pub_err, '; '.join(rb_errors))
            ) from pub_err
        raise

    if os.environ.get('A2C_VL_ICO_VERBOSE'):
        return 'patched: clocks=%s, %d other inputs%s%s, sunk=%d str, hoist=%d actl' % (
            ','.join(clocks), len(others), fall, fast_msg, sunk_all, hoist_all
        )
    return 'patched: clocks=%s, %d other inputs%s' % (','.join(clocks), len(others), fall)

def gate(mdir, top):
    try:
        msg = patch(mdir, top)
    except Done as d:
        msg = str(d)
    print('vl_ico_gate: %s %s' % (top, msg))

if __name__ == '__main__':
    if sys.argv[1:2] == ['--make']:
        args = sys.argv[2:]
        mdir = args[args.index('-C') + 1] if '-C' in args else '.'
        mk = args[args.index('-f') + 1] if '-f' in args else ''
        if re.fullmatch(r'V\w+\.mk', mk) and os.path.exists(os.path.join(mdir, mk[:-3] + '.cpp')):
            gate(mdir, mk[1:-3])
        sys.stdout.flush()
        env = dict(os.environ)
        env.pop('MAKE', None)
        os.execvpe('make', ['make'] + args, env)
    gate(sys.argv[1], sys.argv[2])
