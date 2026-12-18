//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=ahbSnd
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: ahbSnd
module ahbSnd
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
import ahb_package::*;
(
    a2c_ahb_if.src outA,
    a2c_ahb_if.src outB,
    a2c_push_ack_if.src done,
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

    logic [AH_LANES-1:0] finished, pass;

    ahbSndLane #(`BENCH_NAME(BENCH) .STREAM(AH_LANE_A), .AW($bits(ahbLaneAAddrSt)), .DW($bits(ahbLaneADataSt)), .FAULTS(1'b0), .RESET_FAULT(1'b1)) uLaneA (
        .hsel(outA.hsel), .haddr(outA.haddr), .htrans(outA.htrans), .hwrite(outA.hwrite), .hsize(outA.hsize),
        .hburst(outA.hburst), .hprot(outA.hprot), .hmastlock(outA.hmastlock), .hwdata(outA.hwdata), .hready(outA.hready),
        .hreadyout(outA.hreadyout), .hrdata(outA.hrdata), .hresp(outA.hresp), .cyc,
        .finished(finished[AH_LANE_A]), .pass(pass[AH_LANE_A]), .clk, .rst_n);
    ahbSndLane #(`BENCH_NAME(BENCH) .STREAM(AH_LANE_B), .AW($bits(ahbLaneBAddrSt)), .DW($bits(ahbLaneBDataSt)), .FAULTS(1'b1), .RESET_FAULT(1'b0)) uLaneB (
        .hsel(outB.hsel), .haddr(outB.haddr), .htrans(outB.htrans), .hwrite(outB.hwrite), .hsize(outB.hsize),
        .hburst(outB.hburst), .hprot(outB.hprot), .hmastlock(outB.hmastlock), .hwdata(outB.hwdata), .hready(outB.hready),
        .hreadyout(outB.hreadyout), .hrdata(outB.hrdata), .hresp(outB.hresp), .cyc,
        .finished(finished[AH_LANE_B]), .pass(pass[AH_LANE_B]), .clk, .rst_n);

    benchDoneReport `BENCH_NAME_ONLY(BENCH) uDone (.done, .finished(&finished), .pass(&pass), .hold(1'b0), .clk, .rst_n);

endmodule: ahbSnd
