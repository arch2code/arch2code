#!/usr/bin/env python3
"""A reset sweep for ahb_src_bfm (SIMULATOR_INTEGRATION.md section 9.11,
ahb_testplan.md H9).

For each case (read, write, ERROR response, a read and a write waiting
behind the call of an earlier reset, and a locked read and a locked write
followed by a locked IDLE) the swept reset asserts at every 1 ns from 50 to
90 ns, the four clocks from the edge that takes the manager's transfer T1,
one and three deltas after each rising edge in that window, and at the
fractional times where the BFM samples or the model answers (FRACTIONAL),
there and one delta later. Its widths are 1 ns, 5 ns (half a clock) and
12 ns (more than a clock). The probe's comment gives the timing of each
case. At every point:

- From two time-resolution steps after the reset asserts until it releases,
  HREADYOUT is high and HRESP and HRDATA are 0.
- Every edge out of reset that ends an IDLE's data phase has HREADYOUT high
  and HRESP and HRDATA 0, so no response of an abandoned transfer is left.
- The model receives T1 only as far as the reset has not abandoned it: a
  read reaches the model at its edge (behind a busy call, when that call
  returns), a write at its HWDATA sample point.
- A lock the manager holds when the reset asserts is not released before
  the reset asserts, and is released before the reset releases, and none is held at the end; T1 of a locked case reaches
  the model locked.
- T1 completes only when its last edge (70 ns for the write, else 80 ns)
  comes before the reset,
  with its own data and response; the read after the reset, T2, completes
  with 1012 and OKAY.
- The BFM logs nothing and the exit status stays unset.

Every case also runs with the channel under setTimed(10) at a fixed delay,
which delays the BFM's sendAddr() and the model's sendResp(), so the reset
also lands inside a delayed call. Those points are judged against the run
with the same delay and no swept reset: the pin checks and T2 hold
as above; T1 completes, with the data and response of that run, only when
the reset asserts after the edge where T1 completed there; the model gets
that run's calls, less T1 when the reset abandons T1 before the BFM's call
takes it, and gets T1 whenever T1 completes.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile

from test_watchdog_no_terminator import buildProbe

PROBE_SRC = r"""
#include "systemc.h"
#include "logging.h"
#include "q_assert.h"
#include "ahb_bfm.h"
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <format>
#include <string>

template <unsigned W>
struct pl
{
    static constexpr unsigned _bitWidth = W;
    static constexpr unsigned _byteWidth = (W + 7) / 8;
    static constexpr unsigned _packedSize = (_byteWidth + 7) >> 3;
    typedef uint64_t _packedSt[_packedSize];
    uint64_t value = 0;
    void pack(_packedSt &v) const { v[0] = value; }
    void unpack(const _packedSt &v) { value = v[0]; }
    static const char *getValueType() { return ""; }
    uint64_t getStructValue() const { return value; }
    std::string prt(bool = false) const { return std::to_string(value); }
    bool operator==(const pl &o) const { return value == o.value; }
    sc_bv<W> sc_pack() const { return sc_bv<W>(value); }
    void sc_unpack(const sc_bv<W> &v) { value = v.to_uint64(); }
};
using A = pl<32>;
using D = pl<32>;
using VA = sc_bv<32>;
using VD = sc_bv<32>;
using pinsT = ahb_hdl_if<VA, VD>;

// One sweep point: a case, the time in ns where the swept reset asserts, the
// deltas after that timestep's first delta where it asserts, and its width
// in ns. The clock is 10 ns, high for the first 5 ns of each period. A boot
// reset ends at 25 ns. The manager's transfer T1, at address 4, is taken at
// the 50 ns edge. read: the model answers T1 at 66.5 ns, in a low phase, so
// its data phase ends at the 80 ns edge. err: it answers ERROR at 62.5 ns,
// in a high phase, and the second ERROR cycle ends at 80 ns. write: T1 writes
// 0x44, read at the 54.999 ns sample point, and the model answers it at
// 63.5 ns, in a high phase, so its data phase ends at 70 ns. behindRead and behindWrite: the
// manager first reads address 0 at the 30 ns edge, the model holds that call
// until 74.5 ns, and a reset from 35 to 37 ns abandons it, so T1 waits behind
// it and its data phase ends at 80 ns. lockRead and lockWrite: as read and
// write, with HMASTLOCK high on T1 and through the IDLE after it until
// 101 ns, so the BFM releases the lock at the 110 ns edge; the manager drops
// HMASTLOCK as a reset asserts and keeps it low after it. After the swept reset the manager reads address 12 at the 120 ns edge
// (T2). The model answers every other call at once with its address plus 1000.
SC_MODULE( probe )
{
    sc_clock clk;
    sc_signal<bool> rst_n;
    ahb_channel<A, D> ch;
    pinsT hdl;
    ahb_src_bfm<A, D, VA, VD> bfm;
    const std::string kase;
    const double tAssert;
    const int deltas;
    const double width;
    const bool behind, write, locked;
    bool lockHold = false;
    std::string recv, bad, t1 = "0", t2 = "0";
    std::uint64_t doneAt = 0, t1At = 0;
    bool dpIdle = true;
    sc_time assertAt = sc_max_time();
    sc_event pinCheck;
    SC_HAS_PROCESS( probe );
    probe( sc_module_name n, const std::string &k, double t, int d, double w, int delayNs )
        : sc_module( n ), clk( "clk", 10, SC_NS ), ch( "ch", "tb" ), bfm( "bfm" ), kase( k ), tAssert( t ), deltas( d ),
          width( w ), behind( k.starts_with( "behind" ) ), write( k == "write" || k == "behindWrite" || k == "lockWrite" ),
          locked( k.starts_with( "lock" ) )
    {
        bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        ch.setTimed( delayNs, TIMED_DELAY_FIXED_INIT );
        SC_THREAD( resetter ); SC_THREAD( manager ); SC_THREAD( subordinate ); SC_THREAD( run );
        SC_METHOD( followReady ); sensitive << hdl.hreadyout;
        SC_METHOD( inReset ); sensitive << hdl.hreadyout << hdl.hresp << hdl.hrdata << pinCheck; dont_initialize();
        SC_METHOD( atEdge ); sensitive << clk.posedge_event() << rst_n.negedge_event(); dont_initialize();
        SC_METHOD( dropLock ); sensitive << rst_n.negedge_event(); dont_initialize();
        SC_METHOD( unlocked ); sensitive << ch.hmastUnlockEvent(); dont_initialize();
    }
    void at( double ns ) { if (sc_time( ns, SC_NS ) > sc_time_stamp()) { wait( sc_time( ns, SC_NS ) - sc_time_stamp() ); } }
    void followReady() { hdl.hready = hdl.hreadyout.read(); }
    std::string pinsNow()
    {
        return std::format( "{}{}{}", (int)hdl.hreadyout.read(), (int)hdl.hresp.read(), hdl.hrdata.read().to_uint64() );
    }
    // From two time-resolution steps after a reset asserts until it releases,
    // HREADYOUT is high and HRESP and HRDATA are 0.
    void inReset()
    {
        if (!rst_n && sc_time_stamp() >= assertAt + 2 * sc_get_time_resolution() &&
            (!hdl.hreadyout.read() || hdl.hresp.read() || hdl.hrdata.read().to_uint64() != 0)) {
            bad += std::format( "reset@{}:{},", sc_time_stamp().value(), pinsNow() );
        }
    }
    // Every edge out of reset that ends the data phase of an IDLE has the
    // zero-wait OKAY with HRDATA 0. A reset cancels the manager's transfers,
    // so the data phase after one is an IDLE's.
    void atEdge()
    {
        if (rst_n.negedge() || !rst_n) { dpIdle = true; return; }
        if (sc_time_stamp() > sc_time( 30, SC_NS ) && dpIdle &&
            (!hdl.hreadyout.read() || hdl.hresp.read() || hdl.hrdata.read().to_uint64() != 0)) {
            bad += std::format( "edge@{}:{},", sc_time_stamp().value(), pinsNow() );
        }
        if (hdl.hreadyout.read()) {
            const unsigned t = hdl.htrans.read().to_uint();
            dpIdle = !(hdl.hsel.read() && (t == AHBTRANS_NONSEQ || t == AHBTRANS_SEQ));
        }
    }
    // A manager in reset drives IDLE, and HMASTLOCK low.
    void dropLock() { lockHold = false; }
    // The manager holds the lock from T1 through the locked IDLE until the
    // swept reset or 101 ns, and every point resets before then, so the lock
    // is not released before the reset asserts. With tAssert 0 there is no
    // swept reset, and the BFM releases the lock at the 110 ns edge.
    void unlocked()
    {
        if (tAssert > 0 && sc_time_stamp() < assertAt) { bad += std::format( "earlyUnlock@{},", sc_time_stamp().value() ); }
    }
    void assertReset()
    {
        rst_n = 0;
        assertAt = sc_time_stamp();
        pinCheck.notify( 2 * sc_get_time_resolution() );
    }
    void resetter()
    {
        rst_n = 0;
        at( 25 );
        rst_n = 1;
        if (behind) {
            at( 35 );
            assertReset();
            at( 37 );
            rst_n = 1;
        }
        if (tAssert <= 0) { return; }
        at( tAssert );
        for (int i = 0; i < deltas; i++) { wait( SC_ZERO_TIME ); }
        assertReset();
        wait( sc_time( width, SC_NS ) );
        // A lock held as the reset asserted is released in the reset.
        if (ch.hmastLocked()) { bad += std::format( "lockAtRelease@{},", sc_time_stamp().value() ); }
        rst_n = 1;
    }
    void address( bool on, unsigned addr, bool wr )
    {
        hdl.hsel = on; hdl.htrans = on ? AHBTRANS_NONSEQ : AHBTRANS_IDLE; hdl.haddr = VA( addr );
        hdl.hwrite = on && wr; hdl.hsize = 2; hdl.hburst = AHBBURST_SINGLE; hdl.hprot = 0;
        hdl.hmastlock = ( on && locked && addr == 4 ) || lockHold;
    }
    // Drives a NONSEQ from now and returns at the edge that takes it, true, or
    // false at an edge in reset, which cancels it. The data phase then runs
    // to its last edge, or to a reset. Returns "1:<hrdata>:<hresp>" for a
    // transfer that completes, else "0".
    std::string transfer( unsigned addr, bool wr, std::uint64_t wdata )
    {
        address( true, addr, wr );
        do { wait( clk.posedge_event() ); } while (rst_n && !hdl.hready.read());
        address( false, 0, false );
        if (!rst_n) { return "0"; }
        if (wr) { hdl.hwdata = VD( wdata ); }
        std::string done = "0";
        while (true) {
            wait( clk.posedge_event() | rst_n.negedge_event() );
            if (!rst_n) { break; }
            if (clk.posedge() && hdl.hready.read()) {
                done = std::format( "1:{}:{}", hdl.hrdata.read().to_uint64(), (int)hdl.hresp.read() );
                doneAt = sc_time_stamp().value();
                break;
            }
        }
        hdl.hwdata = VD( 0 );
        return done;
    }
    void manager()
    {
        address( false, 0, false );
        hdl.hwdata = VD( 0 );
        if (behind) {
            at( 26 );
            transfer( 0, false, 0 );
        }
        at( 45 );
        lockHold = locked;
        t1 = transfer( 4, write, 0x44 );
        t1At = doneAt;
        if (lockHold && rst_n) { wait( sc_time( 101, SC_NS ) - sc_time_stamp(), rst_n.negedge_event() ); }
        lockHold = false;
        hdl.hmastlock = false;
        at( 115 );
        t2 = transfer( 12, false, 0 );
    }
    void subordinate()
    {
        while (true) {
            ahbAddrSt<A> a;
            D d;
            bool lock;
            ch.receiveAddr( a, d, lock );
            recv += std::format( "{}:{:x}:{},", a.haddr.value, a.hwrite ? d.value : 0, (int)lock );
            ahbRespSt<D> r;
            r.hrdata.value = a.haddr.value + 1000;
            if (a.haddr.value == 4 && !behind) {
                at( kase == "read" || kase == "lockRead" ? 66.5 : kase == "err" ? 62.5 : 63.5 );
                r.hresp = kase == "err";
            }
            if (a.haddr.value == 0 && behind) { at( 74.5 ); }
            ch.sendResp( r );
        }
    }
    void run()
    {
        at( 300 );
        if (ch.hmastLocked()) { bad += "lockAtEnd,"; }
        std::printf( "rec recv=%s t1=%s t1At=%llu t2=%s bad=%s\n", recv.c_str(), t1.c_str(), (unsigned long long)t1At, t2.c_str(),
                     bad.c_str() );
        sc_stop();
    }
};

int sc_main( int argc, char *argv[] )
{
    logging::GetInstance().setDefaultVerbosity( VERBOSITY_MEDIUM );
    if (argc < 6) { return 2; }
    probe p( "p", argv[1], std::atof( argv[2] ), std::atoi( argv[3] ), std::atof( argv[4] ), std::atoi( argv[5] ) );
    sc_start();
    std::printf( "errorCode %d %s\n", errorCode::getExitCode(), errorCode::getErrorString().c_str() );
    std::printf( "probe done\n" );
    return 0;
}
"""

CASES = ['read', 'err', 'write', 'behindRead', 'behindWrite', 'lockRead', 'lockWrite']
EDGES = [50, 60, 70, 80, 90]
# The offer and last sample points of the clocks from 50 to 70 ns, and the
# model's answer times.
FRACTIONAL = [52.5, 54.999, 62.5, 63.5, 64.999, 66.5, 72.5, 74.5, 74.999]
POINTS = ([(t, 0) for t in range(50, 91)] + [(t, d) for t in EDGES for d in (1, 3)] +
          [(t, d) for t in FRACTIONAL for d in (0, 1)])
WIDTHS = [1, 5, 12]
DELAY = 10
# The reference run under the delay has no swept reset.
NO_RESET = 0
FAILURES = []


def expected(case, t, d):
    """The model's calls and T1's outcome at a sweep point."""
    taken = not (t == 50 and d == 0)
    lock = int(case.startswith('lock'))
    if case in ('read', 'err', 'lockRead'):
        recv = [f'4:0:{lock}'] if taken else []
    elif case in ('write', 'lockWrite'):
        recv = [f'4:44:{lock}'] if t >= 54.999 else []
    else:
        # The held call returns at 74.5 ns, a few deltas into the timestep. A
        # read behind it then goes to the model unless the reset asserted in
        # that timestep's first delta; a write behind it still waits for its
        # HWDATA sample point, 74.999 ns.
        if case == 'behindWrite':
            gets = t >= 74.999
        else:
            gets = t > 74.5 or (t == 74.5 and d > 0)
        recv = ['0:0:0'] + (['4:44:0' if case == 'behindWrite' else '4:0:0'] if gets else [])
    recv = ''.join(r + ',' for r in recv + ['12:0:0'])
    end = 70 if case in ('write', 'lockWrite') else 80
    done = t > end or (t == end and d > 0)
    t1 = '0'
    if done:
        t1 = '1:1004:1' if case == 'err' else '1:0:0' if case in ('write', 'behindWrite', 'lockWrite') else '1:1004:0'
    return recv, t1


def runPoint(binPath, case, t, d, w, delay):
    """Runs one point. Returns the record fields, or None, and the reasons the
    run itself fails: status, BFM logs, exit status and the pin checks."""
    try:
        run = subprocess.run([binPath, case, str(t), str(d), str(w), str(delay)], capture_output=True, text=True,
                             timeout=60, env=dict(os.environ, LD_LIBRARY_PATH=os.environ.get('SYSTEMC_LIBDIR', '')))
    except subprocess.TimeoutExpired:
        return None, ["does not finish within 60 s"]
    output = run.stdout + run.stderr
    why = []
    if run.returncode != 0 or 'probe done' not in output:
        why.append(f"status {run.returncode}")
    bfm = [line for line in output.splitlines() if line.startswith('p.bfm:')]
    if bfm:
        why.append(f"BFM logs {bfm}")
    code = re.search(r'^errorCode (-?\d+) (.*)$', output, re.M)
    if code is None or code.group(1) != '-1':
        why.append(f"exit status {code.group(0) if code else None}")
    rec = re.search(r'^rec recv=(?P<recv>\S*) t1=(?P<t1>\S+) t1At=(?P<t1At>\d+) t2=(?P<t2>\S+) bad=(?P<bad>\S*)$',
                    output, re.M)
    if rec is None:
        return None, why + ["no record"]
    if rec['bad']:
        why.append(f"pins {rec['bad']}")
    if rec['t2'] != '1:1012:0':
        why.append(f"T2 {rec['t2']}, want 1:1012:0")
    return rec.groupdict(), why


def judgeDelayed(t, d, rec, ref):
    """A point under the delay, against the reference run with the same delay."""
    why = []
    end = int(ref['t1At'])
    tPs = round(t * 1000)
    done = tPs > end or (tPs == end and d > 0)
    if rec['t1'] != (ref['t1'] if done else '0'):
        why.append(f"T1 {rec['t1']}, want {ref['t1'] if done else '0'} (T1 completes at {end} ps with no reset)")
    calls = [c for c in ref['recv'].split(',') if c]
    t1Call = [c for c in calls if c.startswith('4:')]
    without = ''.join(c + ',' for c in calls if not c.startswith('4:'))
    allowed = [ref['recv']] if done else [ref['recv'], without]
    if rec['recv'] not in allowed or len(t1Call) != 1:
        why.append(f"model got {rec['recv']}, want one of {allowed}")
    return why


def test_ahb_reset_sweep():
    tmpdir = tempfile.mkdtemp(prefix='a2c_ahb_reset_sweep_')
    failing = []
    try:
        binPath = buildProbe(tmpdir, PROBE_SRC)
        if not os.path.isfile(binPath):
            FAILURES.append(f"probe must build and link: {binPath}")
            print(f"  FAIL: probe must build and link: {binPath}")
            return
        total = 0
        for case in CASES:
            ref, why = runPoint(binPath, case, NO_RESET, 0, 0, DELAY)
            if ref is None or why or ref['t1'] == '0':
                failing.append(f"{case} delay={DELAY}ns reference run: {'; '.join(why) or 'T1 does not complete'}")
                ref = None
            for delay in (0, DELAY):
                if delay and ref is None:
                    continue
                for t, d in POINTS:
                    for w in WIDTHS:
                        total += 1
                        point = f"{case} delay={delay}ns t={t}ns d={d} w={w}ns"
                        rec, why = runPoint(binPath, case, t, d, w, delay)
                        if rec is not None and delay:
                            why += judgeDelayed(t, d, rec, ref)
                        elif rec is not None:
                            recvWant, t1Want = expected(case, t, d)
                            if rec['recv'] != recvWant:
                                why.append(f"model got {rec['recv']}, want {recvWant}")
                            if rec['t1'] != t1Want:
                                why.append(f"T1 {rec['t1']}, want {t1Want}")
                        if why:
                            failing.append(f"{point}: {'; '.join(why)}")
        for f in failing:
            print(f"  FAIL: {f}")
        print(f"  {total - len(failing)} of {total} sweep points pass")
        if failing:
            FAILURES.append(f"{len(failing)} failing sweep points")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)

if __name__ == '__main__':
    test_ahb_reset_sweep()
    if FAILURES:
        print(f"  SOME TESTS FAILED ({len(FAILURES)})")
        sys.exit(1)
    print("  ALL TESTS PASSED!")
