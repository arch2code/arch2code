#!/usr/bin/env python3
"""The axi_write BFMs recover from a reset with B in flight (G9).

The BFM bench cannot reach this case: the co-simulation wrapper owns reset
and asserts it only at the start. The probe drives each BFM's hdl_if pins
from a SystemC thread that stands in for the RTL. The model side has no
reset (SIMULATOR_INTEGRATION.md section 10.1).

The boot reset lasts to 25 ns, and a second reset asserts from 75 to 95 ns,
over the 80 and 90 ns edges, while a write response waits on the pins:

- srcB: an HDL master behind axi_write_src_bfm writes burst A, one beat,
  and holds BREADY low until the reset has passed, so A's B waits on the
  pins when reset asserts. AXI drops a transaction in flight at reset, so
  the BFM takes the model's B and drives it no more. After the reset the
  master writes burst B. Expects only B's response at the master, BVALID
  and BID low one time-resolution step after the reset asserts, BVALID low
  on every edge in reset, as AXI4 requires of a subordinate (IHI 0022,
  A3.1.2), every model send returned, and no BFM contract report.
- srcBTwo: an HDL master behind axi_write_src_bfm writes bursts 3 and 4
  before the second reset, with BREADY high out of reset. The model sends
  both responses at 78 ns, inside the reset. Expects the BFM to take both at
  once, BVALID low on every edge after the reset, and no B at the master.
- dstB: a model requester behind axi_write_dst_bfm writes burst A and is
  away until 120 ns before it takes the response. The HDL completer raises
  BVALID once A's AW and W have come, drops it in reset and raises it again
  after, as a completer that keeps its place does. Expects the model to get
  A's response once, and no transfer on an edge in reset.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile

from test_watchdog_no_terminator import buildProbe
from test_push_ack_reset_probe import Checker

PROBE_SRC = """
#include "systemc.h"
#include "logging.h"
#include "axi_write_bfm.h"
#include <cstdint>
#include <cstdio>
#include <format>
#include <string>
#include <vector>

template <int W>
struct bitsSt {
    std::uint64_t w = 0;
    static constexpr std::uint16_t _bitWidth = W;
    static constexpr std::uint16_t _byteWidth = (W + 7) / 8;
    typedef std::uint64_t _packedSt;
    static const char* getValueType() { return ""; }
    std::uint64_t getStructValue() const { return w; }
    void pack( _packedSt& v ) const { v = w; }
    void unpack( const _packedSt& v ) { w = v; }
    sc_bv<W> sc_pack() const { sc_bv<W> p; p = w; return p; }
    void sc_unpack( sc_bv<W> p ) { w = p.to_uint64(); }
    std::string prt( bool = false ) const { return std::format( "0x{:x}", w ); }
    bool operator==( const bitsSt& o ) const { return w == o.w; }
};

using wordSt = bitsSt<32>;
using strbSt = bitsSt<4>;
using chanT = axi_write_channel<wordSt, wordSt, strbSt>;
using hdlT = axi_write_hdl_if<sc_bv<32>, sc_bv<32>, sc_bv<4>>;

std::uint64_t nowNs() { return sc_time_stamp().value() / 1000; }

std::string join( const std::vector<std::uint64_t> &v )
{
    std::string s;
    for (auto x : v) { s += std::format( "{},", x ); }
    return s;
}

SC_MODULE( srcB )
{
    sc_in<bool> clk, rst_n;
    chanT ch;
    axi_write_in<wordSt, wordSt, strbSt> in;
    hdlT hdl;
    axi_write_src_bfm<wordSt, wordSt, strbSt, sc_bv<32>, sc_bv<32>, sc_bv<4>> bfm;
    std::vector<std::uint64_t> bids, bvalidInReset, atFall;
    int sendsReturned = 0;

    SC_HAS_PROCESS( srcB );
    srcB( sc_module_name n ) : sc_module( n ), ch( "ch", "tb", "api_list_size", 256, "" ), in( "in" ), bfm( "bfm" )
    {
        in( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( model ); SC_THREAD( hdlThread ); SC_THREAD( fallMonitor );
    }
    // Declared before the run starts, as the channel asserts.
    void end_of_elaboration() override { in->setCycleTransaction( PORTTYPE_IN ); }
    // BVALID or BID one time-resolution step after the second reset asserts.
    void fallMonitor()
    {
        do { wait( rst_n.negedge_event() ); } while (nowNs() < 30);
        wait( sc_get_time_resolution() );
        atFall.push_back( hdl.bvalid.read() || sc_bv<4>( hdl.bid.read() ).to_uint() != 0 );
    }
    // The completer answers each one-beat burst with a B of its ID.
    void model()
    {
        while (true) {
            axiWriteAddressSt<wordSt> a;
            in->receiveAddr( a );
            axiWriteDataSt<wordSt, strbSt> w;
            in->receiveDataCycle( w );
            axiWriteRespSt<> b;
            b.bid = a.awid; b.bresp = AXIRESP_OKAY;
            in->sendRespCycle( b );
            sendsReturned++;
        }
    }
    // Burst A (ID 1) from the first edge out of reset; burst B (ID 2) after
    // the second reset. BREADY is low until the second reset has passed.
    void hdlThread()
    {
        int awDone = 0, wDone = 0;
        bool resetSeen = false;
        hdl.awvalid = 0; hdl.wvalid = 0; hdl.bready = 0;
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) {
                if (nowNs() > 30) { resetSeen = true; bvalidInReset.push_back( hdl.bvalid.read() ); }
                hdl.awvalid = 0; hdl.wvalid = 0; hdl.bready = 0;
                continue;
            }
            if (hdl.awvalid && hdl.awready) { awDone++; }
            if (hdl.wvalid && hdl.wready) { wDone++; }
            if (hdl.bvalid && hdl.bready) { bids.push_back( sc_bv<4>( hdl.bid.read() ).to_uint() ); }
            const int want = resetSeen ? 2 : 1;
            hdl.awvalid = awDone < want;
            hdl.awid = awDone == 0 ? 1 : 2; hdl.awaddr = 0; hdl.awlen = 0; hdl.awsize = 2; hdl.awburst = AXIBURST_INCR;
            hdl.wvalid = wDone < want;
            hdl.wid = wDone == 0 ? 1 : 2; hdl.wdata = 7; hdl.wstrb = 0xf; hdl.wlast = 1;
            hdl.bready = resetSeen;
        }
    }
    void print() { std::printf( "rec %s bids=%s bvalidInReset=%s atFall=%s returned=%d\\n", name(), join( bids ).c_str(), join( bvalidInReset ).c_str(), join( atFall ).c_str(), sendsReturned ); }
};

SC_MODULE( srcBTwo )
{
    sc_in<bool> clk, rst_n;
    chanT ch;
    axi_write_in<wordSt, wordSt, strbSt> in;
    hdlT hdl;
    axi_write_src_bfm<wordSt, wordSt, strbSt, sc_bv<32>, sc_bv<32>, sc_bv<4>> bfm;
    std::vector<std::uint64_t> bids, bvalidAfter;
    int sendsReturned = 0;

    SC_HAS_PROCESS( srcBTwo );
    srcBTwo( sc_module_name n ) : sc_module( n ), ch( "ch", "tb", "api_list_size", 256, "" ), in( "in" ), bfm( "bfm" )
    {
        in( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( model ); SC_THREAD( hdlThread );
    }
    // Declared before the run starts, as the channel asserts.
    void end_of_elaboration() override { in->setCycleTransaction( PORTTYPE_IN ); }
    // Takes both bursts, then answers both inside the second reset. The wait
    // sets up the case: 78 ns is inside the 75-95 ns reset.
    void model()
    {
        std::vector<axiWriteRespSt<>> resps;
        for (int i = 0; i < 2; i++) {
            axiWriteAddressSt<wordSt> a;
            in->receiveAddr( a );
            axiWriteDataSt<wordSt, strbSt> w;
            in->receiveDataCycle( w );
            axiWriteRespSt<> b;
            b.bid = a.awid; b.bresp = AXIRESP_OKAY;
            resps.push_back( b );
        }
        wait( sc_time( 78, SC_NS ) - sc_time_stamp() );
        for (auto &b : resps) {
            in->sendRespCycle( b );
            sendsReturned++;
        }
    }
    // Bursts 3 and 4 from the first edge out of the boot reset, BREADY high
    // out of reset. Records every edge after the second reset with BVALID high.
    void hdlThread()
    {
        int awDone = 0, wDone = 0;
        hdl.awvalid = 0; hdl.wvalid = 0; hdl.bready = 0;
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) { hdl.awvalid = 0; hdl.wvalid = 0; hdl.bready = 0; continue; }
            if (nowNs() > 95 && hdl.bvalid.read()) { bvalidAfter.push_back( nowNs() ); }
            if (hdl.awvalid && hdl.awready) { awDone++; }
            if (hdl.wvalid && hdl.wready) { wDone++; }
            if (hdl.bvalid && hdl.bready) { bids.push_back( sc_bv<4>( hdl.bid.read() ).to_uint() ); }
            hdl.awvalid = awDone < 2;
            hdl.awid = 3 + awDone; hdl.awaddr = 0; hdl.awlen = 0; hdl.awsize = 2; hdl.awburst = AXIBURST_INCR;
            hdl.wvalid = wDone < 2;
            hdl.wid = 3 + wDone; hdl.wdata = 7; hdl.wstrb = 0xf; hdl.wlast = 1;
            hdl.bready = 1;
        }
    }
    void print() { std::printf( "rec %s bids=%s bvalidAfter=%s returned=%d\\n", name(), join( bids ).c_str(), join( bvalidAfter ).c_str(), sendsReturned ); }
};

SC_MODULE( dstB )
{
    sc_in<bool> clk, rst_n;
    chanT ch;
    axi_write_out<wordSt, wordSt, strbSt> out;
    hdlT hdl;
    axi_write_dst_bfm<wordSt, wordSt, strbSt, sc_bv<32>, sc_bv<32>, sc_bv<4>> bfm;
    std::vector<std::uint64_t> bids, times;

    SC_HAS_PROCESS( dstB );
    dstB( sc_module_name n ) : sc_module( n ), ch( "ch", "tb", "api_list_size", 256, "" ), out( "out" ), bfm( "bfm" )
    {
        out( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( addr ); SC_THREAD( data ); SC_THREAD( resp );
        SC_THREAD( hdlThread );
    }
    // Declared before the run starts, as the channel asserts.
    void end_of_elaboration() override { out->setCycleTransaction( PORTTYPE_OUT ); }
    void addr()
    {
        axiWriteAddressSt<wordSt> a;
        a.awid = 1; a.awaddr.w = 0; a.awlen = 0; a.awsize = 2; a.awburst = AXIBURST_INCR;
        out->sendAddr( a );
    }
    void data()
    {
        axiWriteDataSt<wordSt, strbSt> w;
        w.wid = 1; w.wdata.w = 7; w.wstrb.w = 0xf; w.wlast = true;
        out->sendDataCycle( w );
    }
    void resp()
    {
        wait( 120, SC_NS );
        axiWriteRespSt<> b;
        out->receiveRespCycle( b );
        bids.push_back( unsigned( b.bid ) );
    }
    // Takes A's AW and W, then holds BVALID until BREADY. BVALID is low in
    // reset and rises again after it.
    void hdlThread()
    {
        bool haveAw = false, haveW = false, done = false;
        hdl.awready = 0; hdl.wready = 0; hdl.bvalid = 0;
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) { hdl.awready = 0; hdl.wready = 0; hdl.bvalid = 0; continue; }
            if (hdl.awvalid && hdl.awready) { haveAw = true; }
            if (hdl.wvalid && hdl.wready) { haveW = true; }
            if (hdl.bvalid && hdl.bready) { times.push_back( nowNs() ); done = true; }
            hdl.awready = !haveAw; hdl.wready = !haveW;
            hdl.bvalid = haveAw && haveW && !done;
            hdl.bid = 1; hdl.bresp = AXIRESP_OKAY;
        }
    }
    void print() { std::printf( "rec %s bids=%s times=%s\\n", name(), join( bids ).c_str(), join( times ).c_str() ); }
};

SC_MODULE( probe )
{
    sc_clock clk;
    sc_signal<bool> rst_n;
    srcB src;
    srcBTwo srcTwo;
    dstB dst;

    SC_HAS_PROCESS( probe );
    probe( sc_module_name n ) : sc_module( n ), clk( "clk", 10, SC_NS ), src( "srcB" ), srcTwo( "srcBTwo" ), dst( "dstB" )
    {
        src.clk( clk ); src.rst_n( rst_n ); srcTwo.clk( clk ); srcTwo.rst_n( rst_n ); dst.clk( clk ); dst.rst_n( rst_n );
        SC_THREAD( run );
    }
    void run()
    {
        rst_n = 0;
        wait( 25, SC_NS );
        rst_n = 1;
        wait( 50, SC_NS );
        rst_n = 0;
        wait( 20, SC_NS );
        rst_n = 1;
        wait( 1, SC_US );
        src.print(); srcTwo.print(); dst.print();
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

RESET_EDGES = (80, 90)


def parse(output):
    def ints(s):
        return [int(v) for v in s.split(',') if v]
    return {m.group(1): {k: ints(v) for k, v in re.findall(r'(\w+)=([\d,]*)', m.group(2))}
            for m in re.finditer(r'^rec p\.(\w+) (.*)$', output, re.M)}


def bfmLines(output, scenario):
    return [line for line in output.splitlines() if line.startswith(f'p.{scenario}.bfm:')]


def main():
    check = Checker()
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix='a2c_axi_write_reset_')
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
                check(run.returncode == 0 and 'probe done' in output, f"reset probe runs to completion (status {run.returncode})")
                rec = parse(output)
                src, dst = rec.get('srcB', {}), rec.get('dstB', {})
                check(src.get('bids') == [2], f"srcB: the master gets only burst B's response (got {src.get('bids')})")
                check(src.get('atFall') == [0],
                      f"srcB: BVALID and BID low one step after the reset asserts (got {src.get('atFall')})")
                check(src.get('bvalidInReset') == [0, 0],
                      f"srcB: BVALID low on both edges in reset (got {src.get('bvalidInReset')})")
                check(src.get('returned') == [2], f"srcB: both model sends return (got {src.get('returned')})")
                srcTwo = rec.get('srcBTwo', {})
                check(srcTwo.get('bids') == [], f"srcBTwo: no B reaches the master (got {srcTwo.get('bids')})")
                check(srcTwo.get('bvalidAfter') == [],
                      f"srcBTwo: BVALID low on every edge after the reset (high at {srcTwo.get('bvalidAfter')})")
                check(srcTwo.get('returned') == [2], f"srcBTwo: both model sends return (got {srcTwo.get('returned')})")
                check(dst.get('bids') == [1], f"dstB: the model gets A's response once (got {dst.get('bids')})")
                times = dst.get('times', [])
                check(len(times) == 1 and not any(t in RESET_EDGES for t in times),
                      f"dstB: one B transfer, not on an edge in reset (times={times})")
                for scenario in ('srcB', 'srcBTwo', 'dstB'):
                    check(bfmLines(output, scenario) == [],
                          f"{scenario}: no BFM contract report (got {bfmLines(output, scenario)})")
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
