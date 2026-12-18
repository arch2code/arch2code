//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=memorySnd
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: memorySnd
module memorySnd
// Generated Import package statement(s)
import memory_package::*;
import bfmBenchTypes_package::*;
(
    a2c_memory_if.src outA,
    a2c_memory_if.src outB,
    a2c_push_ack_if.src done,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END

    `include "bfmBenchName.svh"
`ifndef SYNTHESIS
    localparam string BENCH = "memory";
`endif

    // Edges since reset release; the first edge that can access is clock
    // BENCH_FIRST_CLOCK.
    `DFF_INST(benchCountT, cyc)
    assign n_cyc = cyc + 32'd1;

    logic [ME_LANES-1:0] finished, pass;

    memSndLane #(`BENCH_NAME(BENCH) .STREAM(ME_LANE_A), .W($bits(pay37St)), .AW($bits(meAddrSt)), .DEPTH(ME_DEPTH),
                 .FAULTS(1'b1), .RESET_FAULT(1'b1)) uLaneA (
        .enable(outA.enable), .wrEn(outA.wr_en), .addr(outA.addr), .wdata(outA.write_data), .rdata(outA.read_data),
        .cyc, .finished(finished[ME_LANE_A]), .pass(pass[ME_LANE_A]), .clk, .rst_n);
    memSndLane #(`BENCH_NAME(BENCH) .STREAM(ME_LANE_B), .W($bits(pay130St)), .AW($bits(meAddrSt)), .DEPTH(ME_DEPTH),
                 .FAULTS(1'b0), .RESET_FAULT(1'b0)) uLaneB (
        .enable(outB.enable), .wrEn(outB.wr_en), .addr(outB.addr), .wdata(outB.write_data), .rdata(outB.read_data),
        .cyc, .finished(finished[ME_LANE_B]), .pass(pass[ME_LANE_B]), .clk, .rst_n);

    benchDoneReport `BENCH_NAME_ONLY(BENCH) uDone (.done, .finished(&finished), .pass(&pass), .hold(1'b0), .clk, .rst_n);

endmodule: memorySnd
