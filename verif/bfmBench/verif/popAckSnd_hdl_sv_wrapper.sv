`ifndef _POPACKSND_HDL_SV_WRAPPER_SV_GUARD_
`define _POPACKSND_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=popAckSnd
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module popAckSnd_hdl_sv_wrapper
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

    // a2c_push_ack_if.src
    output bit done_push,
    output bit [1:0] done_data,
    input bit done_ack,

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

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    popAckSnd dut (
        .outA(outA), // a2c_pop_ack_if.src
        .outB(outB), // a2c_pop_ack_if.src
        .outC(outC), // a2c_pop_ack_if.src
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
    pop_ack_xcheck outA_xcheck (.clk(clk), .rst_n(rst_n), .intf(outA));
    pop_ack_xcheck outB_xcheck (.clk(clk), .rst_n(rst_n), .intf(outB));
    pop_ack_xcheck outC_xcheck (.clk(clk), .rst_n(rst_n), .intf(outC));
    push_ack_xcheck done_xcheck (.clk(clk), .rst_n(rst_n), .intf(done));
    `endif

endmodule : popAckSnd_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _POPACKSND_HDL_SV_WRAPPER_SV_GUARD_
