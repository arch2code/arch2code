//

// GENERATED_CODE_PARAM --block=vfsComb
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: vfsComb
module vfsComb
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

    // clk reaches logic other than rising-edge flops:
    // - a clock-gating cell: the enable latch is open while clk is low, and
    //   the gated clock gclk = clk & en_l clocks the counter gcnt;
    // - a clock-selected mux, sel = clk ? d : ~d, sampled into the beat;
    // - the output level lvl = clk & d[1], which falls at each falling edge.

    logic en_l;
    logic gclk;
    vfsByteT gcnt;
    vfsByteT sel;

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
            n_beat = '{cnt: cnt, a: gcnt, b: sel};
        end
    end
    assign out.vld = vld;
    assign out.data = beat;

    always_latch begin
        if (!clk) begin
            en_l = d[0];
        end
    end
    assign gclk = clk & en_l;
    always_ff @(posedge gclk or negedge rst_n) begin
        if (!rst_n) begin
            gcnt <= '0;
        end else begin
            gcnt <= gcnt + 1'b1;
        end
    end
    assign sel = clk ? d : ~d;
    assign lvl.data = vfsLvlSt'(clk & d[1]);

endmodule: vfsComb
