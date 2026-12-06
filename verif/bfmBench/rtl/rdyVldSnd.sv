//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldSnd
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: rdyVldSnd
module rdyVldSnd
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
(
    rdy_vld_if.src outA,
    rdy_vld_if.src outB,
    rdy_vld_if.src outC,
    rdy_vld_if.src outN,
    push_ack_if.src done,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END

    logic [31:0] n;

    initial begin
        n = 32'd256;
        void'($value$plusargs("n=%d", n));
    end

    // Edges since reset release; the first edge that can transfer is clock 1.
    `DFF_INST(logic [31:0], cyc)
    assign n_cyc = cyc + 32'd1;

    logic [3:0] finished, pass;

    rdyVldSndLane #(.LANE(0)) uLaneA (.out(outA), .cyc, .finished(finished[0]), .pass(pass[0]), .clk, .rst_n);
    rdyVldSndLane #(.LANE(1)) uLaneB (.out(outB), .cyc, .finished(finished[1]), .pass(pass[1]), .clk, .rst_n);
    rdyVldSndLane #(.LANE(2)) uLaneC (.out(outC), .cyc, .finished(finished[2]), .pass(pass[2]), .clk, .rst_n);
    rdyVldSndLane #(.LANE(3), .NO_BACKPRESSURE(1'b1)) uLaneN (.out(outN), .cyc, .finished(finished[3]), .pass(pass[3]), .clk, .rst_n);

    // Reports done once every lane has finished, with push held until ack.
    `DFF_INST(logic, donePush)
    `DFF_INST(logic, doneSent)

    always_comb begin
        n_donePush = donePush;
        n_doneSent = doneSent;
        if (donePush && done.ack) begin
            n_donePush = 1'b0;
            n_doneSent = 1'b1;
        end else if (&finished && !doneSent && !donePush) begin
            n_donePush = 1'b1;
        end
        done.push = donePush;
        done.data = '{pass: benchBit1T'(&pass), xfers: benchCountT'(32'd4 * n)};
    end

endmodule: rdyVldSnd
