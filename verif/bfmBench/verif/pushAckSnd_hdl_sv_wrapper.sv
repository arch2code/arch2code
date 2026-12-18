`ifndef _PUSHACKSND_HDL_SV_WRAPPER_SV_GUARD_
`define _PUSHACKSND_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=pushAckSnd
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module pushAckSnd_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
(
    // a2c_push_ack_if.src
    output bit outA_push,
    output bit outA_data,
    input bit outA_ack,

    // a2c_push_ack_if.src
    output bit outB_push,
    output bit [36:0] outB_data,
    input bit outB_ack,

    // a2c_push_ack_if.src
    output bit outC_push,
    output bit [129:0] outC_data,
    input bit outC_ack,

    // a2c_push_ack_if.src
    output bit done_push,
    output bit [1:0] done_data,
    input bit done_ack,

    input clk,
    input rst_n
);
    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(pay1St)) outA();

    assign `A2C_HDL_BOUNDARY_DLY outA_push = outA.push;
    assign `A2C_HDL_BOUNDARY_DLY outA_data = outA.data;
    assign `A2C_HDL_BOUNDARY_DLY outA.ack = outA_ack;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(pay37St)) outB();

    assign `A2C_HDL_BOUNDARY_DLY outB_push = outB.push;
    assign `A2C_HDL_BOUNDARY_DLY outB_data = outB.data;
    assign `A2C_HDL_BOUNDARY_DLY outB.ack = outB_ack;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(pay130St)) outC();

    assign `A2C_HDL_BOUNDARY_DLY outC_push = outC.push;
    assign `A2C_HDL_BOUNDARY_DLY outC_data = outC.data;
    assign `A2C_HDL_BOUNDARY_DLY outC.ack = outC_ack;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    pushAckSnd dut (
        .outA(outA), // a2c_push_ack_if.src
        .outB(outB), // a2c_push_ack_if.src
        .outC(outC), // a2c_push_ack_if.src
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
    push_ack_xcheck outA_xcheck (.clk(clk), .rst_n(rst_n), .intf(outA));
    push_ack_xcheck outB_xcheck (.clk(clk), .rst_n(rst_n), .intf(outB));
    push_ack_xcheck outC_xcheck (.clk(clk), .rst_n(rst_n), .intf(outC));
    push_ack_xcheck done_xcheck (.clk(clk), .rst_n(rst_n), .intf(done));
    `endif

endmodule : pushAckSnd_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _PUSHACKSND_HDL_SV_WRAPPER_SV_GUARD_
