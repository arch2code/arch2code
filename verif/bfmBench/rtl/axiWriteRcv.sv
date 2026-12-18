//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiWriteRcv
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: axiWriteRcv
module axiWriteRcv
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
import axiTypes_package::*;
(
    a2c_axi_write_if.dst inA,
    a2c_axi_write_if.dst inB,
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

    axiWrRcvLane #(`BENCH_NAME(BENCH) .STREAM(AX_LANE_A), .AW($bits(inA.awaddr)), .DW($bits(inA.wdata)), .IW($bits(inA.awid)),
                   .AUW($bits(inA.awuser)), .WUW($bits(inA.wuser)), .BUW($bits(inA.buser)), .HAS_USER(1'b0), .FAULTS(1'b0)) uLaneA (
        .awvalid(inA.awvalid), .awready(inA.awready), .awid(inA.awid), .awaddr(inA.awaddr), .awlen(inA.awlen),
        .awsize(inA.awsize), .awburst(inA.awburst), .awuser(inA.awuser), .wvalid(inA.wvalid), .wready(inA.wready),
        .wid(inA.wid), .wdata(inA.wdata), .wstrb(inA.wstrb), .wlast(inA.wlast), .wuser(inA.wuser),
        .bvalid(inA.bvalid), .bready(inA.bready), .bid(inA.bid), .bresp(inA.bresp), .buser(inA.buser), .cyc,
        .finished(finished[AX_LANE_A]), .pass(pass[AX_LANE_A]), .clk, .rst_n);
    axiWrRcvLane #(`BENCH_NAME(BENCH) .STREAM(AX_LANE_B), .AW($bits(inB.awaddr)), .DW($bits(inB.wdata)), .IW($bits(inB.awid)),
                   .AUW($bits(inB.awuser)), .WUW($bits(inB.wuser)), .BUW($bits(inB.buser)), .HAS_USER(1'b1), .FAULTS(1'b1)) uLaneB (
        .awvalid(inB.awvalid), .awready(inB.awready), .awid(inB.awid), .awaddr(inB.awaddr), .awlen(inB.awlen),
        .awsize(inB.awsize), .awburst(inB.awburst), .awuser(inB.awuser), .wvalid(inB.wvalid), .wready(inB.wready),
        .wid(inB.wid), .wdata(inB.wdata), .wstrb(inB.wstrb), .wlast(inB.wlast), .wuser(inB.wuser),
        .bvalid(inB.bvalid), .bready(inB.bready), .bid(inB.bid), .bresp(inB.bresp), .buser(inB.buser), .cyc,
        .finished(finished[AX_LANE_B]), .pass(pass[AX_LANE_B]), .clk, .rst_n);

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

endmodule: axiWriteRcv
