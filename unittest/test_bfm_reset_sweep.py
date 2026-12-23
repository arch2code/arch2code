#!/usr/bin/env python3
"""A reset sweep for the BFMs a reset can cut between edges: the src and dst
BFMs of push_ack, pop_ack, req_ack, notify_ack and apb, and
rdy_vld_src_bfm (SIMULATOR_INTEGRATION.md section 9.11). It is the lighter
form of test_ahb_reset_sweep.py.

The swept reset asserts at every 1 ns from 50 to 80 ns and one delta after
each rising edge there, 1 ns and 5 ns wide. The probe's comments give each
side's timing: a first transfer from 45 ns, answered inside the window, and
a second from 115 ns. At every point:

- src BFMs: the answer and its read data are 0 from two time-resolution
  steps after the reset asserts until it releases; no edge out of reset has
  the answer up while the HDL has no request up; the HDL's first request is
  answered exactly when the edge that answers it with no reset comes before
  the reset; the model takes no request the BFM sampled from the reset's
  assertion until the second request; the second request is answered once, with the read data of
  the model's last take.
- dst BFMs: the request and its data are 0 from two steps after the reset
  asserts until it releases; the HDL completes each model call once and in
  order, a call the reset cut off after the reset; each call returns the
  HDL's answer.
- rdy_vld_src_bfm: the model reads exactly the beats the HDL handed over at
  edges out of reset, in order, the second one included.
- No BFM logs anything, and the exit status stays unset.

Every point also runs with the channel under setTimed(10) at a fixed delay,
judged against the run with the same delay and no swept reset. The delay
moves the model's calls into the window: behind a src BFM the model's answer
waits out the delay and rdy_vld_src_bfm's read holds ready low for it, and
behind a dst BFM the model's call waits it out before the request reaches the
pins. So the reset also lands while a delayed call is pending. The BFM's
own call into the channel waits out the delay too, so a take comes the delay
after the offer point that sampled the request, and a request the BFM took
before the reset reaches the model after it, as an abandoned request does
(SIMULATOR_INTEGRATION.md section 9.11).
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile

from test_watchdog_no_terminator import buildProbe

PROBE_SRC = r"""
#include "systemc.h"
#include "logging.h"
#include "q_assert.h"
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <format>
#include <memory>
#include <string>
#include <vector>

struct wordSt {
    std::uint64_t w = 0;
    static constexpr std::uint16_t _bitWidth = 64;
    static constexpr std::uint16_t _byteWidth = 8;
    typedef std::uint64_t _packedSt;
    static const char* getValueType() { return ""; }
    std::uint64_t getStructValue() const { return w; }
    std::uint64_t _getAddress() const { return w; }
    std::uint64_t _getData() const { return w; }
    void pack( _packedSt& v ) const { v = w; }
    void unpack( const _packedSt& v ) { w = v; }
    sc_bv<64> sc_pack() const { sc_bv<64> p; p = w; return p; }
    void sc_unpack( sc_bv<64> p ) { w = p.to_uint64(); }
    std::string prt( bool = false ) const { return std::format( "0x{:x}", w ); }
    bool operator==( const wordSt& o ) const { return w == o.w; }
};
using bv = sc_bv<64>;
sc_bv<64> bvOf( std::uint64_t v ) { sc_bv<64> b; b = v; return b; }
std::uint64_t resp( std::uint64_t v ) { return v + 1000; }
// The fixed setTimed delay on the probe's channel, 0 for none.
int delayNs = 0;

// Per family: the model's take and answer behind a src BFM (the HDL's
// request k carries k where the family has request data), the model's call
// behind a dst BFM, the request and answer pins, and the data on them.
// ans() is the read data the HDL gets for a take, 0 where there is none.
#if defined(APB)
#include "apb_bfm.h"
using chanT = apb_channel<wordSt, wordSt>;
using inT = apb_in<wordSt, wordSt>;
using outT = apb_out<wordSt, wordSt>;
using hdlT = apb_hdl_if<bv, bv>;
using srcBfmT = apb_src_bfm<wordSt, wordSt, bv, bv>;
using dstBfmT = apb_dst_bfm<wordSt, wordSt, bv, bv>;
std::uint64_t take( inT &in, std::size_t ) { bool w; wordSt a, d; in->reqReceive( w, a, d ); return a.w; }
std::uint64_t ans( std::uint64_t v ) { return resp( v ); }
void answer( inT &in, std::uint64_t v ) { in->complete( wordSt{ ans( v ) }, false ); }
std::uint64_t send( outT &out, int k ) { wordSt a, d; a.w = k; out->request( false, a, d ); return d.w; }
bool reqOf( hdlT &h ) { return h.psel; }
std::uint64_t reqDataOf( hdlT &h ) { return h.paddr.read().to_uint64() | h.penable.read(); }
bool answerOf( hdlT &h ) { return h.pready; }
std::uint64_t rdataOf( hdlT &h ) { return h.prdata.read().to_uint64() | h.pslverr.read(); }
#elif defined(NOTIFY)
#include "notify_ack_bfm.h"
using chanT = notify_ack_channel<bool>;
using inT = notify_ack_in<bool>;
using outT = notify_ack_out<bool>;
using hdlT = notify_ack_hdl_if<bool>;
using srcBfmT = notify_ack_src_bfm<bool>;
using dstBfmT = notify_ack_dst_bfm<bool>;
std::uint64_t take( inT &in, std::size_t ) { in->waitNotify(); return 0; }
std::uint64_t ans( std::uint64_t ) { return 0; }
void answer( inT &in, std::uint64_t ) { in->ack(); }
std::uint64_t send( outT &out, int ) { out->notify(); return 0; }
bool reqOf( hdlT &h ) { return h.notify; }
std::uint64_t reqDataOf( hdlT & ) { return 0; }
bool answerOf( hdlT &h ) { return h.ack; }
std::uint64_t rdataOf( hdlT & ) { return 0; }
#elif defined(POP)
#include "pop_ack_bfm.h"
using chanT = pop_ack_channel<wordSt>;
using inT = pop_ack_in<wordSt>;
using outT = pop_ack_out<wordSt>;
using hdlT = pop_ack_hdl_if<bv>;
using srcBfmT = pop_ack_src_bfm<wordSt, bv>;
using dstBfmT = pop_ack_dst_bfm<wordSt, bv>;
std::uint64_t take( inT &in, std::size_t k ) { in->popReceive(); return k + 1; }
std::uint64_t ans( std::uint64_t v ) { return resp( v ); }
void answer( inT &in, std::uint64_t v ) { in->ack( wordSt{ ans( v ) } ); }
std::uint64_t send( outT &out, int ) { wordSt r; out->pop( r ); return r.w; }
bool reqOf( hdlT &h ) { return h.pop; }
std::uint64_t reqDataOf( hdlT & ) { return 0; }
bool answerOf( hdlT &h ) { return h.ack; }
std::uint64_t rdataOf( hdlT &h ) { return h.rdata.read().to_uint64(); }
#elif defined(REQ)
#include "req_ack_bfm.h"
using chanT = req_ack_channel<wordSt, wordSt>;
using inT = req_ack_in<wordSt, wordSt>;
using outT = req_ack_out<wordSt, wordSt>;
using hdlT = req_ack_hdl_if<bv, bv>;
using srcBfmT = req_ack_src_bfm<wordSt, wordSt, bv, bv>;
using dstBfmT = req_ack_dst_bfm<wordSt, wordSt, bv, bv>;
std::uint64_t take( inT &in, std::size_t ) { wordSt v; in->reqReceive( v ); return v.w; }
std::uint64_t ans( std::uint64_t v ) { return resp( v ); }
void answer( inT &in, std::uint64_t v ) { in->ack( wordSt{ ans( v ) } ); }
std::uint64_t send( outT &out, int k ) { wordSt q, r; q.w = k; out->req( q, r ); return r.w; }
bool reqOf( hdlT &h ) { return h.req; }
// data keeps its value while req is low (req_ack_spec.md), so only req is
// checked in reset.
std::uint64_t reqDataOf( hdlT & ) { return 0; }
bool answerOf( hdlT &h ) { return h.ack; }
std::uint64_t rdataOf( hdlT &h ) { return h.rdata.read().to_uint64(); }
#elif defined(PUSH)
#include "push_ack_bfm.h"
using chanT = push_ack_channel<wordSt>;
using inT = push_ack_in<wordSt>;
using outT = push_ack_out<wordSt>;
using hdlT = push_ack_hdl_if<bv>;
using srcBfmT = push_ack_src_bfm<wordSt, bv>;
using dstBfmT = push_ack_dst_bfm<wordSt, bv>;
std::uint64_t take( inT &in, std::size_t ) { wordSt v; in->pushReceive( v ); return v.w; }
std::uint64_t ans( std::uint64_t ) { return 0; }
void answer( inT &in, std::uint64_t ) { in->ack(); }
std::uint64_t send( outT &out, int k ) { wordSt v; v.w = k; out->push( v ); return 0; }
bool reqOf( hdlT &h ) { return h.push; }
std::uint64_t reqDataOf( hdlT &h ) { return h.data.read().to_uint64(); }
bool answerOf( hdlT &h ) { return h.ack; }
std::uint64_t rdataOf( hdlT & ) { return 0; }
#else
#include "rdy_vld_bfm.h"
#endif

// The swept reset asserts at tAssert ns, that many further deltas into the
// timestep, for width ns; with tAssert 0 there is none. A boot reset ends at
// 25 ns. assertAt holds the time of the swept assertion, for the pin checks.
SC_MODULE( sweepBase )
{
    sc_clock clk;
    sc_signal<bool> rst_n;
    const double tAssert, width;
    const int deltas;
    sc_time assertAt = sc_max_time();
    sc_event pinCheck;
    std::string bad;
    SC_HAS_PROCESS( sweepBase );
    sweepBase( sc_module_name n, double t, int d, double w )
        : sc_module( n ), clk( "clk", 10, SC_NS ), tAssert( t ), width( w ), deltas( d )
    {
        SC_THREAD( resetter );
    }
    void at( double ns ) { if (sc_time( ns, SC_NS ) > sc_time_stamp()) { wait( sc_time( ns, SC_NS ) - sc_time_stamp() ); } }
    bool pinsDue() const { return !rst_n && sc_time_stamp() >= assertAt + 2 * sc_get_time_resolution(); }
    void resetter()
    {
        rst_n = 0;
        at( 25 );
        rst_n = 1;
        if (tAssert <= 0) { return; }
        at( tAssert );
        for (int i = 0; i < deltas; i++) { wait( SC_ZERO_TIME ); }
        rst_n = 0;
        assertAt = sc_time_stamp();
        pinCheck.notify( 2 * sc_get_time_resolution() );
        wait( sc_time( width, SC_NS ) );
        rst_n = 1;
    }
};

std::uint64_t nowPs() { return sc_time_stamp().value(); }
std::string join( const std::vector<std::uint64_t> &v )
{
    std::string s;
    for (auto x : v) { s += std::format( "{},", x ); }
    return s;
}

#if defined(RDYVLD)
// An HDL producer behind rdy_vld_src_bfm raises beat 1 at 45 ns and beat 2 at
// 115 ns, and holds each until the edge that takes it. In reset it drops vld
// and the beat, as a cleared RTL queue does. A reset that asserts in the
// timestep of an edge finds vld still high there, and vld and rdy high at an
// edge in reset transfer the beat (rdy_vld_spec.md: a beat the HDL transfers
// in reset is still delivered). The model reader waits until 63.5 ns, then
// reads every beat.
SC_MODULE( probe )
{
    sweepBase base;
    rdy_vld_channel<wordSt> ch;
    rdy_vld_in<wordSt> in;
    rdy_vld_hdl_if<bv> hdl;
    rdy_vld_src_bfm<wordSt, bv> bfm;
    std::vector<std::uint64_t> recv, recvAt, handshakes;
    SC_HAS_PROCESS( probe );
    probe( sc_module_name n, const std::string &, double t, int d, double w )
        : sc_module( n ), base( "base", t, d, w ), ch( "ch", "tb", BACKPRESSURE_ALLOWED ), in( "in" ), bfm( "bfm" )
    {
        in( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( base.clk ); bfm.rst_n( base.rst_n );
        ch.setTimed( delayNs, TIMED_DELAY_FIXED_INIT );
        SC_THREAD( model ); SC_THREAD( producer );
    }
    void model()
    {
        base.at( 63.5 );
        while (true) { wordSt v; in->read( v ); recv.push_back( v.w ); recvAt.push_back( nowPs() ); }
    }
    void producer()
    {
        hdl.vld = 0;
        hdl.data = bvOf( 0 );
        for (int k : { 1, 2 }) {
            base.at( k == 1 ? 45 : 115 );
            hdl.vld = 1;
            hdl.data = bvOf( k );
            while (true) {
                wait( base.clk.posedge_event() | base.rst_n.negedge_event() );
                if (base.clk.posedge() && hdl.rdy) { handshakes.push_back( k ); break; }
                if (!base.rst_n) { break; }
            }
            hdl.vld = 0;
            hdl.data = bvOf( 0 );
        }
    }
    void print()
    {
        std::printf( "rec recv=%s recvAt=%s hs=%s bad=%s\n", join( recv ).c_str(), join( recvAt ).c_str(), join( handshakes ).c_str(), base.bad.c_str() );
    }
};
#else
// Behind a src BFM the HDL requester raises request 1 at 45 ns and request 2
// at 115 ns and holds each until the edge that answers it; a reset drops it.
// On APB each starts with a setup phase. The model takes each request and
// answers the first at 63.5 ns, the rest at once. Behind a dst BFM the model
// makes call 1 at 45 ns and call 2 at 115 ns. The HDL completer answers
// registered, from the 60 ns edge on; in reset its answer is low and nothing
// transfers.
SC_MODULE( probe )
{
    sweepBase base;
    const bool src;
    chanT ch;
    std::unique_ptr<inT> inP;
    std::unique_ptr<outT> outP;
    hdlT hdl;
    std::unique_ptr<srcBfmT> sbfm;
    std::unique_ptr<dstBfmT> dbfm;
    std::vector<std::uint64_t> takeAt, takes, answers, rdatas, answerAt, returns, handshakes;
    bool requesting = false;
    SC_HAS_PROCESS( probe );
    probe( sc_module_name n, const std::string &role, double t, int d, double w )
        : sc_module( n ), base( "base", t, d, w ), src( role == "src" ), ch( "ch", "tb" )
    {
        if (src) {
            inP = std::make_unique<inT>( "in" );
            sbfm = std::make_unique<srcBfmT>( "bfm" );
            ( *inP )( ch ); sbfm->if_p( ch ); sbfm->hdl_if_p( hdl ); sbfm->clk( base.clk ); sbfm->rst_n( base.rst_n );
            SC_THREAD( srcModel ); SC_THREAD( requester );
            SC_METHOD( srcInReset ); sensitive << answerSig() << base.pinCheck; dont_initialize();
            SC_METHOD( srcAtEdge ); sensitive << base.clk.posedge_event(); dont_initialize();
        } else {
            outP = std::make_unique<outT>( "out" );
            dbfm = std::make_unique<dstBfmT>( "bfm" );
            ( *outP )( ch ); dbfm->if_p( ch ); dbfm->hdl_if_p( hdl ); dbfm->clk( base.clk ); dbfm->rst_n( base.rst_n );
            SC_THREAD( dstModel ); SC_THREAD( completer );
            SC_METHOD( dstInReset ); sensitive << reqSig() << base.pinCheck; dont_initialize();
        }
        ch.setTimed( delayNs, TIMED_DELAY_FIXED_INIT );
    }
#if defined(APB)
    sc_signal<bool> &answerSig() { return hdl.pready; }
    sc_signal<bool> &reqSig() { return hdl.psel; }
#elif defined(NOTIFY)
    sc_signal<bool> &answerSig() { return hdl.ack; }
    sc_signal<bool> &reqSig() { return hdl.notify; }
#elif defined(POP)
    sc_signal<bool> &answerSig() { return hdl.ack; }
    sc_signal<bool> &reqSig() { return hdl.pop; }
#elif defined(REQ)
    sc_signal<bool> &answerSig() { return hdl.ack; }
    sc_signal<bool> &reqSig() { return hdl.req; }
#else
    sc_signal<bool> &answerSig() { return hdl.ack; }
    sc_signal<bool> &reqSig() { return hdl.push; }
#endif
    // From two steps after the swept reset asserts until it releases, the
    // src BFM's answer and read data are 0, and the dst BFM's request and its
    // data.
    void srcInReset()
    {
        if (base.pinsDue() && (answerOf( hdl ) || rdataOf( hdl ) != 0)) {
            base.bad += std::format( "reset@{}:{}/{},", nowPs(), (int)answerOf( hdl ), rdataOf( hdl ) );
        }
    }
    void dstInReset()
    {
        if (base.pinsDue() && (reqOf( hdl ) || reqDataOf( hdl ) != 0)) {
            base.bad += std::format( "reset@{}:{}/{},", nowPs(), (int)reqOf( hdl ), reqDataOf( hdl ) );
        }
    }
    // No edge out of reset has the src BFM's answer up while the HDL has no
    // request up.
    void srcAtEdge()
    {
        if (base.rst_n && !requesting && answerOf( hdl )) {
            base.bad += std::format( "edge@{}:{}/{},", nowPs(), (int)answerOf( hdl ), rdataOf( hdl ) );
        }
    }
    void srcModel()
    {
        while (true) {
            const std::uint64_t v = take( *inP, takes.size() );
            takeAt.push_back( nowPs() );
            takes.push_back( v );
            answers.push_back( ans( v ) );
            if (takes.size() == 1) { base.at( 63.5 ); }
            answer( *inP, v );
        }
    }
    void drop()
    {
        requesting = false;
#if defined(APB)
        hdl.psel = 0; hdl.penable = 0; hdl.paddr = bvOf( 0 ); hdl.pwrite = 0;
#elif defined(NOTIFY)
        hdl.notify = 0;
#elif defined(POP)
        hdl.pop = 0;
#elif defined(REQ)
        hdl.req = 0; hdl.data = bvOf( 0 );
#else
        hdl.push = 0; hdl.data = bvOf( 0 );
#endif
    }
    void raise( int k )
    {
        requesting = true;
#if defined(APB)
        hdl.psel = 1; hdl.paddr = bvOf( k ); hdl.pwrite = 0;
#elif defined(NOTIFY)
        hdl.notify = 1;
#elif defined(POP)
        hdl.pop = 1;
#elif defined(REQ)
        hdl.req = 1; hdl.data = bvOf( k );
#else
        hdl.push = 1; hdl.data = bvOf( k );
#endif
    }
    void requester()
    {
        drop();
        for (int k : { 1, 2 }) {
            base.at( k == 1 ? 45 : 115 );
            raise( k );
            bool access = false;
            while (true) {
                wait( base.clk.posedge_event() | base.rst_n.negedge_event() );
                if (!base.rst_n) { break; }
                if (!base.clk.posedge()) { continue; }
#if defined(APB)
                if (!access) { hdl.penable = 1; access = true; continue; }
#endif
                if (answerOf( hdl )) {
                    rdatas.push_back( k * 100000 + rdataOf( hdl ) );
                    answerAt.push_back( nowPs() );
                    break;
                }
            }
            (void)access;
            drop();
        }
    }
    void dstModel()
    {
        base.at( 45 );
        returns.push_back( send( *outP, 1 ) );
        base.at( 115 );
        returns.push_back( send( *outP, 2 ) );
    }
#if defined(APB)
    void setAnswer( bool on ) { hdl.pready = on; hdl.prdata = bvOf( on ? resp( hdl.paddr.read().to_uint64() ) : 0 ); }
    bool transferring() { return hdl.psel && hdl.penable; }
    std::uint64_t value() { return hdl.paddr.read().to_uint64(); }
#elif defined(NOTIFY)
    void setAnswer( bool on ) { hdl.ack = on; }
    bool transferring() { return hdl.notify; }
    std::uint64_t value() { return handshakes.size() + 1; }
#elif defined(POP)
    void setAnswer( bool on ) { hdl.ack = on; hdl.rdata = bvOf( on ? resp( handshakes.size() + 1 ) : 0 ); }
    bool transferring() { return hdl.pop; }
    std::uint64_t value() { return handshakes.size() + 1; }
#elif defined(REQ)
    void setAnswer( bool on ) { hdl.ack = on; hdl.rdata = bvOf( on ? resp( hdl.data.read().to_uint64() ) : 0 ); }
    bool transferring() { return hdl.req; }
    std::uint64_t value() { return hdl.data.read().to_uint64(); }
#else
    void setAnswer( bool on ) { hdl.ack = on; }
    bool transferring() { return hdl.push; }
    std::uint64_t value() { return hdl.data.read().to_uint64(); }
#endif
    void completer()
    {
        setAnswer( false );
        while (true) {
            wait( base.clk.posedge_event() );
            if (!base.rst_n) { setAnswer( false ); continue; }
            if (transferring() && answerOf( hdl )) {
                handshakes.push_back( value() );
                setAnswer( false );
                continue;
            }
            setAnswer( transferring() && sc_time_stamp() >= sc_time( 60, SC_NS ) );
        }
    }
    void print()
    {
        std::printf( "rec takeAt=%s takes=%s answers=%s rdatas=%s answerAt=%s returns=%s hs=%s bad=%s\n", join( takeAt ).c_str(),
                     join( takes ).c_str(), join( answers ).c_str(), join( rdatas ).c_str(), join( answerAt ).c_str(),
                     join( returns ).c_str(),
                     join( handshakes ).c_str(), base.bad.c_str() );
    }
};
#endif

SC_MODULE( top )
{
    probe p;
    SC_HAS_PROCESS( top );
    top( sc_module_name n, const std::string &role, double t, int d, double w ) : sc_module( n ), p( "p", role, t, d, w )
    {
        SC_THREAD( run );
    }
    void run()
    {
        wait( 300, SC_NS );
        p.print();
        sc_stop();
    }
};

int sc_main( int argc, char *argv[] )
{
    logging::GetInstance().setDefaultVerbosity( VERBOSITY_MEDIUM );
    if (argc < 6) { return 2; }
    delayNs = std::atoi( argv[5] );
    top t( "t", argv[1], std::atof( argv[2] ), std::atoi( argv[3] ), std::atof( argv[4] ) );
    sc_start();
    std::printf( "errorCode %d %s\n", errorCode::getExitCode(), errorCode::getErrorString().c_str() );
    std::printf( "probe done\n" );
    return 0;
}
"""

FAMILIES = {'push': 'PUSH', 'pop': 'POP', 'req': 'REQ', 'notify': 'NOTIFY', 'apb': 'APB', 'rdyvld': 'RDYVLD'}
EDGES = [50, 60, 70, 80]
POINTS = [(t, 0) for t in range(50, 81)] + [(t, 1) for t in EDGES]
WIDTHS = [1, 5]
DELAYS = [0, 10]
FAILURES = []


def ints(s):
    return [int(v) for v in s.split(',') if v]


def run(binPath, role, t, d, w, delay):
    try:
        out = subprocess.run([binPath, role, str(t), str(d), str(w), str(delay)], capture_output=True, text=True, timeout=60,
                             env=dict(os.environ, LD_LIBRARY_PATH=os.environ.get('SYSTEMC_LIBDIR', '')))
    except subprocess.TimeoutExpired:
        return None, ["does not finish within 60 s"]
    output = out.stdout + out.stderr
    why = []
    if out.returncode != 0 or 'probe done' not in output:
        why.append(f"status {out.returncode}: {output.strip().splitlines()[-3:] if output.strip() else ''}")
    bfm = [line for line in output.splitlines() if line.startswith('t.p.bfm')]
    if bfm:
        why.append(f"BFM logs {bfm}")
    code = re.search(r'^errorCode (-?\d+) (.*)$', output, re.M)
    if code is None or code.group(1) != '-1':
        why.append(f"exit status {code.group(0) if code else None}")
    rec = re.search(r'^rec (.*)$', output, re.M)
    if rec is None:
        return None, why + ["no record"]
    fields = dict(kv.split('=', 1) for kv in rec.group(1).split(' '))
    if fields.get('bad'):
        why.append(f"pins {fields['bad']}")
    return fields, why


def judge(family, role, t, d, delay, rec, base):
    why = []
    if family == 'rdyvld':
        recv, hs = ints(rec['recv']), ints(rec['hs'])
        if recv != hs or 2 not in hs:
            why.append(f"model read {recv}, HDL handed over {hs}")
        return why
    if role == 'dst':
        hs, returns = ints(rec['hs']), ints(rec['returns'])
        if hs != [1, 2]:
            why.append(f"HDL completed {hs}, want [1, 2]")
        want = [1001, 1002] if family in ('pop', 'req', 'apb') else [0, 0]
        if returns != want:
            why.append(f"calls returned {returns}, want {want}")
        return why
    takeAt, answers = ints(rec['takeAt']), ints(rec['answers'])
    rdatas = ints(rec['rdatas'])
    e1 = ints(base['answerAt'])[0]
    tPs = t * 1000
    r1 = [r for r in rdatas if r // 100000 == 1]
    r2 = [r % 100000 for r in rdatas if r // 100000 == 2]
    r1Want = tPs > e1 or (tPs == e1 and d > 0)
    if bool(r1) != r1Want or len(r1) > 1:
        why.append(f"request 1 answered {len(r1)} times, want {int(r1Want)} (answer edge {e1} ps with no reset)")
    if len(r2) != 1 or not answers or r2[0] != answers[-1]:
        why.append(f"request 2 answers {r2}, want one with {answers[-1] if answers else None}")
    sampled = [a - delay * 1000 for a in takeAt]
    late = [a for a in sampled if a < 115000 and (a > tPs or (a == tPs and d == 0))]
    if late:
        why.append(f"model took a request the BFM sampled at {late} ps, after the reset asserted")
    return why


def test_bfm_reset_sweep():
    tmpdir = tempfile.mkdtemp(prefix='a2c_bfm_reset_sweep_')
    failing = []
    total = 0
    try:
        for family, macro in FAMILIES.items():
            famDir = os.path.join(tmpdir, family)
            os.makedirs(famDir)
            binPath = buildProbe(famDir, f'#define {macro} 1\n' + PROBE_SRC)
            if not os.path.isfile(binPath):
                failing.append(f"{family}: probe must build and link: {binPath}")
                continue
            for role, delay in [(r, dl) for r in (['src'] if family == 'rdyvld' else ['src', 'dst']) for dl in DELAYS]:
                base, why = run(binPath, role, 0, 0, 0, delay)
                if why or base is None:
                    failing.append(f"{family} {role} delay={delay}ns with no swept reset: {'; '.join(why)}")
                    continue
                for t, d in POINTS:
                    for w in WIDTHS:
                        total += 1
                        rec, why = run(binPath, role, t, d, w, delay)
                        if rec is not None:
                            why += judge(family, role, t, d, delay, rec, base)
                        if why:
                            failing.append(f"{family} {role} delay={delay}ns t={t}ns d={d} w={w}ns: {'; '.join(why)}")
        for f in failing:
            print(f"  FAIL: {f}")
        print(f"  {total - len(failing)} of {total} sweep points pass")
        if failing:
            FAILURES.append(f"{len(failing)} failing sweep points")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    test_bfm_reset_sweep()
    if FAILURES:
        print(f"  SOME TESTS FAILED ({len(FAILURES)})")
        sys.exit(1)
    print("  ALL TESTS PASSED!")
