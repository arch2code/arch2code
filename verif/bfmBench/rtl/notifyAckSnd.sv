//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=notifyAckSnd --importPackages notifyAck_package bfmBenchTypes_package
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: notifyAckSnd
module notifyAckSnd
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
// User supplied Import package statement(s)
import notifyAck_package::*;
import bfmBenchTypes_package::*;
(
    a2c_notify_ack_if.src outA,
    a2c_notify_ack_if.src outB,
    a2c_notify_ack_if.src outC,
    a2c_push_ack_if.src done,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END

    `include "bfmBenchName.svh"
`ifndef SYNTHESIS
    localparam string BENCH = "notify_ack";
`endif

    // Edges since reset release; the first edge that can transfer is clock
    // BENCH_FIRST_CLOCK.
    `DFF_INST(benchCountT, cyc)
    assign n_cyc = cyc + 32'd1;

    logic [NA_LANES-1:0] finished, pass;

    ackSndLane #(`BENCH_NAME(BENCH) .STREAM(NA_LANE_A), .W(1), .HAS_DATA(1'b0), .FAULTS(1'b0), .RESET_FAULT(1'b1)) uLaneA (
        .req(outA.notify), .data(), .ack(outA.ack), .rdata(1'b0), .cyc,
        .finished(finished[NA_LANE_A]), .pass(pass[NA_LANE_A]), .clk, .rst_n);
    ackSndLane #(`BENCH_NAME(BENCH) .STREAM(NA_LANE_B), .W(1), .HAS_DATA(1'b0), .FAULTS(1'b1), .RESET_FAULT(1'b0)) uLaneB (
        .req(outB.notify), .data(), .ack(outB.ack), .rdata(1'b0), .cyc,
        .finished(finished[NA_LANE_B]), .pass(pass[NA_LANE_B]), .clk, .rst_n);
    ackSndLane #(`BENCH_NAME(BENCH) .STREAM(NA_LANE_C), .W(1), .HAS_DATA(1'b0), .FAULTS(1'b0), .RESET_FAULT(1'b0)) uLaneC (
        .req(outC.notify), .data(), .ack(outC.ack), .rdata(1'b0), .cyc,
        .finished(finished[NA_LANE_C]), .pass(pass[NA_LANE_C]), .clk, .rst_n);

    benchDoneReport `BENCH_NAME_ONLY(BENCH) uDone (.done, .finished(&finished), .pass(&pass), .hold(1'b0), .clk, .rst_n);

endmodule: notifyAckSnd
