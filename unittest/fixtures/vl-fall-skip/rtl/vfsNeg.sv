//

// GENERATED_CODE_PARAM --block=vfsNeg
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: vfsNeg
module vfsNeg
// Generated Import package statement(s)
import vfs_package::*;
(
    rdy_vld_if.dst in,
    rdy_vld_if.src out,
    status_if.src lvl,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END

    // A falling-edge flop: nq takes d at each falling edge of clk, and drives
    // the beat and the output level.

    vfsByteT nq;

    // Fixture RTL for test_vl_fall_skip_rtl.py, not a design to copy: it puts
    // the clock where vl_ico_gate must see it.
    //
    // in is ready from the first clock out of reset; each sample lands in d.
    `DFFR_INST(logic, rdy, 1'b0)
    `DFFR_INST(vfsByteT, d, '0)
    always_comb begin
        n_rdy = 1'b1;
        n_d = d;
        if (in.vld && rdy) begin
            n_d = in.data.val;
        end
    end
    assign in.rdy = rdy;

    // One beat per clock once out of reset, held while the sink is not ready.
    `DFFR_INST(logic, vld, 1'b0)
    `DFFR_INST(vfsByteT, cnt, '0)
    `DFFR_INST(vfsOutSt, beat, '0)
    always_comb begin
        n_vld = vld;
        n_cnt = cnt;
        n_beat = beat;
        if (!vld || out.rdy) begin
            n_vld = 1'b1;
            n_cnt = cnt + 1'b1;
            n_beat = '{cnt: cnt, a: nq, b: nq ^ d};
        end
    end
    assign out.vld = vld;
    assign out.data = beat;

    always_ff @(negedge clk or negedge rst_n) begin
        if (!rst_n) begin
            nq <= '0;
        end else begin
            nq <= d;
        end
    end
    assign lvl.data = vfsLvlSt'(nq[0]);

endmodule: vfsNeg
