//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=notifyAckRcv --importPackages notifyAck_package bfmBenchTypes_package
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: notifyAckRcv
module notifyAckRcv
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
// User supplied Import package statement(s)
import notifyAck_package::*;
import bfmBenchTypes_package::*;
(
    a2c_notify_ack_if.dst inA,
    a2c_notify_ack_if.dst inB,
    a2c_notify_ack_if.dst inC,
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

    ackRcvLane #(`BENCH_NAME(BENCH) .STREAM(NA_LANE_A), .W(1), .HAS_DATA(1'b0), .FAULTS(1'b0)) uLaneA (
        .req(inA.notify), .data('0), .ack(inA.ack), .rdata(), .cyc, .interlock(1'b0),
        .finished(finished[NA_LANE_A]), .pass(pass[NA_LANE_A]), .clk, .rst_n);
    ackRcvLane #(`BENCH_NAME(BENCH) .STREAM(NA_LANE_B), .W(1), .HAS_DATA(1'b0), .FAULTS(1'b1)) uLaneB (
        .req(inB.notify), .data('0), .ack(inB.ack), .rdata(), .cyc, .interlock(inC.notify),
        .finished(finished[NA_LANE_B]), .pass(pass[NA_LANE_B]), .clk, .rst_n);
    ackRcvLane #(`BENCH_NAME(BENCH) .STREAM(NA_LANE_C), .W(1), .HAS_DATA(1'b0), .FAULTS(1'b0)) uLaneC (
        .req(inC.notify), .data('0), .ack(inC.ack), .rdata(), .cyc, .interlock(1'b0),
        .finished(finished[NA_LANE_C]), .pass(pass[NA_LANE_C]), .clk, .rst_n);

    // Oracle control G17: +bad_nodone withholds the done report.
`ifndef SYNTHESIS
    bit noDone;
    initial begin
        noDone = $test$plusargs("bad_nodone");
    end
`else
    localparam bit noDone = 1'b0;
`endif

    // A failed check in an RTL relay lane fails this report too.
    // benchRelay_package exists only in simulation.
    logic relayFailed;
`ifndef SYNTHESIS
    assign relayFailed = benchRelay_package::failed;
`else
    assign relayFailed = 1'b0;
`endif

    benchDoneReport `BENCH_NAME_ONLY(BENCH) uDone (.done, .finished(&finished), .pass(&pass && !relayFailed),
                                                   .hold(noDone), .clk, .rst_n);

endmodule: notifyAckRcv
