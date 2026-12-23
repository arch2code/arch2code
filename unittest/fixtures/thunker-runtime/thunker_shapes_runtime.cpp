// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
//
// Construction-shape harness for the req_ack, push_ack, pop_ack, memory and apb
// port thunkers. Driven by unittest/test_thunker_shapes_runtime.py.
//
// Each thunker is built in the parent-side shapes thunker_runtime.cpp leaves
// out and run under the SystemC kernel at both payloadCopy modes:
//   * req_ack and push_ack in all four shapes: consumer or producer child,
//     parent channel or parent port.
//   * pop_ack, memory and apb with a parent port on both child sides.
//   * push_ack and pop_ack producers also through pushNonBlocking()/waitAck()
//     and popNonBlocking()/waitAck().
//
// maskASt and maskBSt store 32 bits but declare a 16-bit _bitWidth, and every
// value sent sets bits above bit 15. The packed copy drops those bits and the
// direct copy keeps them, so each payload check says which mode ran.
//
// Sinks loop forever and count. The counts are checked after sc_start()
// returns, so a dropped or duplicated transaction fails. The memory request
// observer must fire once per request, whether set through the child completer
// or on the parent channel under a child requester.

#include "systemc.h"
#include "bitTwiddling.h"
#include "req_ack_port_thunker.h"
#include "push_ack_port_thunker.h"
#include "pop_ack_port_thunker.h"
#include "memory_port_thunker.h"
#include "apb_port_thunker.h"
#include <cstdint>
#include <cstdio>

static constexpr std::uint32_t PAYLOAD_MASK = 0xFFFFu;
#define A2C_TEST_PAYLOAD( NAME )                                                \
    struct NAME                                                                 \
    {                                                                           \
        using _packedSt = std::uint32_t;                                        \
        static constexpr unsigned _bitWidth = 16;                               \
        static constexpr unsigned _byteWidth = sizeof( _packedSt );             \
        void pack( _packedSt& v ) const { v = value & PAYLOAD_MASK; }           \
        void unpack( const _packedSt& v ) { value = v & PAYLOAD_MASK; }         \
        /* "" selects the channels' no-tracker path. */                         \
        static const char* getValueType() { return ""; }                        \
        std::uint64_t getStructValue() const { return value; }                  \
        std::string prt( bool = false ) const { return #NAME; }                 \
        std::uint32_t value = 0;                                                \
    }

A2C_TEST_PAYLOAD( maskASt );
A2C_TEST_PAYLOAD( maskBSt );

static_assert( sizeof( maskASt ) == sizeof( maskBSt ) );

static int g_checks = 0, g_failures = 0;
static void expectEqual( const std::string& what, std::uint64_t got, std::uint64_t want )
{
    ++g_checks;
    if (got != want) { ++g_failures; std::printf( "FAIL %s: got 0x%llx want 0x%llx\n", what.c_str(), (unsigned long long)got, (unsigned long long)want ); }
}
static constexpr std::uint32_t bridged( std::uint32_t v, payloadCopy c ) { return c == payloadCopy::direct ? v : ( v & PAYLOAD_MASK ); }
static std::uint32_t dataVal( int i ) { return 0xAAA10000u + i; }
static std::uint32_t ackVal( int i ) { return 0xBBB20000u + i; }
static const int N = 4;
static void pace() { sc_core::wait( 10, sc_core::SC_NS ); }
static std::uint64_t paced( int i ) { return sc_core::sc_time( 10 * ( i + 1 ), sc_core::SC_NS ).value(); }

// req_ack consumer child; Port selects a parent port bound to the channel.
template <payloadCopy C, bool Port>
struct reqAckIn : sc_core::sc_module
{
    req_ack_channel<maskASt, maskASt> ch; req_ack_in<maskASt, maskASt> upPort; req_ack_in<maskBSt, maskBSt> child;
    req_ack_port_thunker<maskASt, maskASt, maskBSt, maskBSt, C, C> th; std::string label; int beats = 0, acks = 0;
    template <bool P = Port> auto& up() { if constexpr (P) return upPort; else return static_cast<req_ack_in_if<maskASt, maskASt>&>( ch ); }
    SC_HAS_PROCESS( reqAckIn );
    reqAckIn( sc_core::sc_module_name n ) : sc_core::sc_module( n ), ch( "ch", "tb" ), upPort( "upPort" ), child( "child" ),
        th( "th", up(), child, "tb" ), label( name() ) { upPort( ch ); SC_THREAD( drive ); SC_THREAD( sink ); }
    void drive() { for (int i = 0; i < N; ++i) { maskASt r, a; r.value = dataVal( i ); ch.req( r, a ); expectEqual( label + " ack", a.value, bridged( ackVal( i ), C ) ); ++acks; } }
    void sink() { for (int i = 0;; ++i) { maskBSt r; child->reqReceive( r ); ++beats; expectEqual( label + " req", r.value, bridged( dataVal( i ), C ) ); maskBSt a; a.value = ackVal( i ); child->ack( a ); } }
};

// req_ack producer child.
template <payloadCopy C, bool Port>
struct reqAckOut : sc_core::sc_module
{
    req_ack_channel<maskASt, maskASt> ch; req_ack_out<maskASt, maskASt> upPort; req_ack_out<maskBSt, maskBSt> child;
    req_ack_port_thunker<maskASt, maskASt, maskBSt, maskBSt, C, C> th; std::string label; int beats = 0, acks = 0;
    template <bool P = Port> auto& up() { if constexpr (P) return upPort; else return static_cast<req_ack_out_if<maskASt, maskASt>&>( ch ); }
    SC_HAS_PROCESS( reqAckOut );
    reqAckOut( sc_core::sc_module_name n ) : sc_core::sc_module( n ), ch( "ch", "tb" ), upPort( "upPort" ), child( "child" ),
        th( "th", up(), child, "tb" ), label( name() ) { upPort( ch ); SC_THREAD( drive ); SC_THREAD( sink ); }
    void drive() { for (int i = 0; i < N; ++i) { maskBSt r, a; r.value = dataVal( i ); child->req( r, a ); expectEqual( label + " ack", a.value, bridged( ackVal( i ), C ) ); ++acks; } }
    void sink() { for (int i = 0;; ++i) { maskASt r; ch.reqReceive( r ); ++beats; expectEqual( label + " req", r.value, bridged( dataVal( i ), C ) ); maskASt a; a.value = ackVal( i ); ch.ack( a ); } }
};

// push_ack consumer child. The ack must reach the parent pusher when the child
// acks, one pace after each push.
template <payloadCopy C, bool Port>
struct pushIn : sc_core::sc_module
{
    push_ack_channel<maskASt> ch; push_ack_in<maskASt> upPort; push_ack_in<maskBSt> child;
    push_ack_port_thunker<maskASt, maskBSt, C> th; std::string label; int beats = 0, acks = 0;
    template <bool P = Port> auto& up() { if constexpr (P) return upPort; else return static_cast<push_ack_in_if<maskASt>&>( ch ); }
    SC_HAS_PROCESS( pushIn );
    pushIn( sc_core::sc_module_name n ) : sc_core::sc_module( n ), ch( "ch", "tb" ), upPort( "upPort" ), child( "child" ),
        th( "th", up(), child, "tb" ), label( name() ) { upPort( ch ); SC_THREAD( drive ); SC_THREAD( sink ); }
    void drive() { for (int i = 0; i < N; ++i) { maskASt v; v.value = dataVal( i ); ch.push( v, (std::uint64_t)-1 );
        expectEqual( label + " ack time", sc_core::sc_time_stamp().value(), paced( i ) ); ++acks; } }
    void sink() { for (int i = 0;; ++i) { maskBSt v; child->pushReceive( v ); ++beats; expectEqual( label + " data", v.value, bridged( dataVal( i ), C ) ); pace(); child->ack(); } }
};

// push_ack producer child; NB pushes with pushNonBlocking() then waitAck().
template <payloadCopy C, bool Port, bool NB>
struct pushOut : sc_core::sc_module
{
    push_ack_channel<maskASt> ch; push_ack_out<maskASt> upPort; push_ack_out<maskBSt> child;
    push_ack_port_thunker<maskASt, maskBSt, C> th; std::string label; int beats = 0, acks = 0;
    template <bool P = Port> auto& up() { if constexpr (P) return upPort; else return static_cast<push_ack_out_if<maskASt>&>( ch ); }
    SC_HAS_PROCESS( pushOut );
    pushOut( sc_core::sc_module_name n ) : sc_core::sc_module( n ), ch( "ch", "tb" ), upPort( "upPort" ), child( "child" ),
        th( "th", up(), child, "tb" ), label( name() ) { upPort( ch ); SC_THREAD( drive ); SC_THREAD( sink ); }
    void drive() { for (int i = 0; i < N; ++i) { maskBSt v; v.value = dataVal( i );
        if (NB) { child->pushNonBlocking( v ); child->waitAck(); } else { child->push( v ); }
        expectEqual( label + " ack time", sc_core::sc_time_stamp().value(), paced( i ) ); ++acks; } }
    void sink() { for (int i = 0;; ++i) { maskASt v; ch.pushReceive( v ); ++beats; expectEqual( label + " data", v.value, bridged( dataVal( i ), C ) ); pace(); ch.ack(); } }
};

// pop_ack consumer child behind a parent port.
template <payloadCopy C>
struct popIn : sc_core::sc_module
{
    pop_ack_channel<maskASt> ch; pop_ack_in<maskASt> upPort; pop_ack_in<maskBSt> child;
    pop_ack_port_thunker<maskASt, maskBSt, C> th; std::string label; int beats = 0, acks = 0;
    SC_HAS_PROCESS( popIn );
    popIn( sc_core::sc_module_name n ) : sc_core::sc_module( n ), ch( "ch", "tb" ), upPort( "upPort" ), child( "child" ),
        th( "th", upPort, child, "tb" ), label( name() ) { upPort( ch ); SC_THREAD( drive ); SC_THREAD( sink ); }
    void drive() { for (int i = 0; i < N; ++i) { maskASt v; ch.pop( v ); ++acks; expectEqual( label + " data", v.value, bridged( dataVal( i ), C ) ); } }
    void sink() { for (int i = 0;; ++i) { child->popReceive(); ++beats; pace(); maskBSt v; v.value = dataVal( i ); child->ack( v ); } }
};

// pop_ack producer child behind a parent port; NB pops with popNonBlocking()
// then waitAck().
template <payloadCopy C, bool NB>
struct popOut : sc_core::sc_module
{
    pop_ack_channel<maskASt> ch; pop_ack_out<maskASt> upPort; pop_ack_out<maskBSt> child;
    pop_ack_port_thunker<maskASt, maskBSt, C> th; std::string label; int beats = 0, acks = 0;
    SC_HAS_PROCESS( popOut );
    popOut( sc_core::sc_module_name n ) : sc_core::sc_module( n ), ch( "ch", "tb" ), upPort( "upPort" ), child( "child" ),
        th( "th", upPort, child, "tb" ), label( name() ) { upPort( ch ); SC_THREAD( drive ); SC_THREAD( sink ); }
    void drive() { for (int i = 0; i < N; ++i) { maskBSt v;
        if (NB) { child->popNonBlocking(); child->waitAck( v ); } else { child->pop( v ); }
        ++acks; expectEqual( label + " data", v.value, bridged( dataVal( i ), C ) ); } }
    void sink() { for (int i = 0;; ++i) { ch.popReceive(); ++beats; pace(); maskASt v; v.value = dataVal( i ); ch.ack( v ); } }
};

// memory or apb completer child behind a parent port. Each step is a write
// then a read of the same address; the read returns the written data with bit
// 0 flipped, so a read that echoed the request data fails.
template <template <class, class> class Chan, template <class, class> class InP,
          template <class, class, class, class, payloadCopy, payloadCopy> class Th, payloadCopy C>
struct completerIn : sc_core::sc_module
{
    Chan<maskASt, maskASt> ch; InP<maskASt, maskASt> upPort; InP<maskBSt, maskBSt> child;
    Th<maskASt, maskASt, maskBSt, maskBSt, C, C> th; std::string label; int beats = 0;
    SC_HAS_PROCESS( completerIn );
    completerIn( sc_core::sc_module_name n ) : sc_core::sc_module( n ), ch( "ch", "tb" ), upPort( "upPort" ), child( "child" ),
        th( "th", upPort, child, "tb" ), label( name() ) { upPort( ch ); SC_THREAD( drive ); SC_THREAD( sink ); }
    void drive() { for (int i = 0; i < N; ++i) { maskASt a, d, r; a.value = ackVal( i ); d.value = dataVal( i );
        ch.request( true, a, d ); ch.request( false, a, r ); expectEqual( label + " rdata", r.value, bridged( dataVal( i ) ^ 1, C ) ); } }
    void sink() { for (int t = 0;; ++t) { bool w; maskBSt a, d; child->reqReceive( w, a, d ); ++beats; expectEqual( label + " addr", a.value, bridged( ackVal( t / 2 ), C ) );
        if (w) expectEqual( label + " wdata", d.value, bridged( dataVal( t / 2 ), C ) ); else { maskBSt r; r.value = dataVal( t / 2 ) ^ 1; child->complete( r ); } } }
};

// memory or apb requester child behind a parent port.
template <template <class, class> class Chan, template <class, class> class OutP,
          template <class, class, class, class, payloadCopy, payloadCopy> class Th, payloadCopy C>
struct requesterOut : sc_core::sc_module
{
    Chan<maskASt, maskASt> ch; OutP<maskASt, maskASt> upPort; OutP<maskBSt, maskBSt> child;
    Th<maskASt, maskASt, maskBSt, maskBSt, C, C> th; std::string label; int beats = 0;
    SC_HAS_PROCESS( requesterOut );
    requesterOut( sc_core::sc_module_name n ) : sc_core::sc_module( n ), ch( "ch", "tb" ), upPort( "upPort" ), child( "child" ),
        th( "th", upPort, child, "tb" ), label( name() ) { upPort( ch ); SC_THREAD( drive ); SC_THREAD( sink ); }
    void drive() { for (int i = 0; i < N; ++i) { maskBSt a, d, r; a.value = ackVal( i ); d.value = dataVal( i );
        child->request( true, a, d ); child->request( false, a, r ); expectEqual( label + " rdata", r.value, bridged( dataVal( i ) ^ 1, C ) ); } }
    void sink() { for (int t = 0;; ++t) { bool w; maskASt a, d; ch.reqReceive( w, a, d ); ++beats; expectEqual( label + " addr", a.value, bridged( ackVal( t / 2 ), C ) );
        if (w) expectEqual( label + " wdata", d.value, bridged( dataVal( t / 2 ), C ) ); else { maskASt r; r.value = dataVal( t / 2 ) ^ 1; ch.complete( r ); } } }
};

// The memory request observer, set through the child completer and run by a
// parent requester, and set on the parent channel and run by a child requester.
struct memoryObserver : sc_core::sc_module
{
    memory_channel<maskASt, maskASt> chIn, chOut; memory_in<maskBSt, maskBSt> childIn; memory_out<maskBSt, maskBSt> childOut;
    memory_port_thunker<maskASt, maskASt, maskBSt, maskBSt> thIn, thOut; int seenIn = 0, seenOut = 0, writesIn = 0, writesOut = 0;
    SC_HAS_PROCESS( memoryObserver );
    memoryObserver( sc_core::sc_module_name n ) : sc_core::sc_module( n ), chIn( "chIn", "tb" ), chOut( "chOut", "tb" ), childIn( "childIn" ), childOut( "childOut" ),
        thIn( "thIn", static_cast<memory_in_if<maskASt, maskASt>&>( chIn ), childIn, "tb" ),
        thOut( "thOut", static_cast<memory_out_if<maskASt, maskASt>&>( chOut ), childOut, "tb" )
    {
        SC_THREAD( driveIn ); SC_THREAD( sinkIn ); SC_THREAD( driveOut ); SC_THREAD( sinkOut );
        chOut.setRequestObserver( [this]( bool w ) { ++seenOut; writesOut += w; } );
    }
    void end_of_elaboration() override { childIn->setRequestObserver( [this]( bool w ) { ++seenIn; writesIn += w; } ); }
    void driveIn() { for (int i = 0; i < N; ++i) { maskASt a, d; chIn.request( true, a, d ); chIn.request( false, a, d ); } }
    void sinkIn() { while (true) { bool w; maskBSt a, d; childIn->reqReceive( w, a, d ); if (!w) childIn->complete( d ); } }
    void driveOut() { for (int i = 0; i < N; ++i) { maskBSt a, d; childOut->request( true, a, d ); childOut->request( false, a, d ); } }
    void sinkOut() { while (true) { bool w; maskASt a, d; chOut.reqReceive( w, a, d ); if (!w) chOut.complete( d ); } }
};

template <class H> static void expectCount( const H& h, const char* what, int got, int want ) { expectEqual( std::string( h.name() ) + " " + what, got, want ); }
template <class... H> static void expectHandshakes( const H&... h ) { ( ..., ( expectCount( h, "beats", h.beats, N ), expectCount( h, "acks", h.acks, N ) ) ); }
template <class... H> static void expectRequests( const H&... h ) { ( ..., expectCount( h, "beats", h.beats, 2 * N ) ); }

int sc_main( int, char*[] )
{
    using P = payloadCopy;
    reqAckIn<P::packed, false> raInChanPacked( "raInChanPacked" );
    reqAckIn<P::direct, false> raInChanDirect( "raInChanDirect" );
    reqAckIn<P::packed, true> raInPortPacked( "raInPortPacked" );
    reqAckIn<P::direct, true> raInPortDirect( "raInPortDirect" );
    reqAckOut<P::packed, false> raOutChanPacked( "raOutChanPacked" );
    reqAckOut<P::direct, false> raOutChanDirect( "raOutChanDirect" );
    reqAckOut<P::packed, true> raOutPortPacked( "raOutPortPacked" );
    reqAckOut<P::direct, true> raOutPortDirect( "raOutPortDirect" );

    pushIn<P::packed, false> paInChanPacked( "paInChanPacked" );
    pushIn<P::direct, false> paInChanDirect( "paInChanDirect" );
    pushIn<P::packed, true> paInPortPacked( "paInPortPacked" );
    pushIn<P::direct, true> paInPortDirect( "paInPortDirect" );
    pushOut<P::packed, false, false> paOutChanPacked( "paOutChanPacked" );
    pushOut<P::direct, false, false> paOutChanDirect( "paOutChanDirect" );
    pushOut<P::packed, true, false> paOutPortPacked( "paOutPortPacked" );
    pushOut<P::direct, true, false> paOutPortDirect( "paOutPortDirect" );
    pushOut<P::packed, false, true> paOutChanPackedNb( "paOutChanPackedNb" );
    pushOut<P::direct, false, true> paOutChanDirectNb( "paOutChanDirectNb" );
    pushOut<P::packed, true, true> paOutPortPackedNb( "paOutPortPackedNb" );
    pushOut<P::direct, true, true> paOutPortDirectNb( "paOutPortDirectNb" );

    popIn<P::packed> poInPortPacked( "poInPortPacked" );
    popIn<P::direct> poInPortDirect( "poInPortDirect" );
    popOut<P::packed, false> poOutPortPacked( "poOutPortPacked" );
    popOut<P::direct, false> poOutPortDirect( "poOutPortDirect" );
    popOut<P::packed, true> poOutPortPackedNb( "poOutPortPackedNb" );
    popOut<P::direct, true> poOutPortDirectNb( "poOutPortDirectNb" );

    completerIn<memory_channel, memory_in, memory_port_thunker, P::packed> memInPortPacked( "memInPortPacked" );
    completerIn<memory_channel, memory_in, memory_port_thunker, P::direct> memInPortDirect( "memInPortDirect" );
    requesterOut<memory_channel, memory_out, memory_port_thunker, P::packed> memOutPortPacked( "memOutPortPacked" );
    requesterOut<memory_channel, memory_out, memory_port_thunker, P::direct> memOutPortDirect( "memOutPortDirect" );
    completerIn<apb_channel, apb_in, apb_port_thunker, P::packed> apbInPortPacked( "apbInPortPacked" );
    completerIn<apb_channel, apb_in, apb_port_thunker, P::direct> apbInPortDirect( "apbInPortDirect" );
    requesterOut<apb_channel, apb_out, apb_port_thunker, P::packed> apbOutPortPacked( "apbOutPortPacked" );
    requesterOut<apb_channel, apb_out, apb_port_thunker, P::direct> apbOutPortDirect( "apbOutPortDirect" );

    memoryObserver observer( "observer" );

    sc_core::sc_start();

    expectHandshakes( raInChanPacked, raInChanDirect, raInPortPacked, raInPortDirect,
                      raOutChanPacked, raOutChanDirect, raOutPortPacked, raOutPortDirect,
                      paInChanPacked, paInChanDirect, paInPortPacked, paInPortDirect,
                      paOutChanPacked, paOutChanDirect, paOutPortPacked, paOutPortDirect,
                      paOutChanPackedNb, paOutChanDirectNb, paOutPortPackedNb, paOutPortDirectNb,
                      poInPortPacked, poInPortDirect, poOutPortPacked, poOutPortDirect, poOutPortPackedNb, poOutPortDirectNb );
    expectRequests( memInPortPacked, memInPortDirect, memOutPortPacked, memOutPortDirect,
                    apbInPortPacked, apbInPortDirect, apbOutPortPacked, apbOutPortDirect );
    expectCount( observer, "requests seen through the child completer", observer.seenIn, 2 * N );
    expectCount( observer, "writes seen through the child completer", observer.writesIn, N );
    expectCount( observer, "requests seen under a child requester", observer.seenOut, 2 * N );
    expectCount( observer, "writes seen under a child requester", observer.writesOut, N );

    std::printf( "checks:%d failures:%d\n", g_checks, g_failures );
    return g_failures == 0 ? 0 : 1;
}
