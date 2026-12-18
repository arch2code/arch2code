//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=mcSnd
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: mcSnd
module mcSnd
// Generated Import package statement(s)
import axiTypes_package::*;
import multicycle_package::*;
import bfmBenchTypes_package::*;
(
    a2c_rdy_vld_if.src outRL,
    a2c_rdy_vld_if.src outRK,
    a2c_axi4_stream_if.src outSF,
    a2c_axi4_stream_if.src outSL,
    a2c_axi4_stream_if.src outSK,
    a2c_axi_read_if.src outAF,
    a2c_axi_read_if.src outAL,
    a2c_axi_write_if.src outWF,
    a2c_axi_write_if.src outWL,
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

    rdyVldSndLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_RL), .FAULTS(1'b1)) uLaneRL (
        .out(outRL), .cyc, .finished(finished[MC_LANE_RL]), .pass(pass[MC_LANE_RL]), .clk, .rst_n);
    rdyVldSndLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_RK)) uLaneRK (
        .out(outRK), .cyc, .finished(finished[MC_LANE_RK]), .pass(pass[MC_LANE_RK]), .clk, .rst_n);
    axi4StreamSndLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_SF), .MC(MC_AS_FIXED), .TLAST_FAULT(1'b1)) uLaneSF (
        .out(outSF), .cyc, .finished(finished[MC_LANE_SF]), .pass(pass[MC_LANE_SF]), .clk, .rst_n);
    axi4StreamSndLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_SL), .FAULTS(1'b1), .MC(MC_AS_CYCLE), .TLAST_FAULT(1'b1)) uLaneSL (
        .out(outSL), .cyc, .finished(finished[MC_LANE_SL]), .pass(pass[MC_LANE_SL]), .clk, .rst_n);
    axi4StreamSndLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_SK), .MC(MC_AS_CYCLE)) uLaneSK (
        .out(outSK), .cyc, .finished(finished[MC_LANE_SK]), .pass(pass[MC_LANE_SK]), .clk, .rst_n);

    // AXI lanes: FIXED_BEATS gives a fixed_size lane's burst length.
    axiRdSndLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_AF), .AW($bits(outAF.araddr)), .DW($bits(outAF.rdata)),
                   .IW($bits(outAF.arid)), .AUW($bits(outAF.aruser)), .DUW($bits(outAF.ruser)), .FIXED_BEATS(MC_AX_BEATS)) uLaneAF (
        .arvalid(outAF.arvalid), .arready(outAF.arready), .arid(outAF.arid), .araddr(outAF.araddr), .arlen(outAF.arlen),
        .arsize(outAF.arsize), .arburst(outAF.arburst), .aruser(outAF.aruser), .rvalid(outAF.rvalid), .rready(outAF.rready),
        .rid(outAF.rid), .rdata(outAF.rdata), .rresp(outAF.rresp), .rlast(outAF.rlast), .ruser(outAF.ruser), .cyc,
        .finished(finished[MC_LANE_AF]), .pass(pass[MC_LANE_AF]), .clk, .rst_n);
    axiRdSndLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_AL), .AW($bits(outAL.araddr)), .DW($bits(outAL.rdata)),
                   .IW($bits(outAL.arid)), .AUW($bits(outAL.aruser)), .DUW($bits(outAL.ruser)), .FIXED_BEATS(0)) uLaneAL (
        .arvalid(outAL.arvalid), .arready(outAL.arready), .arid(outAL.arid), .araddr(outAL.araddr), .arlen(outAL.arlen),
        .arsize(outAL.arsize), .arburst(outAL.arburst), .aruser(outAL.aruser), .rvalid(outAL.rvalid), .rready(outAL.rready),
        .rid(outAL.rid), .rdata(outAL.rdata), .rresp(outAL.rresp), .rlast(outAL.rlast), .ruser(outAL.ruser), .cyc,
        .finished(finished[MC_LANE_AL]), .pass(pass[MC_LANE_AL]), .clk, .rst_n);
    axiWrSndLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_WF), .AW($bits(outWF.awaddr)), .DW($bits(outWF.wdata)),
                   .IW($bits(outWF.awid)), .AUW($bits(outWF.awuser)), .WUW($bits(outWF.wuser)), .BUW($bits(outWF.buser)),
                   .FIXED_BEATS(MC_AX_BEATS)) uLaneWF (
        .awvalid(outWF.awvalid), .awready(outWF.awready), .awid(outWF.awid), .awaddr(outWF.awaddr), .awlen(outWF.awlen),
        .awsize(outWF.awsize), .awburst(outWF.awburst), .awuser(outWF.awuser), .wvalid(outWF.wvalid), .wready(outWF.wready),
        .wid(outWF.wid), .wdata(outWF.wdata), .wstrb(outWF.wstrb), .wlast(outWF.wlast), .wuser(outWF.wuser),
        .bvalid(outWF.bvalid), .bready(outWF.bready), .bid(outWF.bid), .bresp(outWF.bresp), .buser(outWF.buser), .cyc,
        .finished(finished[MC_LANE_WF]), .pass(pass[MC_LANE_WF]), .clk, .rst_n);
    axiWrSndLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_WL), .AW($bits(outWL.awaddr)), .DW($bits(outWL.wdata)),
                   .IW($bits(outWL.awid)), .AUW($bits(outWL.awuser)), .WUW($bits(outWL.wuser)), .BUW($bits(outWL.buser)),
                   .FIXED_BEATS(0)) uLaneWL (
        .awvalid(outWL.awvalid), .awready(outWL.awready), .awid(outWL.awid), .awaddr(outWL.awaddr), .awlen(outWL.awlen),
        .awsize(outWL.awsize), .awburst(outWL.awburst), .awuser(outWL.awuser), .wvalid(outWL.wvalid), .wready(outWL.wready),
        .wid(outWL.wid), .wdata(outWL.wdata), .wstrb(outWL.wstrb), .wlast(outWL.wlast), .wuser(outWL.wuser),
        .bvalid(outWL.bvalid), .bready(outWL.bready), .bid(outWL.bid), .bresp(outWL.bresp), .buser(outWL.buser), .cyc,
        .finished(finished[MC_LANE_WL]), .pass(pass[MC_LANE_WL]), .clk, .rst_n);

    benchDoneReport `BENCH_NAME_ONLY(BENCH) uDone (.done, .finished(&finished), .pass(&pass), .hold(1'b0), .clk, .rst_n);

endmodule: mcSnd
