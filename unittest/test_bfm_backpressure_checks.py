#!/usr/bin/env python3
"""The rdy_vld and axi4_stream BFMs keep the HDL handshake in step with the channel.

A BFM reads the backpressure rule from the channel its if_p is bound to. The
probe drives each BFM's hdl_if signals from a SystemC thread standing in for
the RTL, and expects:

- a dst BFM on a BACKPRESSURE_NONE channel warns once when the HDL holds rdy
  low under vld, and reports the stalled edge count at end of simulation;
- a dst BFM reads a value from the channel only once the HDL is certain to
  transfer it, at a sample point before that edge, so each write returns in
  the clock the HDL takes its value and the BFM holds no value of its own;
- the same stall on a BACKPRESSURE_ALLOWED channel logs nothing;
- a src BFM holds rdy low while a delayed channel write blocks, so on an
  allowed channel every beat the HDL sends arrives in order and nothing warns.
  That holds for a fixed delay, a delay that ends on a clock edge, a random
  delay, an HDL whose vld follows rdy combinationally, a reset that asserts
  while a write blocks, and a multicycle channel that delays only at a
  transaction border;
- a reset edge with vld and rdy high logs nothing. The BFM delivers the beat
  it samples on that edge, and the HDL sends it again after reset;
- without a delay the src BFM takes one beat per clock edge, also when the
  reader comes back for the next beat a few delta cycles later, and rdy rises
  on the second edge after reset release;
- a src BFM whose reader is away holds rdy low until the reader is back, so it
  takes no beat the reader has no room for;
- a src BFM on a no-backpressure channel whose reader stalls lowers rdy, and
  fails the run with `SystemC stalled a backpressure: false producer`, which
  sets the exit status (errorCode). When the HDL ignores rdy it loses
  beats, and the stalled edge count equals the beats sent minus the beats
  delivered. When the HDL honours rdy every beat arrives in order. Neither
  case reports a lost beat, because a transfer needs rdy high;
- a src BFM reports a beat the HDL transferred without the driver sampling it
  at the edge of that transfer, also when the driver samples the next edge
  before the monitor counts it.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile

from test_watchdog_no_terminator import buildProbe

PROBE_HEADER = """
#include "systemc.h"
#include "logging.h"
#include "q_assert.h"
#include "rdy_vld_bfm.h"
#include "axi4_stream_bfm.h"
#include <cstdint>
#include <cstdio>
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
    void pack( _packedSt& v ) const { v = w; }
    void unpack( const _packedSt& v ) { w = v; }
    sc_bv<64> sc_pack() const { sc_bv<64> p; p = w; return p; }
    void sc_unpack( sc_bv<64> p ) { w = p.to_uint64(); }
    std::string prt( bool = false ) const { return std::format( "0x{:016x}", w ); }
    bool operator==( const wordSt& o ) const { return w == o.w; }
};

using streamInfo = axi4StreamInfoSt<wordSt, wordSt, wordSt>;
using rvHdl = rdy_vld_hdl_if<sc_bv<64>>;
using axHdl = axi4_stream_hdl_if<sc_bv<64>, sc_bv<64>, sc_bv<64>, sc_bv<8>, sc_bv<8>>;
"""

PROBE_SRC = PROBE_HEADER + """
constexpr int BEATS = 8;
constexpr int TRACE_EDGES = 6;

// The HDL consumer takes the first beat, then holds rdy low for two edges.
void stallingConsumer( sc_in<bool> &clk, sc_in<bool> &rst_n, sc_signal<bool> &vld, sc_signal<bool> &rdy )
{
    rdy = 1;
    int taken = 0;
    while (true) {
        wait( clk.posedge_event() );
        if (rst_n && vld && rdy && ++taken == 1) {
            rdy = 0;
            wait( clk.posedge_event() );
            wait( clk.posedge_event() );
            rdy = 1;
        }
    }
}

struct srcCfg {
    channelBackpressure bp = BACKPRESSURE_ALLOWED;
    int delayNs = 0;
    timedDelayMode delayMode = TIMED_DELAY_FIXED_INIT;
    int readGapNs = 0;
    int readDeltas = 0;     // delta cycles the reader spends before it reads again
    bool combVld = false;   // the HDL drives vld from rdy combinationally
    bool honourRdy = false; // on a no-backpressure channel the HDL still waits for rdy
    bool multiCycle = false;
};

// What the HDL stand-in sent, what the reader received, and the rdy the HDL
// saw on the first edges.
struct srcRecord {
    int hdlBeats = 0;
    std::vector<std::uint64_t> received;
    std::vector<std::uint64_t> transferNs;
    std::vector<int> rdyTrace;
    void print( const char *name )
    {
        std::string recv, times, trace;
        for (auto v : received) { recv += std::format( "{},", v ); }
        for (auto t : transferNs) { times += std::format( "{},", t ); }
        for (auto r : rdyTrace) { trace += std::format( "{},", r ); }
        std::printf( "src %s hdl=%d recv=%s times=%s rdy=%s\\n", name, hdlBeats, recv.c_str(), times.c_str(), trace.c_str() );
    }
};

// The HDL producer offers BEATS beats back to back from a register. With
// ignoreRdy it treats every vld edge as a transfer, as a backpressure: false
// producer does. Reset drops vld and keeps the beat count.
template <typename SETDATA>
void producer( sc_in<bool> &clk, sc_in<bool> &rst_n, sc_signal<bool> &vld, sc_signal<bool> &rdy,
               bool ignoreRdy, srcRecord &rec, SETDATA setData )
{
    while (true) {
        wait( clk.posedge_event() );
        if ((int)rec.rdyTrace.size() < TRACE_EDGES) { rec.rdyTrace.push_back( rdy.read() ); }
        if (!rst_n) { vld = 0; continue; }
        if (vld && (ignoreRdy || rdy)) { rec.transferNs.push_back( sc_time_stamp().value() / 1000 ); rec.hdlBeats++; }
        vld = rec.hdlBeats < BEATS;
        setData( rec.hdlBeats );
    }
}

// The same producer with vld = rdy && beat pending, re-evaluated whenever rdy
// or reset changes, so a delta-cycle rdy pulse also pulses vld.
template <typename SETDATA>
void combProducer( sc_in<bool> &clk, sc_in<bool> &rst_n, sc_signal<bool> &vld, sc_signal<bool> &rdy,
                   srcRecord &rec, SETDATA setData )
{
    while (true) {
        wait( clk.posedge_event() | rdy.value_changed_event() | rst_n.value_changed_event() );
        if (clk.posedge()) {
            if ((int)rec.rdyTrace.size() < TRACE_EDGES) { rec.rdyTrace.push_back( rdy.read() ); }
            if (rst_n && vld && rdy) { rec.transferNs.push_back( sc_time_stamp().value() / 1000 ); rec.hdlBeats++; }
        }
        vld = rst_n && rdy && rec.hdlBeats < BEATS;
        setData( rec.hdlBeats );
    }
}

template <typename SETDATA>
void hdlSource( const srcCfg &cfg, sc_in<bool> &clk, sc_in<bool> &rst_n, sc_signal<bool> &vld, sc_signal<bool> &rdy,
                srcRecord &rec, SETDATA setData )
{
    if (cfg.combVld) {
        combProducer( clk, rst_n, vld, rdy, rec, setData );
    } else {
        producer( clk, rst_n, vld, rdy, cfg.bp == BACKPRESSURE_NONE && !cfg.honourRdy, rec, setData );
    }
}

void readerPause( const srcCfg &cfg )
{
    for (int i = 0; i < cfg.readDeltas; i++) { wait( SC_ZERO_TIME ); }
    if (cfg.readGapNs) { wait( cfg.readGapNs, SC_NS ); }
}

SC_MODULE( rvDst )
{
    sc_in<bool> clk, rst_n;
    rdy_vld_channel<wordSt> ch;
    rdy_vld_out<wordSt> out;
    rvHdl hdl;
    rdy_vld_dst_bfm<wordSt, sc_bv<64>> bfm;

    SC_HAS_PROCESS( rvDst );
    std::string writeNs;
    rvDst( sc_module_name n, channelBackpressure bp ) : sc_module( n ), ch( "ch", "tb", bp ), out( "out" ), bfm( "bfm" )
    {
        out( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( tb ); SC_THREAD( hdlThread );
    }
    void tb()
    {
        for (int i = 0; i < 4; i++) {
            wordSt v; v.w = i; out->write( v );
            writeNs += std::format( "{},", sc_time_stamp().value() / 1000 );
        }
    }
    void hdlThread() { stallingConsumer( clk, rst_n, hdl.vld, hdl.rdy ); }
};

// A multicycle channel of four-beat transactions delays only the beat that
// completes a transaction.
std::unique_ptr<rdy_vld_channel<wordSt>> rvChannel( const srcCfg &cfg )
{
    if (cfg.multiCycle) {
        return std::make_unique<rdy_vld_channel<wordSt>>( "ch", "tb", cfg.bp, "fixed_size", 4 * sizeof( wordSt ), "" );
    }
    return std::make_unique<rdy_vld_channel<wordSt>>( "ch", "tb", cfg.bp );
}

SC_MODULE( rvSrc )
{
    sc_in<bool> clk, rst_n;
    srcCfg cfg;
    std::unique_ptr<rdy_vld_channel<wordSt>> ch;
    rdy_vld_in<wordSt> in;
    rvHdl hdl;
    rdy_vld_src_bfm<wordSt, sc_bv<64>> bfm;
    srcRecord rec;

    SC_HAS_PROCESS( rvSrc );
    rvSrc( sc_module_name n, srcCfg cfg_ ) : sc_module( n ), cfg( cfg_ ), ch( rvChannel( cfg_ ) ), in( "in" ), bfm( "bfm" )
    {
        in( *ch ); bfm.if_p( *ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        ch->setTimed( cfg.delayNs, cfg.delayMode );
        SC_THREAD( tb ); SC_THREAD( hdlThread );
    }
    void tb()
    {
        while (true) {
            wordSt v;
            if (cfg.multiCycle) { in->readClocked( v ); } else { in->read( v ); }
            rec.received.push_back( v.w );
            readerPause( cfg );
        }
    }
    void hdlThread()
    {
        hdlSource( cfg, clk, rst_n, hdl.vld, hdl.rdy, rec, [this]( int i ) { wordSt v; v.w = i; hdl.data = v.sc_pack(); } );
    }
};

SC_MODULE( axDst )
{
    sc_in<bool> clk, rst_n;
    axi4_stream_channel<wordSt, wordSt, wordSt> ch;
    axi4_stream_out<wordSt, wordSt, wordSt> out;
    axHdl hdl;
    axi4_stream_dst_bfm<wordSt, wordSt, wordSt, sc_bv<64>, sc_bv<64>, sc_bv<64>, sc_bv<8>, sc_bv<8>> bfm;

    SC_HAS_PROCESS( axDst );
    std::string writeNs;
    axDst( sc_module_name n, channelBackpressure bp ) : sc_module( n ), ch( "ch", "tb", bp ), out( "out" ), bfm( "bfm" )
    {
        out( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( tb ); SC_THREAD( hdlThread );
    }
    void tb()
    {
        for (int i = 0; i < 4; i++) {
            streamInfo s; s.tdata.w = i; out->sendInfo( s, std::nullopt );
            writeNs += std::format( "{},", sc_time_stamp().value() / 1000 );
        }
    }
    void hdlThread() { stallingConsumer( clk, rst_n, hdl.tvalid, hdl.tready ); }
};

SC_MODULE( axSrc )
{
    sc_in<bool> clk, rst_n;
    srcCfg cfg;
    axi4_stream_channel<wordSt, wordSt, wordSt> ch;
    axi4_stream_in<wordSt, wordSt, wordSt> in;
    axHdl hdl;
    axi4_stream_src_bfm<wordSt, wordSt, wordSt, sc_bv<64>, sc_bv<64>, sc_bv<64>, sc_bv<8>, sc_bv<8>> bfm;
    srcRecord rec;

    SC_HAS_PROCESS( axSrc );
    axSrc( sc_module_name n, srcCfg cfg_ ) : sc_module( n ), cfg( cfg_ ), ch( "ch", "tb", cfg_.bp ), in( "in" ), bfm( "bfm" )
    {
        in( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        ch.setTimed( cfg.delayNs, cfg.delayMode );
        SC_THREAD( tb ); SC_THREAD( hdlThread );
    }
    void tb()
    {
        while (true) {
            streamInfo s;
            in->receiveInfo( s );
            rec.received.push_back( s.tdata.w );
            readerPause( cfg );
        }
    }
    void hdlThread()
    {
        hdlSource( cfg, clk, rst_n, hdl.tvalid, hdl.tready, rec, [this]( int i ) { wordSt v; v.w = i; hdl.tdata = v.sc_pack(); } );
    }
};

srcCfg delayed( int ns, timedDelayMode mode = TIMED_DELAY_FIXED_INIT ) { srcCfg c; c.delayNs = ns; c.delayMode = mode; return c; }
srcCfg gapped( channelBackpressure bp, int gapNs ) { srcCfg c; c.bp = bp; c.readGapNs = gapNs; return c; }
srcCfg comb( int ns ) { srcCfg c = delayed( ns ); c.combVld = true; return c; }
srcCfg pipelined() { srcCfg c; c.readDeltas = 3; return c; }
srcCfg multi( int ns ) { srcCfg c = delayed( ns ); c.multiCycle = true; return c; }
srcCfg honouring() { srcCfg c = gapped( BACKPRESSURE_NONE, 25 ); c.honourRdy = true; return c; }

SC_MODULE( probe )
{
    sc_clock clk;
    sc_signal<bool> rst_n, rstMid;
    rvDst rvDstNone, rvDstAllowed;
    axDst axDstNone, axDstAllowed;
    std::vector<std::unique_ptr<rvSrc>> rv;
    std::vector<std::unique_ptr<axSrc>> ax;

    SC_HAS_PROCESS( probe );
    probe( sc_module_name n )
      : sc_module( n ), clk( "clk", 10, SC_NS ),
        rvDstNone( "rvDstNone", BACKPRESSURE_NONE ), rvDstAllowed( "rvDstAllowed", BACKPRESSURE_ALLOWED ),
        axDstNone( "axDstNone", BACKPRESSURE_NONE ), axDstAllowed( "axDstAllowed", BACKPRESSURE_ALLOWED )
    {
        for (auto *m : { &rvDstNone, &rvDstAllowed }) { m->clk( clk ); m->rst_n( rst_n ); }
        for (auto *m : { &axDstNone, &axDstAllowed }) { m->clk( clk ); m->rst_n( rst_n ); }
        // Shared by both families. rv only: no-backpressure and multicycle.
        std::vector<std::pair<std::string, srcCfg>> both = {
            { "Throughput", srcCfg() }, { "Pipelined", pipelined() },
            { "AllowedGap", gapped( BACKPRESSURE_ALLOWED, 25 ) },
            { "Delay15", delayed( 15 ) }, { "Delay20", delayed( 20 ) },
            { "DelayRand", delayed( 33, TIMED_DELAY_RAND_FULL ) },
            { "Comb", comb( 0 ) }, { "CombDelay", comb( 15 ) }, { "ResetDelay", delayed( 45 ) },
            { "ResetHot", srcCfg() }, { "NoneHonour", honouring() },
        };
        for (auto &[suffix, cfg] : both) {
            rv.push_back( std::make_unique<rvSrc>( ( "rvSrc" + suffix ).c_str(), cfg ) );
            ax.push_back( std::make_unique<axSrc>( ( "axSrc" + suffix ).c_str(), cfg ) );
        }
        rv.push_back( std::make_unique<rvSrc>( "rvSrcNone", gapped( BACKPRESSURE_NONE, 0 ) ) );
        rv.push_back( std::make_unique<rvSrc>( "rvSrcNoneGap", gapped( BACKPRESSURE_NONE, 25 ) ) );
        rv.push_back( std::make_unique<rvSrc>( "rvSrcMulti", multi( 0 ) ) );
        rv.push_back( std::make_unique<rvSrc>( "rvSrcMultiDelay", multi( 15 ) ) );
        auto midReset = []( const std::string &n ) { return n.ends_with( "ResetDelay" ) || n.ends_with( "ResetHot" ); };
        for (auto &m : rv) { m->clk( clk ); m->rst_n( midReset( m->basename() ) ? rstMid : rst_n ); }
        for (auto &m : ax) { m->clk( clk ); m->rst_n( midReset( m->basename() ) ? rstMid : rst_n ); }
        SC_THREAD( run );
    }

    // rstMid repeats the boot reset, then asserts again from 75 to 95 ns.
    // ResetDelay's 45 ns write of the first beat (sampled at 40 ns) blocks
    // across it. ResetHot's 80 ns edge sees reset with vld and rdy high.
    void run()
    {
        rst_n = 0;
        rstMid = 0;
        wait( 25, SC_NS );
        rst_n = 1;
        rstMid = 1;
        wait( 50, SC_NS );
        rstMid = 0;
        wait( 20, SC_NS );
        rstMid = 1;
        wait( 2, SC_US );
        for (auto &m : rv) { m->rec.print( m->name() ); }
        for (auto &m : ax) { m->rec.print( m->name() ); }
        std::printf( "dst p.rvDstNone writes=%s\\n", rvDstNone.writeNs.c_str() );
        std::printf( "dst p.axDstNone writes=%s\\n", axDstNone.writeNs.c_str() );
        sc_stop();
    }
};

int sc_main( int, char *[] )
{
    // A BFM reads the default verbosity when it is built, as sc_main does in a real run.
    logging::GetInstance().setDefaultVerbosity( VERBOSITY_MEDIUM );
    probe p( "p" );
    sc_start();
    std::printf( "errorCode %d %s\\n", errorCode::getExitCode(), errorCode::getErrorString().c_str() );
    std::printf( "probe done\\n" );
    return 0;
}
"""

RATE_PROBE_SRC = PROBE_HEADER + """
constexpr int RATE_BEATS = 3 * bfmClockPaced::threshold;
constexpr int RELAY_BEATS = 1000;

std::uint64_t nowNs() { return sc_time_stamp().value() / 1000; }

std::string join( const std::vector<std::uint64_t> &v )
{
    std::string s;
    for (auto x : v) { s += std::format( "{},", x ); }
    return s;
}

// The two families behind one set of probe modules.
struct rvFamily {
    using chan = rdy_vld_channel<wordSt>;
    using in = rdy_vld_in<wordSt>;
    using out = rdy_vld_out<wordSt>;
    using hdl = rvHdl;
    using src = rdy_vld_src_bfm<wordSt, sc_bv<64>>;
    using dst = rdy_vld_dst_bfm<wordSt, sc_bv<64>>;
    static std::uint64_t get( in &p ) { wordSt v; p->read( v ); return v.w; }
    static bool active( in &p ) { return p->isActive(); }
    static void put( out &p, std::uint64_t w ) { wordSt v; v.w = w; p->write( v ); }
    static sc_signal<bool> &vld( hdl &h ) { return h.vld; }
    static sc_signal<bool> &rdy( hdl &h ) { return h.rdy; }
    static void setData( hdl &h, std::uint64_t w ) { wordSt v; v.w = w; h.data = v.sc_pack(); }
    static std::uint64_t data( hdl &h ) { return sc_bv<64>( h.data.read() ).to_uint64(); }
};

struct axFamily {
    using chan = axi4_stream_channel<wordSt, wordSt, wordSt>;
    using in = axi4_stream_in<wordSt, wordSt, wordSt>;
    using out = axi4_stream_out<wordSt, wordSt, wordSt>;
    using hdl = axHdl;
    using src = axi4_stream_src_bfm<wordSt, wordSt, wordSt, sc_bv<64>, sc_bv<64>, sc_bv<64>, sc_bv<8>, sc_bv<8>>;
    using dst = axi4_stream_dst_bfm<wordSt, wordSt, wordSt, sc_bv<64>, sc_bv<64>, sc_bv<64>, sc_bv<8>, sc_bv<8>>;
    static std::uint64_t get( in &p ) { streamInfo s; p->receiveInfo( s ); return s.tdata.w; }
    static bool active( in &p ) { return p->isActive(); }
    static void put( out &p, std::uint64_t w ) { streamInfo s; s.tdata.w = w; p->sendInfo( s, std::nullopt ); }
    static sc_signal<bool> &vld( hdl &h ) { return h.tvalid; }
    static sc_signal<bool> &rdy( hdl &h ) { return h.tready; }
    static void setData( hdl &h, std::uint64_t w ) { wordSt v; v.w = w; h.tdata = v.sc_pack(); }
    static std::uint64_t data( hdl &h ) { return sc_bv<64>( h.tdata.read() ).to_uint64(); }
};

// The HDL offers `count` beats back to back from a register and honours rdy.
template <typename F>
void hdlProducer( sc_in<bool> &clk, sc_in<bool> &rst_n, typename F::hdl &h, int count, std::vector<std::uint64_t> &times )
{
    int sent = 0;
    while (true) {
        wait( clk.posedge_event() );
        if (!rst_n) { F::vld( h ) = 0; continue; }
        if (F::vld( h ) && F::rdy( h )) { times.push_back( nowNs() ); sent++; }
        F::vld( h ) = sent < count;
        F::setData( h, sent );
    }
}

// The HDL raises rdy on the edge at rdyFromNs and keeps it high or, with a
// seed, drives it from a random bit on every edge.
template <typename F>
void hdlConsumer( sc_in<bool> &clk, sc_in<bool> &rst_n, typename F::hdl &h, std::uint64_t rdyFromNs, std::uint32_t seed,
                  std::vector<std::uint64_t> &times, std::vector<std::uint64_t> &vals )
{
    std::uint32_t lcg = seed;
    F::rdy( h ) = 0;
    while (true) {
        wait( clk.posedge_event() );
        if (rst_n && F::vld( h ) && F::rdy( h )) { times.push_back( nowNs() ); vals.push_back( F::data( h ) ); }
        if (seed) {
            lcg = lcg * 1664525u + 1013904223u;
            F::rdy( h ) = (lcg >> 16) & 1;
        } else {
            F::rdy( h ) = nowNs() >= rdyFromNs;
        }
    }
}

// A model reader behind a src BFM. A transactional reader calls the port
// again at once; a clock-paced one first waits for the next edge. With a
// delay of one clock period each read holds ready low for a clock before the
// handshake, and the reader calls again in the deltas of the edge that
// transferred its beat.
template <typename F>
struct srcRate : sc_module {
    sc_in<bool> clk, rst_n;
    typename F::chan ch;
    typename F::in in;
    typename F::hdl hdl;
    typename F::src bfm;
    bool paced;
    std::vector<std::uint64_t> times, recv;
    SC_HAS_PROCESS( srcRate );
    srcRate( sc_module_name n, bool paced_, int delayNs = 0 ) : sc_module( n ), ch( "ch", "tb", BACKPRESSURE_ALLOWED ), in( "in" ), bfm( "bfm" ), paced( paced_ )
    {
        in( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        ch.setTimed( delayNs, TIMED_DELAY_FIXED_INIT );
        SC_THREAD( model ); SC_THREAD( hdlThread );
    }
    void model() { while (true) { recv.push_back( F::get( in ) ); if (paced) { wait( clk.posedge_event() ); } } }
    void hdlThread() { hdlProducer<F>( clk, rst_n, hdl, RATE_BEATS, times ); }
    void print() { std::printf( "rec %s times=%s recv=%s\\n", name(), join( times ).c_str(), join( recv ).c_str() ); }
};

// A model writer behind a dst BFM, transactional or clock-paced, into an HDL
// that is always ready.
template <typename F>
struct dstRate : sc_module {
    sc_in<bool> clk, rst_n;
    typename F::chan ch;
    typename F::out out;
    typename F::hdl hdl;
    typename F::dst bfm;
    bool paced;
    std::vector<std::uint64_t> times, vals, returns;
    SC_HAS_PROCESS( dstRate );
    dstRate( sc_module_name n, bool paced_, int delayNs = 0 ) : sc_module( n ), ch( "ch", "tb", BACKPRESSURE_ALLOWED ), out( "out" ), bfm( "bfm" ), paced( paced_ )
    {
        out( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        ch.setTimed( delayNs, TIMED_DELAY_FIXED_INIT );
        SC_THREAD( model ); SC_THREAD( hdlThread );
    }
    void model()
    {
        do { wait( clk.posedge_event() ); } while (!rst_n);
        for (int i = 0; i < RATE_BEATS; i++) {
            F::put( out, i );
            returns.push_back( nowNs() );
            if (paced) { wait( clk.posedge_event() ); }
        }
    }
    void hdlThread() { hdlConsumer<F>( clk, rst_n, hdl, 0, 0, times, vals ); }
    void print() { std::printf( "rec %s times=%s recv=%s returns=%s\\n", name(), join( times ).c_str(), join( vals ).c_str(), join( returns ).c_str() ); }
};

// A transactional model that passes each beat from a src BFM to a dst BFM in
// one thread, so it comes back to its input on the edge its output write
// completes. With a seed the HDL sink is ready on a random half of the edges;
// without one it is always ready, and the model then comes back to its input
// on the first edge after each input transfer, a delta after the edge's own.
// A delay of one clock period on the input channel holds each read's ready
// low for a clock, and the read returns at its handshake edge, so the model's
// output write enters in that edge's deltas.
template <typename F>
struct relay : sc_module {
    sc_in<bool> clk, rst_n;
    typename F::chan inCh, outCh;
    typename F::in in;
    typename F::out out;
    typename F::hdl inHdl, outHdl;
    typename F::src inBfm;
    typename F::dst outBfm;
    std::vector<std::uint64_t> inTimes, times, vals;
    SC_HAS_PROCESS( relay );
    std::uint32_t seed;
    relay( sc_module_name n, std::uint32_t seed_, int delayNs = 0 ) : sc_module( n ), seed( seed_ ), inCh( "inCh", "tb", BACKPRESSURE_ALLOWED ), outCh( "outCh", "tb", BACKPRESSURE_ALLOWED ),
        in( "in" ), out( "out" ), inBfm( "inBfm" ), outBfm( "outBfm" )
    {
        inCh.setTimed( delayNs, TIMED_DELAY_FIXED_INIT );
        in( inCh ); inBfm.if_p( inCh ); inBfm.hdl_if_p( inHdl ); inBfm.clk( clk ); inBfm.rst_n( rst_n );
        out( outCh ); outBfm.if_p( outCh ); outBfm.hdl_if_p( outHdl ); outBfm.clk( clk ); outBfm.rst_n( rst_n );
        SC_THREAD( model ); SC_THREAD( producer ); SC_THREAD( consumer );
    }
    void model() { while (true) { F::put( out, F::get( in ) ); } }
    void producer() { hdlProducer<F>( clk, rst_n, inHdl, RELAY_BEATS, inTimes ); }
    void consumer() { hdlConsumer<F>( clk, rst_n, outHdl, 0, seed, times, vals ); }
    void print() { std::printf( "rec %s times=%s recv=%s\\n", name(), join( times ).c_str(), join( vals ).c_str() ); }
};

// The same relay in two threads with a channel between them, as an RTL
// output register queues one beat, into an always-ready sink.
template <typename F>
struct relayTwo : sc_module {
    sc_in<bool> clk, rst_n;
    typename F::chan inCh, outCh;
    rdy_vld_channel<wordSt> mid;
    typename F::in in;
    typename F::out out;
    rdy_vld_out<wordSt> midOut;
    rdy_vld_in<wordSt> midIn;
    typename F::hdl inHdl, outHdl;
    typename F::src inBfm;
    typename F::dst outBfm;
    std::vector<std::uint64_t> inTimes, times, vals;
    SC_HAS_PROCESS( relayTwo );
    relayTwo( sc_module_name n ) : sc_module( n ), inCh( "inCh", "tb", BACKPRESSURE_ALLOWED ), outCh( "outCh", "tb", BACKPRESSURE_ALLOWED ),
        mid( "mid", "tb", BACKPRESSURE_ALLOWED ), in( "in" ), out( "out" ), midOut( "midOut" ), midIn( "midIn" ), inBfm( "inBfm" ), outBfm( "outBfm" )
    {
        in( inCh ); inBfm.if_p( inCh ); inBfm.hdl_if_p( inHdl ); inBfm.clk( clk ); inBfm.rst_n( rst_n );
        out( outCh ); outBfm.if_p( outCh ); outBfm.hdl_if_p( outHdl ); outBfm.clk( clk ); outBfm.rst_n( rst_n );
        midOut( mid ); midIn( mid );
        SC_THREAD( input ); SC_THREAD( output ); SC_THREAD( producer ); SC_THREAD( consumer );
    }
    void input() { while (true) { wordSt v; v.w = F::get( in ); midOut->write( v ); } }
    void output() { while (true) { wordSt v; midIn->read( v ); F::put( out, v.w ); } }
    void producer() { hdlProducer<F>( clk, rst_n, inHdl, RELAY_BEATS, inTimes ); }
    void consumer() { hdlConsumer<F>( clk, rst_n, outHdl, 0, 0, times, vals ); }
    void print() { std::printf( "rec %s times=%s recv=%s\\n", name(), join( times ).c_str(), join( vals ).c_str() ); }
};

// A multicycle rdy_vld relay of one-beat bursts on a clock that changes a
// delta after the timed wake, as the gated lockstep clock_gen does. Both
// channels delay each call one clock period, so the output's writeClocked()
// returns in the timestep its delay ended, before that timestep's edge. A
// transactional relay reads again before the edge; a paced one first waits
// for the edge, which comes in the same timestep, one clock after the input
// transferred its last beat. The zero and handshake relays wait a delta, or
// write a channel with no delay that another thread reads, and so read again
// in the edge's delta without waiting on the clock: the clock-paced notice's
// documented false-positive limit.
enum { GATED_TXN, GATED_EDGE, GATED_ZERO, GATED_HANDSHAKE };
struct relayGated : sc_module {
    sc_in<bool> clk, rst_n;
    rdy_vld_channel<wordSt> inCh, outCh;
    rdy_vld_in<wordSt> in;
    rdy_vld_out<wordSt> out;
    rvHdl inHdl, outHdl;
    rvFamily::src inBfm;
    rvFamily::dst outBfm;
    int pace;
    rdy_vld_channel<wordSt> hsCh;
    rdy_vld_out<wordSt> hsOut;
    rdy_vld_in<wordSt> hsIn;
    std::vector<std::uint64_t> inTimes, times, vals;
    SC_HAS_PROCESS( relayGated );
    relayGated( sc_module_name n, int pace_ ) : sc_module( n ),
        inCh( "inCh", "tb", BACKPRESSURE_ALLOWED, "fixed_size", sizeof( wordSt ), "" ),
        outCh( "outCh", "tb", BACKPRESSURE_ALLOWED, "fixed_size", sizeof( wordSt ), "" ),
        in( "in" ), out( "out" ), inBfm( "inBfm" ), outBfm( "outBfm" ), pace( pace_ ),
        hsCh( "hsCh", "tb", BACKPRESSURE_ALLOWED ), hsOut( "hsOut" ), hsIn( "hsIn" )
    {
        hsOut( hsCh ); hsIn( hsCh ); SC_THREAD( hsReader );
        inCh.setTimed( 10, TIMED_DELAY_FIXED_INIT );
        outCh.setTimed( 10, TIMED_DELAY_FIXED_INIT );
        in( inCh ); inBfm.if_p( inCh ); inBfm.hdl_if_p( inHdl ); inBfm.clk( clk ); inBfm.rst_n( rst_n );
        out( outCh ); outBfm.if_p( outCh ); outBfm.hdl_if_p( outHdl ); outBfm.clk( clk ); outBfm.rst_n( rst_n );
        SC_THREAD( model ); SC_THREAD( producer ); SC_THREAD( consumer );
    }
    void model()
    {
        while (true) {
            wordSt v;
            in->readClocked( v );
            out->writeClocked( v );
            if (pace == GATED_EDGE) { wait( clk.posedge_event() ); }
            if (pace == GATED_ZERO) { wait( SC_ZERO_TIME ); }
            if (pace == GATED_HANDSHAKE) { hsOut->write( v ); }
        }
    }
    void hsReader() { while (true) { wordSt v; hsIn->read( v ); } }
    void producer() { hdlProducer<rvFamily>( clk, rst_n, inHdl, RELAY_BEATS, inTimes ); }
    void consumer() { hdlConsumer<rvFamily>( clk, rst_n, outHdl, 0, 0, times, vals ); }
    void print() { std::printf( "rec %s times=%s recv=%s\\n", name(), join( times ).c_str(), join( vals ).c_str() ); }
};

// A model with room for three beats behind a src BFM: an input thread that
// takes a beat and passes it on, and a worker that keeps two and stops. The
// HDL offers a beat on every edge.
template <typename F>
struct srcDepth : sc_module {
    sc_in<bool> clk, rst_n;
    typename F::chan ch;
    rdy_vld_channel<wordSt> q;
    typename F::in in;
    rdy_vld_out<wordSt> qo;
    rdy_vld_in<wordSt> qi;
    typename F::hdl hdl;
    typename F::src bfm;
    std::vector<std::uint64_t> times, recv;
    SC_HAS_PROCESS( srcDepth );
    srcDepth( sc_module_name n ) : sc_module( n ), ch( "ch", "tb", BACKPRESSURE_ALLOWED ), q( "q", "tb", BACKPRESSURE_ALLOWED ),
        in( "in" ), qo( "qo" ), qi( "qi" ), bfm( "bfm" )
    {
        in( ch ); qo( q ); qi( q ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( input ); SC_THREAD( worker ); SC_THREAD( hdlThread );
    }
    void input() { while (true) { wordSt v; v.w = F::get( in ); qo->write( v ); } }
    void worker() { for (int i = 0; i < 2; i++) { wordSt v; qi->read( v ); recv.push_back( v.w ); } }
    void hdlThread() { hdlProducer<F>( clk, rst_n, hdl, RATE_BEATS, times ); }
    void print() { std::printf( "rec %s times=%s recv=%s\\n", name(), join( times ).c_str(), join( recv ).c_str() ); }
};

// A model that writes four beats back to back behind a dst BFM, while the
// HDL holds rdy low until the 70 ns edge. With multi, the channel carries
// four-beat bursts and the model writes two of them with writeClocked().
template <typename F>
struct dstDepth : sc_module {
    sc_in<bool> clk, rst_n;
    std::unique_ptr<typename F::chan> ch;
    typename F::out out;
    typename F::hdl hdl;
    typename F::dst bfm;
    bool multi;
    std::vector<std::uint64_t> times, vals, returns;
    SC_HAS_PROCESS( dstDepth );
    dstDepth( sc_module_name n, bool multi_ ) : sc_module( n ), out( "out" ), bfm( "bfm" ), multi( multi_ )
    {
        if constexpr (std::is_same_v<F, rvFamily>) {
            if (multi) { ch = std::make_unique<typename F::chan>( "ch", "tb", BACKPRESSURE_ALLOWED, "fixed_size", 4 * sizeof( wordSt ), "" ); }
        }
        if (!ch) { ch = std::make_unique<typename F::chan>( "ch", "tb", BACKPRESSURE_ALLOWED ); }
        out( *ch ); bfm.if_p( *ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( model ); SC_THREAD( hdlThread );
    }
    void model()
    {
        do { wait( clk.posedge_event() ); } while (!rst_n);
        for (int i = 0; i < (multi ? 8 : 4); i++) {
            if constexpr (std::is_same_v<F, rvFamily>) {
                if (multi) { wordSt v; v.w = i; out->writeClocked( v ); returns.push_back( nowNs() ); continue; }
            }
            F::put( out, i );
            returns.push_back( nowNs() );
        }
    }
    void hdlThread() { hdlConsumer<F>( clk, rst_n, hdl, 70, 0, times, vals ); }
    void print() { std::printf( "rec %s times=%s recv=%s returns=%s\\n", name(), join( times ).c_str(), join( vals ).c_str(), join( returns ).c_str() ); }
};

SC_MODULE( rateProbe )
{
    sc_clock clk;
    sc_signal<bool> rst_n;
    srcRate<rvFamily> rvSrcTxn, rvSrcPaced, rvSrcDelay10;
    srcRate<axFamily> axSrcTxn, axSrcPaced, axSrcDelay10;
    dstRate<rvFamily> rvDstTxn, rvDstPaced, rvDstDelay;
    dstRate<axFamily> axDstTxn, axDstPaced, axDstDelay;
    relay<rvFamily> rvRelay, rvRelayReady, rvRelayDelay10;
    relay<axFamily> axRelay, axRelayReady, axRelayDelay10;
    relayTwo<rvFamily> rvRelayTwo;
    relayTwo<axFamily> axRelayTwo;
    srcDepth<rvFamily> rvSrcDepth;
    srcDepth<axFamily> axSrcDepth;
    dstDepth<rvFamily> rvDstDepth, rvDstMulti;
    dstDepth<axFamily> axDstDepth;
    sc_signal<bool> gatedClk;
    relayGated rvRelayGated, rvRelayGatedPaced, rvRelayGatedZero, rvRelayGatedHs;

    SC_HAS_PROCESS( rateProbe );
    rateProbe( sc_module_name n )
      : sc_module( n ), clk( "clk", 10, SC_NS ),
        rvSrcTxn( "rvSrcTxn", false ), rvSrcPaced( "rvSrcPaced", true ), axSrcTxn( "axSrcTxn", false ), axSrcPaced( "axSrcPaced", true ),
        rvDstTxn( "rvDstTxn", false ), rvDstPaced( "rvDstPaced", true ), axDstTxn( "axDstTxn", false ), axDstPaced( "axDstPaced", true ),
        rvDstDelay( "rvDstDelay", false, 15 ), axDstDelay( "axDstDelay", false, 15 ),
        rvSrcDelay10( "rvSrcDelay10", false, 10 ), axSrcDelay10( "axSrcDelay10", false, 10 ),
        rvRelayDelay10( "rvRelayDelay10", 0, 10 ), axRelayDelay10( "axRelayDelay10", 0, 10 ),
        rvRelay( "rvRelay", 7 ), axRelay( "axRelay", 7 ), rvRelayReady( "rvRelayReady", 0 ), axRelayReady( "axRelayReady", 0 ), rvRelayTwo( "rvRelayTwo" ), axRelayTwo( "axRelayTwo" ), rvSrcDepth( "rvSrcDepth" ), axSrcDepth( "axSrcDepth" ),
        rvDstDepth( "rvDstDepth", false ), rvDstMulti( "rvDstMulti", true ), axDstDepth( "axDstDepth", false ),
        rvRelayGated( "rvRelayGated", GATED_TXN ), rvRelayGatedPaced( "rvRelayGatedPaced", GATED_EDGE ),
        rvRelayGatedZero( "rvRelayGatedZero", GATED_ZERO ), rvRelayGatedHs( "rvRelayGatedHs", GATED_HANDSHAKE )
    {
        auto bind = [this]( auto &m ) { m.clk( clk ); m.rst_n( rst_n ); };
        bind( rvSrcTxn ); bind( rvSrcPaced ); bind( axSrcTxn ); bind( axSrcPaced );
        bind( rvDstTxn ); bind( rvDstPaced ); bind( axDstTxn ); bind( axDstPaced );
        bind( rvDstDelay ); bind( axDstDelay ); bind( rvRelayReady ); bind( axRelayReady );
        bind( rvSrcDelay10 ); bind( axSrcDelay10 ); bind( rvRelayDelay10 ); bind( axRelayDelay10 );
        bind( rvRelayTwo ); bind( axRelayTwo );
        bind( rvRelay ); bind( axRelay ); bind( rvSrcDepth ); bind( axSrcDepth );
        bind( rvDstDepth ); bind( rvDstMulti ); bind( axDstDepth );
        rvRelayGated.clk( gatedClk ); rvRelayGated.rst_n( rst_n );
        rvRelayGatedPaced.clk( gatedClk ); rvRelayGatedPaced.rst_n( rst_n );
        rvRelayGatedZero.clk( gatedClk ); rvRelayGatedZero.rst_n( rst_n );
        rvRelayGatedHs.clk( gatedClk ); rvRelayGatedHs.rst_n( rst_n );
        SC_THREAD( run ); SC_THREAD( gatedClock );
    }

    // In phase with clk, each change a delta after the timed wake.
    void gatedClock()
    {
        while (true) {
            wait( SC_ZERO_TIME );
            gatedClk = !gatedClk.read();
            wait( 5, SC_NS );
        }
    }

    void run()
    {
        rst_n = 0;
        wait( 25, SC_NS );
        rst_n = 1;
        wait( 50, SC_US );
        rvSrcTxn.print(); rvSrcPaced.print(); axSrcTxn.print(); axSrcPaced.print();
        rvDstTxn.print(); rvDstPaced.print(); axDstTxn.print(); axDstPaced.print();
        rvDstDelay.print(); axDstDelay.print(); rvRelayReady.print(); axRelayReady.print();
        rvSrcDelay10.print(); axSrcDelay10.print(); rvRelayDelay10.print(); axRelayDelay10.print();
        rvRelayTwo.print(); axRelayTwo.print();
        rvRelay.print(); axRelay.print(); rvSrcDepth.print(); axSrcDepth.print();
        rvDstDepth.print(); rvDstMulti.print(); axDstDepth.print();
        rvRelayGated.print(); rvRelayGatedPaced.print(); rvRelayGatedZero.print(); rvRelayGatedHs.print();
        sc_stop();
    }
};

int sc_main( int, char *[] )
{
    logging::GetInstance().setDefaultVerbosity( VERBOSITY_MEDIUM );
    rateProbe p( "p" );
    sc_start();
    std::printf( "probe done\\n" );
    return 0;
}
"""


# rvFamily and axFamily from the rate probe.
FAMILIES = RATE_PROBE_SRC[RATE_PROBE_SRC.index('// The two families'):RATE_PROBE_SRC.index('// The HDL offers `count`')]

RELEASE_PROBE_SRC = PROBE_HEADER + FAMILIES + """
constexpr int BEATS = 8;

// An HDL producer that raises vld with the first beat as reset releases at
// 25 ns, so the first edge out of reset, at 30 ns, already carries it, and
// sends the rest back to back. Reset clears vld at once, and each reset pulse
// adds 10 to the beats that follow it. On a backpressure: false channel it
// ignores rdy. waiting: the model reader waits in read() from time 0; absent:
// from 45 ns. pulse: the channel allows backpressure, the reader waits from
// 100 ns, and a reset pulse from 42 to 45 ns clears the beat the producer
// held at the 30 and 40 ns edges. swap: the channel allows backpressure, the
// BFM offers beat 0, which the producer holds at the 30 ns edge, at the
// 32.5 ns offer point, a reset pulse from 36 to 38 ns clears it, the producer
// raises beat 10 as that pulse releases, and the reader looks at the channel
// at 39 ns and then reads. late: a backpressure: false channel whose reset
// releases at 31 ns, after the 30 ns edge, with no beat; the reader enters
// read() at 36 ns, in the low phase. early: as late, but the reader enters
// read() at 32 ns, in the high phase, and the producer raises the first beat
// as reset releases, so the 40 ns edge carries it. first: as early, but the
// clock first rises at 5 ns, reset releases at 6 ns and the reader enters
// read() at 7 ns, in the high phase of the first clock, before any high phase
// has been measured; the 15 ns edge carries the first beat. The probe records
// the times, in ps, at which rdy rises.
template <typename F>
struct releaseSrc : sc_module {
    sc_in<bool> clk, rst_n;
    typename F::chan ch;
    typename F::in in;
    typename F::hdl hdl;
    typename F::src bfm;
    std::string mode;
    bool bp;
    std::vector<std::uint64_t> times, recv, rises, active;
    SC_HAS_PROCESS( releaseSrc );
    releaseSrc( sc_module_name n, const std::string &mode_ )
      : sc_module( n ), ch( "ch", "tb", mode_ == "pulse" || mode_ == "swap" ? BACKPRESSURE_ALLOWED : BACKPRESSURE_NONE ),
        in( "in" ), bfm( "bfm" ), mode( mode_ ), bp( mode_ == "pulse" || mode_ == "swap" )
    {
        in( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( model ); SC_THREAD( producer );
        SC_METHOD( rdyTrace ); sensitive << F::rdy( hdl ); dont_initialize();
    }
    void rdyTrace()
    {
        if (F::rdy( hdl ).read()) { rises.push_back( sc_time_stamp().value() ); }
    }
    void model()
    {
        if (mode == "absent") { wait( 45, SC_NS ); }
        if (mode == "pulse") { wait( 100, SC_NS ); }
        if (mode == "late") { wait( 36, SC_NS ); }
        if (mode == "early") { wait( 32, SC_NS ); }
        if (mode == "first") { wait( 7, SC_NS ); }
        if (mode == "swap") {
            wait( 39, SC_NS );
            active.push_back( F::active( in ) );
        }
        while (true) { recv.push_back( F::get( in ) ); }
    }
    void producer()
    {
        int sent = 0, resets = 0;
        F::setData( hdl, 0 );
        if (mode == "late") { return; }
        wait( rst_n.posedge_event() );
        F::vld( hdl ) = 1;
        while (true) {
            wait( clk.posedge_event() | rst_n.negedge_event() | rst_n.posedge_event() );
            if (!rst_n) {
                if (rst_n.negedge()) { resets++; }
                F::vld( hdl ) = 0;
                continue;
            }
            if (!clk.posedge()) {
                if (mode == "swap") { F::vld( hdl ) = 1; F::setData( hdl, sent + 10 * resets ); }
                continue;
            }
            if (F::vld( hdl ) && (!bp || F::rdy( hdl ))) {
                times.push_back( sc_time_stamp().value() / 1000 );
                sent++;
            }
            F::vld( hdl ) = sent < BEATS;
            F::setData( hdl, sent + 10 * resets );
        }
    }
    void print()
    {
        std::string t, r, u, a;
        for (auto v : times) { t += std::format( "{},", v ); }
        for (auto v : recv) { r += std::format( "{},", v ); }
        for (auto v : rises) { u += std::format( "{},", v ); }
        for (auto v : active) { a += std::format( "{},", v ); }
        std::printf( "rec times=%s recv=%s rises=%s active=%s\\n", t.c_str(), r.c_str(), u.c_str(), a.c_str() );
    }
};

SC_MODULE( releaseProbe )
{
    sc_clock clk;
    sc_signal<bool> rst_n;
    std::unique_ptr<releaseSrc<rvFamily>> rv;
    std::unique_ptr<releaseSrc<axFamily>> ax;
    std::string mode;

    SC_HAS_PROCESS( releaseProbe );
    releaseProbe( sc_module_name n, const std::string &scenario )
      : sc_module( n ), clk( "clk", sc_time( 10, SC_NS ), 0.5, sc_time( scenario.ends_with( "_first" ) ? 5 : 0, SC_NS ), true )
    {
        mode = scenario.substr( scenario.find( '_' ) + 1 );
        if (scenario.starts_with( "rv" )) {
            rv = std::make_unique<releaseSrc<rvFamily>>( "src", mode );
            rv->clk( clk ); rv->rst_n( rst_n );
        } else {
            ax = std::make_unique<releaseSrc<axFamily>>( "src", mode );
            ax->clk( clk ); ax->rst_n( rst_n );
        }
        SC_THREAD( run );
    }

    void run()
    {
        rst_n = 0;
        wait( mode == "first" ? 6 : mode == "late" || mode == "early" ? 31 : 25, SC_NS );
        rst_n = 1;
        if (mode == "pulse") {
            wait( 17, SC_NS );
            rst_n = 0;
            wait( 3, SC_NS );
            rst_n = 1;
        }
        if (mode == "swap") {
            wait( 11, SC_NS );
            rst_n = 0;
            wait( 2, SC_NS );
            rst_n = 1;
        }
        wait( 1, SC_US );
        if (rv) { rv->print(); } else { ax->print(); }
        sc_stop();
    }
};

int sc_main( int argc, char *argv[] )
{
    logging::GetInstance().setDefaultVerbosity( VERBOSITY_MEDIUM );
    releaseProbe p( "p", argc > 1 ? argv[1] : "" );
    sc_start();
    std::printf( "errorCode %d %s\\n", errorCode::getExitCode(), errorCode::getErrorString().c_str() );
    std::printf( "probe done\\n" );
    return 0;
}
"""

FAILURES = []
STALL = 'HDL stalled a backpressure: false interface'
LOST = 'HDL transferred a beat the BFM did not sample'
SC_STALL = 'SystemC stalled a backpressure: false producer'
BEATS = 8
IN_ORDER = list(range(BEATS))
# Reset releases at 25 ns, the BFM drives rdy from the channel on the 30 ns
# edge, and the HDL first sees it high on the 40 ns edge.
FIRST_BEAT_NS = 40
RDY_TRACE = [0, 0, 0, 0, 1, 1]
BACK_TO_BACK = [FIRST_BEAT_NS + 10 * i for i in range(BEATS)]


def check(condition, message):
    print(f"  {'PASS' if condition else 'FAIL'}: {message}")
    if not condition:
        FAILURES.append(message)


def bfmLines(output, scenario):
    return [line for line in output.splitlines() if line.startswith(f'p.{scenario}.bfm:')]


def parseRecords(output):
    def ints(s):
        return [int(v) for v in s.split(',') if v]
    return {m.group(1): {'hdl': int(m.group(2)), 'recv': ints(m.group(3)),
                         'times': ints(m.group(4)), 'rdy': ints(m.group(5))}
            for m in re.finditer(r'^src p\.(\w+) hdl=(\d+) recv=([\d,]*) times=([\d,]*) rdy=([\d,]*)$',
                                 output, re.M)}


def checkDelivered(output, records, scenario):
    rec = records.get(scenario)
    if rec is None:
        check(False, f"{scenario} printed its record")
        return None
    check(rec['hdl'] == BEATS and rec['recv'] == IN_ORDER,
          f"{scenario} delivers all {BEATS} beats in order (hdl={rec['hdl']} recv={rec['recv']})")
    check(bfmLines(output, scenario) == [], f"{scenario} logs no lost beat")
    return rec


def test_bfm_backpressure_checks():
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix='a2c_bfm_backpressure_')
    try:
        binPath = buildProbe(tmpdir, PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"BFM probe must build and link: {binPath}")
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

        # The stall starts on the second beat: edges at 50 and 60 ns.
        for scenario in ['rvDstNone', 'axDstNone']:
            check(bfmLines(output, scenario) == [f'p.{scenario}.bfm:{STALL} at 50 ns',
                                                  f'p.{scenario}.bfm:{STALL}, 2 clock edges in total'],
                  f"{scenario} warns once at the first stalled edge and reports two stalled edges")
            # The HDL takes the values at 40, 70, 80 and 90 ns, and each write
            # returns at the offer point 7.5 ns before, its first sample point,
            # printed in whole ns.
            writes = re.search(rf'^dst p\.{scenario} writes=([\d,]*)$', output, re.M)
            check(writes is not None and writes.group(1) == '32,62,72,82,',
                  f"{scenario}: each write returns at a sample point before the edge the HDL transfers its value "
                  f"(got {writes.group(1) if writes else None})")
        for scenario in ['rvDstAllowed', 'axDstAllowed']:
            check(bfmLines(output, scenario) == [], f"{scenario} stalls silently, backpressure is allowed")

        records = parseRecords(output)
        for family in ['rv', 'ax']:
            for name in ['Throughput', 'Pipelined', 'Comb']:
                rec = checkDelivered(output, records, f'{family}Src{name}')
                if rec:
                    check(rec['times'] == BACK_TO_BACK,
                          f"{family}Src{name} takes one beat per edge from {FIRST_BEAT_NS} ns (times={rec['times']})")
            rec = records.get(f'{family}SrcThroughput')
            if rec:
                check(rec['rdy'] == RDY_TRACE,
                      f"{family}SrcThroughput rdy on the edges from 0 ns is {RDY_TRACE} (got {rec['rdy']})")
            for name in ['AllowedGap', 'Delay15', 'Delay20', 'DelayRand', 'CombDelay', 'ResetDelay']:
                rec = checkDelivered(output, records, f'{family}Src{name}')
                if rec and name == 'AllowedGap':
                    # The reader is away for 25 ns after each beat and back
                    # before the third edge after it.
                    check(rec['times'] == [FIRST_BEAT_NS + 40 * i for i in range(BEATS)],
                          f"{family}SrcAllowedGap takes a beat only when the reader is back for it (times={rec['times']})")
                elif rec:
                    check(rec['times'][-1] > BACK_TO_BACK[-1],
                          f"{family}Src{name}: the HDL waits on rdy while the write blocks (last beat at {rec['times'][-1]} ns)")
            rec = records.get(f'{family}SrcResetDelay')
            if rec:
                check(all(t < 75 or t > 95 for t in rec['times']),
                      f"{family}SrcResetDelay transfers nothing during reset (times={rec['times']})")
            # The driver still delivers the beat it samples on the 80 ns reset
            # edge, and the HDL sends that beat again after reset.
            scenario = f'{family}SrcResetHot'
            rec = records.get(scenario)
            check(rec is not None and rec['hdl'] == BEATS and rec['times'][:4] == BACK_TO_BACK[:4]
                  and all(t < 75 or t > 95 for t in rec['times']),
                  f"{scenario} sends {BEATS} beats with reset over the 80 and 90 ns edges ({rec})")
            check(bfmLines(output, scenario) == [], f"{scenario} logs nothing (got {bfmLines(output, scenario)})")
        checkDelivered(output, records, 'rvSrcNone')
        rec = checkDelivered(output, records, 'rvSrcMulti')
        if rec:
            check(rec['times'] == BACK_TO_BACK, f"rvSrcMulti takes one beat per edge (times={rec['times']})")
        rec = checkDelivered(output, records, 'rvSrcMultiDelay')
        if rec:
            # Beats inside a transaction carry no delay, so only beats 3 and 7 wait.
            gaps = [b - a for a, b in zip(rec['times'], rec['times'][1:])]
            check(gaps[:3] == [10, 10, 10] and gaps[3] > 10,
                  f"rvSrcMultiDelay waits only after the transaction border beat (gaps={gaps})")

        # The HDL ignores rdy on a no-backpressure channel. The reader is away
        # after the 40 ns beat, so rdy is low on the 50 ns edge.
        rec = records.get('rvSrcNoneGap', {'hdl': 0, 'recv': []})
        hdl, received = rec['hdl'], len(rec['recv'])
        lines = bfmLines(output, 'rvSrcNoneGap')
        check(hdl == BEATS and received < hdl, f"rvSrcNoneGap loses beats (hdl={hdl} received={received})")
        check(lines == [f'p.rvSrcNoneGap.bfm:{SC_STALL} at 50 ns',
                        f'p.rvSrcNoneGap.bfm:{SC_STALL}, {hdl - received} clock edges in total'],
              f"rvSrcNoneGap warns of the SystemC stall at 50 ns and counts {hdl - received} stalled edges, "
              f"one per lost beat, with no lost-beat warning (got {lines})")

        # The stall checks are the probe's only checks that fail the run.
        code = re.search(r'^errorCode (-?\d+) (.*)$', output, re.M)
        check(code is not None and code.group(1) == '1' and SC_STALL in code.group(2),
              f"a SystemC stall sets exit status 1 with its message (got {code.group(0) if code else None})")

        # The HDL honours rdy on a no-backpressure channel, so the slow reader
        # stalls it from the 50 ns edge but loses nothing.
        for family in ['rv', 'ax']:
            scenario = f'{family}SrcNoneHonour'
            rec = records.get(scenario)
            lines = bfmLines(output, scenario)
            check(rec is not None and rec['hdl'] == BEATS and rec['recv'] == IN_ORDER,
                  f"{scenario} delivers all {BEATS} beats in order ({rec})")
            check(not any(LOST in line for line in lines), f"{scenario} logs no lost beat (got {lines})")
            check(len(lines) == 2 and lines[0] == f'p.{scenario}.bfm:{SC_STALL} at 50 ns'
                  and lines[1].startswith(f'p.{scenario}.bfm:{SC_STALL}, '),
                  f"{scenario} warns that SystemC stalled the producer, first at 50 ns (got {lines})")
        if len(FAILURES) > before:
            print(output)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


PACED = 'the model came back exactly one clock after each of'
DELAYED_NOTICE = 'Under --delay this can also be a model whose next call follows its delayed write in the same delta'
THRESHOLD = 32
RATE_BEATS = 3 * THRESHOLD
RELAY_BEATS = 1000


def parseRateRecords(output):
    def ints(s):
        return [int(v) for v in s.split(',') if v]
    return {m.group(1): {k: ints(v) for k, v in re.findall(r'(\w+)=([\d,]*)', m.group(2))}
            for m in re.finditer(r'^rec p\.(\w+) (.*)$', output, re.M)}


def gaps(times):
    return sorted({b - a for a, b in zip(times, times[1:])})


def returnsBefore(rec):
    # A write that returns at a sample point lands in the clock before the
    # edge that takes its value.
    times, returns = rec.get('times', []), rec.get('returns', [])
    return len(times) == len(returns) and all(t - 10 < r < t for t, r in zip(times, returns))


def pacedLines(output, scenario):
    return [line for line in output.splitlines() if line.startswith(f'p.{scenario}.') and PACED in line]


def test_bfm_model_rates():
    """A BFM moves one beat per clock for a transactional model and holds no beat of its own.

    - a transactional model reader or writer moves a beat on every edge, and
      no notice is logged;
    - a model reader that waits on the clock between reads moves one beat per
      two clocks, and the src BFM logs one notice that names the port and
      tells the user to remove the wait from the model. A writer that waits
      on the clock between writes still moves one beat per clock behind a dst
      BFM, whose write() returned before the edge, and logs nothing;
    - a transactional writer whose channel delays each write 15 ns, past the
      next sample point, moves one beat per two clocks and logs no notice;
    - a delay of one clock period on a src BFM's channel holds each read's
      ready low for a clock before the handshake. Neither a transactional
      reader behind it nor a relay fed by it logs a notice;
    - on a clock that changes a delta after the timed wake, a multicycle
      relay whose output delays each write one clock period gets its
      writeClocked() back before that timestep's edge. A transactional relay
      reads again before the edge and logs no notice; one that waits on the
      edge first comes back one clock after each input transfer, and its src
      BFM logs one notice, worded for a delayed channel: it says the model
      may be clock-paced and claims no rate. A relay that instead waits a
      delta, or writes a channel with no delay, before it reads again also
      reads in the edge's delta and gets the same notice: the documented
      false-positive limit;
    - a transactional model between a src BFM and a dst BFM, with a sink that
      is ready on a random half of the edges or always ready, logs no notice
      on either port. Into the always-ready sink it moves one beat per clock,
      in one thread as in two threads with a channel between them;
    - a model with room for three beats behind a src BFM is handed exactly
      three, and a dst write() returns at a sample point before the edge
      the HDL takes its value;
    - a multicycle rdy_vld dst BFM takes a burst from the model when the first
      beat goes on the pins, so the model's last writeClocked() of the burst
      returns before the HDL takes any of it.
    """
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix='a2c_bfm_rates_')
    try:
        binPath = buildProbe(tmpdir, RATE_PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"rate probe must build and link: {binPath}")
            return
        try:
            run = subprocess.run([binPath], capture_output=True, text=True, timeout=60,
                                 env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
        except subprocess.TimeoutExpired:
            check(False, "rate probe finishes within 60 s")
            return
        output = run.stdout + run.stderr
        before = len(FAILURES)
        check(run.returncode == 0 and 'probe done' in output, f"rate probe runs to completion (status {run.returncode})")
        records = parseRateRecords(output)
        inOrder = list(range(RATE_BEATS))
        for family in ['rv', 'ax']:
            for side, pace, gap in [('Src', 'Txn', 10), ('Src', 'Paced', 20), ('Dst', 'Txn', 10), ('Dst', 'Paced', 10)]:
                scenario = f'{family}{side}{pace}'
                rec = records.get(scenario, {})
                check(rec.get('recv') == inOrder, f"{scenario} moves all {RATE_BEATS} beats in order")
                check(gaps(rec.get('times', [])) == [gap],
                      f"{scenario} moves one beat per {gap // 10} clock(s) (gaps {gaps(rec.get('times', []))})")
                if side == 'Dst':
                    check(returnsBefore(rec),
                          f"{scenario}: each write() returns in the clock before the edge the HDL takes its value")
                lines = pacedLines(output, scenario)
                if gap == 10:
                    check(lines == [], f"{scenario} logs no clock-paced notice (got {lines})")
                else:
                    check(len(lines) == 1 and lines[0].startswith(f'p.{scenario}.bfm:port p.{scenario}.ch')
                          and f'{PACED} {THRESHOLD} transfers in a row' in lines[0]
                          and 'one beat per two clocks' in lines[0]
                          and 'remove the wait from the model' in lines[0],
                          f"{scenario} logs one notice naming its port (got {lines})")

            # The write is stamped before its delay, so the writer is not
            # seen as one that waits on the clock.
            scenario = f'{family}DstDelay'
            rec = records.get(scenario, {})
            check(rec.get('recv') == inOrder and gaps(rec.get('times', [])) == [20],
                  f"{scenario}: a transactional writer with a fixed 15 ns delay moves one beat per two clocks "
                  f"(gaps {gaps(rec.get('times', []))})")
            check(pacedLines(output, scenario) == [],
                  f"{scenario} logs no clock-paced notice (got {pacedLines(output, scenario)})")

            for scenario, beats in [(f'{family}SrcDelay10', RATE_BEATS), (f'{family}RelayDelay10', RELAY_BEATS)]:
                rec = records.get(scenario, {})
                check(rec.get('recv') == list(range(beats)),
                      f"{scenario}: a transactional model behind a 10 ns delay moves all {beats} beats in order")
                check(pacedLines(output, scenario) == [],
                      f"{scenario}: a call that a delay ending on an edge put there logs no clock-paced notice "
                      f"(got {pacedLines(output, scenario)})")

            scenario = f'{family}Relay'
            rec = records.get(scenario, {})
            check(rec.get('recv') == list(range(RELAY_BEATS)), f"{scenario} moves all {RELAY_BEATS} beats in order")
            check(pacedLines(output, scenario) == [],
                  f"{scenario}: a transactional model held up by a randomly ready peer logs no notice "
                  f"(got {pacedLines(output, scenario)})")

            # The output's write returns at a sample point, so the model is
            # back at its input before the falling edge and both ports move a
            # beat on every edge.
            scenario = f'{family}RelayReady'
            rec = records.get(scenario, {})
            check(rec.get('recv') == list(range(RELAY_BEATS)) and gaps(rec.get('times', [])) == [10],
                  f"{scenario}: a one-thread relay into an always-ready sink moves one beat per clock "
                  f"(gaps {gaps(rec.get('times', []))})")
            check(pacedLines(output, scenario) == [],
                  f"{scenario} logs no clock-paced notice on either port (got {pacedLines(output, scenario)})")

            scenario = f'{family}RelayTwo'
            rec = records.get(scenario, {})
            check(rec.get('recv') == list(range(RELAY_BEATS)) and gaps(rec.get('times', [])) == [10],
                  f"{scenario}: the relay in two threads with a channel between moves one beat per clock "
                  f"(gaps {gaps(rec.get('times', []))})")
            check(pacedLines(output, scenario) == [],
                  f"{scenario} logs no clock-paced notice (got {pacedLines(output, scenario)})")

            scenario = f'{family}SrcDepth'
            rec = records.get(scenario, {})
            check(len(rec.get('times', [])) == 3 and rec.get('recv') == [0, 1],
                  f"{scenario}: the HDL hands exactly three beats to a model with room for three "
                  f"(handed {len(rec.get('times', []))}, worker kept {rec.get('recv')})")

            scenario = f'{family}DstDepth'
            rec = records.get(scenario, {})
            check(rec.get('times') == [80, 90, 100, 110] and rec.get('recv') == [0, 1, 2, 3] and returnsBefore(rec),
                  f"{scenario}: write(0) returns before 80 ns, the edge the HDL takes it, and each later write "
                  f"before its own edge ({rec})")

        rec = records.get('rvDstMulti', {})
        check(rec.get('times') == list(range(80, 160, 10)) and rec.get('recv') == list(range(8)),
              f"rvDstMulti: the HDL takes both bursts in order from 80 ns ({rec})")
        returns = rec.get('returns', [])
        # writeClocked() returns at once for a beat inside a burst and blocks
        # only on the beat that completes one.
        check(returns == [30] * 7 + [110],
              f"rvDstMulti: the first burst leaves the model at 30 ns, before the HDL takes its first beat at "
              f"80 ns, and the second on the 110 ns edge, when the HDL has taken the first (returns {returns})")
        check(pacedLines(output, 'rvDstMulti') == [], "rvDstMulti logs no clock-paced notice")
        rec = records.get('rvRelayGated', {})
        check(rec.get('recv') == list(range(RELAY_BEATS)),
              f"rvRelayGated: a transactional relay on a gated clock moves all {RELAY_BEATS} beats in order")
        check(pacedLines(output, 'rvRelayGated') == [],
              f"rvRelayGated: a read made before the edge, after a delayed write returned in that timestep, "
              f"logs no clock-paced notice (got {pacedLines(output, 'rvRelayGated')})")
        lines = pacedLines(output, 'rvRelayGatedPaced')
        check(len(lines) == 1 and lines[0].startswith('p.rvRelayGatedPaced.inBfm:port p.rvRelayGatedPaced.inCh')
              and f'{PACED} {THRESHOLD} transfers in a row' in lines[0] and DELAYED_NOTICE in lines[0],
              f"rvRelayGatedPaced: a relay that waits on the edge after its delayed write returned logs one "
              f"notice naming its input port, worded for a delayed channel (got {lines})")
        for scenario, how in (('rvRelayGatedZero', 'waits a delta'), ('rvRelayGatedHs', 'writes an untimed channel')):
            rec = records.get(scenario, {})
            check(rec.get('recv') == list(range(RELAY_BEATS)),
                  f"{scenario}: a relay that {how} after its delayed write moves all {RELAY_BEATS} beats in order")
            # The documented false-positive limit of the clock-paced notice: the
            # relay never waits on the clock, but its next read lands in the
            # gated edge's delta, as a clock-paced relay's would. Its channel
            # has a delay, so the notice says the model may be clock-paced.
            lines = pacedLines(output, scenario)
            check(len(lines) == 1 and lines[0].startswith(f'p.{scenario}.inBfm:port p.{scenario}.inCh')
                  and DELAYED_NOTICE in lines[0] and 'one beat per two clocks' not in lines[0],
                  f"{scenario}: a relay that {how} after its delayed write, and so reads again in the delta of "
                  f"the edge, logs the delayed-channel notice once, claiming no rate (got {lines})")
        if len(FAILURES) > before:
            print(output)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


LOST_PROBE_SRC = PROBE_HEADER + """
// The HDL stand-in sends back to back, honours rdy and updates its outputs
// 1 ns after the edge. The src BFM spends the channel's delay in the model's
// read(), with ready low, before the handshake. A second process stands for
// a broken driver: from 5 ns after the first transfer it holds rdy high over
// four edges while the BFM's ready is low. The BFM takes the beats of the
// first two forced edges and blocks in its write until the model's delayed
// read() raises ready. The second of those delays ends in the timestep of
// the third forced edge, and the write returns in a later delta than that
// edge, so the HDL transfers a beat the BFM never samples. The BFM samples
// the next beat, on the fourth forced edge.
//
// This kernel runs a method before a thread woken in the same delta. The
// probe holds the BFM's edge method back one delta, so the driver thread
// samples each edge before the monitor counts it, an order IEEE 1666 allows.
SC_MODULE( lostProbe )
{
    sc_clock clk;
    sc_signal<bool> rst_n;
    rdy_vld_channel<wordSt> ch;
    rdy_vld_in<wordSt> in;
    rvHdl hdl;
    rdy_vld_src_bfm<wordSt, sc_bv<64>> bfm;
    int hdlBeats = 0;
    std::uint64_t lostNs = 0;

    SC_HAS_PROCESS( lostProbe );
    lostProbe( sc_module_name n )
      : sc_module( n ), clk( "clk", 10, SC_NS ), ch( "ch", "tb", BACKPRESSURE_ALLOWED ), in( "in" ), bfm( "bfm" )
    {
        in( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        ch.setTimed( 15, TIMED_DELAY_FIXED_INIT );
        SC_THREAD( run ); SC_THREAD( reader ); SC_THREAD( producer ); SC_THREAD( forceRdy ); SC_THREAD( reorder );
    }
    static sc_process_handle findEdgeMethod( const std::vector<sc_object *> &objs )
    {
        for (sc_object *o : objs) {
            if (std::string( o->kind() ) == "sc_method_process" && std::string( o->basename() ).starts_with( "bfmEdgeHubRise" )) {
                return sc_process_handle( o );
            }
            sc_process_handle h = findEdgeMethod( o->get_child_objects() );
            if (h.valid()) { return h; }
        }
        return sc_process_handle();
    }
    void reorder()
    {
        sc_process_handle edge = findEdgeMethod( sc_get_top_level_objects() );
        sc_assert( edge.valid() );
        edge.suspend();
        while (true) {
            wait( clk.posedge_event() );
            wait( SC_ZERO_TIME );
            edge.resume();
            wait( SC_ZERO_TIME );
            edge.suspend();
        }
    }
    void reader()
    {
        while (true) { wordSt v; in->read( v ); }
    }
    void producer()
    {
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) { hdl.vld = 0; continue; }
            if (hdl.vld && hdl.rdy) { hdlBeats++; }
            wait( 1, SC_NS );
            hdl.vld = hdlBeats < 8;
            wordSt v; v.w = hdlBeats; hdl.data = v.sc_pack();
        }
    }
    void forceRdy()
    {
        do { wait( clk.posedge_event() ); } while (!(rst_n && hdl.vld && hdl.rdy));
        wait( 5, SC_NS );
        hdl.rdy = 1;
        for (int forced = 0; forced < 3; forced++) { wait( clk.posedge_event() ); }
        lostNs = sc_time_stamp().value() / 1000;
        wait( clk.posedge_event() );
        wait( 1, SC_NS );
        hdl.rdy = 0;
    }
    void run()
    {
        rst_n = 0;
        wait( 25, SC_NS );
        rst_n = 1;
        wait( 1, SC_US );
        std::printf( "lost at %llu ns\\n", (unsigned long long)lostNs );
        sc_stop();
    }
};

int sc_main( int, char *[] )
{
    logging::GetInstance().setDefaultVerbosity( VERBOSITY_MEDIUM );
    lostProbe p( "p" );
    sc_start();
    std::printf( "probe done\\n" );
    return 0;
}
"""


def test_bfm_lost_beat_edge():
    # The probe writes rdy from two processes, so SystemC checks only for two
    # writes in one delta.
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix='a2c_bfm_lost_beat_')
    try:
        binPath = buildProbe(tmpdir, LOST_PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"lost-beat probe must build and link: {binPath}")
            return
        try:
            run = subprocess.run([binPath], capture_output=True, text=True, timeout=60,
                                 env=dict(os.environ, LD_LIBRARY_PATH=scLibdir, SC_SIGNAL_WRITE_CHECK='CONFLICT'))
        except subprocess.TimeoutExpired:
            check(False, "lost-beat probe finishes within 60 s")
            return
        output = run.stdout + run.stderr
        before = len(FAILURES)
        check(run.returncode == 0 and 'probe done' in output, f"lost-beat probe runs to completion (status {run.returncode})")
        lost = re.search(r'^lost at (\d+) ns$', output, re.M)
        edge = lost.group(1) if lost else None
        lines = [line for line in output.splitlines() if line.startswith('p.bfm:')]
        check(lines == [f'p.bfm:{LOST} at {edge} ns', f'p.bfm:{LOST}, 1 beats in total'],
              f"rdy_vld src BFM reports the beat lost on the {edge} ns edge, once (got {lines})")
        if len(FAILURES) > before:
            print(output)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def test_bfm_release_edge():
    """A src BFM at reset edges: a backpressure: false lane takes a beat at the
    first edge out of reset, and a reset pulse between edges clears a held beat.

    The HDL producer raises vld with its first beat as reset releases, so the
    first edge out of reset carries it, and ignores rdy from then on:

    - with a model reader already waiting in read(), rdy is high at that edge,
      so the BFM takes every beat, in order, from that edge on, logs nothing
      and leaves the exit status unset;
    - with the reader absent until after the second edge, the BFM logs
      `SystemC stalled a backpressure: false producer` at that first edge and
      the run fails with that message.

    On a channel that allows backpressure, a beat the HDL held at an edge with
    rdy low and that an asynchronous reset pulse clears before the next edge
    is no break: the BFM logs nothing, takes every beat once the reader comes
    and leaves the exit status unset. If the BFM had offered that beat, the
    pulse withdraws the offer: isActive() is false after it, and the reader
    gets the beat the HDL raises after the pulse.

    On a backpressure: false lane whose reset releases after an edge, a
    reader that enters read() in the following low phase does not move rdy
    before the next rising edge; rdy rises one step after it. One that enters
    read() in the high phase raises rdy at once, also in the first clock,
    before any high phase has been measured.
    """
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix='a2c_bfm_release_')
    try:
        binPath = buildProbe(tmpdir, RELEASE_PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"release probe must build and link: {binPath}")
            return
        for family in ['rv', 'ax']:
            for case in ['waiting', 'absent', 'pulse', 'swap', 'late', 'early', 'first']:
                scenario = f'{family}_{case}'
                try:
                    run = subprocess.run([binPath, scenario], capture_output=True, text=True, timeout=60,
                                         env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
                except subprocess.TimeoutExpired:
                    check(False, f"{scenario}: release probe finishes within 60 s")
                    continue
                output = run.stdout + run.stderr
                before = len(FAILURES)
                check(run.returncode == 0 and 'probe done' in output,
                      f"{scenario}: release probe runs to completion (status {run.returncode})")
                rec = parseRateRecords(output.replace('rec times=', 'rec p.src times=')).get('src', {})
                lines = bfmLines(output, 'src')
                code = re.search(r'^errorCode (-?\d+) (.*)$', output, re.M)
                if case == 'waiting':
                    # The producer ignores rdy on this lane, so only what the
                    # model received shows whether the BFM took each beat.
                    check(rec.get('recv') == IN_ORDER,
                          f"{scenario}: the BFM takes every beat from the 30 ns edge on, in order ({rec})")
                    check(lines == [], f"{scenario}: the BFM logs nothing (got {lines})")
                    check(code is not None and code.group(1) == '-1',
                          f"{scenario}: the exit status stays unset (got {code.group(0) if code else None})")
                elif case == 'swap':
                    check(rec.get('active') == [0],
                          f"{scenario}: after the reset pulse the channel shows no beat at 39 ns ({rec})")
                    check(rec.get('recv') == [10 + i for i in range(BEATS)],
                          f"{scenario}: the reader gets beat 10 and the rest, never beat 0 ({rec})")
                    check(lines == [], f"{scenario}: the BFM logs nothing (got {lines})")
                    check(code is not None and code.group(1) == '-1',
                          f"{scenario}: the exit status stays unset (got {code.group(0) if code else None})")
                elif case == 'late':
                    check(rec.get('rises', [None])[0] == 40001,
                          f"{scenario}: rdy rises one step after the 40 ns edge, not in the low phase ({rec})")
                    check(lines == [], f"{scenario}: the BFM logs nothing (got {lines})")
                elif case == 'early':
                    check(rec.get('rises', [None])[0] == 32000,
                          f"{scenario}: rdy rises as the reader enters read() at 32 ns, in the high phase ({rec})")
                    check(rec.get('recv') == IN_ORDER,
                          f"{scenario}: the BFM takes every beat from the 40 ns edge on, in order ({rec})")
                    check(lines == [], f"{scenario}: the BFM logs nothing (got {lines})")
                    check(code is not None and code.group(1) == '-1',
                          f"{scenario}: the exit status stays unset (got {code.group(0) if code else None})")
                elif case == 'first':
                    check(rec.get('rises', [None])[0] == 7000,
                          f"{scenario}: rdy rises as the reader enters read() at 7 ns, in the first high phase, "
                          f"before any high phase has been measured ({rec})")
                    check(rec.get('recv') == IN_ORDER,
                          f"{scenario}: the BFM takes every beat from the 15 ns edge on, in order ({rec})")
                    check(lines == [], f"{scenario}: the BFM logs nothing (got {lines})")
                    check(code is not None and code.group(1) == '-1',
                          f"{scenario}: the exit status stays unset (got {code.group(0) if code else None})")
                elif case == 'pulse':
                    check(rec.get('recv') == [10 + i for i in range(BEATS)],
                          f"{scenario}: the BFM takes every beat once the reader comes, in order ({rec})")
                    check(lines == [], f"{scenario}: the BFM logs nothing (got {lines})")
                    check(code is not None and code.group(1) == '-1',
                          f"{scenario}: the exit status stays unset (got {code.group(0) if code else None})")
                else:
                    check(lines[:1] == [f'p.src.bfm:{SC_STALL} at 30 ns'],
                          f"{scenario}: the BFM logs the SystemC stall at the 30 ns edge (got {lines})")
                    check(code is not None and code.group(1) == '1'
                          and code.group(2) == f'p.src.bfm:{SC_STALL} at 30 ns',
                          f"{scenario}: the run fails with the stall's message (got {code.group(0) if code else None})")
                if len(FAILURES) > before:
                    print(output)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    test_bfm_backpressure_checks()
    test_bfm_model_rates()
    test_bfm_lost_beat_edge()
    test_bfm_release_edge()
    if FAILURES:
        print(f"\n  SOME TESTS FAILED ({len(FAILURES)})")
        sys.exit(1)
    print("\n  ALL TESTS PASSED!")
    sys.exit(0)
