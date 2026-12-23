// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
//
// Drives a status_dst_bfm from a model writer and samples its HDL pin the way a
// Verilator --no-timing model does: an SC_METHOD sensitive to the clock and the
// pin that latches the pin on each rising edge it sees. Posedges fall at 5, 15,
// 25 ns and so on. argv[1] picks when the writer writes:
//   twoInOneClock  writes 1 at 17 ns and 2 at 19 ns, inside one clock
//   onEdge         writes 1 from a process woken by the 15 ns posedge
//   initialValue   the channel starts at 5 and the writer never writes
//   writeAtZero    the channel starts at 5 and the writer writes 7 at 0 ns
//   writeAtZeroEarly  as writeAtZero, from a thread created before the
//                  BFM's, so the kernel runs the write on the other side of
//                  the BFM thread's first run
//   lowPhase       writes 1 at 12 ns, in the low phase
//   crossLowPhase  at 12 ns, in the low phase, writes status 1 and then sends
//                  a beat through a rdy_vld dst BFM into an always-ready RTL
//                  sink; the probe also prints the status pin and vld it
//                  latches at each rising edge
// The probe prints the value latched at each edge and the pin at the end.

#include "systemc.h"
#include "logging.h"
#include "q_assert.h"
#include "status_bfm.h"
#include "rdy_vld_bfm.h"
#include <cstdint>
#include <format>
#include <iostream>
#include <string>

struct pinSt {
    typedef std::uint32_t _packedSt;
    static constexpr unsigned _bitWidth = 32;
    static const char* getValueType() { return ""; }
    std::uint64_t getStructValue() const { return value; }
    std::string prt( bool = false ) const { return std::format( "pin:0x{:x}", value ); }
    bool operator==( const pinSt& o ) const { return value == o.value; }
    void unpack( const _packedSt& p ) { value = p; }
    std::uint32_t sc_pack() const { return value; }
    void sc_unpack( std::uint32_t v ) { value = v; }
    std::uint32_t value = 0;
};

struct beatSt {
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
    bool operator==( const beatSt& o ) const { return w == o.w; }
};

// Writes 7 at 0 ns when enabled. The harness builds it before the BFM, so
// its thread is created before the BFM's.
struct zeroWriter : sc_module
{
    status_channel<pinSt> *chan;
    bool enabled;

    SC_HAS_PROCESS( zeroWriter );
    zeroWriter( sc_module_name n, status_channel<pinSt> *chan_, bool enabled_ )
      : sc_module( n ), chan( chan_ ), enabled( enabled_ )
    {
        SC_THREAD( write );
    }

    void write()
    {
        if (enabled) {
            pinSt v;
            v.value = 7;
            chan->write( v );
        }
    }
};

struct bfmHarness : sc_module
{
    sc_signal<bool> clk;
    sc_signal<bool> rst_n;
    status_channel<pinSt> chan;
    status_hdl_if<std::uint32_t> hdl;
    status_out<pinSt> writer;
    zeroWriter early;
    status_dst_bfm<pinSt, std::uint32_t> bfm;
    rdy_vld_channel<beatSt> rvChan;
    rdy_vld_out<beatSt> rvOut;
    rdy_vld_hdl_if<sc_bv<64>> rvHdl;
    rdy_vld_dst_bfm<beatSt, sc_bv<64>> rvBfm;
    std::string scenario;
    bool lastClk = false;

    SC_HAS_PROCESS( bfmHarness );
    bfmHarness( sc_module_name n, std::string scenario_ )
      : sc_module( n ), clk( "clk" ), rst_n( "rst_n" ),
        chan( "chan", "tb", scenario_ == "initialValue" || scenario_.starts_with( "writeAtZero" ) ? 5 : 0 ),
        writer( "writer" ), early( "early", &chan, scenario_ == "writeAtZeroEarly" ), bfm( "bfm" ),
        rvChan( "rvChan", "tb", BACKPRESSURE_ALLOWED ), rvOut( "rvOut" ), rvBfm( "rvBfm" ), scenario( scenario_ )
    {
        writer( chan );
        bfm.if_p( chan );
        bfm.hdl_if_p( hdl );
        bfm.clk( clk );
        bfm.rst_n( rst_n );
        rvOut( rvChan );
        rvBfm.if_p( rvChan );
        rvBfm.hdl_if_p( rvHdl );
        rvBfm.clk( clk );
        rvBfm.rst_n( rst_n );
        SC_THREAD( clockGen );
        SC_THREAD( write );
        SC_METHOD( rtlEval );
        sensitive << clk << hdl.data;
    }

    void clockGen()
    {
        rst_n.write( true );
        rvHdl.rdy.write( true );
        while (true) {
            wait( 5, SC_NS );
            clk.write( !clk.read() );
        }
    }

    void rtlEval()
    {
        bool risen = clk.read() && !lastClk;
        lastClk = clk.read();
        if (risen) {
            std::cout << std::format( "edge {} sampled=0x{:x}\n", sc_time_stamp().to_string(), hdl.data.read() );
            if (scenario == "crossLowPhase") {
                std::cout << std::format( "cross {} status={} vld={}\n", sc_time_stamp().value() / 1000,
                                          hdl.data.read(), int( rvHdl.vld.read() ) );
            }
        }
    }

    void write()
    {
        pinSt v;
        if (scenario == "twoInOneClock") {
            wait( 17, SC_NS );
            v.value = 1;
            writer->write( v );
            wait( 2, SC_NS );
            v.value = 2;
            writer->write( v );
        } else if (scenario == "onEdge") {
            wait( 10, SC_NS );
            wait( clk.posedge_event() );
            v.value = 1;
            writer->write( v );
        } else if (scenario == "writeAtZero") {
            v.value = 7;
            writer->write( v );
        } else if (scenario == "lowPhase") {
            wait( 12, SC_NS );
            v.value = 1;
            writer->write( v );
        } else if (scenario == "crossLowPhase") {
            wait( 12, SC_NS );
            v.value = 1;
            writer->write( v );
            beatSt b;
            b.w = 1;
            rvOut->write( b );
        }
        wait( 42, SC_NS );
        std::cout << std::format( "final pin=0x{:x}\n", hdl.data.read() );
        sc_stop();
    }
};

int sc_main( int argc, char* argv[] )
{
    std::string scenario = argc > 1 ? argv[1] : "";
    if (scenario != "twoInOneClock" && scenario != "onEdge" && scenario != "initialValue"
        && scenario != "writeAtZero" && scenario != "writeAtZeroEarly" && scenario != "lowPhase"
        && scenario != "crossLowPhase") {
        std::cout << "unknown scenario " << scenario << "\n";
        return 2;
    }
    bfmHarness harness( "harness", scenario );
    sc_start();
    return 0;
}
