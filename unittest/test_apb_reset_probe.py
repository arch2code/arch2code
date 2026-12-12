#!/usr/bin/env python3
"""The apb src BFM answers no transfer a reset abandoned, and the dst BFM
raises no psel in reset (G9).

The probe drives the src BFM's hdl_if pins from a SystemC thread that stands
in for an RTL APB requester. It reads addresses 0 to 7 back to back, drops
psel in reset, and the model completer answers each read with its address
plus 1000. The completer is away from the read of address 1 until 120 ns,
so the BFM is inside the model's call when a reset asserts from 75 to 95 ns.
The model, which has no reset (SIMULATOR_INTEGRATION.md section 10.1), still
completes the call, but the BFM gives the HDL no PREADY for it and takes the
next transfer afresh, from its setup phase or, when the BFM missed that
setup phase in the call, from its access phase. After the reset the
requester:

- srcAway: reads address 1 again and then 2 to 7;
- srcNone: reads nothing;
- srcOther: reads addresses 100 to 106.

srcEarly is srcAway with the completer back at 85 ns, while reset is still
asserted, so the BFM keeps afterAbandon through the reset clocks. srcMidReset
is srcAway on a reset of its own that asserts at 81 ns, inside a high phase,
with the completer back at 83 ns: no edge in reset has passed when the call
returns, so only the BFM's read of rst_n abandons the transfer.
srcEdgeReset has a zero-time completer and a reset that a thread woken by the
80 ns rising edge asserts, to 95 ns. The BFM reads rst_n high at that edge,
which samples the setup phase of the read of address 2, so it takes the read,
and the call returns in the edge's timestep with no edge in reset passed.
Again only the BFM's read of rst_n abandons the transfer.

Each expects the model to receive the abandoned read and then every read
the HDL makes after the reset, the HDL to get the answer to each of its own
reads, never the abandoned one's, no edge out of reset with pready high
outside an access phase, no edge in reset with pready high, and no BFM
contract report.

dstCall puts a model requester behind the dst BFM. It reads address 0, then
makes its read of address 1 at 77 ns, inside the reset, and reads 2 to 7
after. The HDL completer answers each read with no wait state and records
psel on each edge in reset. No transfer is on the pins when the reset
asserts, so the BFM holds the call and drives psel only from one step after
the first edge out of reset. The probe expects psel low on both edges in
reset, the model to get each read's answer in order, and no BFM contract
report.

dstStalled puts a model requester behind the dst BFM that reads addresses 0
to 7 back to back. The HDL completer takes reads 0 and 1, then holds read 2
in wait states, pready low, until the first edge out of the second reset.
APB has psel low in reset, so the dst BFM idles the pins one time-resolution
step after the reset asserts and starts read 2 again from its setup phase
one step after the first edge out of the reset. The probe expects psel low
then and on both edges in reset, penable low on the first edge after the
reset with psel high, read 2 completed once after the reset, the model to
get each read's answer in order, and no BFM contract report.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile

from test_watchdog_no_terminator import buildProbe
from test_push_ack_reset_probe import Checker, bfmLines, parseRecords

PROBE_SRC = """
#include "systemc.h"
#include "logging.h"
#include "q_assert.h"
#include "apb_bfm.h"
#include <cstdint>
#include <cstdio>
#include <format>
#include <string>
#include <vector>

struct wordSt {
    std::uint32_t w = 0;
    static constexpr std::uint16_t _bitWidth = 32;
    static constexpr std::uint16_t _byteWidth = 4;
    typedef std::uint32_t _packedSt;
    static const char* getValueType() { return ""; }
    std::uint64_t getStructValue() const { return w; }
    std::uint64_t _getAddress() const { return w; }
    std::uint32_t _getData() const { return w; }
    void _setData( std::uint32_t v ) { w = v; }
    void pack( _packedSt& v ) const { v = w; }
    void unpack( const _packedSt& v ) { w = v; }
    sc_bv<32> sc_pack() const { sc_bv<32> p; p = w; return p; }
    void sc_unpack( sc_bv<32> p ) { w = (std::uint32_t)p.to_uint64(); }
    std::string prt( bool = false ) const { return std::format( "0x{:08x}", w ); }
    bool operator==( const wordSt& o ) const { return w == o.w; }
};

using hdlT = apb_hdl_if<sc_bv<32>, sc_bv<32>>;
using srcBfmT = apb_src_bfm<wordSt, wordSt, sc_bv<32>, sc_bv<32>>;
using dstBfmT = apb_dst_bfm<wordSt, wordSt, sc_bv<32>, sc_bv<32>>;

constexpr int BEATS = 8;

std::uint64_t nowNs() { return sc_time_stamp().value() / 1000; }

std::string join( const std::vector<std::uint64_t> &v )
{
    std::string s;
    for (auto x : v) { s += std::format( "{},", x ); }
    return s;
}

enum afterReset { SAME, NONE, OTHER };

SC_MODULE( srcReset )
{
    sc_in<bool> clk, rst_n;
    apb_channel<wordSt, wordSt> ch;
    sc_port<apb_in_if<wordSt, wordSt>> in;
    hdlT hdl;
    srcBfmT bfm;
    afterReset after;
    std::uint64_t backNs;
    std::vector<std::uint64_t> times, recv, rdatas, readyIdle, readyInReset;

    SC_HAS_PROCESS( srcReset );
    srcReset( sc_module_name n, afterReset after_, std::uint64_t backNs_ = 120 )
      : sc_module( n ), ch( "ch", "tb" ), in( "in" ), bfm( "bfm" ), after( after_ ), backNs( backNs_ )
    {
        in( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( model ); SC_THREAD( hdlThread );
    }
    void model()
    {
        while (true) {
            if (recv.size() == 1 && nowNs() < backNs) { wait( sc_time( backNs, SC_NS ) - sc_time_stamp() ); }
            bool isWrite;
            wordSt addr, data;
            in->reqReceive( isWrite, addr, data );
            recv.push_back( addr.w );
            data.w = addr.w + 1000;
            in->complete( data );
        }
    }
    // Back-to-back reads: a setup phase, then an access phase held until
    // pready, then the next setup phase at once.
    void hdlThread()
    {
        int sent = 0, atReset = -1;
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) {
                if (hdl.pready) { readyInReset.push_back( nowNs() ); }
                if (sent > 0 && atReset < 0) { atReset = sent; }
                hdl.psel = 0; hdl.penable = 0;
                continue;
            }
            const bool access = hdl.psel && hdl.penable;
            if (hdl.pready && !access) { readyIdle.push_back( nowNs() ); }
            if (hdl.psel && !hdl.penable) { hdl.penable = 1; continue; }
            if (access && !hdl.pready) { continue; }
            if (access) {
                times.push_back( nowNs() );
                rdatas.push_back( hdl.prdata.read().to_uint64() );
                sent++;
            }
            const bool resetDone = atReset >= 0;
            const bool more = sent < (after == NONE && resetDone ? atReset : BEATS);
            hdl.psel = more; hdl.penable = 0; hdl.pwrite = 0;
            sc_bv<32> a;
            a = after == OTHER && resetDone ? 100 + sent - atReset : sent;
            hdl.paddr = a;
        }
    }
    void print() { std::printf( "rec %s times=%s recv=%s rdata=%s readyIdle=%s readyInReset=%s\\n", name(), join( times ).c_str(), join( recv ).c_str(), join( rdatas ).c_str(), join( readyIdle ).c_str(), join( readyInReset ).c_str() ); }
};

// A model requester behind a dst BFM, reading address 0, then 1 to 7 from
// 77 ns. The HDL completer raises pready with the answer at the setup edge,
// so each access phase completes on its first edge.
SC_MODULE( dstCall )
{
    sc_in<bool> clk, rst_n;
    apb_channel<wordSt, wordSt> ch;
    sc_port<apb_out_if<wordSt, wordSt>> out;
    hdlT hdl;
    dstBfmT bfm;
    std::vector<std::uint64_t> times, got, selInReset;

    SC_HAS_PROCESS( dstCall );
    dstCall( sc_module_name n ) : sc_module( n ), ch( "ch", "tb" ), out( "out" ), bfm( "bfm" )
    {
        out( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( model ); SC_THREAD( hdlThread );
    }
    void model()
    {
        for (int i = 0; i < BEATS; i++) {
            if (i == 1) { wait( sc_time( 77, SC_NS ) - sc_time_stamp() ); }
            wordSt addr, data;
            addr.w = i;
            out->request( false, addr, data );
            got.push_back( data.w );
        }
    }
    void hdlThread()
    {
        hdl.pready = 0;
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) {
                if (nowNs() > 30) { selInReset.push_back( hdl.psel.read() ); }
                hdl.pready = 0;
                continue;
            }
            if (hdl.psel && hdl.penable && hdl.pready) { times.push_back( nowNs() ); }
            const bool setup = hdl.psel && !hdl.penable;
            hdl.pready = setup;
            if (setup) { sc_bv<32> d; d = hdl.paddr.read().to_uint64() + 1000; hdl.prdata = d; }
        }
    }
    void print() { std::printf( "rec %s times=%s got=%s selInReset=%s\\n", name(), join( times ).c_str(), join( got ).c_str(), join( selInReset ).c_str() ); }
};

// A model requester behind a dst BFM, reading addresses 0 to 7 back to back.
// The HDL completer raises pready at the setup edge for reads 0 and 1, holds
// read 2's access phase in wait states until the first edge out of the second
// reset, and raises pready in every setup or access phase after it.
// fallMonitor() records psel one time-resolution step after the second reset
// asserts.
SC_MODULE( dstStalled )
{
    sc_in<bool> clk, rst_n;
    apb_channel<wordSt, wordSt> ch;
    sc_port<apb_out_if<wordSt, wordSt>> out;
    hdlT hdl;
    dstBfmT bfm;
    std::vector<std::uint64_t> times, addrs, got, selInReset, selAtFall, enableAfterReset;

    SC_HAS_PROCESS( dstStalled );
    dstStalled( sc_module_name n ) : sc_module( n ), ch( "ch", "tb" ), out( "out" ), bfm( "bfm" )
    {
        out( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( model ); SC_THREAD( hdlThread ); SC_THREAD( fallMonitor );
    }
    void model()
    {
        for (int i = 0; i < BEATS; i++) {
            wordSt addr, data;
            addr.w = i;
            out->request( false, addr, data );
            got.push_back( data.w );
        }
    }
    void hdlThread()
    {
        bool released = false, resetSeen = false;
        hdl.pready = 0;
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) {
                if (nowNs() > 30) { resetSeen = true; selInReset.push_back( hdl.psel.read() ); }
                hdl.pready = 0;
                continue;
            }
            if (resetSeen && !released && hdl.psel) {
                enableAfterReset.push_back( hdl.penable.read() );
                released = true;
            }
            const bool xfer = hdl.psel && hdl.penable && hdl.pready;
            if (xfer) {
                times.push_back( nowNs() );
                addrs.push_back( hdl.paddr.read().to_uint64() );
            }
            const bool phase = hdl.psel && !xfer;
            hdl.pready = phase && (released || addrs.size() < 2);
            if (phase) { sc_bv<32> d; d = hdl.paddr.read().to_uint64() + 1000; hdl.prdata = d; }
        }
    }
    void fallMonitor()
    {
        do { wait( rst_n.negedge_event() ); } while (nowNs() < 30);
        wait( sc_get_time_resolution() );
        selAtFall.push_back( hdl.psel.read() );
    }
    void print() { std::printf( "rec %s times=%s addrs=%s got=%s selInReset=%s selAtFall=%s enableAfterReset=%s\\n", name(), join( times ).c_str(), join( addrs ).c_str(), join( got ).c_str(), join( selInReset ).c_str(), join( selAtFall ).c_str(), join( enableAfterReset ).c_str() ); }
};

SC_MODULE( probe )
{
    sc_clock clk;
    sc_signal<bool> rst;
    sc_signal<bool> rstMid;
    sc_signal<bool> rstEdge;
    srcReset srcAway, srcNone, srcOther, srcEarly, srcMidReset, srcEdgeReset;
    dstCall dstCallMid;
    dstStalled dstStalledMid;

    SC_HAS_PROCESS( probe );
    probe( sc_module_name n )
      : sc_module( n ), clk( "clk", 10, SC_NS ), srcAway( "srcAway", SAME ), srcNone( "srcNone", NONE ),
        srcOther( "srcOther", OTHER ), srcEarly( "srcEarly", SAME, 85 ), srcMidReset( "srcMidReset", SAME, 83 ),
        srcEdgeReset( "srcEdgeReset", SAME, 0 ), dstCallMid( "dstCallMid" ), dstStalledMid( "dstStalled" )
    {
        for (srcReset *s : { &srcAway, &srcNone, &srcOther, &srcEarly }) { s->clk( clk ); s->rst_n( rst ); }
        dstCallMid.clk( clk ); dstCallMid.rst_n( rst );
        dstStalledMid.clk( clk ); dstStalledMid.rst_n( rst );
        srcMidReset.clk( clk ); srcMidReset.rst_n( rstMid );
        srcEdgeReset.clk( clk ); srcEdgeReset.rst_n( rstEdge );
        SC_THREAD( run ); SC_THREAD( runMid ); SC_THREAD( runEdge );
    }

    // srcEdgeReset's reset: the boot reset to 25 ns, then a second one that
    // the 80 ns rising edge's thread asserts, to 95 ns.
    void runEdge()
    {
        rstEdge = 0;
        wait( 25, SC_NS );
        rstEdge = 1;
        do { wait( clk.posedge_event() ); } while (nowNs() < 80);
        rstEdge = 0;
        wait( 15, SC_NS );
        rstEdge = 1;
    }

    // srcMidReset's reset: the boot reset to 25 ns, then a second one from
    // 81 ns, inside the 80 ns edge's high phase, to 95 ns.
    void runMid()
    {
        rstMid = 0;
        wait( 25, SC_NS );
        rstMid = 1;
        wait( 56, SC_NS );
        rstMid = 0;
        wait( 14, SC_NS );
        rstMid = 1;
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
        srcAway.print(); srcNone.print(); srcOther.print(); srcEarly.print(); srcMidReset.print(); srcEdgeReset.print(); dstCallMid.print(); dstStalledMid.print();
        sc_stop();
    }
};

int sc_main( int, char *[] )
{
    logging::GetInstance().setDefaultVerbosity( VERBOSITY_MEDIUM );
    probe p( "p" );
    sc_start();
    std::printf( "probe done\\n" );
    return 0;
}
"""

BEATS = 8
RESET_EDGES = (80, 90)
# The read each scenario's reset abandons.
ABANDONED = {'srcAway': 1, 'srcNone': 1, 'srcOther': 1, 'srcEarly': 1, 'srcMidReset': 1, 'srcEdgeReset': 2}
EXPECT = {
    'srcAway': list(range(2)) + list(range(1, BEATS)),
    'srcNone': list(range(2)),
    'srcOther': list(range(2)) + [100 + i for i in range(BEATS - 1)],
    'srcEdgeReset': list(range(3)) + list(range(2, BEATS)),
}
EXPECT['srcEarly'] = EXPECT['srcAway']
EXPECT['srcMidReset'] = EXPECT['srcAway']


def main():
    check = Checker()
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix='a2c_apb_reset_')
    try:
        binPath = buildProbe(tmpdir, PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"reset probe must build and link: {binPath}")
        else:
            try:
                run = subprocess.run([binPath], capture_output=True, text=True, timeout=60,
                                     env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
                output = run.stdout + run.stderr
            except subprocess.TimeoutExpired:
                run, output = None, ''
                check(False, "reset probe finishes within 60 s")
            if run is not None:
                check(run.returncode == 0 and 'probe done' in output,
                      f"reset probe runs to completion (status {run.returncode})")
                records = parseRecords(output)
                for scenario, want in EXPECT.items():
                    rec = records.get(scenario, {})
                    check(rec.get('recv') == want, f"{scenario}: the model receives reads of {want} (got {rec.get('recv')})")
                    wantData = [v + 1000 for i, v in enumerate(want) if i != ABANDONED[scenario]]
                    check(rec.get('rdata') == wantData, f"{scenario}: the HDL gets rdata {wantData} (got {rec.get('rdata')})")
                    times = rec.get('times', [])
                    check(len(times) == len(wantData) and not any(t in RESET_EDGES for t in times),
                          f"{scenario}: the HDL completes {len(wantData)} reads, none on an edge in reset (times={times})")
                    check(rec.get('readyIdle') == [],
                          f"{scenario}: no edge out of reset has pready high outside an access phase "
                          f"(edges: {rec.get('readyIdle')})")
                    check(rec.get('readyInReset') == [],
                          f"{scenario}: no edge in reset has pready high (edges: {rec.get('readyInReset')})")
                    check(bfmLines(output, scenario) == [],
                          f"{scenario}: logs no BFM contract report (got {bfmLines(output, scenario)})")
                rec = records.get('dstCallMid', {})
                want = [1000 + i for i in range(BEATS)]
                check(rec.get('got') == want, f"dstCallMid: the model gets rdata {want} (got {rec.get('got')})")
                check(rec.get('selInReset') == [0, 0],
                      f"dstCallMid: a call made in reset drives no psel on an edge in reset "
                      f"(psel on the edges in reset: {rec.get('selInReset')})")
                times = rec.get('times', [])
                check(len(times) == BEATS and not any(t in RESET_EDGES for t in times),
                      f"dstCallMid: the HDL completes {BEATS} reads, none on an edge in reset (times={times})")
                check(bfmLines(output, 'dstCallMid') == [],
                      f"dstCallMid: logs no BFM contract report (got {bfmLines(output, 'dstCallMid')})")
                rec = records.get('dstStalled', {})
                check(rec.get('got') == want, f"dstStalled: the model gets rdata {want} (got {rec.get('got')})")
                check(rec.get('addrs') == list(range(BEATS)),
                      f"dstStalled: the HDL completes each read once and in order (got {rec.get('addrs')})")
                times = rec.get('times', [])
                check(len(times) == BEATS and not any(t in RESET_EDGES for t in times) and times[2] > RESET_EDGES[-1],
                      f"dstStalled: read 2, held when the reset asserted, completes after the reset (times={times})")
                check(rec.get('selAtFall') == [0],
                      f"dstStalled: the dst BFM lowers psel one step after the reset asserts (got {rec.get('selAtFall')})")
                check(rec.get('selInReset') == [0, 0],
                      f"dstStalled: psel is low on both edges of the reset (psel on the edges in reset: "
                      f"{rec.get('selInReset')})")
                check(rec.get('enableAfterReset') == [0],
                      f"dstStalled: read 2 starts again from its setup phase after the reset "
                      f"(penable on the first psel edge after it: {rec.get('enableAfterReset')})")
                check(bfmLines(output, 'dstStalled') == [],
                      f"dstStalled: logs no BFM contract report (got {bfmLines(output, 'dstStalled')})")
                if not all(check.passed):
                    print(output)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
    if check.failures:
        print(f"\n  SOME TESTS FAILED ({len(check.failures)})")
        sys.exit(1)
    print("\n  ALL TESTS PASSED!")
    sys.exit(0)


if __name__ == '__main__':
    main()
