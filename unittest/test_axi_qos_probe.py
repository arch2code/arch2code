#!/usr/bin/env python3
"""The axi_read and axi_write BFMs carry ARQOS and AWQOS when the port binds
arqos_t / awqos_t (AMBA AXI IHI 0022 Issue L A4.8.1, Table A4.17).

The probe drives each BFM's hdl_if pins from a SystemC thread that stands in
for the RTL, as test_axi_read_reset_probe.py does. The boot reset lasts to
25 ns. Each scenario moves two address beats, with QoS values 0xA then 0x3;
the dst scenarios add a third beat whose model master never sets the QoS:

- arSrc / awSrc: an HDL master behind the src BFM drives the beats; the model
  completer must receive each beat's QoS. The BFM drives no QoS pin of its own
  here, so only the sampled value is checked.
- arDst / awDst: a model master sends the beats through the dst BFM; the HDL
  completer must see each beat's QoS on the pins at its handshake (0 on the
  third, the AXI default of Table A4.17), and 0 on the pins on each of the
  three edges in reset (0, 10 and 20 ns), where the BFM drives the address
  payload to 0. The probe's QoS structure's constructor sets 0x5, standing in
  for a generated structure, whose constructor leaves its members unset.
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
// A default-constructed QoS holds 0x5, not 0: only the address structure's constructor can make it 0.
struct qosSt : bitsSt<4> { qosSt() { w = 0x5; } };
using rdChanT = axi_read_channel<wordSt, wordSt, std::monostate, std::monostate, _axiIdT, 4, qosSt>;
using rdHdlT = axi_read_hdl_if<sc_bv<32>, sc_bv<32>, bool, bool, sc_bv<4>, sc_bv<4>>;
using rdAddrT = axiReadAddressSt<wordSt, std::monostate, _axiIdT, 4, qosSt>;
using wrChanT = axi_write_channel<wordSt, wordSt, strbSt, std::monostate, std::monostate, std::monostate, _axiIdT, 4, qosSt>;
using wrHdlT = axi_write_hdl_if<sc_bv<32>, sc_bv<32>, sc_bv<4>, bool, bool, bool, sc_bv<4>, sc_bv<4>>;
using wrAddrT = axiWriteAddressSt<wordSt, std::monostate, _axiIdT, 4, qosSt>;

const std::uint64_t QOS[2] = { 0xA, 0x3 };

std::string join( const std::vector<std::uint64_t> &v )
{
    std::string s;
    for (auto x : v) { s += std::format( "{},", x ); }
    return s;
}

SC_MODULE( arSrc )
{
    sc_in<bool> clk, rst_n;
    rdChanT ch;
    axi_read_in<wordSt, wordSt, std::monostate, std::monostate, _axiIdT, 4, qosSt> in;
    rdHdlT hdl;
    axi_read_src_bfm<wordSt, wordSt, sc_bv<32>, sc_bv<32>, bool, bool, sc_bv<4>,
                     std::monostate, std::monostate, _axiIdT, 4, sc_bv<4>, qosSt> bfm;
    std::vector<std::uint64_t> got;
    SC_HAS_PROCESS( arSrc );
    // Declared before the run starts, as the channel asserts.
    void end_of_elaboration() override { in->setCycleTransaction( PORTTYPE_IN ); }
    arSrc( sc_module_name n ) : sc_module( n ), ch( "ch", "tb" ), in( "in" ), bfm( "bfm" )
    {
        in( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( model ); SC_THREAD( hdlThread );
    }
    void model()
    {
        for (int k = 0; k < 2; k++) { rdAddrT a; in->receiveAddr( a ); got.push_back( a.qos.w ); }
    }
    void hdlThread()
    {
        int issued = 0;
        hdl.arvalid = 0; hdl.rready = 0;
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) { hdl.arvalid = 0; continue; }
            if (hdl.arvalid && hdl.arready) { issued++; }
            hdl.arvalid = issued < 2;
            hdl.arid = 0; hdl.araddr = 0; hdl.arlen = 0; hdl.arsize = 2; hdl.arburst = AXIBURST_INCR;
            hdl.arqos = sc_bv<4>( QOS[issued < 2 ? issued : 1] );
        }
    }
    void print() { std::printf( "rec %s got=%s\\n", name(), join( got ).c_str() ); }
};

SC_MODULE( arDst )
{
    sc_in<bool> clk, rst_n;
    rdChanT ch;
    axi_read_out<wordSt, wordSt, std::monostate, std::monostate, _axiIdT, 4, qosSt> out;
    rdHdlT hdl;
    axi_read_dst_bfm<wordSt, wordSt, sc_bv<32>, sc_bv<32>, bool, bool, sc_bv<4>,
                     std::monostate, std::monostate, _axiIdT, 4, sc_bv<4>, qosSt> bfm;
    std::vector<std::uint64_t> got, inReset;
    SC_HAS_PROCESS( arDst );
    // Declared before the run starts, as the channel asserts.
    void end_of_elaboration() override { out->setCycleTransaction( PORTTYPE_OUT ); }
    arDst( sc_module_name n ) : sc_module( n ), ch( "ch", "tb" ), out( "out" ), bfm( "bfm" )
    {
        out( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( model ); SC_THREAD( hdlThread );
    }
    void model()
    {
        for (int k = 0; k < 3; k++) {
            rdAddrT a;
            a.arid = 0; a.araddr.w = 0; a.arlen = 0; a.arsize = 2; a.arburst = AXIBURST_INCR;
            if (k < 2) { a.qos.w = QOS[k]; }
            out->sendAddr( a );
        }
    }
    void hdlThread()
    {
        hdl.arready = 0; hdl.rvalid = 0;
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) { inReset.push_back( sc_bv<4>( hdl.arqos.read() ).to_uint64() ); hdl.arready = 0; continue; }
            if (hdl.arvalid && hdl.arready) { got.push_back( sc_bv<4>( hdl.arqos.read() ).to_uint64() ); }
            hdl.arready = 1;
        }
    }
    void print() { std::printf( "rec %s got=%s inReset=%s\\n", name(), join( got ).c_str(), join( inReset ).c_str() ); }
};

SC_MODULE( awSrc )
{
    sc_in<bool> clk, rst_n;
    wrChanT ch;
    axi_write_in<wordSt, wordSt, strbSt, std::monostate, std::monostate, std::monostate, _axiIdT, 4, qosSt> in;
    wrHdlT hdl;
    axi_write_src_bfm<wordSt, wordSt, strbSt, sc_bv<32>, sc_bv<32>, sc_bv<4>, bool, bool, bool, sc_bv<4>,
                      std::monostate, std::monostate, std::monostate, _axiIdT, 4, sc_bv<4>, qosSt> bfm;
    std::vector<std::uint64_t> got;
    SC_HAS_PROCESS( awSrc );
    // Declared before the run starts, as the channel asserts.
    void end_of_elaboration() override { in->setCycleTransaction( PORTTYPE_IN ); }
    awSrc( sc_module_name n ) : sc_module( n ), ch( "ch", "tb" ), in( "in" ), bfm( "bfm" )
    {
        in( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( model ); SC_THREAD( hdlThread );
    }
    void model()
    {
        for (int k = 0; k < 2; k++) { wrAddrT a; in->receiveAddr( a ); got.push_back( a.qos.w ); }
    }
    void hdlThread()
    {
        int issued = 0;
        hdl.awvalid = 0; hdl.wvalid = 0; hdl.bready = 0;
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) { hdl.awvalid = 0; continue; }
            if (hdl.awvalid && hdl.awready) { issued++; }
            hdl.awvalid = issued < 2;
            hdl.awid = 0; hdl.awaddr = 0; hdl.awlen = 0; hdl.awsize = 2; hdl.awburst = AXIBURST_INCR;
            hdl.awqos = sc_bv<4>( QOS[issued < 2 ? issued : 1] );
        }
    }
    void print() { std::printf( "rec %s got=%s\\n", name(), join( got ).c_str() ); }
};

SC_MODULE( awDst )
{
    sc_in<bool> clk, rst_n;
    wrChanT ch;
    axi_write_out<wordSt, wordSt, strbSt, std::monostate, std::monostate, std::monostate, _axiIdT, 4, qosSt> out;
    wrHdlT hdl;
    axi_write_dst_bfm<wordSt, wordSt, strbSt, sc_bv<32>, sc_bv<32>, sc_bv<4>, bool, bool, bool, sc_bv<4>,
                      std::monostate, std::monostate, std::monostate, _axiIdT, 4, sc_bv<4>, qosSt> bfm;
    std::vector<std::uint64_t> got, inReset;
    SC_HAS_PROCESS( awDst );
    // Declared before the run starts, as the channel asserts.
    void end_of_elaboration() override { out->setCycleTransaction( PORTTYPE_OUT ); }
    awDst( sc_module_name n ) : sc_module( n ), ch( "ch", "tb" ), out( "out" ), bfm( "bfm" )
    {
        out( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( model ); SC_THREAD( hdlThread );
    }
    void model()
    {
        for (int k = 0; k < 3; k++) {
            wrAddrT a;
            a.awid = 0; a.awaddr.w = 0; a.awlen = 0; a.awsize = 2; a.awburst = AXIBURST_INCR;
            if (k < 2) { a.qos.w = QOS[k]; }
            out->sendAddr( a );
        }
    }
    void hdlThread()
    {
        hdl.awready = 0; hdl.wready = 0; hdl.bvalid = 0;
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) { inReset.push_back( sc_bv<4>( hdl.awqos.read() ).to_uint64() ); hdl.awready = 0; continue; }
            if (hdl.awvalid && hdl.awready) { got.push_back( sc_bv<4>( hdl.awqos.read() ).to_uint64() ); }
            hdl.awready = 1;
        }
    }
    void print() { std::printf( "rec %s got=%s inReset=%s\\n", name(), join( got ).c_str(), join( inReset ).c_str() ); }
};

SC_MODULE( probe )
{
    sc_clock clk;
    sc_signal<bool> rst_n;
    arSrc ars; arDst ard; awSrc aws; awDst awd;
    SC_HAS_PROCESS( probe );
    probe( sc_module_name n ) : sc_module( n ), clk( "clk", 10, SC_NS ),
                                ars( "arSrc" ), ard( "arDst" ), aws( "awSrc" ), awd( "awDst" )
    {
        ars.clk( clk ); ars.rst_n( rst_n ); ard.clk( clk ); ard.rst_n( rst_n );
        aws.clk( clk ); aws.rst_n( rst_n ); awd.clk( clk ); awd.rst_n( rst_n );
        SC_THREAD( run );
    }
    void run()
    {
        rst_n = 0;
        wait( 25, SC_NS );
        rst_n = 1;
        wait( 1, SC_US );
        ars.print(); ard.print(); aws.print(); awd.print();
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
    tmpdir = tempfile.mkdtemp(prefix='a2c_axi_qos_')
    try:
        binPath = buildProbe(tmpdir, PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"QoS probe must build and link: {binPath}")
        else:
            try:
                run = subprocess.run([binPath], capture_output=True, text=True, timeout=60,
                                     env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
                output = run.stdout + run.stderr
            except subprocess.TimeoutExpired:
                run, output = None, ''
                check(False, "QoS probe finishes within 60 s")
            if run is not None:
                check(run.returncode == 0 and 'probe done' in output,
                      f"QoS probe runs to completion (status {run.returncode})")
                rec = parse(output)
                for scenario in ('arSrc', 'awSrc'):
                    got = rec.get(scenario, {}).get('got')
                    check(got == [0xA, 0x3],
                          f"{scenario}: the model receives each beat's QoS from the pins, 0xA then 0x3 (got {got})")
                for scenario in ('arDst', 'awDst'):
                    got = rec.get(scenario, {}).get('got')
                    inReset = rec.get(scenario, {}).get('inReset')
                    check(got == [0xA, 0x3, 0x0],
                          f"{scenario}: the HDL completer sees each beat's QoS at its handshake, 0xA, 0x3, then 0 "
                          f"for the beat that never set it (got {got})")
                    check(inReset == [0, 0, 0],
                          f"{scenario}: the QoS pins are 0 on the three edges in reset, 0, 10 and 20 ns (got {inReset})")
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
