// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
//
// Runtime acceptance harness for the payload-carrying protocol port thunkers:
// ahb, apb, axi_read, axi_write, axi4_stream, external_reg, memory, pop_ack, raw and
// status. Driven by unittest/test_thunker_runtime.py.
//
// Every template here is explicitly instantiated AND run under the SystemC
// kernel, with the value observed on the far side asserted
// against the value sent. A compile-only check would not distinguish a bridge
// that forwards from one that deadlocks, drops or duplicates.
//
// The harness declares its own payload structures, so it exercises the headers
// without a project database or any generated code.
//
// FOUR THINGS THE RUN ESTABLISHES THAT A SMOKE TEST WOULD NOT.
//
//  1. WHICH ARM OF copyPayload RAN. maskASt and maskBSt are two DIFFERENT
//     declarations over IDENTICAL storage - the pair payloadCopy::direct
//     describes - but their _bitWidth is narrower than that storage. The
//     packed arm packs, copies _bitWidth bits and unpacks, dropping the bits
//     above _bitWidth; the direct arm bit_casts the whole object and keeps
//     them. Sending a value with both halves set therefore says which arm ran.
//     A real payload's arms agree; this pair is built so they do not.
//  2. WHICH SLOT EACH FLAG DRIVES. The multi-payload protocols are
//     instantiated at complementary verdict subsets - axi4_stream at
//     (tdata, tdest) and then (tid, tuser), memory and ahb at (addr) and then
//     (data) - so a flag wired to the wrong payload slot fails.
//  3. BOTH FORWARDING DIRECTIONS. Each protocol except axi_read and axi_write
//     is run in the consumer-child shape, which runs thunkIn(), and in the
//     producer-child shape, which runs thunkOut() - separate code in every
//     header, with the channel and interface roles exchanged. axi_read and
//     axi_write run only in the consumer shape at a direct verdict.
//  4. THE LAZY UP-PORT RESOLUTION. The two port shapes resolve their up-side
//     interface through m_up_port->operator->() on the spawned thread's first
//     iteration rather than capturing it at construction. raw is run in both
//     of them, so that line executes in both directions.
//
// Duplication is caught as well as loss: every sink loop runs forever and
// counts what it received, and sc_main asserts the totals after the kernel has
// drained. A bridge that forwarded each beat twice would satisfy every value
// check and fail the count.
//
// A further set of harnesses pins the protocols' notification semantics:
// status commands, the separate external_reg command, read-back and mirror
// legs, the external_reg owner as sole mirror publisher in all four shapes,
// and memory/apb read data that reqReceive() never fills.

#include "ahb_port_thunker.h"
#include "apb_port_thunker.h"
#include "axi4_stream_port_thunker.h"
#include "axi_read_port_thunker.h"
#include "axi_write_port_thunker.h"
#include "external_reg_port_thunker.h"
#include "memory_port_thunker.h"
#include "pop_ack_port_thunker.h"
#include "raw_port_thunker.h"
#include "status_port_thunker.h"

#include <cstdint>
#include <deque>
#include <cstdio>
#include <memory>
#include <string>
#include <systemc.h>

static constexpr std::uint32_t PAYLOAD_MASK = 0xFFFFu;

#define A2C_TEST_PAYLOAD( NAME )                                                \
    struct NAME                                                                 \
    {                                                                           \
        using _packedSt = std::uint32_t;                                        \
        static constexpr unsigned _bitWidth = 16;                               \
        static constexpr unsigned _byteWidth = sizeof( _packedSt );             \
        /* Masking pack/unpack, as generated structures emit. */                \
        void pack( _packedSt& v ) const { v = value & PAYLOAD_MASK; }           \
        void unpack( const _packedSt& v ) { value = v & PAYLOAD_MASK; }         \
        /* "" selects the channels' no-tracker path, so the harness needs no    \
           generated tracker registration. */                                   \
        static const char* getValueType() { return ""; }                        \
        std::uint64_t getStructValue() const { return value; }                  \
        std::string prt( bool = false ) const { return #NAME; }                 \
        bool operator==( const NAME& o ) const { return value == o.value; }     \
        std::uint32_t value = 0;                                                \
    }

A2C_TEST_PAYLOAD( maskASt );
A2C_TEST_PAYLOAD( maskBSt );

static_assert( sizeof( maskASt ) == sizeof( maskBSt ) );
static_assert( std::is_trivially_copyable_v<maskASt> && std::is_trivially_copyable_v<maskBSt> );

// A data payload that counts every pack() of a value nobody assigned. A
// completer's reqReceive() leaves the data argument untouched on a read, so an
// adapter that converts it anyway packs the constructor's sentinel.
static constexpr std::uint32_t UNFILLED = 0xDEADBEEFu;
static int g_unfilledPacks = 0;

#define A2C_UNFILLED_PAYLOAD( NAME )                                            \
    struct NAME                                                                 \
    {                                                                           \
        using _packedSt = std::uint32_t;                                        \
        static constexpr unsigned _bitWidth = 16;                               \
        static constexpr unsigned _byteWidth = sizeof( _packedSt );             \
        void pack( _packedSt& v ) const                                         \
        {                                                                       \
            if (value == UNFILLED) ++g_unfilledPacks;                           \
            v = value & PAYLOAD_MASK;                                           \
        }                                                                       \
        void unpack( const _packedSt& v ) { value = v & PAYLOAD_MASK; }         \
        static const char* getValueType() { return ""; }                        \
        std::uint64_t getStructValue() const { return value; }                  \
        std::string prt( bool = false ) const { return #NAME; }                 \
        bool operator==( const NAME& o ) const { return value == o.value; }     \
        std::uint32_t value = UNFILLED;                                         \
    }

A2C_UNFILLED_PAYLOAD( unfilledASt );
A2C_UNFILLED_PAYLOAD( unfilledBSt );

// The value a bridged payload must arrive as: whole under a direct verdict,
// truncated to _bitWidth under a packed one.
static constexpr std::uint32_t bridged( std::uint32_t v, payloadCopy copy )
{
    return copy == payloadCopy::direct ? v : ( v & PAYLOAD_MASK );
}

static int g_checks = 0;
static int g_failures = 0;

static void expectEqual( const char* what, std::uint64_t got, std::uint64_t want )
{
    ++g_checks;
    if (got != want) {
        ++g_failures;
        std::printf( "FAIL %s: got 0x%llx want 0x%llx\n", what,
                     (unsigned long long)got, (unsigned long long)want );
    }
}

static const int TRANSFERS = 4;

// Distinct high halves per field, so a bridge that crosses two payload slots
// fails rather than passing on equal low halves.
static std::uint32_t dataVal( int i ) { return 0xAAA10000u | (std::uint32_t)( 0x1000 + i ); }
static std::uint32_t addrVal( int i ) { return 0xBBB20000u | (std::uint32_t)( 0x2000 + i ); }
static std::uint32_t idVal( int i )   { return 0xCCC30000u | (std::uint32_t)( 0x3000 + i ); }
static std::uint32_t destVal( int i ) { return 0xDDD40000u | (std::uint32_t)( 0x4000 + i ); }
static std::uint32_t userVal( int i ) { return 0xEEE50000u | (std::uint32_t)( 0x5000 + i ); }

// Spacing between beats for the publish/sample and request/response harnesses.
// The raw harnesses write back to back on purpose: raw_channel::write() must not
// return before the consumer has taken the value, and the thunker is the shape
// that had the consumer parked at the moment of the write.
static void pace() { sc_core::wait( 10, sc_core::SC_NS ); }

// ===========================================================================
// raw
// ===========================================================================
template <class UpT, class DownT, payloadCopy Copy>
struct rawConsumerHarness : sc_core::sc_module
{
    raw_channel<UpT> upChan;
    raw_in<DownT> childPort;
    raw_port_thunker<UpT, DownT, Copy> thunker;
    const char* label;
    int beats = 0;

    rawConsumerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), upChan( "upChan", "tb" ), childPort( "childPort" ),
        thunker( "thunker", upChan, childPort, "tb" ), label( label_ )
    {
        SC_HAS_PROCESS( rawConsumerHarness );
        SC_THREAD( drive );
        SC_THREAD( sink );
    }

    void drive()
    {
        for (int i = 0; i < TRANSFERS; ++i) {
            UpT v;
            v.value = dataVal( i );
            upChan.write( v, (std::uint64_t)-1 );
        }
    }

    void sink()
    {
        for (int i = 0;; ++i) {
            DownT v;
            childPort->read( v );
            ++beats;
            if (i < TRANSFERS) expectEqual( label, v.value, bridged( dataVal( i ), Copy ) );
        }
    }
};

// Producer-child shape: the child drives, thunkOut() forwards up.
template <class UpT, class DownT, payloadCopy Copy>
struct rawProducerHarness : sc_core::sc_module
{
    raw_channel<UpT> upChan;
    raw_out<DownT> childPort;
    raw_port_thunker<UpT, DownT, Copy> thunker;
    const char* label;
    int beats = 0;

    rawProducerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), upChan( "upChan", "tb" ), childPort( "childPort" ),
        thunker( "thunker", upChan, childPort, "tb" ), label( label_ )
    {
        SC_HAS_PROCESS( rawProducerHarness );
        SC_THREAD( drive );
        SC_THREAD( sink );
    }

    void drive()
    {
        for (int i = 0; i < TRANSFERS; ++i) {
            DownT v;
            v.value = dataVal( i );
            childPort->write( v, (std::uint64_t)-1 );
        }
    }

    void sink()
    {
        for (int i = 0;; ++i) {
            UpT v;
            upChan.read( v );
            ++beats;
            if (i < TRANSFERS) expectEqual( label, v.value, bridged( dataVal( i ), Copy ) );
        }
    }
};

// connectionMap shape: the up side is an UNBOUND parent port, resolved on the
// spawned thread's first iteration.
template <class UpT, class DownT, payloadCopy Copy>
struct rawUpPortConsumerHarness : sc_core::sc_module
{
    raw_channel<UpT> upChan;
    raw_in<UpT> upPort;
    raw_in<DownT> childPort;
    raw_port_thunker<UpT, DownT, Copy> thunker;
    const char* label;
    int beats = 0;

    rawUpPortConsumerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), upChan( "upChan", "tb" ), upPort( "upPort" ),
        childPort( "childPort" ), thunker( "thunker", upPort, childPort, "tb" ), label( label_ )
    {
        // Bound after the adapter captured the port, which is the ordering the
        // generated container produces and the reason the resolution is lazy.
        upPort( upChan );
        SC_HAS_PROCESS( rawUpPortConsumerHarness );
        SC_THREAD( drive );
        SC_THREAD( sink );
    }

    void drive()
    {
        for (int i = 0; i < TRANSFERS; ++i) {
            UpT v;
            v.value = dataVal( i );
            upChan.write( v, (std::uint64_t)-1 );
        }
    }

    void sink()
    {
        for (int i = 0;; ++i) {
            DownT v;
            childPort->read( v );
            ++beats;
            if (i < TRANSFERS) expectEqual( label, v.value, bridged( dataVal( i ), Copy ) );
        }
    }
};

// producer (out) port shape: unbound parent OUT port, resolved in thunkOut().
template <class UpT, class DownT, payloadCopy Copy>
struct rawUpPortProducerHarness : sc_core::sc_module
{
    raw_channel<UpT> upChan;
    raw_out<UpT> upPort;
    raw_out<DownT> childPort;
    raw_port_thunker<UpT, DownT, Copy> thunker;
    const char* label;
    int beats = 0;

    rawUpPortProducerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), upChan( "upChan", "tb" ), upPort( "upPort" ),
        childPort( "childPort" ), thunker( "thunker", upPort, childPort, "tb" ), label( label_ )
    {
        upPort( upChan );
        SC_HAS_PROCESS( rawUpPortProducerHarness );
        SC_THREAD( drive );
        SC_THREAD( sink );
    }

    void drive()
    {
        for (int i = 0; i < TRANSFERS; ++i) {
            DownT v;
            v.value = dataVal( i );
            childPort->write( v, (std::uint64_t)-1 );
        }
    }

    void sink()
    {
        for (int i = 0;; ++i) {
            UpT v;
            upChan.read( v );
            ++beats;
            if (i < TRANSFERS) expectEqual( label, v.value, bridged( dataVal( i ), Copy ) );
        }
    }
};

// ===========================================================================
// status
// ===========================================================================
template <class UpT, class DownT, payloadCopy Copy>
struct statusConsumerHarness : sc_core::sc_module
{
    status_channel<UpT> upChan;
    status_in<DownT> childPort;
    status_port_thunker<UpT, DownT, Copy> thunker;
    const char* label;
    int beats = 0;

    statusConsumerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), upChan( "upChan", "tb" ), childPort( "childPort" ),
        thunker( "thunker", upChan, childPort, "tb" ), label( label_ )
    {
        SC_HAS_PROCESS( statusConsumerHarness );
        SC_THREAD( drive );
        SC_THREAD( sink );
    }

    void drive()
    {
        for (int i = 0; i < TRANSFERS; ++i) {
            // status publishes rather than handshakes: a reader that is not
            // waiting when the value changes never sees it, so each update is
            // given its own time step.
            pace();
            UpT v;
            v.value = dataVal( i );
            upChan.write( v );
        }
    }

    void sink()
    {
        for (int i = 0;; ++i) {
            DownT v;
            childPort->read( v );
            ++beats;
            if (i < TRANSFERS) expectEqual( label, v.value, bridged( dataVal( i ), Copy ) );
        }
    }
};

template <class UpT, class DownT, payloadCopy Copy>
struct statusProducerHarness : sc_core::sc_module
{
    status_channel<UpT> upChan;
    status_out<DownT> childPort;
    status_port_thunker<UpT, DownT, Copy> thunker;
    const char* label;
    int beats = 0;

    statusProducerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), upChan( "upChan", "tb" ), childPort( "childPort" ),
        thunker( "thunker", upChan, childPort, "tb" ), label( label_ )
    {
        SC_HAS_PROCESS( statusProducerHarness );
        SC_THREAD( drive );
        SC_THREAD( sink );
    }

    void drive()
    {
        for (int i = 0; i < TRANSFERS; ++i) {
            pace();
            DownT v;
            v.value = dataVal( i );
            childPort->write( v );
        }
    }

    void sink()
    {
        for (int i = 0;; ++i) {
            UpT v;
            upChan.read( v );
            ++beats;
            if (i < TRANSFERS) expectEqual( label, v.value, bridged( dataVal( i ), Copy ) );
        }
    }
};

// status initial value: the up side's value at construction reaches the child
// before any update, and seeding it is not an update, so no reader is woken.
static constexpr std::uint32_t STATUS_INITIAL = 0x5A5Au;

template <class UpT, class DownT, payloadCopy Copy>
struct statusInitialConsumerHarness : sc_core::sc_module
{
    status_channel<UpT> upChan;
    status_in<DownT> childPort;
    status_port_thunker<UpT, DownT, Copy> thunker;
    const char* label;
    int beats = 0;

    statusInitialConsumerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), upChan( "upChan", "tb", STATUS_INITIAL ), childPort( "childPort" ),
        thunker( "thunker", upChan, childPort, "tb" ), label( label_ )
    {
        SC_HAS_PROCESS( statusInitialConsumerHarness );
        SC_THREAD( sample );
        SC_THREAD( sink );
    }

    void sample()
    {
        pace();
        expectEqual( label, childPort->readNonBlocking().value, STATUS_INITIAL );
    }

    void sink()
    {
        while (true) {
            DownT v;
            childPort->read( v );
            ++beats;
        }
    }
};

template <class UpT, class DownT, payloadCopy Copy>
struct statusInitialProducerHarness : sc_core::sc_module
{
    status_channel<UpT> upChan;
    status_out<DownT> childPort;
    status_port_thunker<UpT, DownT, Copy> thunker;
    const char* label;
    int beats = 0;

    statusInitialProducerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), upChan( "upChan", "tb", STATUS_INITIAL ), childPort( "childPort" ),
        thunker( "thunker", upChan, childPort, "tb" ), label( label_ )
    {
        SC_HAS_PROCESS( statusInitialProducerHarness );
        SC_THREAD( sample );
        SC_THREAD( sink );
    }

    void sample()
    {
        pace();
        expectEqual( label, childPort->readNonBlocking().value, STATUS_INITIAL );
        expectEqual( label, upChan.readNonBlocking().value, STATUS_INITIAL );
    }

    void sink()
    {
        while (true) {
            UpT v;
            upChan.read( v );
            ++beats;
        }
    }
};

// The lazy port shapes resolve the up side only once binding completes, so
// their seed is taken from the bound parent port rather than a captured iface.
template <class UpT, class DownT, payloadCopy Copy>
struct statusInitialUpPortConsumerHarness : sc_core::sc_module
{
    status_channel<UpT> upChan;
    status_in<UpT> upPort;
    status_in<DownT> childPort;
    status_port_thunker<UpT, DownT, Copy> thunker;
    const char* label;
    int beats = 0;

    statusInitialUpPortConsumerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), upChan( "upChan", "tb", STATUS_INITIAL ), upPort( "upPort" ),
        childPort( "childPort" ), thunker( "thunker", upPort, childPort, "tb" ), label( label_ )
    {
        upPort( upChan );
        SC_HAS_PROCESS( statusInitialUpPortConsumerHarness );
        SC_THREAD( sample );
        SC_THREAD( sink );
    }

    void sample()
    {
        pace();
        expectEqual( label, childPort->readNonBlocking().value, STATUS_INITIAL );
    }

    void sink()
    {
        while (true) {
            DownT v;
            childPort->read( v );
            ++beats;
        }
    }
};

template <class UpT, class DownT, payloadCopy Copy>
struct statusInitialUpPortProducerHarness : sc_core::sc_module
{
    status_channel<UpT> upChan;
    status_out<UpT> upPort;
    status_out<DownT> childPort;
    status_port_thunker<UpT, DownT, Copy> thunker;
    const char* label;
    int beats = 0;

    statusInitialUpPortProducerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), upChan( "upChan", "tb", STATUS_INITIAL ), upPort( "upPort" ),
        childPort( "childPort" ), thunker( "thunker", upPort, childPort, "tb" ), label( label_ )
    {
        upPort( upChan );
        SC_HAS_PROCESS( statusInitialUpPortProducerHarness );
        SC_THREAD( sample );
        SC_THREAD( sink );
    }

    void sample()
    {
        pace();
        expectEqual( label, childPort->readNonBlocking().value, STATUS_INITIAL );
        expectEqual( label, upChan.readNonBlocking().value, STATUS_INITIAL );
    }

    void sink()
    {
        while (true) {
            UpT v;
            upChan.read( v );
            ++beats;
        }
    }
};

// Two thunkers in a chain, as a transit container produces: the inner one's up
// side is a port bound to the outer one's owned channel. A container builds its
// children before its own members, so the inner seed can run first; it must
// still see the parent's value. Both construction orders are run.
template <bool InnerFirst>
struct statusChainConsumerHarness : sc_core::sc_module
{
    using Outer = status_port_thunker<maskASt, maskBSt, payloadCopy::packed>;
    using Inner = status_port_thunker<maskBSt, maskASt, payloadCopy::packed>;
    status_channel<maskASt> upChan;
    status_in<maskBSt> midPort;
    status_in<maskASt> childPort;
    std::unique_ptr<Outer> outer;
    std::unique_ptr<Inner> inner;
    const char* label;
    int beats = 0;

    statusChainConsumerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), upChan( "upChan", "tb", STATUS_INITIAL ), midPort( "midPort" ),
        childPort( "childPort" ), label( label_ )
    {
        if (InnerFirst) inner = std::make_unique<Inner>( "inner", midPort, childPort, "tb" );
        outer = std::make_unique<Outer>( "outer", upChan, midPort, "tb" );
        if (!InnerFirst) inner = std::make_unique<Inner>( "inner", midPort, childPort, "tb" );
        SC_HAS_PROCESS( statusChainConsumerHarness );
        SC_THREAD( sample );
        SC_THREAD( sink );
    }

    void sample()
    {
        pace();
        expectEqual( label, childPort->readNonBlocking().value, STATUS_INITIAL );
    }

    void sink()
    {
        while (true) {
            maskASt v;
            childPort->read( v );
            ++beats;
        }
    }
};

template <bool InnerFirst>
struct statusChainProducerHarness : sc_core::sc_module
{
    using Outer = status_port_thunker<maskASt, maskBSt, payloadCopy::packed>;
    using Inner = status_port_thunker<maskBSt, maskASt, payloadCopy::packed>;
    status_channel<maskASt> upChan;
    status_out<maskBSt> midPort;
    status_out<maskASt> childPort;
    std::unique_ptr<Outer> outer;
    std::unique_ptr<Inner> inner;
    const char* label;
    int beats = 0;

    statusChainProducerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), upChan( "upChan", "tb", STATUS_INITIAL ), midPort( "midPort" ),
        childPort( "childPort" ), label( label_ )
    {
        if (InnerFirst) inner = std::make_unique<Inner>( "inner", midPort, childPort, "tb" );
        outer = std::make_unique<Outer>( "outer", upChan, midPort, "tb" );
        if (!InnerFirst) inner = std::make_unique<Inner>( "inner", midPort, childPort, "tb" );
        SC_HAS_PROCESS( statusChainProducerHarness );
        SC_THREAD( sample );
        SC_THREAD( sink );
    }

    void sample()
    {
        pace();
        expectEqual( label, childPort->readNonBlocking().value, STATUS_INITIAL );
        expectEqual( label, upChan.readNonBlocking().value, STATUS_INITIAL );
    }

    void sink()
    {
        while (true) {
            maskASt v;
            upChan.read( v );
            ++beats;
        }
    }
};

// A child producer that writes before its first wait() may run before or after
// the adapter's thread; the kernel does not fix the order. The write must reach
// the parent either way, so both creation orders are run.
static constexpr std::uint32_t STATUS_TIME_ZERO = 0x1234u;

template <class UpT, class DownT, payloadCopy Copy, bool WriterFirst>
struct statusTimeZeroProducerHarness : sc_core::sc_module
{
    status_channel<UpT> upChan;
    status_out<DownT> childPort;
    std::unique_ptr<status_port_thunker<UpT, DownT, Copy>> thunker;
    int beats = 0;

    statusTimeZeroProducerHarness( sc_core::sc_module_name n )
      : sc_core::sc_module( n ), upChan( "upChan", "tb", STATUS_INITIAL ), childPort( "childPort" )
    {
        SC_HAS_PROCESS( statusTimeZeroProducerHarness );
        if (WriterFirst) SC_THREAD( drive );
        thunker = std::make_unique<status_port_thunker<UpT, DownT, Copy>>( "thunker", upChan, childPort, "tb" );
        if (!WriterFirst) SC_THREAD( drive );
        SC_THREAD( sink );
    }

    void drive()
    {
        DownT v;
        v.value = STATUS_TIME_ZERO;
        childPort->write( v );
    }

    void sink()
    {
        while (true) {
            UpT v;
            upChan.read( v );
            ++beats;
        }
    }
};

// status notification semantics. read() cannot tell a value change from a
// command, so a transparent bridge raises exactly one far-side notification per
// near-side one. The sequence mixes the three writers: write() drops a repeat
// of the published value, reg_write_cmd() always notifies, reg_write() never
// does. The same sequence also drives a plain reference channel, so the pinned
// count is what the channel itself does.
static const int STATUS_SEQUENCE_NOTIFICATIONS = 4;

template <class T, class Writer>
static void statusCommandSequence( Writer* w )
{
    T x, y;
    x.value = dataVal( 0 );
    y.value = dataVal( 1 );
    pace(); w->write( x );          // notifies
    pace(); w->write( x );          // repeat of the published value: silent
    pace(); w->reg_write_cmd( x );  // command: notifies although unchanged
    pace(); w->reg_write_cmd( x );  // notifies again
    pace(); w->reg_write( y );      // silent update
    pace(); w->write( x );          // differs from the silent value: notifies
}

template <class UpT, class DownT, payloadCopy Copy>
struct statusCommandConsumerHarness : sc_core::sc_module
{
    status_channel<UpT> refChan;
    status_channel<UpT> upChan;
    status_in<DownT> childPort;
    status_port_thunker<UpT, DownT, Copy> thunker;
    const char* label;
    int refBeats = 0;
    int beats = 0;

    statusCommandConsumerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), refChan( "refChan", "tb" ), upChan( "upChan", "tb" ),
        childPort( "childPort" ), thunker( "thunker", upChan, childPort, "tb" ), label( label_ )
    {
        SC_HAS_PROCESS( statusCommandConsumerHarness );
        SC_THREAD( driveRef );
        SC_THREAD( drive );
        SC_THREAD( refSink );
        SC_THREAD( sink );
    }

    void driveRef() { statusCommandSequence<UpT>( &refChan ); }
    void drive() { statusCommandSequence<UpT>( &upChan ); }

    void refSink()
    {
        while (true) {
            UpT v;
            refChan.read( v );
            ++refBeats;
        }
    }

    void sink()
    {
        while (true) {
            DownT v;
            childPort->read( v );
            ++beats;
            expectEqual( label, v.value, bridged( dataVal( 0 ), Copy ) );
        }
    }
};

template <class UpT, class DownT, payloadCopy Copy>
struct statusCommandProducerHarness : sc_core::sc_module
{
    status_channel<DownT> refChan;
    status_channel<UpT> upChan;
    status_out<DownT> childPort;
    status_port_thunker<UpT, DownT, Copy> thunker;
    const char* label;
    int refBeats = 0;
    int beats = 0;

    statusCommandProducerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), refChan( "refChan", "tb" ), upChan( "upChan", "tb" ),
        childPort( "childPort" ), thunker( "thunker", upChan, childPort, "tb" ), label( label_ )
    {
        SC_HAS_PROCESS( statusCommandProducerHarness );
        SC_THREAD( driveRef );
        SC_THREAD( drive );
        SC_THREAD( refSink );
        SC_THREAD( sink );
    }

    void driveRef() { statusCommandSequence<DownT>( &refChan ); }
    void drive() { statusCommandSequence<DownT>( childPort.operator->() ); }

    void refSink()
    {
        while (true) {
            DownT v;
            refChan.read( v );
            ++refBeats;
        }
    }

    void sink()
    {
        while (true) {
            UpT v;
            upChan.read( v );
            ++beats;
            expectEqual( label, v.value, bridged( dataVal( 0 ), Copy ) );
        }
    }
};

// ===========================================================================
// pop_ack - the payload travels on the acknowledge, opposite to the request.
// ===========================================================================
template <class UpT, class DownT, payloadCopy Copy>
struct popAckConsumerHarness : sc_core::sc_module
{
    pop_ack_channel<UpT> upChan;
    pop_ack_in<DownT> childPort;
    pop_ack_port_thunker<UpT, DownT, Copy> thunker;
    const char* label;
    int beats = 0;

    popAckConsumerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), upChan( "upChan", "tb" ), childPort( "childPort" ),
        thunker( "thunker", upChan, childPort, "tb" ), label( label_ )
    {
        SC_HAS_PROCESS( popAckConsumerHarness );
        SC_THREAD( drive );
        SC_THREAD( sink );
    }

    void drive()
    {
        for (int i = 0; i < TRANSFERS; ++i) {
            UpT v;
            upChan.pop( v );
            expectEqual( label, v.value, bridged( dataVal( i ), Copy ) );
        }
    }

    void sink()
    {
        for (int i = 0;; ++i) {
            childPort->popReceive();
            ++beats;
            DownT v;
            v.value = dataVal( i );
            childPort->ack( v );
        }
    }
};

template <class UpT, class DownT, payloadCopy Copy>
struct popAckProducerHarness : sc_core::sc_module
{
    pop_ack_channel<UpT> upChan;
    pop_ack_out<DownT> childPort;
    pop_ack_port_thunker<UpT, DownT, Copy> thunker;
    const char* label;
    int beats = 0;

    popAckProducerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), upChan( "upChan", "tb" ), childPort( "childPort" ),
        thunker( "thunker", upChan, childPort, "tb" ), label( label_ )
    {
        SC_HAS_PROCESS( popAckProducerHarness );
        SC_THREAD( drive );
        SC_THREAD( sink );
    }

    void drive()
    {
        for (int i = 0; i < TRANSFERS; ++i) {
            DownT v;
            childPort->pop( v );
            expectEqual( label, v.value, bridged( dataVal( i ), Copy ) );
        }
    }

    void sink()
    {
        for (int i = 0;; ++i) {
            upChan.popReceive();
            ++beats;
            UpT v;
            v.value = dataVal( i );
            upChan.ack( v );
        }
    }
};

// ===========================================================================
// memory and apb - both the write-data leg and the read-response leg, which is
// why data_t gates four call sites while addr_t gates two. The two protocols
// share the request / complete-on-read handshake, so one harness serves both.
// ===========================================================================
template <template <class, class> class Chan, template <class, class> class InPort,
          template <class, class, class, class, payloadCopy, payloadCopy> class Thunker,
          class UpA, class UpD, class DownA, class DownD, payloadCopy AddrCopy, payloadCopy DataCopy,
          bool ResponseAware = false>
struct reqCompConsumerHarness : sc_core::sc_module
{
    Chan<UpA, UpD> upChan;
    InPort<DownA, DownD> childPort;
    Thunker<UpA, UpD, DownA, DownD, AddrCopy, DataCopy> thunker;
    const char* label;
    int beats = 0;

    reqCompConsumerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), upChan( "upChan", "tb" ), childPort( "childPort" ),
        thunker( "thunker", upChan, childPort, "tb" ), label( label_ )
    {
        SC_HAS_PROCESS( reqCompConsumerHarness );
        SC_THREAD( drive );
        SC_THREAD( sink );
    }

    void drive()
    {
        for (int i = 0; i < TRANSFERS; ++i) {
            UpA addr;
            UpD data;
            addr.value = addrVal( i );
            data.value = dataVal( i );
            if constexpr (ResponseAware) {
                const bool slverr = upChan.requestWithResponse( true, addr, data );
                expectEqual( label, slverr ? 1u : 0u, i % 2 == 0 ? 1u : 0u );
            } else {
                upChan.request( true, addr, data );
            }
            pace();
            UpD readData;
            if constexpr (ResponseAware) {
                const bool slverr = upChan.requestWithResponse( false, addr, readData );
                expectEqual( label, slverr ? 1u : 0u, i % 2 != 0 ? 1u : 0u );
            } else {
                upChan.request( false, addr, readData );
            }
            expectEqual( label, readData.value, bridged( dataVal( i ), DataCopy ) );
        }
    }

    void sink()
    {
        // One transaction per iteration, write and read alternating.
        for (int t = 0;; ++t) {
            bool isWrite = false;
            DownA addr;
            DownD data;
            childPort->reqReceive( isWrite, addr, data );
            ++beats;
            const int i = t / 2;
            if (t < 2 * TRANSFERS) {
                expectEqual( label, isWrite ? 1u : 0u, ( t % 2 ) == 0 ? 1u : 0u );
                expectEqual( label, addr.value, bridged( addrVal( i ), AddrCopy ) );
                if (isWrite) expectEqual( label, data.value, bridged( dataVal( i ), DataCopy ) );
            }
            // Alternate errored writes and reads so both response paths are checked.
            const bool responseError = (t % 4 == 0) || (t % 4 == 3);
            if constexpr (ResponseAware) {
                if (isWrite) {
                    childPort->complete( data, responseError );
                } else {
                    DownD resp;
                    resp.value = dataVal( i );
                    childPort->complete( resp, responseError );
                }
            } else if (!isWrite) {
                DownD resp;
                resp.value = dataVal( i );
                childPort->complete( resp );
            }
        }
    }
};

template <template <class, class> class Chan, template <class, class> class OutPort,
          template <class, class, class, class, payloadCopy, payloadCopy> class Thunker,
          class UpA, class UpD, class DownA, class DownD, payloadCopy AddrCopy, payloadCopy DataCopy,
          bool ResponseAware = false>
struct reqCompProducerHarness : sc_core::sc_module
{
    Chan<UpA, UpD> upChan;
    OutPort<DownA, DownD> childPort;
    Thunker<UpA, UpD, DownA, DownD, AddrCopy, DataCopy> thunker;
    const char* label;
    int beats = 0;

    reqCompProducerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), upChan( "upChan", "tb" ), childPort( "childPort" ),
        thunker( "thunker", upChan, childPort, "tb" ), label( label_ )
    {
        SC_HAS_PROCESS( reqCompProducerHarness );
        SC_THREAD( drive );
        SC_THREAD( sink );
    }

    void drive()
    {
        for (int i = 0; i < TRANSFERS; ++i) {
            DownA addr;
            DownD data;
            addr.value = addrVal( i );
            data.value = dataVal( i );
            if constexpr (ResponseAware) {
                const bool slverr = childPort->requestWithResponse( true, addr, data );
                expectEqual( label, slverr ? 1u : 0u, i % 2 == 0 ? 1u : 0u );
            } else {
                childPort->request( true, addr, data );
            }
            pace();
            DownD readData;
            if constexpr (ResponseAware) {
                const bool slverr = childPort->requestWithResponse( false, addr, readData );
                expectEqual( label, slverr ? 1u : 0u, i % 2 != 0 ? 1u : 0u );
            } else {
                childPort->request( false, addr, readData );
            }
            expectEqual( label, readData.value, bridged( dataVal( i ), DataCopy ) );
        }
    }

    void sink()
    {
        for (int t = 0;; ++t) {
            bool isWrite = false;
            UpA addr;
            UpD data;
            upChan.reqReceive( isWrite, addr, data );
            ++beats;
            const int i = t / 2;
            if (t < 2 * TRANSFERS) {
                expectEqual( label, isWrite ? 1u : 0u, ( t % 2 ) == 0 ? 1u : 0u );
                expectEqual( label, addr.value, bridged( addrVal( i ), AddrCopy ) );
                if (isWrite) expectEqual( label, data.value, bridged( dataVal( i ), DataCopy ) );
            }
            // Alternate errored writes and reads so both response paths are checked.
            const bool responseError = (t % 4 == 0) || (t % 4 == 3);
            if constexpr (ResponseAware) {
                if (isWrite) {
                    upChan.complete( data, responseError );
                } else {
                    UpD resp;
                    resp.value = dataVal( i );
                    upChan.complete( resp, responseError );
                }
            } else if (!isWrite) {
                UpD resp;
                resp.value = dataVal( i );
                upChan.complete( resp );
            }
        }
    }
};

template <class UpA, class UpD, class DownA, class DownD, payloadCopy AddrCopy, payloadCopy DataCopy>
using memoryConsumerHarness = reqCompConsumerHarness<memory_channel, memory_in, memory_port_thunker,
                                                     UpA, UpD, DownA, DownD, AddrCopy, DataCopy>;
template <class UpA, class UpD, class DownA, class DownD, payloadCopy AddrCopy, payloadCopy DataCopy>
using memoryProducerHarness = reqCompProducerHarness<memory_channel, memory_out, memory_port_thunker,
                                                     UpA, UpD, DownA, DownD, AddrCopy, DataCopy>;
template <class UpA, class UpD, class DownA, class DownD, payloadCopy AddrCopy, payloadCopy DataCopy>
using apbConsumerHarness = reqCompConsumerHarness<apb_channel, apb_in, apb_port_thunker,
                                                  UpA, UpD, DownA, DownD, AddrCopy, DataCopy, true>;
template <class UpA, class UpD, class DownA, class DownD, payloadCopy AddrCopy, payloadCopy DataCopy>
using apbProducerHarness = reqCompProducerHarness<apb_channel, apb_out, apb_port_thunker,
                                                  UpA, UpD, DownA, DownD, AddrCopy, DataCopy, true>;
// Posted writes: plain request(), forwarded posted, never completed.
template <class UpA, class UpD, class DownA, class DownD, payloadCopy AddrCopy, payloadCopy DataCopy>
using apbPostedConsumerHarness = reqCompConsumerHarness<apb_channel, apb_in, apb_port_thunker,
                                                        UpA, UpD, DownA, DownD, AddrCopy, DataCopy, false>;
template <class UpA, class UpD, class DownA, class DownD, payloadCopy AddrCopy, payloadCopy DataCopy>
using apbPostedProducerHarness = reqCompProducerHarness<apb_channel, apb_out, apb_port_thunker,
                                                        UpA, UpD, DownA, DownD, AddrCopy, DataCopy, false>;

// ===========================================================================
// external_reg - the register-write leg and the read-back leg are independent,
// which is why one data_t gates four sites and each shape runs two threads.
// ===========================================================================
template <class UpT, class DownT, payloadCopy Copy>
struct externalRegConsumerHarness : sc_core::sc_module
{
    external_reg_channel<UpT> upChan;
    external_reg_in<DownT> childPort;
    external_reg_port_thunker<UpT, DownT, Copy> thunker;
    const char* label;
    int beats = 0;

    externalRegConsumerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), upChan( "upChan", "tb" ), childPort( "childPort" ),
        thunker( "thunker", upChan, childPort, "tb" ), label( label_ )
    {
        SC_HAS_PROCESS( externalRegConsumerHarness );
        SC_THREAD( drive );
        SC_THREAD( readBack );
        SC_THREAD( echo );
    }

    void drive()
    {
        for (int i = 0; i < TRANSFERS; ++i) {
            pace();
            UpT v;
            v.value = dataVal( i );
            upChan.reg_write_cmd( v );
        }
    }

    void readBack()
    {
        for (int i = 0;; ++i) {
            UpT v;
            upChan.reg_read( v );
            ++beats;
            // Two hops, down then up; the second is idempotent on an already
            // bridged value, so the expectation is the same either way.
            if (i < TRANSFERS) expectEqual( label, v.value, bridged( dataVal( i ), Copy ) );
        }
    }

    void echo()
    {
        for (int i = 0;; ++i) {
            DownT v;
            childPort->read( v );
            ++beats;
            if (i < TRANSFERS) expectEqual( label, v.value, bridged( dataVal( i ), Copy ) );
            childPort->write( v );
        }
    }
};

template <class UpT, class DownT, payloadCopy Copy>
struct externalRegProducerHarness : sc_core::sc_module
{
    external_reg_channel<UpT> upChan;
    external_reg_out<DownT> childPort;
    external_reg_port_thunker<UpT, DownT, Copy> thunker;
    const char* label;
    int beats = 0;

    externalRegProducerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), upChan( "upChan", "tb" ), childPort( "childPort" ),
        thunker( "thunker", upChan, childPort, "tb" ), label( label_ )
    {
        SC_HAS_PROCESS( externalRegProducerHarness );
        SC_THREAD( drive );
        SC_THREAD( readBack );
        SC_THREAD( echo );
    }

    void drive()
    {
        for (int i = 0; i < TRANSFERS; ++i) {
            pace();
            DownT v;
            v.value = dataVal( i );
            childPort->reg_write_cmd( v );
        }
    }

    void readBack()
    {
        for (int i = 0;; ++i) {
            DownT v;
            childPort->reg_read( v );
            ++beats;
            if (i < TRANSFERS) expectEqual( label, v.value, bridged( dataVal( i ), Copy ) );
        }
    }

    void echo()
    {
        for (int i = 0;; ++i) {
            UpT v;
            upChan.read( v );
            ++beats;
            if (i < TRANSFERS) expectEqual( label, v.value, bridged( dataVal( i ), Copy ) );
            upChan.write( v );
        }
    }
};

// external_reg leg separation. A command (reg_write_cmd) notifies the owner and
// leaves both mirrors alone; the owner's mirror publication (update_mirror)
// crosses to the driver as a mirror update with its notification. Values that
// originate on one side are checked unconverted on that side, so a mirror
// echoed back through the bridge (and truncated by the packed arm) fails.
template <class T>
static T payloadOf( std::uint32_t v )
{
    T out;
    out.value = v;
    return out;
}

// Parent driver on upChan, child register owner behind the bridge.
template <class UpT, class DownT, payloadCopy Copy>
struct externalRegMirrorConsumerHarness : sc_core::sc_module
{
    external_reg_channel<UpT> upChan;
    external_reg_in<DownT> childPort;
    external_reg_port_thunker<UpT, DownT, Copy> thunker;
    const char* label;
    int cmdBeats = 0;
    int readBackBeats = 0;
    int upMirrorEvents = 0;
    int downMirrorEvents = 0;

    externalRegMirrorConsumerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), upChan( "upChan", "tb" ), childPort( "childPort" ),
        thunker( "thunker", upChan, childPort, "tb" ), label( label_ )
    {
        SC_HAS_PROCESS( externalRegMirrorConsumerHarness );
        SC_THREAD( drive );
        SC_THREAD( ownerCommands );
        SC_THREAD( driverReadBack );
        SC_THREAD( upMirrorWatch );
        SC_THREAD( downMirrorWatch );
    }

    void drive()
    {
        pace(); upChan.reg_write_cmd( payloadOf<UpT>( dataVal( 0 ) ) );
        pace(); upChan.reg_write_cmd( payloadOf<UpT>( dataVal( 0 ) ) );
        pace();
        expectEqual( label, cmdBeats, 2 );
        expectEqual( label, childPort->readNonBlocking().value, 0 );
        expectEqual( label, upChan.readNonBlocking().value, 0 );
        expectEqual( label, upMirrorEvents, 0 );
        expectEqual( label, downMirrorEvents, 0 );

        childPort->update_mirror( payloadOf<DownT>( dataVal( 1 ) ) );
        pace();
        expectEqual( label, upChan.readNonBlocking().value, bridged( dataVal( 1 ), Copy ) );
        expectEqual( label, childPort->readNonBlocking().value, dataVal( 1 ) );
        expectEqual( label, cmdBeats, 2 );
        expectEqual( label, upMirrorEvents, 1 );
        expectEqual( label, downMirrorEvents, 1 );

        upChan.reg_write_cmd( payloadOf<UpT>( dataVal( 2 ) ) );
        pace();
        expectEqual( label, cmdBeats, 3 );
        expectEqual( label, childPort->readNonBlocking().value, dataVal( 1 ) );
        expectEqual( label, upChan.readNonBlocking().value, bridged( dataVal( 1 ), Copy ) );
        expectEqual( label, upMirrorEvents, 1 );
        expectEqual( label, downMirrorEvents, 1 );

        // Two publications one delta apart: the bridge's echo of the first
        // must not overwrite the second on either side.
        childPort->update_mirror( payloadOf<DownT>( dataVal( 3 ) ) );
        sc_core::wait( sc_core::SC_ZERO_TIME );
        childPort->update_mirror( payloadOf<DownT>( dataVal( 4 ) ) );
        pace();
        expectEqual( label, childPort->readNonBlocking().value, dataVal( 4 ) );
        expectEqual( label, upChan.readNonBlocking().value, bridged( dataVal( 4 ), Copy ) );

        // Read-back: the repeat is dropped at the source and so crosses once.
        childPort->write( payloadOf<DownT>( dataVal( 5 ) ) );
        pace();
        childPort->write( payloadOf<DownT>( dataVal( 5 ) ) );
        pace();
        expectEqual( label, readBackBeats, 1 );
    }

    void ownerCommands()
    {
        for (int i = 0;; ++i) {
            DownT v;
            childPort->read( v );
            ++cmdBeats;
            expectEqual( label, v.value, bridged( dataVal( i < 2 ? 0 : 2 ), Copy ) );
        }
    }

    void driverReadBack()
    {
        while (true) {
            UpT v;
            upChan.reg_read( v );
            ++readBackBeats;
            expectEqual( label, v.value, bridged( dataVal( 5 ), Copy ) );
        }
    }

    void upMirrorWatch() { while (true) { upChan.wait_mirror(); ++upMirrorEvents; } }
    void downMirrorWatch() { while (true) { childPort->wait_mirror(); ++downMirrorEvents; } }
};

// Child driver behind the bridge, parent register owner on upChan.
template <class UpT, class DownT, payloadCopy Copy>
struct externalRegMirrorProducerHarness : sc_core::sc_module
{
    external_reg_channel<UpT> upChan;
    external_reg_out<DownT> childPort;
    external_reg_port_thunker<UpT, DownT, Copy> thunker;
    const char* label;
    int cmdBeats = 0;
    int readBackBeats = 0;
    int upMirrorEvents = 0;
    int downMirrorEvents = 0;

    externalRegMirrorProducerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), upChan( "upChan", "tb" ), childPort( "childPort" ),
        thunker( "thunker", upChan, childPort, "tb" ), label( label_ )
    {
        SC_HAS_PROCESS( externalRegMirrorProducerHarness );
        SC_THREAD( drive );
        SC_THREAD( ownerCommands );
        SC_THREAD( driverReadBack );
        SC_THREAD( upMirrorWatch );
        SC_THREAD( downMirrorWatch );
    }

    void drive()
    {
        pace(); childPort->reg_write_cmd( payloadOf<DownT>( dataVal( 0 ) ) );
        pace(); childPort->reg_write_cmd( payloadOf<DownT>( dataVal( 0 ) ) );
        pace();
        expectEqual( label, cmdBeats, 2 );
        expectEqual( label, upChan.readNonBlocking().value, 0 );
        expectEqual( label, childPort->readNonBlocking().value, 0 );
        expectEqual( label, upMirrorEvents, 0 );
        expectEqual( label, downMirrorEvents, 0 );

        upChan.update_mirror( payloadOf<UpT>( dataVal( 1 ) ) );
        pace();
        expectEqual( label, childPort->readNonBlocking().value, bridged( dataVal( 1 ), Copy ) );
        expectEqual( label, upChan.readNonBlocking().value, dataVal( 1 ) );
        expectEqual( label, cmdBeats, 2 );
        expectEqual( label, upMirrorEvents, 1 );
        expectEqual( label, downMirrorEvents, 1 );

        childPort->reg_write_cmd( payloadOf<DownT>( dataVal( 2 ) ) );
        pace();
        expectEqual( label, cmdBeats, 3 );
        expectEqual( label, upChan.readNonBlocking().value, dataVal( 1 ) );
        expectEqual( label, childPort->readNonBlocking().value, bridged( dataVal( 1 ), Copy ) );
        expectEqual( label, upMirrorEvents, 1 );
        expectEqual( label, downMirrorEvents, 1 );

        upChan.update_mirror( payloadOf<UpT>( dataVal( 3 ) ) );
        sc_core::wait( sc_core::SC_ZERO_TIME );
        upChan.update_mirror( payloadOf<UpT>( dataVal( 4 ) ) );
        pace();
        expectEqual( label, upChan.readNonBlocking().value, dataVal( 4 ) );
        expectEqual( label, childPort->readNonBlocking().value, bridged( dataVal( 4 ), Copy ) );

        upChan.write( payloadOf<UpT>( dataVal( 5 ) ) );
        pace();
        upChan.write( payloadOf<UpT>( dataVal( 5 ) ) );
        pace();
        expectEqual( label, readBackBeats, 1 );
    }

    void ownerCommands()
    {
        for (int i = 0;; ++i) {
            UpT v;
            upChan.read( v );
            ++cmdBeats;
            expectEqual( label, v.value, bridged( dataVal( i < 2 ? 0 : 2 ), Copy ) );
        }
    }

    void driverReadBack()
    {
        while (true) {
            DownT v;
            childPort->reg_read( v );
            ++readBackBeats;
            expectEqual( label, v.value, bridged( dataVal( 5 ), Copy ) );
        }
    }

    void upMirrorWatch() { while (true) { upChan.wait_mirror(); ++upMirrorEvents; } }
    void downMirrorWatch() { while (true) { childPort->wait_mirror(); ++downMirrorEvents; } }
};

// external_reg mirror publisher: the owner publishes back to back and the
// driver side must settle on the owner's last value, with the owner's own
// mirror never written by the bridge. One sequence runs in all four shapes.
// Publications land in one delta, one delta apart and 1 ns apart, and one
// returns to the value before it. The lossy steps republish a value whose
// packed image the driver already holds, so the packed arm forwards a mirror
// that does not change. Where the shape leaves the driver-side mirror
// writable (the consumer shapes' parent channel), an owner publication in the
// same delta as a stray write there overwrites it, and the stray write never
// reaches the owner's mirror.
template <class OwnerT, payloadCopy Copy>
struct externalRegMirrorPublisher : sc_core::sc_module
{
    const char* label;
    std::uint32_t published = 0;
    int ownerOverwrites = 0;

    externalRegMirrorPublisher( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), label( label_ )
    {
        SC_HAS_PROCESS( externalRegMirrorPublisher );
        SC_THREAD( publish );
        SC_THREAD( ownerWatch );
    }

    virtual external_reg_in_if<OwnerT>* owner() = 0;
    virtual std::uint32_t driverMirror() = 0;
    virtual void stray( std::uint32_t ) {}

    void post( std::uint32_t v )
    {
        published = v;
        owner()->update_mirror( payloadOf<OwnerT>( v ) );
    }

    void settle()
    {
        pace();
        expectEqual( label, driverMirror(), bridged( published, Copy ) );
        expectEqual( label, owner()->readNonBlocking().value, published );
    }

    void publish()
    {
        pace();
        post( dataVal( 0 ) );
        post( dataVal( 1 ) );
        settle();
        post( dataVal( 2 ) );
        sc_core::wait( sc_core::SC_ZERO_TIME );
        post( dataVal( 3 ) );
        settle();
        post( dataVal( 4 ) );
        sc_core::wait( 1, sc_core::SC_NS );
        post( dataVal( 5 ) );
        settle();
        post( dataVal( 5 ) & PAYLOAD_MASK );
        settle();
        post( dataVal( 6 ) );
        settle();
        post( dataVal( 7 ) );
        sc_core::wait( sc_core::SC_ZERO_TIME );
        post( dataVal( 6 ) );
        settle();
        post( dataVal( 8 ) );
        post( dataVal( 8 ) & PAYLOAD_MASK );
        sc_core::wait( sc_core::SC_ZERO_TIME );
        post( dataVal( 9 ) );
        settle();
        stray( dataVal( 10 ) );
        post( dataVal( 11 ) );
        settle();
        stray( dataVal( 13 ) );
        post( dataVal( 12 ) );
        settle();
        expectEqual( label, ownerOverwrites, 0 );
    }

    // Every change of the owner's mirror must be the owner's own publication.
    void ownerWatch()
    {
        while (true) {
            owner()->wait_mirror();
            if (owner()->readNonBlocking().value != published) ++ownerOverwrites;
        }
    }
};

// connections shape: parent driver on upChan, child owner behind the bridge.
template <class UpT, class DownT, payloadCopy Copy>
struct externalRegPublishConsumerHarness : externalRegMirrorPublisher<DownT, Copy>
{
    external_reg_channel<UpT> upChan;
    external_reg_in<DownT> childPort;
    external_reg_port_thunker<UpT, DownT, Copy> thunker;

    externalRegPublishConsumerHarness( sc_core::sc_module_name n, const char* label_ )
      : externalRegMirrorPublisher<DownT, Copy>( n, label_ ),
        upChan( "upChan", "tb" ), childPort( "childPort" ),
        thunker( "thunker", upChan, childPort, "tb" ) {}

    external_reg_in_if<DownT>* owner() override { return childPort.operator->(); }
    std::uint32_t driverMirror() override { return upChan.readNonBlocking().value; }
    void stray( std::uint32_t v ) override { upChan.update_mirror( payloadOf<UpT>( v ) ); }
};

// connectionMap shape: as above through an unbound parent in port.
template <class UpT, class DownT, payloadCopy Copy>
struct externalRegPublishUpPortConsumerHarness : externalRegMirrorPublisher<DownT, Copy>
{
    external_reg_channel<UpT> upChan;
    external_reg_in<UpT> upPort;
    external_reg_in<DownT> childPort;
    external_reg_port_thunker<UpT, DownT, Copy> thunker;

    externalRegPublishUpPortConsumerHarness( sc_core::sc_module_name n, const char* label_ )
      : externalRegMirrorPublisher<DownT, Copy>( n, label_ ),
        upChan( "upChan", "tb" ), upPort( "upPort" ), childPort( "childPort" ),
        thunker( "thunker", upPort, childPort, "tb" )
    {
        upPort( upChan );
    }

    external_reg_in_if<DownT>* owner() override { return childPort.operator->(); }
    std::uint32_t driverMirror() override { return upChan.readNonBlocking().value; }
    void stray( std::uint32_t v ) override { upChan.update_mirror( payloadOf<UpT>( v ) ); }
};

// producer (out) shape: parent owner on upChan, child driver behind the bridge.
template <class UpT, class DownT, payloadCopy Copy>
struct externalRegPublishProducerHarness : externalRegMirrorPublisher<UpT, Copy>
{
    external_reg_channel<UpT> upChan;
    external_reg_out<DownT> childPort;
    external_reg_port_thunker<UpT, DownT, Copy> thunker;

    externalRegPublishProducerHarness( sc_core::sc_module_name n, const char* label_ )
      : externalRegMirrorPublisher<UpT, Copy>( n, label_ ),
        upChan( "upChan", "tb" ), childPort( "childPort" ),
        thunker( "thunker", upChan, childPort, "tb" ) {}

    external_reg_in_if<UpT>* owner() override { return &upChan; }
    std::uint32_t driverMirror() override { return childPort->readNonBlocking().value; }
};

// producer (out) port shape: as above through an unbound parent out port.
template <class UpT, class DownT, payloadCopy Copy>
struct externalRegPublishUpPortProducerHarness : externalRegMirrorPublisher<UpT, Copy>
{
    external_reg_channel<UpT> upChan;
    external_reg_out<UpT> upPort;
    external_reg_out<DownT> childPort;
    external_reg_port_thunker<UpT, DownT, Copy> thunker;

    externalRegPublishUpPortProducerHarness( sc_core::sc_module_name n, const char* label_ )
      : externalRegMirrorPublisher<UpT, Copy>( n, label_ ),
        upChan( "upChan", "tb" ), upPort( "upPort" ), childPort( "childPort" ),
        thunker( "thunker", upPort, childPort, "tb" )
    {
        upPort( upChan );
    }

    external_reg_in_if<UpT>* owner() override { return &upChan; }
    std::uint32_t driverMirror() override { return childPort->readNonBlocking().value; }
};

// ===========================================================================
// axi4_stream - the envelope is bridged member by member, one verdict per
// REQUIRED struct parameter (tdata_t, tid_t, tdest_t). tuser_t is an optional
// payload: it carries no verdict and, when present on both sides, always takes
// the packed arm, so the harness expects the packed value for it.
// ===========================================================================
template <class UpTDATA, class UpTID, class UpTDEST, class UpTUSER,
          class DownTDATA, class DownTID, class DownTDEST, class DownTUSER,
          payloadCopy TdataCopy, payloadCopy TidCopy, payloadCopy TdestCopy>
struct axi4StreamConsumerHarness : sc_core::sc_module
{
    using UpInfo = axi4StreamInfoSt<UpTDATA, UpTID, UpTDEST, UpTUSER>;
    using DownInfo = axi4StreamInfoSt<DownTDATA, DownTID, DownTDEST, DownTUSER>;

    axi4_stream_channel<UpTDATA, UpTID, UpTDEST, UpTUSER> upChan;
    axi4_stream_in<DownTDATA, DownTID, DownTDEST, DownTUSER> childPort;
    axi4_stream_port_thunker<UpTDATA, UpTID, UpTDEST,
                             DownTDATA, DownTID, DownTDEST,
                             TdataCopy, TidCopy, TdestCopy,
                             UpTUSER, DownTUSER> thunker;
    const char* label;
    int beats = 0;

    axi4StreamConsumerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), upChan( "upChan", "tb", BACKPRESSURE_ALLOWED ), childPort( "childPort" ),
        thunker( "thunker", upChan, childPort, "tb", BACKPRESSURE_ALLOWED ), label( label_ )
    {
        SC_HAS_PROCESS( axi4StreamConsumerHarness );
        SC_THREAD( drive );
        SC_THREAD( sink );
    }

    void drive()
    {
        for (int i = 0; i < TRANSFERS; ++i) {
            UpInfo info;
            info.tdata.value = dataVal( i );
            info.tid.value = idVal( i );
            info.tdest.value = destVal( i );
            info.tuser.value = userVal( i );
            info.tlast = ( i == TRANSFERS - 1 );
            info.tstrb[0] = Q_TRUE;
            info.tkeep[1] = Q_TRUE;
            upChan.sendInfo( info, std::nullopt );
        }
    }

    void sink()
    {
        for (int i = 0;; ++i) {
            DownInfo info;
            childPort->receiveInfo( info );
            ++beats;
            if (i >= TRANSFERS) continue;
            expectEqual( label, info.tdata.value, bridged( dataVal( i ), TdataCopy ) );
            expectEqual( label, info.tid.value, bridged( idVal( i ), TidCopy ) );
            expectEqual( label, info.tdest.value, bridged( destVal( i ), TdestCopy ) );
            // Optional tuser_t has no verdict: it always crosses packed.
            expectEqual( label, info.tuser.value, bridged( userVal( i ), payloadCopy::packed ) );
            // tlast and the byte qualifiers carry no verdict and must cross
            // unchanged.
            expectEqual( label, info.tlast ? 1u : 0u, ( i == TRANSFERS - 1 ) ? 1u : 0u );
            expectEqual( label, info.tstrb[0] == Q_TRUE ? 1u : 0u, 1u );
            expectEqual( label, info.tstrb[1] == Q_TRUE ? 1u : 0u, 0u );
            expectEqual( label, info.tkeep[0] == Q_TRUE ? 1u : 0u, 0u );
            expectEqual( label, info.tkeep[1] == Q_TRUE ? 1u : 0u, 1u );
        }
    }
};

template <class UpTDATA, class UpTID, class UpTDEST, class UpTUSER,
          class DownTDATA, class DownTID, class DownTDEST, class DownTUSER,
          payloadCopy TdataCopy, payloadCopy TidCopy, payloadCopy TdestCopy>
struct axi4StreamProducerHarness : sc_core::sc_module
{
    using UpInfo = axi4StreamInfoSt<UpTDATA, UpTID, UpTDEST, UpTUSER>;
    using DownInfo = axi4StreamInfoSt<DownTDATA, DownTID, DownTDEST, DownTUSER>;

    axi4_stream_channel<UpTDATA, UpTID, UpTDEST, UpTUSER> upChan;
    axi4_stream_out<DownTDATA, DownTID, DownTDEST, DownTUSER> childPort;
    axi4_stream_port_thunker<UpTDATA, UpTID, UpTDEST,
                             DownTDATA, DownTID, DownTDEST,
                             TdataCopy, TidCopy, TdestCopy,
                             UpTUSER, DownTUSER> thunker;
    const char* label;
    int beats = 0;

    axi4StreamProducerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), upChan( "upChan", "tb", BACKPRESSURE_ALLOWED ), childPort( "childPort" ),
        thunker( "thunker", upChan, childPort, "tb", BACKPRESSURE_ALLOWED ), label( label_ )
    {
        SC_HAS_PROCESS( axi4StreamProducerHarness );
        SC_THREAD( drive );
        SC_THREAD( sink );
    }

    void drive()
    {
        for (int i = 0; i < TRANSFERS; ++i) {
            DownInfo info;
            info.tdata.value = dataVal( i );
            info.tid.value = idVal( i );
            info.tdest.value = destVal( i );
            info.tuser.value = userVal( i );
            info.tlast = ( i == TRANSFERS - 1 );
            info.tstrb[0] = Q_TRUE;
            info.tkeep[1] = Q_TRUE;
            childPort->sendInfo( info, std::nullopt );
        }
    }

    void sink()
    {
        for (int i = 0;; ++i) {
            UpInfo info;
            upChan.receiveInfo( info );
            ++beats;
            if (i >= TRANSFERS) continue;
            expectEqual( label, info.tdata.value, bridged( dataVal( i ), TdataCopy ) );
            expectEqual( label, info.tid.value, bridged( idVal( i ), TidCopy ) );
            expectEqual( label, info.tdest.value, bridged( destVal( i ), TdestCopy ) );
            // Optional tuser_t has no verdict: it always crosses packed.
            expectEqual( label, info.tuser.value, bridged( userVal( i ), payloadCopy::packed ) );
            expectEqual( label, info.tlast ? 1u : 0u, ( i == TRANSFERS - 1 ) ? 1u : 0u );
            expectEqual( label, info.tstrb[0] == Q_TRUE ? 1u : 0u, 1u );
            expectEqual( label, info.tkeep[1] == Q_TRUE ? 1u : 0u, 1u );
        }
    }
};

// ===========================================================================
// axi_read / axi_write with matching optional user types and a non-default id
// width
// ===========================================================================
// axi_thunker_runtime.cpp covers the rest of these protocols. Here a user type
// shared by both sides takes copyPayload's identity arm, and IDW = 6 shows
// UpIDW/DownIDW are in use.
// The required payloads cross at a direct verdict, so they arrive whole.
static constexpr unsigned AXI_IDW = 6;
static std::uint32_t axiIdVal( int i ) { return (std::uint32_t)( 0x21 + i ); }

struct axiReadConsumerHarness : sc_core::sc_module
{
    using UpAddr = axiReadAddressSt<maskASt, maskASt, _axiIdT, AXI_IDW>;
    using DownAddr = axiReadAddressSt<maskBSt, maskASt, _axiIdT, AXI_IDW>;
    using UpResp = axiReadRespSt<maskASt, maskASt, _axiIdT, AXI_IDW>;
    using DownResp = axiReadRespSt<maskBSt, maskASt, _axiIdT, AXI_IDW>;

    axi_read_channel<maskASt, maskASt, maskASt, maskASt, _axiIdT, AXI_IDW> upChan;
    axi_read_in<maskBSt, maskBSt, maskASt, maskASt, _axiIdT, AXI_IDW> childPort;
    axi_read_port_thunker<maskASt, maskASt, maskBSt, maskBSt, payloadCopy::direct, payloadCopy::direct,
                          maskASt, maskASt, _axiIdT, AXI_IDW,
                          maskASt, maskASt, _axiIdT, AXI_IDW> thunker;
    const char* label = "axi_read optional same types";
    int beats = 0;

    axiReadConsumerHarness( sc_core::sc_module_name n )
      : sc_core::sc_module( n ), upChan( "upChan", "tb" ), childPort( "childPort" ),
        thunker( "thunker", upChan, childPort, "tb" )
    {
        SC_HAS_PROCESS( axiReadConsumerHarness );
        SC_THREAD( drive );
        SC_THREAD( sink );
    }

    void drive()
    {
        for (int i = 0; i < TRANSFERS; ++i) {
            UpAddr addr;
            addr.arid = (_axiIdT)axiIdVal( i );
            addr.araddr.value = addrVal( i );
            addr.arlen = 0;
            addr.arsize = 2;
            addr.arburst = AXIBURST_INCR;
            addr.user.value = userVal( i );
            upChan.sendAddr( addr, std::nullopt );
            UpResp resp;
            upChan.receiveData( resp );
            ++beats;
            expectEqual( label, resp.rid, axiIdVal( i ) );
            expectEqual( label, resp.rdata.value, dataVal( i ) );
            expectEqual( label, resp.rresp, AXIRESP_EXOKAY );
            expectEqual( label, resp.rlast ? 1u : 0u, 1u );
            expectEqual( label, resp.user.value, destVal( i ) );
        }
    }

    void sink()
    {
        for (int i = 0;; ++i) {
            DownAddr addr;
            childPort->receiveAddr( addr );
            if (i < TRANSFERS) {
                expectEqual( label, addr.arid, axiIdVal( i ) );
                expectEqual( label, addr.araddr.value, addrVal( i ) );
                expectEqual( label, addr.arburst, AXIBURST_INCR );
                expectEqual( label, addr.user.value, userVal( i ) );
            }
            DownResp resp;
            resp.rid = addr.arid;
            resp.rdata.value = dataVal( i );
            resp.rresp = AXIRESP_EXOKAY;
            resp.rlast = true;
            resp.user.value = destVal( i );
            childPort->sendData( resp );
        }
    }
};

struct axiWriteConsumerHarness : sc_core::sc_module
{
    using UpAddr = axiWriteAddressSt<maskASt, maskASt, _axiIdT, AXI_IDW>;
    using DownAddr = axiWriteAddressSt<maskBSt, maskASt, _axiIdT, AXI_IDW>;
    using UpData = axiWriteDataSt<maskASt, maskASt, maskASt, _axiIdT, AXI_IDW>;
    using DownData = axiWriteDataSt<maskBSt, maskBSt, maskASt, _axiIdT, AXI_IDW>;
    using UpResp = axiWriteRespSt<maskASt, _axiIdT, AXI_IDW>;
    using DownResp = axiWriteRespSt<maskASt, _axiIdT, AXI_IDW>;

    axi_write_channel<maskASt, maskASt, maskASt, maskASt, maskASt, maskASt, _axiIdT, AXI_IDW> upChan;
    axi_write_in<maskBSt, maskBSt, maskBSt, maskASt, maskASt, maskASt, _axiIdT, AXI_IDW> childPort;
    axi_write_port_thunker<maskASt, maskASt, maskASt, maskBSt, maskBSt, maskBSt,
                           payloadCopy::direct, payloadCopy::direct, payloadCopy::direct,
                           maskASt, maskASt, maskASt, _axiIdT, AXI_IDW,
                           maskASt, maskASt, maskASt, _axiIdT, AXI_IDW> thunker;
    const char* label = "axi_write optional same types";
    int beats = 0;

    axiWriteConsumerHarness( sc_core::sc_module_name n )
      : sc_core::sc_module( n ), upChan( "upChan", "tb" ), childPort( "childPort" ),
        thunker( "thunker", upChan, childPort, "tb" )
    {
        SC_HAS_PROCESS( axiWriteConsumerHarness );
        SC_THREAD( drive );
        SC_THREAD( sink );
    }

    void drive()
    {
        for (int i = 0; i < TRANSFERS; ++i) {
            UpAddr addr;
            addr.awid = (_axiIdT)axiIdVal( i );
            addr.awaddr.value = addrVal( i );
            addr.awlen = 0;
            addr.awsize = 2;
            addr.awburst = AXIBURST_INCR;
            addr.user.value = userVal( i );
            upChan.sendAddr( addr, std::nullopt );
            UpData data;
            data.wid = (_axiIdT)axiIdVal( i );
            data.wdata.value = dataVal( i );
            data.wstrb.value = idVal( i );
            data.wlast = true;
            data.user.value = destVal( i );
            upChan.sendData( data );
            UpResp resp;
            upChan.receiveResp( resp );
            ++beats;
            expectEqual( label, resp.bid, axiIdVal( i ) );
            expectEqual( label, resp.bresp, AXIRESP_EXOKAY );
            expectEqual( label, resp.user.value, userVal( i ) ^ 0x00FF0000u );
        }
    }

    void sink()
    {
        for (int i = 0;; ++i) {
            DownAddr addr;
            childPort->receiveAddr( addr );
            DownData data;
            childPort->receiveData( data );
            if (i < TRANSFERS) {
                expectEqual( label, addr.awid, axiIdVal( i ) );
                expectEqual( label, addr.awaddr.value, addrVal( i ) );
                expectEqual( label, addr.user.value, userVal( i ) );
                expectEqual( label, data.wid, axiIdVal( i ) );
                expectEqual( label, data.wdata.value, dataVal( i ) );
                expectEqual( label, data.wstrb.value, idVal( i ) );
                expectEqual( label, data.wlast ? 1u : 0u, 1u );
                expectEqual( label, data.user.value, destVal( i ) );
            }
            DownResp resp;
            resp.bid = addr.awid;
            resp.bresp = AXIRESP_EXOKAY;
            resp.user.value = userVal( i ) ^ 0x00FF0000u;
            childPort->sendResp( resp );
        }
    }
};

// ===========================================================================
// ahb - manager and subordinate each run one thread for addresses and one for
// responses. The subordinate answers transfer N only after it has taken the
// address of transfer N+1, so the two overlap across the adapter. data_t
// crosses as write data, inside the address call, toward the subordinate and
// as read data back. The manager locks transfer 1 alone, so its lock bit, the
// level and exactly one release, seen before transfer 2, cross the adapter.
// ===========================================================================
template <class UpA, class UpD, class DownA, class DownD, payloadCopy AddrCopy, payloadCopy DataCopy>
struct ahbChecks
{
    static bool write( int t ) { return ( t % 2 ) == 0; }
    static bool error( int t ) { return ( t % 4 ) == 3; }

    template <class Addr>
    static Addr addrOf( int t )
    {
        Addr a;
        a.haddr.value = addrVal( t / 2 );
        a.htrans = ( t % 2 ) ? AHBTRANS_SEQ : AHBTRANS_NONSEQ;
        a.hwrite = write( t );
        a.hsize = 2;
        a.hburst = AHBBURST_INCR4;
        a.hprot = (_ahbProtT)( t & 0xF );
        return a;
    }

    template <class Out, class Addr, class D>
    static void managerAddr( Out& out )
    {
        for (int t = 0; t < 2 * TRANSFERS; ++t) {
            if (t == 1) out.hmastLock();
            out.sendAddr( addrOf<Addr>( t ), wdataOf<D>( t ), std::nullopt );
            if (t == 1) out.hmastUnlock();
        }
    }

    template <class In>
    static void countUnlocks( In& in, int& unlocks )
    {
        while (true) {
            wait( in.hmastUnlockEvent() );
            ++unlocks;
        }
    }

    template <class Addr>
    static void checkAddr( const char* label, const Addr& a, int t )
    {
        expectEqual( label, a.haddr.value, bridged( addrVal( t / 2 ), AddrCopy ) );
        expectEqual( label, a.htrans, ( t % 2 ) ? AHBTRANS_SEQ : AHBTRANS_NONSEQ );
        expectEqual( label, a.hwrite ? 1u : 0u, write( t ) ? 1u : 0u );
        expectEqual( label, a.hsize, 2u );
        expectEqual( label, a.hburst, AHBBURST_INCR4 );
        expectEqual( label, a.hprot, (std::uint32_t)( t & 0xF ) );
    }

    template <class D>
    static D wdataOf( int t )
    {
        D d;
        d.value = write( t ) ? dataVal( t / 2 ) : 0;
        return d;
    }

    // Manager responses, in address order.
    template <class Out, class Resp>
    static void managerData( const char* label, Out& out )
    {
        for (int t = 0; t < 2 * TRANSFERS; ++t) {
            Resp r;
            out.receiveResp( r );
            expectEqual( label, r.hresp ? 1u : 0u, error( t ) ? 1u : 0u );
            if (!write( t )) expectEqual( label, r.hrdata.value, bridged( dataVal( t / 2 ), DataCopy ) );
        }
    }

    // Subordinate address phases with their write data, counted for the beat
    // total.
    template <class In, class Addr, class D>
    static void subordinateAddr( const char* label, In& in, std::deque<Addr>& pending, sc_core::sc_event& taken, int& beats,
                                 const int& unlocks )
    {
        for (int t = 0;; ++t) {
            Addr a;
            D d;
            bool lock;
            in.receiveAddr( a, d, lock );
            ++beats;
            if (t < 2 * TRANSFERS) checkAddr( label, a, t );
            if (t < 2 * TRANSFERS) expectEqual( label, lock ? 1u : 0u, t == 1 ? 1u : 0u );
            if (t == 2) {
                expectEqual( label, in.hmastLocked() ? 1u : 0u, 0u );
                expectEqual( label, unlocks, 1 );
            }
            if (t < 2 * TRANSFERS && a.hwrite) expectEqual( label, d.value, bridged( dataVal( t / 2 ), DataCopy ) );
            pending.push_back( a );
            taken.notify( SC_ZERO_TIME );
        }
    }

    // Subordinate data phases, in address order. Each response but the last
    // goes out only once the next address has been taken.
    template <class In, class Addr, class Resp>
    static void subordinateData( const char* label, In& in, std::deque<Addr>& pending, sc_core::sc_event& taken, const int& beats )
    {
        for (int t = 0;; ++t) {
            while (pending.empty()) wait( taken );
            const Addr a = pending.front();
            pending.pop_front();
            pace();
            if (t < 2 * TRANSFERS - 1) expectEqual( label, beats >= t + 2 ? 1u : 0u, 1u );
            Resp r;
            r.hresp = error( t );
            if (!a.hwrite) r.hrdata.value = dataVal( t / 2 );
            in.sendResp( r );
        }
    }
};

template <class UpA, class UpD, class DownA, class DownD, payloadCopy AddrCopy, payloadCopy DataCopy>
struct ahbConsumerHarness : sc_core::sc_module
{
    using C = ahbChecks<UpA, UpD, DownA, DownD, AddrCopy, DataCopy>;
    ahb_channel<UpA, UpD> upChan;
    ahb_in<DownA, DownD> childPort;
    ahb_port_thunker<UpA, UpD, DownA, DownD, AddrCopy, DataCopy> thunker;
    const char* label;
    int beats = 0;
    int unlocks = 0;
    std::deque<ahbAddrSt<DownA>> pending;
    sc_core::sc_event taken;

    ahbConsumerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), upChan( "upChan", "tb" ), childPort( "childPort" ),
        thunker( "thunker", upChan, childPort, "tb" ), label( label_ )
    {
        SC_HAS_PROCESS( ahbConsumerHarness );
        SC_THREAD( driveData );
        SC_THREAD( driveAddr );
        SC_THREAD( sinkAddr );
        SC_THREAD( sinkData );
        SC_THREAD( watchUnlock );
    }

    void driveAddr() { C::template managerAddr<ahb_channel<UpA, UpD>, ahbAddrSt<UpA>, UpD>( upChan ); }
    void driveData() { C::template managerData<ahb_channel<UpA, UpD>, ahbRespSt<UpD>>( label, upChan ); }
    void sinkAddr()
    {
        C::template subordinateAddr<ahb_in_if<DownA, DownD>, ahbAddrSt<DownA>, DownD>( label, *childPort.operator->(), pending,
                                                                                     taken, beats, unlocks );
    }
    void watchUnlock() { C::countUnlocks( *childPort.operator->(), unlocks ); }
    void sinkData()
    {
        C::template subordinateData<ahb_in_if<DownA, DownD>, ahbAddrSt<DownA>, ahbRespSt<DownD>>(
            label, *childPort.operator->(), pending, taken, beats );
    }
};

template <class UpA, class UpD, class DownA, class DownD, payloadCopy AddrCopy, payloadCopy DataCopy>
struct ahbProducerHarness : sc_core::sc_module
{
    using C = ahbChecks<UpA, UpD, DownA, DownD, AddrCopy, DataCopy>;
    ahb_channel<UpA, UpD> upChan;
    ahb_out<DownA, DownD> childPort;
    ahb_port_thunker<UpA, UpD, DownA, DownD, AddrCopy, DataCopy> thunker;
    const char* label;
    int beats = 0;
    int unlocks = 0;
    std::deque<ahbAddrSt<UpA>> pending;
    sc_core::sc_event taken;

    ahbProducerHarness( sc_core::sc_module_name n, const char* label_ )
      : sc_core::sc_module( n ), upChan( "upChan", "tb" ), childPort( "childPort" ),
        thunker( "thunker", upChan, childPort, "tb" ), label( label_ )
    {
        SC_HAS_PROCESS( ahbProducerHarness );
        SC_THREAD( driveData );
        SC_THREAD( driveAddr );
        SC_THREAD( sinkAddr );
        SC_THREAD( sinkData );
        SC_THREAD( watchUnlock );
    }

    void driveAddr() { C::template managerAddr<ahb_out_if<DownA, DownD>, ahbAddrSt<DownA>, DownD>( *childPort.operator->() ); }
    void watchUnlock() { C::countUnlocks( upChan, unlocks ); }
    void driveData()
    {
        C::template managerData<ahb_out_if<DownA, DownD>, ahbRespSt<DownD>>( label, *childPort.operator->() );
    }
    void sinkAddr()
    {
        C::template subordinateAddr<ahb_channel<UpA, UpD>, ahbAddrSt<UpA>, UpD>( label, upChan, pending, taken, beats, unlocks );
    }
    void sinkData()
    {
        C::template subordinateData<ahb_channel<UpA, UpD>, ahbAddrSt<UpA>, ahbRespSt<UpD>>(
            label, upChan, pending, taken, beats );
    }
};

// ===========================================================================
// Explicit instantiation of every new template, at both verdict settings and,
// for the multi-payload protocols, at complementary verdict subsets.
// ===========================================================================
template class raw_port_thunker<maskASt, maskBSt, payloadCopy::packed>;
template class raw_port_thunker<maskASt, maskBSt, payloadCopy::direct>;
template class status_port_thunker<maskASt, maskBSt, payloadCopy::packed>;
template class status_port_thunker<maskASt, maskBSt, payloadCopy::direct>;
template class pop_ack_port_thunker<maskASt, maskBSt, payloadCopy::packed>;
template class pop_ack_port_thunker<maskASt, maskBSt, payloadCopy::direct>;
template class external_reg_port_thunker<maskASt, maskBSt, payloadCopy::packed>;
template class external_reg_port_thunker<maskASt, maskBSt, payloadCopy::direct>;
template class memory_port_thunker<maskASt, maskASt, maskBSt, maskBSt, payloadCopy::packed, payloadCopy::packed>;
template class memory_port_thunker<maskASt, maskASt, maskBSt, maskBSt, payloadCopy::direct, payloadCopy::direct>;
template class memory_port_thunker<maskASt, maskASt, maskBSt, maskBSt, payloadCopy::direct, payloadCopy::packed>;
template class memory_port_thunker<maskASt, maskASt, maskBSt, maskBSt, payloadCopy::packed, payloadCopy::direct>;
template class apb_port_thunker<maskASt, unfilledASt, maskBSt, unfilledBSt, payloadCopy::packed, payloadCopy::packed>;
template class ahb_port_thunker<maskASt, maskASt, maskBSt, maskBSt, payloadCopy::direct, payloadCopy::packed>;
template class ahb_port_thunker<maskASt, maskASt, maskBSt, maskBSt, payloadCopy::packed, payloadCopy::direct>;
template class axi4_stream_port_thunker<maskASt, maskASt, maskASt,
                                        maskBSt, maskBSt, maskBSt,
                                        payloadCopy::direct, payloadCopy::packed, payloadCopy::direct, maskASt, maskBSt>;
template class axi4_stream_port_thunker<maskASt, maskASt, maskASt,
                                        maskBSt, maskBSt, maskBSt,
                                        payloadCopy::packed, payloadCopy::direct, payloadCopy::packed, maskASt, maskBSt>;
// The generator omits an absent optional payload: both tuser_t default to the
// std::monostate sentinel and the tuser copy is compiled out.
template class axi4_stream_port_thunker<maskASt, maskASt, maskASt,
                                        maskBSt, maskBSt, maskBSt,
                                        payloadCopy::direct, payloadCopy::direct, payloadCopy::direct>;

// ===========================================================================
// payloadCopy::fields
//
// fieldsASt and fieldsBSt are two declarations of the same single field, as
// the generator emits them for a field-congruent pair, with an assignFrom()
// spelled the way templates/systemc/structures.py spells it. The harnesses
// above run again at the fields verdict, and two counters show which arm ran:
// assignFrom() counts its calls and pack() counts its own, since the packed arm
// packs every source it converts. unpack() is not counted: the ahb and status
// channels unpack a zero or initial value into their own payloads. The value
// checks expect the packed result, so they also show that the fields arm
// masks each field to its declared width as unpack() does. The direct arm
// would keep the high bits and fail them.
// ===========================================================================
static int g_fieldsAssigns = 0;
static int g_fieldsPacks = 0;

#define A2C_FIELDS_PAYLOAD( NAME )                                              \
    struct NAME                                                                 \
    {                                                                           \
        using _packedSt = std::uint32_t;                                        \
        static constexpr unsigned _bitWidth = 16;                               \
        static constexpr unsigned _byteWidth = sizeof( _packedSt );             \
        void pack( _packedSt& v ) const { ++g_fieldsPacks; v = value & PAYLOAD_MASK; } \
        void unpack( const _packedSt& v ) { value = v & PAYLOAD_MASK; }         \
        template <class _S>                                                     \
        inline void assignFrom( const _S& _s )                                  \
        {                                                                       \
            ++g_fieldsAssigns;                                                  \
            assign_field_bits( value, _s.value, 16 );                           \
        }                                                                       \
        static const char* getValueType() { return ""; }                        \
        std::uint64_t getStructValue() const { return value; }                  \
        std::string prt( bool = false ) const { return #NAME; }                 \
        bool operator==( const NAME& o ) const { return value == o.value; }     \
        std::uint32_t value = 0;                                                \
    }

A2C_FIELDS_PAYLOAD( fieldsASt );
A2C_FIELDS_PAYLOAD( fieldsBSt );

template class raw_port_thunker<fieldsASt, fieldsBSt, payloadCopy::fields>;
template class status_port_thunker<fieldsASt, fieldsBSt, payloadCopy::fields>;
template class pop_ack_port_thunker<fieldsASt, fieldsBSt, payloadCopy::fields>;
template class external_reg_port_thunker<fieldsASt, fieldsBSt, payloadCopy::fields>;
template class memory_port_thunker<fieldsASt, fieldsASt, fieldsBSt, fieldsBSt, payloadCopy::fields, payloadCopy::fields>;
template class ahb_port_thunker<fieldsASt, fieldsASt, fieldsBSt, fieldsBSt, payloadCopy::fields, payloadCopy::fields>;
template class axi4_stream_port_thunker<fieldsASt, fieldsASt, fieldsASt,
                                        fieldsBSt, fieldsBSt, fieldsBSt,
                                        payloadCopy::fields, payloadCopy::fields, payloadCopy::fields, maskASt, maskBSt>;

int sc_main( int, char*[] )
{
    // -- consumer-child shape: thunkIn() ------------------------------------
    rawConsumerHarness<maskASt, maskBSt, payloadCopy::packed> rawC0( "rawC0", "raw in packed" );
    rawConsumerHarness<maskASt, maskBSt, payloadCopy::direct> rawC1( "rawC1", "raw in direct" );
    statusConsumerHarness<maskASt, maskBSt, payloadCopy::packed> statusC0( "statusC0", "status in packed" );
    statusConsumerHarness<maskASt, maskBSt, payloadCopy::direct> statusC1( "statusC1", "status in direct" );
    popAckConsumerHarness<maskASt, maskBSt, payloadCopy::packed> popC0( "popC0", "pop_ack in packed" );
    popAckConsumerHarness<maskASt, maskBSt, payloadCopy::direct> popC1( "popC1", "pop_ack in direct" );
    externalRegConsumerHarness<maskASt, maskBSt, payloadCopy::packed> extC0( "extC0", "external_reg in packed" );
    externalRegConsumerHarness<maskASt, maskBSt, payloadCopy::direct> extC1( "extC1", "external_reg in direct" );

    // memory: both verdicts, then each alone, so a flag driving the wrong
    // payload slot fails.
    memoryConsumerHarness<maskASt, maskASt, maskBSt, maskBSt, payloadCopy::packed, payloadCopy::packed>
        memC0( "memC0", "memory in packed" );
    memoryConsumerHarness<maskASt, maskASt, maskBSt, maskBSt, payloadCopy::direct, payloadCopy::direct>
        memC1( "memC1", "memory in direct" );
    memoryConsumerHarness<maskASt, maskASt, maskBSt, maskBSt, payloadCopy::direct, payloadCopy::packed>
        memC2( "memC2", "memory in addr-only direct" );
    memoryConsumerHarness<maskASt, maskASt, maskBSt, maskBSt, payloadCopy::packed, payloadCopy::direct>
        memC3( "memC3", "memory in data-only direct" );

    axi4StreamConsumerHarness<maskASt, maskASt, maskASt, maskASt,
                              maskBSt, maskBSt, maskBSt, maskBSt,
                              payloadCopy::direct, payloadCopy::packed, payloadCopy::direct> streamC0( "streamC0", "axi4_stream in tdata/tdest direct" );
    axi4StreamConsumerHarness<maskASt, maskASt, maskASt, maskASt,
                              maskBSt, maskBSt, maskBSt, maskBSt,
                              payloadCopy::packed, payloadCopy::direct, payloadCopy::packed> streamC1( "streamC1", "axi4_stream in tid direct" );
    ahbConsumerHarness<maskASt, maskASt, maskBSt, maskBSt, payloadCopy::direct, payloadCopy::packed>
        ahbC0( "ahbC0", "ahb in addr-only direct" );
    ahbConsumerHarness<maskASt, maskASt, maskBSt, maskBSt, payloadCopy::packed, payloadCopy::direct>
        ahbC1( "ahbC1", "ahb in data-only direct" );

    // -- producer-child shape: thunkOut() -----------------------------------
    rawProducerHarness<maskASt, maskBSt, payloadCopy::packed> rawP0( "rawP0", "raw out packed" );
    rawProducerHarness<maskASt, maskBSt, payloadCopy::direct> rawP1( "rawP1", "raw out direct" );
    statusProducerHarness<maskASt, maskBSt, payloadCopy::packed> statusP0( "statusP0", "status out packed" );
    statusProducerHarness<maskASt, maskBSt, payloadCopy::direct> statusP1( "statusP1", "status out direct" );
    popAckProducerHarness<maskASt, maskBSt, payloadCopy::packed> popP0( "popP0", "pop_ack out packed" );
    popAckProducerHarness<maskASt, maskBSt, payloadCopy::direct> popP1( "popP1", "pop_ack out direct" );
    externalRegProducerHarness<maskASt, maskBSt, payloadCopy::packed> extP0( "extP0", "external_reg out packed" );
    externalRegProducerHarness<maskASt, maskBSt, payloadCopy::direct> extP1( "extP1", "external_reg out direct" );
    memoryProducerHarness<maskASt, maskASt, maskBSt, maskBSt, payloadCopy::direct, payloadCopy::packed>
        memP0( "memP0", "memory out addr-only direct" );
    memoryProducerHarness<maskASt, maskASt, maskBSt, maskBSt, payloadCopy::packed, payloadCopy::direct>
        memP1( "memP1", "memory out data-only direct" );
    axi4StreamProducerHarness<maskASt, maskASt, maskASt, maskASt,
                              maskBSt, maskBSt, maskBSt, maskBSt,
                              payloadCopy::direct, payloadCopy::packed, payloadCopy::direct> streamP0( "streamP0", "axi4_stream out tdata/tdest direct" );
    axi4StreamProducerHarness<maskASt, maskASt, maskASt, maskASt,
                              maskBSt, maskBSt, maskBSt, maskBSt,
                              payloadCopy::packed, payloadCopy::direct, payloadCopy::packed> streamP1( "streamP1", "axi4_stream out tid direct" );
    ahbProducerHarness<maskASt, maskASt, maskBSt, maskBSt, payloadCopy::direct, payloadCopy::packed>
        ahbP0( "ahbP0", "ahb out addr-only direct" );
    ahbProducerHarness<maskASt, maskASt, maskBSt, maskBSt, payloadCopy::packed, payloadCopy::direct>
        ahbP1( "ahbP1", "ahb out data-only direct" );

    // -- notification and leg semantics, both shapes, both verdicts ---------
    statusCommandConsumerHarness<maskASt, maskBSt, payloadCopy::packed> statusCmdC0( "statusCmdC0", "status cmd in packed" );
    statusCommandConsumerHarness<maskASt, maskBSt, payloadCopy::direct> statusCmdC1( "statusCmdC1", "status cmd in direct" );
    statusCommandProducerHarness<maskASt, maskBSt, payloadCopy::packed> statusCmdP0( "statusCmdP0", "status cmd out packed" );
    statusCommandProducerHarness<maskASt, maskBSt, payloadCopy::direct> statusCmdP1( "statusCmdP1", "status cmd out direct" );
    statusInitialConsumerHarness<maskASt, maskBSt, payloadCopy::packed> statusInitC0( "statusInitC0", "status initial in packed" );
    statusInitialConsumerHarness<maskASt, maskBSt, payloadCopy::direct> statusInitC1( "statusInitC1", "status initial in direct" );
    statusInitialProducerHarness<maskASt, maskBSt, payloadCopy::packed> statusInitP0( "statusInitP0", "status initial out packed" );
    statusInitialProducerHarness<maskASt, maskBSt, payloadCopy::direct> statusInitP1( "statusInitP1", "status initial out direct" );
    statusInitialUpPortConsumerHarness<maskASt, maskBSt, payloadCopy::packed> statusInitUpC0( "statusInitUpC0", "status initial in up-port packed" );
    statusInitialUpPortConsumerHarness<maskASt, maskBSt, payloadCopy::direct> statusInitUpC1( "statusInitUpC1", "status initial in up-port direct" );
    statusInitialUpPortProducerHarness<maskASt, maskBSt, payloadCopy::packed> statusInitUpP0( "statusInitUpP0", "status initial out up-port packed" );
    statusInitialUpPortProducerHarness<maskASt, maskBSt, payloadCopy::direct> statusInitUpP1( "statusInitUpP1", "status initial out up-port direct" );
    statusChainConsumerHarness<true> statusChainC0( "statusChainC0", "status chain in inner-first" );
    statusChainConsumerHarness<false> statusChainC1( "statusChainC1", "status chain in outer-first" );
    statusChainProducerHarness<true> statusChainP0( "statusChainP0", "status chain out inner-first" );
    statusChainProducerHarness<false> statusChainP1( "statusChainP1", "status chain out outer-first" );
    statusTimeZeroProducerHarness<maskASt, maskBSt, payloadCopy::packed, true> statusT0W0( "statusT0W0" );
    statusTimeZeroProducerHarness<maskASt, maskBSt, payloadCopy::packed, false> statusT0A0( "statusT0A0" );
    statusTimeZeroProducerHarness<maskASt, maskBSt, payloadCopy::direct, true> statusT0W1( "statusT0W1" );
    statusTimeZeroProducerHarness<maskASt, maskBSt, payloadCopy::direct, false> statusT0A1( "statusT0A1" );
    externalRegMirrorConsumerHarness<maskASt, maskBSt, payloadCopy::packed> extMirC0( "extMirC0", "external_reg legs in packed" );
    externalRegMirrorConsumerHarness<maskASt, maskBSt, payloadCopy::direct> extMirC1( "extMirC1", "external_reg legs in direct" );
    externalRegMirrorProducerHarness<maskASt, maskBSt, payloadCopy::packed> extMirP0( "extMirP0", "external_reg legs out packed" );
    externalRegMirrorProducerHarness<maskASt, maskBSt, payloadCopy::direct> extMirP1( "extMirP1", "external_reg legs out direct" );

    // -- external_reg mirror: owner publications converge on the driver ------
    externalRegPublishConsumerHarness<maskASt, maskBSt, payloadCopy::packed> extPubC0( "extPubC0", "external_reg publish in packed" );
    externalRegPublishConsumerHarness<maskASt, maskBSt, payloadCopy::direct> extPubC1( "extPubC1", "external_reg publish in direct" );
    externalRegPublishUpPortConsumerHarness<maskASt, maskBSt, payloadCopy::packed> extPubUpC0( "extPubUpC0", "external_reg publish in up-port packed" );
    externalRegPublishUpPortConsumerHarness<maskASt, maskBSt, payloadCopy::direct> extPubUpC1( "extPubUpC1", "external_reg publish in up-port direct" );
    externalRegPublishProducerHarness<maskASt, maskBSt, payloadCopy::packed> extPubP0( "extPubP0", "external_reg publish out packed" );
    externalRegPublishProducerHarness<maskASt, maskBSt, payloadCopy::direct> extPubP1( "extPubP1", "external_reg publish out direct" );
    externalRegPublishUpPortProducerHarness<maskASt, maskBSt, payloadCopy::packed> extPubUpP0( "extPubUpP0", "external_reg publish out up-port packed" );
    externalRegPublishUpPortProducerHarness<maskASt, maskBSt, payloadCopy::direct> extPubUpP1( "extPubUpP1", "external_reg publish out up-port direct" );

    // -- read data never filled by reqReceive() must not be converted --------
    // Packed data verdict only: the direct arm bit_casts and packs nothing.
    memoryConsumerHarness<maskASt, unfilledASt, maskBSt, unfilledBSt, payloadCopy::packed, payloadCopy::packed>
        memUnfilledC( "memUnfilledC", "memory in unfilled read data" );
    memoryProducerHarness<maskASt, unfilledASt, maskBSt, unfilledBSt, payloadCopy::packed, payloadCopy::packed>
        memUnfilledP( "memUnfilledP", "memory out unfilled read data" );
    apbConsumerHarness<maskASt, unfilledASt, maskBSt, unfilledBSt, payloadCopy::packed, payloadCopy::packed>
        apbUnfilledC( "apbUnfilledC", "apb in unfilled read data" );
    apbProducerHarness<maskASt, unfilledASt, maskBSt, unfilledBSt, payloadCopy::packed, payloadCopy::packed>
        apbUnfilledP( "apbUnfilledP", "apb out unfilled read data" );
    apbPostedConsumerHarness<maskASt, unfilledASt, maskBSt, unfilledBSt, payloadCopy::packed, payloadCopy::packed>
        apbPostedC( "apbPostedC", "apb in posted writes" );
    apbPostedProducerHarness<maskASt, unfilledASt, maskBSt, unfilledBSt, payloadCopy::packed, payloadCopy::packed>
        apbPostedP( "apbPostedP", "apb out posted writes" );

    // -- axi_read / axi_write: matching optional types, id width 6 ---------
    axiReadConsumerHarness axiRdSame( "axiRdSame" );
    axiWriteConsumerHarness axiWrSame( "axiWrSame" );

    // -- port shapes: the lazily resolved up side, both directions ----------
    rawUpPortConsumerHarness<maskASt, maskBSt, payloadCopy::packed> rawUpC( "rawUpC", "raw in up-port packed" );
    rawUpPortProducerHarness<maskASt, maskBSt, payloadCopy::direct> rawUpP( "rawUpP", "raw out up-port direct" );

    // -- payloadCopy::fields, both shapes ---------------------------------
    rawConsumerHarness<fieldsASt, fieldsBSt, payloadCopy::fields> rawCF( "rawCF", "raw in fields" );
    rawProducerHarness<fieldsASt, fieldsBSt, payloadCopy::fields> rawPF( "rawPF", "raw out fields" );
    statusConsumerHarness<fieldsASt, fieldsBSt, payloadCopy::fields> statusCF( "statusCF", "status in fields" );
    statusProducerHarness<fieldsASt, fieldsBSt, payloadCopy::fields> statusPF( "statusPF", "status out fields" );
    popAckConsumerHarness<fieldsASt, fieldsBSt, payloadCopy::fields> popCF( "popCF", "pop_ack in fields" );
    popAckProducerHarness<fieldsASt, fieldsBSt, payloadCopy::fields> popPF( "popPF", "pop_ack out fields" );
    externalRegConsumerHarness<fieldsASt, fieldsBSt, payloadCopy::fields> extCF( "extCF", "external_reg in fields" );
    externalRegProducerHarness<fieldsASt, fieldsBSt, payloadCopy::fields> extPF( "extPF", "external_reg out fields" );
    memoryConsumerHarness<fieldsASt, fieldsASt, fieldsBSt, fieldsBSt, payloadCopy::fields, payloadCopy::fields>
        memCF( "memCF", "memory in fields" );
    memoryProducerHarness<fieldsASt, fieldsASt, fieldsBSt, fieldsBSt, payloadCopy::fields, payloadCopy::fields>
        memPF( "memPF", "memory out fields" );
    ahbConsumerHarness<fieldsASt, fieldsASt, fieldsBSt, fieldsBSt, payloadCopy::fields, payloadCopy::fields>
        ahbCF( "ahbCF", "ahb in fields" );
    ahbProducerHarness<fieldsASt, fieldsASt, fieldsBSt, fieldsBSt, payloadCopy::fields, payloadCopy::fields>
        ahbPF( "ahbPF", "ahb out fields" );
    axi4StreamConsumerHarness<fieldsASt, fieldsASt, fieldsASt, maskASt,
                              fieldsBSt, fieldsBSt, fieldsBSt, maskBSt,
                              payloadCopy::fields, payloadCopy::fields, payloadCopy::fields> streamCF( "streamCF", "axi4_stream in fields" );
    axi4StreamProducerHarness<fieldsASt, fieldsASt, fieldsASt, maskASt,
                              fieldsBSt, fieldsBSt, fieldsBSt, maskBSt,
                              payloadCopy::fields, payloadCopy::fields, payloadCopy::fields> streamPF( "streamPF", "axi4_stream out fields" );

    sc_core::sc_start();

    // Beat accounting. A bridge that duplicated a transaction would satisfy
    // every value check above and fail here.
    expectEqual( "rawC0 beats", rawC0.beats, TRANSFERS );
    expectEqual( "rawC1 beats", rawC1.beats, TRANSFERS );
    expectEqual( "statusC0 beats", statusC0.beats, TRANSFERS );
    expectEqual( "statusC1 beats", statusC1.beats, TRANSFERS );
    expectEqual( "popC0 beats", popC0.beats, TRANSFERS );
    expectEqual( "popC1 beats", popC1.beats, TRANSFERS );
    expectEqual( "extC0 beats", extC0.beats, 2 * TRANSFERS );
    expectEqual( "extC1 beats", extC1.beats, 2 * TRANSFERS );
    expectEqual( "memC0 beats", memC0.beats, 2 * TRANSFERS );
    expectEqual( "memC1 beats", memC1.beats, 2 * TRANSFERS );
    expectEqual( "memC2 beats", memC2.beats, 2 * TRANSFERS );
    expectEqual( "memC3 beats", memC3.beats, 2 * TRANSFERS );
    expectEqual( "streamC0 beats", streamC0.beats, TRANSFERS );
    expectEqual( "streamC1 beats", streamC1.beats, TRANSFERS );
    expectEqual( "rawP0 beats", rawP0.beats, TRANSFERS );
    expectEqual( "rawP1 beats", rawP1.beats, TRANSFERS );
    expectEqual( "statusP0 beats", statusP0.beats, TRANSFERS );
    expectEqual( "statusP1 beats", statusP1.beats, TRANSFERS );
    expectEqual( "popP0 beats", popP0.beats, TRANSFERS );
    expectEqual( "popP1 beats", popP1.beats, TRANSFERS );
    expectEqual( "extP0 beats", extP0.beats, 2 * TRANSFERS );
    expectEqual( "extP1 beats", extP1.beats, 2 * TRANSFERS );
    expectEqual( "memP0 beats", memP0.beats, 2 * TRANSFERS );
    expectEqual( "memP1 beats", memP1.beats, 2 * TRANSFERS );
    expectEqual( "streamP0 beats", streamP0.beats, TRANSFERS );
    expectEqual( "streamP1 beats", streamP1.beats, TRANSFERS );
    expectEqual( "ahbC0 beats", ahbC0.beats, 2 * TRANSFERS );
    expectEqual( "ahbC1 beats", ahbC1.beats, 2 * TRANSFERS );
    expectEqual( "ahbP0 beats", ahbP0.beats, 2 * TRANSFERS );
    expectEqual( "ahbP1 beats", ahbP1.beats, 2 * TRANSFERS );
    expectEqual( "ahbC0 unlocks", ahbC0.unlocks, 1 );
    expectEqual( "ahbC1 unlocks", ahbC1.unlocks, 1 );
    expectEqual( "ahbP0 unlocks", ahbP0.unlocks, 1 );
    expectEqual( "ahbP1 unlocks", ahbP1.unlocks, 1 );
    expectEqual( "rawUpC beats", rawUpC.beats, TRANSFERS );
    expectEqual( "rawUpP beats", rawUpP.beats, TRANSFERS );
    expectEqual( "statusCmdC0 reference", statusCmdC0.refBeats, STATUS_SEQUENCE_NOTIFICATIONS );
    expectEqual( "statusCmdC0 beats", statusCmdC0.beats, STATUS_SEQUENCE_NOTIFICATIONS );
    expectEqual( "statusCmdC1 reference", statusCmdC1.refBeats, STATUS_SEQUENCE_NOTIFICATIONS );
    expectEqual( "statusCmdC1 beats", statusCmdC1.beats, STATUS_SEQUENCE_NOTIFICATIONS );
    expectEqual( "statusCmdP0 reference", statusCmdP0.refBeats, STATUS_SEQUENCE_NOTIFICATIONS );
    expectEqual( "statusCmdP0 beats", statusCmdP0.beats, STATUS_SEQUENCE_NOTIFICATIONS );
    expectEqual( "statusCmdP1 reference", statusCmdP1.refBeats, STATUS_SEQUENCE_NOTIFICATIONS );
    expectEqual( "statusCmdP1 beats", statusCmdP1.beats, STATUS_SEQUENCE_NOTIFICATIONS );
    expectEqual( "statusInitC0 beats", statusInitC0.beats, 0 );
    expectEqual( "statusInitC1 beats", statusInitC1.beats, 0 );
    expectEqual( "statusInitP0 beats", statusInitP0.beats, 0 );
    expectEqual( "statusInitP1 beats", statusInitP1.beats, 0 );
    expectEqual( "statusInitUpC0 beats", statusInitUpC0.beats, 0 );
    expectEqual( "statusInitUpC1 beats", statusInitUpC1.beats, 0 );
    expectEqual( "statusInitUpP0 beats", statusInitUpP0.beats, 0 );
    expectEqual( "statusInitUpP1 beats", statusInitUpP1.beats, 0 );
    expectEqual( "statusChainC0 beats", statusChainC0.beats, 0 );
    expectEqual( "statusChainC1 beats", statusChainC1.beats, 0 );
    expectEqual( "statusChainP0 beats", statusChainP0.beats, 0 );
    expectEqual( "statusChainP1 beats", statusChainP1.beats, 0 );
    // One notification, carrying the time-zero write, in either process order.
    expectEqual( "statusT0W0 value", statusT0W0.upChan.readNonBlocking().value, STATUS_TIME_ZERO );
    expectEqual( "statusT0W0 beats", statusT0W0.beats, 1 );
    expectEqual( "statusT0A0 value", statusT0A0.upChan.readNonBlocking().value, STATUS_TIME_ZERO );
    expectEqual( "statusT0A0 beats", statusT0A0.beats, 1 );
    expectEqual( "statusT0W1 value", statusT0W1.upChan.readNonBlocking().value, STATUS_TIME_ZERO );
    expectEqual( "statusT0W1 beats", statusT0W1.beats, 1 );
    expectEqual( "statusT0A1 value", statusT0A1.upChan.readNonBlocking().value, STATUS_TIME_ZERO );
    expectEqual( "statusT0A1 beats", statusT0A1.beats, 1 );
    expectEqual( "extMirC0 commands", extMirC0.cmdBeats, 3 );
    expectEqual( "extMirC1 commands", extMirC1.cmdBeats, 3 );
    expectEqual( "extMirP0 commands", extMirP0.cmdBeats, 3 );
    expectEqual( "extMirP1 commands", extMirP1.cmdBeats, 3 );
    expectEqual( "memUnfilledC beats", memUnfilledC.beats, 2 * TRANSFERS );
    expectEqual( "memUnfilledP beats", memUnfilledP.beats, 2 * TRANSFERS );
    expectEqual( "apbUnfilledC beats", apbUnfilledC.beats, 2 * TRANSFERS );
    expectEqual( "apbUnfilledP beats", apbUnfilledP.beats, 2 * TRANSFERS );
    expectEqual( "apbPostedC beats", apbPostedC.beats, 2 * TRANSFERS );
    expectEqual( "apbPostedP beats", apbPostedP.beats, 2 * TRANSFERS );
    expectEqual( "axiRdSame beats", axiRdSame.beats, TRANSFERS );
    expectEqual( "axiWrSame beats", axiWrSame.beats, TRANSFERS );
    expectEqual( "unfilled read data converted", g_unfilledPacks, 0 );

    // payloadCopy::fields accounting.
    expectEqual( "rawCF beats", rawCF.beats, TRANSFERS );
    expectEqual( "rawPF beats", rawPF.beats, TRANSFERS );
    expectEqual( "statusCF beats", statusCF.beats, TRANSFERS );
    expectEqual( "statusPF beats", statusPF.beats, TRANSFERS );
    expectEqual( "popCF beats", popCF.beats, TRANSFERS );
    expectEqual( "popPF beats", popPF.beats, TRANSFERS );
    expectEqual( "extCF beats", extCF.beats, 2 * TRANSFERS );
    expectEqual( "extPF beats", extPF.beats, 2 * TRANSFERS );
    expectEqual( "memCF beats", memCF.beats, 2 * TRANSFERS );
    expectEqual( "memPF beats", memPF.beats, 2 * TRANSFERS );
    expectEqual( "ahbCF beats", ahbCF.beats, 2 * TRANSFERS );
    expectEqual( "ahbPF beats", ahbPF.beats, 2 * TRANSFERS );
    expectEqual( "streamCF beats", streamCF.beats, TRANSFERS );
    expectEqual( "streamPF beats", streamPF.beats, TRANSFERS );
    expectEqual( "fields payloads packed", g_fieldsPacks, 0 );
    std::printf( "fields assignFrom calls:%d\n", g_fieldsAssigns );
    expectEqual( "fields assignFrom calls", g_fieldsAssigns > 0, 1 );

    std::printf( "checks:%d failures:%d\n", g_checks, g_failures );
    if (g_checks == 0) {
        std::printf( "FAIL no checks executed\n" );
        return 1;
    }
    return g_failures == 0 ? 0 : 1;
}
