//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=externalRegRcv --importPackages externalReg_package
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: externalRegRcv
module externalRegRcv
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
// User supplied Import package statement(s)
import externalReg_package::*;
(
    a2c_external_reg_if.dst inA,
    a2c_external_reg_if.dst inB,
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

    erRcvLane #(`BENCH_NAME(BENCH) .STREAM(ER_LANE_A), .W($bits(pay37St)), .FAULTS(1'b1)) uLaneA (
        .write(inA.write), .wdata(inA.wdata), .rdata(inA.rdata),
        .cyc, .finished(finished[ER_LANE_A]), .pass(pass[ER_LANE_A]), .clk, .rst_n);
    erRcvLane #(`BENCH_NAME(BENCH) .STREAM(ER_LANE_B), .W($bits(pay130St)), .FAULTS(1'b0)) uLaneB (
        .write(inB.write), .wdata(inB.wdata), .rdata(inB.rdata),
        .cyc, .finished(finished[ER_LANE_B]), .pass(pass[ER_LANE_B]), .clk, .rst_n);

    // The owner never refuses a write.
    assign inA.pslverr = 1'b0;
    assign inB.pslverr = 1'b0;

    // Oracle control G17: +bad_nodone withholds the done report.
`ifndef SYNTHESIS
    bit noDone;
    initial begin
        noDone = $test$plusargs("bad_nodone");
    end
`else
    localparam bit noDone = 1'b0;
`endif

    benchDoneReport `BENCH_NAME_ONLY(BENCH) uDone (.done, .finished(&finished), .pass(&pass), .hold(noDone), .clk, .rst_n);

endmodule: externalRegRcv
