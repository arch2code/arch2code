#!/usr/bin/env python3
"""peek() on a rdy_vld_in port shows the next beat without taking it.

A model calls peek() to look at a request before it accepts it. peek() blocks
until a beat is offered and copies it. The beat stays in the channel until
read() takes it, so a second peek() returns the same beat at once.

The probe checks both paths a model port can have:
- model to model: a writer sends 5 at 3 ns and 6 after it. The reader's peek()
  returns 5 at 3 ns with the writer still blocked, a second peek() returns 5
  again, and read() takes 5 at 5 ns.
- src BFM: the RTL raises vld with 7 on the first edge out of reset, at 20 ns.
  The BFM offers the held beat at the sample point, one step before the
  falling edge, so peek() returns 7 at 24.999 ns. rdy stays low while the
  model only peeks. The model reads at 51.999 ns, with the clock high, so rdy
  rises there and the RTL hands 7 over on the 60 ns edge. The RTL then holds
  8, which the next peek() sees at the 64.999 ns sample point, and a read()
  made there takes it on the 70 ns edge.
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
#include "rdy_vld_bfm.h"
#include <cstdint>
#include <cstdio>
#include <format>
#include <string>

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
    std::string prt( bool = false ) const { return std::format( "0x{:x}", w ); }
};

unsigned long long nowPs() { return sc_time_stamp().value(); }

SC_MODULE( probe )
{
    sc_clock clk;
    sc_signal<bool> rst_n;

    // Model to model.
    rdy_vld_channel<wordSt> mCh;
    rdy_vld_in<wordSt> mIn;
    rdy_vld_out<wordSt> mOut;
    bool writerReturned = false;

    // Through the src BFM.
    rdy_vld_channel<wordSt> bCh;
    rdy_vld_in<wordSt> bIn;
    rdy_vld_hdl_if<sc_bv<64>> hdl;
    rdy_vld_src_bfm<wordSt, sc_bv<64>> bfm;

    SC_HAS_PROCESS( probe );
    probe( sc_module_name n ) : sc_module( n ), clk( "clk", 10, SC_NS ),
        mCh( "mCh", "tb", BACKPRESSURE_ALLOWED ), mIn( "mIn" ), mOut( "mOut" ),
        bCh( "bCh", "tb", BACKPRESSURE_ALLOWED ), bIn( "bIn" ), bfm( "bfm" )
    {
        mIn( mCh ); mOut( mCh );
        bIn( bCh ); bfm.if_p( bCh ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( resetThread );
        SC_THREAD( mWriter ); SC_THREAD( mReader );
        SC_THREAD( rtl ); SC_THREAD( bReader );
    }
    void resetThread()
    {
        rst_n = 0;
        wait( 15, SC_NS );
        rst_n = 1;
    }
    void mWriter()
    {
        wait( 3, SC_NS );
        wordSt v;
        v.w = 5; mOut->write( v );
        writerReturned = true;
        v.w = 6; mOut->write( v );
    }
    void mReader()
    {
        wordSt v;
        mIn->peek( v );
        std::printf( "m peek %llu at %llu writer %d\\n", (unsigned long long)v.w, nowPs(), writerReturned );
        mIn->peek( v );
        std::printf( "m peek %llu at %llu writer %d\\n", (unsigned long long)v.w, nowPs(), writerReturned );
        wait( 2, SC_NS );
        mIn->read( v );
        std::printf( "m read %llu at %llu\\n", (unsigned long long)v.w, nowPs() );
        mIn->peek( v );
        std::printf( "m peek %llu at %llu\\n", (unsigned long long)v.w, nowPs() );
        mIn->read( v );
        std::printf( "m read %llu at %llu\\n", (unsigned long long)v.w, nowPs() );
    }
    // A rdy/vld source: vld rises with 7 on the first edge out of reset, and
    // each handshake moves on to the next value.
    void rtl()
    {
        hdl.vld = 0;
        std::uint64_t next = 7;
        bool driving = false;
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n.read()) { continue; }
            if (driving && hdl.rdy.read()) {
                std::printf( "rtl hs %llu at %llu\\n", (unsigned long long)next, nowPs() );
                next++;
                driving = false;
            }
            if (!driving && next <= 8) {
                wordSt v; v.w = next;
                hdl.data = v.sc_pack();
                hdl.vld = 1;
                driving = true;
            } else if (!driving) {
                hdl.vld = 0;
            }
        }
    }
    void bReader()
    {
        wordSt v;
        bIn->peek( v );
        std::printf( "b peek %llu at %llu\\n", (unsigned long long)v.w, nowPs() );
        wait( 27, SC_NS );
        bIn->peek( v );
        std::printf( "b peek %llu at %llu\\n", (unsigned long long)v.w, nowPs() );
        bIn->read( v );
        std::printf( "b read %llu at %llu\\n", (unsigned long long)v.w, nowPs() );
        bIn->peek( v );
        std::printf( "b peek %llu at %llu\\n", (unsigned long long)v.w, nowPs() );
        bIn->read( v );
        std::printf( "b read %llu at %llu\\n", (unsigned long long)v.w, nowPs() );
        sc_stop();
    }
};

int sc_main( int, char *[] )
{
    logging::GetInstance().setDefaultVerbosity( VERBOSITY_MEDIUM );
    probe p( "p" );
    sc_start( 200, SC_NS );
    std::printf( "probe done\\n" );
    return 0;
}
"""

# The lines the probe must print, in order per prefix.
EXPECTED = {
    'm': ['m peek 5 at 3000 writer 0',
          'm peek 5 at 3000 writer 0',
          'm read 5 at 5000',
          'm peek 6 at 5000',
          'm read 6 at 5000'],
    'b': ['b peek 7 at 24999',
          'b peek 7 at 51999',
          'b read 7 at 60000',
          'b peek 8 at 64999',
          'b read 8 at 70000'],
    'rtl': ['rtl hs 7 at 60000',
            'rtl hs 8 at 70000'],
}
NAMES = {
    'm': "model to model: peek() blocks for the writer, shows the beat without taking it, and read() takes it",
    'b': "src BFM: peek() sees the RTL's held beat at the sample point, and read() takes it at the handshake",
    'rtl': "src BFM: the RTL hands each beat over only on the edge after the model's read(), not while it peeks",
}

FAILURES = []


def check(condition, message):
    print(f"  {'PASS' if condition else 'FAIL'}: {message}")
    if not condition:
        FAILURES.append(message)


def test_rdy_vld_peek():
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix='a2c_rdy_vld_peek_')
    try:
        binPath = buildProbe(tmpdir, PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"probe must build and link: {binPath}")
            return
        try:
            run = subprocess.run([binPath], capture_output=True, text=True, timeout=60,
                                 env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
        except subprocess.TimeoutExpired:
            check(False, "probe finishes within 60 s")
            return
        output = run.stdout + run.stderr
        check(run.returncode == 0 and 'probe done' in output, f"probe runs to completion (exit {run.returncode})")
        lines = [line.strip() for line in run.stdout.splitlines()]
        for prefix, want in EXPECTED.items():
            got = [line for line in lines if line.split(' ', 1)[0] == prefix]
            check(got == want, f"{NAMES[prefix]} (got {got})")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    test_rdy_vld_peek()
    if FAILURES:
        print(f"\n  SOME TESTS FAILED ({len(FAILURES)})")
        sys.exit(1)
    print("\n  ALL TESTS PASSED!")
    sys.exit(0)
