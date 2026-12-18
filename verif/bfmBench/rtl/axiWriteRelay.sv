//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiWriteRelay
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: axiWriteRelay
module axiWriteRelay
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
import axiTypes_package::*;
(
    a2c_axi_write_if.dst inA,
    a2c_axi_write_if.dst inB,
    a2c_axi_write_if.src outA,
    a2c_axi_write_if.src outB,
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

    // Lane A: AW is {AWUSER, AWBURST, AWSIZE, AWLEN, AWADDR, AWID}, W is {WUSER, WLAST, WSTRB, WDATA, WID},
    // B is {BUSER, BRESP, BID}.
    localparam int unsigned AWA_W = $bits(inA.awuser) + 2 + 3 + 8 + $bits(inA.awaddr) + $bits(inA.awid);
    localparam int unsigned WA_W = $bits(inA.wuser) + 1 + $bits(inA.wstrb) + $bits(inA.wdata) + $bits(inA.wid);
    localparam int unsigned BA_W = $bits(inA.buser) + 2 + $bits(inA.bid);
    axiWrRelayLane #(`BENCH_NAME(BENCH) .STREAM(AX_LANE_A), .AWW(AWA_W), .WW(WA_W), .BW(BA_W)) uLaneA (
        .inAwvalid(inA.awvalid), .inAwready(inA.awready),
        .inAw({inA.awuser, inA.awburst, inA.awsize, inA.awlen, inA.awaddr, inA.awid}),
        .inWvalid(inA.wvalid), .inWready(inA.wready), .inW({inA.wuser, inA.wlast, inA.wstrb, inA.wdata, inA.wid}),
        .inBvalid(inA.bvalid), .inBready(inA.bready), .inB({inA.buser, inA.bresp, inA.bid}),
        .outAwvalid(outA.awvalid), .outAwready(outA.awready),
        .outAw({outA.awuser, outA.awburst, outA.awsize, outA.awlen, outA.awaddr, outA.awid}),
        .outWvalid(outA.wvalid), .outWready(outA.wready), .outW({outA.wuser, outA.wlast, outA.wstrb, outA.wdata, outA.wid}),
        .outBvalid(outA.bvalid), .outBready(outA.bready), .outB({outA.buser, outA.bresp, outA.bid}),
        .cyc, .clk, .rst_n);

    // Lane B: AW is {AWUSER, AWBURST, AWSIZE, AWLEN, AWADDR, AWID}, W is {WUSER, WLAST, WSTRB, WDATA, WID},
    // B is {BUSER, BRESP, BID}.
    localparam int unsigned AWB_W = $bits(inB.awuser) + 2 + 3 + 8 + $bits(inB.awaddr) + $bits(inB.awid);
    localparam int unsigned WB_W = $bits(inB.wuser) + 1 + $bits(inB.wstrb) + $bits(inB.wdata) + $bits(inB.wid);
    localparam int unsigned BB_W = $bits(inB.buser) + 2 + $bits(inB.bid);
    axiWrRelayLane #(`BENCH_NAME(BENCH) .STREAM(AX_LANE_B), .AWW(AWB_W), .WW(WB_W), .BW(BB_W), .FAULTS(1'b1)) uLaneB (
        .inAwvalid(inB.awvalid), .inAwready(inB.awready),
        .inAw({inB.awuser, inB.awburst, inB.awsize, inB.awlen, inB.awaddr, inB.awid}),
        .inWvalid(inB.wvalid), .inWready(inB.wready), .inW({inB.wuser, inB.wlast, inB.wstrb, inB.wdata, inB.wid}),
        .inBvalid(inB.bvalid), .inBready(inB.bready), .inB({inB.buser, inB.bresp, inB.bid}),
        .outAwvalid(outB.awvalid), .outAwready(outB.awready),
        .outAw({outB.awuser, outB.awburst, outB.awsize, outB.awlen, outB.awaddr, outB.awid}),
        .outWvalid(outB.wvalid), .outWready(outB.wready), .outW({outB.wuser, outB.wlast, outB.wstrb, outB.wdata, outB.wid}),
        .outBvalid(outB.bvalid), .outBready(outB.bready), .outB({outB.buser, outB.bresp, outB.bid}),
        .cyc, .clk, .rst_n);

endmodule: axiWriteRelay
