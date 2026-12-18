//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=popAckRelay --importPackages popAck_package
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: popAckRelay
module popAckRelay
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
// User supplied Import package statement(s)
import popAck_package::*;
(
    a2c_pop_ack_if.dst inA,
    a2c_pop_ack_if.dst inB,
    a2c_pop_ack_if.dst inC,
    a2c_pop_ack_if.src outA,
    a2c_pop_ack_if.src outB,
    a2c_pop_ack_if.src outC,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END

    `include "bfmBenchName.svh"
`ifndef SYNTHESIS
    localparam string BENCH = "pop_ack";
`endif

    // Edges since reset release; the first edge that can transfer is clock
    // BENCH_FIRST_CLOCK.
    `DFF_INST(benchCountT, cyc)
    assign n_cyc = cyc + 32'd1;

    ackRelayLane #(`BENCH_NAME(BENCH) .STREAM(PO_LANE_A), .W(1), .HAS_DATA(1'b0), .KIND(ACK_KIND_POP), .RW($bits(pay1St)), .FAULTS(1'b0)) uLaneA (
        .inReq(inA.pop), .inData('0), .inAck(inA.ack), .inRdata(inA.rdata),
        .outReq(outA.pop), .outData(), .outAck(outA.ack), .outRdata(outA.rdata),
        .cyc, .interlock(1'b0), .clk, .rst_n);
    ackRelayLane #(`BENCH_NAME(BENCH) .STREAM(PO_LANE_B), .W(1), .HAS_DATA(1'b0), .KIND(ACK_KIND_POP), .RW($bits(pay37St)), .FAULTS(1'b1)) uLaneB (
        .inReq(inB.pop), .inData('0), .inAck(inB.ack), .inRdata(inB.rdata),
        .outReq(outB.pop), .outData(), .outAck(outB.ack), .outRdata(outB.rdata),
        .cyc, .interlock(inC.pop), .clk, .rst_n);
    ackRelayLane #(`BENCH_NAME(BENCH) .STREAM(PO_LANE_C), .W(1), .HAS_DATA(1'b0), .KIND(ACK_KIND_POP), .RW($bits(pay130St)), .FAULTS(1'b0)) uLaneC (
        .inReq(inC.pop), .inData('0), .inAck(inC.ack), .inRdata(inC.rdata),
        .outReq(outC.pop), .outData(), .outAck(outC.ack), .outRdata(outC.rdata),
        .cyc, .interlock(1'b0), .clk, .rst_n);

endmodule: popAckRelay
