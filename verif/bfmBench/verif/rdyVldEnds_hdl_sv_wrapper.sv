`ifndef _RDYVLDENDS_HDL_SV_WRAPPER_SV_GUARD_
`define _RDYVLDENDS_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=rdyVldEnds
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module rdyVldEnds_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
(
    // rdy_vld_if.src
    output bit outA_vld,
    output bit outA_data,
    input bit outA_rdy,

    // rdy_vld_if.src
    output bit outB_vld,
    output bit [36:0] outB_data,
    input bit outB_rdy,

    // rdy_vld_if.src
    output bit outC_vld,
    output bit [129:0] outC_data,
    input bit outC_rdy,

    // rdy_vld_if.src
    output bit outN_vld,
    output bit [36:0] outN_data,
    input bit outN_rdy,

    // rdy_vld_if.dst
    input bit inA_vld,
    input bit inA_data,
    output bit inA_rdy,

    // rdy_vld_if.dst
    input bit inB_vld,
    input bit [36:0] inB_data,
    output bit inB_rdy,

    // rdy_vld_if.dst
    input bit inC_vld,
    input bit [129:0] inC_data,
    output bit inC_rdy,

    // rdy_vld_if.dst
    input bit inN_vld,
    input bit [36:0] inN_data,
    output bit inN_rdy,

    // push_ack_if.src
    output bit sndDone_push,
    output bit [32:0] sndDone_data,
    input bit sndDone_ack,

    // push_ack_if.src
    output bit rcvDone_push,
    output bit [32:0] rcvDone_data,
    input bit rcvDone_ack,

    input clk,
    input rst_n
);
    // rdy_vld_if.src
    rdy_vld_if #(.data_t(pay1St)) outA();

    assign `A2C_HDL_BOUNDARY_DLY outA_vld = outA.vld;
    assign `A2C_HDL_BOUNDARY_DLY outA_data = outA.data;
    assign `A2C_HDL_BOUNDARY_DLY outA.rdy = outA_rdy;

    // rdy_vld_if.src
    rdy_vld_if #(.data_t(pay37St)) outB();

    assign `A2C_HDL_BOUNDARY_DLY outB_vld = outB.vld;
    assign `A2C_HDL_BOUNDARY_DLY outB_data = outB.data;
    assign `A2C_HDL_BOUNDARY_DLY outB.rdy = outB_rdy;

    // rdy_vld_if.src
    rdy_vld_if #(.data_t(pay130St)) outC();

    assign `A2C_HDL_BOUNDARY_DLY outC_vld = outC.vld;
    assign `A2C_HDL_BOUNDARY_DLY outC_data = outC.data;
    assign `A2C_HDL_BOUNDARY_DLY outC.rdy = outC_rdy;

    // rdy_vld_if.src
    rdy_vld_if #(.data_t(pay37St)) outN();

    assign `A2C_HDL_BOUNDARY_DLY outN_vld = outN.vld;
    assign `A2C_HDL_BOUNDARY_DLY outN_data = outN.data;
    assign `A2C_HDL_BOUNDARY_DLY outN.rdy = outN_rdy;

    // rdy_vld_if.dst
    rdy_vld_if #(.data_t(pay1St)) inA();

    assign `A2C_HDL_BOUNDARY_DLY inA.vld = inA_vld;
    assign `A2C_HDL_BOUNDARY_DLY inA.data = inA_data;
    assign `A2C_HDL_BOUNDARY_DLY inA_rdy = inA.rdy;

    // rdy_vld_if.dst
    rdy_vld_if #(.data_t(pay37St)) inB();

    assign `A2C_HDL_BOUNDARY_DLY inB.vld = inB_vld;
    assign `A2C_HDL_BOUNDARY_DLY inB.data = inB_data;
    assign `A2C_HDL_BOUNDARY_DLY inB_rdy = inB.rdy;

    // rdy_vld_if.dst
    rdy_vld_if #(.data_t(pay130St)) inC();

    assign `A2C_HDL_BOUNDARY_DLY inC.vld = inC_vld;
    assign `A2C_HDL_BOUNDARY_DLY inC.data = inC_data;
    assign `A2C_HDL_BOUNDARY_DLY inC_rdy = inC.rdy;

    // rdy_vld_if.dst
    rdy_vld_if #(.data_t(pay37St)) inN();

    assign `A2C_HDL_BOUNDARY_DLY inN.vld = inN_vld;
    assign `A2C_HDL_BOUNDARY_DLY inN.data = inN_data;
    assign `A2C_HDL_BOUNDARY_DLY inN_rdy = inN.rdy;

    // push_ack_if.src
    push_ack_if #(.data_t(doneSt)) sndDone();

    assign `A2C_HDL_BOUNDARY_DLY sndDone_push = sndDone.push;
    assign `A2C_HDL_BOUNDARY_DLY sndDone_data = sndDone.data;
    assign `A2C_HDL_BOUNDARY_DLY sndDone.ack = sndDone_ack;

    // push_ack_if.src
    push_ack_if #(.data_t(doneSt)) rcvDone();

    assign `A2C_HDL_BOUNDARY_DLY rcvDone_push = rcvDone.push;
    assign `A2C_HDL_BOUNDARY_DLY rcvDone_data = rcvDone.data;
    assign `A2C_HDL_BOUNDARY_DLY rcvDone.ack = rcvDone_ack;

    rdyVldEnds dut (
        .outA(outA), // rdy_vld_if.src
        .outB(outB), // rdy_vld_if.src
        .outC(outC), // rdy_vld_if.src
        .outN(outN), // rdy_vld_if.src
        .inA(inA), // rdy_vld_if.dst
        .inB(inB), // rdy_vld_if.dst
        .inC(inC), // rdy_vld_if.dst
        .inN(inN), // rdy_vld_if.dst
        .sndDone(sndDone), // push_ack_if.src
        .rcvDone(rcvDone), // push_ack_if.src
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
    rdy_vld_xcheck inA_xcheck (.clk(clk), .rst_n(rst_n), .intf(inA));
    rdy_vld_xcheck inB_xcheck (.clk(clk), .rst_n(rst_n), .intf(inB));
    rdy_vld_xcheck inC_xcheck (.clk(clk), .rst_n(rst_n), .intf(inC));
    rdy_vld_xcheck inN_xcheck (.clk(clk), .rst_n(rst_n), .intf(inN));
    push_ack_xcheck sndDone_xcheck (.clk(clk), .rst_n(rst_n), .intf(sndDone));
    push_ack_xcheck rcvDone_xcheck (.clk(clk), .rst_n(rst_n), .intf(rcvDone));
    `endif

endmodule : rdyVldEnds_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _RDYVLDENDS_HDL_SV_WRAPPER_SV_GUARD_
