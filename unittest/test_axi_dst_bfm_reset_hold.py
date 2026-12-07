#!/usr/bin/env python3
"""The axi_read and axi_write dst BFMs put nothing on the pins in reset.

A model sender may call before reset is released. RTL rule R8 says no valid
is high on an edge in reset, and the rdy_vld dst BFM waits for the first
edge out of reset before it drives. The probe holds reset to 25 ns, so the
10 and 20 ns edges are in reset. At time 0 a model sends one AR through an
axi_read_dst_bfm, and one AW and a one-beat W burst through an
axi_write_dst_bfm. A SystemC thread stands in for the RTL completer: it holds
every ready high and records any edge in reset with ARVALID, AWVALID or
WVALID high, and each transfer out of reset. Each expects no valid on an edge
in reset. The BFM drives one step after the 30 ns edge, the first out of
reset, so each channel's first transfer is on the 40 ns edge.

Reset asserts again from 75 to 95 ns, over the 80 and 90 ns edges. At 77 ns,
in the clock's low phase inside that reset, each model sends a second AR, AW
and W. The BFM holds the call until the 100 ns edge, the first out of the
second reset, and drives it one step after, so it transfers on the 110 ns edge.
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
#include "axi_read_bfm.h"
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

std::uint64_t nowNs() { return sc_time_stamp().value() / 1000; }

std::string join( const std::vector<std::uint64_t> &v )
{
    std::string s;
    for (auto x : v) { s += std::format( "{},", x ); }
    return s;
}

SC_MODULE( rdDst )
{
    sc_in<bool> clk, rst_n;
    axi_read_channel<wordSt, wordSt> ch;
    axi_read_out<wordSt, wordSt> out;
    axi_read_hdl_if<sc_bv<32>, sc_bv<32>> hdl;
    axi_read_dst_bfm<wordSt, wordSt, sc_bv<32>, sc_bv<32>> bfm;
    std::vector<std::uint64_t> inReset, ar;

    SC_HAS_PROCESS( rdDst );
    rdDst( sc_module_name n ) : sc_module( n ), ch( "ch", "tb" ), out( "out" ), bfm( "bfm" )
    {
        out( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( model ); SC_THREAD( hdlThread );
    }
    void model()
    {
        out->setCycleTransaction( PORTTYPE_OUT );
        axiReadAddressSt<wordSt> a;
        a.arid = 1; a.araddr.w = 0x40; a.arlen = 0; a.arsize = 2; a.arburst = AXIBURST_INCR;
        out->sendAddr( a );
        wait( sc_time( 77, SC_NS ) - sc_time_stamp() );
        out->sendAddr( a );
    }
    void hdlThread()
    {
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) {
                hdl.arready = 0;
                if (nowNs() > 0 && hdl.arvalid) { inReset.push_back( nowNs() ); }
                continue;
            }
            if (hdl.arvalid && hdl.arready) { ar.push_back( nowNs() ); }
            hdl.arready = 1;
        }
    }
    void print() { std::printf( "rec %s inReset=%s ar=%s\\n", name(), join( inReset ).c_str(), join( ar ).c_str() ); }
};

SC_MODULE( wrDst )
{
    sc_in<bool> clk, rst_n;
    axi_write_channel<wordSt, wordSt, strbSt> ch;
    axi_write_out<wordSt, wordSt, strbSt> out;
    axi_write_hdl_if<sc_bv<32>, sc_bv<32>, sc_bv<4>> hdl;
    axi_write_dst_bfm<wordSt, wordSt, strbSt, sc_bv<32>, sc_bv<32>, sc_bv<4>> bfm;
    std::vector<std::uint64_t> inReset, aw, w;

    SC_HAS_PROCESS( wrDst );
    wrDst( sc_module_name n ) : sc_module( n ), ch( "ch", "tb", "api_list_size", 256, "" ), out( "out" ), bfm( "bfm" )
    {
        out( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( addr ); SC_THREAD( data ); SC_THREAD( hdlThread );
    }
    void addr()
    {
        out->setCycleTransaction( PORTTYPE_OUT );
        axiWriteAddressSt<wordSt> a;
        a.awid = 1; a.awaddr.w = 0x40; a.awlen = 0; a.awsize = 2; a.awburst = AXIBURST_INCR;
        out->sendAddr( a );
        wait( sc_time( 77, SC_NS ) - sc_time_stamp() );
        out->sendAddr( a );
    }
    void data()
    {
        out->setCycleTransaction( PORTTYPE_OUT );
        axiWriteDataSt<wordSt, strbSt> d;
        d.wid = 1; d.wdata.w = 7; d.wstrb.w = 0xf; d.wlast = true;
        out->sendDataCycle( d );
        wait( sc_time( 77, SC_NS ) - sc_time_stamp() );
        out->sendDataCycle( d );
    }
    void hdlThread()
    {
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) {
                hdl.awready = 0; hdl.wready = 0;
                if (nowNs() > 0 && (hdl.awvalid || hdl.wvalid)) { inReset.push_back( nowNs() ); }
                continue;
            }
            if (hdl.awvalid && hdl.awready) { aw.push_back( nowNs() ); }
            if (hdl.wvalid && hdl.wready) { w.push_back( nowNs() ); }
            hdl.awready = 1; hdl.wready = 1;
        }
    }
    void print() { std::printf( "rec %s inReset=%s aw=%s w=%s\\n", name(), join( inReset ).c_str(), join( aw ).c_str(), join( w ).c_str() ); }
};

SC_MODULE( probe )
{
    sc_clock clk;
    sc_signal<bool> rst_n;
    rdDst rd;
    wrDst wr;

    SC_HAS_PROCESS( probe );
    probe( sc_module_name n ) : sc_module( n ), clk( "clk", 10, SC_NS ), rd( "rd" ), wr( "wr" )
    {
        rd.clk( clk ); rd.rst_n( rst_n ); wr.clk( clk ); wr.rst_n( rst_n );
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
        wait( 200, SC_NS );
        rd.print(); wr.print();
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


def parse(output):
    def ints(s):
        return [int(v) for v in s.split(',') if v]
    return {m.group(1): {k: ints(v) for k, v in re.findall(r'(\w+)=([\d,]*)', m.group(2))}
            for m in re.finditer(r'^rec p\.(\w+) (.*)$', output, re.M)}


def main():
    check = Checker()
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix='a2c_axi_dst_reset_')
    try:
        binPath = buildProbe(tmpdir, PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"probe must build and link: {binPath}")
        else:
            try:
                run = subprocess.run([binPath], capture_output=True, text=True, timeout=60,
                                     env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
                output = run.stdout + run.stderr
            except subprocess.TimeoutExpired:
                run, output = None, ''
                check(False, "probe finishes within 60 s")
            if run is not None:
                check(run.returncode == 0 and 'probe done' in output, f"probe runs to completion (status {run.returncode})")
                rec = parse(output)
                rd, wr = rec.get('rd', {}), rec.get('wr', {})
                check(rd.get('inReset') == [], f"rd: no ARVALID on an edge in reset (edges: {rd.get('inReset')})")
                check(rd.get('ar') == [40, 110], f"rd: each AR transfers once, on the edge after the first edge out of its reset (got {rd.get('ar')})")
                check(wr.get('inReset') == [], f"wr: no AWVALID or WVALID on an edge in reset (edges: {wr.get('inReset')})")
                check(wr.get('aw') == [40, 110], f"wr: each AW transfers once, on the edge after the first edge out of its reset (got {wr.get('aw')})")
                check(wr.get('w') == [40, 110], f"wr: each W beat transfers once, on the edge after the first edge out of its reset (got {wr.get('w')})")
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
