#!/usr/bin/env python3
"""The rdy_vld BFMs recover from a reset in the middle of a transfer (G9).

The BFM bench cannot reach this case: the co-simulation wrapper owns reset
and asserts it only at the start. The probe drives each BFM's hdl_if pins
from a SystemC thread that stands in for the RTL. Each stand-in honours
reset as RTL does: a sender drops vld in reset and offers the same beat again
after it, and a receiver holds rdy low in reset and counts no transfer there.
The model side has no reset (SIMULATOR_INTEGRATION.md section 10.1), so it
keeps its place in the sequence.

A second reset asserts while a transfer is outstanding:

- dstStalled: a model writer behind a dst BFM, its beat on the pins and the
  HDL receiver stalled across the reset;
- dstBurst: the same with a multicycle channel of four-beat bursts, the
  reset landing after two beats of a burst;
- srcAway: an HDL sender behind a src BFM whose model reader is away across
  the reset, so the beat waits under vld;
- srcPoll: the same with a reader that polls isActive(). The BFM withdraws
  the offer while reset is asserted, so isActive() is false there;
- srcBurst: an HDL sender on a multicycle channel that idles after two
  beats of a burst, the reset landing in that idle;
- dstCall: a model writer behind a dst BFM that writes its second beat
  inside the reset, in the clock's low phase. The BFM holds the call and
  drives vld only from one step after the first edge out of reset.

Each expects every beat to reach the other side once and in order, no
transfer on an edge in reset, and no BFM contract report. In dstStalled and
dstBurst the dst BFM lowers the stalled beat's vld and data one time
resolution step after rst_n falls, keeps vld low on every edge in reset, and
drives the beat again after the reset, where the HDL takes it once. The probe
checks all three.

dstCall stands alone: no beat is on the pins when the reset asserts, so the
BFM drives no vld on an edge in reset.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile

from test_watchdog_no_terminator import buildProbe

PROBE_SRC = """
#include "systemc.h"
#include "logging.h"
#include "q_assert.h"
#include "rdy_vld_bfm.h"
#include <cstdint>
#include <cstdio>
#include <format>
#include <memory>
#include <string>
#include <vector>

struct wordSt {
    std::uint64_t w = 0;
    static constexpr std::uint16_t _bitWidth = 64;
    static constexpr std::uint16_t _byteWidth = 8;
    typedef std::uint64_t _packedSt;
    static const char* getValueType() { return ""; }
    std::uint64_t getStructValue() const { return w; }
    void pack( _packedSt& v ) const { v = w; }
    void unpack( const _packedSt& v ) { w = v; }
    sc_bv<64> sc_pack() const { sc_bv<64> p; p = w; return p; }
    void sc_unpack( sc_bv<64> p ) { w = p.to_uint64(); }
    std::string prt( bool = false ) const { return std::format( "0x{:016x}", w ); }
    bool operator==( const wordSt& o ) const { return w == o.w; }
};

using rvHdl = rdy_vld_hdl_if<sc_bv<64>>;

constexpr int BEATS = 8;

std::uint64_t nowNs() { return sc_time_stamp().value() / 1000; }

std::string join( const std::vector<std::uint64_t> &v )
{
    std::string s;
    for (auto x : v) { s += std::format( "{},", x ); }
    return s;
}

// A multicycle channel of four-beat bursts.
std::unique_ptr<rdy_vld_channel<wordSt>> channel( bool burst )
{
    if (burst) {
        return std::make_unique<rdy_vld_channel<wordSt>>( "ch", "tb", BACKPRESSURE_ALLOWED, "fixed_size", 4 * sizeof( wordSt ), "" );
    }
    return std::make_unique<rdy_vld_channel<wordSt>>( "ch", "tb", BACKPRESSURE_ALLOWED );
}

// A model writer behind a dst BFM. The HDL receiver takes `stallAfter` beats,
// holds rdy low from then until the first edge out of the second reset, and
// is ready on every edge after. In reset rdy is low and nothing transfers.
// fallMonitor() records vld and data one time-resolution step after the
// second reset asserts.
SC_MODULE( dstReset )
{
    sc_in<bool> clk, rst_n;
    std::unique_ptr<rdy_vld_channel<wordSt>> ch;
    rdy_vld_out<wordSt> out;
    rvHdl hdl;
    rdy_vld_dst_bfm<wordSt, sc_bv<64>> bfm;
    bool burst;
    int stallAfter;
    std::vector<std::uint64_t> times, vals, vldInReset, vldAtFall, dataAtFall;

    SC_HAS_PROCESS( dstReset );
    dstReset( sc_module_name n, bool burst_, int stallAfter_ )
      : sc_module( n ), ch( channel( burst_ ) ), out( "out" ), bfm( "bfm" ), burst( burst_ ), stallAfter( stallAfter_ )
    {
        out( *ch ); bfm.if_p( *ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( model ); SC_THREAD( hdlThread ); SC_THREAD( fallMonitor );
    }
    void model()
    {
        for (int i = 0; i < BEATS; i++) {
            wordSt v; v.w = i;
            if (burst) { out->writeClocked( v ); } else { out->write( v ); }
        }
    }
    void fallMonitor()
    {
        do { wait( rst_n.negedge_event() ); } while (nowNs() < 30);
        wait( sc_get_time_resolution() );
        vldAtFall.push_back( hdl.vld.read() );
        dataAtFall.push_back( sc_bv<64>( hdl.data.read() ).to_uint64() );
    }
    void hdlThread()
    {
        bool released = false, resetSeen = false;
        hdl.rdy = 0;
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) {
                if (!times.empty()) { resetSeen = true; vldInReset.push_back( hdl.vld.read() ); }
                hdl.rdy = 0;
                continue;
            }
            if (hdl.vld && hdl.rdy) {
                times.push_back( nowNs() );
                vals.push_back( sc_bv<64>( hdl.data.read() ).to_uint64() );
            }
            released = released || resetSeen;
            hdl.rdy = released || (int)vals.size() < stallAfter;
        }
    }
    void print() { std::printf( "rec %s times=%s recv=%s vldInReset=%s vldAtFall=%s dataAtFall=%s\\n", name(), join( times ).c_str(), join( vals ).c_str(), join( vldInReset ).c_str(), join( vldAtFall ).c_str(), join( dataAtFall ).c_str() ); }
};

// An HDL sender behind a src BFM. It offers BEATS beats back to back, drops
// vld in reset and offers the same beat again after it. With `gapAfter` it
// drops vld after that many beats and offers the next one only once the
// second reset has passed. The model reader takes `awayAfter` beats, then is
// away until `backNs`. With poll it reads only while isActive() is true, and
// the probe samples isActive() in reset.
SC_MODULE( srcReset )
{
    sc_in<bool> clk, rst_n;
    std::unique_ptr<rdy_vld_channel<wordSt>> ch;
    rdy_vld_in<wordSt> in;
    rvHdl hdl;
    rdy_vld_src_bfm<wordSt, sc_bv<64>> bfm;
    bool burst, poll;
    int awayAfter, gapAfter;
    std::uint64_t backNs;
    sc_event offered;
    std::vector<std::uint64_t> times, recv, activeInReset;

    SC_HAS_PROCESS( srcReset );
    srcReset( sc_module_name n, bool burst_, bool poll_, int awayAfter_, std::uint64_t backNs_, int gapAfter_ )
      : sc_module( n ), ch( channel( burst_ ) ), in( "in" ), bfm( "bfm" ), burst( burst_ ), poll( poll_ ),
        awayAfter( awayAfter_ ), gapAfter( gapAfter_ ), backNs( backNs_ )
    {
        in( *ch ); bfm.if_p( *ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        if (poll) { ch->setExternalEvent( &offered ); }
        SC_THREAD( model ); SC_THREAD( hdlThread ); SC_THREAD( activeMonitor );
    }
    void model()
    {
        while (true) {
            if ((int)recv.size() == awayAfter && nowNs() < backNs) { wait( sc_time( backNs, SC_NS ) - sc_time_stamp() ); }
            while (poll && !ch->isActive()) { wait( offered ); }
            wordSt v;
            if (burst) { in->readClocked( v ); } else { in->read( v ); }
            recv.push_back( v.w );
        }
    }
    void hdlThread()
    {
        int sent = 0;
        bool resetSeen = false;
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) { resetSeen = resetSeen || sent > 0; hdl.vld = 0; continue; }
            if (hdl.vld && hdl.rdy) { times.push_back( nowNs() ); sent++; }
            hdl.vld = sent < BEATS && (sent != gapAfter || resetSeen);
            wordSt v; v.w = sent; hdl.data = v.sc_pack();
        }
    }
    // isActive() at the falling edge after each rising edge in the second
    // reset, where the BFM and the HDL have both seen it.
    void activeMonitor()
    {
        while (true) {
            wait( clk.posedge_event() );
            const bool inReset = !rst_n && nowNs() > 30;
            wait( clk.negedge_event() );
            if (inReset) { activeInReset.push_back( ch->isActive() ); }
        }
    }
    void print() { std::printf( "rec %s times=%s recv=%s activeInReset=%s\\n", name(), join( times ).c_str(), join( recv ).c_str(), join( activeInReset ).c_str() ); }
};

// A model writer behind a dst BFM. It writes beat 0, then the rest from
// 77 ns, inside the second reset. The HDL receiver is ready on every edge out
// of reset and records vld on each edge in reset.
SC_MODULE( dstCall )
{
    sc_in<bool> clk, rst_n;
    std::unique_ptr<rdy_vld_channel<wordSt>> ch;
    rdy_vld_out<wordSt> out;
    rvHdl hdl;
    rdy_vld_dst_bfm<wordSt, sc_bv<64>> bfm;
    std::vector<std::uint64_t> times, vals, vldInReset;

    SC_HAS_PROCESS( dstCall );
    dstCall( sc_module_name n ) : sc_module( n ), ch( channel( false ) ), out( "out" ), bfm( "bfm" )
    {
        out( *ch ); bfm.if_p( *ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( model ); SC_THREAD( hdlThread );
    }
    void model()
    {
        for (int i = 0; i < BEATS; i++) {
            if (i == 1) { wait( sc_time( 77, SC_NS ) - sc_time_stamp() ); }
            wordSt v; v.w = i;
            out->write( v );
        }
    }
    void hdlThread()
    {
        hdl.rdy = 0;
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) {
                if (nowNs() > 0 && hdl.vld) { vldInReset.push_back( nowNs() ); }
                hdl.rdy = 0;
                continue;
            }
            if (hdl.vld && hdl.rdy) {
                times.push_back( nowNs() );
                vals.push_back( sc_bv<64>( hdl.data.read() ).to_uint64() );
            }
            hdl.rdy = 1;
        }
    }
    void print() { std::printf( "rec %s times=%s recv=%s vldInReset=%s\\n", name(), join( times ).c_str(), join( vals ).c_str(), join( vldInReset ).c_str() ); }
};

SC_MODULE( probe )
{
    sc_clock clk;
    sc_signal<bool> rstLate, rstEarly;
    dstReset dstStalled, dstBurst;
    srcReset srcAway, srcPoll, srcBurst;
    dstCall dstCallMid;

    SC_HAS_PROCESS( probe );
    probe( sc_module_name n )
      : sc_module( n ), clk( "clk", 10, SC_NS ),
        dstStalled( "dstStalled", false, 3 ), dstBurst( "dstBurst", true, 2 ),
        srcAway( "srcAway", false, false, 3, 120, -1 ), srcPoll( "srcPoll", false, true, 3, 120, -1 ),
        srcBurst( "srcBurst", true, false, BEATS, 0, 2 ), dstCallMid( "dstCallMid" )
    {
        for (auto *m : { &dstStalled, &dstBurst }) { m->clk( clk ); m->rst_n( rstLate ); }
        for (auto *m : { &srcAway, &srcPoll }) { m->clk( clk ); m->rst_n( rstLate ); }
        srcBurst.clk( clk ); srcBurst.rst_n( rstEarly );
        dstCallMid.clk( clk ); dstCallMid.rst_n( rstLate );
        SC_THREAD( run );
    }

    // Both resets repeat the boot reset to 25 ns. rstLate asserts again from
    // 75 to 95 ns, over the 80 and 90 ns edges. rstEarly asserts again from
    // 55 to 75 ns, over the 60 and 70 ns edges, after srcBurst's beats at 40
    // and 50 ns, the first two of its first burst. srcBurst's HDL idles from
    // the 50 ns edge to the reset, so no beat is on the pins at a reset edge.
    void run()
    {
        rstLate = 0;
        rstEarly = 0;
        wait( 25, SC_NS );
        rstLate = 1;
        rstEarly = 1;
        wait( 30, SC_NS );
        rstEarly = 0;
        wait( 20, SC_NS );
        rstEarly = 1;
        rstLate = 0;
        wait( 20, SC_NS );
        rstLate = 1;
        wait( 1, SC_US );
        dstStalled.print(); dstBurst.print();
        srcAway.print(); srcPoll.print(); srcBurst.print(); dstCallMid.print();
        sc_stop();
    }
};

int sc_main( int, char *[] )
{
    // A BFM reads the default verbosity when it is built, as sc_main does in a real run.
    logging::GetInstance().setDefaultVerbosity( VERBOSITY_MEDIUM );
    probe p( "p" );
    sc_start();
    std::printf( "probe done\\n" );
    return 0;
}
"""

FAILURES = []
BEATS = 8
IN_ORDER = list(range(BEATS))
# Each scenario's second reset, as the edges it covers.
LATE_RESET_EDGES = (80, 90)
EARLY_RESET_EDGES = (60, 70)


def check(condition, message):
    print(f"  {'PASS' if condition else 'FAIL'}: {message}")
    if not condition:
        FAILURES.append(message)


def parseRecords(output):
    def ints(s):
        return [int(v) for v in s.split(',') if v]
    return {m.group(1): {k: ints(v) for k, v in re.findall(r'(\w+)=([\d,]*)', m.group(2))}
            for m in re.finditer(r'^rec p\.(\w+) (.*)$', output, re.M)}


def bfmLines(output, scenario):
    return [line for line in output.splitlines() if line.startswith(f'p.{scenario}.bfm:')]


def test_rdy_vld_reset_probe():
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix='a2c_rdy_vld_reset_')
    try:
        binPath = buildProbe(tmpdir, PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"reset probe must build and link: {binPath}")
            return
        try:
            run = subprocess.run([binPath], capture_output=True, text=True, timeout=60,
                                 env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
        except subprocess.TimeoutExpired:
            check(False, "reset probe finishes within 60 s")
            return
        output = run.stdout + run.stderr
        check(run.returncode == 0 and 'probe done' in output, f"reset probe runs to completion (status {run.returncode})")
        records = parseRecords(output)

        for scenario, edges in [('dstStalled', LATE_RESET_EDGES), ('dstBurst', LATE_RESET_EDGES),
                                ('srcAway', LATE_RESET_EDGES), ('srcPoll', LATE_RESET_EDGES),
                                ('srcBurst', EARLY_RESET_EDGES)]:
            rec = records.get(scenario, {})
            check(rec.get('recv') == IN_ORDER, f"{scenario} delivers all {BEATS} beats once and in order ({rec})")
            times = rec.get('times', [])
            check(len(times) == BEATS and not any(t in edges for t in times),
                  f"{scenario} transfers {BEATS} beats, none on an edge in reset (times={times})")
            check(bfmLines(output, scenario) == [],
                  f"{scenario} logs no BFM contract report (got {bfmLines(output, scenario)})")

        # The reset lands after two beats of the first burst, which completes
        # after it.
        rec = records.get('srcBurst', {})
        times = rec.get('times', [])
        check(times[:2] == [40, 50] and len(times) > 2 and times[2] > 70,
              f"srcBurst: the reset falls inside the first burst, after its beats at 40 and 50 ns (times={times})")
        rec = records.get('dstBurst', {})
        times = rec.get('times', [])
        check(times[:2] == [40, 50] and len(times) > 2 and times[2] > 90,
              f"dstBurst: the reset falls inside the first burst, after its beats at 40 and 50 ns (times={times})")

        rec = records.get('srcPoll', {})
        check(rec.get('activeInReset') == [0, 0],
              f"srcPoll: the src BFM withdraws its offer in reset, so isActive() is false there "
              f"(at the falling edges in reset: {rec.get('activeInReset')})")

        # R8: vld is low in reset. The dst BFM lowers the stalled beat, with
        # its data, one step after rst_n falls, so neither edge in reset sees
        # it. The beat stays the BFM's and transfers once after the reset.
        for scenario, held in [('dstStalled', 3), ('dstBurst', 2)]:
            rec = records.get(scenario, {})
            check(rec.get('vldAtFall') == [0] and rec.get('dataAtFall') == [0],
                  f"{scenario}: the dst BFM lowers vld and data one step after rst_n falls "
                  f"(vld {rec.get('vldAtFall')}, data {rec.get('dataAtFall')})")
            check(rec.get('vldInReset') == [0, 0],
                  f"{scenario}: vld is low on both edges of the reset (vld on the edges in reset: "
                  f"{rec.get('vldInReset')})")
            times = rec.get('times', [])
            check(len(times) > held and times[held] > LATE_RESET_EDGES[-1] and rec.get('recv', [])[held:held + 1] == [held],
                  f"{scenario}: the beat on the pins when the reset asserted transfers once, after the reset "
                  f"(beat {held}, times={times})")
        rec = records.get('dstCallMid', {})
        check(rec.get('recv') == IN_ORDER, f"dstCallMid delivers all {BEATS} beats once and in order ({rec})")
        check(rec.get('vldInReset') == [],
              f"dstCallMid: a write made in reset drives no vld on an edge in reset (edges: {rec.get('vldInReset')})")
        check(rec.get('times', [])[:2] == [40, 110],
              f"dstCallMid: the beat written in reset transfers on the edge after the first edge out of it "
              f"(times={rec.get('times')})")
        check(bfmLines(output, 'dstCallMid') == [],
              f"dstCallMid logs no BFM contract report (got {bfmLines(output, 'dstCallMid')})")
        if FAILURES:
            print(output)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    test_rdy_vld_reset_probe()
    if FAILURES:
        print(f"\n  SOME TESTS FAILED ({len(FAILURES)})")
        sys.exit(1)
    print("\n  ALL TESTS PASSED!")
    sys.exit(0)
