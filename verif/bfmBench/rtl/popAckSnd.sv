//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=popAckSnd --importPackages popAck_package
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: popAckSnd
module popAckSnd
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
// User supplied Import package statement(s)
import popAck_package::*;
(
    a2c_pop_ack_if.src outA,
    a2c_pop_ack_if.src outB,
    a2c_pop_ack_if.src outC,
    a2c_push_ack_if.src done,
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

    logic [PO_LANES-1:0] finished, pass;

    ackSndLane #(`BENCH_NAME(BENCH) .STREAM(PO_LANE_A), .W(1), .HAS_DATA(1'b0), .KIND(ACK_KIND_POP), .RW($bits(pay1St)), .FAULTS(1'b0), .RESET_FAULT(1'b1)) uLaneA (
        .req(outA.pop), .data(), .ack(outA.ack), .rdata(outA.rdata), .cyc,
        .finished(finished[PO_LANE_A]), .pass(pass[PO_LANE_A]), .clk, .rst_n);
    ackSndLane #(`BENCH_NAME(BENCH) .STREAM(PO_LANE_B), .W(1), .HAS_DATA(1'b0), .KIND(ACK_KIND_POP), .RW($bits(pay37St)), .FAULTS(1'b1), .RESET_FAULT(1'b0)) uLaneB (
        .req(outB.pop), .data(), .ack(outB.ack), .rdata(outB.rdata), .cyc,
        .finished(finished[PO_LANE_B]), .pass(pass[PO_LANE_B]), .clk, .rst_n);
    ackSndLane #(`BENCH_NAME(BENCH) .STREAM(PO_LANE_C), .W(1), .HAS_DATA(1'b0), .KIND(ACK_KIND_POP), .RW($bits(pay130St)), .FAULTS(1'b0), .RESET_FAULT(1'b0)) uLaneC (
        .req(outC.pop), .data(), .ack(outC.ack), .rdata(outC.rdata), .cyc,
        .finished(finished[PO_LANE_C]), .pass(pass[PO_LANE_C]), .clk, .rst_n);

    benchDoneReport `BENCH_NAME_ONLY(BENCH) uDone (.done, .finished(&finished), .pass(&pass), .hold(1'b0), .clk, .rst_n);

endmodule: popAckSnd
