`ifndef _RDYVLDSND_HDL_SV_WRAPPER_SV_GUARD_
`define _RDYVLDSND_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=rdyVldSnd
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module rdyVldSnd_hdl_sv_wrapper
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

    // a2c_rdy_vld_if.src
    output bit outC_vld,
    output bit [129:0] outC_data,
    input bit outC_rdy,

    // a2c_rdy_vld_if.src
    output bit outN_vld,
    output bit [36:0] outN_data,
    input bit outN_rdy,

    // a2c_rdy_vld_if.src
    output bit outM1_vld,
    output bit [63:0] outM1_data,
    input bit outM1_rdy,

    // a2c_rdy_vld_if.src
    output bit outM2_vld,
    output bit [63:0] outM2_data,
    input bit outM2_rdy,

    // a2c_rdy_vld_if.src
    output bit outM4_vld,
    output bit [63:0] outM4_data,
    input bit outM4_rdy,

    // a2c_push_ack_if.src
    output bit done_push,
    output bit [1:0] done_data,
    input bit done_ack,

    input clk,
    input rst_n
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

    // a2c_rdy_vld_if.src
    a2c_rdy_vld_if #(.data_t(pay130St)) outC();

    assign `A2C_HDL_BOUNDARY_DLY outC_vld = outC.vld;
    assign `A2C_HDL_BOUNDARY_DLY outC_data = outC.data;
    assign `A2C_HDL_BOUNDARY_DLY outC.rdy = outC_rdy;

    // a2c_rdy_vld_if.src
    a2c_rdy_vld_if #(.data_t(pay37St)) outN();

    assign `A2C_HDL_BOUNDARY_DLY outN_vld = outN.vld;
    assign `A2C_HDL_BOUNDARY_DLY outN_data = outN.data;
    assign `A2C_HDL_BOUNDARY_DLY outN.rdy = outN_rdy;

    // a2c_rdy_vld_if.src
    a2c_rdy_vld_if #(.data_t(pay64St)) outM1();

    assign `A2C_HDL_BOUNDARY_DLY outM1_vld = outM1.vld;
    assign `A2C_HDL_BOUNDARY_DLY outM1_data = outM1.data;
    assign `A2C_HDL_BOUNDARY_DLY outM1.rdy = outM1_rdy;

    // a2c_rdy_vld_if.src
    a2c_rdy_vld_if #(.data_t(pay64St)) outM2();

    assign `A2C_HDL_BOUNDARY_DLY outM2_vld = outM2.vld;
    assign `A2C_HDL_BOUNDARY_DLY outM2_data = outM2.data;
    assign `A2C_HDL_BOUNDARY_DLY outM2.rdy = outM2_rdy;

    // a2c_rdy_vld_if.src
    a2c_rdy_vld_if #(.data_t(pay64St)) outM4();

    assign `A2C_HDL_BOUNDARY_DLY outM4_vld = outM4.vld;
    assign `A2C_HDL_BOUNDARY_DLY outM4_data = outM4.data;
    assign `A2C_HDL_BOUNDARY_DLY outM4.rdy = outM4_rdy;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    rdyVldSnd dut (
        .outA(outA), // a2c_rdy_vld_if.src
        .outB(outB), // a2c_rdy_vld_if.src
        .outC(outC), // a2c_rdy_vld_if.src
        .outN(outN), // a2c_rdy_vld_if.src
        .outM1(outM1), // a2c_rdy_vld_if.src
        .outM2(outM2), // a2c_rdy_vld_if.src
        .outM4(outM4), // a2c_rdy_vld_if.src
        .done(done), // a2c_push_ack_if.src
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
    rdy_vld_xcheck outM1_xcheck (.clk(clk), .rst_n(rst_n), .intf(outM1));
    rdy_vld_xcheck outM2_xcheck (.clk(clk), .rst_n(rst_n), .intf(outM2));
    rdy_vld_xcheck outM4_xcheck (.clk(clk), .rst_n(rst_n), .intf(outM4));
    push_ack_xcheck done_xcheck (.clk(clk), .rst_n(rst_n), .intf(done));
    `endif

endmodule : rdyVldSnd_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _RDYVLDSND_HDL_SV_WRAPPER_SV_GUARD_
