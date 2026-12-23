#!/usr/bin/env python3
"""The axi_read BFMs recover from a reset with R in flight (G9).

The BFM bench cannot reach this case: the co-simulation wrapper owns reset
and asserts it only at the start. The probe drives each BFM's hdl_if pins
from a SystemC thread that stands in for the RTL. The model side has no
reset (SIMULATOR_INTEGRATION.md section 10.1).

The boot reset lasts to 25 ns, and a second reset asserts from 75 to 95 ns,
over the 80 and 90 ns edges, while a four-beat read burst is part sent:

- srcR: an HDL master behind axi_read_src_bfm reads burst A and takes two
  beats, then holds RREADY low, so beat 2 waits on the pins when reset
  asserts. AXI drops a transaction in flight at reset, so the BFM takes the
  model's last two beats and drives none of them. After the reset the master
  reads burst B. Expects beats A0, A1 and B0 at the master, RVALID and
  RDATA low one time-resolution step after the reset asserts, RVALID low on
  every edge in reset, as AXI4 requires of a subordinate (IHI 0022, A3.1.2),
  every model send returned, and no BFM contract report.
- dstR: a model requester behind axi_read_dst_bfm reads burst A. The HDL
  completer sends two beats, idles until the reset has passed, and then
  sends the last two, as a completer that keeps its place does. Expects
  the model to get all four beats once and in order, and no transfer on an
  edge in reset.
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
using chanT = axi_read_channel<wordSt, wordSt>;
using hdlT = axi_read_hdl_if<sc_bv<32>, sc_bv<32>>;

std::uint64_t nowNs() { return sc_time_stamp().value() / 1000; }

std::string join( const std::vector<std::uint64_t> &v )
{
    std::string s;
    for (auto x : v) { s += std::format( "{},", x ); }
    return s;
}

// R data of beat j of the burst with ID id.
std::uint64_t rdataOf( unsigned id, unsigned j ) { return 0x100 * id + j; }

SC_MODULE( srcR )
{
    sc_in<bool> clk, rst_n;
    chanT ch;
    axi_read_in<wordSt, wordSt> in;
    hdlT hdl;
    axi_read_src_bfm<wordSt, wordSt, sc_bv<32>, sc_bv<32>> bfm;
    std::vector<std::uint64_t> recv, rvalidInReset, atFall;
    int sendsReturned = 0;

    SC_HAS_PROCESS( srcR );
    srcR( sc_module_name n ) : sc_module( n ), ch( "ch", "tb" ), in( "in" ), bfm( "bfm" )
    {
        in( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( model ); SC_THREAD( hdlThread ); SC_THREAD( fallMonitor );
    }
    // Declared before the run starts, as the channel asserts.
    void end_of_elaboration() override { in->setCycleTransaction( PORTTYPE_IN ); }
    // RVALID or RDATA one time-resolution step after the second reset asserts.
    void fallMonitor()
    {
        do { wait( rst_n.negedge_event() ); } while (nowNs() < 30);
        wait( sc_get_time_resolution() );
        atFall.push_back( hdl.rvalid.read() || sc_bv<32>( hdl.rdata.read() ).to_uint64() != 0 );
    }
    // The completer answers each AR with its burst's beats.
    void model()
    {
        while (true) {
            axiReadAddressSt<wordSt> a;
            in->receiveAddr( a );
            for (unsigned j = 0; j <= unsigned( a.arlen ); j++) {
                axiReadRespSt<wordSt> r;
                r.rid = a.arid; r.rdata.w = rdataOf( unsigned( a.arid ), j ); r.rresp = AXIRESP_OKAY;
                r.rlast = j == unsigned( a.arlen );
                in->sendDataCycle( r );
                sendsReturned++;
            }
        }
    }
    // Burst A (ID 1, four beats) from the first edge out of reset; burst B
    // (ID 2, one beat) after the second reset.
    void hdlThread()
    {
        int issued = 0;
        bool resetSeen = false;
        hdl.arvalid = 0; hdl.rready = 0;
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) {
                if (nowNs() > 30) { resetSeen = true; rvalidInReset.push_back( hdl.rvalid.read() ); }
                hdl.arvalid = 0; hdl.rready = 0;
                continue;
            }
            if (hdl.arvalid && hdl.arready) { issued++; }
            if (hdl.rvalid && hdl.rready) { recv.push_back( sc_bv<32>( hdl.rdata.read() ).to_uint64() ); }
            const bool issueA = issued == 0;
            const bool issueB = issued == 1 && resetSeen;
            hdl.arvalid = issueA || issueB;
            hdl.arid = issueA ? 1 : 2; hdl.araddr = 0; hdl.arlen = issueA ? 3 : 0; hdl.arsize = 2; hdl.arburst = AXIBURST_INCR;
            hdl.rready = recv.size() < 2 || resetSeen;
        }
    }
    void print() { std::printf( "rec %s recv=%s rvalidInReset=%s atFall=%s returned=%d\\n", name(), join( recv ).c_str(), join( rvalidInReset ).c_str(), join( atFall ).c_str(), sendsReturned ); }
};

SC_MODULE( dstR )
{
    sc_in<bool> clk, rst_n;
    chanT ch;
    axi_read_out<wordSt, wordSt> out;
    hdlT hdl;
    axi_read_dst_bfm<wordSt, wordSt, sc_bv<32>, sc_bv<32>> bfm;
    std::vector<std::uint64_t> recv, times;

    SC_HAS_PROCESS( dstR );
    dstR( sc_module_name n ) : sc_module( n ), ch( "ch", "tb" ), out( "out" ), bfm( "bfm" )
    {
        out( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( model ); SC_THREAD( hdlThread );
    }
    // Declared before the run starts, as the channel asserts.
    void end_of_elaboration() override { out->setCycleTransaction( PORTTYPE_OUT ); }
    void model()
    {
        axiReadAddressSt<wordSt> a;
        a.arid = 1; a.araddr.w = 0; a.arlen = 3; a.arsize = 2; a.arburst = AXIBURST_INCR;
        out->sendAddr( a );
        for (int j = 0; j < 4; j++) {
            axiReadRespSt<wordSt> r;
            out->receiveDataCycle( r );
            recv.push_back( r.rdata.w );
        }
    }
    // Takes the AR, sends beats 0 and 1, idles until the second reset has
    // passed, then sends beats 2 and 3. RVALID is low in reset.
    void hdlThread()
    {
        bool haveAr = false, resetSeen = false;
        unsigned sent = 0;
        hdl.arready = 0; hdl.rvalid = 0;
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) {
                resetSeen = resetSeen || haveAr;
                hdl.arready = 0; hdl.rvalid = 0;
                continue;
            }
            if (hdl.arvalid && hdl.arready) { haveAr = true; }
            if (hdl.rvalid && hdl.rready) { times.push_back( nowNs() ); sent++; }
            hdl.arready = !haveAr;
            hdl.rvalid = haveAr && sent < 4 && (sent != 2 || resetSeen);
            hdl.rid = 1; hdl.rdata = sc_bv<32>( rdataOf( 1, sent ) ); hdl.rresp = AXIRESP_OKAY; hdl.rlast = sent == 3;
        }
    }
    void print() { std::printf( "rec %s recv=%s times=%s\\n", name(), join( recv ).c_str(), join( times ).c_str() ); }
};

SC_MODULE( probe )
{
    sc_clock clk;
    sc_signal<bool> rst_n;
    srcR src;
    dstR dst;

    SC_HAS_PROCESS( probe );
    probe( sc_module_name n ) : sc_module( n ), clk( "clk", 10, SC_NS ), src( "srcR" ), dst( "dstR" )
    {
        src.clk( clk ); src.rst_n( rst_n ); dst.clk( clk ); dst.rst_n( rst_n );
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
        src.print(); dst.print();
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
    tmpdir = tempfile.mkdtemp(prefix='a2c_axi_read_reset_')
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
                src, dst = rec.get('srcR', {}), rec.get('dstR', {})
                check(src.get('recv') == [0x100, 0x101, 0x200],
                      f"srcR: the master gets A0 and A1 before the reset and B0 after it (got {src.get('recv')})")
                check(src.get('atFall') == [0],
                      f"srcR: RVALID and RDATA low one step after the reset asserts (got {src.get('atFall')})")
                check(src.get('rvalidInReset') == [0, 0],
                      f"srcR: RVALID low on both edges in reset (got {src.get('rvalidInReset')})")
                check(src.get('returned') == [5], f"srcR: every model send returns, 4 of A and 1 of B (got {src.get('returned')})")
                check(dst.get('recv') == [0x100, 0x101, 0x102, 0x103],
                      f"dstR: the model gets all four beats once and in order (got {dst.get('recv')})")
                times = dst.get('times', [])
                check(len(times) == 4 and not any(t in RESET_EDGES for t in times),
                      f"dstR: four R transfers, none on an edge in reset (times={times})")
                for scenario in ('srcR', 'dstR'):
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
