#!/usr/bin/env python3
"""Post-process a Verilator -sc top so the ico (input-combinational) region runs only when a
non-clock input changed. Verilator forces ico on the first iteration of every eval(); in SC mode
eval() also runs on every clock edge, where only the clock changed. A pure clock input (one the
design uses only as an edge trigger) is copied without running ico.
eval stays the model's only process, sensitive to every input as Verilator made it. A clock edge
takes the light path only when no non-clock input changed in the same delta (event()), so what
eval does depends on the update phase alone, never on which process wrote an input first.
usage: vl_ico_gate.py <mdir> <top>     idempotent; exits 0 without change if a pattern is missing.
       vl_ico_gate.py --make <make args>   as verilator --build's $MAKE: patches the top named by
                                           -C <mdir> -f V<top>.mk, then runs make <make args>."""
import re, sys, glob, os

class Done(Exception):
    pass

def functions(text, fname):
    """(name, body) of each ico function defined in text: _eval_ico, each ico_sequent and
    ico_comb function, and the trigger helpers of the ico region. Verilator closes a function
    with a '}' line at column 0; one without it means the file is not what the gate expects."""
    out = []
    for m in re.finditer(r'^(?:VL_ATTR_COLD |static |VL_INLINE_OPT )*(?:void|bool) (\w*_ico\w*)\([^)]*\) \{', text, re.M):
        e = text.find('\n}\n', m.end())
        if e < 0 and text.endswith('\n}'):
            e = len(text) - 2
        if e < 0:
            raise Done('not patched: ico function %s in %s has no closing brace' % (m.group(1), fname))
        out.append((m.group(1), text[m.end():e]))
    return out

def patch(mdir, top):
    V = 'V' + top
    hpath, cpath = os.path.join(mdir, V + '.h'), os.path.join(mdir, V + '.cpp')
    h, c = open(hpath).read(), open(cpath).read()
    if 'a2cIcoFirst' in h:
        raise Done('already patched')
    ins = re.findall(r'sc_core::sc_in<[^;]*?>\s*&(\w+);', h)
    if not ins: raise Done('not patched: no sc_in ports')
    # Every generated C++ file of the top except __ALL.cpp, which includes the others.
    files = sorted(f for f in glob.glob(os.path.join(mdir, V + '*.cpp')) if not f.endswith('__ALL.cpp'))
    texts = {f: open(f).read() for f in files}
    slow = ''.join(t for f, t in texts.items() if 'Slow' in os.path.basename(f))
    fast = '\n'.join(t for f, t in texts.items() if not re.search(r'Slow|__Trace__', os.path.basename(f)))
    bodies = []
    for f, t in texts.items():
        bodies += [b for _, b in functions(t, os.path.basename(f))]
    ico = '\n'.join(bodies)
    # Every copy of an input into the model, each a (line, variable) pair.
    copies = {}
    for m in re.finditer(r'^\s*(VL_ASSIGN_IS\w*\(.*?vlSelfRef\.(__Vcellinp__\w+), vlSelfRef\.(\w+)\);)\s*$', ico, re.M):
        copies.setdefault(m.group(3), []).append((m.group(1), m.group(2)))
    edge_vars = set(re.findall(r'@\((?:pos|neg)edge (__Vcellinp__\w+)\)', slow))
    pos_vars = set(re.findall(r'@\(posedge (__Vcellinp__\w+)\)', slow))
    clocks = []
    for p in ins:
        if p not in copies: continue
        if not any(var in edge_vars for _, var in copies[p]): continue
        # A copy that ico logic reads makes p more than an edge trigger.
        if any(len(re.findall(r'\b' + var + r'\b', ico)) != 1 for _, var in copies[p]): continue
        clocks.append(p)
    if not clocks: raise Done('not patched: no pure clock input')
    others = [p for p in ins if p not in clocks]
    # constructor sensitivity: SC_METHOD(eval); followed by sensitive << x; lines
    m = re.search(r'(    SC_METHOD\(eval\);\n)((?:    sensitive << \w+;\n)+)', c)
    if not m: raise Done('not patched: no SC_METHOD(eval) sensitivity block')
    sens = re.findall(r'sensitive << (\w+);', m.group(2))
    if set(sens) != set(ins): raise Done('not patched: eval sensitivity is not exactly the input ports')
    old = '    return %s___024root___eval_ico(&(vlSymsp->TOP), firstIteration);\n' % V
    if old not in c: raise Done('not patched: evalIco body not found')
    light = ''.join('        %s\n' % line for p in clocks for line, _ in copies[p])
    # The trace dumps the input pins only when the ico region flagged trace
    # activity, so the light path flags it too, or a trace never shows a clock edge.
    for k in sorted(set(re.findall(r'__Vm_traceActivity\[(\d+)U?\] = 1U?;', ico)), key=int):
        light += '        vlSelfRef.__Vm_traceActivity[%sU] = 1U;\n' % k
    gate = ('    if (firstIteration && !a2cInputsChanged()) {\n'
            '        auto& vlSelfRef = vlSymsp->TOP;\n' + light +
            '        return false;\n    }\n')
    c = c.replace(old, gate + old)
    # Members: each input's change stamp, for the clock-edge test. eval is
    # sensitive to every input, so it runs in every delta in which one changes,
    # and a non-clock input differs from what eval last saw exactly when it
    # changed in eval's own delta. An sc_signal_channel (every sc_signal and
    # sc_clock) changed in this delta exactly when its change stamp, set in the
    # update phase, equals the kernel's, so the answer does not depend on which
    # process wrote an input first. The stamps are resolved at the first eval;
    # an input bound to any other channel turns the gate off for the model, and
    # ico then runs on every eval.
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
    if k < 0: raise Done('not patched: no SC_CTOR in header')
    h = h[:k] + '\n'.join(mem) + '\n' + h[k:]
    k = h.find('#include ')
    h = h[:k] + '#include <cstdio>\n' + h[k:]
    # Fall skip: with one pure clock whose only trigger is its rising edge, an eval
    # on its falling edge with no other input changed does nothing but record the
    # clock's level (input copy and trigger history), which no logic reads. eval
    # is then sensitive to the clock's rising edge only; the first eval of a rise
    # sets the trigger history to the low level a falling-edge eval would have
    # recorded. A trace, or A2C_VL_FALL_EVAL=1, keeps eval on both edges, decided
    # before the end of elaboration: a trace needs Verilated::traceEverOn(true)
    # by then. Only one clock may have a rising-edge trigger; another pure clock
    # with falling-edge triggers only (an asynchronous active-low reset) keeps
    # eval on every change.
    fall = ''
    rising = [p for p in clocks if any(var in pos_vars for _, var in copies[p])]
    # A timing model (--timing on a design with delays or timing controls,
    # VM_TIMING = 1) resumes delayed processes from its own scheduler, which
    # no test of fall skip covers, so it keeps both edges.
    classes = os.path.join(mdir, V + '_classes.mk')
    if not os.path.exists(classes):
        fall = ', no fall skip (no %s to tell a timing model)' % os.path.basename(classes)
    elif not re.search(r'^VM_TIMING = 0$', open(classes).read(), re.M):
        fall = ', no fall skip (timing model, VM_TIMING = 1)'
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
            # eval, a method, runs at most once per delta, so it resets the trigger
            # history once per rise.
            c = c.replace(gate, '    if (firstIteration && !a2cFallOn && %s.posedge()) {\n'
                                '        vlSymsp->TOP.%s = 0;\n    }\n' % (p, prev) + gate, 1)
            tb = re.search(r'(VL_ATTR_COLD void %s::traceBaseModel\(VerilatedTraceBaseC\* tfp, int levels, int options\) \{\n)' % V, c)
            c = c[:tb.end()] + ('    if (!a2cFallOn) std::fprintf(stderr, "vl_ico_gate: %%s is traced but its eval skips the falling edges of %s; '
                                'call Verilated::traceEverOn(true) before sc_start() or set A2C_VL_FALL_EVAL=1\\n", name());\n' % p) + c[tb.end():]
            pch = '#include "%s__pch.h"\n' % V
            c = c.replace(pch, pch + '#include <cstdio>\n', 1) if pch in c else '#include <cstdio>\n' + c
            k = h.find('#include ')
            # common/systemc is on the include path (a2c-vl-wrap.mk and the SystemC build).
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
        else:
            fall = ', no fall skip (trigger %d uses %d prev %d trace %s)' % (len(trig), uses, prevuses, bool(tb))
    elif len(rising) == 1:
        fall = ', no fall skip (%d copies of %s)' % (len(copies[rising[0]]), rising[0])
    else:
        fall = ', no fall skip (%d clocks with a rising-edge trigger)' % len(rising)
    open(hpath, 'w').write(h); open(cpath, 'w').write(c)
    return 'patched: clocks=%s, %d other inputs%s' % (','.join(clocks), len(others), fall)

def gate(mdir, top):
    try:
        msg = patch(mdir, top)
    except Done as d:
        msg = str(d)
    print('vl_ico_gate: %s %s' % (top, msg))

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
