// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
//
// HDL BFM harness for the port thunkers. Driven by
// unittest/test_thunker_bfm_runtime.py.
//
// A co-simulation run replaces a thunked child instance with its Verilated RTL,
// and the wrapper binds the child's port to a BFM. Each harness here builds that
// topology without Verilator: a parent model on one side of the thunker, the
// real BFM bound to the child port, and an SC_METHOD on the BFM's HDL pins that
// plays the RTL, clocked on the rising edge with a ready or wait pattern. The
// BFM finds the thunker's adapter behind its port and switches it to relay
// mode, and transactions run end to end in both directions and in every
// construction shape.
//
// Every value is checked where it lands, and the counts after sc_start()
// returns, so a dropped or duplicated transaction fails.

#include "systemc.h"
#include "bitTwiddling.h"
#include "rdy_vld_port_thunker.h"
#include "rdy_vld_bfm.h"
#include "axi4_stream_port_thunker.h"
#include "axi4_stream_bfm.h"
#include "apb_port_thunker.h"
#include "apb_bfm.h"
#include <optional>
#include <cstdint>
#include <cstdio>
#include <deque>

static constexpr std::uint32_t PAYLOAD_MASK = 0xFFFFu;
#define A2C_BFM_PAYLOAD( NAME )                                                 \
    struct NAME                                                                 \
    {                                                                           \
        using _packedSt = std::uint32_t;                                        \
        static constexpr unsigned _bitWidth = 16;                               \
        static constexpr unsigned _byteWidth = sizeof( _packedSt );             \
        void pack( _packedSt& v ) const { v = value & PAYLOAD_MASK; }           \
        void unpack( const _packedSt& v ) { value = v & PAYLOAD_MASK; }         \
        sc_bv<16> sc_pack( void ) const { return sc_bv<16>( value ); }          \
        void sc_unpack( const sc_bv<16>& v ) { value = v.to_uint(); }           \
        static const char* getValueType() { return ""; }                        \
        std::uint64_t getStructValue() const { return value; }                  \
        std::uint64_t _getAddress() const { return value; }                     \
        std::uint64_t _getData() const { return value; }                        \
        std::string prt( bool = false ) const { return #NAME; }                 \
        std::uint32_t value = 0;                                                \
    }

// Two declarations of one 16-bit payload, so the thunker converts between them.
A2C_BFM_PAYLOAD( bfmASt );
A2C_BFM_PAYLOAD( bfmBSt );

static int g_checks = 0, g_failures = 0;
static void expectEqual( const std::string& what, std::uint64_t got, std::uint64_t want )
{
    ++g_checks;
    if (got != want) { ++g_failures; std::printf( "FAIL %s: got 0x%llx want 0x%llx\n", what.c_str(), (unsigned long long)got, (unsigned long long)want ); }
}
static std::uint32_t dataVal( int i ) { return 0xA500u + i; }
static const int N = 8;
// The RTL's ready, or its wait states, follow this pattern, so the BFM sees
// back-to-back transfers and stalls.
static bool hdlReady( int cycle ) { return cycle % 3 != 1; }

// The clock and reset every harness shares.
struct clockReset
{
    sc_core::sc_clock clk{ "clk", 10, sc_core::SC_NS };
    sc_core::sc_signal<bool> rst_n{ "rst_n", false };
};
static clockReset* g_cr = nullptr;

// rdy_vld consumer child: the parent model writes, the dst BFM shows each beat
// on the pins and the RTL takes it. Port selects a parent port bound to the
// channel.
template <bool Port>
struct rdyVldIn : sc_core::sc_module
{
    rdy_vld_channel<bfmASt> ch; rdy_vld_in<bfmASt> upPort; rdy_vld_in<bfmBSt> child;
    rdy_vld_port_thunker<bfmASt, bfmBSt> th;
    rdy_vld_hdl_if<sc_bv<16>> pins; rdy_vld_dst_bfm<bfmBSt, sc_bv<16>> bfm;
    std::string label; int beats = 0, cycle = 0;
    template <bool P = Port> auto& up() { if constexpr (P) return upPort; else return static_cast<rdy_vld_in_if<bfmASt>&>( ch ); }
    SC_HAS_PROCESS( rdyVldIn );
    rdyVldIn( sc_core::sc_module_name n ) : sc_core::sc_module( n ), ch( "ch", "tb", BACKPRESSURE_ALLOWED ), upPort( "upPort" ), child( "child" ),
        th( "th", up(), child, "tb", BACKPRESSURE_ALLOWED ), bfm( "bfm" ), label( name() )
    {
        upPort( ch ); bfm.if_p( child ); bfm.hdl_if_p( pins ); bfm.clk( g_cr->clk ); bfm.rst_n( g_cr->rst_n );
        SC_THREAD( drive ); SC_METHOD( hdl ); sensitive << g_cr->clk.posedge_event(); dont_initialize();
    }
    void drive() { for (int i = 0; i < N; ++i) { bfmASt v; v.value = dataVal( i ); ch.write( v ); } }
    void hdl()
    {
        if (g_cr->rst_n.read() && pins.vld.read() && pins.rdy.read()) {
            expectEqual( label + " data", pins.data.read().to_uint(), dataVal( beats ) ); ++beats;
        }
        pins.rdy = hdlReady( cycle++ );
    }
};

// rdy_vld producer child: the RTL drives beats, the src BFM writes them to the
// child port and the parent model reads them.
template <bool Port>
struct rdyVldOut : sc_core::sc_module
{
    rdy_vld_channel<bfmASt> ch; rdy_vld_out<bfmASt> upPort; rdy_vld_out<bfmBSt> child;
    rdy_vld_port_thunker<bfmASt, bfmBSt> th;
    rdy_vld_hdl_if<sc_bv<16>> pins; rdy_vld_src_bfm<bfmBSt, sc_bv<16>> bfm;
    std::string label; int beats = 0, sent = 0, cycle = 0;
    template <bool P = Port> auto& up() { if constexpr (P) return upPort; else return static_cast<rdy_vld_out_if<bfmASt>&>( ch ); }
    SC_HAS_PROCESS( rdyVldOut );
    rdyVldOut( sc_core::sc_module_name n ) : sc_core::sc_module( n ), ch( "ch", "tb", BACKPRESSURE_ALLOWED ), upPort( "upPort" ), child( "child" ),
        th( "th", up(), child, "tb", BACKPRESSURE_ALLOWED ), bfm( "bfm" ), label( name() )
    {
        upPort( ch ); bfm.if_p( child ); bfm.hdl_if_p( pins ); bfm.clk( g_cr->clk ); bfm.rst_n( g_cr->rst_n );
        SC_THREAD( sink ); SC_METHOD( hdl ); sensitive << g_cr->clk.posedge_event(); dont_initialize();
    }
    void sink() { for (;;) { bfmASt v; ch.read( v ); expectEqual( label + " data", v.value, dataVal( beats ) ); ++beats; } }
    void hdl()
    {
        if (!g_cr->rst_n.read()) { return; }
        if (pins.vld.read() && pins.rdy.read()) { ++sent; }
        const bool vld = sent < N && hdlReady( cycle++ );
        pins.vld = vld;
        pins.data = sc_bv<16>( vld ? dataVal( sent ) : 0 );
    }
};

// rdy_vld single-beat model child on a multicycle parent channel of 4-beat
// fixed_size bursts. The adapter switches to relay mode on its first call, and
// the relay splits each burst into beats for a consumer child and packs a
// producer child's beats into bursts.
static constexpr int MC_BEATS = 4;
struct rdyVldMulticycleIn : sc_core::sc_module
{
    rdy_vld_channel<bfmASt> ch; rdy_vld_in<bfmBSt> child; rdy_vld_port_thunker<bfmASt, bfmBSt> th;
    std::string label; int beats = 0;
    SC_HAS_PROCESS( rdyVldMulticycleIn );
    rdyVldMulticycleIn( sc_core::sc_module_name n ) : sc_core::sc_module( n ),
        ch( "ch", "tb", BACKPRESSURE_ALLOWED, "fixed_size", MC_BEATS * sizeof( bfmASt ), "" ), child( "child" ),
        th( "th", static_cast<rdy_vld_in_if<bfmASt>&>( ch ), child, "tb", BACKPRESSURE_ALLOWED ), label( name() )
    {
        SC_THREAD( burstWriter ); SC_THREAD( beatReader );
    }
    void burstWriter()
    {
        for (int k = 0; k < N / MC_BEATS; ++k) {
            bfmASt* buf = (bfmASt*)ch.getWritePtr();
            for (int b = 0; b < MC_BEATS; ++b) { buf[b].value = dataVal( k * MC_BEATS + b ); }
            ch.write( buf[0] );
        }
    }
    void beatReader() { for (;;) { bfmBSt v; child->read( v ); expectEqual( label + " beat", v.value, dataVal( beats ) ); ++beats; } }
};

struct rdyVldMulticycleOut : sc_core::sc_module
{
    rdy_vld_channel<bfmASt> ch; rdy_vld_out<bfmBSt> child; rdy_vld_port_thunker<bfmASt, bfmBSt> th;
    std::string label; int beats = 0;
    SC_HAS_PROCESS( rdyVldMulticycleOut );
    rdyVldMulticycleOut( sc_core::sc_module_name n ) : sc_core::sc_module( n ),
        ch( "ch", "tb", BACKPRESSURE_ALLOWED, "fixed_size", MC_BEATS * sizeof( bfmASt ), "" ), child( "child" ),
        th( "th", static_cast<rdy_vld_out_if<bfmASt>&>( ch ), child, "tb", BACKPRESSURE_ALLOWED ), label( name() )
    {
        SC_THREAD( beatWriter ); SC_THREAD( burstReader );
    }
    void beatWriter() { for (int i = 0; i < N; ++i) { bfmBSt v; v.value = dataVal( i ); child->write( v ); } }
    void burstReader()
    {
        for (;;) {
            bfmASt head; ch.read( head );
            const bfmASt* buf = (const bfmASt*)ch.getReadPtr();
            expectEqual( label + " burst bytes", ch.getReadBufferSize(), MC_BEATS * sizeof( bfmASt ) );
            for (int b = 0; b < MC_BEATS; ++b) { expectEqual( label + " beat", buf[b].value, dataVal( beats ) ); ++beats; }
        }
    }
};

// axi4_stream: TDATA, TID and TDEST are the 16-bit payload, so TSTRB and TKEEP
// are two bits.
using axisInfoA = axi4StreamInfoSt<bfmASt, bfmASt, bfmASt>;
using axisInfoB = axi4StreamInfoSt<bfmBSt, bfmBSt, bfmBSt>;
using axisPins = axi4_stream_hdl_if<sc_bv<16>, sc_bv<16>, sc_bv<16>, sc_bv<2>, sc_bv<2>, bool>;
static std::uint32_t tidVal( int i ) { return 0x0300u + i; }
static std::uint32_t tdestVal( int i ) { return 0x0400u + i; }
static bool tlastVal( int i ) { return i % 3 == 2; }
template <class Info> static Info axisBeat( int i )
{
    Info v; v.tdata.value = dataVal( i ); v.tid.value = tidVal( i ); v.tdest.value = tdestVal( i ); v.tlast = tlastVal( i );
    return v;
}
template <class Info> static void expectAxisBeat( const std::string& label, const Info& v, int i )
{
    expectEqual( label + " tdata", v.tdata.value, dataVal( i ) ); expectEqual( label + " tid", v.tid.value, tidVal( i ) );
    expectEqual( label + " tdest", v.tdest.value, tdestVal( i ) ); expectEqual( label + " tlast", v.tlast, tlastVal( i ) );
}

// axi4_stream consumer child behind the dst BFM; the RTL takes each beat.
template <bool Port>
struct axisIn : sc_core::sc_module
{
    axi4_stream_channel<bfmASt, bfmASt, bfmASt> ch; axi4_stream_in<bfmASt, bfmASt, bfmASt> upPort; axi4_stream_in<bfmBSt, bfmBSt, bfmBSt> child;
    axi4_stream_port_thunker<bfmASt, bfmASt, bfmASt, bfmBSt, bfmBSt, bfmBSt> th;
    axisPins pins; axi4_stream_dst_bfm<bfmBSt, bfmBSt, bfmBSt, sc_bv<16>, sc_bv<16>, sc_bv<16>, sc_bv<2>, sc_bv<2>> bfm;
    std::string label; int beats = 0, cycle = 0;
    template <bool P = Port> auto& up() { if constexpr (P) return upPort; else return static_cast<axi4_stream_in_if<bfmASt, bfmASt, bfmASt>&>( ch ); }
    SC_HAS_PROCESS( axisIn );
    axisIn( sc_core::sc_module_name n ) : sc_core::sc_module( n ), ch( "ch", "tb", BACKPRESSURE_ALLOWED ), upPort( "upPort" ), child( "child" ),
        th( "th", up(), child, "tb", BACKPRESSURE_ALLOWED ), bfm( "bfm" ), label( name() )
    {
        upPort( ch ); bfm.if_p( child ); bfm.hdl_if_p( pins ); bfm.clk( g_cr->clk ); bfm.rst_n( g_cr->rst_n );
        SC_THREAD( drive ); SC_METHOD( hdl ); sensitive << g_cr->clk.posedge_event(); dont_initialize();
    }
    void drive() { for (int i = 0; i < N; ++i) { ch.sendInfo( axisBeat<axisInfoA>( i ), std::nullopt ); } }
    void hdl()
    {
        if (g_cr->rst_n.read() && pins.tvalid.read() && pins.tready.read()) {
            expectEqual( label + " tdata", pins.tdata.read().to_uint(), dataVal( beats ) );
            expectEqual( label + " tid", pins.tid.read().to_uint(), tidVal( beats ) );
            expectEqual( label + " tdest", pins.tdest.read().to_uint(), tdestVal( beats ) );
            expectEqual( label + " tlast", pins.tlast.read(), tlastVal( beats ) );
            ++beats;
        }
        pins.tready = hdlReady( cycle++ );
    }
};

// axi4_stream producer child behind the src BFM; the RTL drives each beat.
template <bool Port>
struct axisOut : sc_core::sc_module
{
    axi4_stream_channel<bfmASt, bfmASt, bfmASt> ch; axi4_stream_out<bfmASt, bfmASt, bfmASt> upPort; axi4_stream_out<bfmBSt, bfmBSt, bfmBSt> child;
    axi4_stream_port_thunker<bfmASt, bfmASt, bfmASt, bfmBSt, bfmBSt, bfmBSt> th;
    axisPins pins; axi4_stream_src_bfm<bfmBSt, bfmBSt, bfmBSt, sc_bv<16>, sc_bv<16>, sc_bv<16>, sc_bv<2>, sc_bv<2>> bfm;
    std::string label; int beats = 0, sent = 0, cycle = 0;
    template <bool P = Port> auto& up() { if constexpr (P) return upPort; else return static_cast<axi4_stream_out_if<bfmASt, bfmASt, bfmASt>&>( ch ); }
    SC_HAS_PROCESS( axisOut );
    axisOut( sc_core::sc_module_name n ) : sc_core::sc_module( n ), ch( "ch", "tb", BACKPRESSURE_ALLOWED ), upPort( "upPort" ), child( "child" ),
        th( "th", up(), child, "tb", BACKPRESSURE_ALLOWED ), bfm( "bfm" ), label( name() )
    {
        upPort( ch ); bfm.if_p( child ); bfm.hdl_if_p( pins ); bfm.clk( g_cr->clk ); bfm.rst_n( g_cr->rst_n );
        SC_THREAD( sink ); SC_METHOD( hdl ); sensitive << g_cr->clk.posedge_event(); dont_initialize();
    }
    void sink() { for (;;) { axisInfoA v; ch.receiveInfo( v ); expectAxisBeat( label, v, beats ); ++beats; } }
    void hdl()
    {
        if (!g_cr->rst_n.read()) { return; }
        if (pins.tvalid.read() && pins.tready.read()) { ++sent; }
        const bool vld = sent < N && hdlReady( cycle++ );
        pins.tvalid = vld;
        pins.tdata = sc_bv<16>( vld ? dataVal( sent ) : 0 );
        pins.tid = sc_bv<16>( vld ? tidVal( sent ) : 0 );
        pins.tdest = sc_bv<16>( vld ? tdestVal( sent ) : 0 );
        pins.tlast = vld && tlastVal( sent );
        pins.tstrb = sc_bv<2>( 3 ); pins.tkeep = sc_bv<2>( 3 );
    }
};

// A model child on the per-beat calls: setCycleTransaction(), then
// receiveInfoCycle() or sendInfoCycle(), through the adapter to a single-beat
// parent channel.
struct axisCycleIn : sc_core::sc_module
{
    axi4_stream_channel<bfmASt, bfmASt, bfmASt> ch; axi4_stream_in<bfmBSt, bfmBSt, bfmBSt> child;
    axi4_stream_port_thunker<bfmASt, bfmASt, bfmASt, bfmBSt, bfmBSt, bfmBSt> th; std::string label; int beats = 0;
    SC_HAS_PROCESS( axisCycleIn );
    axisCycleIn( sc_core::sc_module_name n ) : sc_core::sc_module( n ), ch( "ch", "tb", BACKPRESSURE_ALLOWED ), child( "child" ),
        th( "th", static_cast<axi4_stream_in_if<bfmASt, bfmASt, bfmASt>&>( ch ), child, "tb", BACKPRESSURE_ALLOWED ), label( name() )
    {
        SC_THREAD( drive ); SC_THREAD( sink );
    }
    void end_of_elaboration() override { child->setCycleTransaction( PORTTYPE_IN ); }
    void drive() { for (int i = 0; i < N; ++i) { ch.sendInfo( axisBeat<axisInfoA>( i ), std::nullopt ); } }
    void sink() { for (;;) { axisInfoB v; child->receiveInfoCycle( v ); expectAxisBeat( label, v, beats ); ++beats; } }
};

struct axisCycleOut : sc_core::sc_module
{
    axi4_stream_channel<bfmASt, bfmASt, bfmASt> ch; axi4_stream_out<bfmBSt, bfmBSt, bfmBSt> child;
    axi4_stream_port_thunker<bfmASt, bfmASt, bfmASt, bfmBSt, bfmBSt, bfmBSt> th; std::string label; int beats = 0;
    SC_HAS_PROCESS( axisCycleOut );
    axisCycleOut( sc_core::sc_module_name n ) : sc_core::sc_module( n ), ch( "ch", "tb", BACKPRESSURE_ALLOWED ), child( "child" ),
        th( "th", static_cast<axi4_stream_out_if<bfmASt, bfmASt, bfmASt>&>( ch ), child, "tb", BACKPRESSURE_ALLOWED ), label( name() )
    {
        SC_THREAD( drive ); SC_THREAD( sink );
    }
    void end_of_elaboration() override { child->setCycleTransaction( PORTTYPE_OUT ); }
    void drive() { for (int i = 0; i < N; ++i) { child->sendInfoCycle( axisBeat<axisInfoB>( i ) ); } }
    void sink() { for (;;) { axisInfoA v; ch.receiveInfo( v ); expectAxisBeat( label, v, beats ); ++beats; } }
};

// apb: each step is a posted write of address i, then a read of it with a
// response. The far end returns the stored word with bit 0 flipped and
// PSLVERR on odd addresses, so a read that echoed its request, or a lost
// PSLVERR, fails.
using apbPins = apb_hdl_if<sc_bv<16>, sc_bv<16>>;
static std::uint32_t apbAddr( int i ) { return 0x0010u + i; }
static bool apbErr( std::uint32_t addr ) { return addr & 1; }

// apb completer child behind the dst BFM; the RTL is the completer, with one
// wait state on every other transfer.
template <bool Port>
struct apbIn : sc_core::sc_module
{
    apb_channel<bfmASt, bfmASt> ch; apb_in<bfmASt, bfmASt> upPort; apb_in<bfmBSt, bfmBSt> child;
    apb_port_thunker<bfmASt, bfmASt, bfmBSt, bfmBSt> th;
    apbPins pins; apb_dst_bfm<bfmBSt, bfmBSt, sc_bv<16>, sc_bv<16>> bfm;
    std::string label; int writes = 0, reads = 0, done = 0, transfers = 0; std::uint32_t mem[256] = {};
    template <bool P = Port> auto& up() { if constexpr (P) return upPort; else return static_cast<apb_in_if<bfmASt, bfmASt>&>( ch ); }
    SC_HAS_PROCESS( apbIn );
    apbIn( sc_core::sc_module_name n ) : sc_core::sc_module( n ), ch( "ch", "tb" ), upPort( "upPort" ), child( "child" ),
        th( "th", up(), child, "tb" ), bfm( "bfm" ), label( name() )
    {
        upPort( ch ); bfm.if_p( child ); bfm.hdl_if_p( pins ); bfm.clk( g_cr->clk ); bfm.rst_n( g_cr->rst_n );
        SC_THREAD( drive ); SC_METHOD( hdl ); sensitive << g_cr->clk.posedge_event(); dont_initialize();
    }
    void drive()
    {
        for (int i = 0; i < N; ++i) {
            bfmASt a, d; a.value = apbAddr( i ); d.value = dataVal( i );
            ch.request( true, a, d );
            bfmASt r;
            const bool slverr = ch.requestWithResponse( false, a, r );
            expectEqual( label + " rdata", r.value, dataVal( i ) ^ 1 );
            expectEqual( label + " pslverr", slverr, apbErr( a.value ) );
            ++done;
        }
    }
    void hdl()
    {
        if (!g_cr->rst_n.read()) { pins.pready = false; return; }
        const bool psel = pins.psel.read(), penable = pins.penable.read();
        const std::uint32_t addr = pins.paddr.read().to_uint() & 0xFF;
        if (psel && penable && pins.pready.read()) {
            if (pins.pwrite.read()) {
                expectEqual( label + " hdl addr", addr, apbAddr( writes ) );
                expectEqual( label + " hdl wdata", pins.pwdata.read().to_uint(), dataVal( writes ) );
                mem[addr] = pins.pwdata.read().to_uint(); ++writes;
            } else {
                ++reads;
            }
            pins.pready = false;
            return;
        }
        if (psel && !penable) {
            const bool ready = transfers++ % 2 == 0;
            pins.pready = ready;
            pins.prdata = sc_bv<16>( mem[addr] ^ 1 );
            pins.pslverr = !pins.pwrite.read() && apbErr( addr );
        } else if (psel && penable) {
            pins.pready = true;
        }
    }
};

// apb requester child behind the src BFM; the RTL is the requester and the
// parent model completes.
template <bool Port>
struct apbOut : sc_core::sc_module
{
    apb_channel<bfmASt, bfmASt> ch; apb_out<bfmASt, bfmASt> upPort; apb_out<bfmBSt, bfmBSt> child;
    apb_port_thunker<bfmASt, bfmASt, bfmBSt, bfmBSt> th;
    apbPins pins; apb_src_bfm<bfmBSt, bfmBSt, sc_bv<16>, sc_bv<16>> bfm;
    std::string label; int received = 0, done = 0, step = 0, state = 0; std::uint32_t mem[256] = {};
    template <bool P = Port> auto& up() { if constexpr (P) return upPort; else return static_cast<apb_out_if<bfmASt, bfmASt>&>( ch ); }
    SC_HAS_PROCESS( apbOut );
    apbOut( sc_core::sc_module_name n ) : sc_core::sc_module( n ), ch( "ch", "tb" ), upPort( "upPort" ), child( "child" ),
        th( "th", up(), child, "tb" ), bfm( "bfm" ), label( name() )
    {
        upPort( ch ); bfm.if_p( child ); bfm.hdl_if_p( pins ); bfm.clk( g_cr->clk ); bfm.rst_n( g_cr->rst_n );
        SC_THREAD( complete ); SC_METHOD( hdl ); sensitive << g_cr->clk.posedge_event(); dont_initialize();
    }
    void complete()
    {
        for (;;) {
            bool w; bfmASt a, d;
            ch.reqReceive( w, a, d );
            expectEqual( label + " write", w, received % 2 == 0 );
            expectEqual( label + " addr", a.value, apbAddr( received / 2 ) );
            ++received;
            if (w) {
                expectEqual( label + " wdata", d.value, dataVal( received / 2 ) );
                mem[a.value & 0xFF] = d.value;
                ch.complete( d, false );
            } else {
                bfmASt r; r.value = mem[a.value & 0xFF] ^ 1;
                ch.complete( r, apbErr( a.value ) );
            }
        }
    }
    // Idle, setup, then access until PREADY; step 2i writes address i and step
    // 2i+1 reads it.
    void hdl()
    {
        if (!g_cr->rst_n.read()) { return; }
        if (state == 2 && pins.pready.read()) {
            if (step % 2 == 1) {
                expectEqual( label + " prdata", pins.prdata.read().to_uint(), dataVal( step / 2 ) ^ 1 );
                expectEqual( label + " pslverr", pins.pslverr.read(), apbErr( apbAddr( step / 2 ) ) );
            }
            ++step; ++done; state = 0;
        }
        if (state == 0 && step < 2 * N) {
            pins.psel = true; pins.penable = false; pins.pwrite = step % 2 == 0;
            pins.paddr = sc_bv<16>( apbAddr( step / 2 ) ); pins.pwdata = sc_bv<16>( step % 2 == 0 ? dataVal( step / 2 ) : 0 );
            state = 1;
        } else if (state == 1) {
            pins.penable = true; state = 2;
        } else if (state == 0) {
            pins.psel = false; pins.penable = false;
        }
    }
};

template <class H> static void expectCount( const H& h, int got, int want, const char* what ) { expectEqual( h.label + " " + what, got, want ); }

int sc_main( int, char*[] )
{
    clockReset cr; g_cr = &cr;
    rdyVldIn<false> rvInCh( "rdyVldInChannel" ); rdyVldIn<true> rvInPort( "rdyVldInPort" );
    rdyVldOut<false> rvOutCh( "rdyVldOutChannel" ); rdyVldOut<true> rvOutPort( "rdyVldOutPort" );
    rdyVldMulticycleIn rvMcIn( "rdyVldMulticycleIn" ); rdyVldMulticycleOut rvMcOut( "rdyVldMulticycleOut" );
    axisIn<false> axInCh( "axisInChannel" ); axisIn<true> axInPort( "axisInPort" );
    axisOut<false> axOutCh( "axisOutChannel" ); axisOut<true> axOutPort( "axisOutPort" );
    axisCycleIn axCycIn( "axisCycleIn" ); axisCycleOut axCycOut( "axisCycleOut" );
    apbIn<false> apInCh( "apbInChannel" ); apbIn<true> apInPort( "apbInPort" );
    apbOut<false> apOutCh( "apbOutChannel" ); apbOut<true> apOutPort( "apbOutPort" );
    sc_core::sc_spawn( [&cr]() { sc_core::wait( 35, sc_core::SC_NS ); cr.rst_n = true; } );
    sc_core::sc_start( 2, sc_core::SC_US );
    for (auto* h : { &rvInCh.beats, &rvInPort.beats, &rvOutCh.beats, &rvOutPort.beats, &rvMcIn.beats, &rvMcOut.beats,
                     &axInCh.beats, &axInPort.beats, &axOutCh.beats, &axOutPort.beats, &axCycIn.beats, &axCycOut.beats }) {
        expectEqual( "beats", *h, N );
    }
    auto apbInCounts = [&]( const auto& h ) {
        expectCount( h, h.writes, N, "hdl writes" ); expectCount( h, h.reads, N, "hdl reads" ); expectCount( h, h.done, N, "model steps" );
    };
    auto apbOutCounts = [&]( const auto& h ) {
        expectCount( h, h.received, 2 * N, "model requests" ); expectCount( h, h.done, 2 * N, "hdl transfers" );
    };
    apbInCounts( apInCh ); apbInCounts( apInPort ); apbOutCounts( apOutCh ); apbOutCounts( apOutPort );
    std::printf( "checks:%d failures:%d\n", g_checks, g_failures );
    return g_failures == 0 ? 0 : 1;
}
