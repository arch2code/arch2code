`ifndef _RDYVLDCLK2RCV_HDL_SV_WRAPPER_SV_GUARD_
`define _RDYVLDCLK2RCV_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=rdyVldClk2Rcv
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module rdyVldClk2Rcv_hdl_sv_wrapper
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

    // a2c_push_ack_if.src
    output bit done_push,
    output bit [1:0] done_data,
    input bit done_ack,

    input clk2,
    input rst2_n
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

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    rdyVldClk2Rcv dut (
        .inA(inA), // a2c_rdy_vld_if.dst
        .inB(inB), // a2c_rdy_vld_if.dst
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
    rdy_vld_xcheck inA_xcheck (.clk(clk2), .rst_n(rst2_n), .intf(inA));
    rdy_vld_xcheck inB_xcheck (.clk(clk2), .rst_n(rst2_n), .intf(inB));
    push_ack_xcheck done_xcheck (.clk(clk2), .rst_n(rst2_n), .intf(done));
    `endif

endmodule : rdyVldClk2Rcv_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _RDYVLDCLK2RCV_HDL_SV_WRAPPER_SV_GUARD_
