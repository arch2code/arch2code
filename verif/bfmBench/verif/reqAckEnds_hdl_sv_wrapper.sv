`ifndef _REQACKENDS_HDL_SV_WRAPPER_SV_GUARD_
`define _REQACKENDS_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=reqAckEnds
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module reqAckEnds_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
(
    // req_ack_if.src
    output bit outA_req,
    output bit outA_data,
    input bit outA_ack,
    input bit outA_rdata,

    // req_ack_if.src
    output bit outB_req,
    output bit [36:0] outB_data,
    input bit outB_ack,
    input bit [36:0] outB_rdata,

    // req_ack_if.src
    output bit outC_req,
    output bit [129:0] outC_data,
    input bit outC_ack,
    input bit [129:0] outC_rdata,

    // req_ack_if.dst
    input bit inA_req,
    input bit inA_data,
    output bit inA_ack,
    output bit inA_rdata,

    // req_ack_if.dst
    input bit inB_req,
    input bit [36:0] inB_data,
    output bit inB_ack,
    output bit [36:0] inB_rdata,

    // req_ack_if.dst
    input bit inC_req,
    input bit [129:0] inC_data,
    output bit inC_ack,
    output bit [129:0] inC_rdata,

    // push_ack_if.src
    output bit sndDone_push,
    output bit [1:0] sndDone_data,
    input bit sndDone_ack,

    // push_ack_if.src
    output bit rcvDone_push,
    output bit [1:0] rcvDone_data,
    input bit rcvDone_ack,

    input clk,
    input rst_n
);
    // req_ack_if.src
    req_ack_if #(.data_t(pay1St), .rdata_t(pay1St)) outA();

    assign `A2C_HDL_BOUNDARY_DLY outA_req = outA.req;
    assign `A2C_HDL_BOUNDARY_DLY outA_data = outA.data;
    assign `A2C_HDL_BOUNDARY_DLY outA.ack = outA_ack;
    assign `A2C_HDL_BOUNDARY_DLY outA.rdata = outA_rdata;

    // req_ack_if.src
    req_ack_if #(.data_t(pay37St), .rdata_t(pay37St)) outB();

    assign `A2C_HDL_BOUNDARY_DLY outB_req = outB.req;
    assign `A2C_HDL_BOUNDARY_DLY outB_data = outB.data;
    assign `A2C_HDL_BOUNDARY_DLY outB.ack = outB_ack;
    assign `A2C_HDL_BOUNDARY_DLY outB.rdata = outB_rdata;

    // req_ack_if.src
    req_ack_if #(.data_t(pay130St), .rdata_t(pay130St)) outC();

    assign `A2C_HDL_BOUNDARY_DLY outC_req = outC.req;
    assign `A2C_HDL_BOUNDARY_DLY outC_data = outC.data;
    assign `A2C_HDL_BOUNDARY_DLY outC.ack = outC_ack;
    assign `A2C_HDL_BOUNDARY_DLY outC.rdata = outC_rdata;

    // req_ack_if.dst
    req_ack_if #(.data_t(pay1St), .rdata_t(pay1St)) inA();

    assign `A2C_HDL_BOUNDARY_DLY inA.req = inA_req;
    assign `A2C_HDL_BOUNDARY_DLY inA.data = inA_data;
    assign `A2C_HDL_BOUNDARY_DLY inA_ack = inA.ack;
    assign `A2C_HDL_BOUNDARY_DLY inA_rdata = inA.rdata;

    // req_ack_if.dst
    req_ack_if #(.data_t(pay37St), .rdata_t(pay37St)) inB();

    assign `A2C_HDL_BOUNDARY_DLY inB.req = inB_req;
    assign `A2C_HDL_BOUNDARY_DLY inB.data = inB_data;
    assign `A2C_HDL_BOUNDARY_DLY inB_ack = inB.ack;
    assign `A2C_HDL_BOUNDARY_DLY inB_rdata = inB.rdata;

    // req_ack_if.dst
    req_ack_if #(.data_t(pay130St), .rdata_t(pay130St)) inC();

    assign `A2C_HDL_BOUNDARY_DLY inC.req = inC_req;
    assign `A2C_HDL_BOUNDARY_DLY inC.data = inC_data;
    assign `A2C_HDL_BOUNDARY_DLY inC_ack = inC.ack;
    assign `A2C_HDL_BOUNDARY_DLY inC_rdata = inC.rdata;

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

    reqAckEnds dut (
        .outA(outA), // req_ack_if.src
        .outB(outB), // req_ack_if.src
        .outC(outC), // req_ack_if.src
        .inA(inA), // req_ack_if.dst
        .inB(inB), // req_ack_if.dst
        .inC(inC), // req_ack_if.dst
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
    `ifndef SYNTHESIS
    req_ack_xcheck outA_xcheck (.clk(clk), .rst_n(rst_n), .intf(outA));
    req_ack_xcheck outB_xcheck (.clk(clk), .rst_n(rst_n), .intf(outB));
    req_ack_xcheck outC_xcheck (.clk(clk), .rst_n(rst_n), .intf(outC));
    req_ack_xcheck inA_xcheck (.clk(clk), .rst_n(rst_n), .intf(inA));
    req_ack_xcheck inB_xcheck (.clk(clk), .rst_n(rst_n), .intf(inB));
    req_ack_xcheck inC_xcheck (.clk(clk), .rst_n(rst_n), .intf(inC));
    push_ack_xcheck sndDone_xcheck (.clk(clk), .rst_n(rst_n), .intf(sndDone));
    push_ack_xcheck rcvDone_xcheck (.clk(clk), .rst_n(rst_n), .intf(rcvDone));
    `endif
    `endif

endmodule : reqAckEnds_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _REQACKENDS_HDL_SV_WRAPPER_SV_GUARD_
