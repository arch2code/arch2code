#!/usr/bin/env python3
"""A dst BFM changes its pins only while the clock is high, and a ready the
HDL lowers after the sample point fails the run.

A dst BFM completes the model's call at a sample point, so the HDL must
keep ready high to the next rising edge. On BFM ports an HDL ready, ack or
read data must not depend combinationally on a pin another BFM drives: a
BFM that drives at that sample point changes it after the first BFM read it.
The probe drives the hdl_if signals from SystemC methods and threads
standing in for the RTL, outside UVM, and expects:

- an arbiter whose req_ack ack on port A falls when push_ack port B's push
  rises, with B's push raised at A's sample point, fails the run once with
  `HDL lowered ready after the sample point`, naming A's BFM and channel
  and B's as the BFM port that drove a pin from then to the edge, and not
  the BFM on port C, which drove its pins earlier. The ack is low at the
  last sample point, so the message says it changed after the offer point;
- a rdy_vld dst BFM whose rdy falls when another rdy_vld dst BFM raises vld
  at the last sample point names that other BFM, though the other drives
  its next beat one step after the rising edge where the break is found,
  with either BFM constructed first. Its rdy is still high at the last
  sample point, so the message has no late-ready text;
- a rdy_vld dst BFM on a multicycle channel and an axi_write dst BFM
  carrying W bursts, behind model writers that send each burst in the
  clock's low phase, raise vld and wvalid only in the high phase, where a
  UVM monitor sampling at the falling edge sees them, and deliver every
  beat;
- with a model writer that sends in the high phase, the same BFMs put the
  burst's first beat on the pins at once, so the fix costs no clock;
- a memory_dst_bfm puts a read the model makes in the low phase on the
  pins one step after the next rising edge, one made in the high phase at
  once, and one made in a rising edge's timestep, after the clock rose, one
  step after that edge, so an HDL edge process in that timestep cannot see
  it. The BFM finds that timestep in the delta where the clock rose and in
  later deltas, so the probe makes one read in each. bfmInRise() alone
  finds the edge through posedge() in the delta where the clock rose,
  before lastRise records it, and through lastRise two deltas later;
- a push_ack dst BFM that raises push at the offer point, because a src
  BFM handed the model its input there, against a destination whose ack
  follows push combinationally, as a UVM same-clock responder's does, reads
  the settled ack at its sample point one step later and takes each push at
  the next rising edge: every value once, in order, one per clock, and no
  break;
- an axi_write dst BFM whose HDL awready falls while wvalid is high, with
  the model sending W at once when its AW returns at the offer point, fails
  the run once on the AW channel, naming the AW read's own time and not the
  later W read's, and naming the BFM itself, whose W channel drove then;
- req_ack, pop_ack, memory and apb dst BFMs whose HDL read data follows
  push_ack port P's push, with P's push raised at their sample point, hand
  the model the read data from before P's push and each fail the run once
  with `HDL changed read data after the sample point` (on apb,
  `HDL changed read data or PSLVERR after the sample point`; on memory,
  which reads at the offer point, `HDL changed read data after the offer
  point`), naming its own BFM and channel, the time it read and P as the
  BFM port that drove a pin from then to the edge;
- a rdy_vld dst BFM whose rdy falls when an apb src BFM drives `pready`
  for a model answer given after its sample point fails the run once and
  names the apb src BFM's port.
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
#include "req_ack_bfm.h"
#include "rdy_vld_bfm.h"
#include "axi_write_bfm.h"
#include "memory_bfm.h"
#include "pop_ack_bfm.h"
#include "apb_bfm.h"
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

std::uint64_t ps() { return sc_time_stamp().value() / sc_time( 1, SC_PS ).value(); }

std::string join( const std::vector<std::uint64_t> &v )
{
    std::string s;
    for (auto x : v) { s += std::format( "{},", x ); }
    return s;
}

// A combinational priority arbiter standing in for Verilated RTL: B wins
// over A, so ack on A falls when B's push rises.
SC_MODULE( arbiter )
{
    sc_in<bool> clk, rst_n;
    req_ack_channel<wordSt, wordSt> chA;
    push_ack_channel<wordSt> chB, chC;
    req_ack_out<wordSt, wordSt> pA;
    push_ack_out<wordSt> pB, pC;
    req_ack_hdl_if<bv, bv> hA;
    push_ack_hdl_if<bv> hB, hC;
    req_ack_dst_bfm<wordSt, wordSt, bv, bv> bA;
    push_ack_dst_bfm<wordSt, bv> bB, bC;
    SC_HAS_PROCESS( arbiter );
    arbiter( sc_module_name n ) : sc_module( n ), chA( "chA", "blk" ), chB( "chB", "blk" ), chC( "chC", "blk" ),
        bA( "bA" ), bB( "bB" ), bC( "bC" )
    {
        pA( chA ); pB( chB ); pC( chC );
        bA.if_p( chA ); bB.if_p( chB ); bC.if_p( chC );
        bA.hdl_if_p( hA ); bB.hdl_if_p( hB ); bC.hdl_if_p( hC );
        bA.clk( clk ); bB.clk( clk ); bC.clk( clk );
        bA.rst_n( rst_n ); bB.rst_n( rst_n ); bC.rst_n( rst_n );
        SC_METHOD( comb ); sensitive << hA.req << hB.push << hC.push;
        SC_THREAD( modelA ); SC_THREAD( modelBC );
    }
    void comb()
    {
        hA.ack = hA.req.read() && !hB.push.read();
        hA.rdata = bv( 100 );
        hB.ack = hB.push.read();
        hC.ack = hC.push.read();
    }
    void modelA()
    {
        wait( 41, SC_NS );
        wordSt v, r;
        pA->req( v, r );
    }
    // C's push completes at its sample point, and B's push follows at once,
    // in the time step A samples its ack.
    void modelBC()
    {
        wait( 41, SC_NS );
        wordSt v;
        v.w = 7;
        pC->push( v );
        pB->push( v );
    }
};

// A model that writes two four-beat bursts to a rdy_vld dst BFM on a
// multicycle channel, and two to an axi_write dst BFM, the first of each
// pair in the clock's low phase and the second in its high phase. The HDL
// is always ready and answers B at once.
SC_MODULE( bursts )
{
    sc_in<bool> clk, rst_n;
    rdy_vld_channel<wordSt> rvCh;
    rdy_vld_out<wordSt> rvOut;
    rdy_vld_hdl_if<bv> rvHdl;
    rdy_vld_dst_bfm<wordSt, bv> rvBfm;
    axi_write_channel<wordSt, wordSt, strbSt> axCh;
    axi_write_out<wordSt, wordSt, strbSt> axOut;
    axi_write_hdl_if<bv, bv, sc_bv<4>> axHdl;
    axi_write_dst_bfm<wordSt, wordSt, strbSt, bv, bv, sc_bv<4>> axBfm;
    std::vector<std::uint64_t> rvRise, axRise, rvSend, axSend, rvVals, axVals;
    SC_HAS_PROCESS( bursts );
    bursts( sc_module_name n ) : sc_module( n ),
        rvCh( "rvCh", "blk", BACKPRESSURE_ALLOWED, "fixed_size", 4 * sizeof( wordSt ), "" ), rvOut( "rvOut" ), rvBfm( "rvBfm" ),
        axCh( "axCh", "blk", "api_list_size", 4, "" ), axOut( "axOut" ), axBfm( "axBfm" )
    {
        rvOut( rvCh ); rvBfm.if_p( rvCh ); rvBfm.hdl_if_p( rvHdl ); rvBfm.clk( clk ); rvBfm.rst_n( rst_n );
        axOut( axCh ); axBfm.if_p( axCh ); axBfm.hdl_if_p( axHdl ); axBfm.clk( clk ); axBfm.rst_n( rst_n );
        SC_METHOD( rvWatch ); sensitive << rvHdl.vld; dont_initialize();
        SC_METHOD( axWatch ); sensitive << axHdl.wvalid; dont_initialize();
        SC_METHOD( sink ); sensitive << clk.pos(); dont_initialize();
        SC_THREAD( rvModel ); SC_THREAD( axAddr ); SC_THREAD( axData ); SC_THREAD( axResp );
    }
    void rvWatch() { if (rvHdl.vld.read()) rvRise.push_back( ps() ); }
    void axWatch() { if (axHdl.wvalid.read()) axRise.push_back( ps() ); }
    void sink()
    {
        if (!rst_n) { rvHdl.rdy = 0; axHdl.awready = 0; axHdl.wready = 0; axHdl.bvalid = 0; return; }
        if (rvHdl.vld && rvHdl.rdy) rvVals.push_back( rvHdl.data.read().to_uint64() );
        if (axHdl.wvalid && axHdl.wready) axVals.push_back( axHdl.wdata.read().to_uint64() );
        const bool bTaken = axHdl.bvalid && axHdl.bready;
        const bool last = axHdl.wvalid && axHdl.wready && axHdl.wlast;
        rvHdl.rdy = 1; axHdl.awready = 1; axHdl.wready = 1;
        axHdl.bvalid = last || (axHdl.bvalid && !bTaken);
        axHdl.bid = 0; axHdl.bresp = 0;
    }
    // Waits to the low phase (7 ns into a 10 ns clock) or the high phase
    // (2 ns into it) of a clock after reset, once the last burst is done.
    void phase( bool low )
    {
        do { wait( clk.posedge_event() ); } while (!rst_n);
        wait( 80, SC_NS );
        wait( low ? 7 : 2, SC_NS );
    }
    void rvModel()
    {
        for (int b = 0; b < 2; b++) {
            phase( b == 0 );
            rvSend.push_back( ps() );
            for (int i = 0; i < 4; i++) { wordSt v; v.w = 16 * b + i; rvOut->writeClocked( v ); }
        }
    }
    void axAddr()
    {
        for (int b = 0; b < 2; b++) {
            axiWriteAddressSt<wordSt> a;
            a.awid = 0; a.awaddr.w = 0x100 * b; a.awlen = 3; a.awsize = 2; a.awburst = AXIBURST_INCR;
            axOut->sendAddr( a );
        }
    }
    void axData()
    {
        for (int b = 0; b < 2; b++) {
            phase( b == 0 );
            axSend.push_back( ps() );
            auto *beats = reinterpret_cast<axiWriteDataSt<wordSt, strbSt> *>( axOut->getSendDataPtr() );
            for (int i = 0; i < 4; i++) {
                beats[i].wid = 0; beats[i].wdata.w = 16 * b + i; beats[i].wstrb.w = 0xf; beats[i].wlast = i == 3;
            }
            axOut->sendData( beats[0], 4 );
        }
    }
    void axResp() { while (true) { axiWriteRespSt<> r; axOut->receiveResp( r ); } }
};

// A model that relays a push_ack input to a push_ack output. From 200 ns,
// clear of the arbiter, the HDL source pushes a new value every clock. The src BFM hands each to the
// model at its offer point, so the model's output push reaches the dst BFM
// there, one step before the dst BFM samples ack. The destination's ack
// follows push combinationally, as a UVM same-clock responder's does, and is
// the only process that drives it.
SC_MODULE( follow )
{
    sc_in<bool> clk, rst_n;
    push_ack_channel<wordSt> inCh, outCh;
    push_ack_in<wordSt> in;
    push_ack_out<wordSt> out;
    push_ack_hdl_if<bv> inHdl, outHdl;
    push_ack_src_bfm<wordSt, bv> inBfm;
    push_ack_dst_bfm<wordSt, bv> outBfm;
    std::vector<std::uint64_t> pushed, taken, vals;
    int next = 0;
    SC_HAS_PROCESS( follow );
    follow( sc_module_name n ) : sc_module( n ), inCh( "inCh", "blk" ), outCh( "outCh", "blk" ), in( "in" ), out( "out" ),
        inBfm( "inBfm" ), outBfm( "outBfm" )
    {
        in( inCh ); out( outCh );
        inBfm.if_p( inCh ); inBfm.hdl_if_p( inHdl ); inBfm.clk( clk ); inBfm.rst_n( rst_n );
        outBfm.if_p( outCh ); outBfm.hdl_if_p( outHdl ); outBfm.clk( clk ); outBfm.rst_n( rst_n );
        SC_METHOD( responder ); sensitive << outHdl.push;
        SC_METHOD( edge ); sensitive << clk.pos(); dont_initialize();
        SC_THREAD( model );
    }
    void responder() { outHdl.ack = outHdl.push.read(); }
    void edge()
    {
        if (!rst_n) { inHdl.push = 0; return; }
        if (outHdl.push && outHdl.ack) { taken.push_back( ps() ); vals.push_back( outHdl.data.read().to_uint64() ); }
        if (inHdl.push && inHdl.ack) { next++; }
        inHdl.push = next < 6 && sc_time_stamp() >= sc_time( 200, SC_NS );
        inHdl.data = bv( 200 + next );
    }
    void model()
    {
        while (true) {
            wordSt v;
            in->pushReceive( v );
            in->ack();
            pushed.push_back( ps() );
            out->push( v );
        }
    }
};

// A model that makes a memory read in the clock's low phase, and one in its
// high phase, behind a memory_dst_bfm. The HDL memory answers each read at
// the access edge with 300 plus the address.
SC_MODULE( memPhase )
{
    sc_in<bool> clk, rst_n;
    memory_channel<wordSt, wordSt> ch;
    memory_out<wordSt, wordSt> out;
    memory_hdl_if<bv, bv> hdl;
    memory_dst_bfm<wordSt, wordSt, bv, bv> bfm;
    std::vector<std::uint64_t> sent, rise, data;
    SC_HAS_PROCESS( memPhase );
    memPhase( sc_module_name n ) : sc_module( n ), ch( "ch", "blk" ), out( "out" ), bfm( "bfm" )
    {
        out( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_METHOD( watch ); sensitive << hdl.enable; dont_initialize();
        SC_METHOD( memory ); sensitive << clk.pos(); dont_initialize();
        SC_THREAD( model );
    }
    void watch() { if (hdl.enable.read()) rise.push_back( ps() ); }
    void memory() { if (hdl.enable) hdl.read_data = bv( 300 + hdl.addr.read().to_uint64() ); }
    // Read 2 comes from a thread woken by the rising edge at 400 ns, in the
    // delta where the clock rose. Read 3 comes two deltas after the clock
    // rose at 450 ns, where posedge() no longer holds.
    void model()
    {
        for (int k = 0; k < 4; k++) {
            if (k < 2) {
                wait( sc_time( 300 + 50 * k, SC_NS ) - sc_time_stamp() );
                wait( k == 0 ? 7 : 2, SC_NS );
            } else {
                wait( sc_time( k == 2 ? 395 : 445, SC_NS ) - sc_time_stamp() );
                wait( clk.posedge_event() );
                if (k == 3) {
                    wait( SC_ZERO_TIME );
                    wait( SC_ZERO_TIME );
                }
            }
            sent.push_back( ps() );
            wordSt a, d;
            a.w = k;
            out->request( false, a, d );
            data.push_back( d.w );
        }
    }
};

// bfmInRise() on its own. The kernel runs a BFM's rising-edge method before
// any thread the edge wakes, so the BFM-level reads above find the edge
// through lastRise in both deltas. A method that runs before the recorder,
// as another kernel may order them, finds it only through posedge().
SC_MODULE( riseDetect )
{
    sc_in<bool> clk;
    sc_time stale;
    std::vector<std::uint64_t> posedgeDelta, laterDelta, laterStale, afterStep;
    SC_HAS_PROCESS( riseDetect );
    riseDetect( sc_module_name n ) : sc_module( n )
    {
        SC_METHOD( atRise ); sensitive << clk.pos(); dont_initialize();
        SC_THREAD( later );
    }
    // lastRise not yet recorded for this edge.
    void atRise()
    {
        if (sc_time_stamp() >= sc_time( 300, SC_NS ) && sc_time_stamp() < sc_time( 320, SC_NS )) {
            posedgeDelta.push_back( bfmInRise( clk, stale ) );
        }
    }
    void later()
    {
        wait( sc_time( 295, SC_NS ) );
        for (int k = 0; k < 2; k++) {
            wait( clk.posedge_event() );
            const sc_time rise = sc_time_stamp();
            wait( SC_ZERO_TIME );
            wait( SC_ZERO_TIME );
            laterDelta.push_back( bfmInRise( clk, rise ) );
            laterStale.push_back( bfmInRise( clk, stale ) );
            wait( sc_get_time_resolution() );
            afterStep.push_back( bfmInRise( clk, rise ) );
        }
    }
};

// Two rdy_vld dst BFMs. The victim's HDL rdy is low while the culprit's vld
// is high. The victim offers a beat early in the clock that starts at at_ and
// samples rdy high at the offer point. The culprit's model offers two beats
// at the last sample point, so the culprit raises vld there. Its BFM ends that
// send at the next rising edge, where the victim finds rdy low, and drives
// its second beat one step after it. culpritFirst constructs the culprit's BFM
// before the victim's, which decides whose thread runs first at that edge.
SC_MODULE( culprit )
{
    sc_in<bool> clk, rst_n;
    rdy_vld_channel<wordSt> ch0, ch1;
    rdy_vld_out<wordSt> o0, o1;
    rdy_vld_hdl_if<bv> h0, h1;
    rdy_vld_dst_bfm<wordSt, bv> b0, b1;
    rdy_vld_out<wordSt> &oC, &oV;
    rdy_vld_hdl_if<bv> &hC, &hV;
    const sc_time at_;
    SC_HAS_PROCESS( culprit );
    culprit( sc_module_name n, bool culpritFirst, sc_time at ) : sc_module( n ),
        ch0( "ch0", "blk", BACKPRESSURE_ALLOWED ), ch1( "ch1", "blk", BACKPRESSURE_ALLOWED ), o0( "o0" ), o1( "o1" ),
        b0( "b0" ), b1( "b1" ), oC( culpritFirst ? o0 : o1 ), oV( culpritFirst ? o1 : o0 ),
        hC( culpritFirst ? h0 : h1 ), hV( culpritFirst ? h1 : h0 ), at_( at )
    {
        o0( ch0 ); b0.if_p( ch0 ); b0.hdl_if_p( h0 ); b0.clk( clk ); b0.rst_n( rst_n );
        o1( ch1 ); b1.if_p( ch1 ); b1.hdl_if_p( h1 ); b1.clk( clk ); b1.rst_n( rst_n );
        SC_METHOD( comb ); sensitive << hC.vld << rst_n;
        SC_THREAD( victimModel ); SC_THREAD( culpritModel );
    }
    void comb()
    {
        hC.rdy = 1;
        hV.rdy = rst_n.read() && !hC.vld.read();
    }
    void victimModel()
    {
        wait( at_ + sc_time( 2, SC_NS ) - sc_time_stamp() );
        wordSt v;
        oV->write( v );
    }
    void culpritModel()
    {
        wait( at_ + sc_time( 4999, SC_PS ) - sc_time_stamp() );
        wordSt v;
        oC->write( v );
        oC->write( v );
    }
};

// RTL whose read data follows a pin another BFM drives: the read data of
// req_ack D, pop_ack O, memory M and apb A each go up by one while push_ack
// P's push is high. Each trigger pushes on F, which completes at its sample
// point, and then on P at once, so P's push rises in the time step where the
// victim samples its read data, clear of follow's pushes. Every ack and
// ready follows its request, so only the read data breaks the precondition.
SC_MODULE( rdataFollows )
{
    sc_in<bool> clk, rst_n;
    req_ack_channel<wordSt, wordSt> chD;
    pop_ack_channel<wordSt> chO;
    memory_channel<wordSt, wordSt> chM;
    apb_channel<wordSt, wordSt> chA;
    push_ack_channel<wordSt> chF, chP;
    req_ack_out<wordSt, wordSt> pD;
    pop_ack_out<wordSt> pO;
    memory_out<wordSt, wordSt> pM;
    apb_out<wordSt, wordSt> pA;
    push_ack_out<wordSt> pF, pP;
    req_ack_hdl_if<bv, bv> hD;
    pop_ack_hdl_if<bv> hO;
    memory_hdl_if<bv, bv> hM;
    apb_hdl_if<bv, bv> hA;
    push_ack_hdl_if<bv> hF, hP;
    req_ack_dst_bfm<wordSt, wordSt, bv, bv> bD;
    pop_ack_dst_bfm<wordSt, bv> bO;
    memory_dst_bfm<wordSt, wordSt, bv, bv> bM;
    apb_dst_bfm<wordSt, wordSt, bv, bv> bA;
    push_ack_dst_bfm<wordSt, bv> bF, bP;
    std::uint64_t memAddr = 0;
    std::vector<std::uint64_t> got;
    SC_HAS_PROCESS( rdataFollows );
    rdataFollows( sc_module_name n ) : sc_module( n ), chD( "chD", "blk" ), chO( "chO", "blk" ), chM( "chM", "blk" ),
        chA( "chA", "blk" ), chF( "chF", "blk" ), chP( "chP", "blk" ),
        bD( "bD" ), bO( "bO" ), bM( "bM" ), bA( "bA" ), bF( "bF" ), bP( "bP" )
    {
        pD( chD ); pO( chO ); pM( chM ); pA( chA ); pF( chF ); pP( chP );
        bD.if_p( chD ); bO.if_p( chO ); bM.if_p( chM ); bA.if_p( chA ); bF.if_p( chF ); bP.if_p( chP );
        bD.hdl_if_p( hD ); bO.hdl_if_p( hO ); bM.hdl_if_p( hM ); bA.hdl_if_p( hA ); bF.hdl_if_p( hF ); bP.hdl_if_p( hP );
        bD.clk( clk ); bO.clk( clk ); bM.clk( clk ); bA.clk( clk ); bF.clk( clk ); bP.clk( clk );
        bD.rst_n( rst_n ); bO.rst_n( rst_n ); bM.rst_n( rst_n ); bA.rst_n( rst_n ); bF.rst_n( rst_n ); bP.rst_n( rst_n );
        SC_METHOD( comb ); sensitive << hD.req << hO.pop << hA.psel << hA.penable << hF.push << hP.push << clk.pos();
        SC_THREAD( model ); SC_THREAD( trigger );
    }
    void comb()
    {
        const int up = hP.push.read() ? 1 : 0;
        hD.ack = hD.req.read();
        hD.rdata = bv( 500 + up );
        hO.ack = hO.pop.read();
        hO.rdata = bv( 800 + up );
        if (clk.posedge() && hM.enable.read()) { memAddr = hM.addr.read().to_uint64(); }
        hM.read_data = bv( 600 + memAddr + up );
        hA.pready = hA.psel.read() && hA.penable.read();
        hA.prdata = bv( 700 + up );
        hF.ack = hF.push.read();
        hP.ack = hP.push.read();
    }
    void model()
    {
        wordSt v, r;
        wait( 161, SC_NS );
        pD->req( v, r );
        got.push_back( r.w );
        wait( sc_time( 181, SC_NS ) - sc_time_stamp() );
        pO->pop( r );
        got.push_back( r.w );
        wait( sc_time( 271, SC_NS ) - sc_time_stamp() );
        pM->request( false, v, r );
        got.push_back( r.w );
        wait( sc_time( 321, SC_NS ) - sc_time_stamp() );
        pA->request( false, v, r );
        got.push_back( r.w );
    }
    void trigger()
    {
        for (int t : { 161, 181, 281, 331 }) {
            wait( sc_time( t, SC_NS ) - sc_time_stamp() );
            wordSt v;
            pF->push( v );
            pP->push( v );
        }
    }
};

// One axi_write dst BFM whose awready falls while wvalid is high. The model
// sends AW 2 ns into the clock that starts at 480 ns. The BFM reads awready
// high at the offer point, 482500 ps, and the model sends W there, so wvalid
// rises and the W channel reads wready one step later.
SC_MODULE( axiLanes )
{
    sc_in<bool> clk, rst_n;
    axi_write_channel<wordSt, wordSt, strbSt> ch;
    axi_write_out<wordSt, wordSt, strbSt> out;
    axi_write_hdl_if<bv, bv, sc_bv<4>> hdl;
    axi_write_dst_bfm<wordSt, wordSt, strbSt, bv, bv, sc_bv<4>> bfm;
    SC_HAS_PROCESS( axiLanes );
    axiLanes( sc_module_name n ) : sc_module( n ), ch( "ch", "blk" ), out( "out" ), bfm( "bfm" )
    {
        out( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_METHOD( comb ); sensitive << hdl.wvalid;
        SC_THREAD( model );
    }
    void comb()
    {
        hdl.awready = !hdl.wvalid.read();
        hdl.wready = 1;
    }
    void model()
    {
        wait( 482, SC_NS );
        axiWriteAddressSt<wordSt> a;
        a.awid = 0; a.awlen = 0; a.awsize = 2; a.awburst = AXIBURST_INCR;
        out->sendAddr( a );
        axiWriteDataSt<wordSt, strbSt> d;
        d.wid = 0; d.wstrb.w = 0xf; d.wlast = true;
        out->sendDataCycle( d );
    }
};

// A rdy_vld dst BFM whose rdy falls while an apb src BFM's pready is high.
// The HDL requester's setup phase is sampled at 500 ns. The victim's model
// writes at 502 ns, so its BFM reads rdy high at the offer point, 502500 ps,
// and the model completer answers at 503 ns, when pready goes on the pins.
SC_MODULE( apbAnswer )
{
    sc_in<bool> clk, rst_n;
    apb_channel<wordSt, wordSt> chA;
    rdy_vld_channel<wordSt> chV;
    apb_in<wordSt, wordSt> pA;
    rdy_vld_out<wordSt> pV;
    apb_hdl_if<bv, bv> hA;
    rdy_vld_hdl_if<bv> hV;
    apb_src_bfm<wordSt, wordSt, bv, bv> bA;
    rdy_vld_dst_bfm<wordSt, bv> bV;
    SC_HAS_PROCESS( apbAnswer );
    apbAnswer( sc_module_name n ) : sc_module( n ), chA( "chA", "blk" ), chV( "chV", "blk", BACKPRESSURE_ALLOWED ),
        pA( "pA" ), pV( "pV" ), bA( "bA" ), bV( "bV" )
    {
        pA( chA ); bA.if_p( chA ); bA.hdl_if_p( hA ); bA.clk( clk ); bA.rst_n( rst_n );
        pV( chV ); bV.if_p( chV ); bV.hdl_if_p( hV ); bV.clk( clk ); bV.rst_n( rst_n );
        SC_METHOD( comb ); sensitive << hA.pready << rst_n;
        SC_THREAD( requester ); SC_THREAD( completer ); SC_THREAD( writer );
    }
    void comb() { hV.rdy = rst_n.read() && !hA.pready.read(); }
    void requester()
    {
        wait( 491, SC_NS );
        hA.psel = 1;
        wait( 10, SC_NS );
        hA.penable = 1;
        wait( 10, SC_NS );
        hA.psel = 0;
        hA.penable = 0;
    }
    void completer()
    {
        bool isWrite;
        wordSt a, d;
        pA->reqReceive( isWrite, a, d );
        wait( sc_time( 503, SC_NS ) - sc_time_stamp() );
        pA->complete( d, false );
    }
    void writer()
    {
        wait( 502, SC_NS );
        wordSt v;
        pV->write( v );
    }
};

SC_MODULE( probe )
{
    sc_clock clk;
    sc_signal<bool> rst_n;
    arbiter arb;
    bursts bur;
    follow fol;
    memPhase mem;
    riseDetect rd;
    culprit cuA, cuB;
    rdataFollows rdf;
    axiLanes axl;
    apbAnswer apa;
    SC_HAS_PROCESS( probe );
    probe( sc_module_name n ) : sc_module( n ), clk( "clk", 10, SC_NS ), arb( "arb" ), bur( "bur" ), fol( "fol" ), mem( "mem" ),
        rd( "rd" ), cuA( "cuA", true, sc_time( 400, SC_NS ) ), cuB( "cuB", false, sc_time( 440, SC_NS ) ), rdf( "rdf" ), axl( "axl" ),
        apa( "apa" )
    {
        arb.clk( clk ); arb.rst_n( rst_n ); bur.clk( clk ); bur.rst_n( rst_n ); fol.clk( clk ); fol.rst_n( rst_n );
        mem.clk( clk ); mem.rst_n( rst_n ); cuA.clk( clk ); cuA.rst_n( rst_n ); cuB.clk( clk ); cuB.rst_n( rst_n );
        rdf.clk( clk ); rdf.rst_n( rst_n ); rd.clk( clk ); axl.clk( clk ); axl.rst_n( rst_n ); apa.clk( clk ); apa.rst_n( rst_n );
        SC_THREAD( run );
    }
    void run()
    {
        rst_n = 0;
        wait( 25, SC_NS );
        rst_n = 1;
        // The culprit breaks later overwrite the run's error string.
        wait( 125, SC_NS );
        std::printf( "exit code %d: %s\\n", errorCode::getExitCode(), errorCode::getErrorString().c_str() );
        wait( 375, SC_NS );
        std::printf( "rec bursts rvRise=%s axRise=%s rvSend=%s axSend=%s rvVals=%s axVals=%s\\n",
                     join( bur.rvRise ).c_str(), join( bur.axRise ).c_str(), join( bur.rvSend ).c_str(),
                     join( bur.axSend ).c_str(), join( bur.rvVals ).c_str(), join( bur.axVals ).c_str() );
        std::printf( "rec mem sent=%s rise=%s data=%s\\n", join( mem.sent ).c_str(), join( mem.rise ).c_str(), join( mem.data ).c_str() );
        std::printf( "rec riseDetect posedgeDelta=%s laterDelta=%s laterStale=%s afterStep=%s\\n",
                     join( rd.posedgeDelta ).c_str(), join( rd.laterDelta ).c_str(), join( rd.laterStale ).c_str(),
                     join( rd.afterStep ).c_str() );
        std::printf( "rec follow pushed=%s taken=%s vals=%s\\n", join( fol.pushed ).c_str(), join( fol.taken ).c_str(),
                     join( fol.vals ).c_str() );
        std::printf( "rec rdataFollows got=%s\\n", join( rdf.got ).c_str() );
        sc_stop();
    }
};

int sc_main( int, char *[] )
{
    logging::GetInstance().setDefaultVerbosity( VERBOSITY_MEDIUM );
    probe p( "p" );
    sc_start();
    std::printf( "exit code %d: %s\\n", errorCode::getExitCode(), errorCode::getErrorString().c_str() );
    std::printf( "probe done\\n" );
    return 0;
}
"""

LOWERED = 'HDL lowered ready after the sample point'
CHANGED = 'HDL changed read data after the sample point where the model received it'
APB_CHANGED = 'HDL changed read data or PSLVERR after the sample point where the model received it'
MEM_CHANGED = 'HDL changed read data after the offer point where the model received it'
FAILURES = []


def check(condition, message):
    print(f"  {'PASS' if condition else 'FAIL'}: {message}")
    if not condition:
        FAILURES.append(message)


def nums(rec, key):
    return [int(v) for v in rec.get(key, '').split(',') if v]


def test_bfm_pin_timing():
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix='a2c_bfm_pin_timing_')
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

        lowered = [line for line in output.splitlines() if line.startswith('p.arb.bA:') and LOWERED in line]
        first = lowered[0] if lowered else ''
        check(len(lowered) == 2 and 'at 50 ns' in first
              and '(p.arb.bA on p.arb.chA, ready sampled high at 42500 ps, low at the last sample point 44999 ps). '
                  'Ready changed after the offer point. RTL outputs on BFM ports must settle by the offer point, '
                  "halfway through the clock's high phase" in first,
              f"arbiter: ack on A lowered by B's push logs the break on A at the 50 ns edge, naming A's BFM, its "
              f"channel, its sample point and the last sample point where ack was low, and its total at the end "
              f"(got {lowered})")
        check(first.endswith("BFM ports that drove a pin from then to the edge: p.arb.bB on p.arb.chB")
              and 'depend combinationally on a pin another BFM drives' in first,
              f"arbiter: the break names the precondition and lists B, which drove its push then, and not C "
              f"(got {first[-160:]})")
        m = re.search(r'^exit code (\d+): (.*)$', output, re.M)
        check(m is not None and m.group(1) == '1' and m.group(2).startswith('p.arb.bA:' + LOWERED),
              f"arbiter: outside UVM the break fails the run (got {m.group(0) if m else None})")

        for mod, culpritBfm, victimBfm, edge in [('cuA', 'b0', 'b1', '410 ns'), ('cuB', 'b1', 'b0', '450 ns')]:
            line = next((line for line in output.splitlines()
                         if line.startswith(f'p.{mod}.{victimBfm}:') and LOWERED in line), '')
            check(f'at {edge}' in line and line.endswith(
                      f"BFM ports that drove a pin from then to the edge: p.{mod}.{culpritBfm} on p.{mod}.ch{culpritBfm[1]}"),
                  f"{mod}: a culprit that drove at the last sample point and drives again one step after the next rising edge is "
                  f"named, whichever BFM thread runs first there (got {line[-200:]})")
            check('Ready changed after the offer point' not in line,
                  f"{mod}: rdy, still high at the last sample point, gets no late-ready text (got {line[:300]})")

        lanes = [line for line in output.splitlines() if line.startswith('p.axl.bfm:') and LOWERED in line]
        first = lanes[0] if lanes else ''
        check(len(lanes) == 2 and 'at 490 ns' in first
              and '(p.axl.bfm on p.axl.ch, ready sampled high at 482500 ps, low at the last sample point 484999 ps)' in first
              and first.endswith("BFM ports that drove a pin from then to the edge: p.axl.bfm on p.axl.ch"),
              f"axiLanes: awready lowered by the W channel's wvalid logs the break at the 490 ns edge with the AW "
              f"read's time, not the W read's at 482501 ps, and names the BFM, whose W channel drove then "
              f"(got {lanes})")

        rec = {}
        mb = re.search(r'^rec bursts (.*)$', output, re.M)
        if mb:
            rec = dict(re.findall(r'(\w+)=([\d,]*)', mb.group(1)))
        expected = [str(16 * b + i) for b in range(2) for i in range(4)]
        for name, rise, send, vals in [('rdy_vld multicycle', 'rvRise', 'rvSend', 'rvVals'),
                                       ('axi_write W burst', 'axRise', 'axSend', 'axVals')]:
            rises, sends = nums(rec, rise), nums(rec, send)
            check(rec.get(vals, '').split(',')[:-1] == expected,
                  f"{name}: every beat of both bursts reaches the HDL, in order (got {rec.get(vals)})")
            check(len(rises) >= 2 and all(t % 10000 < 5000 for t in rises),
                  f"{name}: the valid pin rises only while the clock is high (rises in ps={rises})")
            check(len(sends) == 2 and len(rises) >= 2 and rises[0] == sends[0] - 7000 + 10001 and rises[0] % 10000 == 1,
                  f"{name}: a burst sent in the low phase goes on the pins one step after the next rising edge "
                  f"(sent={sends[:1]} rose={rises[:1]})")
            check(len(sends) == 2 and sends[1] in rises,
                  f"{name}: a burst sent in the high phase goes on the pins at once (sent={sends[1:]} rises={rises})")
        mm = re.search(r'^rec mem (.*)$', output, re.M)
        mem = dict(re.findall(r'(\w+)=([\d,]*)', mm.group(1))) if mm else {}
        sent, rise = nums(mem, 'sent'), nums(mem, 'rise')
        check(sent == [307000, 352000, 400000, 450000] and rise == [310001, 352000, 400001, 450001]
              and mem.get('data') == '300,301,302,303,',
              f"memory: a read made in the low phase drives enable one step after the next rising edge, one made in "
              f"the high phase at once, and one made in a rising edge's timestep after the clock rose, in the delta "
              f"where it rose or two deltas later, one step after that edge, and all return their data "
              f"(sent={sent} rise={rise} data={mem.get('data')})")
        mr = re.search(r'^rec riseDetect (.*)$', output, re.M)
        rd = dict(re.findall(r'(\w+)=([\d,]*)', mr.group(1))) if mr else {}
        check(rd.get('posedgeDelta') == '1,1,' and rd.get('laterStale') == '0,0,',
              f"bfmInRise: in the delta where the clock rose, posedge() finds the rising edge's timestep before "
              f"lastRise records it, and two deltas later it no longer does (got {rd})")
        check(rd.get('laterDelta') == '1,1,' and rd.get('afterStep') == '0,0,',
              f"bfmInRise: two deltas after the clock rose, lastRise finds the rising edge's timestep, and one step "
              f"later it is over (got {rd})")
        mf = re.search(r'^rec follow (.*)$', output, re.M)
        fol = dict(re.findall(r'(\w+)=([\d,]*)', mf.group(1))) if mf else {}
        pushed, taken = nums(fol, 'pushed'), nums(fol, 'taken')
        check(len(pushed) == 6 and all(t % 10000 == 2500 for t in pushed),
              f"follow: the model gets each input at the src BFM's offer point (pushed in ps={pushed})")
        check(fol.get('vals', '').split(',')[:-1] == [str(200 + k) for k in range(6)]
              and len(taken) == 6 and all(t == p + 7500 for p, t in zip(pushed, taken)),
              f"follow: each push raised at the offer point is taken at the next rising edge, once and in order "
              f"(taken={taken} vals={fol.get('vals')})")
        check(not any(line.startswith('p.fol.') and LOWERED in line for line in output.splitlines()),
              "follow: an ack that follows push in the offer point's time step breaks nothing")
        mr = re.search(r'^rec rdataFollows (.*)$', output, re.M)
        rdf = dict(re.findall(r'(\w+)=([\d,]*)', mr.group(1))) if mr else {}
        check(rdf.get('got') == '500,800,600,700,',
              f"rdataFollows: each model call gets the read data from before P's push (got={rdf.get('got')})")
        for bfm, edge, sampled in [('bD', '170 ns', '162500 ps'), ('bO', '190 ns', '182500 ps'),
                                   ('bM', '290 ns', '282500 ps'), ('bA', '340 ns', '332500 ps')]:
            text = {'bA': APB_CHANGED, 'bM': MEM_CHANGED}.get(bfm, CHANGED)
            changed = [line for line in output.splitlines() if line.startswith(f'p.rdf.{bfm}:') and text in line]
            first = changed[0] if changed else ''
            check(len(changed) == 2 and f'at {edge}' in first
                  and f'(p.rdf.{bfm} on p.rdf.ch{bfm[1]}, read data sampled at {sampled})' in first
                  and 'depend combinationally on a pin another BFM drives' in first
                  and first.endswith("BFM ports that drove a pin from then to the edge: p.rdf.bP on p.rdf.chP"),
                  f"rdataFollows {bfm}: read data that follows P's push logs the break at the {edge} edge, naming the "
                  f"port, the time it read and P, and its total at the end (got {changed})")
        check(not any(line.startswith('p.rdf.') and LOWERED in line for line in output.splitlines()),
              "rdataFollows: an ack or ready that follows its request breaks nothing")
        apa = [line for line in output.splitlines() if line.startswith('p.apa.bV:') and LOWERED in line]
        first = apa[0] if apa else ''
        check(len(apa) == 2 and 'at 510 ns' in first
              and '(p.apa.bV on p.apa.chV, ready sampled high at 502500 ps, low at the last sample point 504999 ps)' in first
              and first.endswith("BFM ports that drove a pin from then to the edge: p.apa.bA on p.apa.chA"),
              f"apbAnswer: rdy lowered by the apb src BFM's pready logs the break at the 510 ns edge and names the "
              f"apb src BFM, which drove pready at 503 ns (got {apa})")
        if len(FAILURES) > before:
            print(output[-6000:])
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    test_bfm_pin_timing()
    if FAILURES:
        print(f"  SOME TESTS FAILED ({len(FAILURES)})")
        sys.exit(1)
    print("  ALL TESTS PASSED!")
