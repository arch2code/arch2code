`ifndef _XPRTPRIMEDECODE_HDL_SV_WRAPPER_SV_GUARD_
`define _XPRTPRIMEDECODE_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=xpRtPrimeDecode
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module xpRtPrimeDecode_hdl_sv_wrapper
    // Generated Import package statement(s)
    import shared_types_package::*;
(
    // a2c_apb_if.src
    output bit [31:0] apbReg_uWrap_paddr,
    output bit apbReg_uWrap_psel,
    output bit apbReg_uWrap_penable,
    output bit apbReg_uWrap_pwrite,
    output bit [31:0] apbReg_uWrap_pwdata,
    input bit apbReg_uWrap_pready,
    input bit [31:0] apbReg_uWrap_prdata,
    input bit apbReg_uWrap_pslverr,

    // a2c_apb_if.dst
    input bit [31:0] cpu_main_paddr,
    input bit cpu_main_psel,
    input bit cpu_main_penable,
    input bit cpu_main_pwrite,
    input bit [31:0] cpu_main_pwdata,
    output bit cpu_main_pready,
    output bit [31:0] cpu_main_prdata,
    output bit cpu_main_pslverr,

    input clk,
    input rst_n
);
    // a2c_apb_if.src
    a2c_apb_if #(.addr_t(apbAddrSt), .data_t(apbDataSt)) apbReg_uWrap();

    assign `A2C_HDL_BOUNDARY_DLY apbReg_uWrap_paddr = apbReg_uWrap.paddr;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_uWrap_psel = apbReg_uWrap.psel;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_uWrap_penable = apbReg_uWrap.penable;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_uWrap_pwrite = apbReg_uWrap.pwrite;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_uWrap_pwdata = apbReg_uWrap.pwdata;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_uWrap.pready = apbReg_uWrap_pready;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_uWrap.prdata = apbReg_uWrap_prdata;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_uWrap.pslverr = apbReg_uWrap_pslverr;

    // a2c_apb_if.dst
    a2c_apb_if #(.addr_t(apbAddrSt), .data_t(apbDataSt)) cpu_main();

    assign `A2C_HDL_BOUNDARY_DLY cpu_main.paddr = cpu_main_paddr;
    assign `A2C_HDL_BOUNDARY_DLY cpu_main.psel = cpu_main_psel;
    assign `A2C_HDL_BOUNDARY_DLY cpu_main.penable = cpu_main_penable;
    assign `A2C_HDL_BOUNDARY_DLY cpu_main.pwrite = cpu_main_pwrite;
    assign `A2C_HDL_BOUNDARY_DLY cpu_main.pwdata = cpu_main_pwdata;
    assign `A2C_HDL_BOUNDARY_DLY cpu_main_pready = cpu_main.pready;
    assign `A2C_HDL_BOUNDARY_DLY cpu_main_prdata = cpu_main.prdata;
    assign `A2C_HDL_BOUNDARY_DLY cpu_main_pslverr = cpu_main.pslverr;

    xpRtPrimeDecode dut (
        .apbReg_uWrap(apbReg_uWrap), // a2c_apb_if.src
        .cpu_main(cpu_main), // a2c_apb_if.dst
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
    apb_xcheck apbReg_uWrap_xcheck (.clk(clk), .rst_n(rst_n), .intf(apbReg_uWrap));
    apb_xcheck cpu_main_xcheck (.clk(clk), .rst_n(rst_n), .intf(cpu_main));
    `endif

endmodule : xpRtPrimeDecode_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _XPRTPRIMEDECODE_HDL_SV_WRAPPER_SV_GUARD_
