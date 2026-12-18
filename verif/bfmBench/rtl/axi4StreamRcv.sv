//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axi4StreamRcv
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: axi4StreamRcv
module axi4StreamRcv
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
import axi4Stream_package::*;
(
    a2c_axi4_stream_if.dst inA,
    a2c_axi4_stream_if.dst inB,
    a2c_axi4_stream_if.dst inN,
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

    axi4StreamRcvLane #(`BENCH_NAME(BENCH) .STREAM(AS_LANE_A), .NO_BACKPRESSURE(1'b0), .HAS_USER(1'b0)) uLaneA (
        .in(inA), .cyc, .interlock(1'b0), .finished(finished[AS_LANE_A]), .pass(pass[AS_LANE_A]), .clk, .rst_n);
    axi4StreamRcvLane #(`BENCH_NAME(BENCH) .STREAM(AS_LANE_B), .NO_BACKPRESSURE(1'b0), .HAS_USER(1'b1), .FAULTS(1'b1)) uLaneB (
        .in(inB), .cyc, .interlock(inA.tvalid), .finished(finished[AS_LANE_B]), .pass(pass[AS_LANE_B]), .clk, .rst_n);
    axi4StreamRcvLane #(`BENCH_NAME(BENCH) .STREAM(AS_LANE_N), .NO_BACKPRESSURE(1'b1), .HAS_USER(1'b0)) uLaneN (
        .in(inN), .cyc, .interlock(1'b0), .finished(finished[AS_LANE_N]), .pass(pass[AS_LANE_N]), .clk, .rst_n);

    // Oracle control G17: +bad_nodone withholds the done report.
`ifndef SYNTHESIS
    bit noDone;
    initial begin
        noDone = $test$plusargs("bad_nodone");
    end
`else
    localparam bit noDone = 1'b0;
`endif

    benchDoneReport `BENCH_NAME_ONLY(BENCH) uDone (.done, .finished(&finished), .pass(&pass), .hold(noDone), .clk, .rst_n);

endmodule: axi4StreamRcv
