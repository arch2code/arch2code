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
  The BFM offers the held beat at the offer point, halfway through the
  clock's high phase, so peek() returns 7 at 22.5 ns. rdy stays low while
  the model only peeks. The model reads at 51.5 ns, with the clock high, so
  rdy rises there and the RTL hands 7 over on the 60 ns edge. The RTL then
  holds 8, which the next peek() sees at the 62.5 ns offer point, and a
  read() made there takes it on the 70 ns edge.
- burst: a four-beat burst channel behind the src BFM. peek() returns the
  burst's first beat, 20, as the RTL holds it at the offer point, before the
  BFM has written any beat into the burst buffer. readClocked() then takes
  20 to 23.
- withdraw: the RTL lowers vld on 7 at the 30 ns edge with no handshake. The
  BFM withdraws the offer at the next offer point, so the port is not
  active at 36 ns, and the next peek() waits for the 9 the RTL drives from
  40 ns. read() takes 9, not the 7 peeked first.
- delay: the channel has a 15 ns delay, which a src BFM's channel spends in
  read() with rdy low. peek() returns the offered beat at once. read() at
  22.5 ns ends its delay at 37.5 ns, in the low phase, so rdy rises one step
  after the 40 ns edge and the RTL hands 7 over on the 50 ns edge, where
  read() returns. The RTL then holds 8, which peek() sees at the 52.5 ns
  offer point, and a read() made there takes it on the 80 ns edge.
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
#include <vector>
#include <memory>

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
    bool operator==( const wordSt& o ) const { return w == o.w; }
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
    std::string mode;
    std::unique_ptr<rdy_vld_channel<wordSt>> bCh;
    rdy_vld_in<wordSt> bIn;
    rdy_vld_hdl_if<sc_bv<64>> hdl;
    rdy_vld_src_bfm<wordSt, sc_bv<64>> bfm;

    SC_HAS_PROCESS( probe );
    probe( sc_module_name n, std::string mode_ ) : sc_module( n ), clk( "clk", 10, SC_NS ),
        mCh( "mCh", "tb", BACKPRESSURE_ALLOWED ), mIn( "mIn" ), mOut( "mOut" ), mode( mode_ ),
        // A burst channel carries four-beat transactions.
        bCh( mode_ == "burst"
             ? std::make_unique<rdy_vld_channel<wordSt>>( "bCh", "tb", BACKPRESSURE_ALLOWED, "fixed_size",
                                                          4 * sizeof( wordSt ), "" )
             : std::make_unique<rdy_vld_channel<wordSt>>( "bCh", "tb", BACKPRESSURE_ALLOWED ) ),
        bIn( "bIn" ), bfm( "bfm" )
    {
        mIn( mCh ); mOut( mCh );
        bIn( *bCh ); bfm.if_p( *bCh ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        if (mode == "delay") { bCh->setTimed( 15, TIMED_DELAY_FIXED_INIT ); }
        SC_THREAD( resetThread );
        if (mode == "base") { SC_THREAD( mWriter ); SC_THREAD( mReader ); }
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
    // A rdy/vld source: vld rises with the first beat on the first edge out
    // of reset, and each handshake moves on to the next beat. In withdraw,
    // the RTL lowers vld on beat 7 at the 30 ns edge with no handshake and
    // drives 9 from the 40 ns edge instead.
    void rtl()
    {
        std::vector<std::uint64_t> beats = mode == "burst" ? std::vector<std::uint64_t>{ 20, 21, 22, 23 }
                                                           : std::vector<std::uint64_t>{ 7, 8 };
        hdl.vld = 0;
        std::size_t next = 0;
        bool driving = false;
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n.read()) { continue; }
            const unsigned long long now = nowPs();
            if (driving && hdl.rdy.read()) {
                std::printf( "rtl hs %llu at %llu\\n", (unsigned long long)beats[next], now );
                next++;
                driving = false;
            }
            if (mode == "withdraw" && now == 30000 && driving) {
                hdl.vld = 0;
                beats[next] = 9;
                driving = false;
                continue;
            }
            if (mode == "withdraw" && now == 30000) { continue; }
            if (!driving && next < beats.size()) {
                wordSt v; v.w = beats[next];
                hdl.data = v.sc_pack();
                hdl.vld = 1;
                driving = true;
            } else if (!driving) {
                hdl.vld = 0;
            }
        }
    }
    void say( const char *what, const wordSt &v )
    {
        std::printf( "b %s %llu at %llu\\n", what, (unsigned long long)v.w, nowPs() );
    }
    void bReader()
    {
        wordSt v;
        if (mode == "burst") {
            // The RTL holds the burst's first beat; the BFM has written none.
            bIn->peek( v ); say( "peek", v );
            for (int i = 0; i < 4; i++) { bIn->readClocked( v ); say( "read", v ); }
        } else if (mode == "withdraw") {
            bIn->peek( v ); say( "peek", v );
            // The RTL lowers vld at 30 ns, and the BFM withdraws the offer
            // at the 32.5 ns offer point.
            wait( sc_time( 36, SC_NS ) - sc_time_stamp() );
            std::printf( "b active %d at %llu\\n", int( bIn->isActive() ), nowPs() );
            bIn->peek( v ); say( "peek", v );
            bIn->read( v ); say( "read", v );
        } else {
            bIn->peek( v ); say( "peek", v );
            if (mode == "base") { wait( 29, SC_NS ); }
            bIn->peek( v ); say( "peek", v );
            bIn->read( v ); say( "read", v );
            bIn->peek( v ); say( "peek", v );
            bIn->read( v ); say( "read", v );
        }
        sc_stop();
    }
};

int sc_main( int, char *argv[] )
{
    logging::GetInstance().setDefaultVerbosity( VERBOSITY_MEDIUM );
    probe p( "p", argv[1] );
    sc_start( 200, SC_NS );
    std::printf( "probe done\\n" );
    return 0;
}
"""

# Per run, the lines the probe must print, in order per prefix, and what each
# prefix checks.
EXPECTED = {
    'base': {
        'm': ['m peek 5 at 3000 writer 0',
              'm peek 5 at 3000 writer 0',
              'm read 5 at 5000',
              'm peek 6 at 5000',
              'm read 6 at 5000'],
        'b': ['b peek 7 at 22500',
              'b peek 7 at 51500',
              'b read 7 at 60000',
              'b peek 8 at 62500',
              'b read 8 at 70000'],
        'rtl': ['rtl hs 7 at 60000',
                'rtl hs 8 at 70000'],
    },
    'burst': {
        'b': ['b peek 20 at 22500',
              'b read 20 at 60000',
              'b read 21 at 60000',
              'b read 22 at 60000',
              'b read 23 at 60000'],
    },
    'withdraw': {
        'b': ['b peek 7 at 22500',
              'b active 0 at 36000',
              'b peek 9 at 42500',
              'b read 9 at 50000'],
    },
    'delay': {
        'b': ['b peek 7 at 22500',
              'b peek 7 at 22500',
              'b read 7 at 50000',
              'b peek 8 at 52500',
              'b read 8 at 80000'],
        'rtl': ['rtl hs 7 at 50000',
                'rtl hs 8 at 80000'],
    },
}
NAMES = {
    ('base', 'm'): "model to model: peek() blocks for the writer, shows the beat without taking it, and read() takes it",
    ('base', 'b'): "src BFM: peek() sees the RTL's held beat at the offer point, and read() takes it at the handshake",
    ('base', 'rtl'): "src BFM: the RTL hands each beat over only on the edge after the model's read(), not while it peeks",
    ('burst', 'b'): "src BFM, burst channel: peek() returns the burst's first beat as the RTL holds it, before the "
                    "BFM has written any beat, and readClocked() takes the four beats",
    ('withdraw', 'b'): "src BFM: a beat the RTL drops with no handshake is withdrawn, peek() then waits for the next "
                       "beat, and read() takes that one",
    ('delay', 'b'): "src BFM, 15 ns delay: peek() sees the offered beat at once, read() returns at the handshake "
                    "after its delay, and the next beat is offered at the next offer point",
    ('delay', 'rtl'): "src BFM, 15 ns delay: the RTL hands each beat over on the first edge after rdy rises, once "
                      "the read's delay has ended",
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
        for mode, prefixes in EXPECTED.items():
            try:
                run = subprocess.run([binPath, mode], capture_output=True, text=True, timeout=60,
                                     env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
            except subprocess.TimeoutExpired:
                check(False, f"{mode}: probe finishes within 60 s")
                continue
            output = run.stdout + run.stderr
            check(run.returncode == 0 and 'probe done' in output,
                  f"{mode}: probe runs to completion (exit {run.returncode})")
            lines = [line.strip() for line in run.stdout.splitlines()]
            if os.environ.get('PEEK_SHOW'):
                print('\n'.join(lines))
            for prefix, want in prefixes.items():
                got = [line for line in lines if line.split(' ', 1)[0] == prefix]
                check(got == want, f"{mode}: {NAMES[(mode, prefix)]} (got {got})")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    test_rdy_vld_peek()
    if FAILURES:
        print(f"\n  SOME TESTS FAILED ({len(FAILURES)})")
        sys.exit(1)
    print("\n  ALL TESTS PASSED!")
    sys.exit(0)
