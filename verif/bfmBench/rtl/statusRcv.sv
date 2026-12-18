//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=statusRcv --importPackages status_package
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: statusRcv
module statusRcv
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
// User supplied Import package statement(s)
import status_package::*;
(
    a2c_status_if.dst inA,
    a2c_status_if.dst inB,
    a2c_status_if.dst inC,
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

    // Edges since reset release.
    `DFF_INST(benchCountT, cyc)
    assign n_cyc = cyc + 32'd1;

    logic [ST_LANES-1:0] finished, pass;

    levelRcvLane #(`BENCH_NAME(BENCH) .STREAM(ST_LANE_A), .W($bits(pay37St))) uLaneA (
        .data(inA.data), .cyc, .finished(finished[ST_LANE_A]), .pass(pass[ST_LANE_A]), .clk, .rst_n);
    levelRcvLane #(`BENCH_NAME(BENCH) .STREAM(ST_LANE_B), .W($bits(pay1St))) uLaneB (
        .data(inB.data), .cyc, .finished(finished[ST_LANE_B]), .pass(pass[ST_LANE_B]), .clk, .rst_n);
    levelRcvLane #(`BENCH_NAME(BENCH) .STREAM(ST_LANE_C), .W($bits(pay130St))) uLaneC (
        .data(inC.data), .cyc, .finished(finished[ST_LANE_C]), .pass(pass[ST_LANE_C]), .clk, .rst_n);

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

endmodule: statusRcv
