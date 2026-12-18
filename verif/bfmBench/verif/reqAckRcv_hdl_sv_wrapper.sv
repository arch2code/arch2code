`ifndef _REQACKRCV_HDL_SV_WRAPPER_SV_GUARD_
`define _REQACKRCV_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=reqAckRcv
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module reqAckRcv_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
(
    // a2c_req_ack_if.dst
    input bit inA_req,
    input bit inA_data,
    output bit inA_ack,
    output bit inA_rdata,

    // a2c_req_ack_if.dst
    input bit inB_req,
    input bit [36:0] inB_data,
    output bit inB_ack,
    output bit [36:0] inB_rdata,

    // a2c_req_ack_if.dst
    input bit inC_req,
    input bit [129:0] inC_data,
    output bit inC_ack,
    output bit [129:0] inC_rdata,

    // a2c_push_ack_if.src
    output bit done_push,
    output bit [1:0] done_data,
    input bit done_ack,

    input clk,
    input rst_n
);
    // a2c_req_ack_if.dst
    a2c_req_ack_if #(.data_t(pay1St), .rdata_t(pay1St)) inA();

    assign `A2C_HDL_BOUNDARY_DLY inA.req = inA_req;
    assign `A2C_HDL_BOUNDARY_DLY inA.data = inA_data;
    assign `A2C_HDL_BOUNDARY_DLY inA_ack = inA.ack;
    assign `A2C_HDL_BOUNDARY_DLY inA_rdata = inA.rdata;

    // a2c_req_ack_if.dst
    a2c_req_ack_if #(.data_t(pay37St), .rdata_t(pay37St)) inB();

    assign `A2C_HDL_BOUNDARY_DLY inB.req = inB_req;
    assign `A2C_HDL_BOUNDARY_DLY inB.data = inB_data;
    assign `A2C_HDL_BOUNDARY_DLY inB_ack = inB.ack;
    assign `A2C_HDL_BOUNDARY_DLY inB_rdata = inB.rdata;

    // a2c_req_ack_if.dst
    a2c_req_ack_if #(.data_t(pay130St), .rdata_t(pay130St)) inC();

    assign `A2C_HDL_BOUNDARY_DLY inC.req = inC_req;
    assign `A2C_HDL_BOUNDARY_DLY inC.data = inC_data;
    assign `A2C_HDL_BOUNDARY_DLY inC_ack = inC.ack;
    assign `A2C_HDL_BOUNDARY_DLY inC_rdata = inC.rdata;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    reqAckRcv dut (
        .inA(inA), // a2c_req_ack_if.dst
        .inB(inB), // a2c_req_ack_if.dst
        .inC(inC), // a2c_req_ack_if.dst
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
    req_ack_xcheck inA_xcheck (.clk(clk), .rst_n(rst_n), .intf(inA));
    req_ack_xcheck inB_xcheck (.clk(clk), .rst_n(rst_n), .intf(inB));
    req_ack_xcheck inC_xcheck (.clk(clk), .rst_n(rst_n), .intf(inC));
    push_ack_xcheck done_xcheck (.clk(clk), .rst_n(rst_n), .intf(done));
    `endif

endmodule : reqAckRcv_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _REQACKRCV_HDL_SV_WRAPPER_SV_GUARD_
