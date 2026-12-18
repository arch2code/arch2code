`ifndef _RDYVLDRCV_HDL_SV_WRAPPER_SV_GUARD_
`define _RDYVLDRCV_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=rdyVldRcv
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module rdyVldRcv_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
(
    // a2c_rdy_vld_if.dst
    input bit inA_vld,
    input bit inA_data,
    output bit inA_rdy,

    // a2c_rdy_vld_if.dst
    input bit inB_vld,
    input bit [36:0] inB_data,
    output bit inB_rdy,

    // a2c_rdy_vld_if.dst
    input bit inC_vld,
    input bit [129:0] inC_data,
    output bit inC_rdy,

    // a2c_rdy_vld_if.dst
    input bit inN_vld,
    input bit [36:0] inN_data,
    output bit inN_rdy,

    // a2c_rdy_vld_if.dst
    input bit inM1_vld,
    input bit [63:0] inM1_data,
    output bit inM1_rdy,

    // a2c_rdy_vld_if.dst
    input bit inM2_vld,
    input bit [63:0] inM2_data,
    output bit inM2_rdy,

    // a2c_rdy_vld_if.dst
    input bit inM4_vld,
    input bit [63:0] inM4_data,
    output bit inM4_rdy,

    // a2c_push_ack_if.src
    output bit done_push,
    output bit [1:0] done_data,
    input bit done_ack,

    input clk,
    input rst_n
);
    // a2c_rdy_vld_if.dst
    a2c_rdy_vld_if #(.data_t(pay1St)) inA();

    assign `A2C_HDL_BOUNDARY_DLY inA.vld = inA_vld;
    assign `A2C_HDL_BOUNDARY_DLY inA.data = inA_data;
    assign `A2C_HDL_BOUNDARY_DLY inA_rdy = inA.rdy;

    // a2c_rdy_vld_if.dst
    a2c_rdy_vld_if #(.data_t(pay37St)) inB();

    assign `A2C_HDL_BOUNDARY_DLY inB.vld = inB_vld;
    assign `A2C_HDL_BOUNDARY_DLY inB.data = inB_data;
    assign `A2C_HDL_BOUNDARY_DLY inB_rdy = inB.rdy;

    // a2c_rdy_vld_if.dst
    a2c_rdy_vld_if #(.data_t(pay130St)) inC();

    assign `A2C_HDL_BOUNDARY_DLY inC.vld = inC_vld;
    assign `A2C_HDL_BOUNDARY_DLY inC.data = inC_data;
    assign `A2C_HDL_BOUNDARY_DLY inC_rdy = inC.rdy;

    // a2c_rdy_vld_if.dst
    a2c_rdy_vld_if #(.data_t(pay37St)) inN();

    assign `A2C_HDL_BOUNDARY_DLY inN.vld = inN_vld;
    assign `A2C_HDL_BOUNDARY_DLY inN.data = inN_data;
    assign `A2C_HDL_BOUNDARY_DLY inN_rdy = inN.rdy;

    // a2c_rdy_vld_if.dst
    a2c_rdy_vld_if #(.data_t(pay64St)) inM1();

    assign `A2C_HDL_BOUNDARY_DLY inM1.vld = inM1_vld;
    assign `A2C_HDL_BOUNDARY_DLY inM1.data = inM1_data;
    assign `A2C_HDL_BOUNDARY_DLY inM1_rdy = inM1.rdy;

    // a2c_rdy_vld_if.dst
    a2c_rdy_vld_if #(.data_t(pay64St)) inM2();

    assign `A2C_HDL_BOUNDARY_DLY inM2.vld = inM2_vld;
    assign `A2C_HDL_BOUNDARY_DLY inM2.data = inM2_data;
    assign `A2C_HDL_BOUNDARY_DLY inM2_rdy = inM2.rdy;

    // a2c_rdy_vld_if.dst
    a2c_rdy_vld_if #(.data_t(pay64St)) inM4();

    assign `A2C_HDL_BOUNDARY_DLY inM4.vld = inM4_vld;
    assign `A2C_HDL_BOUNDARY_DLY inM4.data = inM4_data;
    assign `A2C_HDL_BOUNDARY_DLY inM4_rdy = inM4.rdy;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    rdyVldRcv dut (
        .inA(inA), // a2c_rdy_vld_if.dst
        .inB(inB), // a2c_rdy_vld_if.dst
        .inC(inC), // a2c_rdy_vld_if.dst
        .inN(inN), // a2c_rdy_vld_if.dst
        .inM1(inM1), // a2c_rdy_vld_if.dst
        .inM2(inM2), // a2c_rdy_vld_if.dst
        .inM4(inM4), // a2c_rdy_vld_if.dst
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
    rdy_vld_xcheck inA_xcheck (.clk(clk), .rst_n(rst_n), .intf(inA));
    rdy_vld_xcheck inB_xcheck (.clk(clk), .rst_n(rst_n), .intf(inB));
    rdy_vld_xcheck inC_xcheck (.clk(clk), .rst_n(rst_n), .intf(inC));
    rdy_vld_xcheck inN_xcheck (.clk(clk), .rst_n(rst_n), .intf(inN));
    rdy_vld_xcheck inM1_xcheck (.clk(clk), .rst_n(rst_n), .intf(inM1));
    rdy_vld_xcheck inM2_xcheck (.clk(clk), .rst_n(rst_n), .intf(inM2));
    rdy_vld_xcheck inM4_xcheck (.clk(clk), .rst_n(rst_n), .intf(inM4));
    push_ack_xcheck done_xcheck (.clk(clk), .rst_n(rst_n), .intf(done));
    `endif

endmodule : rdyVldRcv_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _RDYVLDRCV_HDL_SV_WRAPPER_SV_GUARD_
