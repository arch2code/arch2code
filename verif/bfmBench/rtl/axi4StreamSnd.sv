//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axi4StreamSnd
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: axi4StreamSnd
module axi4StreamSnd
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
import axi4Stream_package::*;
(
    a2c_axi4_stream_if.src outA,
    a2c_axi4_stream_if.src outB,
    a2c_axi4_stream_if.src outN,
    a2c_push_ack_if.src done,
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

    logic [AS_LANES-1:0] finished, pass;

    axi4StreamSndLane #(`BENCH_NAME(BENCH) .STREAM(AS_LANE_A), .NO_BACKPRESSURE(1'b0), .HAS_USER(1'b0), .RESET_FAULT(1'b1)) uLaneA (
        .out(outA), .cyc, .finished(finished[AS_LANE_A]), .pass(pass[AS_LANE_A]), .clk, .rst_n);
    axi4StreamSndLane #(`BENCH_NAME(BENCH) .STREAM(AS_LANE_B), .NO_BACKPRESSURE(1'b0), .HAS_USER(1'b1), .FAULTS(1'b1)) uLaneB (
        .out(outB), .cyc, .finished(finished[AS_LANE_B]), .pass(pass[AS_LANE_B]), .clk, .rst_n);
    axi4StreamSndLane #(`BENCH_NAME(BENCH) .STREAM(AS_LANE_N), .NO_BACKPRESSURE(1'b1), .HAS_USER(1'b0)) uLaneN (
        .out(outN), .cyc, .finished(finished[AS_LANE_N]), .pass(pass[AS_LANE_N]), .clk, .rst_n);

    benchDoneReport `BENCH_NAME_ONLY(BENCH) uDone (.done, .finished(&finished), .pass(&pass), .hold(1'b0), .clk, .rst_n);

endmodule: axi4StreamSnd
