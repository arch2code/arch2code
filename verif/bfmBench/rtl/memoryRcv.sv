//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=memoryRcv
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: memoryRcv
module memoryRcv
// Generated Import package statement(s)
import memory_package::*;
import bfmBenchTypes_package::*;
(
    a2c_memory_if.dst inA,
    a2c_memory_if.dst inB,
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

    memRcvLane #(`BENCH_NAME(BENCH) .STREAM(ME_LANE_A), .W($bits(pay37St)), .AW($bits(meAddrSt)), .DEPTH(ME_DEPTH),
                 .FAULTS(1'b1)) uLaneA (
        .enable(inA.enable), .wrEn(inA.wr_en), .addr(inA.addr), .wdata(inA.write_data), .rdata(inA.read_data),
        .cyc, .finished(finished[ME_LANE_A]), .pass(pass[ME_LANE_A]), .clk, .rst_n);
    memRcvLane #(`BENCH_NAME(BENCH) .STREAM(ME_LANE_B), .W($bits(pay130St)), .AW($bits(meAddrSt)), .DEPTH(ME_DEPTH),
                 .FAULTS(1'b0)) uLaneB (
        .enable(inB.enable), .wrEn(inB.wr_en), .addr(inB.addr), .wdata(inB.write_data), .rdata(inB.read_data),
        .cyc, .finished(finished[ME_LANE_B]), .pass(pass[ME_LANE_B]), .clk, .rst_n);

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

endmodule: memoryRcv
