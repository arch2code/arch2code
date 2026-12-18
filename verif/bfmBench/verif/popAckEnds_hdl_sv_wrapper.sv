`ifndef _POPACKENDS_HDL_SV_WRAPPER_SV_GUARD_
`define _POPACKENDS_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=popAckEnds
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module popAckEnds_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
(
    // a2c_pop_ack_if.src
    output bit outA_pop,
    input bit outA_ack,
    input bit outA_rdata,

    // a2c_pop_ack_if.src
    output bit outB_pop,
    input bit outB_ack,
    input bit [36:0] outB_rdata,

    // a2c_pop_ack_if.src
    output bit outC_pop,
    input bit outC_ack,
    input bit [129:0] outC_rdata,

    // a2c_pop_ack_if.dst
    input bit inA_pop,
    output bit inA_ack,
    output bit inA_rdata,

    // a2c_pop_ack_if.dst
    input bit inB_pop,
    output bit inB_ack,
    output bit [36:0] inB_rdata,

    // a2c_pop_ack_if.dst
    input bit inC_pop,
    output bit inC_ack,
    output bit [129:0] inC_rdata,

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
    // a2c_pop_ack_if.src
    a2c_pop_ack_if #(.rdata_t(pay1St)) outA();

    assign `A2C_HDL_BOUNDARY_DLY outA_pop = outA.pop;
    assign `A2C_HDL_BOUNDARY_DLY outA.ack = outA_ack;
    assign `A2C_HDL_BOUNDARY_DLY outA.rdata = outA_rdata;

    // a2c_pop_ack_if.src
    a2c_pop_ack_if #(.rdata_t(pay37St)) outB();

    assign `A2C_HDL_BOUNDARY_DLY outB_pop = outB.pop;
    assign `A2C_HDL_BOUNDARY_DLY outB.ack = outB_ack;
    assign `A2C_HDL_BOUNDARY_DLY outB.rdata = outB_rdata;

    // a2c_pop_ack_if.src
    a2c_pop_ack_if #(.rdata_t(pay130St)) outC();

    assign `A2C_HDL_BOUNDARY_DLY outC_pop = outC.pop;
    assign `A2C_HDL_BOUNDARY_DLY outC.ack = outC_ack;
    assign `A2C_HDL_BOUNDARY_DLY outC.rdata = outC_rdata;

    // a2c_pop_ack_if.dst
    a2c_pop_ack_if #(.rdata_t(pay1St)) inA();

    assign `A2C_HDL_BOUNDARY_DLY inA.pop = inA_pop;
    assign `A2C_HDL_BOUNDARY_DLY inA_ack = inA.ack;
    assign `A2C_HDL_BOUNDARY_DLY inA_rdata = inA.rdata;

    // a2c_pop_ack_if.dst
    a2c_pop_ack_if #(.rdata_t(pay37St)) inB();

    assign `A2C_HDL_BOUNDARY_DLY inB.pop = inB_pop;
    assign `A2C_HDL_BOUNDARY_DLY inB_ack = inB.ack;
    assign `A2C_HDL_BOUNDARY_DLY inB_rdata = inB.rdata;

    // a2c_pop_ack_if.dst
    a2c_pop_ack_if #(.rdata_t(pay130St)) inC();

    assign `A2C_HDL_BOUNDARY_DLY inC.pop = inC_pop;
    assign `A2C_HDL_BOUNDARY_DLY inC_ack = inC.ack;
    assign `A2C_HDL_BOUNDARY_DLY inC_rdata = inC.rdata;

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

    popAckEnds dut (
        .outA(outA), // a2c_pop_ack_if.src
        .outB(outB), // a2c_pop_ack_if.src
        .outC(outC), // a2c_pop_ack_if.src
        .inA(inA), // a2c_pop_ack_if.dst
        .inB(inB), // a2c_pop_ack_if.dst
        .inC(inC), // a2c_pop_ack_if.dst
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
    pop_ack_xcheck outA_xcheck (.clk(clk), .rst_n(rst_n), .intf(outA));
    pop_ack_xcheck outB_xcheck (.clk(clk), .rst_n(rst_n), .intf(outB));
    pop_ack_xcheck outC_xcheck (.clk(clk), .rst_n(rst_n), .intf(outC));
    pop_ack_xcheck inA_xcheck (.clk(clk), .rst_n(rst_n), .intf(inA));
    pop_ack_xcheck inB_xcheck (.clk(clk), .rst_n(rst_n), .intf(inB));
    pop_ack_xcheck inC_xcheck (.clk(clk), .rst_n(rst_n), .intf(inC));
    push_ack_xcheck sndDone_xcheck (.clk(clk), .rst_n(rst_n), .intf(sndDone));
    push_ack_xcheck rcvDone_xcheck (.clk(clk), .rst_n(rst_n), .intf(rcvDone));
    `endif

endmodule : popAckEnds_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _POPACKENDS_HDL_SV_WRAPPER_SV_GUARD_
