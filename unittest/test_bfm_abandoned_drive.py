#!/usr/bin/env python3
"""A src BFM that gives the HDL no answer for a request a reset abandoned
is not named as a BFM port that drove a pin.

A precondition break (bfmDroveSince() in bfmContractCheck.h) lists
the BFM ports that drove a pin from the sample point to the edge. A src
BFM whose model completes an abandoned request returns from the model's
call, reaches its drive point and drives nothing. The probe puts that
return in the window of a break on a rdy_vld dst BFM of the same module,
for each src BFM that abandons a request: push_ack, pop_ack, req_ack,
notify_ack and apb. It drives the hdl_if pins from SystemC threads that
stand in for the RTL, outside UVM.

Each module has its own reset and a window of 100 ns from T0. The HDL
requester raises a request in the clock before T0 and the src BFM takes
it. The model answers at T0+53 ns, in a high phase. The victim's model
writes at T0+52 ns, so its BFM reads rdy high at T0+52500 ps. The HDL
lowers rdy at T0+54 ns on its own, so the T0+60 ns edge finds the break.

- With a reset from T0+3 to T0+17 ns, the src BFM gives no answer, and
  the break names no tracked BFM port.
- Without the reset, the src BFM drives its answer at T0+53 ns, and the
  break names it.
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
#include "bfmContractCheck.h"
#include "push_ack_bfm.h"
#include "pop_ack_bfm.h"
#include "req_ack_bfm.h"
#include "notify_ack_bfm.h"
#include "apb_bfm.h"
#include "rdy_vld_bfm.h"
#include <cstdint>
#include <cstdio>
#include <format>
#include <string>

struct wordSt {
    std::uint64_t w = 0;
    static constexpr std::uint16_t _bitWidth = 32;
    static constexpr std::uint16_t _byteWidth = 4;
    typedef std::uint64_t _packedSt;
    static const char* getValueType() { return ""; }
    std::uint64_t getStructValue() const { return w; }
    std::uint64_t _getAddress() const { return w; }
    std::uint64_t _getData() const { return w; }
    void pack( _packedSt& v ) const { v = w; }
    void unpack( const _packedSt& v ) { w = v; }
    sc_bv<32> sc_pack() const { sc_bv<32> p; p = w; return p; }
    void sc_unpack( sc_bv<32> p ) { w = p.to_uint64(); }
    std::string prt( bool = false ) const { return std::format( "0x{:x}", w ); }
    bool operator==( const wordSt& o ) const { return w == o.w; }
};
using bv = sc_bv<32>;

// Per src BFM: the HDL requester's setup and access steps, ten ns apart,
// and the model's take and answer.
struct pushT {
    using chanT = push_ack_channel<wordSt>;
    using inT = push_ack_in<wordSt>;
    using hdlT = push_ack_hdl_if<bv>;
    using bfmT = push_ack_src_bfm<wordSt, bv>;
    static void setup( hdlT & ) {}
    static void access( hdlT &h ) { h.push = 1; }
    static void drop( hdlT &h ) { h.push = 0; }
    static void take( inT &p ) { wordSt v; p->pushReceive( v ); }
    static void answer( inT &p ) { p->ack(); }
};
struct popT {
    using chanT = pop_ack_channel<wordSt>;
    using inT = pop_ack_in<wordSt>;
    using hdlT = pop_ack_hdl_if<bv>;
    using bfmT = pop_ack_src_bfm<wordSt, bv>;
    static void setup( hdlT & ) {}
    static void access( hdlT &h ) { h.pop = 1; }
    static void drop( hdlT &h ) { h.pop = 0; }
    static void take( inT &p ) { p->popReceive(); }
    static void answer( inT &p ) { p->ack( wordSt() ); }
};
struct reqT {
    using chanT = req_ack_channel<wordSt, wordSt>;
    using inT = req_ack_in<wordSt, wordSt>;
    using hdlT = req_ack_hdl_if<bv, bv>;
    using bfmT = req_ack_src_bfm<wordSt, wordSt, bv, bv>;
    static void setup( hdlT & ) {}
    static void access( hdlT &h ) { h.req = 1; }
    static void drop( hdlT &h ) { h.req = 0; }
    static void take( inT &p ) { wordSt v; p->reqReceive( v ); }
    static void answer( inT &p ) { p->ack( wordSt() ); }
};
struct notifyT {
    using chanT = notify_ack_channel<bool>;
    using inT = notify_ack_in<bool>;
    using hdlT = notify_ack_hdl_if<bool>;
    using bfmT = notify_ack_src_bfm<bool>;
    static void setup( hdlT & ) {}
    static void access( hdlT &h ) { h.notify = 1; }
    static void drop( hdlT &h ) { h.notify = 0; }
    static void take( inT &p ) { p->waitNotify(); }
    static void answer( inT &p ) { p->ack(); }
};
struct apbT {
    using chanT = apb_channel<wordSt, wordSt>;
    using inT = apb_in<wordSt, wordSt>;
    using hdlT = apb_hdl_if<bv, bv>;
    using bfmT = apb_src_bfm<wordSt, wordSt, bv, bv>;
    static void setup( hdlT &h ) { h.psel = 1; }
    static void access( hdlT &h ) { h.penable = 1; }
    static void drop( hdlT &h ) { h.psel = 0; h.penable = 0; }
    static void take( inT &p ) { bool w; wordSt a, d; p->reqReceive( w, a, d ); }
    static void answer( inT &p ) { p->complete( wordSt(), false ); }
};

template <typename T>
SC_MODULE( abandon )
{
    sc_in<bool> clk;
    sc_signal<bool> rst_n;
    typename T::chanT chS;
    rdy_vld_channel<wordSt> chV;
    typename T::inT pS;
    rdy_vld_out<wordSt> pV;
    typename T::hdlT hS;
    rdy_vld_hdl_if<bv> hV;
    typename T::bfmT bS;
    rdy_vld_dst_bfm<wordSt, bv> bV;
    const sc_time t0;
    const bool resets;
    SC_HAS_PROCESS( abandon );
    abandon( sc_module_name n, int t0Ns, bool resets_ ) : sc_module( n ), chS( "chS", "blk" ),
        chV( "chV", "blk", BACKPRESSURE_ALLOWED ), pS( "pS" ), pV( "pV" ), bS( "bS" ), bV( "bV" ),
        t0( t0Ns, SC_NS ), resets( resets_ )
    {
        pS( chS ); bS.if_p( chS ); bS.hdl_if_p( hS ); bS.clk( clk ); bS.rst_n( rst_n );
        pV( chV ); bV.if_p( chV ); bV.hdl_if_p( hV ); bV.clk( clk ); bV.rst_n( rst_n );
        SC_THREAD( resetter ); SC_THREAD( requester ); SC_THREAD( model ); SC_THREAD( victimRdy ); SC_THREAD( writer );
    }
    void at( const sc_time &t ) { wait( t - sc_time_stamp() ); }
    void resetter()
    {
        rst_n = 0;
        wait( 25, SC_NS );
        rst_n = 1;
        if (resets) {
            at( t0 + sc_time( 3, SC_NS ) );
            rst_n = 0;
            at( t0 + sc_time( 17, SC_NS ) );
            rst_n = 1;
        }
    }
    // The setup step is sampled at the T0-20 ns edge, the access step at
    // the T0-10 ns edge. A reset drops the request; otherwise it drops one
    // ns after the edge that transfers the answer.
    void requester()
    {
        at( t0 - sc_time( 24, SC_NS ) );
        T::setup( hS );
        wait( 10, SC_NS );
        T::access( hS );
        at( t0 + sc_time( resets ? 3 : 61, SC_NS ) );
        T::drop( hS );
    }
    void model()
    {
        T::take( pS );
        at( t0 + sc_time( 53, SC_NS ) );
        T::answer( pS );
    }
    void victimRdy()
    {
        hV.rdy = 1;
        at( t0 + sc_time( 54, SC_NS ) );
        hV.rdy = 0;
        wait( 10, SC_NS );
        hV.rdy = 1;
    }
    void writer()
    {
        at( t0 + sc_time( 52, SC_NS ) );
        wordSt v;
        pV->write( v );
    }
};

SC_MODULE( probe )
{
    sc_clock clk;
    abandon<pushT> pushR, pushN;
    abandon<popT> popR, popN;
    abandon<reqT> reqR, reqN;
    abandon<notifyT> notifyR, notifyN;
    abandon<apbT> apbR, apbN;
    SC_HAS_PROCESS( probe );
    probe( sc_module_name n ) : sc_module( n ), clk( "clk", 10, SC_NS ),
        pushR( "pushR", 100, true ), pushN( "pushN", 200, false ), popR( "popR", 300, true ), popN( "popN", 400, false ),
        reqR( "reqR", 500, true ), reqN( "reqN", 600, false ), notifyR( "notifyR", 700, true ),
        notifyN( "notifyN", 800, false ), apbR( "apbR", 900, true ), apbN( "apbN", 1000, false )
    {
        pushR.clk( clk ); pushN.clk( clk ); popR.clk( clk ); popN.clk( clk ); reqR.clk( clk ); reqN.clk( clk );
        notifyR.clk( clk ); notifyN.clk( clk ); apbR.clk( clk ); apbN.clk( clk );
        SC_THREAD( run );
    }
    void run()
    {
        wait( 1100, SC_NS );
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

LOWERED = 'HDL lowered ready after the sample point'
NONE = 'no tracked BFM port drove a pin from then to the edge'
FAILURES = []


def check(condition, message):
    print(f"  {'PASS' if condition else 'FAIL'}: {message}")
    if not condition:
        FAILURES.append(message)


def test_bfm_abandoned_drive():
    scLibdir = os.environ['SYSTEMC_LIBDIR']
    tmpdir = tempfile.mkdtemp(prefix='a2c_bfm_abandoned_drive_')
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
        before = len(FAILURES)
        check(run.returncode == 0 and 'probe done' in output, f"probe runs to completion (status {run.returncode})")
        lines = output.splitlines()
        for i, kind in enumerate(['push', 'pop', 'req', 'notify', 'apb']):
            for mod, t0, resets in [(f'{kind}R', 100 + 200 * i, True), (f'{kind}N', 200 + 200 * i, False)]:
                breaks = [line for line in lines if line.startswith(f'p.{mod}.bV:') and LOWERED in line]
                first = breaks[0] if breaks else ''
                named = f"BFM ports that drove a pin from then to the edge: p.{mod}.bS on p.{mod}.chS"
                check(len(breaks) == 2 and f'at {t0 + 60} ns' in first
                      and f'(p.{mod}.bV on p.{mod}.chV, ready sampled high at {t0 * 1000 + 52500} ps, '
                          f'low at the last sample point {t0 * 1000 + 54999} ps). Ready changed after the offer point.' in first,
                      f"{mod}: rdy lowered after the sample point logs the break at the {t0 + 60} ns edge and its "
                      f"total at the end (got {breaks})")
                if resets:
                    check(first.endswith(NONE),
                          f"{mod}: the {kind} src BFM, which gives no answer for the request the reset abandoned, "
                          f"is not named (got {first[-120:]})")
                else:
                    check(first.endswith(named),
                          f"{mod}: the {kind} src BFM, which drives its answer at {t0 + 53} ns, is named "
                          f"(got {first[-120:]})")
        check(not any('HDL dropped or changed a request' in line for line in lines),
              "no src BFM reports a dropped request")
        if len(FAILURES) > before:
            print(output[-6000:])
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    test_bfm_abandoned_drive()
    if FAILURES:
        print(f"  SOME TESTS FAILED ({len(FAILURES)})")
        sys.exit(1)
    print("  ALL TESTS PASSED!")
