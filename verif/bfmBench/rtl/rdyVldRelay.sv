//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldRelay
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: rdyVldRelay
module rdyVldRelay
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
(
    rdy_vld_if.dst inA,
    rdy_vld_if.dst inB,
    rdy_vld_if.dst inC,
    rdy_vld_if.dst inN,
    rdy_vld_if.src outA,
    rdy_vld_if.src outB,
    rdy_vld_if.src outC,
    rdy_vld_if.src outN,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END

    // Edges since reset release; the first edge that can transfer is clock 1.
    `DFF_INST(logic [31:0], cyc)
    assign n_cyc = cyc + 32'd1;

    rdyVldRelayLane #(.LANE(0)) uLaneA (.in(inA), .out(outA), .cyc, .interlock(1'b0), .clk, .rst_n);
    rdyVldRelayLane #(.LANE(1)) uLaneB (.in(inB), .out(outB), .cyc, .interlock(inC.vld), .clk, .rst_n);
    rdyVldRelayLane #(.LANE(2)) uLaneC (.in(inC), .out(outC), .cyc, .interlock(1'b0), .clk, .rst_n);
    rdyVldRelayLane #(.LANE(3), .NO_BACKPRESSURE(1'b1)) uLaneN (.in(inN), .out(outN), .cyc, .interlock(1'b0), .clk, .rst_n);

endmodule: rdyVldRelay
