#!/usr/bin/env python3
"""vl_ico_gate.py patches a Verilated -sc top only where it is exact.

The script runs between verilate and compile (verilator --build calls it as
$MAKE, see a2c-vl-wrap.mk). It gates the input-combinational (ico) region on
a pure clock input, one the design uses only as an edge trigger, and on a top
whose one rising-edge clock nothing else reads, it also drops the eval on that
clock's falling edge (fall skip).

Each case verilates a small SystemVerilog design in the wrapper shape (an
_hdl_sv_wrapper top with plain ports around the design) with the wrapper flow's
Verilator options, runs the script, and checks:
- a single posedge clock: patched, with fall skip;
- negedge clock logic: patched, fall skip refused (eval stays on both edges);
- posedge and negedge logic on one clock: fall skip refused;
- the clock used as data in combinational logic (q = clk & d): not patched,
  since the clock is not a pure clock and the top has no other;
- the clock sampled into a register: patched, fall skip refused;
- two clocks with rising-edge logic: patched, no fall skip;
- an asynchronous active-low reset (negedge rst_n) with posedge clk: fall skip
  on clk, rst_n keeps its eval on every change;
- a synchronous reset: fall skip on clk, rst_n is an ordinary input;
- a second run reports the top as already patched and changes nothing;
- the single posedge clock verilated into a directory whose path holds
  "Slow" and "__Trace__": the same result, since only file names sort the
  generated files;
- with --timing, the single posedge clock still takes fall skip (Verilator
  builds an untimed model, VM_TIMING = 0, for a design with no delay), and
  the same design with an initial delay is patched with fall skip refused.

Two of the patched models are then built through the --make path, as the
wrapper flow builds them, and run from a small sc_main that checks q against d
at each rising edge (and, with the asynchronous reset, a reset taken while the
clock is low after a skipped falling edge). The run is repeated with
A2C_VL_FALL_EVAL=1, which must put the falling edge back into eval's
sensitivity and give the same results; a traced run (Verilated::traceEverOn)
must do the same, and A2C_VL_FALL_EVAL=0 must leave the skip on (the switch is
on only for 1, true or yes).
"""

import os
import subprocess
import sys
import tempfile

from _addrctl_helpers import base_dir


GATE = os.path.join(base_dir, 'common', 'verilator', 'vl_ico_gate.py')
# VERILATOR_OPTS of a2c-vl-wrap.mk with the default --no-timing, less --build.
VL_FLAGS = ['-sc', '-sv', '--trace', '--trace-structs', '--trace-params', '--pins-bv', '2',
            '--no-timing', '-Wno-fatal', '-Werror-USERFATAL', '-Werror-USERERROR', '-DVL_DUT', '-MMD']
# VERILATOR_CFLAG_OPTS of a2c-vl-wrap.mk, plus the common/systemc include path
# that a2c-vl-wrap.mk adds for a patched top (it includes a2cEnv.h).
VL_CFLAGS = ('-std=c++17 -DSC_CPLUSPLUS=201703L -DSC_INCLUDE_DYNAMIC_PROCESSES -I' +
             os.path.join(base_dir, 'common', 'systemc'))
JOBS = '4'


def wrapper(name, body):
    # The design as module inner, wrapped in <name>_hdl_sv_wrapper with the same ports.
    ports = [p.strip() for p in body[body.index('(') + 1:body.index(')')].split(',')]
    conn = ', '.join(f'.{p.split()[-1]}({p.split()[-1]})' for p in ports)
    return (f'{body}\nmodule {name}_hdl_sv_wrapper(\n    ' + ',\n    '.join(ports) +
            f'\n);\n    inner u({conn});\nendmodule\n')


DESIGNS = {
    'pos': wrapper('pos', 'module inner(input clk, input bit d, output bit q); always_ff @(posedge clk) q <= d; endmodule'),
    'neg': wrapper('neg', 'module inner(input clk, input bit d, output bit q); always_ff @(negedge clk) q <= d; endmodule'),
    'both': wrapper('both', 'module inner(input clk, input bit d, output bit q, output bit q2); always_ff @(posedge clk) q <= d; always_ff @(negedge clk) q2 <= d; endmodule'),
    'dataand': wrapper('dataand', 'module inner(input clk, input bit d, output bit q, output bit q2); always_ff @(posedge clk) q <= d; assign q2 = clk & d; endmodule'),
    'datareg': wrapper('datareg', 'module inner(input clk, input bit d, output bit q, output bit q2); always_ff @(posedge clk) q <= d; always_ff @(posedge clk) q2 <= clk ^ d; endmodule'),
    'async': wrapper('async', 'module inner(input clk, input rst_n, input bit d, output bit q); always_ff @(posedge clk or negedge rst_n) if (!rst_n) q <= 0; else q <= d; endmodule'),
    'syncrst': wrapper('syncrst', 'module inner(input clk, input rst_n, input bit d, output bit q); always_ff @(posedge clk) if (!rst_n) q <= 0; else q <= d; endmodule'),
    'tpos': wrapper('tpos', 'module inner(input clk, input bit d, output bit q); always_ff @(posedge clk) q <= d; initial #1 $display("t"); endmodule'),
    'twoclk': wrapper('twoclk', 'module inner(input clk, input clkB, input bit d, output bit q, output bit q2); always_ff @(posedge clk) q <= d; always_ff @(posedge clkB) q2 <= d; endmodule'),
}

# Case: (script message after "<top> ", fall skip expected)
EXPECT = {
    'pos': ('patched: clocks=clk, 1 other inputs, fall skip on clk', True),
    'neg': ('patched: clocks=clk, 1 other inputs, no fall skip (0 clocks with a rising-edge trigger)', False),
    'both': ('patched: clocks=clk, 1 other inputs, no fall skip (trigger 1 uses 4 prev 3 trace True)', False),
    'dataand': ('not patched: no pure clock input', False),
    'datareg': ('patched: clocks=clk, 1 other inputs, no fall skip (trigger 1 uses 4 prev 2 trace True)', False),
    'twoclk': ('patched: clocks=clk,clkB, 1 other inputs, no fall skip (2 clocks with a rising-edge trigger)', False),
    'async': ('patched: clocks=clk,rst_n, 1 other inputs, fall skip on clk', True),
    'syncrst': ('patched: clocks=clk, 2 other inputs, fall skip on clk', True),
}

MAIN = r'''// a2c vl_ico_gate run-time check: drives one verilated -sc top and checks its outputs.
#include <systemc.h>
#include <cstdio>
#include VHDR
#include <cstdlib>
#include <verilated_vcd_sc.h>
SC_MODULE(drv) {
    sc_signal<bool> clk{"clk"}, d{"d"}, q{"q"}, rst_n{"rst_n", true};
    VTOP *dut;
    int bad = 0;
    void tick() { while (true) { wait(5, SC_NS); clk.write(!clk.read()); } }
    void check(bool want, const char *what) {
        if (q.read() != want) { ++bad; std::printf("MISMATCH at %s: %s q=%d\n", sc_time_stamp().to_string().c_str(), what, (int)q.read()); }
    }
    void stim() {
        // A2C_TEST_VCD names a VCD file to trace the top into.
        VerilatedVcdSc *tfp = nullptr;
        if (const char *vcd = std::getenv("A2C_TEST_VCD")) {
            tfp = new VerilatedVcdSc;
            dut->trace(tfp, 99);
            tfp->open(vcd);
        }
        // Rising edges at 5, 15, 25 ... ns; falling at 10, 20 ... ns.
        bool pattern[] = {1, 0, 1, 1, 0, 0, 1, 0};
        for (bool v : pattern) {
            d.write(v);
            wait(sc_time(5, SC_NS) + (sc_time_stamp() < sc_time(5, SC_NS) ? SC_ZERO_TIME : sc_time(5, SC_NS)));
            wait(1, SC_NS);
            check(v, "q follows d at the rising edge");
            wait(3, SC_NS);
        }
#ifdef HAS_RST
        // Async reset while the clock is low, after a falling edge.
        d.write(1);
        wait(SC_ZERO_TIME);
        while (!(clk.read() == false && sc_time_stamp().value() % 10000 == 0)) wait(clk.value_changed_event());
        wait(2, SC_NS);
        rst_n.write(false);
        wait(1, SC_NS);
        check(false, "asynchronous reset clears q with the clock low");
        rst_n.write(true);
        wait(clk.posedge_event());
        wait(1, SC_NS);
        check(true, "q loads d at the first rising edge after reset");
#endif
        std::printf("FALL_EVAL_ON %d\n", dut->a2cFallOn ? 1 : 0);
        std::printf("RESULT %s %d\n", bad ? "FAIL" : "PASS", bad);
        if (tfp) tfp->close();
        sc_stop();
    }
    SC_CTOR(drv) {
        dut = new VTOP("top");
        dut->clk(clk); dut->d(d); dut->q(q);
#ifdef HAS_RST
        dut->rst_n(rst_n);
#endif
        SC_THREAD(tick); SC_THREAD(stim);
    }
};
int sc_main(int, char **) { if (std::getenv("A2C_TEST_VCD")) Verilated::traceEverOn(true); drv t("t"); sc_start(); return t.bad ? 1 : 0; }
'''


def clock_edges(vcd):
    """The (time, value) changes of the top-level clk in a VCD, after time 0."""
    ids, out, t = set(), [], 0
    for line in open(vcd):
        w = line.split()
        if w[:1] == ['$var'] and len(w) > 4 and w[4] == 'clk':
            ids.add(w[3])
        elif w and w[0].startswith('#'):
            t = int(w[0][1:])
        elif t and w and len(w[0]) > 1 and w[0][0] in '01' and w[0][1:] in ids:
            if not out or out[-1] != (t, w[0][0]):
                out.append((t, w[0][0]))
    return [v for _, v in out]


def top(name):
    return f'{name}_hdl_sv_wrapper'


def run(cmd, cwd, env=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=600,
                          env=dict(os.environ, **(env or {})))


def main():
    failures = []

    def check(ok, message, detail=''):
        print(f"{'PASS' if ok else 'FAIL'}: {message}")
        if not ok:
            if detail:
                print(detail)
            failures.append(message)

    with tempfile.TemporaryDirectory(prefix='vl_ico_gate_') as work:
        for name, text in DESIGNS.items():
            with open(os.path.join(work, f'{name}.sv'), 'w') as f:
                f.write(text)
        with open(os.path.join(work, 'main.cpp'), 'w') as f:
            f.write(MAIN)

        timing = ['--timing' if f == '--no-timing' else f for f in VL_FLAGS]
        cases = [(name, name, os.path.join(work, f'obj_{name}'), VL_FLAGS, message, fall)
                 for name, (message, fall) in EXPECT.items()]
        cases += [('pos in a Slow__Trace__ path', 'pos', os.path.join(work, 'Slow__Trace__', 'obj_pos'),
                   VL_FLAGS, EXPECT['pos'][0], True),
                  ('pos with --timing', 'pos', os.path.join(work, 'obj_pos_timing'), timing,
                   EXPECT['pos'][0], True),
                  ('tpos with --timing', 'tpos', os.path.join(work, 'obj_tpos_timing'), timing,
                   'patched: clocks=clk, 1 other inputs, no fall skip (timing model, VM_TIMING = 1)', False)]
        for label, name, mdir, flags, message, fall in cases:
            os.makedirs(os.path.dirname(mdir), exist_ok=True)
            v = run(['verilator', *flags, '--Mdir', mdir, f'{name}.sv', '-top', top(name)], work)
            if v.returncode != 0:
                check(False, f"{label}: verilate", v.stdout + v.stderr)
                continue
            g = run([sys.executable, GATE, mdir, top(name)], work)
            want = f'vl_ico_gate: {top(name)} {message}'
            check(g.returncode == 0 and g.stdout.strip() == want,
                  f"{label}: the script reports {message!r}", f"got rc={g.returncode} {g.stdout.strip()!r}")
            h = open(os.path.join(mdir, f'V{top(name)}.h')).read()
            c = open(os.path.join(mdir, f'V{top(name)}.cpp')).read()
            patched = not message.startswith('not patched')
            check(('a2cInputsChanged' in h) == patched,
                  f"{label}: the header {'carries' if patched else 'lacks'} the ico gate")
            check(('sensitive << clk.pos();' in c) == fall and ('a2cFallOn' in h) == fall,
                  f"{label}: eval {'runs on rising edges of clk only' if fall else 'keeps both clock edges'}")
            if label == 'async':
                check('    sensitive << rst_n;\n' in c.split('a2cEval = sc_core::sc_get_current_process_handle();')[1].split('}')[0],
                      "async: eval stays sensitive to every change of rst_n")
            again = run([sys.executable, GATE, mdir, top(name)], work)
            same = (open(os.path.join(mdir, f'V{top(name)}.h')).read() == h and
                    open(os.path.join(mdir, f'V{top(name)}.cpp')).read() == c)
            repeat = 'already patched' if patched else message
            check(again.stdout.strip() == f'vl_ico_gate: {top(name)} {repeat}' and same,
                  f"{label}: a second run reports {repeat!r} and changes nothing", again.stdout)

        for name, defines in (('pos', ''), ('async', ' -DHAS_RST')):
            mdir = os.path.join(work, f'run_{name}')
            cflags = f'{VL_CFLAGS} -DVHDR=\\"V{top(name)}.h\\" -DVTOP=V{top(name)}{defines}'
            b = run(['verilator', *VL_FLAGS, '--build', '--exe', '-j', JOBS, '-CFLAGS', cflags,
                     '--Mdir', mdir, f'{name}.sv', 'main.cpp', '-top', top(name)], work,
                    env={'MAKE': f'{sys.executable} {GATE} --make'})
            check(b.returncode == 0 and f'vl_ico_gate: {top(name)} patched:' in b.stdout and
                  'fall skip on clk' in b.stdout,
                  f"{name}: verilator --build runs the script as its make and builds the patched model",
                  b.stdout[-3000:] + b.stderr[-3000:])
            if b.returncode != 0:
                continue
            binary = os.path.join(mdir, f'V{top(name)}')
            for env, procs in (({}, '0'), ({'A2C_VL_FALL_EVAL': '1'}, '1'), ({'A2C_VL_FALL_EVAL': '0'}, '0')):
                e = {k: v for k, v in os.environ.items() if k != 'A2C_VL_FALL_EVAL'}
                e.update(env)
                r = subprocess.run([binary], cwd=mdir, capture_output=True, text=True, timeout=120, env=e)
                label = f"A2C_VL_FALL_EVAL={env['A2C_VL_FALL_EVAL']}" if env else 'default'
                check(r.returncode == 0 and 'RESULT PASS 0' in r.stdout,
                      f"{name}, {label}: q follows d at every rising edge"
                      f"{' and the reset clears q with the clock low' if defines else ''}", r.stdout + r.stderr)
                check(f'FALL_EVAL_ON {procs}' in r.stdout,
                      f"{name}, {label}: eval {'runs on' if procs == '1' else 'skips'} the falling edges of clk", r.stdout)
            # The trace dumps a pin only when the eval flagged trace activity; the
            # gated eval must flag it as the ico region does, at every clock edge.
            vcd = os.path.join(mdir, 'trace.vcd')
            r = subprocess.run([binary], cwd=mdir, capture_output=True, text=True, timeout=120,
                               env=dict(os.environ, A2C_TEST_VCD=vcd))
            edges = clock_edges(vcd) if os.path.exists(vcd) else []
            check(r.returncode == 0 and len(edges) >= 16 and all(a != b for a, b in zip(edges, edges[1:])),
                  f"{name}, traced: the VCD records clk at every edge", f"{r.stdout}{r.stderr}clk changes {edges[:8]}")
            check('FALL_EVAL_ON 1' in r.stdout and 'RESULT PASS 0' in r.stdout,
                  f"{name}, traced: eval runs on the falling edges of clk and q follows d", r.stdout)

    if failures:
        print("SOME TESTS FAILED")
        return 1
    print("ALL TESTS PASSED")
    return 0


if __name__ == '__main__':
    sys.exit(main())
