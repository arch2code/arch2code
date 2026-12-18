`ifndef _RDYVLDENDS_HDL_SV_WRAPPER_SV_GUARD_
`define _RDYVLDENDS_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=rdyVldEnds
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module rdyVldEnds_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
(
    // a2c_rdy_vld_if.src
    output bit outA_vld,
    output bit outA_data,
    input bit outA_rdy,

    // a2c_rdy_vld_if.src
    output bit outB_vld,
    output bit [36:0] outB_data,
    input bit outB_rdy,

    // a2c_rdy_vld_if.src
    output bit outC_vld,
    output bit [129:0] outC_data,
    input bit outC_rdy,

    // a2c_rdy_vld_if.src
    output bit outN_vld,
    output bit [36:0] outN_data,
    input bit outN_rdy,

    // a2c_rdy_vld_if.src
    output bit outM1_vld,
    output bit [63:0] outM1_data,
    input bit outM1_rdy,

    // a2c_rdy_vld_if.src
    output bit outM2_vld,
    output bit [63:0] outM2_data,
    input bit outM2_rdy,

    // a2c_rdy_vld_if.src
    output bit outM4_vld,
    output bit [63:0] outM4_data,
    input bit outM4_rdy,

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
    // a2c_rdy_vld_if.src
    a2c_rdy_vld_if #(.data_t(pay1St)) outA();

    assign `A2C_HDL_BOUNDARY_DLY outA_vld = outA.vld;
    assign `A2C_HDL_BOUNDARY_DLY outA_data = outA.data;
    assign `A2C_HDL_BOUNDARY_DLY outA.rdy = outA_rdy;

    // a2c_rdy_vld_if.src
    a2c_rdy_vld_if #(.data_t(pay37St)) outB();

    assign `A2C_HDL_BOUNDARY_DLY outB_vld = outB.vld;
    assign `A2C_HDL_BOUNDARY_DLY outB_data = outB.data;
    assign `A2C_HDL_BOUNDARY_DLY outB.rdy = outB_rdy;

    // a2c_rdy_vld_if.src
    a2c_rdy_vld_if #(.data_t(pay130St)) outC();

    assign `A2C_HDL_BOUNDARY_DLY outC_vld = outC.vld;
    assign `A2C_HDL_BOUNDARY_DLY outC_data = outC.data;
    assign `A2C_HDL_BOUNDARY_DLY outC.rdy = outC_rdy;

    // a2c_rdy_vld_if.src
    a2c_rdy_vld_if #(.data_t(pay37St)) outN();

    assign `A2C_HDL_BOUNDARY_DLY outN_vld = outN.vld;
    assign `A2C_HDL_BOUNDARY_DLY outN_data = outN.data;
    assign `A2C_HDL_BOUNDARY_DLY outN.rdy = outN_rdy;

    // a2c_rdy_vld_if.src
    a2c_rdy_vld_if #(.data_t(pay64St)) outM1();

    assign `A2C_HDL_BOUNDARY_DLY outM1_vld = outM1.vld;
    assign `A2C_HDL_BOUNDARY_DLY outM1_data = outM1.data;
    assign `A2C_HDL_BOUNDARY_DLY outM1.rdy = outM1_rdy;

    // a2c_rdy_vld_if.src
    a2c_rdy_vld_if #(.data_t(pay64St)) outM2();

    assign `A2C_HDL_BOUNDARY_DLY outM2_vld = outM2.vld;
    assign `A2C_HDL_BOUNDARY_DLY outM2_data = outM2.data;
    assign `A2C_HDL_BOUNDARY_DLY outM2.rdy = outM2_rdy;

    // a2c_rdy_vld_if.src
    a2c_rdy_vld_if #(.data_t(pay64St)) outM4();

    assign `A2C_HDL_BOUNDARY_DLY outM4_vld = outM4.vld;
    assign `A2C_HDL_BOUNDARY_DLY outM4_data = outM4.data;
    assign `A2C_HDL_BOUNDARY_DLY outM4.rdy = outM4_rdy;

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
    a2c_push_ack_if #(.data_t(doneSt)) sndDone();

    assign `A2C_HDL_BOUNDARY_DLY sndDone_push = sndDone.push;
    assign `A2C_HDL_BOUNDARY_DLY sndDone_data = sndDone.data;
    assign `A2C_HDL_BOUNDARY_DLY sndDone.ack = sndDone_ack;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) rcvDone();

    assign `A2C_HDL_BOUNDARY_DLY rcvDone_push = rcvDone.push;
    assign `A2C_HDL_BOUNDARY_DLY rcvDone_data = rcvDone.data;
    assign `A2C_HDL_BOUNDARY_DLY rcvDone.ack = rcvDone_ack;

    rdyVldEnds dut (
        .outA(outA), // a2c_rdy_vld_if.src
        .outB(outB), // a2c_rdy_vld_if.src
        .outC(outC), // a2c_rdy_vld_if.src
        .outN(outN), // a2c_rdy_vld_if.src
        .outM1(outM1), // a2c_rdy_vld_if.src
        .outM2(outM2), // a2c_rdy_vld_if.src
        .outM4(outM4), // a2c_rdy_vld_if.src
        .inA(inA), // a2c_rdy_vld_if.dst
        .inB(inB), // a2c_rdy_vld_if.dst
        .inC(inC), // a2c_rdy_vld_if.dst
        .inN(inN), // a2c_rdy_vld_if.dst
        .inM1(inM1), // a2c_rdy_vld_if.dst
        .inM2(inM2), // a2c_rdy_vld_if.dst
        .inM4(inM4), // a2c_rdy_vld_if.dst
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
    rdy_vld_xcheck outA_xcheck (.clk(clk), .rst_n(rst_n), .intf(outA));
    rdy_vld_xcheck outB_xcheck (.clk(clk), .rst_n(rst_n), .intf(outB));
    rdy_vld_xcheck outC_xcheck (.clk(clk), .rst_n(rst_n), .intf(outC));
    rdy_vld_xcheck outN_xcheck (.clk(clk), .rst_n(rst_n), .intf(outN));
    rdy_vld_xcheck outM1_xcheck (.clk(clk), .rst_n(rst_n), .intf(outM1));
    rdy_vld_xcheck outM2_xcheck (.clk(clk), .rst_n(rst_n), .intf(outM2));
    rdy_vld_xcheck outM4_xcheck (.clk(clk), .rst_n(rst_n), .intf(outM4));
    rdy_vld_xcheck inA_xcheck (.clk(clk), .rst_n(rst_n), .intf(inA));
    rdy_vld_xcheck inB_xcheck (.clk(clk), .rst_n(rst_n), .intf(inB));
    rdy_vld_xcheck inC_xcheck (.clk(clk), .rst_n(rst_n), .intf(inC));
    rdy_vld_xcheck inN_xcheck (.clk(clk), .rst_n(rst_n), .intf(inN));
    rdy_vld_xcheck inM1_xcheck (.clk(clk), .rst_n(rst_n), .intf(inM1));
    rdy_vld_xcheck inM2_xcheck (.clk(clk), .rst_n(rst_n), .intf(inM2));
    rdy_vld_xcheck inM4_xcheck (.clk(clk), .rst_n(rst_n), .intf(inM4));
    push_ack_xcheck sndDone_xcheck (.clk(clk), .rst_n(rst_n), .intf(sndDone));
    push_ack_xcheck rcvDone_xcheck (.clk(clk), .rst_n(rst_n), .intf(rcvDone));
    `endif

endmodule : rdyVldEnds_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _RDYVLDENDS_HDL_SV_WRAPPER_SV_GUARD_
