//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiWriteSnd
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: axiWriteSnd
module axiWriteSnd
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
import axiTypes_package::*;
(
    a2c_axi_write_if.src outA,
    a2c_axi_write_if.src outB,
    a2c_push_ack_if.src done,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END

    `include "bfmBenchName.svh"
`ifndef SYNTHESIS
    localparam string BENCH = "axi_write";
`endif

    // Edges since reset release; the first edge that can transfer is clock
    // BENCH_FIRST_CLOCK.
    `DFF_INST(benchCountT, cyc)
    assign n_cyc = cyc + 32'd1;

    logic [AX_LANES-1:0] finished, pass;

    axiWrSndLane #(`BENCH_NAME(BENCH) .STREAM(AX_LANE_A), .AW($bits(outA.awaddr)), .DW($bits(outA.wdata)), .IW($bits(outA.awid)),
                   .AUW($bits(outA.awuser)), .WUW($bits(outA.wuser)), .BUW($bits(outA.buser)), .HAS_USER(1'b0), .FAULTS(1'b0), .RESET_FAULT(1'b1)) uLaneA (
        .awvalid(outA.awvalid), .awready(outA.awready), .awid(outA.awid), .awaddr(outA.awaddr), .awlen(outA.awlen),
        .awsize(outA.awsize), .awburst(outA.awburst), .awuser(outA.awuser), .wvalid(outA.wvalid), .wready(outA.wready),
        .wid(outA.wid), .wdata(outA.wdata), .wstrb(outA.wstrb), .wlast(outA.wlast), .wuser(outA.wuser),
        .bvalid(outA.bvalid), .bready(outA.bready), .bid(outA.bid), .bresp(outA.bresp), .buser(outA.buser), .cyc,
        .finished(finished[AX_LANE_A]), .pass(pass[AX_LANE_A]), .clk, .rst_n);
    axiWrSndLane #(`BENCH_NAME(BENCH) .STREAM(AX_LANE_B), .AW($bits(outB.awaddr)), .DW($bits(outB.wdata)), .IW($bits(outB.awid)),
                   .AUW($bits(outB.awuser)), .WUW($bits(outB.wuser)), .BUW($bits(outB.buser)), .HAS_USER(1'b1), .FAULTS(1'b1), .RESET_FAULT(1'b0)) uLaneB (
        .awvalid(outB.awvalid), .awready(outB.awready), .awid(outB.awid), .awaddr(outB.awaddr), .awlen(outB.awlen),
        .awsize(outB.awsize), .awburst(outB.awburst), .awuser(outB.awuser), .wvalid(outB.wvalid), .wready(outB.wready),
        .wid(outB.wid), .wdata(outB.wdata), .wstrb(outB.wstrb), .wlast(outB.wlast), .wuser(outB.wuser),
        .bvalid(outB.bvalid), .bready(outB.bready), .bid(outB.bid), .bresp(outB.bresp), .buser(outB.buser), .cyc,
        .finished(finished[AX_LANE_B]), .pass(pass[AX_LANE_B]), .clk, .rst_n);

    benchDoneReport `BENCH_NAME_ONLY(BENCH) uDone (.done, .finished(&finished), .pass(&pass), .hold(1'b0), .clk, .rst_n);

endmodule: axiWriteSnd
