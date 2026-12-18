`ifndef _STATUSRCV_HDL_SV_WRAPPER_SV_GUARD_
`define _STATUSRCV_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=statusRcv
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module statusRcv_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
(
    // a2c_status_if.dst
    input bit [36:0] inA_data,

    // a2c_status_if.dst
    input bit inB_data,

    // a2c_status_if.dst
    input bit [129:0] inC_data,

    // a2c_push_ack_if.src
    output bit done_push,
    output bit [1:0] done_data,
    input bit done_ack,

    input clk,
    input rst_n
);
    // a2c_status_if.dst
    a2c_status_if #(.data_t(pay37St)) inA();

    assign `A2C_HDL_BOUNDARY_DLY inA.data = inA_data;

    // a2c_status_if.dst
    a2c_status_if #(.data_t(pay1St)) inB();

    assign `A2C_HDL_BOUNDARY_DLY inB.data = inB_data;

    // a2c_status_if.dst
    a2c_status_if #(.data_t(pay130St)) inC();

    assign `A2C_HDL_BOUNDARY_DLY inC.data = inC_data;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    statusRcv dut (
        .inA(inA), // a2c_status_if.dst
        .inB(inB), // a2c_status_if.dst
        .inC(inC), // a2c_status_if.dst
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
    status_xcheck inA_xcheck (.clk(clk), .rst_n(rst_n), .intf(inA));
    status_xcheck inB_xcheck (.clk(clk), .rst_n(rst_n), .intf(inB));
    status_xcheck inC_xcheck (.clk(clk), .rst_n(rst_n), .intf(inC));
    push_ack_xcheck done_xcheck (.clk(clk), .rst_n(rst_n), .intf(done));
    `endif

endmodule : statusRcv_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _STATUSRCV_HDL_SV_WRAPPER_SV_GUARD_
