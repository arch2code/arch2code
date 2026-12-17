#!/usr/bin/env python3
"""external_reg_dst_bfm delivers every command to the RTL, in order.

The dst BFM turns each reg_write_cmd from the model into a one-cycle `write`
pulse on the HDL side. One time step after the pulse's edge it publishes the
registered rdata the pulse produced. Only then does it return to read(), which
completes the command, so firmware's next write waits for the RTL to take this
one. Each command reaches the RTL as its own pulse, in the order issued, and
back-to-back commands reach it on consecutive clocks.

The probe drives back-to-back APB writes through the shipped registerHandler
and hwRegisterIf into the BFM, with a stub RTL register behind it that logs
every pulse. Two and three writes must each produce that many pulses with the
written values, leave the register holding the last one, and read it back.

A write issued while rst_n is low must reach the RTL once reset releases, in
order, so the RTL ends holding the last value written.

In the reset case firmware writes three times back to back and rst_n asserts
for two clocks right after the first strobe, so the second and third writes
arrive in reset. In the in-reset case rst_n starts low until 95 ns and
firmware writes twice back to back from 30 ns. In the readBack case firmware
reads the register right after each write, and must get the value it wrote,
which the RTL publishes at the strobe's edge. The skew case is readBack with
an RTL that drives rdata 100 ps after the edge, as the UVM responder does
(DRIVE_SKEW in a2c_clk_if.sv). In the rate case firmware writes four times
back to back, and the RTL must see the pulses one clock apart.
"""

import os
import shutil
import subprocess
import sys
import tempfile

from test_watchdog_no_terminator import buildProbe

PROBE_SRC = """
#include "systemc.h"
#include "logging.h"
#include "q_assert.h"
#include "apb_channel.h"
#include "addressMap.h"
#include "hwRegister.h"
#include "external_reg_channel.h"
#include "external_reg_bfm.h"
#include <cstdint>
#include <cstdio>
#include <format>
#include <string>
#include <vector>

struct addrSt {
    static constexpr unsigned _bitWidth = 32;
    static const char* getValueType() { return ""; }
    std::uint64_t getStructValue() const { return value; }
    std::uint64_t _getAddress() const { return value; }
    std::string prt( bool = false ) const { return std::format( "addr:0x{:x}", value ); }
    bool operator==( const addrSt& o ) const { return value == o.value; }
    std::uint32_t value = 0;
};

struct dataSt {
    static constexpr unsigned _bitWidth = 32;
    static const char* getValueType() { return ""; }
    std::uint64_t getStructValue() const { return value; }
    std::uint32_t _getData() const { return value; }
    void _setData( std::uint32_t v ) { value = v; }
    std::string prt( bool = false ) const { return std::format( "data:0x{:x}", value ); }
    bool operator==( const dataSt& o ) const { return value == o.value; }
    std::uint32_t value = 0;
};

// A 32-bit register payload in a plain word, like a generated struct.
struct regSt {
    std::uint32_t w = 0;
    static constexpr std::uint16_t _bitWidth = 32;
    typedef std::uint32_t _packedSt;
    static const char* getValueType() { return ""; }
    std::uint64_t getStructValue() const { return w; }
    void pack( _packedSt& v ) const { v = w; }
    void unpack( const _packedSt& v ) { w = v; }
    sc_bv<32> sc_pack() const { sc_bv<32> p; p = w; return p; }
    void sc_unpack( sc_bv<32> p ) { w = (std::uint32_t)p.to_uint64(); }
    std::string prt( bool = false ) const { return std::format( "0x{:08x}", w ); }
    bool operator==( const regSt& o ) const { return w == o.w; }
};

using regPort = external_reg_out<regSt>;

// CPU, APB channel, registerHandler and hwRegisterIf, up to the register's
// driver port. The CPU issues `count` back-to-back writes, then reads back.
// With inReset it writes twice back to back from 30 ns instead, while rst_n
// is low, and prints the time it issues each write. With
// readBack it reads the register right after each write.
SC_MODULE( driverSide )
{
    apb_channel<addrSt, dataSt> bus;
    sc_port<apb_out_if<addrSt, dataSt>> cpu;
    sc_port<apb_in_if<addrSt, dataSt>> apbIn;
    regPort port;
    logBlock log_;
    addressMap regs;
    hwRegisterIf<regSt, regPort, 4, false> ext;
    int count;
    bool inReset;
    bool readEach;
    std::vector<std::uint32_t> eachRead;
    std::uint32_t readBack = 0;
    bool done = false;

    SC_HAS_PROCESS( driverSide );
    driverSide( sc_module_name n, int count_, bool inReset_, bool readEach_ )
      : sc_module( n ), bus( "bus", "tb" ), cpu( "cpu" ), apbIn( "apbIn" ), port( "port" ),
        log_( name() ), regs( log_ ), ext( &port ), count( count_ ), inReset( inReset_ ), readEach( readEach_ )
    {
        cpu( bus );
        apbIn( bus );
        regs.addRegister( 0, 4, "ext", &ext );
        SC_THREAD( handler );
        SC_THREAD( drive );
    }

    void handler() { registerHandler( regs, apbIn, 0xff ); }

    void access( bool write, std::uint32_t &value )
    {
        addrSt a;
        dataSt d;
        d.value = value;
        cpu->request( write, a, d );
        value = d.value;
    }

    void drive()
    {
        if (inReset) {
            wait( 30, SC_NS );
            for (std::uint32_t v : { 0x11111111u, 0x22222222u }) {
                std::printf( "inResetWrite=0x%08x@%s\\n", v, sc_time_stamp().to_string().c_str() );
                access( true, v );
            }
        } else {
            wait( 100, SC_NS );
        }
        for (int i = 0; !inReset && i < count; i++) {
            std::uint32_t v = 0x11111111u * (i + 1);
            access( true, v );
            if (readEach) {
                std::uint32_t r = 0;
                access( false, r );
                eachRead.push_back( r );
            }
        }
        wait( 300, SC_NS );
        access( false, readBack );
        done = true;
    }
};

// A stub RTL register: always_ff if (!rst_n) q <= 0; else if (|write) q <= wdata; assign rdata = q.
// With skew it drives rdata 100 ps after the edge.
SC_MODULE( rtlOwner )
{
    sc_port<external_reg_hdl_if<sc_bv<32>>> hdl;
    sc_in<bool> clk;
    sc_in<bool> rst_n;
    sc_bv<32> q;
    std::vector<std::uint32_t> pulses;
    std::vector<sc_time> pulseTimes;
    bool skew = false;
    SC_HAS_PROCESS( rtlOwner );
    rtlOwner( sc_module_name n ) : sc_module( n ), hdl( "hdl" ), clk( "clk" ), rst_n( "rst_n" ) { SC_THREAD( run ); }
    void run()
    {
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) {
                q = 0;
            } else if (hdl->write.read().or_reduce()) {
                q = hdl->wdata.read();
                pulses.push_back( (std::uint32_t)q.to_uint64() );
                pulseTimes.push_back( sc_time_stamp() );
            }
            if (skew) {
                wait( 100, SC_PS );
            }
            hdl->rdata = q;
        }
    }
};

struct hdlIf : external_reg_hdl_if<sc_bv<32>> {};

// Asserts reset for two clocks from the edge that samples the first strobe.
SC_MODULE( resetter )
{
    sc_port<external_reg_hdl_if<sc_bv<32>>> hdl;
    sc_in<bool> clk;
    sc_out<bool> rst_n;
    SC_HAS_PROCESS( resetter );
    resetter( sc_module_name n ) : sc_module( n ), hdl( "hdl" ), clk( "clk" ), rst_n( "rst_n" ) { SC_THREAD( run ); }
    void run()
    {
        do { wait( clk.posedge_event() ); } while (!hdl->write.read().or_reduce());
        rst_n = false;
        wait( clk.posedge_event() );
        wait( clk.posedge_event() );
        rst_n = true;
    }
};

// Releases reset at 95 ns, between the 90 ns and 100 ns clock edges.
SC_MODULE( releaser )
{
    sc_out<bool> rst_n;
    SC_HAS_PROCESS( releaser );
    releaser( sc_module_name n ) : sc_module( n ), rst_n( "rst_n" ) { SC_THREAD( run ); }
    void run() { wait( 95, SC_NS ); rst_n = true; }
};

static int failures = 0;

static void expect( bool ok, const std::string &what )
{
    std::printf( "%s: %s\\n", ok ? "PASS" : "FAIL", what.c_str() );
    if (!ok) { failures++; }
}

int sc_main( int argc, char *argv[] )
{
    int count = std::stoi( argv[1] );
    std::string mode = argc > 2 ? argv[2] : "";
    bool withReset = mode == "reset";
    bool inReset = mode == "inReset";
    bool skew = mode == "skew";
    bool readEach = mode == "readBack" || skew;
    bool rate = mode == "rate";
    driverSide drv( "drv", count, inReset, readEach );
    external_reg_channel<regSt> ch( "ch", "tb" );
    sc_clock clk( "clk", 10, SC_NS );
    sc_signal<bool> rst_n( "rst_n", !inReset );
    hdlIf hdl;
    external_reg_dst_bfm<regSt, sc_bv<32>> bfm( "bfm" );
    rtlOwner rtl( "rtl" );
    rtl.skew = skew;
    drv.port( ch );
    bfm.if_p( ch );
    bfm.hdl_if_p( hdl );
    bfm.clk( clk );
    bfm.rst_n( rst_n );
    rtl.hdl( hdl );
    rtl.clk( clk );
    rtl.rst_n( rst_n );
    resetter rst( "rst" );
    rst.hdl( hdl );
    rst.clk( clk );
    sc_signal<bool> unusedRst( "unusedRst", true );
    if (withReset) { rst.rst_n( rst_n ); } else { rst.rst_n( unusedRst ); }
    releaser rel( "rel" );
    sc_signal<bool> unusedRel( "unusedRel", true );
    if (inReset) { rel.rst_n( rst_n ); } else { rel.rst_n( unusedRel ); }
    sc_start( 1, SC_US );

    // every write reaches the RTL, a write issued in reset once reset releases
    int pulses = count;
    std::uint32_t last = 0x11111111u * count;
    std::string got;
    for (auto p : rtl.pulses) { got += std::format( " 0x{:08x}", p ); }
    bool inOrder = (int)rtl.pulses.size() == pulses;
    for (int i = 0; inOrder && i < pulses; i++) {
        inOrder = rtl.pulses[i] == 0x11111111u * (i + 1);
    }
    expect( drv.done, "firmware accesses complete" );
    expect( inOrder, std::format( "the RTL sees {} write pulses in order (got{})", pulses, got ) );
    expect( (std::uint32_t)rtl.q.to_uint64() == last, std::format( "the RTL register holds 0x{:08x}", last ) );
    expect( drv.readBack == last, std::format( "firmware reads 0x{:08x} back (got 0x{:08x})", last, drv.readBack ) );
    if (readEach) {
        bool each = (int)drv.eachRead.size() == count;
        std::string reads;
        for (int i = 0; i < (int)drv.eachRead.size(); i++) {
            reads += std::format( " 0x{:08x}", drv.eachRead[i] );
            each = each && drv.eachRead[i] == 0x11111111u * (i + 1);
        }
        expect( each, std::format( "a read right after each write returns the value written (got{})", reads ) );
    }
    if (rate) {
        std::string gaps;
        bool apart = rtl.pulseTimes.size() == (size_t)count;
        for (size_t i = 1; i < rtl.pulseTimes.size(); i++) {
            sc_time gap = rtl.pulseTimes[i] - rtl.pulseTimes[i - 1];
            gaps += " " + gap.to_string();
            apart = apart && gap == sc_time( 10, SC_NS );
        }
        expect( apart, std::format( "back-to-back writes reach the RTL one clock apart (gaps{})", gaps ) );
    }
    std::printf( "failures=%d\\n", failures );
    return failures ? 1 : 0;
}
"""

CASES = (('1',), ('2',), ('3',), ('3', 'reset'), ('2', 'inReset'), ('3', 'readBack'), ('3', 'skew'), ('4', 'rate'))

LABELS = {'reset': " with a reset after the first", 'inReset': " while rst_n is low",
          'readBack': " each read back at once", 'skew': " each read back from an owner 100 ps after the edge",
          'rate': " back to back"}

FAILURES = []


def check(condition, message):
    print(f"  {'PASS' if condition else 'FAIL'}: {message}")
    if not condition:
        FAILURES.append(message)


def test_external_reg_dst_bfm():
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix='a2c_external_reg_dst_bfm_')
    try:
        binPath = buildProbe(tmpdir, PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"external_reg_dst_bfm probe must build and link: {binPath}")
            return
        for case in CASES:
            label = f"{case[0]} writes" + (LABELS[case[1]] if len(case) > 1 else "")
            try:
                run = subprocess.run([binPath, *case], capture_output=True, text=True, timeout=60,
                                     env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
            except subprocess.TimeoutExpired:
                check(False, f"{label} finish within 60 s")
                continue
            output = run.stdout + run.stderr
            before = len(FAILURES)
            check('failures=' in output, f"{label}: the probe runs to its end")
            check(run.returncode == 0, f"{label}: exits with status 0 (got {run.returncode})")
            lines = [l for l in output.splitlines() if l.startswith(('PASS: ', 'FAIL: '))]
            expected = 5 if {'readBack', 'skew', 'rate'} & set(case) else 4
            check(len(lines) == expected, f"{label}: runs {expected} checks (got {len(lines)})")
            for line in lines:
                what = line[6:]
                check(line.startswith('PASS: '), f"{label}: {what}")
            if len(FAILURES) > before:
                print(output)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    test_external_reg_dst_bfm()
    if FAILURES:
        print(f"\n  SOME TESTS FAILED ({len(FAILURES)})")
        sys.exit(1)
    print("\n  ALL TESTS PASSED!")
    sys.exit(0)
