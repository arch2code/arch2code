`ifndef _RAWRCV_HDL_SV_WRAPPER_SV_GUARD_
`define _RAWRCV_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=rawRcv
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module rawRcv_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
(
    // raw_if.dst
    input bit [36:0] inA_data,

    // raw_if.dst
    input bit inB_data,

    // raw_if.dst
    input bit [129:0] inC_data,

    // push_ack_if.src
    output bit done_push,
    output bit [1:0] done_data,
    input bit done_ack,

    input clk,
    input rst_n
);
    // raw_if.dst
    raw_if #(.data_t(pay37St)) inA();

    assign `A2C_HDL_BOUNDARY_DLY inA.data = inA_data;

    // raw_if.dst
    raw_if #(.data_t(pay1St)) inB();

    assign `A2C_HDL_BOUNDARY_DLY inB.data = inB_data;

    // raw_if.dst
    raw_if #(.data_t(pay130St)) inC();

    assign `A2C_HDL_BOUNDARY_DLY inC.data = inC_data;

    // push_ack_if.src
    push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    rawRcv dut (
        .inA(inA), // raw_if.dst
        .inB(inB), // raw_if.dst
        .inC(inC), // raw_if.dst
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
    `ifndef SYNTHESIS
    raw_xcheck inA_xcheck (.clk(clk), .rst_n(rst_n), .intf(inA));
    raw_xcheck inB_xcheck (.clk(clk), .rst_n(rst_n), .intf(inB));
    raw_xcheck inC_xcheck (.clk(clk), .rst_n(rst_n), .intf(inC));
    push_ack_xcheck done_xcheck (.clk(clk), .rst_n(rst_n), .intf(done));
    `endif
    `endif

endmodule : rawRcv_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _RAWRCV_HDL_SV_WRAPPER_SV_GUARD_
