`ifndef _APBSND_HDL_SV_WRAPPER_SV_GUARD_
`define _APBSND_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=apbSnd
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module apbSnd_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
    import apb_package::*;
(
    // a2c_apb_if.src
    output bit [7:0] outA_paddr,
    output bit outA_psel,
    output bit outA_penable,
    output bit outA_pwrite,
    output bit [31:0] outA_pwdata,
    input bit outA_pready,
    input bit [31:0] outA_prdata,
    input bit outA_pslverr,

    // a2c_apb_if.src
    output bit [11:0] outB_paddr,
    output bit outB_psel,
    output bit outB_penable,
    output bit outB_pwrite,
    output bit [36:0] outB_pwdata,
    input bit outB_pready,
    input bit [36:0] outB_prdata,
    input bit outB_pslverr,

    // a2c_push_ack_if.src
    output bit done_push,
    output bit [1:0] done_data,
    input bit done_ack,

    input clk,
    input rst_n
);
    // a2c_apb_if.src
    a2c_apb_if #(.addr_t(apbAddr8St), .data_t(apbData32St)) outA();

    assign `A2C_HDL_BOUNDARY_DLY outA_paddr = outA.paddr;
    assign `A2C_HDL_BOUNDARY_DLY outA_psel = outA.psel;
    assign `A2C_HDL_BOUNDARY_DLY outA_penable = outA.penable;
    assign `A2C_HDL_BOUNDARY_DLY outA_pwrite = outA.pwrite;
    assign `A2C_HDL_BOUNDARY_DLY outA_pwdata = outA.pwdata;
    assign `A2C_HDL_BOUNDARY_DLY outA.pready = outA_pready;
    assign `A2C_HDL_BOUNDARY_DLY outA.prdata = outA_prdata;
    assign `A2C_HDL_BOUNDARY_DLY outA.pslverr = outA_pslverr;

    // a2c_apb_if.src
    a2c_apb_if #(.addr_t(apbAddr12St), .data_t(apbData37St)) outB();

    assign `A2C_HDL_BOUNDARY_DLY outB_paddr = outB.paddr;
    assign `A2C_HDL_BOUNDARY_DLY outB_psel = outB.psel;
    assign `A2C_HDL_BOUNDARY_DLY outB_penable = outB.penable;
    assign `A2C_HDL_BOUNDARY_DLY outB_pwrite = outB.pwrite;
    assign `A2C_HDL_BOUNDARY_DLY outB_pwdata = outB.pwdata;
    assign `A2C_HDL_BOUNDARY_DLY outB.pready = outB_pready;
    assign `A2C_HDL_BOUNDARY_DLY outB.prdata = outB_prdata;
    assign `A2C_HDL_BOUNDARY_DLY outB.pslverr = outB_pslverr;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    apbSnd dut (
        .outA(outA), // a2c_apb_if.src
        .outB(outB), // a2c_apb_if.src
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
    apb_xcheck outA_xcheck (.clk(clk), .rst_n(rst_n), .intf(outA));
    apb_xcheck outB_xcheck (.clk(clk), .rst_n(rst_n), .intf(outB));
    push_ack_xcheck done_xcheck (.clk(clk), .rst_n(rst_n), .intf(done));
    `endif

endmodule : apbSnd_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _APBSND_HDL_SV_WRAPPER_SV_GUARD_
