#!/usr/bin/env python3
"""ahb_channel carries the register-bus calls as AHB-Lite transfers.

The generated register code calls request(), requestWithResponse(),
reqReceive(), complete() and receivedWantsResponse() on any register bus. On
ahb_channel they are built on sendAddr(), receiveResp(), receiveAddr() and
sendResp(), so the probe checks what they put on the channel and what they
return:

- each register-bus transfer is one SINGLE NONSEQ of a whole data word
  (HSIZE 2 on a 32-bit bus), unlocked while the manager holds no lock,
  with HPROT 0b0011, seen by a subordinate that calls receiveAddr() directly;
- every AHB transfer has a response, so receivedWantsResponse() is true for
  every request, a write that request() posts returns only once the
  completer has answered it, and its HRESP ERROR does not reach the next
  transfer;
- requestWithResponse() returns HRESP ERROR for reads and writes, and a read
  returns the completer's data;
- complete() on a write sends hrdata zero, as a manager that calls
  receiveResp() directly sees;
- reqReceive() stops the run on a transfer narrower than the data word, as a
  second run of the probe shows.
"""

import os
import shutil
import subprocess
import sys
import tempfile

from test_watchdog_no_terminator import buildProbe

EXPECTED_PASSES = 17

PROBE_SRC = r'''
#include "systemc.h"
#include "logging.h"
#include "q_assert.h"
#include "ahb_channel.h"
#include <cstdint>
#include <format>
#include <iostream>
#include <string>

template <unsigned W>
struct pl {
    static constexpr unsigned _bitWidth = W;
    static constexpr unsigned _byteWidth = (W + 7) / 8;
    static constexpr unsigned _packedSize = (_byteWidth + 7) >> 3;
    typedef std::uint64_t _packedSt[_packedSize];
    std::uint64_t value = 0;
    void pack( _packedSt &v ) const { v[0] = value; }
    void unpack( const _packedSt &v ) { value = v[0]; }
    static const char* getValueType() { return ""; }
    std::uint64_t getStructValue() const { return value; }
    std::uint64_t _getAddress() const { return value; }
    std::uint64_t _getData() const { return value; }
    void _setData( std::uint64_t v ) { value = v; }
    std::string prt( bool = false ) const { return std::format( "0x{:x}", value ); }
    bool operator==( const pl& o ) const { return value == o.value; }
};
using addrSt = pl<32>;
using dataSt = pl<32>;

static int g_failures = 0;
static void check( bool ok, const std::string& what )
{
    std::cout << ( ok ? "PASS: " : "FAIL: " ) << what << "\n";
    if (!ok) ++g_failures;
}

static constexpr std::uint32_t READ_DATA = 0x1234;
static constexpr std::uint32_t ERR_ADDR = 0xE0;

SC_MODULE( harness )
{
    ahb_channel<addrSt, dataSt> chan;
    int received = 0;
    int wantsResponse = 0;
    sc_time writeAnswered;

    SC_HAS_PROCESS( harness );
    harness( sc_module_name n ) : sc_module( n ), chan( "chan", "tb" )
    {
        SC_THREAD( requester );
        SC_THREAD( completer );
    }

    void completer()
    {
        // The first transfer is read at the channel level, to see its fields.
        ahbAddrSt<addrSt> a;
        dataSt wd;
        bool lock = true;
        chan.receiveAddr( a, wd, lock );
        check( a.htrans == AHBTRANS_NONSEQ && a.hburst == AHBBURST_SINGLE,
               std::format( "a register-bus transfer is a SINGLE NONSEQ (htrans {} hburst {})", int(a.htrans), int(a.hburst) ) );
        check( a.hsize == 2, std::format( "its HSIZE is the 32-bit data word, 2 (got {})", int(a.hsize) ) );
        check( a.hprot == 0b0011, std::format( "its HPROT is 0b0011 (got {})", int(a.hprot) ) );
        check( !lock, "it is unlocked" );
        check( a.hwrite && a.haddr.value == 0x10 && wd.value == 0xdead, "it carries the write's address and data" );
        wait( 3, SC_NS );
        writeAnswered = sc_time_stamp();
        chan.sendResp( ahbRespSt<dataSt>() );

        while (true) {
            bool isWrite = false;
            addrSt addr;
            dataSt data;
            chan.reqReceive( isWrite, addr, data );
            ++received;
            if (chan.receivedWantsResponse()) ++wantsResponse;
            const bool err = addr.value == ERR_ADDR;
            wait( 1, SC_NS );
            if (isWrite) {
                chan.complete( data, err );
            } else {
                dataSt resp;
                resp.value = READ_DATA;
                chan.complete( resp, err );
            }
        }
    }

    void requester()
    {
        addrSt a;
        dataSt d;

        a.value = 0x10; d.value = 0xdead;
        chan.request( true, a, d );
        check( sc_time_stamp() == writeAnswered && writeAnswered > SC_ZERO_TIME,
               "a write that request() posts returns once the completer answers it" );

        // a posted write the completer answers with ERROR, then a read
        a.value = ERR_ADDR; d.value = 0xbad;
        chan.request( true, a, d );
        dataSt rd;
        a.value = 0x14;
        chan.request( false, a, rd );
        check( rd.value == READ_DATA,
               std::format( "the read after an errored posted write returns read data 0x{:x} (got 0x{:x})", READ_DATA, rd.value ) );

        a.value = ERR_ADDR; d.value = 0xbeef;
        check( chan.requestWithResponse( true, a, d ), "a response-aware write returns HRESP ERROR" );
        a.value = 0x18;
        check( !chan.requestWithResponse( true, a, d ), "a response-aware write returns HRESP OKAY" );
        dataSt rd2;
        a.value = ERR_ADDR;
        check( chan.requestWithResponse( false, a, rd2 ), "a response-aware read returns HRESP ERROR" );
        dataSt rd3;
        a.value = 0x1c;
        check( !chan.requestWithResponse( false, a, rd3 ), "a response-aware read returns HRESP OKAY" );
        check( rd3.value == READ_DATA, "a response-aware read returns its data" );

        // a manager at the channel level against the register-bus completer
        ahbAddrSt<addrSt> wa;
        wa.haddr.value = 0x20;
        wa.hwrite = true;
        wa.hsize = 2;
        dataSt wdata;
        wdata.value = 0x5555;
        chan.sendAddr( wa, wdata, std::nullopt );
        ahbRespSt<dataSt> resp;
        resp.hrdata.value = 0xffff;
        chan.receiveResp( resp );
        check( resp.hrdata.value == 0 && !resp.hresp, "complete() on a write sends hrdata zero and OKAY" );
        ahbAddrSt<addrSt> ra;
        ra.haddr.value = ERR_ADDR;
        ra.hsize = 2;
        chan.sendAddr( ra, wdata, std::nullopt );
        chan.receiveResp( resp );
        check( resp.hresp && resp.hrdata.value == READ_DATA, "complete() on a read sends its data and its error" );

        wait( 2, SC_NS );
        check( received == 8, std::format( "the completer received 8 requests (got {})", received ) );
        check( wantsResponse == 8, std::format( "receivedWantsResponse() is true for all 8 (got {})", wantsResponse ) );
        check( ahbWordSize<pl<8>>() == 0 && ahbWordSize<pl<16>>() == 1 && ahbWordSize<pl<64>>() == 3,
               "ahbWordSize() is log2 of the data word's bytes" );
        std::cout << "failures=" << g_failures << "\n";
        sc_stop();
    }
};

SC_MODULE( narrow )
{
    ahb_channel<addrSt, dataSt> chan;

    SC_HAS_PROCESS( narrow );
    narrow( sc_module_name n ) : sc_module( n ), chan( "chan", "tb" )
    {
        SC_THREAD( requester );
        SC_THREAD( completer );
    }

    void requester()
    {
        ahbAddrSt<addrSt> a;
        a.haddr.value = 0x10;
        a.hwrite = true;
        a.hsize = 0;
        dataSt d;
        chan.sendAddr( a, d, std::nullopt );
        ahbRespSt<dataSt> resp;
        chan.receiveResp( resp );
        std::cout << "narrow write answered\n";
        sc_stop();
    }

    void completer()
    {
        bool isWrite = false;
        addrSt addr;
        dataSt data;
        chan.reqReceive( isWrite, addr, data );
        chan.complete( data );
    }
};

int sc_main( int argc, char* argv[] )
{
    if (argc > 1 && std::string( argv[1] ) == "narrow") {
        narrow n( "n" );
        sc_start();
        return errorCode::getExitCode() > 0 ? errorCode::getExitCode() : 0;
    }
    harness h( "h" );
    sc_start();
    return g_failures == 0 ? 0 : 1;
}
'''

FAILURES = []


def check(condition, message):
    print(f"  {'PASS' if condition else 'FAIL'}: {message}")
    if not condition:
        FAILURES.append(message)


def test_ahb_channel_response():
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix='a2c_ahb_channel_response_')
    try:
        binPath = buildProbe(tmpdir, PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"ahb_channel probe must build and link: {binPath}")
            return
        try:
            run = subprocess.run([binPath], capture_output=True, text=True, timeout=60,
                                 env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
        except subprocess.TimeoutExpired:
            check(False, "the ahb_channel probe finishes within 60 s")
            return
        output = run.stdout + run.stderr
        check(run.returncode == 0, f"the probe exits with status 0 (got {run.returncode})")
        check(output.count('PASS: ') == EXPECTED_PASSES and 'failures=0' in output,
              f"all {EXPECTED_PASSES} channel checks pass")
        try:
            narrow = subprocess.run([binPath, 'narrow'], capture_output=True, text=True, timeout=60,
                                    env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
        except subprocess.TimeoutExpired:
            check(False, "the narrow-transfer run finishes within 60 s")
            return
        narrowOutput = narrow.stdout + narrow.stderr
        check(narrow.returncode != 0 and 'ahb reqReceive needs a whole-word transfer, got hsize 0' in narrowOutput
              and 'narrow write answered' not in narrowOutput,
              "reqReceive() stops the run on a byte transfer")
        output += narrowOutput
        if FAILURES:
            print(output)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    test_ahb_channel_response()
    if FAILURES:
        print(f"\n  SOME TESTS FAILED ({len(FAILURES)})")
        sys.exit(1)
    print("\n  ALL TESTS PASSED!")
    sys.exit(0)
