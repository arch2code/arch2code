`ifndef _PUSHACKENDS_HDL_SV_WRAPPER_SV_GUARD_
`define _PUSHACKENDS_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=pushAckEnds
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module pushAckEnds_hdl_sv_wrapper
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

    // a2c_push_ack_if.dst
    input bit inA_push,
    input bit inA_data,
    output bit inA_ack,

    // a2c_push_ack_if.dst
    input bit inB_push,
    input bit [36:0] inB_data,
    output bit inB_ack,

    // a2c_push_ack_if.dst
    input bit inC_push,
    input bit [129:0] inC_data,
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

    // a2c_push_ack_if.dst
    a2c_push_ack_if #(.data_t(pay1St)) inA();

    assign `A2C_HDL_BOUNDARY_DLY inA.push = inA_push;
    assign `A2C_HDL_BOUNDARY_DLY inA.data = inA_data;
    assign `A2C_HDL_BOUNDARY_DLY inA_ack = inA.ack;

    // a2c_push_ack_if.dst
    a2c_push_ack_if #(.data_t(pay37St)) inB();

    assign `A2C_HDL_BOUNDARY_DLY inB.push = inB_push;
    assign `A2C_HDL_BOUNDARY_DLY inB.data = inB_data;
    assign `A2C_HDL_BOUNDARY_DLY inB_ack = inB.ack;

    // a2c_push_ack_if.dst
    a2c_push_ack_if #(.data_t(pay130St)) inC();

    assign `A2C_HDL_BOUNDARY_DLY inC.push = inC_push;
    assign `A2C_HDL_BOUNDARY_DLY inC.data = inC_data;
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

    pushAckEnds dut (
        .outA(outA), // a2c_push_ack_if.src
        .outB(outB), // a2c_push_ack_if.src
        .outC(outC), // a2c_push_ack_if.src
        .inA(inA), // a2c_push_ack_if.dst
        .inB(inB), // a2c_push_ack_if.dst
        .inC(inC), // a2c_push_ack_if.dst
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
    push_ack_xcheck outA_xcheck (.clk(clk), .rst_n(rst_n), .intf(outA));
    push_ack_xcheck outB_xcheck (.clk(clk), .rst_n(rst_n), .intf(outB));
    push_ack_xcheck outC_xcheck (.clk(clk), .rst_n(rst_n), .intf(outC));
    push_ack_xcheck inA_xcheck (.clk(clk), .rst_n(rst_n), .intf(inA));
    push_ack_xcheck inB_xcheck (.clk(clk), .rst_n(rst_n), .intf(inB));
    push_ack_xcheck inC_xcheck (.clk(clk), .rst_n(rst_n), .intf(inC));
    push_ack_xcheck sndDone_xcheck (.clk(clk), .rst_n(rst_n), .intf(sndDone));
    push_ack_xcheck rcvDone_xcheck (.clk(clk), .rst_n(rst_n), .intf(rcvDone));
    `endif

endmodule : pushAckEnds_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _PUSHACKENDS_HDL_SV_WRAPPER_SV_GUARD_
