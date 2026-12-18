//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=reqAckRelay --importPackages reqAck_package
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: reqAckRelay
module reqAckRelay
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
// User supplied Import package statement(s)
import reqAck_package::*;
(
    a2c_req_ack_if.dst inA,
    a2c_req_ack_if.dst inB,
    a2c_req_ack_if.dst inC,
    a2c_req_ack_if.src outA,
    a2c_req_ack_if.src outB,
    a2c_req_ack_if.src outC,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END

    `include "bfmBenchName.svh"
`ifndef SYNTHESIS
    localparam string BENCH = "req_ack";
`endif

    // Edges since reset release; the first edge that can transfer is clock
    // BENCH_FIRST_CLOCK.
    `DFF_INST(benchCountT, cyc)
    assign n_cyc = cyc + 32'd1;

    ackRelayLane #(`BENCH_NAME(BENCH) .STREAM(RA_LANE_A), .W($bits(pay1St)), .HAS_DATA(1'b1), .KIND(ACK_KIND_REQ), .RW($bits(pay1St)), .FAULTS(1'b0)) uLaneA (
        .inReq(inA.req), .inData(inA.data), .inAck(inA.ack), .inRdata(inA.rdata),
        .outReq(outA.req), .outData(outA.data), .outAck(outA.ack), .outRdata(outA.rdata),
        .cyc, .interlock(1'b0), .clk, .rst_n);
    ackRelayLane #(`BENCH_NAME(BENCH) .STREAM(RA_LANE_B), .W($bits(pay37St)), .HAS_DATA(1'b1), .KIND(ACK_KIND_REQ), .RW($bits(pay37St)), .FAULTS(1'b1)) uLaneB (
        .inReq(inB.req), .inData(inB.data), .inAck(inB.ack), .inRdata(inB.rdata),
        .outReq(outB.req), .outData(outB.data), .outAck(outB.ack), .outRdata(outB.rdata),
        .cyc, .interlock(inC.req), .clk, .rst_n);
    ackRelayLane #(`BENCH_NAME(BENCH) .STREAM(RA_LANE_C), .W($bits(pay130St)), .HAS_DATA(1'b1), .KIND(ACK_KIND_REQ), .RW($bits(pay130St)), .FAULTS(1'b0)) uLaneC (
        .inReq(inC.req), .inData(inC.data), .inAck(inC.ack), .inRdata(inC.rdata),
        .outReq(outC.req), .outData(outC.data), .outAck(outC.ack), .outRdata(outC.rdata),
        .cyc, .interlock(1'b0), .clk, .rst_n);

endmodule: reqAckRelay
