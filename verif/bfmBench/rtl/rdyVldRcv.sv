//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldRcv
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: rdyVldRcv
module rdyVldRcv
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
(
    a2c_rdy_vld_if.dst inA,
    a2c_rdy_vld_if.dst inB,
    a2c_rdy_vld_if.dst inC,
    a2c_rdy_vld_if.dst inN,
    a2c_rdy_vld_if.dst inM1,
    a2c_rdy_vld_if.dst inM2,
    a2c_rdy_vld_if.dst inM4,
    a2c_push_ack_if.src done,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END

    import rdyVld_package::*;

    `include "bfmBenchName.svh"
`ifndef SYNTHESIS
    localparam string BENCH = "rdy_vld";
`endif

    // Edges since reset release; the first edge that can transfer is clock
    // BENCH_FIRST_CLOCK.
    `DFF_INST(benchCountT, cyc)
    assign n_cyc = cyc + 32'd1;

    logic [RV_LANES-1:0] finished, pass;

    rdyVldRcvLane #(`BENCH_NAME(BENCH) .STREAM(RV_LANE_A)) uLaneA (.in(inA), .cyc, .interlock(1'b0), .finished(finished[RV_LANE_A]), .pass(pass[RV_LANE_A]), .clk, .rst_n);
    rdyVldRcvLane #(`BENCH_NAME(BENCH) .STREAM(RV_LANE_B), .FAULTS(1'b1)) uLaneB (.in(inB), .cyc, .interlock(inC.vld), .finished(finished[RV_LANE_B]), .pass(pass[RV_LANE_B]), .clk, .rst_n);
    rdyVldRcvLane #(`BENCH_NAME(BENCH) .STREAM(RV_LANE_C)) uLaneC (.in(inC), .cyc, .interlock(1'b0), .finished(finished[RV_LANE_C]), .pass(pass[RV_LANE_C]), .clk, .rst_n);
    rdyVldRcvLane #(`BENCH_NAME(BENCH) .STREAM(RV_LANE_N), .NO_BACKPRESSURE(1'b1)) uLaneN (.in(inN), .cyc, .interlock(1'b0), .finished(finished[RV_LANE_N]), .pass(pass[RV_LANE_N]), .clk, .rst_n);
    rdyVldRcvLane #(`BENCH_NAME(BENCH) .STREAM(RV_LANE_M1)) uLaneM1 (.in(inM1), .cyc, .interlock(1'b0), .finished(finished[RV_LANE_M1]), .pass(pass[RV_LANE_M1]), .clk, .rst_n);
    rdyVldRcvLane #(`BENCH_NAME(BENCH) .STREAM(RV_LANE_M2), .BEATS(2)) uLaneM2 (.in(inM2), .cyc, .interlock(1'b0), .finished(finished[RV_LANE_M2]), .pass(pass[RV_LANE_M2]), .clk, .rst_n);
    rdyVldRcvLane #(`BENCH_NAME(BENCH) .STREAM(RV_LANE_M4), .BEATS(4)) uLaneM4 (.in(inM4), .cyc, .interlock(1'b0), .finished(finished[RV_LANE_M4]), .pass(pass[RV_LANE_M4]), .clk, .rst_n);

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

endmodule: rdyVldRcv
