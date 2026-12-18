//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=apbRelay
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: apbRelay
module apbRelay
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
import apb_package::*;
(
    a2c_apb_if.dst inA,
    a2c_apb_if.dst inB,
    a2c_apb_if.src outA,
    a2c_apb_if.src outB,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END


    `include "bfmBenchName.svh"
`ifndef SYNTHESIS
    localparam string BENCH = "apb";
`endif

    // Edges since reset release; the first edge that can transfer is clock
    // BENCH_FIRST_CLOCK.
    `DFF_INST(benchCountT, cyc)
    assign n_cyc = cyc + 32'd1;

    apbRelayLane #(`BENCH_NAME(BENCH) .STREAM(AP_LANE_A), .AW($bits(apbAddr8St)), .DW($bits(apbData32St))) uLaneA (
        .inSel(inA.psel), .inEn(inA.penable), .inWrite(inA.pwrite), .inAddr(inA.paddr), .inWdata(inA.pwdata),
        .inReady(inA.pready), .inRdata(inA.prdata), .inSlverr(inA.pslverr),
        .outSel(outA.psel), .outEn(outA.penable), .outWrite(outA.pwrite), .outAddr(outA.paddr), .outWdata(outA.pwdata),
        .outReady(outA.pready), .outRdata(outA.prdata), .outSlverr(outA.pslverr), .interlock(1'b0),
        .cyc, .clk, .rst_n);
    // Lane B carries the faults; +bad_comb interlocks its PREADY with lane A's
    // PSEL (R13).
    apbRelayLane #(`BENCH_NAME(BENCH) .STREAM(AP_LANE_B), .AW($bits(apbAddr12St)), .DW($bits(apbData37St)), .FAULTS(1'b1)) uLaneB (
        .inSel(inB.psel), .inEn(inB.penable), .inWrite(inB.pwrite), .inAddr(inB.paddr), .inWdata(inB.pwdata),
        .inReady(inB.pready), .inRdata(inB.prdata), .inSlverr(inB.pslverr),
        .outSel(outB.psel), .outEn(outB.penable), .outWrite(outB.pwrite), .outAddr(outB.paddr), .outWdata(outB.pwdata),
        .outReady(outB.pready), .outRdata(outB.prdata), .outSlverr(outB.pslverr), .interlock(inA.psel),
        .cyc, .clk, .rst_n);

endmodule: apbRelay
