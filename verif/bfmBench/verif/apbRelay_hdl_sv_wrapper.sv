`ifndef _APBRELAY_HDL_SV_WRAPPER_SV_GUARD_
`define _APBRELAY_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=apbRelay
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module apbRelay_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
    import apb_package::*;
(
    // a2c_apb_if.dst
    input bit [7:0] inA_paddr,
    input bit inA_psel,
    input bit inA_penable,
    input bit inA_pwrite,
    input bit [31:0] inA_pwdata,
    output bit inA_pready,
    output bit [31:0] inA_prdata,
    output bit inA_pslverr,

    // a2c_apb_if.dst
    input bit [11:0] inB_paddr,
    input bit inB_psel,
    input bit inB_penable,
    input bit inB_pwrite,
    input bit [36:0] inB_pwdata,
    output bit inB_pready,
    output bit [36:0] inB_prdata,
    output bit inB_pslverr,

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

    input clk,
    input rst_n
);
    // a2c_apb_if.dst
    a2c_apb_if #(.addr_t(apbAddr8St), .data_t(apbData32St)) inA();

    assign `A2C_HDL_BOUNDARY_DLY inA.paddr = inA_paddr;
    assign `A2C_HDL_BOUNDARY_DLY inA.psel = inA_psel;
    assign `A2C_HDL_BOUNDARY_DLY inA.penable = inA_penable;
    assign `A2C_HDL_BOUNDARY_DLY inA.pwrite = inA_pwrite;
    assign `A2C_HDL_BOUNDARY_DLY inA.pwdata = inA_pwdata;
    assign `A2C_HDL_BOUNDARY_DLY inA_pready = inA.pready;
    assign `A2C_HDL_BOUNDARY_DLY inA_prdata = inA.prdata;
    assign `A2C_HDL_BOUNDARY_DLY inA_pslverr = inA.pslverr;

    // a2c_apb_if.dst
    a2c_apb_if #(.addr_t(apbAddr12St), .data_t(apbData37St)) inB();

    assign `A2C_HDL_BOUNDARY_DLY inB.paddr = inB_paddr;
    assign `A2C_HDL_BOUNDARY_DLY inB.psel = inB_psel;
    assign `A2C_HDL_BOUNDARY_DLY inB.penable = inB_penable;
    assign `A2C_HDL_BOUNDARY_DLY inB.pwrite = inB_pwrite;
    assign `A2C_HDL_BOUNDARY_DLY inB.pwdata = inB_pwdata;
    assign `A2C_HDL_BOUNDARY_DLY inB_pready = inB.pready;
    assign `A2C_HDL_BOUNDARY_DLY inB_prdata = inB.prdata;
    assign `A2C_HDL_BOUNDARY_DLY inB_pslverr = inB.pslverr;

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

    apbRelay dut (
        .inA(inA), // a2c_apb_if.dst
        .inB(inB), // a2c_apb_if.dst
        .outA(outA), // a2c_apb_if.src
        .outB(outB), // a2c_apb_if.src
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
    apb_xcheck inA_xcheck (.clk(clk), .rst_n(rst_n), .intf(inA));
    apb_xcheck inB_xcheck (.clk(clk), .rst_n(rst_n), .intf(inB));
    apb_xcheck outA_xcheck (.clk(clk), .rst_n(rst_n), .intf(outA));
    apb_xcheck outB_xcheck (.clk(clk), .rst_n(rst_n), .intf(outB));
    `endif

endmodule : apbRelay_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _APBRELAY_HDL_SV_WRAPPER_SV_GUARD_
