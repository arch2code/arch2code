`ifndef _RDYVLDSND_HDL_SV_WRAPPER_SV_GUARD_
`define _RDYVLDSND_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=rdyVldSnd
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module rdyVldSnd_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
(
    // rdy_vld_if.src
    output bit outA_vld,
    output bit outA_data,
    input bit outA_rdy,

    // rdy_vld_if.src
    output bit outB_vld,
    output bit [36:0] outB_data,
    input bit outB_rdy,

    // rdy_vld_if.src
    output bit outC_vld,
    output bit [129:0] outC_data,
    input bit outC_rdy,

    // rdy_vld_if.src
    output bit outN_vld,
    output bit [36:0] outN_data,
    input bit outN_rdy,

    // push_ack_if.src
    output bit done_push,
    output bit [32:0] done_data,
    input bit done_ack,

    input clk,
    input rst_n
);
    // rdy_vld_if.src
    rdy_vld_if #(.data_t(pay1St)) outA();

    assign `A2C_HDL_BOUNDARY_DLY outA_vld = outA.vld;
    assign `A2C_HDL_BOUNDARY_DLY outA_data = outA.data;
    assign `A2C_HDL_BOUNDARY_DLY outA.rdy = outA_rdy;

    // rdy_vld_if.src
    rdy_vld_if #(.data_t(pay37St)) outB();

    assign `A2C_HDL_BOUNDARY_DLY outB_vld = outB.vld;
    assign `A2C_HDL_BOUNDARY_DLY outB_data = outB.data;
    assign `A2C_HDL_BOUNDARY_DLY outB.rdy = outB_rdy;

    // rdy_vld_if.src
    rdy_vld_if #(.data_t(pay130St)) outC();

    assign `A2C_HDL_BOUNDARY_DLY outC_vld = outC.vld;
    assign `A2C_HDL_BOUNDARY_DLY outC_data = outC.data;
    assign `A2C_HDL_BOUNDARY_DLY outC.rdy = outC_rdy;

    // rdy_vld_if.src
    rdy_vld_if #(.data_t(pay37St)) outN();

    assign `A2C_HDL_BOUNDARY_DLY outN_vld = outN.vld;
    assign `A2C_HDL_BOUNDARY_DLY outN_data = outN.data;
    assign `A2C_HDL_BOUNDARY_DLY outN.rdy = outN_rdy;

    // push_ack_if.src
    push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    rdyVldSnd dut (
        .outA(outA), // rdy_vld_if.src
        .outB(outB), // rdy_vld_if.src
        .outC(outC), // rdy_vld_if.src
        .outN(outN), // rdy_vld_if.src
        .done(done), // push_ack_if.src
        .clk(clk),
        .rst_n(rst_n)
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
    rdy_vld_xcheck outA_xcheck (.clk(clk), .rst_n(rst_n), .intf(outA));
    rdy_vld_xcheck outB_xcheck (.clk(clk), .rst_n(rst_n), .intf(outB));
    rdy_vld_xcheck outC_xcheck (.clk(clk), .rst_n(rst_n), .intf(outC));
    rdy_vld_xcheck outN_xcheck (.clk(clk), .rst_n(rst_n), .intf(outN));
    push_ack_xcheck done_xcheck (.clk(clk), .rst_n(rst_n), .intf(done));
    `endif

endmodule : rdyVldSnd_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _RDYVLDSND_HDL_SV_WRAPPER_SV_GUARD_
