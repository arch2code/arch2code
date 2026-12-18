//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldSnd
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: rdyVldSnd
module rdyVldSnd
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
(
    a2c_rdy_vld_if.src outA,
    a2c_rdy_vld_if.src outB,
    a2c_rdy_vld_if.src outC,
    a2c_rdy_vld_if.src outN,
    a2c_rdy_vld_if.src outM1,
    a2c_rdy_vld_if.src outM2,
    a2c_rdy_vld_if.src outM4,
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

    rdyVldSndLane #(`BENCH_NAME(BENCH) .STREAM(RV_LANE_A), .RESET_FAULT(1'b1)) uLaneA (.out(outA), .cyc, .finished(finished[RV_LANE_A]), .pass(pass[RV_LANE_A]), .clk, .rst_n);
    rdyVldSndLane #(`BENCH_NAME(BENCH) .STREAM(RV_LANE_B), .FAULTS(1'b1)) uLaneB (.out(outB), .cyc, .finished(finished[RV_LANE_B]), .pass(pass[RV_LANE_B]), .clk, .rst_n);
    rdyVldSndLane #(`BENCH_NAME(BENCH) .STREAM(RV_LANE_C)) uLaneC (.out(outC), .cyc, .finished(finished[RV_LANE_C]), .pass(pass[RV_LANE_C]), .clk, .rst_n);
    rdyVldSndLane #(`BENCH_NAME(BENCH) .STREAM(RV_LANE_N), .NO_BACKPRESSURE(1'b1)) uLaneN (.out(outN), .cyc, .finished(finished[RV_LANE_N]), .pass(pass[RV_LANE_N]), .clk, .rst_n);
    rdyVldSndLane #(`BENCH_NAME(BENCH) .STREAM(RV_LANE_M1)) uLaneM1 (.out(outM1), .cyc, .finished(finished[RV_LANE_M1]), .pass(pass[RV_LANE_M1]), .clk, .rst_n);
    rdyVldSndLane #(`BENCH_NAME(BENCH) .STREAM(RV_LANE_M2)) uLaneM2 (.out(outM2), .cyc, .finished(finished[RV_LANE_M2]), .pass(pass[RV_LANE_M2]), .clk, .rst_n);
    rdyVldSndLane #(`BENCH_NAME(BENCH) .STREAM(RV_LANE_M4)) uLaneM4 (.out(outM4), .cyc, .finished(finished[RV_LANE_M4]), .pass(pass[RV_LANE_M4]), .clk, .rst_n);

    benchDoneReport `BENCH_NAME_ONLY(BENCH) uDone (.done, .finished(&finished), .pass(&pass), .hold(1'b0), .clk, .rst_n);

endmodule: rdyVldSnd
