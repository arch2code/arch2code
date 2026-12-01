#!/usr/bin/env python3
"""axi_read and axi_write receive ports read a waiting address without taking it.

A block that must set up before it accepts an address (Keystone FAC: fac_mspi
programs the flash link from fields of the address, and fac_flash_arb takes an
address only once fac_mspi has) needs the address while it is still waiting.
peekAddr() returns it and leaves it there: the sender's sendAddr() has not
returned, and receiveAddr() then takes the same address. The probe checks this
on both channels. The port thunkers forward peekAddr() as they forward
receiveAddr(); the probe does not bind one.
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
#include "axi_read_channel.h"
#include "axi_write_channel.h"
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <format>
#include <string>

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
    std::string prt( bool = false ) const { return std::format( "0x{:x}", w ); }
    bool operator==( const bitsSt& o ) const { return w == o.w; }
};
using wordSt = bitsSt<32>;
using strbSt = bitsSt<4>;

static int failures = 0;
static void expect( bool ok, const char *what )
{
    std::printf( "%s: %s\\n", ok ? "PASS" : "FAIL", what );
    if (!ok) failures++;
}

SC_MODULE( probe )
{
    axi_read_channel<wordSt, wordSt> rd;
    axi_write_channel<wordSt, wordSt, strbSt> wr;
    axi_read_out<wordSt, wordSt> rdOut;
    axi_read_in<wordSt, wordSt> rdIn;
    axi_write_out<wordSt, wordSt, strbSt> wrOut;
    axi_write_in<wordSt, wordSt, strbSt> wrIn;
    bool rdSent = false, wrSent = false;
    SC_CTOR( probe ) : rd( "rd", "tb", "api_list_size", 256, "" ), wr( "wr", "tb", "api_list_size", 256, "" ), rdOut( "rdOut" ), rdIn( "rdIn" ), wrOut( "wrOut" ), wrIn( "wrIn" )
    {
        rdOut( rd ); rdIn( rd ); wrOut( wr ); wrIn( wr );
        SC_THREAD( sendRd ); SC_THREAD( sendWr ); SC_THREAD( recv );
    }
    void sendRd() { axiReadAddressSt<wordSt> a; std::memset( &a, 0, sizeof( a ) ); a.araddr.w = 0x1234; a.arsize = 2; a.arburst = AXIBURST_INCR; rdOut->sendAddr( a ); rdSent = true; }
    void sendWr() { axiWriteAddressSt<wordSt> a; std::memset( &a, 0, sizeof( a ) ); a.awaddr.w = 0x5678; a.awsize = 2; a.awburst = AXIBURST_INCR; wrOut->sendAddr( a ); wrSent = true; }
    void recv()
    {
        wait( 10, SC_NS );
        axiReadAddressSt<wordSt> pr, tr;
        rdIn->peekAddr( pr );
        wait( 10, SC_NS );
        expect( pr.araddr.w == 0x1234, "axi_read peekAddr returns the waiting address" );
        expect( !rdSent, "axi_read peekAddr leaves it waiting: sendAddr has not returned" );
        rdIn->receiveAddr( tr );
        expect( tr.araddr.w == 0x1234, "axi_read receiveAddr then takes the same address" );
        axiWriteAddressSt<wordSt> pw, tw;
        wrIn->peekAddr( pw );
        wait( 10, SC_NS );
        expect( pw.awaddr.w == 0x5678, "axi_write peekAddr returns the waiting address" );
        expect( !wrSent, "axi_write peekAddr leaves it waiting: sendAddr has not returned" );
        wrIn->receiveAddr( tw );
        expect( tw.awaddr.w == 0x5678, "axi_write receiveAddr then takes the same address" );
        wait( 10, SC_NS );
        expect( rdSent && wrSent, "both sendAddr calls return once their address is taken" );
        std::printf( "failures=%d\\n", failures );
        sc_stop();
    }
};

int sc_main( int, char *[] )
{
    setvbuf( stdout, nullptr, _IONBF, 0 );
    logging::GetInstance().setDefaultVerbosity( VERBOSITY_MEDIUM );
    probe p( "p" );
    sc_start();
    return failures ? 1 : 0;
}
"""

FAILURES = []


def check(condition, message):
    print(f"  {'PASS' if condition else 'FAIL'}: {message}")
    if not condition:
        FAILURES.append(message)


def test_axi_peek_addr():
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix='a2c_axi_peek_addr_')
    try:
        binPath = buildProbe(tmpdir, PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"the peekAddr probe must build and link: {binPath[:600]}")
            return
        run = subprocess.run([binPath], capture_output=True, text=True, timeout=60,
                             env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
        output = run.stdout + run.stderr
        check(run.returncode == 0, f"the probe exits with status 0 (got {run.returncode})")
        check(output.count('PASS: ') == 7 and 'failures=0' in output, "all 7 peekAddr checks pass")
        if FAILURES:
            print(output)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    test_axi_peek_addr()
    if FAILURES:
        print(f"{len(FAILURES)} check(s) failed")
        sys.exit(1)
    print("all checks passed")
