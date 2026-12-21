#!/usr/bin/env python3
"""Regression tests for SystemC runtime performance invariants:
- H5/H6: bfmClocks::of() blocks clock sleep so external observers
  (registeredFifo, benchClock, user code) keep 50%-duty falling edges and never deadlock;
- H10: sharedTiming defaults to false so legacy/UVM wrappers keep local edge tracking;
- H11: wrapper clock_step() keeps real 50%-duty falling edges at every picosecond;
- L18: bfmClockActive removes terminated processes from bfmDirectFallRec::knownProcs;
- M1: bfmDirectFallRec::onFall() enforces the 4-resolution-step minimum high-phase assert;
- H7/H8: _scPackUsesPackedSt exclusion for non-packed/datapath structs, and upper-bit
  overflow Q_ASSERT_CTX in hwRegister::cpu_write and bfmPackToSig;
- M9: timedDelay handles coarse time resolution where sc_time(1, SC_NS) == SC_ZERO_TIME;
- H9/M16: rdy_vld_channel direct fast path excludes external-arb/peek, preserves post-sync
  val_ assignment (verified via operator= timestamp/delta instrumentation), and handles
  late observers during timed delay.
"""

import os
import subprocess
import sys
import tempfile

from test_watchdog_no_terminator import buildProbe

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PROBE_SRC = r'''
#include "systemc.h"
#include "logging.h"
#include "q_assert.h"
#include "bfmClockEdge.h"
#include "bfmContractCheck.h"
#include "hwRegister.h"
#include "hwMemory.h"
#include "timedDelay.h"
#include "rdy_vld_channel.h"
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>

static int failures = 0;
static void expect(bool ok, const char *what) {
    std::printf("%s: %s\n", ok ? "PASS" : "FAIL", what);
    if (!ok) ++failures;
}

// Packed struct with _scPackUsesPackedSt = true and _bitWidth = 12
struct Packed12St {
    uint16_t v = 0;
    static constexpr uint16_t _bitWidth = 12;
    static constexpr bool _scPackUsesPackedSt = true;
    static const char* getValueType(void) { return ""; }
    typedef uint16_t _packedSt;
    inline void pack(_packedSt &dst) const { dst = v; }
    inline void unpack(const _packedSt &src) { v = src; }
    inline sc_bv<12> sc_pack() const { sc_bv<12> p; p = v; return p; }
    inline void sc_unpack(const sc_bv<12> &p) { v = (uint16_t)p.to_uint64(); }
    inline std::string prt(bool = false) const { return std::to_string(v); }
    inline int64_t getStructValue() const { return v; }
};

// Datapath-style struct WITHOUT _scPackUsesPackedSt (must route via sc_pack/sc_unpack!)
struct CustomPackSt {
    uint32_t v = 0;
    mutable int scPackCalls = 0;
    mutable int scUnpackCalls = 0;
    static constexpr uint16_t _bitWidth = 32;
    typedef uint32_t _packedSt;
    inline void pack(_packedSt &dst) const { dst = 0xdeadbeefu; } // poison: must NOT be used!
    inline void unpack(const _packedSt &) { v = 0xdeadbeefu; }    // poison: must NOT be used!
    inline sc_bv<32> sc_pack() const { ++scPackCalls; sc_bv<32> p; p = v; return p; }
    inline void sc_unpack(const sc_bv<32> &p) { ++scUnpackCalls; v = (uint32_t)p.to_uint64(); }
    inline std::string prt(bool = false) const { return std::to_string(v); }
    inline int64_t getStructValue() const { return v; }
};

struct TrackedPayload {
    uint16_t v = 0;
    bool track = false;
    inline static sc_time lastAssignTime{SC_ZERO_TIME};
    inline static sc_dt::uint64 lastAssignDelta{0};
    inline static int assignCount{0};
    TrackedPayload() = default;
    TrackedPayload(const TrackedPayload &) = default;
    TrackedPayload &operator=(const TrackedPayload &rhs) {
        v = rhs.v;
        if (track) {
            lastAssignTime = sc_time_stamp();
            lastAssignDelta = sc_delta_count();
            ++assignCount;
        }
        return *this;
    }
    static const char* getValueType(void) { return ""; }
    inline std::string prt(bool = false) const { return std::to_string(v); }
    inline int64_t getStructValue() const { return v; }
};

struct DummyPortMod : sc_module {
    sc_port<sc_interface> p{"p"};
    sc_in<bool> clk{"clk"};
    bfmSameClockAnswer ans;
    bfmClockEdge edge{"edge"};
    SC_CTOR(DummyPortMod) { edge.clk(clk); }
};

struct DummyIntf : sc_prim_channel, virtual sc_interface {
    explicit DummyIntf(const char *n) : sc_prim_channel(n) {}
};

// Scenario: main (all non-aborting positive & negative checks)
static int runMain() {
    // --- H5/H6 & H10: clock sleep, bfmClocks::of(), sharedTiming ---
    sc_signal<bool> clkShared("clkShared"), clkLegacy("clkLegacy"), l18Clk("l18Clk");
    bfmDirectFall::rec *rL18 = bfmDirectFall::add(&l18Clk);
    DummyIntf ch1("ch1"), ch2("ch2");
    DummyPortMod mShared("mShared"), mLegacy("mLegacy");
    mShared.p(ch1); mShared.clk(clkShared);
    mLegacy.p(ch2); mLegacy.clk(clkLegacy);

    bfmDirectFall::rec *rShared = bfmDirectFall::add(&clkShared);
    rShared->sharedTiming = true;
    bfmDirectFall::rec *rLegacy = bfmDirectFall::add(&clkLegacy);
    // rLegacy intentionally keeps sharedTiming == false (legacy/UVM wrapper)

    bool qTrue = true, fFalse = false;
    bfmDirectFall::registerDut(&clkShared, &qTrue, &fFalse);
    bfmDirectFall::registerDut(&clkLegacy, &qTrue, &fFalse);

    bfmClocks::add(mShared.p, mShared.clk, &mShared.ans, /*sleepAware=*/true);
    bfmClocks::add(mLegacy.p, mLegacy.clk, &mLegacy.ans, /*sleepAware=*/true);

    // --- H7: _scPackUsesPackedSt exclusion ---
    hwRegister<CustomPackSt, 4> customReg;
    CustomPackSt cs; cs.v = 0x12345678u;
    customReg.write(cs);
    expect(customReg.cpu_read(0) == 0x12345678u,
           "H7: hwRegister routes struct without _scPackUsesPackedSt through sc_pack");
    customReg.cpu_write(0, 0x87654321u);
    expect(customReg.read().v == 0x87654321u,
           "H7: hwRegister routes cpu_write through sc_unpack when _scPackUsesPackedSt absent");

    sc_signal<sc_bv<32>> sig32("sig32");
    sc_bv<32> buf32;
    bfmPackToSig(sig32, buf32, cs);
    expect(cs.scPackCalls >= 1,
           "H7: bfmPackToSig routes struct without _scPackUsesPackedSt through sc_pack");

    // --- H9: rdy_vld_channel direct fast path, post-sync val_, external arb, peek, late observer ---
    rdy_vld_channel<Packed12St> rvExt("rvExt", "tb", BACKPRESSURE_ALLOWED);
    rdy_vld_channel<Packed12St> rvPeek("rvPeek", "tb", BACKPRESSURE_ALLOWED);
    rdy_vld_channel<Packed12St> rvLate("rvLate", "tb", BACKPRESSURE_ALLOWED);
    rvLate.setTimed(5, TIMED_DELAY_FIXED_INIT);
    sc_event extEv, lateEv;
    rvExt.setExternalEvent(&extEv);

    int fallCount = 0;
    int fastDone = 0, extDone = 0, peekDone = 0, lateDone = 0;
    sc_spawn([&]() {
        // Check H10: legacy wrapper never binds shared_
        expect(mShared.ans.shared() == rShared, "H10: sharedTiming=true wrapper binds bfmSameClockAnswer::shared_");
        expect(mLegacy.ans.shared() == nullptr, "H10: legacy wrapper (sharedTiming=false) keeps local edge tracking");

        // Simulate 1st rise + fall on rShared so timing is measured
        rShared->onRise(sc_time(5, SC_NS));
        wait(5, SC_NS);
        rShared->onFall();
        expect(rShared->trySleep(), "H5/H6: trySleep() succeeds when quiescent & sleepAware");
        rShared->wake();
        expect(!rShared->sleeping, "H5/H6: wake() clears sleeping");

        // Legacy wrapper must never sleep even if measured
        rLegacy->onRise(sc_time(5, SC_NS));
        wait(5, SC_NS);
        rLegacy->onFall();
        expect(!rLegacy->trySleep(),
               "H10: legacy wrapper never enables clock sleep");

        // Now an external observer calls bfmClocks::of() (registeredFifo / benchClock pattern)
        const sc_in<bool> *obsClk = bfmClocks::of(&ch1);
        expect(obsClk == &mShared.clk, "H5/H6: bfmClocks::of() returns clock port");
        expect(!rShared->trySleep(), "H5: bfmClocks::of() disables clock sleep for external observer");

        // L18: bfmClockActive registers a spawned process into knownProcs and removes it on exit
        {
            sc_event procDone;
            bool seenDuring = false;
            sc_spawn([&]() {
                bfmClockActive act(l18Clk);
                seenDuring = !rL18->knownProcs.empty() && rL18->isKnownProc(sc_get_current_process_handle());
                wait(1, SC_PS);
                procDone.notify();
            });
            wait(procDone);
            wait(SC_ZERO_TIME);
            expect(seenDuring && rL18->knownProcs.empty() && rL18->lastKnownProc == nullptr,
                   "L18: bfmClockActive removes terminated process from knownProcs and clears lastKnownProc");
        }
        ++fallCount;
    });

    // H9/M16/M23 test 1: reader-first AND writer-first fast path; prove destination val_
    // operator= runs strictly post-sync (per-instance track=true ignores internal channel copies)
    TrackedPayload::lastAssignTime = SC_ZERO_TIME;
    TrackedPayload::lastAssignDelta = 0;
    TrackedPayload::assignCount = 0;
    rdy_vld_channel<TrackedPayload> rvTracked("rvTracked", "tb", BACKPRESSURE_ALLOWED);
    rdy_vld_channel<TrackedPayload> rvTrackedWF("rvTrackedWF", "tb", BACKPRESSURE_ALLOWED);
    sc_dt::uint64 writerDelta = 0;
    sc_dt::uint64 wfWriterDelta = 0;
    sc_spawn([&]() {
        wait(1, SC_NS); // reader is ALREADY waiting in read(r) at t=0; handshake syncs at t=1 ns
        writerDelta = sc_delta_count();
        TrackedPayload w; w.v = 0x3a5;
        rvTracked.write(w);
        wfWriterDelta = sc_delta_count();
        TrackedPayload w2; w2.v = 0x7bc;
        rvTrackedWF.write(w2);
    });
    sc_spawn([&]() {
        TrackedPayload r; r.v = 0x111; r.track = true;
        rvTracked.read(r);
        expect(r.v == 0x3a5 && TrackedPayload::assignCount == 1
               && TrackedPayload::lastAssignTime == sc_time(1, SC_NS)
               && TrackedPayload::lastAssignDelta > writerDelta,
               "H9/M16/M23: rdy_vld fast path reader-first runs reader val_= strictly once at 1 ns & delta > writerDelta");
        wait(SC_ZERO_TIME); // let 2nd write arrive first (writer-first fast path)
        TrackedPayload::assignCount = 0;
        TrackedPayload::lastAssignDelta = 0;
        const sc_dt::uint64 wfReadStartDelta = sc_delta_count();
        TrackedPayload r2; r2.v = 0x222; r2.track = true;
        rvTrackedWF.read(r2);
        expect(r2.v == 0x7bc && TrackedPayload::assignCount == 1
               && TrackedPayload::lastAssignDelta > wfReadStartDelta
               && TrackedPayload::lastAssignDelta > wfWriterDelta,
               "H9/M23: rdy_vld fast path writer-first runs reader val_= strictly once after sync (> wfReadStartDelta & > wfWriterDelta)");
        ++fastDone;
    });

    // H9 test 2: reader waits on extEv BEFORE writer writes, proving extEv notification actually wakes it
    bool extWaited = false;
    sc_spawn([&]() {
        wait(1, SC_NS); // writer arrives strictly AFTER reader blocks on extEv
        Packed12St w; w.v = 0x222;
        rvExt.write(w);
    });
    sc_spawn([&]() {
        while (!rvExt.isActive()) {
            extWaited = true;
            wait(extEv);
        }
        Packed12St r;
        rvExt.read(r);
        expect(extWaited && r.v == 0x222 && sc_time_stamp() >= sc_time(1, SC_NS),
               "H9: rdy_vld external-arb reader blocks on extEv until writer notifies & transfers exact value");
        ++extDone;
    });

    // H9 test 3: peek reader arrives BEFORE writer writes, proving peek() blocks & wakes cleanly
    sc_spawn([&]() {
        wait(1, SC_NS); // writer arrives strictly AFTER reader calls peek()
        Packed12St w; w.v = 0x444;
        rvPeek.write(w);
    });
    sc_spawn([&]() {
        Packed12St p;
        rvPeek.peek(p);
        const sc_time peekAt = sc_time_stamp();
        Packed12St r;
        rvPeek.read(r);
        expect(peekAt >= sc_time(1, SC_NS) && p.v == 0x444 && r.v == 0x444,
               "H9: rdy_vld peek() blocks until writer arrives & reads exact value");
        ++peekDone;
    });

    // H9 test 4: late observer attaching external event during writer's timed delay
    sc_spawn([&]() {
        Packed12St w; w.v = 0x555;
        rvLate.write(w);
    });
    sc_spawn([&]() {
        wait(2, SC_NS); // mid-delay (delay is 5 ns)
        rvLate.setExternalEvent(&lateEv);
        while (!rvLate.isActive()) wait(lateEv);
        Packed12St r;
        rvLate.read(r);
        expect(r.v == 0x555 && sc_time_stamp() >= sc_time(5, SC_NS),
               "H9: late external observer during timed delay wakes & receives exact value");
        ++lateDone;
    });

    // Dynamic sc_find_object() observers on real SC_METHOD clock_step() modules:
    // 1) dynPosClk: enters clock sleep; observer wakes it at an EXACT nominal rise timestamp (5.5 ns)
    //    via cached posedge_event() and verifies ZERO missed rising edge + permanently awake exact period.
    // 2) dynFallClk: active 50%-duty clock; observer attaches negedge_event() mid-high-phase (2700 ps)
    //    and verifies sig->read()==true AND exact current-cycle falling edge at 3000 ps (H11).
    struct ClockStepMod : sc_module {
        SC_HAS_PROCESS(ClockStepMod);
        a2c_clock_signal sig;
        bfmDirectFall::rec *fall;
        sc_time half{500, SC_PS};
        bool started = false;
        int rises = 0;
        int maxRises = 20;
        void step() {
            if (rises >= maxRises) return;
            if (fall && fall->resuming) {
                fall->resuming = false;
                const sc_time now = sc_time_stamp();
                if (now < fall->nextEdgeAt) {
                    next_trigger(fall->nextEdgeAt - now);
                    return;
                }
            }
            if (started) {
                const bool rising = !sig.read();
                sig.write(rising);
                if (rising) {
                    ++rises;
                    if (fall) {
                        fall->onRise(half);
                    }
                } else {
                    if (fall) {
                        fall->onFall();
                        if (fall->trySleep()) {
                            next_trigger(fall->wakeEvent);
                            return;
                        }
                    }
                }
            }
            started = true;
            next_trigger(half);
        }
        ClockStepMod(sc_module_name nm, const char *sigName, bool *qPtr, bool *fPtr)
            : sc_module(nm), sig(sigName) {
            fall = bfmDirectFall::add(&sig);
            fall->sharedTiming = true;
            bfmDirectFall::registerDut(&sig, qPtr, fPtr);
            SC_METHOD(step);
        }
    };

    ClockStepMod posMod("posMod", "dynPosClk", &qTrue, &fFalse);
    bool qFalse = false;
    ClockStepMod fallMod("fallMod", "dynFallClk", &qFalse, &fFalse);

    bool dynPosDone = false;
    bool dynFallDone = false;

    // Observer 1: wake sleeping dynPosClk on an exact nominal rise timestamp (5.5 ns: firstRise=0.5 ns, period=1 ns)
    sc_spawn([&]() {
        wait(sc_time(5500, SC_PS)); // exact nominal rise while dynPosClk is sleeping!
        auto *sig = dynamic_cast<sc_signal_in_if<bool> *>(sc_find_object("posMod.dynPosClk"));
        expect(sig != nullptr && posMod.fall->sleeping,
               "H4/H5: dynPosClk found via sc_find_object and confirmed sleeping before wake");
        const sc_event &cachedPos = sig->posedge_event();
        wait(cachedPos);
        const sc_time t0 = sc_time_stamp();
        wait(cachedPos);
        const sc_time t1 = sc_time_stamp();
        wait(cachedPos);
        const sc_time t2 = sc_time_stamp();
        expect(t0 == sc_time(5500, SC_PS) && (t1 - t0) == sc_time(1, SC_NS) && (t2 - t1) == sc_time(1, SC_NS),
               "H4: waking sleeping clock on exact nominal rise delivers that rise & stays permanently awake");
        dynPosDone = true;
    });

    // Observer 2 (H11): attach negedge_event() mid-high-phase (2700 ps, cycle 3: rise=2500 ps, fall=3000 ps)
    sc_spawn([&]() {
        wait(sc_time(2700, SC_PS));
        auto *sig = dynamic_cast<sc_signal_in_if<bool> *>(sc_find_object("fallMod.dynFallClk"));
        expect(sig != nullptr && sig->read() == true,
               "H11: dynFallClk is genuinely HIGH at 2700 ps (mid-high-phase of cycle 3)");
        wait(sig->negedge_event());
        const sc_time fallAt = sc_time_stamp();
        expect(fallMod.fall->sleepBlocked && fallAt == sc_time(3000, SC_PS),
               "H11: negedge_event() delivers exact current-cycle falling edge at 3000 ps & blocks sleep");
        dynFallDone = true;
    });

    sc_start();
    expect(fallCount == 1, "clock observer test completed");
    expect(fastDone == 1 && extDone == 1 && peekDone == 1 && lateDone == 1,
           "all rdy_vld_channel sub-tests (fast, ext, peek, late) ran to completion");
    expect(dynPosDone && dynFallDone, "a2c_clock_signal SC_METHOD posedge-wake and exact 50%-duty negedge tests completed");
    return failures ? 1 : 0;
}

// Scenario: short_clock (M1: must fail via Q_ASSERT_CTX)
static int runShortClock() {
    sc_signal<bool> clk("shortClk");
    bfmDirectFall::rec *r = bfmDirectFall::add(&clk);
    r->sharedTiming = true;
    r->hasAnswer = true;
    sc_spawn([&]() {
        r->onRise(sc_time(2, SC_PS));
        wait(2, SC_PS); // < 4 * 1ps resolution!
        r->onFall();    // MUST assert!
    });
    sc_start();
    return errorCode::getExitCode();
}

// Scenario: reg_overflow (H8: hwRegister::cpu_write upper bits must assert)
static int runRegOverflow() {
    hwRegister<Packed12St, 2> reg;
    Packed12St bad; bad.v = 0x1000u; // bit 12 set past _bitWidth=12!
    reg.write(bad);
    reg.cpu_write(0, 0u); // MUST assert!
    return errorCode::getExitCode();
}

// Scenario: bfm_overflow (H8: bfmPackToSig upper bits must assert)
static int runBfmOverflow() {
    sc_signal<sc_bv<12>> sig("sig12");
    sc_bv<12> buf;
    Packed12St bad; bad.v = 0x1fffu; // bit 12 set past _bitWidth=12 -> MUST assert!
    bfmPackToSig(sig, buf, bad);
    return errorCode::getExitCode();
}

int sc_main(int argc, char *argv[]) {
    std::string mode = (argc > 1) ? argv[1] : "main";
    if (mode == "short_clock") return runShortClock();
    if (mode == "reg_overflow") return runRegOverflow();
    if (mode == "bfm_overflow") return runBfmOverflow();
    return runMain();
}
'''

COARSE_DELAY_SRC = r'''
#include <cstdio>
#include <cstdlib>
#include <string>
#include <systemc.h>
#include "timedDelay.h"

void q_assert_body(bool, const char *, int, std::string, std::string, std::string) { std::abort(); }
uint64_t randFactoryBase::gSeed = 1;

int sc_main(int, char *[]) {
    sc_set_time_resolution(10, SC_NS);
    timedDelay td("td");
    td.setTimed(20, TIMED_DELAY_FIXED_INIT);
    int fail = 0;
    sc_spawn([&]() {
        td.delay();
        if (sc_time_stamp() != sc_time(20, SC_NS)) {
            std::printf("FAIL: expected 20 ns, got %s\n", sc_time_stamp().to_string().c_str());
            fail = 1;
        }
        sc_stop();
    });
    sc_start();
    return fail;
}
'''

FAILURES = []


def check(ok, msg, detail=''):
    print(f"{'PASS' if ok else 'FAIL'}: {msg}")
    if not ok:
        if detail:
            print(detail)
        FAILURES.append(msg)


def main():
    sc_lib = os.environ.get('SYSTEMC_LIBDIR', '')
    with tempfile.TemporaryDirectory(prefix='perf_invariants_') as td:
        probe = buildProbe(td, probeSrc=PROBE_SRC)
        if not os.path.isfile(probe):
            check(False, 'build perf_invariants probe', probe)
            return 1
        env = dict(os.environ, LD_LIBRARY_PATH=f"{sc_lib}:{os.environ.get('LD_LIBRARY_PATH', '')}")

        # 1. Main positive & negative checks
        r = subprocess.run([probe, 'main'], capture_output=True, text=True, timeout=60, env=env)
        check(r.returncode == 0 and 'FAIL:' not in r.stdout,
              'main probe (H5/H6/H7/H9/H10)', r.stdout + r.stderr)

        # 2. Coarse time resolution (M9) in standalone binary (no static sc_time from simController)
        coarse_cpp = os.path.join(td, 'coarse.cpp')
        coarse_bin = os.path.join(td, 'coarse')
        with open(coarse_cpp, 'w') as f:
            f.write(COARSE_DELAY_SRC)
        sc_inc = os.environ.get('SYSTEMC_INCLUDE', os.environ.get('SYSTEMC_INCDIR', '/usr/include'))
        cxx = os.environ.get('CXX', 'clang++')
        cmd = [cxx, '-std=c++20', '-DSC_CPLUSPLUS=201703L', '-DSC_INCLUDE_DYNAMIC_PROCESSES',
               f'-I{ROOT}/common/systemc', f'-I{sc_inc}', coarse_cpp,
               f'-L{sc_lib}' if sc_lib else '-L/usr/lib', '-lsystemc', '-pthread', '-o', coarse_bin]
        c = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if c.returncode != 0:
            check(False, 'M9 build coarse_delay probe', c.stdout + c.stderr)
        else:
            r = subprocess.run([coarse_bin], capture_output=True, text=True, timeout=60, env=env)
            check(r.returncode == 0 and 'FAIL:' not in r.stdout,
                  'M9 coarse time resolution timedDelay fallback', r.stdout + r.stderr)

        # 3. Aborting assertion checks (M1, H8)
        for mode, label, want_substr in (
            ('short_clock', 'M1 short clock (<4 resolution steps) asserts in onFall', 'shorter than four time-resolution steps'),
            ('reg_overflow', 'H8 hwRegister::cpu_write upper-bit overflow asserts', 'more bits than its type'),
            ('bfm_overflow', 'H8 bfmPackToSig upper-bit overflow asserts', 'more bits than its type'),
        ):
            r = subprocess.run([probe, mode], capture_output=True, text=True, timeout=60, env=env)
            combined = r.stdout + r.stderr
            check(r.returncode != 0 and want_substr in combined, label, f"rc={r.returncode}\n{combined}")

        # 4. Generated struct default constructor must be `= default;` (non-user-provided)
        #    so value-initialization (T{}, T(), std::array<T,N>{}) zero-initializes under -O2.
        st_tmpl = open(os.path.join(ROOT, 'templates/systemc/structures.py')).read()
        check('{declStructName}() = default;' in st_tmpl and '{declStructName}() {{}}' not in st_tmpl,
              'structures.py emits non-user-provided default ctor (= default;) for -O2 zero-init')

    if FAILURES:
        print(f"SOME TESTS FAILED ({len(FAILURES)})")
        return 1
    print("ALL TESTS PASSED")
    return 0


if __name__ == '__main__':
    sys.exit(main())
