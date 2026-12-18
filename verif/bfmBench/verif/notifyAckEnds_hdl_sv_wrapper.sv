`ifndef _NOTIFYACKENDS_HDL_SV_WRAPPER_SV_GUARD_
`define _NOTIFYACKENDS_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=notifyAckEnds
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module notifyAckEnds_hdl_sv_wrapper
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

    // a2c_notify_ack_if.dst
    input bit inA_notify,
    output bit inA_ack,

    // a2c_notify_ack_if.dst
    input bit inB_notify,
    output bit inB_ack,

    // a2c_notify_ack_if.dst
    input bit inC_notify,
    output bit inC_ack,

    // a2c_push_ack_if.src
    output bit sndDone_push,
    output bit [1:0] sndDone_data,
    input bit sndDone_ack,

    // a2c_push_ack_if.src
    output bit rcvDone_push,
    output bit [1:0] rcvDone_data,
    input bit rcvDone_ack,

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

    // a2c_notify_ack_if.dst
    a2c_notify_ack_if #() inA();

    assign `A2C_HDL_BOUNDARY_DLY inA.notify = inA_notify;
    assign `A2C_HDL_BOUNDARY_DLY inA_ack = inA.ack;

    // a2c_notify_ack_if.dst
    a2c_notify_ack_if #() inB();

    assign `A2C_HDL_BOUNDARY_DLY inB.notify = inB_notify;
    assign `A2C_HDL_BOUNDARY_DLY inB_ack = inB.ack;

    // a2c_notify_ack_if.dst
    a2c_notify_ack_if #() inC();

    assign `A2C_HDL_BOUNDARY_DLY inC.notify = inC_notify;
    assign `A2C_HDL_BOUNDARY_DLY inC_ack = inC.ack;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) sndDone();

    assign `A2C_HDL_BOUNDARY_DLY sndDone_push = sndDone.push;
    assign `A2C_HDL_BOUNDARY_DLY sndDone_data = sndDone.data;
    assign `A2C_HDL_BOUNDARY_DLY sndDone.ack = sndDone_ack;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) rcvDone();

    assign `A2C_HDL_BOUNDARY_DLY rcvDone_push = rcvDone.push;
    assign `A2C_HDL_BOUNDARY_DLY rcvDone_data = rcvDone.data;
    assign `A2C_HDL_BOUNDARY_DLY rcvDone.ack = rcvDone_ack;

    notifyAckEnds dut (
        .outA(outA), // a2c_notify_ack_if.src
        .outB(outB), // a2c_notify_ack_if.src
        .outC(outC), // a2c_notify_ack_if.src
        .inA(inA), // a2c_notify_ack_if.dst
        .inB(inB), // a2c_notify_ack_if.dst
        .inC(inC), // a2c_notify_ack_if.dst
        .sndDone(sndDone), // a2c_push_ack_if.src
        .rcvDone(rcvDone), // a2c_push_ack_if.src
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
    notify_ack_xcheck inA_xcheck (.clk(clk), .rst_n(rst_n), .intf(inA));
    notify_ack_xcheck inB_xcheck (.clk(clk), .rst_n(rst_n), .intf(inB));
    notify_ack_xcheck inC_xcheck (.clk(clk), .rst_n(rst_n), .intf(inC));
    push_ack_xcheck sndDone_xcheck (.clk(clk), .rst_n(rst_n), .intf(sndDone));
    push_ack_xcheck rcvDone_xcheck (.clk(clk), .rst_n(rst_n), .intf(rcvDone));
    `endif

endmodule : notifyAckEnds_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _NOTIFYACKENDS_HDL_SV_WRAPPER_SV_GUARD_
