//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiReadSnd
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: axiReadSnd
module axiReadSnd
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
import axiTypes_package::*;
(
    a2c_axi_read_if.src outA,
    a2c_axi_read_if.src outB,
    a2c_push_ack_if.src done,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END

    `include "bfmBenchName.svh"
`ifndef SYNTHESIS
    localparam string BENCH = "axi_read";
`endif

    // Edges since reset release; the first edge that can transfer is clock
    // BENCH_FIRST_CLOCK.
    `DFF_INST(benchCountT, cyc)
    assign n_cyc = cyc + 32'd1;

    logic [AX_LANES-1:0] finished, pass;

    axiRdSndLane #(`BENCH_NAME(BENCH) .STREAM(AX_LANE_A), .AW($bits(outA.araddr)), .DW($bits(outA.rdata)), .IW($bits(outA.arid)),
                   .AUW($bits(outA.aruser)), .DUW($bits(outA.ruser)), .HAS_USER(1'b0), .FAULTS(1'b0), .RESET_FAULT(1'b1)) uLaneA (
        .arvalid(outA.arvalid), .arready(outA.arready), .arid(outA.arid), .araddr(outA.araddr), .arlen(outA.arlen),
        .arsize(outA.arsize), .arburst(outA.arburst), .aruser(outA.aruser), .rvalid(outA.rvalid), .rready(outA.rready),
        .rid(outA.rid), .rdata(outA.rdata), .rresp(outA.rresp), .rlast(outA.rlast), .ruser(outA.ruser), .cyc,
        .finished(finished[AX_LANE_A]), .pass(pass[AX_LANE_A]), .clk, .rst_n);
    axiRdSndLane #(`BENCH_NAME(BENCH) .STREAM(AX_LANE_B), .AW($bits(outB.araddr)), .DW($bits(outB.rdata)), .IW($bits(outB.arid)),
                   .AUW($bits(outB.aruser)), .DUW($bits(outB.ruser)), .HAS_USER(1'b1), .FAULTS(1'b1), .RESET_FAULT(1'b0)) uLaneB (
        .arvalid(outB.arvalid), .arready(outB.arready), .arid(outB.arid), .araddr(outB.araddr), .arlen(outB.arlen),
        .arsize(outB.arsize), .arburst(outB.arburst), .aruser(outB.aruser), .rvalid(outB.rvalid), .rready(outB.rready),
        .rid(outB.rid), .rdata(outB.rdata), .rresp(outB.rresp), .rlast(outB.rlast), .ruser(outB.ruser), .cyc,
        .finished(finished[AX_LANE_B]), .pass(pass[AX_LANE_B]), .clk, .rst_n);

    benchDoneReport `BENCH_NAME_ONLY(BENCH) uDone (.done, .finished(&finished), .pass(&pass), .hold(1'b0), .clk, .rst_n);

endmodule: axiReadSnd
