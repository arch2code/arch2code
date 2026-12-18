`ifndef _NOTIFYACKSND_HDL_SV_WRAPPER_SV_GUARD_
`define _NOTIFYACKSND_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=notifyAckSnd
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module notifyAckSnd_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
(
    // a2c_notify_ack_if.src
    output bit outA_notify,
    input bit outA_ack,

    // a2c_notify_ack_if.src
    output bit outB_notify,
    input bit outB_ack,

    // a2c_notify_ack_if.src
    output bit outC_notify,
    input bit outC_ack,

    // a2c_push_ack_if.src
    output bit done_push,
    output bit [1:0] done_data,
    input bit done_ack,

    input clk,
    input rst_n
);
    // a2c_notify_ack_if.src
    a2c_notify_ack_if #() outA();

    assign `A2C_HDL_BOUNDARY_DLY outA_notify = outA.notify;
    assign `A2C_HDL_BOUNDARY_DLY outA.ack = outA_ack;

    // a2c_notify_ack_if.src
    a2c_notify_ack_if #() outB();

    assign `A2C_HDL_BOUNDARY_DLY outB_notify = outB.notify;
    assign `A2C_HDL_BOUNDARY_DLY outB.ack = outB_ack;

    // a2c_notify_ack_if.src
    a2c_notify_ack_if #() outC();

    assign `A2C_HDL_BOUNDARY_DLY outC_notify = outC.notify;
    assign `A2C_HDL_BOUNDARY_DLY outC.ack = outC_ack;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    notifyAckSnd dut (
        .outA(outA), // a2c_notify_ack_if.src
        .outB(outB), // a2c_notify_ack_if.src
        .outC(outC), // a2c_notify_ack_if.src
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
    notify_ack_xcheck outA_xcheck (.clk(clk), .rst_n(rst_n), .intf(outA));
    notify_ack_xcheck outB_xcheck (.clk(clk), .rst_n(rst_n), .intf(outB));
    notify_ack_xcheck outC_xcheck (.clk(clk), .rst_n(rst_n), .intf(outC));
    push_ack_xcheck done_xcheck (.clk(clk), .rst_n(rst_n), .intf(done));
    `endif

endmodule : notifyAckSnd_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _NOTIFYACKSND_HDL_SV_WRAPPER_SV_GUARD_
