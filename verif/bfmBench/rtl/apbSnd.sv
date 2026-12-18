//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=apbSnd
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: apbSnd
module apbSnd
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
import apb_package::*;
(
    a2c_apb_if.src outA,
    a2c_apb_if.src outB,
    a2c_push_ack_if.src done,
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

    logic [AP_LANES-1:0] finished, pass;

    apbSndLane #(`BENCH_NAME(BENCH) .STREAM(AP_LANE_A), .AW($bits(apbAddr8St)), .DW($bits(apbData32St)), .FAULTS(1'b0), .RESET_FAULT(1'b1)) uLaneA (
        .psel(outA.psel), .penable(outA.penable), .pwrite(outA.pwrite), .paddr(outA.paddr), .pwdata(outA.pwdata),
        .pready(outA.pready), .prdata(outA.prdata), .pslverr(outA.pslverr), .cyc,
        .finished(finished[AP_LANE_A]), .pass(pass[AP_LANE_A]), .clk, .rst_n);
    apbSndLane #(`BENCH_NAME(BENCH) .STREAM(AP_LANE_B), .AW($bits(apbAddr12St)), .DW($bits(apbData37St)), .FAULTS(1'b1), .RESET_FAULT(1'b0)) uLaneB (
        .psel(outB.psel), .penable(outB.penable), .pwrite(outB.pwrite), .paddr(outB.paddr), .pwdata(outB.pwdata),
        .pready(outB.pready), .prdata(outB.prdata), .pslverr(outB.pslverr), .cyc,
        .finished(finished[AP_LANE_B]), .pass(pass[AP_LANE_B]), .clk, .rst_n);

    benchDoneReport `BENCH_NAME_ONLY(BENCH) uDone (.done, .finished(&finished), .pass(&pass), .hold(1'b0), .clk, .rst_n);

endmodule: apbSnd
