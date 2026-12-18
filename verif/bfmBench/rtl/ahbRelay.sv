//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=ahbRelay --importPackages bfmBenchTypes_package
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: ahbRelay
module ahbRelay
// Generated Import package statement(s)
import ahb_package::*;
// User supplied Import package statement(s)
import bfmBenchTypes_package::*;
(
    a2c_ahb_if.dst inA,
    a2c_ahb_if.dst inB,
    a2c_ahb_if.src outA,
    a2c_ahb_if.src outB,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END


    `include "bfmBenchName.svh"
`ifndef SYNTHESIS
    localparam string BENCH = "ahb";
`endif

    // Edges since reset release; the first edge that can transfer is clock
    // BENCH_FIRST_CLOCK.
    `DFF_INST(benchCountT, cyc)
    assign n_cyc = cyc + 32'd1;

    ahbRelayLane #(`BENCH_NAME(BENCH) .STREAM(AH_LANE_A), .AW($bits(ahbLaneAAddrSt)), .DW($bits(ahbLaneADataSt))) uLaneA (
        .inSel(inA.hsel), .inAddr(inA.haddr), .inTrans(inA.htrans), .inWrite(inA.hwrite), .inSize(inA.hsize),
        .inBurst(inA.hburst), .inProt(inA.hprot), .inLock(inA.hmastlock), .inWdata(inA.hwdata), .inReady(inA.hready),
        .inReadyOut(inA.hreadyout), .inRdata(inA.hrdata), .inResp(inA.hresp),
        .outSel(outA.hsel), .outAddr(outA.haddr), .outTrans(outA.htrans), .outWrite(outA.hwrite), .outSize(outA.hsize),
        .outBurst(outA.hburst), .outProt(outA.hprot), .outLock(outA.hmastlock), .outWdata(outA.hwdata), .outReady(outA.hready),
        .outReadyOut(outA.hreadyout), .outRdata(outA.hrdata), .outResp(outA.hresp),
        .cyc, .clk, .rst_n);
    // Lane B carries the faults.
    ahbRelayLane #(`BENCH_NAME(BENCH) .STREAM(AH_LANE_B), .AW($bits(ahbLaneBAddrSt)), .DW($bits(ahbLaneBDataSt)), .FAULTS(1'b1)) uLaneB (
        .inSel(inB.hsel), .inAddr(inB.haddr), .inTrans(inB.htrans), .inWrite(inB.hwrite), .inSize(inB.hsize),
        .inBurst(inB.hburst), .inProt(inB.hprot), .inLock(inB.hmastlock), .inWdata(inB.hwdata), .inReady(inB.hready),
        .inReadyOut(inB.hreadyout), .inRdata(inB.hrdata), .inResp(inB.hresp),
        .outSel(outB.hsel), .outAddr(outB.haddr), .outTrans(outB.htrans), .outWrite(outB.hwrite), .outSize(outB.hsize),
        .outBurst(outB.hburst), .outProt(outB.hprot), .outLock(outB.hmastlock), .outWdata(outB.hwdata), .outReady(outB.hready),
        .outReadyOut(outB.hreadyout), .outRdata(outB.hrdata), .outResp(outB.hresp),
        .cyc, .clk, .rst_n);

endmodule: ahbRelay
