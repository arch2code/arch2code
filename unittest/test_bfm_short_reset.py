#!/usr/bin/env python3
"""A reset that asserts and releases between two clock edges abandons the
request a src BFM took, so a different request after it is no break.

For each src BFM that keeps a held request (push_ack, pop_ack, req_ack,
notify_ack and apb), the probe drives the hdl_if pins from SystemC threads
that stand in for the RTL, outside UVM. Each module has its own reset and a
window from T0. The HDL requester raises a request that the T0-10 ns edge
samples, and the BFM takes it. The model holds the call until T0+43 ns. A
reset pulse from T0+12 to T0+14 ns, between the T0+10 and T0+20 ns edges,
drops the request; the HDL raises a different one from T0+21 ns, after the
T0+20 ns edge, and drops it one ns after the edge that samples its answer.

Each BFM also runs a second window, from T0+1000 ns, with its answer
already on the pins: the model answers at T0-7 ns, in the high phase, and
the pulse runs from T0-4 to T0-2 ns, before the T0 edge. The HDL raises the
different request from T0+1 ns.

- No BFM logs `HDL dropped or changed a request`, and the exit status stays
  unset.
- In the second window the answer (`ack` or `pready`) and its read data
  (`rdata` or `prdata`, which the model sets to 7) are 0 one ps after reset
  asserts and at the T0 edge.
- The HDL gets no answer for the abandoned request: the model's call for it
  returns, and the BFM takes the second request and answers it.
"""

import os
import re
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
// the step that makes the second request differ from the first, the answer
// the HDL waits for, whether the answer or its read data is on the pins, and
// the model's take and answer.
struct pushT {
    using chanT = push_ack_channel<wordSt>;
    using inT = push_ack_in<wordSt>;
    using hdlT = push_ack_hdl_if<bv>;
    using bfmT = push_ack_src_bfm<wordSt, bv>;
    static void setup( hdlT & ) {}
    static void access( hdlT &h ) { h.push = 1; }
    static void drop( hdlT &h ) { h.push = 0; }
    static void other( hdlT &h ) { h.data = bv( 5 ); }
    static bool answered( hdlT &h ) { return h.ack; }
    static bool driving( hdlT &h ) { return h.ack; }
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
    static void other( hdlT & ) {}
    static bool answered( hdlT &h ) { return h.ack; }
    static bool driving( hdlT &h ) { return h.ack || h.rdata.read() != bv( 0 ); }
    static void take( inT &p ) { p->popReceive(); }
    static void answer( inT &p ) { p->ack( wordSt{ 7 } ); }
};
struct reqT {
    using chanT = req_ack_channel<wordSt, wordSt>;
    using inT = req_ack_in<wordSt, wordSt>;
    using hdlT = req_ack_hdl_if<bv, bv>;
    using bfmT = req_ack_src_bfm<wordSt, wordSt, bv, bv>;
    static void setup( hdlT & ) {}
    static void access( hdlT &h ) { h.req = 1; }
    static void drop( hdlT &h ) { h.req = 0; }
    static void other( hdlT &h ) { h.data = bv( 5 ); }
    static bool answered( hdlT &h ) { return h.ack; }
    static bool driving( hdlT &h ) { return h.ack || h.rdata.read() != bv( 0 ); }
    static void take( inT &p ) { wordSt v; p->reqReceive( v ); }
    static void answer( inT &p ) { p->ack( wordSt{ 7 } ); }
};
struct notifyT {
    using chanT = notify_ack_channel<bool>;
    using inT = notify_ack_in<bool>;
    using hdlT = notify_ack_hdl_if<bool>;
    using bfmT = notify_ack_src_bfm<bool>;
    static void setup( hdlT & ) {}
    static void access( hdlT &h ) { h.notify = 1; }
    static void drop( hdlT &h ) { h.notify = 0; }
    static void other( hdlT & ) {}
    static bool answered( hdlT &h ) { return h.ack; }
    static bool driving( hdlT &h ) { return h.ack; }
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
    static void other( hdlT &h ) { h.paddr = bv( 5 ); }
    static bool answered( hdlT &h ) { return h.pready; }
    static bool driving( hdlT &h ) { return h.pready || h.prdata.read() != bv( 0 ); }
    static void take( inT &p ) { bool w; wordSt a, d; p->reqReceive( w, a, d ); }
    static void answer( inT &p ) { p->complete( wordSt{ 7 }, false ); }
};

template <typename T>
SC_MODULE( shortReset )
{
    sc_in<bool> clk;
    sc_signal<bool> rst_n;
    typename T::chanT ch;
    typename T::inT p;
    typename T::hdlT h;
    typename T::bfmT b;
    const sc_time t0;
    const bool driven;
    int takes = 0, answers = 0;
    bool atReset = false, atEdge = false;
    SC_HAS_PROCESS( shortReset );
    shortReset( sc_module_name n, int t0Ns, bool driven_ )
        : sc_module( n ), ch( "ch", "blk" ), p( "p" ), b( "b" ), t0( t0Ns, SC_NS ), driven( driven_ )
    {
        p( ch ); b.if_p( ch ); b.hdl_if_p( h ); b.clk( clk ); b.rst_n( rst_n );
        SC_THREAD( resetter ); SC_THREAD( requester ); SC_THREAD( model );
        if (driven) { SC_THREAD( watcher ); }
    }
    void at( const sc_time &t ) { wait( t - sc_time_stamp() ); }
    sc_time pulseAt() const { return t0 + sc_time( driven ? -4 : 12, SC_NS ); }
    void resetter()
    {
        rst_n = 0;
        wait( 25, SC_NS );
        rst_n = 1;
        at( pulseAt() );
        rst_n = 0;
        wait( 2, SC_NS );
        rst_n = 1;
    }
    void requester()
    {
        at( t0 - sc_time( 24, SC_NS ) );
        T::setup( h );
        wait( 10, SC_NS );
        T::access( h );
        at( pulseAt() );
        T::drop( h );
        at( t0 + sc_time( driven ? 1 : 21, SC_NS ) );
        T::other( h );
        T::setup( h );
        wait( 10, SC_NS );
        T::access( h );
        do { wait( clk.posedge_event() ); } while (!T::answered( h ));
        answers++;
        wait( 1, SC_NS );
        T::drop( h );
    }
    // Whether the answer, or its read data, is on the pins one ps after reset
    // asserts, and at the edge after the pulse.
    void watcher()
    {
        at( pulseAt() + sc_time( 1, SC_PS ) );
        atReset = T::driving( h );
        at( t0 - sc_time( 1, SC_PS ) );
        wait( clk.posedge_event() );
        atEdge = T::driving( h );
    }
    void model()
    {
        T::take( p );
        takes++;
        at( t0 + sc_time( driven ? -7 : 43, SC_NS ) );
        T::answer( p );
        T::take( p );
        takes++;
        T::answer( p );
    }
    void print()
    {
        std::printf( "rec %s takes=%d answers=%d atReset=%d atEdge=%d\\n", name(), takes, answers, (int)atReset,
                     (int)atEdge );
    }
};

SC_MODULE( probe )
{
    sc_clock clk;
    shortReset<pushT> push, pushDriven;
    shortReset<popT> pop, popDriven;
    shortReset<reqT> req, reqDriven;
    shortReset<notifyT> notify, notifyDriven;
    shortReset<apbT> apb, apbDriven;
    SC_HAS_PROCESS( probe );
    probe( sc_module_name n ) : sc_module( n ), clk( "clk", 10, SC_NS ),
        push( "push", 100, false ), pushDriven( "pushDriven", 1100, true ),
        pop( "pop", 300, false ), popDriven( "popDriven", 1300, true ),
        req( "req", 500, false ), reqDriven( "reqDriven", 1500, true ),
        notify( "notify", 700, false ), notifyDriven( "notifyDriven", 1700, true ),
        apb( "apb", 900, false ), apbDriven( "apbDriven", 1900, true )
    {
        push.clk( clk ); pushDriven.clk( clk );
        pop.clk( clk ); popDriven.clk( clk );
        req.clk( clk ); reqDriven.clk( clk );
        notify.clk( clk ); notifyDriven.clk( clk );
        apb.clk( clk ); apbDriven.clk( clk );
        SC_THREAD( run );
    }
    void run()
    {
        wait( 2100, SC_NS );
        push.print(); pushDriven.print();
        pop.print(); popDriven.print();
        req.print(); reqDriven.print();
        notify.print(); notifyDriven.print();
        apb.print(); apbDriven.print();
        sc_stop();
    }
};

int sc_main( int, char *[] )
{
    logging::GetInstance().setDefaultVerbosity( VERBOSITY_MEDIUM );
    probe p( "p" );
    sc_start();
    std::printf( "errorCode %d %s\\n", errorCode::getExitCode(), errorCode::getErrorString().c_str() );
    std::printf( "probe done\\n" );
    return 0;
}
"""

DROPPED = 'HDL dropped or changed a request'
FAILURES = []


def check(condition, message):
    print(f"  {'PASS' if condition else 'FAIL'}: {message}")
    if not condition:
        FAILURES.append(message)


def test_bfm_short_reset():
    scLibdir = os.environ['SYSTEMC_LIBDIR']
    tmpdir = tempfile.mkdtemp(prefix='a2c_bfm_short_reset_')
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
        dropped = [line for line in output.splitlines() if DROPPED in line]
        check(dropped == [], f"no src BFM reports a dropped request after the short reset (got {dropped})")
        code = re.search(r'^errorCode (-?\d+) (.*)$', output, re.M)
        check(code is not None and code.group(1) == '-1',
              f"the exit status stays unset (got {code.group(0) if code else None})")
        for kind in ['push', 'pop', 'req', 'notify', 'apb']:
            rec = re.search(rf'^rec p\.{kind} takes=(\d+) answers=(\d+) atReset=\d atEdge=\d$', output, re.M)
            check(rec is not None and rec.groups() == ('2', '1'),
                  f"{kind}: the model takes both requests and the HDL gets one answer, for the second "
                  f"(got {rec.group(0) if rec else None})")
            rec = re.search(rf'^rec p\.{kind}Driven takes=(\d+) answers=(\d+) atReset=(\d) atEdge=(\d)$', output, re.M)
            check(rec is not None and rec.groups() == ('2', '1', '0', '0'),
                  f"{kind}Driven: the answer on the pins falls as reset asserts and no edge after the pulse sees it; "
                  f"the model takes both requests and the HDL gets one answer, for the second "
                  f"(got {rec.group(0) if rec else None})")
        if len(FAILURES) > before:
            print(output[-6000:])
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    test_bfm_short_reset()
    if FAILURES:
        print(f"  SOME TESTS FAILED ({len(FAILURES)})")
        sys.exit(1)
    print("  ALL TESTS PASSED!")
