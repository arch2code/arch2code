//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=mcRcv
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: mcRcv
module mcRcv
// Generated Import package statement(s)
import axiTypes_package::*;
import multicycle_package::*;
import bfmBenchTypes_package::*;
(
    a2c_rdy_vld_if.dst inRL,
    a2c_rdy_vld_if.dst inRK,
    a2c_axi4_stream_if.dst inSF,
    a2c_axi4_stream_if.dst inSL,
    a2c_axi4_stream_if.dst inSK,
    a2c_axi_read_if.dst inAF,
    a2c_axi_read_if.dst inAL,
    a2c_axi_write_if.dst inWF,
    a2c_axi_write_if.dst inWL,
    a2c_push_ack_if.src done,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END

    `include "bfmBenchName.svh"
`ifndef SYNTHESIS
    localparam string BENCH = "multicycle";
`endif

    // Edges since reset release; the first edge that can transfer is clock
    // BENCH_FIRST_CLOCK.
    `DFF_INST(benchCountT, cyc)
    assign n_cyc = cyc + 32'd1;

    logic [MC_LANES-1:0] finished, pass;

    // BEATS 0: the burst length changes from burst to burst.
    rdyVldRcvLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_RL), .BEATS(0)) uLaneRL (
        .in(inRL), .cyc, .interlock(1'b0), .finished(finished[MC_LANE_RL]), .pass(pass[MC_LANE_RL]), .clk, .rst_n);
    rdyVldRcvLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_RK), .BEATS(0)) uLaneRK (
        .in(inRK), .cyc, .interlock(1'b0), .finished(finished[MC_LANE_RK]), .pass(pass[MC_LANE_RK]), .clk, .rst_n);
    axi4StreamRcvLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_SF), .MC(MC_AS_FIXED), .BEATS(MC_AS_BEATS)) uLaneSF (
        .in(inSF), .cyc, .interlock(1'b0), .finished(finished[MC_LANE_SF]), .pass(pass[MC_LANE_SF]), .clk, .rst_n);
    axi4StreamRcvLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_SL), .MC(MC_AS_CYCLE), .BEATS(0)) uLaneSL (
        .in(inSL), .cyc, .interlock(1'b0), .finished(finished[MC_LANE_SL]), .pass(pass[MC_LANE_SL]), .clk, .rst_n);
    axi4StreamRcvLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_SK), .MC(MC_AS_CYCLE), .BEATS(0)) uLaneSK (
        .in(inSK), .cyc, .interlock(1'b0), .finished(finished[MC_LANE_SK]), .pass(pass[MC_LANE_SK]), .clk, .rst_n);

    // AXI lanes: FIXED_BEATS gives a fixed_size lane's burst length.
    axiRdRcvLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_AF), .AW($bits(inAF.araddr)), .DW($bits(inAF.rdata)),
                   .IW($bits(inAF.arid)), .AUW($bits(inAF.aruser)), .DUW($bits(inAF.ruser)), .FIXED_BEATS(MC_AX_BEATS)) uLaneAF (
        .arvalid(inAF.arvalid), .arready(inAF.arready), .arid(inAF.arid), .araddr(inAF.araddr), .arlen(inAF.arlen),
        .arsize(inAF.arsize), .arburst(inAF.arburst), .aruser(inAF.aruser), .rvalid(inAF.rvalid), .rready(inAF.rready),
        .rid(inAF.rid), .rdata(inAF.rdata), .rresp(inAF.rresp), .rlast(inAF.rlast), .ruser(inAF.ruser), .cyc,
        .finished(finished[MC_LANE_AF]), .pass(pass[MC_LANE_AF]), .clk, .rst_n);
    axiRdRcvLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_AL), .AW($bits(inAL.araddr)), .DW($bits(inAL.rdata)),
                   .IW($bits(inAL.arid)), .AUW($bits(inAL.aruser)), .DUW($bits(inAL.ruser)), .FIXED_BEATS(0)) uLaneAL (
        .arvalid(inAL.arvalid), .arready(inAL.arready), .arid(inAL.arid), .araddr(inAL.araddr), .arlen(inAL.arlen),
        .arsize(inAL.arsize), .arburst(inAL.arburst), .aruser(inAL.aruser), .rvalid(inAL.rvalid), .rready(inAL.rready),
        .rid(inAL.rid), .rdata(inAL.rdata), .rresp(inAL.rresp), .rlast(inAL.rlast), .ruser(inAL.ruser), .cyc,
        .finished(finished[MC_LANE_AL]), .pass(pass[MC_LANE_AL]), .clk, .rst_n);
    axiWrRcvLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_WF), .AW($bits(inWF.awaddr)), .DW($bits(inWF.wdata)),
                   .IW($bits(inWF.awid)), .AUW($bits(inWF.awuser)), .WUW($bits(inWF.wuser)), .BUW($bits(inWF.buser)),
                   .FIXED_BEATS(MC_AX_BEATS)) uLaneWF (
        .awvalid(inWF.awvalid), .awready(inWF.awready), .awid(inWF.awid), .awaddr(inWF.awaddr), .awlen(inWF.awlen),
        .awsize(inWF.awsize), .awburst(inWF.awburst), .awuser(inWF.awuser), .wvalid(inWF.wvalid), .wready(inWF.wready),
        .wid(inWF.wid), .wdata(inWF.wdata), .wstrb(inWF.wstrb), .wlast(inWF.wlast), .wuser(inWF.wuser),
        .bvalid(inWF.bvalid), .bready(inWF.bready), .bid(inWF.bid), .bresp(inWF.bresp), .buser(inWF.buser), .cyc,
        .finished(finished[MC_LANE_WF]), .pass(pass[MC_LANE_WF]), .clk, .rst_n);
    axiWrRcvLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_WL), .AW($bits(inWL.awaddr)), .DW($bits(inWL.wdata)),
                   .IW($bits(inWL.awid)), .AUW($bits(inWL.awuser)), .WUW($bits(inWL.wuser)), .BUW($bits(inWL.buser)),
                   .FIXED_BEATS(0)) uLaneWL (
        .awvalid(inWL.awvalid), .awready(inWL.awready), .awid(inWL.awid), .awaddr(inWL.awaddr), .awlen(inWL.awlen),
        .awsize(inWL.awsize), .awburst(inWL.awburst), .awuser(inWL.awuser), .wvalid(inWL.wvalid), .wready(inWL.wready),
        .wid(inWL.wid), .wdata(inWL.wdata), .wstrb(inWL.wstrb), .wlast(inWL.wlast), .wuser(inWL.wuser),
        .bvalid(inWL.bvalid), .bready(inWL.bready), .bid(inWL.bid), .bresp(inWL.bresp), .buser(inWL.buser), .cyc,
        .finished(finished[MC_LANE_WL]), .pass(pass[MC_LANE_WL]), .clk, .rst_n);

    benchDoneReport `BENCH_NAME_ONLY(BENCH) uDone (.done, .finished(&finished), .pass(&pass), .hold(1'b0), .clk, .rst_n);

endmodule: mcRcv
