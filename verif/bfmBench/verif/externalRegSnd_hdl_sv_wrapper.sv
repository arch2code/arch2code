`ifndef _EXTERNALREGSND_HDL_SV_WRAPPER_SV_GUARD_
`define _EXTERNALREGSND_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=externalRegSnd
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module externalRegSnd_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
(
    // a2c_external_reg_if.src
    output bit [36:0] outA_wdata,
    input bit [36:0] outA_rdata,
    output bit [1:0] outA_write,

    // a2c_external_reg_if.src
    output bit [129:0] outB_wdata,
    input bit [129:0] outB_rdata,
    output bit [1:0] outB_write,

    // a2c_push_ack_if.src
    output bit done_push,
    output bit [1:0] done_data,
    input bit done_ack,

    input clk,
    input rst_n
);
    // a2c_external_reg_if.src
    a2c_external_reg_if #(.data_t(pay37St)) outA();

    assign `A2C_HDL_BOUNDARY_DLY outA_wdata = outA.wdata;
    assign `A2C_HDL_BOUNDARY_DLY outA.rdata = outA_rdata;
    assign `A2C_HDL_BOUNDARY_DLY outA_write = outA.write;

    // a2c_external_reg_if.src
    a2c_external_reg_if #(.data_t(pay130St)) outB();

    assign `A2C_HDL_BOUNDARY_DLY outB_wdata = outB.wdata;
    assign `A2C_HDL_BOUNDARY_DLY outB.rdata = outB_rdata;
    assign `A2C_HDL_BOUNDARY_DLY outB_write = outB.write;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    externalRegSnd dut (
        .outA(outA), // a2c_external_reg_if.src
        .outB(outB), // a2c_external_reg_if.src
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
    external_reg_xcheck outA_xcheck (.clk(clk), .rst_n(rst_n), .intf(outA));
    external_reg_xcheck outB_xcheck (.clk(clk), .rst_n(rst_n), .intf(outB));
    push_ack_xcheck done_xcheck (.clk(clk), .rst_n(rst_n), .intf(done));
    `endif

endmodule : externalRegSnd_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _EXTERNALREGSND_HDL_SV_WRAPPER_SV_GUARD_
