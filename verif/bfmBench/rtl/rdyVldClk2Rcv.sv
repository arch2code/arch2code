//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldClk2Rcv
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: rdyVldClk2Rcv
module rdyVldClk2Rcv
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
(
    a2c_rdy_vld_if.dst inA,
    a2c_rdy_vld_if.dst inB,
    a2c_push_ack_if.src done,
    input clk2, rst2_n
);

    // Default-domain aliases: the bare flop macros expand to clk / rst_n
    wire clk = clk2;
    wire rst_n = rst2_n;

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END

    import rdyVld_package::*;
    import rdyVldClk2_package::*;

    `include "bfmBenchName.svh"
`ifndef SYNTHESIS
    localparam string BENCH = "rdy_vld_clk2";
`endif

    // Edges since reset release; the first edge that can transfer is clock
    // BENCH_FIRST_CLOCK.
    `DFF_INST(benchCountT, cyc)
    assign n_cyc = cyc + 32'd1;

    logic [RV_CLK2_LANES-1:0] finished, pass;

    rdyVldRcvLane #(`BENCH_NAME(BENCH) .STREAM(RV_LANE_A)) uLaneA (.in(inA), .cyc, .interlock(1'b0), .finished(finished[0]), .pass(pass[0]), .clk, .rst_n);
    rdyVldRcvLane #(`BENCH_NAME(BENCH) .STREAM(RV_LANE_B), .FAULTS(1'b1)) uLaneB (.in(inB), .cyc, .interlock(1'b0), .finished(finished[1]), .pass(pass[1]), .clk, .rst_n);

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

endmodule: rdyVldClk2Rcv
