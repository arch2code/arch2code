//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=notifyAckRelay --importPackages notifyAck_package bfmBenchTypes_package
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: notifyAckRelay
module notifyAckRelay
// User supplied Import package statement(s)
import notifyAck_package::*;
import bfmBenchTypes_package::*;
(
    a2c_notify_ack_if.dst inA,
    a2c_notify_ack_if.dst inB,
    a2c_notify_ack_if.dst inC,
    a2c_notify_ack_if.src outA,
    a2c_notify_ack_if.src outB,
    a2c_notify_ack_if.src outC,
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

    ackRelayLane #(`BENCH_NAME(BENCH) .STREAM(NA_LANE_A), .W(1), .HAS_DATA(1'b0), .FAULTS(1'b0)) uLaneA (
        .inReq(inA.notify), .inData('0), .inAck(inA.ack), .inRdata(),
        .outReq(outA.notify), .outData(), .outAck(outA.ack), .outRdata(1'b0),
        .cyc, .interlock(1'b0), .clk, .rst_n);
    ackRelayLane #(`BENCH_NAME(BENCH) .STREAM(NA_LANE_B), .W(1), .HAS_DATA(1'b0), .FAULTS(1'b1)) uLaneB (
        .inReq(inB.notify), .inData('0), .inAck(inB.ack), .inRdata(),
        .outReq(outB.notify), .outData(), .outAck(outB.ack), .outRdata(1'b0),
        .cyc, .interlock(inC.notify), .clk, .rst_n);
    ackRelayLane #(`BENCH_NAME(BENCH) .STREAM(NA_LANE_C), .W(1), .HAS_DATA(1'b0), .FAULTS(1'b0)) uLaneC (
        .inReq(inC.notify), .inData('0), .inAck(inC.ack), .inRdata(),
        .outReq(outC.notify), .outData(), .outAck(outC.ack), .outRdata(1'b0),
        .cyc, .interlock(1'b0), .clk, .rst_n);

endmodule: notifyAckRelay
