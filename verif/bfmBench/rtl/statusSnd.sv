//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=statusSnd --importPackages status_package
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: statusSnd
module statusSnd
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
// User supplied Import package statement(s)
import status_package::*;
(
    a2c_status_if.src outA,
    a2c_status_if.src outB,
    a2c_status_if.src outC,
    a2c_push_ack_if.src done,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END

    `include "bfmBenchName.svh"
`ifndef SYNTHESIS
    localparam string BENCH = "status";
`endif

    // Edges since reset release; the first edge that can load a value is clock
    // BENCH_FIRST_CLOCK.
    `DFF_INST(benchCountT, cyc)
    assign n_cyc = cyc + 32'd1;

    logic [ST_LANES-1:0] finished, pass;

    levelSndLane #(`BENCH_NAME(BENCH) .STREAM(ST_LANE_A), .W($bits(pay37St)), .FAULTS(1'b1), .RESET_FAULT(1'b1)) uLaneA (
        .data(outA.data), .cyc, .finished(finished[ST_LANE_A]), .pass(pass[ST_LANE_A]), .clk, .rst_n);
    levelSndLane #(`BENCH_NAME(BENCH) .STREAM(ST_LANE_B), .W($bits(pay1St)), .FAULTS(1'b0), .RESET_FAULT(1'b0)) uLaneB (
        .data(outB.data), .cyc, .finished(finished[ST_LANE_B]), .pass(pass[ST_LANE_B]), .clk, .rst_n);
    levelSndLane #(`BENCH_NAME(BENCH) .STREAM(ST_LANE_C), .W($bits(pay130St)), .FAULTS(1'b0), .RESET_FAULT(1'b0)) uLaneC (
        .data(outC.data), .cyc, .finished(finished[ST_LANE_C]), .pass(pass[ST_LANE_C]), .clk, .rst_n);

    benchDoneReport `BENCH_NAME_ONLY(BENCH) uDone (.done, .finished(&finished), .pass(&pass), .hold(1'b0), .clk, .rst_n);

endmodule: statusSnd
