//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=reqAckSnd --importPackages reqAck_package
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: reqAckSnd
module reqAckSnd
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
// User supplied Import package statement(s)
import reqAck_package::*;
(
    a2c_req_ack_if.src outA,
    a2c_req_ack_if.src outB,
    a2c_req_ack_if.src outC,
    a2c_push_ack_if.src done,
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

    logic [RA_LANES-1:0] finished, pass;

    ackSndLane #(`BENCH_NAME(BENCH) .STREAM(RA_LANE_A), .W($bits(pay1St)), .HAS_DATA(1'b1), .KIND(ACK_KIND_REQ), .RW($bits(pay1St)), .FAULTS(1'b0), .RESET_FAULT(1'b1)) uLaneA (
        .req(outA.req), .data(outA.data), .ack(outA.ack), .rdata(outA.rdata), .cyc,
        .finished(finished[RA_LANE_A]), .pass(pass[RA_LANE_A]), .clk, .rst_n);
    ackSndLane #(`BENCH_NAME(BENCH) .STREAM(RA_LANE_B), .W($bits(pay37St)), .HAS_DATA(1'b1), .KIND(ACK_KIND_REQ), .RW($bits(pay37St)), .FAULTS(1'b1), .RESET_FAULT(1'b0)) uLaneB (
        .req(outB.req), .data(outB.data), .ack(outB.ack), .rdata(outB.rdata), .cyc,
        .finished(finished[RA_LANE_B]), .pass(pass[RA_LANE_B]), .clk, .rst_n);
    ackSndLane #(`BENCH_NAME(BENCH) .STREAM(RA_LANE_C), .W($bits(pay130St)), .HAS_DATA(1'b1), .KIND(ACK_KIND_REQ), .RW($bits(pay130St)), .FAULTS(1'b0), .RESET_FAULT(1'b0)) uLaneC (
        .req(outC.req), .data(outC.data), .ack(outC.ack), .rdata(outC.rdata), .cyc,
        .finished(finished[RA_LANE_C]), .pass(pass[RA_LANE_C]), .clk, .rst_n);

    benchDoneReport `BENCH_NAME_ONLY(BENCH) uDone (.done, .finished(&finished), .pass(&pass), .hold(1'b0), .clk, .rst_n);

endmodule: reqAckSnd
