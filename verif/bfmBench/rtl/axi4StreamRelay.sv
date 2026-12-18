//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axi4StreamRelay
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: axi4StreamRelay
module axi4StreamRelay
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
import axi4Stream_package::*;
(
    a2c_axi4_stream_if.dst inA,
    a2c_axi4_stream_if.dst inB,
    a2c_axi4_stream_if.dst inN,
    a2c_axi4_stream_if.src outA,
    a2c_axi4_stream_if.src outB,
    a2c_axi4_stream_if.src outN,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END

    `include "bfmBenchName.svh"
`ifndef SYNTHESIS
    localparam string BENCH = "axi4_stream";
`endif

    // Edges since reset release; the first edge that can transfer is clock
    // BENCH_FIRST_CLOCK.
    `DFF_INST(benchCountT, cyc)
    assign n_cyc = cyc + 32'd1;

    axi4StreamRelayLane #(`BENCH_NAME(BENCH) .STREAM(AS_LANE_A), .NO_BACKPRESSURE(1'b0), .HAS_USER(1'b0)) uLaneA (
        .in(inA), .out(outA), .cyc, .interlock(1'b0), .clk, .rst_n);
    axi4StreamRelayLane #(`BENCH_NAME(BENCH) .STREAM(AS_LANE_B), .NO_BACKPRESSURE(1'b0), .HAS_USER(1'b1), .FAULTS(1'b1)) uLaneB (
        .in(inB), .out(outB), .cyc, .interlock(inA.tvalid), .clk, .rst_n);
    axi4StreamRelayLane #(`BENCH_NAME(BENCH) .STREAM(AS_LANE_N), .NO_BACKPRESSURE(1'b1), .HAS_USER(1'b0)) uLaneN (
        .in(inN), .out(outN), .cyc, .interlock(1'b0), .clk, .rst_n);

endmodule: axi4StreamRelay
