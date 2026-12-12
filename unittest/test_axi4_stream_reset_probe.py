#!/usr/bin/env python3
"""The axi4_stream BFMs recover from a reset in the middle of a transfer (G9).

This follows test_rdy_vld_reset_probe.py. The probe drives each BFM's hdl_if
pins from a SystemC thread that stands in for the RTL. A sender drops TVALID
in reset and offers the same beat again after it, and a receiver holds
TREADY low in reset and counts no transfer there. The model side has no
reset (SIMULATOR_INTEGRATION.md section 10.1).

A second reset asserts while a transfer is outstanding:

- dstStalled: a model writer behind a dst BFM, its beat on the pins and the
  HDL receiver stalled across the reset;
- dstCall: a model writer behind a dst BFM that sends its second beat at
  77 ns, inside the reset. The BFM holds the call and drives TVALID only
  from one step after the first edge out of reset;
- srcAway: an HDL sender behind a src BFM whose model reader is away across
  the reset, so the beat waits under TVALID;
- srcPoll: the same with a reader that polls isActive(). The BFM withdraws
  the offer while reset is asserted, so isActive() is false there.

Each expects every beat to reach the other side once and in order, no
transfer on an edge in reset, and no BFM contract report. In dstStalled the
dst BFM lowers TVALID and TDATA one time-resolution step after the reset
asserts, keeps TVALID low on every edge in reset, as AXI4-Stream (ARM IHI
0051) requires, and drives the stalled beat again after the reset, where the
HDL takes it once. In dstCall no beat is on the pins when the reset asserts,
so TVALID stays low on every edge in reset. The probe's channels have no multiCycleMode, so there is no burst
scenario, and the reset that ends an api_list_size packet in progress is
untested.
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
#include "axi4_stream_bfm.h"
#include <cstdint>
#include <cstdio>
#include <format>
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

using streamInfo = axi4StreamInfoSt<wordSt, wordSt, wordSt>;
using axHdl = axi4_stream_hdl_if<sc_bv<64>, sc_bv<64>, sc_bv<64>, sc_bv<8>, sc_bv<8>>;
using chanT = axi4_stream_channel<wordSt, wordSt, wordSt>;

constexpr int BEATS = 8;

std::uint64_t nowNs() { return sc_time_stamp().value() / 1000; }

std::string join( const std::vector<std::uint64_t> &v )
{
    std::string s;
    for (auto x : v) { s += std::format( "{},", x ); }
    return s;
}

// A model writer behind a dst BFM. The HDL receiver takes `stallAfter`
// beats, holds TREADY low from then until the first edge out of the second
// reset, and is ready on every edge after. In reset TREADY is low and
// nothing transfers. With `callNs` the model sends its second beat at that
// time. fallMonitor() records TVALID and TDATA one time-resolution step after
// the second reset asserts.
SC_MODULE( dstReset )
{
    sc_in<bool> clk, rst_n;
    chanT ch;
    axi4_stream_out<wordSt, wordSt, wordSt> out;
    axHdl hdl;
    axi4_stream_dst_bfm<wordSt, wordSt, wordSt, sc_bv<64>, sc_bv<64>, sc_bv<64>, sc_bv<8>, sc_bv<8>> bfm;
    int stallAfter;
    std::uint64_t callNs;
    std::vector<std::uint64_t> times, vals, vldInReset, vldAtFall, dataAtFall;

    SC_HAS_PROCESS( dstReset );
    dstReset( sc_module_name n, int stallAfter_, std::uint64_t callNs_ = 0 )
      : sc_module( n ), ch( "ch", "tb", BACKPRESSURE_ALLOWED ), out( "out" ), bfm( "bfm" ), stallAfter( stallAfter_ ),
        callNs( callNs_ )
    {
        out( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( model ); SC_THREAD( hdlThread ); SC_THREAD( fallMonitor );
    }
    void model()
    {
        for (int i = 0; i < BEATS; i++) {
            if (i == 1 && callNs) { wait( sc_time( callNs, SC_NS ) - sc_time_stamp() ); }
            streamInfo s; s.tdata.w = i; out->sendInfo( s, std::nullopt );
        }
    }
    void fallMonitor()
    {
        do { wait( rst_n.negedge_event() ); } while (nowNs() < 30);
        wait( sc_get_time_resolution() );
        vldAtFall.push_back( hdl.tvalid.read() );
        dataAtFall.push_back( sc_bv<64>( hdl.tdata.read() ).to_uint64() );
    }
    void hdlThread()
    {
        bool released = false, resetSeen = false;
        hdl.tready = 0;
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) {
                if (!times.empty()) { resetSeen = true; vldInReset.push_back( hdl.tvalid.read() ); }
                hdl.tready = 0;
                continue;
            }
            if (hdl.tvalid && hdl.tready) {
                times.push_back( nowNs() );
                vals.push_back( sc_bv<64>( hdl.tdata.read() ).to_uint64() );
            }
            released = released || resetSeen;
            hdl.tready = released || (int)vals.size() < stallAfter;
        }
    }
    void print() { std::printf( "rec %s times=%s recv=%s vldInReset=%s vldAtFall=%s dataAtFall=%s\\n", name(), join( times ).c_str(), join( vals ).c_str(), join( vldInReset ).c_str(), join( vldAtFall ).c_str(), join( dataAtFall ).c_str() ); }
};

// An HDL sender behind a src BFM. It offers BEATS beats back to back, drops
// TVALID in reset and offers the same beat again after it. The model reader
// takes `awayAfter` beats, then is away until `backNs`. With poll it reads
// only while isActive() is true, and the probe samples isActive() in reset.
SC_MODULE( srcReset )
{
    sc_in<bool> clk, rst_n;
    chanT ch;
    axi4_stream_in<wordSt, wordSt, wordSt> in;
    axHdl hdl;
    axi4_stream_src_bfm<wordSt, wordSt, wordSt, sc_bv<64>, sc_bv<64>, sc_bv<64>, sc_bv<8>, sc_bv<8>> bfm;
    bool poll;
    int awayAfter;
    std::uint64_t backNs;
    sc_event offered;
    std::vector<std::uint64_t> times, recv, activeInReset;

    SC_HAS_PROCESS( srcReset );
    srcReset( sc_module_name n, bool poll_, int awayAfter_, std::uint64_t backNs_ )
      : sc_module( n ), ch( "ch", "tb", BACKPRESSURE_ALLOWED ), in( "in" ), bfm( "bfm" ), poll( poll_ ),
        awayAfter( awayAfter_ ), backNs( backNs_ )
    {
        in( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        if (poll) { ch.setExternalEvent( &offered ); }
        SC_THREAD( model ); SC_THREAD( hdlThread ); SC_THREAD( activeMonitor );
    }
    void model()
    {
        while (true) {
            if ((int)recv.size() == awayAfter && nowNs() < backNs) { wait( sc_time( backNs, SC_NS ) - sc_time_stamp() ); }
            while (poll && !ch.isActive()) { wait( offered ); }
            streamInfo s;
            in->receiveInfo( s );
            recv.push_back( s.tdata.w );
        }
    }
    void hdlThread()
    {
        int sent = 0;
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) { hdl.tvalid = 0; continue; }
            if (hdl.tvalid && hdl.tready) { times.push_back( nowNs() ); sent++; }
            hdl.tvalid = sent < BEATS;
            hdl.tdata = sc_bv<64>( sent );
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
            if (inReset) { activeInReset.push_back( ch.isActive() ); }
        }
    }
    void print() { std::printf( "rec %s times=%s recv=%s activeInReset=%s\\n", name(), join( times ).c_str(), join( recv ).c_str(), join( activeInReset ).c_str() ); }
};

SC_MODULE( probe )
{
    sc_clock clk;
    sc_signal<bool> rst;
    dstReset dstStalled, dstCall;
    srcReset srcAway, srcPoll;

    SC_HAS_PROCESS( probe );
    probe( sc_module_name n )
      : sc_module( n ), clk( "clk", 10, SC_NS ),
        dstStalled( "dstStalled", 3 ), dstCall( "dstCall", BEATS, 77 ), srcAway( "srcAway", false, 3, 120 ), srcPoll( "srcPoll", true, 3, 120 )
    {
        for (auto *m : { &dstStalled, &dstCall }) { m->clk( clk ); m->rst_n( rst ); }
        for (auto *m : { &srcAway, &srcPoll }) { m->clk( clk ); m->rst_n( rst ); }
        SC_THREAD( run );
    }

    // The boot reset lasts to 25 ns. The second reset asserts from 75 to
    // 95 ns, over the 80 and 90 ns edges.
    void run()
    {
        rst = 0;
        wait( 25, SC_NS );
        rst = 1;
        wait( 50, SC_NS );
        rst = 0;
        wait( 20, SC_NS );
        rst = 1;
        wait( 1, SC_US );
        dstStalled.print(); dstCall.print(); srcAway.print(); srcPoll.print();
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
RESET_EDGES = (80, 90)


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


def test_axi4_stream_reset_probe():
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix='a2c_axi4_stream_reset_')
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

        for scenario in ['dstStalled', 'dstCall', 'srcAway', 'srcPoll']:
            rec = records.get(scenario, {})
            check(rec.get('recv') == IN_ORDER, f"{scenario} delivers all {BEATS} beats once and in order ({rec})")
            times = rec.get('times', [])
            check(len(times) == BEATS and not any(t in RESET_EDGES for t in times),
                  f"{scenario} transfers {BEATS} beats, none on an edge in reset (times={times})")
            check(bfmLines(output, scenario) == [],
                  f"{scenario} logs no BFM contract report (got {bfmLines(output, scenario)})")

        rec = records.get('srcPoll', {})
        check(rec.get('activeInReset') == [0, 0],
              f"srcPoll: the src BFM withdraws its offer in reset, so isActive() is false there "
              f"(at the falling edges in reset: {rec.get('activeInReset')})")

        # AXI4-Stream has TVALID low in reset. The dst BFM lowers the stalled
        # beat, with TDATA, one step after the reset asserts, so neither edge in
        # reset sees it. The beat stays the BFM's and transfers once after the
        # reset.
        rec = records.get('dstStalled', {})
        check(rec.get('vldAtFall') == [0] and rec.get('dataAtFall') == [0],
              f"dstStalled: the dst BFM lowers TVALID and TDATA one step after the reset asserts "
              f"(TVALID {rec.get('vldAtFall')}, TDATA {rec.get('dataAtFall')})")
        check(rec.get('vldInReset') == [0, 0],
              f"dstStalled: TVALID is low on both edges of the reset "
              f"(TVALID on the edges in reset: {rec.get('vldInReset')})")
        times = rec.get('times', [])
        check(len(times) > 3 and times[3] > RESET_EDGES[-1] and rec.get('recv', [])[3:4] == [3],
              f"dstStalled: the beat on the pins when the reset asserted transfers once, after the reset "
              f"(beat 3, times={times})")
        rec = records.get('dstCall', {})
        check(rec.get('vldInReset') == [0, 0],
              f"dstCall: a call made in reset drives no TVALID on an edge in reset "
              f"(TVALID on the edges in reset: {rec.get('vldInReset')})")
        check(rec.get('times', [])[1:2] == [110],
              f"dstCall: the beat sent in reset transfers on the edge after the first edge out of it "
              f"(times={rec.get('times')})")
        if FAILURES:
            print(output)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    test_axi4_stream_reset_probe()
    if FAILURES:
        print(f"\n  SOME TESTS FAILED ({len(FAILURES)})")
        sys.exit(1)
    print("\n  ALL TESTS PASSED!")
    sys.exit(0)
