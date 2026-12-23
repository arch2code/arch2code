//

// GENERATED_CODE_PARAM --block=vcgLvl
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: vcgLvl
module vcgLvl
// Generated Import package statement(s)
import vcg_package::*;
(
    status_if.src lvl,
    rdy_vld_if.src beat,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END

    // Fixture RTL for test_vl_cosim_gaps.py, not a design to copy. Beat k, for
    // k = 1 to VCG_BEATS, goes out with lvl = k from the same edge. The edge
    // that takes it sets lvl to VCG_TAKEN, and the next beat goes out at the
    // edge after.
    `DFFR_INST(logic, vld, 1'b0)
    `DFFR_INST(vcgByteT, cnt, '0)
    `DFFR_INST(vcgByteT, level, vcgByteT'(VCG_TAKEN))
    always_comb begin
        n_vld = vld;
        n_cnt = cnt;
        n_level = level;
        if (vld && beat.rdy) begin
            n_vld = 1'b0;
            n_level = vcgByteT'(VCG_TAKEN);
        end else if (!vld && cnt != vcgByteT'(VCG_BEATS)) begin
            n_vld = 1'b1;
            n_cnt = cnt + 1'b1;
            n_level = cnt + 1'b1;
        end
    end
    assign beat.vld = vld;
    assign beat.data = vcgBeatSt'(cnt);
    assign lvl.data = vcgLvlSt'(level);

endmodule: vcgLvl
