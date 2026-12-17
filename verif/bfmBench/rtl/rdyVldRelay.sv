//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldRelay
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: rdyVldRelay
module rdyVldRelay
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
(
    rdy_vld_if.dst inA,
    rdy_vld_if.dst inB,
    rdy_vld_if.dst inC,
    rdy_vld_if.dst inN,
    rdy_vld_if.dst inM1,
    rdy_vld_if.dst inM2,
    rdy_vld_if.dst inM4,
    rdy_vld_if.src outA,
    rdy_vld_if.src outB,
    rdy_vld_if.src outC,
    rdy_vld_if.src outN,
    rdy_vld_if.src outM1,
    rdy_vld_if.src outM2,
    rdy_vld_if.src outM4,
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

    rdyVldRelayLane #(`BENCH_NAME(BENCH) .STREAM(RV_LANE_A)) uLaneA (.in(inA), .out(outA), .cyc, .interlock(1'b0), .clk, .rst_n);
    rdyVldRelayLane #(`BENCH_NAME(BENCH) .STREAM(RV_LANE_B), .FAULTS(1'b1)) uLaneB (.in(inB), .out(outB), .cyc, .interlock(inC.vld), .clk, .rst_n);
    rdyVldRelayLane #(`BENCH_NAME(BENCH) .STREAM(RV_LANE_C)) uLaneC (.in(inC), .out(outC), .cyc, .interlock(1'b0), .clk, .rst_n);
    rdyVldRelayLane #(`BENCH_NAME(BENCH) .STREAM(RV_LANE_N), .NO_BACKPRESSURE(1'b1)) uLaneN (.in(inN), .out(outN), .cyc, .interlock(1'b0), .clk, .rst_n);
    rdyVldRelayLane #(`BENCH_NAME(BENCH) .STREAM(RV_LANE_M1)) uLaneM1 (.in(inM1), .out(outM1), .cyc, .interlock(1'b0), .clk, .rst_n);
    rdyVldRelayLane #(`BENCH_NAME(BENCH) .STREAM(RV_LANE_M2)) uLaneM2 (.in(inM2), .out(outM2), .cyc, .interlock(1'b0), .clk, .rst_n);
    rdyVldRelayLane #(`BENCH_NAME(BENCH) .STREAM(RV_LANE_M4)) uLaneM4 (.in(inM4), .out(outM4), .cyc, .interlock(1'b0), .clk, .rst_n);

endmodule: rdyVldRelay
