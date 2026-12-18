//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldClk2Snd
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: rdyVldClk2Snd
module rdyVldClk2Snd
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
(
    a2c_rdy_vld_if.src outA,
    a2c_rdy_vld_if.src outB,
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

    rdyVldSndLane #(`BENCH_NAME(BENCH) .STREAM(RV_LANE_A), .RESET_FAULT(1'b1)) uLaneA (.out(outA), .cyc, .finished(finished[0]), .pass(pass[0]), .clk, .rst_n);
    rdyVldSndLane #(`BENCH_NAME(BENCH) .STREAM(RV_LANE_B), .FAULTS(1'b1)) uLaneB (.out(outB), .cyc, .finished(finished[1]), .pass(pass[1]), .clk, .rst_n);

    benchDoneReport `BENCH_NAME_ONLY(BENCH) uDone (.done, .finished(&finished), .pass(&pass), .hold(1'b0), .clk, .rst_n);

endmodule: rdyVldClk2Snd
