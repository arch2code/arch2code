`ifndef _RDYVLDCLK2SND_HDL_SV_WRAPPER_SV_GUARD_
`define _RDYVLDCLK2SND_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=rdyVldClk2Snd
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module rdyVldClk2Snd_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
(
    // a2c_rdy_vld_if.src
    output bit outA_vld,
    output bit outA_data,
    input bit outA_rdy,

    // a2c_rdy_vld_if.src
    output bit outB_vld,
    output bit [36:0] outB_data,
    input bit outB_rdy,

    // a2c_push_ack_if.src
    output bit done_push,
    output bit [1:0] done_data,
    input bit done_ack,

    input clk2,
    input rst2_n
);
    // a2c_rdy_vld_if.src
    a2c_rdy_vld_if #(.data_t(pay1St)) outA();

    assign `A2C_HDL_BOUNDARY_DLY outA_vld = outA.vld;
    assign `A2C_HDL_BOUNDARY_DLY outA_data = outA.data;
    assign `A2C_HDL_BOUNDARY_DLY outA.rdy = outA_rdy;

    // a2c_rdy_vld_if.src
    a2c_rdy_vld_if #(.data_t(pay37St)) outB();

    assign `A2C_HDL_BOUNDARY_DLY outB_vld = outB.vld;
    assign `A2C_HDL_BOUNDARY_DLY outB_data = outB.data;
    assign `A2C_HDL_BOUNDARY_DLY outB.rdy = outB_rdy;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    rdyVldClk2Snd dut (
        .outA(outA), // a2c_rdy_vld_if.src
        .outB(outB), // a2c_rdy_vld_if.src
        .done(done), // a2c_push_ack_if.src
        .clk2(clk2),
        .rst2_n(rst2_n)
    );

    `ifdef VCS_DEBUG
    // Module scope, so %m names this module and not the initial block.
    string a2c_waves_scope;
    initial if ($test$plusargs("fsdbTrace")) begin
        if (!$value$plusargs("a2c_waves_scope=%s", a2c_waves_scope)) a2c_waves_scope = $sformatf("%m");
        $fsdbDumpvars(0, "instance=", a2c_waves_scope, "+all");
    end
    `endif

    `ifndef VERILATOR
    rdy_vld_xcheck outA_xcheck (.clk(clk2), .rst_n(rst2_n), .intf(outA));
    rdy_vld_xcheck outB_xcheck (.clk(clk2), .rst_n(rst2_n), .intf(outB));
    push_ack_xcheck done_xcheck (.clk(clk2), .rst_n(rst2_n), .intf(done));
    `endif

endmodule : rdyVldClk2Snd_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _RDYVLDCLK2SND_HDL_SV_WRAPPER_SV_GUARD_
