//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiReadRelay
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: axiReadRelay
module axiReadRelay
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
import axiTypes_package::*;
(
    a2c_axi_read_if.dst inA,
    a2c_axi_read_if.dst inB,
    a2c_axi_read_if.src outA,
    a2c_axi_read_if.src outB,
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

    // Lane A: AR is {ARUSER, ARBURST, ARSIZE, ARLEN, ARADDR, ARID}, R is {RUSER, RLAST, RRESP, RDATA, RID}.
    localparam int unsigned ARA_W = $bits(inA.aruser) + 2 + 3 + 8 + $bits(inA.araddr) + $bits(inA.arid);
    localparam int unsigned RA_W = $bits(inA.ruser) + 1 + 2 + $bits(inA.rdata) + $bits(inA.rid);
    axiRdRelayLane #(`BENCH_NAME(BENCH) .STREAM(AX_LANE_A), .ARW(ARA_W), .RW(RA_W)) uLaneA (
        .inArvalid(inA.arvalid), .inArready(inA.arready),
        .inAr({inA.aruser, inA.arburst, inA.arsize, inA.arlen, inA.araddr, inA.arid}),
        .inRvalid(inA.rvalid), .inRready(inA.rready), .inR({inA.ruser, inA.rlast, inA.rresp, inA.rdata, inA.rid}),
        .outArvalid(outA.arvalid), .outArready(outA.arready),
        .outAr({outA.aruser, outA.arburst, outA.arsize, outA.arlen, outA.araddr, outA.arid}),
        .outRvalid(outA.rvalid), .outRready(outA.rready), .outR({outA.ruser, outA.rlast, outA.rresp, outA.rdata, outA.rid}),
        .interlock(1'b0), .cyc, .clk, .rst_n);

    // Lane B carries the faults; +bad_comb interlocks its ARREADY with lane A's
    // ARVALID (R13).
    // Lane B: AR is {ARUSER, ARBURST, ARSIZE, ARLEN, ARADDR, ARID}, R is {RUSER, RLAST, RRESP, RDATA, RID}.
    localparam int unsigned ARB_W = $bits(inB.aruser) + 2 + 3 + 8 + $bits(inB.araddr) + $bits(inB.arid);
    localparam int unsigned RB_W = $bits(inB.ruser) + 1 + 2 + $bits(inB.rdata) + $bits(inB.rid);
    axiRdRelayLane #(`BENCH_NAME(BENCH) .STREAM(AX_LANE_B), .ARW(ARB_W), .RW(RB_W), .FAULTS(1'b1)) uLaneB (
        .inArvalid(inB.arvalid), .inArready(inB.arready),
        .inAr({inB.aruser, inB.arburst, inB.arsize, inB.arlen, inB.araddr, inB.arid}),
        .inRvalid(inB.rvalid), .inRready(inB.rready), .inR({inB.ruser, inB.rlast, inB.rresp, inB.rdata, inB.rid}),
        .outArvalid(outB.arvalid), .outArready(outB.arready),
        .outAr({outB.aruser, outB.arburst, outB.arsize, outB.arlen, outB.araddr, outB.arid}),
        .outRvalid(outB.rvalid), .outRready(outB.rready), .outR({outB.ruser, outB.rlast, outB.rresp, outB.rdata, outB.rid}),
        .interlock(inA.arvalid), .cyc, .clk, .rst_n);

endmodule: axiReadRelay
