//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=externalRegSnd --importPackages externalReg_package
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: externalRegSnd
module externalRegSnd
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
// User supplied Import package statement(s)
import externalReg_package::*;
(
    a2c_external_reg_if.src outA,
    a2c_external_reg_if.src outB,
    a2c_push_ack_if.src done,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END

    `include "bfmBenchName.svh"
`ifndef SYNTHESIS
    localparam string BENCH = "external_reg";
`endif

    // Edges since reset release; the first edge that can write is clock
    // BENCH_FIRST_CLOCK.
    `DFF_INST(benchCountT, cyc)
    assign n_cyc = cyc + 32'd1;

    logic [ER_LANES-1:0] finished, pass;

    erSndLane #(`BENCH_NAME(BENCH) .STREAM(ER_LANE_A), .W($bits(pay37St)), .FAULTS(1'b1), .RESET_FAULT(1'b1)) uLaneA (
        .write(outA.write), .wdata(outA.wdata), .rdata(outA.rdata),
        .cyc, .finished(finished[ER_LANE_A]), .pass(pass[ER_LANE_A]), .clk, .rst_n);
    erSndLane #(`BENCH_NAME(BENCH) .STREAM(ER_LANE_B), .W($bits(pay130St)), .FAULTS(1'b0), .RESET_FAULT(1'b0)) uLaneB (
        .write(outB.write), .wdata(outB.wdata), .rdata(outB.rdata),
        .cyc, .finished(finished[ER_LANE_B]), .pass(pass[ER_LANE_B]), .clk, .rst_n);

    benchDoneReport `BENCH_NAME_ONLY(BENCH) uDone (.done, .finished(&finished), .pass(&pass), .hold(1'b0), .clk, .rst_n);

endmodule: externalRegSnd
