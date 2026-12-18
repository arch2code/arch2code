//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=mcRelay
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: mcRelay
module mcRelay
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
    a2c_rdy_vld_if.src outRL,
    a2c_rdy_vld_if.src outRK,
    a2c_axi4_stream_if.src outSF,
    a2c_axi4_stream_if.src outSL,
    a2c_axi4_stream_if.src outSK,
    a2c_axi_read_if.dst inAF,
    a2c_axi_read_if.dst inAL,
    a2c_axi_write_if.dst inWF,
    a2c_axi_write_if.dst inWL,
    a2c_axi_read_if.src outAF,
    a2c_axi_read_if.src outAL,
    a2c_axi_write_if.src outWF,
    a2c_axi_write_if.src outWL,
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

    rdyVldRelayLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_RL)) uLaneRL (.in(inRL), .out(outRL), .cyc, .interlock(1'b0), .clk, .rst_n);
    rdyVldRelayLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_RK)) uLaneRK (.in(inRK), .out(outRK), .cyc, .interlock(1'b0), .clk, .rst_n);
    axi4StreamRelayLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_SF)) uLaneSF (.in(inSF), .out(outSF), .cyc, .interlock(1'b0), .clk, .rst_n);
    axi4StreamRelayLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_SL)) uLaneSL (.in(inSL), .out(outSL), .cyc, .interlock(1'b0), .clk, .rst_n);
    axi4StreamRelayLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_SK)) uLaneSK (.in(inSK), .out(outSK), .cyc, .interlock(1'b0), .clk, .rst_n);

    // AXI lanes.
    axiRdRelayLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_AF),
                     .ARW($bits(inAF.aruser) + 2 + 3 + 8 + $bits(inAF.araddr) + $bits(inAF.arid)),
                     .RW($bits(inAF.ruser) + 1 + 2 + $bits(inAF.rdata) + $bits(inAF.rid))) uLaneAF (
        .inArvalid(inAF.arvalid), .inArready(inAF.arready),
        .inAr({inAF.aruser, inAF.arburst, inAF.arsize, inAF.arlen, inAF.araddr, inAF.arid}),
        .inRvalid(inAF.rvalid), .inRready(inAF.rready), .inR({inAF.ruser, inAF.rlast, inAF.rresp, inAF.rdata, inAF.rid}),
        .outArvalid(outAF.arvalid), .outArready(outAF.arready),
        .outAr({outAF.aruser, outAF.arburst, outAF.arsize, outAF.arlen, outAF.araddr, outAF.arid}),
        .outRvalid(outAF.rvalid), .outRready(outAF.rready), .outR({outAF.ruser, outAF.rlast, outAF.rresp, outAF.rdata, outAF.rid}),
        .interlock(1'b0), .cyc, .clk, .rst_n);
    axiRdRelayLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_AL),
                     .ARW($bits(inAL.aruser) + 2 + 3 + 8 + $bits(inAL.araddr) + $bits(inAL.arid)),
                     .RW($bits(inAL.ruser) + 1 + 2 + $bits(inAL.rdata) + $bits(inAL.rid))) uLaneAL (
        .inArvalid(inAL.arvalid), .inArready(inAL.arready),
        .inAr({inAL.aruser, inAL.arburst, inAL.arsize, inAL.arlen, inAL.araddr, inAL.arid}),
        .inRvalid(inAL.rvalid), .inRready(inAL.rready), .inR({inAL.ruser, inAL.rlast, inAL.rresp, inAL.rdata, inAL.rid}),
        .outArvalid(outAL.arvalid), .outArready(outAL.arready),
        .outAr({outAL.aruser, outAL.arburst, outAL.arsize, outAL.arlen, outAL.araddr, outAL.arid}),
        .outRvalid(outAL.rvalid), .outRready(outAL.rready), .outR({outAL.ruser, outAL.rlast, outAL.rresp, outAL.rdata, outAL.rid}),
        .interlock(1'b0), .cyc, .clk, .rst_n);
    axiWrRelayLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_WF),
                     .AWW($bits(inWF.awuser) + 2 + 3 + 8 + $bits(inWF.awaddr) + $bits(inWF.awid)),
                     .WW($bits(inWF.wuser) + 1 + $bits(inWF.wstrb) + $bits(inWF.wdata) + $bits(inWF.wid)),
                     .BW($bits(inWF.buser) + 2 + $bits(inWF.bid))) uLaneWF (
        .inAwvalid(inWF.awvalid), .inAwready(inWF.awready),
        .inAw({inWF.awuser, inWF.awburst, inWF.awsize, inWF.awlen, inWF.awaddr, inWF.awid}),
        .inWvalid(inWF.wvalid), .inWready(inWF.wready), .inW({inWF.wuser, inWF.wlast, inWF.wstrb, inWF.wdata, inWF.wid}),
        .inBvalid(inWF.bvalid), .inBready(inWF.bready), .inB({inWF.buser, inWF.bresp, inWF.bid}),
        .outAwvalid(outWF.awvalid), .outAwready(outWF.awready),
        .outAw({outWF.awuser, outWF.awburst, outWF.awsize, outWF.awlen, outWF.awaddr, outWF.awid}),
        .outWvalid(outWF.wvalid), .outWready(outWF.wready), .outW({outWF.wuser, outWF.wlast, outWF.wstrb, outWF.wdata, outWF.wid}),
        .outBvalid(outWF.bvalid), .outBready(outWF.bready), .outB({outWF.buser, outWF.bresp, outWF.bid}),
        .cyc, .clk, .rst_n);
    axiWrRelayLane #(`BENCH_NAME(BENCH) .STREAM(MC_LANE_WL),
                     .AWW($bits(inWL.awuser) + 2 + 3 + 8 + $bits(inWL.awaddr) + $bits(inWL.awid)),
                     .WW($bits(inWL.wuser) + 1 + $bits(inWL.wstrb) + $bits(inWL.wdata) + $bits(inWL.wid)),
                     .BW($bits(inWL.buser) + 2 + $bits(inWL.bid))) uLaneWL (
        .inAwvalid(inWL.awvalid), .inAwready(inWL.awready),
        .inAw({inWL.awuser, inWL.awburst, inWL.awsize, inWL.awlen, inWL.awaddr, inWL.awid}),
        .inWvalid(inWL.wvalid), .inWready(inWL.wready), .inW({inWL.wuser, inWL.wlast, inWL.wstrb, inWL.wdata, inWL.wid}),
        .inBvalid(inWL.bvalid), .inBready(inWL.bready), .inB({inWL.buser, inWL.bresp, inWL.bid}),
        .outAwvalid(outWL.awvalid), .outAwready(outWL.awready),
        .outAw({outWL.awuser, outWL.awburst, outWL.awsize, outWL.awlen, outWL.awaddr, outWL.awid}),
        .outWvalid(outWL.wvalid), .outWready(outWL.wready), .outW({outWL.wuser, outWL.wlast, outWL.wstrb, outWL.wdata, outWL.wid}),
        .outBvalid(outWL.bvalid), .outBready(outWL.bready), .outB({outWL.buser, outWL.bresp, outWL.bid}),
        .cyc, .clk, .rst_n);

endmodule: mcRelay
