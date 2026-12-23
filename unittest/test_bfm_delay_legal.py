#!/usr/bin/env python3
"""--delay never shows the model a transfer in an order the hardware cannot
produce.

A BFM spends the channel's timed delay only where the protocol has a legal
pin form for it, before the pin handshake. Where it has none, the delay is
dropped and setTimed logs the reason once.

The probe runs each scenario on a 10 ns clock as model/model (mm) and as
RTL/model (rm), under setTimed(22) in fixed and in randFull mode. After each
transfer the far end, model or RTL, raises a status to k+1, and the model
sees the status through a status channel (in rm through status_src_bfm, at
its sample point in the clock that starts at the edge where the RTL drives it). Model/model never shows status k+1 before
transfer k, so RTL/model must not either.
- The RTL drives the transfer into the model: rv (rdy_vld), axis
  (axi4_stream), r (axi_read R, after the model's AR) and b (axi_write B,
  after the model's AW and W). The model's receive holds ready low for the
  delay, so it gets each transfer in the timestep of its handshake edge. On
  rv, axis and r, fixed 22 ns gives two stall edges (valid high, ready low)
  before each beat after the first; randFull gives 0 to 2, not all equal.
- The model requests and the RTL completes: push, pop, notify and req
  (_ack, through the dst BFM), apb (read), apbwrite (write with response),
  apbposted (posted write) and ahb (read, through ahb_dst_bfm). The
  completion takes no delay, so a call that waits for it returns at a sample
  point before the edge that completes it, and setTimed logs the reason
  once: "the RTL completes before this call". A posted write returns before the edge that completes it and
  after the sample point where the BFM took the write before it.
- rvnobp: rv on a backpressure: false lane. The delay is dropped, so the
  handshake edges equal those of the run with no delay, no edge stalls, the
  model reads beat k in the timestep of edge k, and setTimed logs "no
  backpressure" once.
The probe exits nonzero when a check in the library, such as a BFM contract
check, sets the error code.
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
#include "rdy_vld_bfm.h"
#include "status_bfm.h"
#include "push_ack_bfm.h"
#include "pop_ack_bfm.h"
#include "notify_ack_bfm.h"
#include "req_ack_bfm.h"
#include "apb_bfm.h"
#include "ahb_bfm.h"
#include "axi4_stream_bfm.h"
#include "axi_read_bfm.h"
#include "axi_write_bfm.h"
#include <cstdint>
#include <cstdio>
#include <cstdlib>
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
    std::uint64_t _getAddress() const { return w; }
    std::uint64_t _getData() const { return w; }
    void pack( _packedSt& v ) const { v = w; }
    void unpack( const _packedSt& v ) { w = v; }
    sc_bv<W> sc_pack() const { sc_bv<W> p; p = w; return p; }
    void sc_unpack( sc_bv<W> p ) { w = p.to_uint64(); }
    std::string prt( bool = false ) const { return std::format( "0x{:x}", w ); }
    bool operator==( const bitsSt& o ) const { return w == o.w; }
};
using wordSt = bitsSt<32>;
using strbSt = bitsSt<4>;
using bv = sc_bv<32>;
using axisT = axi4StreamInfoSt<wordSt, wordSt, wordSt>;
using axisChan = axi4_stream_channel<wordSt, wordSt, wordSt>;
using axisHdl = axi4_stream_hdl_if<bv, bv, bv, sc_bv<4>, sc_bv<4>>;
using arT = axiReadAddressSt<wordSt>;
using rT = axiReadRespSt<wordSt>;
using rdChan = axi_read_channel<wordSt, wordSt>;
using rdHdl = axi_read_hdl_if<bv, bv>;
using awT = axiWriteAddressSt<wordSt>;
using wT = axiWriteDataSt<wordSt, strbSt>;
using bT = axiWriteRespSt<>;
using wrChan = axi_write_channel<wordSt, wordSt, strbSt>;
using wrHdl = axi_write_hdl_if<bv, bv, sc_bv<4>>;

constexpr int N = 16;
static unsigned long long ps() { return sc_time_stamp().value(); }
static void rec( const char *what, std::uint64_t k ) { std::printf( "%s %llu %llu\\n", what, (unsigned long long)k, ps() ); }

// The model that sees the status: each new value v is the status the
// producer raised after transfer v-1.
struct statusWatch {
    std::uint64_t last = 0;
    void run( status_in<wordSt> &in ) {
        while (true) {
            wordSt v;
            in->read( v );
            if (v.w != last) { last = v.w; rec( "S", v.w - 1 ); }
        }
    }
};

// A scenario: the model end under test and its far end, with the status
// channel the far end raises after each transfer.
struct scenario : sc_module
{
    sc_in<bool> clk, rst_n;
    status_channel<wordSt> s;
    status_in<wordSt> sIn;
    statusWatch watch;
    std::vector<portBase *> timed;
    SC_HAS_PROCESS( scenario );
    scenario( sc_module_name n ) : sc_module( n ), s( "s", "tb" ), sIn( "sIn" )
    {
        sIn( s );
        timed = { &s };
        SC_THREAD( watcher );
    }
    void watcher() { watch.run( sIn ); }
};

// The far end is RTL behind a BFM. It raises the status at the edge of each
// transfer, and status_src_bfm shows it to the model at its sample point in
// the clock that starts there, half the high phase less one step after it.
struct rmBase : scenario
{
    status_hdl_if<bv> shdl;
    status_src_bfm<wordSt, bv> sbfm;
    rmBase( sc_module_name n ) : scenario( n ), sbfm( "sbfm" )
    {
        sbfm.if_p( s ); sbfm.hdl_if_p( shdl ); sbfm.clk( clk ); sbfm.rst_n( rst_n );
    }
    void edge() { wait( clk.posedge_event() ); }
    void raise( std::uint64_t k ) { rec( "H", k ); shdl.data = bv( k + 1 ); }
    // The RTL offers beat k from the first edge out of reset and the next
    // beat from the edge that transfers k. bp false: it ignores rdy, as a
    // backpressure: false producer may.
    void offer( sc_signal<bool> &vld, sc_signal<bool> &rdy, std::function<void( std::uint64_t )> drive, bool bp = true )
    {
        do { edge(); } while (!rst_n);
        std::uint64_t k = 0;
        vld = 1; drive( k );
        while (k < N) {
            edge();
            if (rdy.read() || !bp) {
                raise( k );
                k++;
                drive( k );
                if (k == N) { vld = 0; }
            } else {
                rec( "STALL", k );
            }
        }
    }
};

// The far end is a model, which raises the status after each transfer.
struct mmBase : scenario
{
    status_out<wordSt> sOut;
    mmBase( sc_module_name n ) : scenario( n ), sOut( "sOut" ) { sOut( s ); }
    void raise( std::uint64_t k ) { sOut->write( wordSt{ k + 1 } ); }
};

// RTL or model to model over rdy_vld.
struct rvRm : rmBase
{
    rdy_vld_channel<wordSt> a;
    rdy_vld_in<wordSt> aIn;
    rdy_vld_hdl_if<bv> hdl;
    rdy_vld_src_bfm<wordSt, bv> bfm;
    bool bp;
    SC_HAS_PROCESS( rvRm );
    rvRm( sc_module_name n, bool bp_ ) : rmBase( n ), a( "a", "tb", bp_ ? BACKPRESSURE_ALLOWED : BACKPRESSURE_NONE ),
        aIn( "aIn" ), bfm( "bfm" ), bp( bp_ )
    {
        aIn( a ); bfm.if_p( a ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        timed.push_back( &a );
        SC_THREAD( consumer ); SC_THREAD( rtl );
    }
    void consumer() { for (int k = 0; k < N; k++) { wordSt v; aIn->read( v ); rec( "A", v.w ); } }
    void rtl() { offer( hdl.vld, hdl.rdy, [this]( std::uint64_t k ) { hdl.data = bv( k ); }, bp ); }
};

struct rvMm : mmBase
{
    rdy_vld_channel<wordSt> a;
    rdy_vld_out<wordSt> aOut;
    rdy_vld_in<wordSt> aIn;
    SC_HAS_PROCESS( rvMm );
    rvMm( sc_module_name n ) : mmBase( n ), a( "a", "tb", BACKPRESSURE_ALLOWED ), aOut( "aOut" ), aIn( "aIn" )
    {
        aOut( a ); aIn( a );
        timed.push_back( &a );
        SC_THREAD( producer ); SC_THREAD( consumer );
    }
    void producer()
    {
        wait( 20, SC_NS );
        for (int k = 0; k < N; k++) { aOut->write( wordSt{ std::uint64_t( k ) } ); raise( k ); }
    }
    void consumer() { for (int k = 0; k < N; k++) { wordSt v; aIn->read( v ); rec( "A", v.w ); } }
};

// RTL or model to model over axi4_stream.
static void axisConsume( axi4_stream_in<wordSt, wordSt, wordSt> &in )
{
    for (int k = 0; k < N; k++) { axisT t; in->receiveInfo( t ); rec( "A", t.tdata.w ); }
}

struct axisRm : rmBase
{
    axisChan a;
    axi4_stream_in<wordSt, wordSt, wordSt> aIn;
    axisHdl hdl;
    axi4_stream_src_bfm<wordSt, wordSt, wordSt, bv, bv, bv, sc_bv<4>, sc_bv<4>> bfm;
    SC_HAS_PROCESS( axisRm );
    axisRm( sc_module_name n ) : rmBase( n ), a( "a", "tb", BACKPRESSURE_ALLOWED ), aIn( "aIn" ), bfm( "bfm" )
    {
        aIn( a ); bfm.if_p( a ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        timed.push_back( &a );
        SC_THREAD( consumer ); SC_THREAD( rtl );
    }
    void consumer() { axisConsume( aIn ); }
    void rtl() { offer( hdl.tvalid, hdl.tready, [this]( std::uint64_t k ) { hdl.tdata = bv( k ); }, true ); }
};

struct axisMm : mmBase
{
    axisChan a;
    axi4_stream_out<wordSt, wordSt, wordSt> aOut;
    axi4_stream_in<wordSt, wordSt, wordSt> aIn;
    SC_HAS_PROCESS( axisMm );
    axisMm( sc_module_name n ) : mmBase( n ), a( "a", "tb", BACKPRESSURE_ALLOWED ), aOut( "aOut" ), aIn( "aIn" )
    {
        aOut( a ); aIn( a );
        timed.push_back( &a );
        SC_THREAD( producer ); SC_THREAD( consumer );
    }
    void producer()
    {
        wait( 20, SC_NS );
        for (int k = 0; k < N; k++) { axisT t; t.tdata.w = k; t.tlast = false; aOut->sendInfo( t ); raise( k ); }
    }
    void consumer() { axisConsume( aIn ); }
};

// The model manager reads one INCR burst of N beats over axi_read; the far
// end returns beat k with data k.
static arT makeAr()
{
    arT a;
    a.arid = 1; a.araddr.w = 0x1000; a.arlen = N - 1; a.arsize = 2; a.arburst = AXIBURST_INCR;
    return a;
}

static void rConsume( axi_read_out<wordSt, wordSt> &out )
{
    wait( 20, SC_NS );
    out->sendAddr( makeAr() );
    for (int k = 0; k < N; k++) { rT r; out->receiveDataCycle( r ); rec( "A", r.rdata.w ); }
}

struct rRm : rmBase
{
    rdChan ch;
    axi_read_out<wordSt, wordSt> out;
    rdHdl hdl;
    axi_read_dst_bfm<wordSt, wordSt, bv, bv> bfm;
    SC_HAS_PROCESS( rRm );
    rRm( sc_module_name n ) : rmBase( n ), ch( "ch", "tb" ), out( "out" ), bfm( "bfm" )
    {
        out( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        timed.push_back( &ch );
        SC_THREAD( consumer ); SC_THREAD( rtl );
    }
    void consumer() { rConsume( out ); }
    // Takes the AR on its first edge, then offers the beats from the next.
    void rtl()
    {
        hdl.arready = 1;
        do { edge(); } while (!(rst_n && hdl.arvalid.read()));
        hdl.arready = 0;
        offer( hdl.rvalid, hdl.rready, [this]( std::uint64_t k ) {
            hdl.rid = 1; hdl.rdata = bv( k ); hdl.rresp = 0; hdl.rlast = k == N - 1;
        } );
    }
};

struct rMm : mmBase
{
    rdChan ch;
    axi_read_out<wordSt, wordSt> out;
    axi_read_in<wordSt, wordSt> in;
    SC_HAS_PROCESS( rMm );
    rMm( sc_module_name n ) : mmBase( n ), ch( "ch", "tb" ), out( "out" ), in( "in" )
    {
        out( ch ); in( ch );
        timed.push_back( &ch );
        SC_THREAD( consumer ); SC_THREAD( subordinate );
    }
    void end_of_elaboration() override
    {
        out->setCycleTransaction( PORTTYPE_OUT );
        in->setCycleTransaction( PORTTYPE_IN );
    }
    void consumer() { rConsume( out ); }
    void subordinate()
    {
        arT a;
        in->receiveAddr( a );
        for (int k = 0; k < N; k++) {
            rT r;
            r.rid = 1; r.rdata.w = k; r.rresp = AXIRESP_OKAY; r.rlast = k == N - 1;
            in->sendDataCycle( r );
            raise( k );
        }
    }
};

// The model manager writes N one-beat bursts over axi_write and waits for
// each B; the far end answers burst k with BID k.
static void bConsume( axi_write_out<wordSt, wordSt, strbSt> &out )
{
    wait( 20, SC_NS );
    for (int k = 0; k < N; k++) {
        awT a;
        a.awid = k; a.awaddr.w = k; a.awlen = 0; a.awsize = 2; a.awburst = AXIBURST_INCR;
        wT w;
        w.wid = k; w.wdata.w = k; w.wstrb.w = 0xf; w.wlast = true;
        out->sendAddr( a );
        out->sendData( w );
        bT b;
        out->receiveResp( b );
        rec( "A", std::uint64_t( b.bid ) );
    }
}

struct bRm : rmBase
{
    wrChan ch;
    axi_write_out<wordSt, wordSt, strbSt> out;
    wrHdl hdl;
    axi_write_dst_bfm<wordSt, wordSt, strbSt, bv, bv, sc_bv<4>> bfm;
    SC_HAS_PROCESS( bRm );
    bRm( sc_module_name n ) : rmBase( n ), ch( "ch", "tb" ), out( "out" ), bfm( "bfm" )
    {
        out( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        timed.push_back( &ch );
        SC_THREAD( consumer ); SC_THREAD( rtl );
    }
    void consumer() { bConsume( out ); }
    // Takes every AW and W at once, and raises burst k's B on the edge after
    // both have transferred.
    void rtl()
    {
        hdl.awready = 1; hdl.wready = 1;
        std::uint64_t aw = 0, w = 0, k = 0;
        bool bvalid = false;
        while (k < N) {
            edge();
            if (!rst_n) { continue; }
            if (bvalid && hdl.bready.read()) {
                raise( k );
                k++;
                bvalid = false;
            } else if (bvalid) {
                rec( "STALL", k );
            }
            aw += hdl.awvalid.read();
            w += hdl.wvalid.read();
            if (!bvalid && k < aw && k < w) {
                bvalid = true;
                hdl.bid = k; hdl.bresp = 0;
            }
            hdl.bvalid = bvalid;
        }
    }
};

struct bMm : mmBase
{
    wrChan ch;
    axi_write_out<wordSt, wordSt, strbSt> out;
    axi_write_in<wordSt, wordSt, strbSt> in;
    SC_HAS_PROCESS( bMm );
    bMm( sc_module_name n ) : mmBase( n ), ch( "ch", "tb" ), out( "out" ), in( "in" )
    {
        out( ch ); in( ch );
        timed.push_back( &ch );
        SC_THREAD( consumer ); SC_THREAD( subordinate );
    }
    void consumer() { bConsume( out ); }
    void subordinate()
    {
        for (int k = 0; k < N; k++) {
            awT a;
            wT w;
            in->receiveAddr( a );
            in->receiveData( w );
            bT b;
            b.bid = k; b.bresp = AXIRESP_OKAY;
            in->sendResp( b );
            raise( k );
        }
    }
};

// Model requester to RTL or model acker over push_ack, pop_ack, notify_ack
// and req_ack. pop and req return k with ack k.
struct pushF {
    using ch_t = push_ack_channel<wordSt>;
    using out_t = push_ack_out<wordSt>;
    using in_t = push_ack_in<wordSt>;
    using hdl_t = push_ack_hdl_if<bv>;
    using bfm_t = push_ack_dst_bfm<wordSt, bv>;
    static sc_signal<bool> &request( hdl_t &h ) { return h.push; }
    static void respond( hdl_t &, std::uint64_t ) {}
    static void call( out_t &o, std::uint64_t k ) { o->push( wordSt{ k } ); }
    static void serve( in_t &i, std::uint64_t ) { wordSt v; i->pushReceive( v ); i->ack(); }
};
struct popF {
    using ch_t = pop_ack_channel<wordSt>;
    using out_t = pop_ack_out<wordSt>;
    using in_t = pop_ack_in<wordSt>;
    using hdl_t = pop_ack_hdl_if<bv>;
    using bfm_t = pop_ack_dst_bfm<wordSt, bv>;
    static sc_signal<bool> &request( hdl_t &h ) { return h.pop; }
    static void respond( hdl_t &h, std::uint64_t k ) { h.rdata = bv( k ); }
    static void call( out_t &o, std::uint64_t ) { wordSt d; o->pop( d ); }
    static void serve( in_t &i, std::uint64_t k ) { i->popReceive(); i->ack( wordSt{ k } ); }
};
struct notifyF {
    using ch_t = notify_ack_channel<>;
    using out_t = notify_ack_out<>;
    using in_t = notify_ack_in<>;
    using hdl_t = notify_ack_hdl_if<>;
    using bfm_t = notify_ack_dst_bfm<>;
    static sc_signal<bool> &request( hdl_t &h ) { return h.notify; }
    static void respond( hdl_t &, std::uint64_t ) {}
    static void call( out_t &o, std::uint64_t ) { o->notify(); }
    static void serve( in_t &i, std::uint64_t ) { i->waitNotify(); i->ack(); }
};
struct reqF {
    using ch_t = req_ack_channel<wordSt, wordSt>;
    using out_t = req_ack_out<wordSt, wordSt>;
    using in_t = req_ack_in<wordSt, wordSt>;
    using hdl_t = req_ack_hdl_if<bv, bv>;
    using bfm_t = req_ack_dst_bfm<wordSt, wordSt, bv, bv>;
    static sc_signal<bool> &request( hdl_t &h ) { return h.req; }
    static void respond( hdl_t &h, std::uint64_t k ) { h.rdata = bv( k ); }
    static void call( out_t &o, std::uint64_t k ) { wordSt a; o->req( wordSt{ k }, a ); }
    static void serve( in_t &i, std::uint64_t k ) { wordSt r; i->reqReceive( r ); i->ack( wordSt{ k } ); }
};

// The RTL raises ack on the edge after it first sees the request, and the
// edge with the request and ack high takes request k.
template <class F>
struct ackRm : rmBase
{
    typename F::ch_t p;
    typename F::out_t pOut;
    typename F::hdl_t hdl;
    typename F::bfm_t bfm;
    SC_HAS_PROCESS( ackRm );
    ackRm( sc_module_name n ) : rmBase( n ), p( "p", "tb" ), pOut( "pOut" ), bfm( "bfm" )
    {
        pOut( p ); bfm.if_p( p ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        timed.push_back( &p );
        SC_THREAD( requester ); SC_THREAD( rtl );
    }
    void requester()
    {
        wait( 20, SC_NS );
        for (int k = 0; k < N; k++) { F::call( pOut, k ); rec( "A", k ); }
    }
    void rtl()
    {
        std::uint64_t k = 0;
        while (k < N) {
            edge();
            if (!rst_n) { hdl.ack = 0; continue; }
            if (F::request( hdl ).read() && hdl.ack.read()) {
                raise( k );
                k++;
                hdl.ack = 0;
            } else if (F::request( hdl ).read()) {
                hdl.ack = 1;
                F::respond( hdl, k );
            }
        }
    }
};

template <class F>
struct ackMm : mmBase
{
    typename F::ch_t p;
    typename F::out_t pOut;
    typename F::in_t pIn;
    SC_HAS_PROCESS( ackMm );
    ackMm( sc_module_name n ) : mmBase( n ), p( "p", "tb" ), pOut( "pOut" ), pIn( "pIn" )
    {
        pOut( p ); pIn( p );
        timed.push_back( &p );
        SC_THREAD( requester ); SC_THREAD( acker );
    }
    void requester()
    {
        wait( 20, SC_NS );
        for (int k = 0; k < N; k++) { F::call( pOut, k ); rec( "A", k ); }
    }
    void acker() { for (int k = 0; k < N; k++) { F::serve( pIn, k ); raise( k ); } }
};

// Model requester to RTL or model completer over apb or ahb. op read: a
// read with response; write: a write with response; posted: a posted
// write, whose request() returns once the channel holds it.
template <class OUT>
static void busRequests( OUT &out, const std::string &op )
{
    wait( 20, SC_NS );
    for (int k = 0; k < N; k++) {
        wordSt a{ std::uint64_t( k ) }, d{ std::uint64_t( k ) };
        if (op == "read") {
            out->requestWithResponse( false, a, d );
        } else if (op == "write") {
            out->requestWithResponse( true, a, d );
        } else {
            out->request( true, a, d );
        }
        rec( "A", k );
    }
}

// The RTL holds PREADY high, so each request completes on its first
// access-phase edge.
struct apbRm : rmBase
{
    apb_channel<wordSt, wordSt> ch;
    apb_out<wordSt, wordSt> out;
    apb_hdl_if<bv, bv> hdl;
    apb_dst_bfm<wordSt, wordSt, bv, bv> bfm;
    std::string op;
    SC_HAS_PROCESS( apbRm );
    apbRm( sc_module_name n, std::string op_ ) : rmBase( n ), ch( "ch", "tb" ), out( "out" ), bfm( "bfm" ), op( op_ )
    {
        out( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        timed.push_back( &ch );
        SC_THREAD( requester ); SC_THREAD( rtl );
    }
    void requester() { busRequests( out, op ); }
    void rtl()
    {
        hdl.pready = 1; hdl.pslverr = 0; hdl.prdata = bv( 0x55 );
        std::uint64_t k = 0;
        while (k < N) {
            edge();
            if (rst_n && hdl.psel.read() && hdl.penable.read() && hdl.pready.read()) {
                raise( k );
                k++;
            }
        }
    }
};

// The RTL holds HREADYOUT high, so each data phase ends on the edge after
// its address phase.
struct ahbRm : rmBase
{
    ahb_channel<wordSt, wordSt> ch;
    ahb_out<wordSt, wordSt> out;
    ahb_hdl_if<bv, bv> hdl;
    ahb_dst_bfm<wordSt, wordSt, bv, bv> bfm;
    SC_HAS_PROCESS( ahbRm );
    ahbRm( sc_module_name n ) : rmBase( n ), ch( "ch", "tb" ), out( "out" ), bfm( "bfm" )
    {
        out( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        timed.push_back( &ch );
        SC_THREAD( requester ); SC_THREAD( rtl );
    }
    void requester() { busRequests( out, "read" ); }
    void rtl()
    {
        hdl.hreadyout = 1; hdl.hresp = 0; hdl.hrdata = bv( 0x55 );
        bool data = false;
        std::uint64_t k = 0;
        while (k < N) {
            edge();
            if (!rst_n) { data = false; continue; }
            if (data) {
                raise( k );
                k++;
                data = false;
            }
            if (hdl.hready.read() && hdl.hsel.read() && hdl.htrans.read()[1].to_bool()) { data = true; }
        }
    }
};

template <class CH, class OUT, class IN>
struct busMm : mmBase
{
    CH ch;
    OUT out;
    IN in;
    std::string op;
    SC_HAS_PROCESS( busMm );
    busMm( sc_module_name n, std::string op_ ) : mmBase( n ), ch( "ch", "tb" ), out( "out" ), in( "in" ), op( op_ )
    {
        out( ch ); in( ch );
        timed.push_back( &ch );
        SC_THREAD( requester ); SC_THREAD( completer );
    }
    void requester() { busRequests( out, op ); }
    void completer()
    {
        for (int k = 0; k < N; k++) {
            bool w; wordSt a, d;
            in->reqReceive( w, a, d );
            in->complete( wordSt{ 0x55 } );
            raise( a.w );
        }
    }
};
using apbMm = busMm<apb_channel<wordSt, wordSt>, apb_out<wordSt, wordSt>, apb_in<wordSt, wordSt>>;
using ahbMm = busMm<ahb_channel<wordSt, wordSt>, ahb_out<wordSt, wordSt>, ahb_in<wordSt, wordSt>>;

static scenario *makeScenario( const std::string &name, bool rm )
{
    if (name == "rv") { return rm ? (scenario *)new rvRm( "dut", true ) : new rvMm( "dut" ); }
    if (name == "rvnobp") { return new rvRm( "dut", false ); }
    if (name == "axis") { return rm ? (scenario *)new axisRm( "dut" ) : new axisMm( "dut" ); }
    if (name == "r") { return rm ? (scenario *)new rRm( "dut" ) : new rMm( "dut" ); }
    if (name == "b") { return rm ? (scenario *)new bRm( "dut" ) : new bMm( "dut" ); }
    if (name == "push") { return rm ? (scenario *)new ackRm<pushF>( "dut" ) : new ackMm<pushF>( "dut" ); }
    if (name == "pop") { return rm ? (scenario *)new ackRm<popF>( "dut" ) : new ackMm<popF>( "dut" ); }
    if (name == "notify") { return rm ? (scenario *)new ackRm<notifyF>( "dut" ) : new ackMm<notifyF>( "dut" ); }
    if (name == "req") { return rm ? (scenario *)new ackRm<reqF>( "dut" ) : new ackMm<reqF>( "dut" ); }
    if (name == "ahb") { return rm ? (scenario *)new ahbRm( "dut" ) : new ahbMm( "dut", "read" ); }
    std::string op = name == "apb" ? "read" : name == "apbwrite" ? "write" : "posted";
    return rm ? (scenario *)new apbRm( "dut", op ) : new apbMm( "dut", op );
}

SC_MODULE( probe )
{
    sc_clock clk;
    sc_signal<bool> rst_n;
    scenario *dut;
    int delayNs;
    timedDelayMode mode;
    SC_HAS_PROCESS( probe );
    probe( sc_module_name n, std::string name, std::string side, int delayNs_, timedDelayMode mode_ ) :
        sc_module( n ), clk( "clk", 10, SC_NS ), dut( makeScenario( name, side == "rm" ) ), delayNs( delayNs_ ),
        mode( mode_ )
    {
        dut->clk( clk ); dut->rst_n( rst_n );
        SC_THREAD( run );
    }
    // --delay N --delayMode fixedInit or randFull reaches the channels this way.
    void start_of_simulation() override
    {
        if (delayNs > 0) { for (auto *t : dut->timed) { t->setTimed( delayNs, mode ); } }
    }
    void run()
    {
        rst_n = 0;
        wait( 15, SC_NS );
        rst_n = 1;
        wait( 2, SC_US );
        sc_stop();
    }
};

int sc_main( int argc, char *argv[] )
{
    logging::GetInstance().setDefaultVerbosity( VERBOSITY_MEDIUM );
    probe p( "p", argv[1], argv[2], std::atoi( argv[3] ), std::string( argv[4] ) == "rand" ? TIMED_DELAY_RAND_FULL : TIMED_DELAY_FIXED_INIT );
    sc_start();
    std::printf( "probe done\\n" );
    if (errorCode::getExitCode() > 0) {
        std::printf( "probe error: %s\\n", errorCode::getErrorString().c_str() );
        return 1;
    }
    return 0;
}
"""

N = 16
DELAY = 22
PERIOD = 10000
MODES = ('fixed', 'rand')
FAILURES = []


def check(condition, message):
    print(f"  {'PASS' if condition else 'FAIL'}: {message}")
    if not condition:
        FAILURES.append(message)


def run(binPath, scLibdir, scenario, side, delay, mode):
    try:
        r = subprocess.run([binPath, scenario, side, str(delay), mode], capture_output=True, text=True, timeout=60,
                           env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
    except subprocess.TimeoutExpired:
        return None, ''
    output = r.stdout + r.stderr
    ev = {}
    for m in re.finditer(r'^(A|S|H|STALL) (\d+) (\d+)$', r.stdout, re.M):
        ev.setdefault(m.group(1), []).append((int(m.group(2)), int(m.group(3))))
    tag = f"{scenario} {side} {mode}, delay {delay} ns"
    check(r.returncode == 0 and 'probe done' in output, f"{tag}: probe runs to completion (exit {r.returncode})")
    return ev, output


def times(ev, kind):
    return {k: t for k, t in ev.get(kind, [])}


def checkOrder(ev, tag):
    # Status v follows transfer v and every one before it; the watcher can
    # miss a status that a later one replaced in the same timestep.
    a = times(ev, 'A')
    s = {k: min((t for v, t in ev.get('S', []) if v >= k), default=None) for k in range(N)}
    late = [k for k in range(N) if k not in a or s[k] is None or a[k] > s[k]]
    check(not late, f"{tag}: the model sees each transfer no later than the status raised after it "
                    f"(transfers seen after their status: {[(k, a.get(k), s.get(k)) for k in late]})")


def ignoredOnce(output, channel, reason, tag):
    lines = [l for l in output.splitlines() if l.endswith(f"{channel}:setTimed({DELAY}ns) ignored: {reason}")]
    check(len(lines) == 1, f"{tag}: setTimed logs '{reason}' once on {channel} (got {len(lines)})")


SRC = ('rv', 'axis', 'r', 'b')
STALLED = ('rv', 'axis', 'r')
# The model's call and the channel that drops its delay.
DST = {'push': 'p_ack', 'pop': 'p_ack', 'notify': 'p_ack', 'req': 'p_ack', 'apb': 'ch_data', 'apbwrite': 'ch_data',
       'apbposted': 'ch_data', 'ahb': 'chresp'}
HDL_COMPLETES = 'the RTL completes before this call'


def checkSrc(ev, scenario, mode, tag):
    a, h = times(ev, 'A'), times(ev, 'H')
    check(len(ev.get('A', [])) == N and all(a.get(k) == h.get(k) for k in range(N)),
          f"{tag}: the model gets each transfer in the timestep of its handshake edge "
          f"(off: {[(k, h.get(k), a.get(k)) for k in range(N) if a.get(k) != h.get(k)]})")
    if scenario not in STALLED:
        return
    stalls = [sum(1 for j, _ in ev.get('STALL', []) if j == k) for k in range(1, N)]
    if mode == 'fixed':
        check(stalls == [2] * (N - 1),
              f"{tag}: the 22 ns delay holds ready low for two edges before each beat after "
              f"the first (stall edges per beat {stalls})")
    else:
        check(set(stalls) <= {0, 1, 2} and len(set(stalls)) > 1,
              f"{tag}: each random delay of 0 to 22 ns holds ready low for 0 to 2 edges, and "
              f"they differ (stall edges per beat {stalls})")


def checkDst(ev, output, scenario, tag):
    a, h = times(ev, 'A'), times(ev, 'H')
    returns, edges = [a.get(k) for k in range(N)], [h.get(k) for k in range(N)]
    if scenario == 'apbposted':
        check(all(k in a and k in h and a[k] < h[k] and (k == 0 or a[k] > h[k - 1] - PERIOD) for k in range(N)),
              f"{tag}: each posted write returns before the edge that completes it and after the sample "
              f"point where the BFM took the one before (returns {returns}, edges {edges})")
    else:
        check(all(k in a and k in h and h[k] - PERIOD < a[k] < h[k] for k in range(N)),
              f"{tag}: the model's call returns at a sample point before the edge that completes "
              f"it (returns {returns}, edges {edges})")
    ignoredOnce(output, DST[scenario], HDL_COMPLETES, tag)


def test_bfm_delay_legal():
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix='a2c_bfm_delay_legal_')
    try:
        binPath = buildProbe(tmpdir, PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"probe must build and link: {binPath}")
            return
        for mode in MODES:
            for scenario in SRC + tuple(DST):
                for side in ('mm', 'rm'):
                    ev, output = run(binPath, scLibdir, scenario, side, DELAY, mode)
                    if ev is None:
                        check(False, f"{scenario} {side} {mode}: probe finishes within 60 s")
                        continue
                    tag = f"{scenario} {side} {mode}"
                    checkOrder(ev, tag)
                    if side == 'mm':
                        continue
                    if scenario in SRC:
                        checkSrc(ev, scenario, mode, tag)
                    else:
                        checkDst(ev, output, scenario, tag)
            base, _ = run(binPath, scLibdir, 'rvnobp', 'rm', 0, mode)
            ev, output = run(binPath, scLibdir, 'rvnobp', 'rm', DELAY, mode)
            if base is None or ev is None:
                check(False, f"rvnobp {mode}: probe finishes within 60 s")
                continue
            tag = f"rvnobp rm {mode}"
            check(ev.get('H') == base.get('H') and len(ev.get('H', [])) == N and not ev.get('STALL'),
                  f"{tag}: the handshake edges equal those with no delay and none stalls "
                  f"(delayed {ev.get('H')}, undelayed {base.get('H')}, stalls {ev.get('STALL')})")
            check(ev.get('A') == ev.get('H'),
                  f"{tag}: the model reads every beat, in order, in the timestep of its handshake edge "
                  f"(reads {ev.get('A')}, edges {ev.get('H')})")
            ignoredOnce(output, 'a', 'no backpressure', tag)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)

if __name__ == '__main__':
    test_bfm_delay_legal()
    if FAILURES:
        print(f"\n  SOME TESTS FAILED ({len(FAILURES)})")
        sys.exit(1)
    print("\n  ALL TESTS PASSED!")
    sys.exit(0)
