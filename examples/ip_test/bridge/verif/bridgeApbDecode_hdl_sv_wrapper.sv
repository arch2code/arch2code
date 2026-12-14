`ifndef _BRIDGEAPBDECODE_HDL_SV_WRAPPER_SV_GUARD_
`define _BRIDGEAPBDECODE_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=bridgeApbDecode
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module bridgeApbDecode_hdl_sv_wrapper
    // Generated Import package statement(s)
    import shared_types_package::*;
(
    // a2c_apb_if.src
    output bit [31:0] apbReg_uBridgeIp0_paddr,
    output bit apbReg_uBridgeIp0_psel,
    output bit apbReg_uBridgeIp0_penable,
    output bit apbReg_uBridgeIp0_pwrite,
    output bit [31:0] apbReg_uBridgeIp0_pwdata,
    input bit apbReg_uBridgeIp0_pready,
    input bit [31:0] apbReg_uBridgeIp0_prdata,
    input bit apbReg_uBridgeIp0_pslverr,

    // a2c_apb_if.src
    output bit [31:0] apbReg_uBridgeIp1_paddr,
    output bit apbReg_uBridgeIp1_psel,
    output bit apbReg_uBridgeIp1_penable,
    output bit apbReg_uBridgeIp1_pwrite,
    output bit [31:0] apbReg_uBridgeIp1_pwdata,
    input bit apbReg_uBridgeIp1_pready,
    input bit [31:0] apbReg_uBridgeIp1_prdata,
    input bit apbReg_uBridgeIp1_pslverr,

    // a2c_apb_if.dst
    input bit [31:0] apbReg_paddr,
    input bit apbReg_psel,
    input bit apbReg_penable,
    input bit apbReg_pwrite,
    input bit [31:0] apbReg_pwdata,
    output bit apbReg_pready,
    output bit [31:0] apbReg_prdata,
    output bit apbReg_pslverr,

    input clk,
    input rst_n
);
    // a2c_apb_if.src
    a2c_apb_if #(.addr_t(apbAddrSt), .data_t(apbDataSt)) apbReg_uBridgeIp0();

    assign `A2C_HDL_BOUNDARY_DLY apbReg_uBridgeIp0_paddr = apbReg_uBridgeIp0.paddr;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_uBridgeIp0_psel = apbReg_uBridgeIp0.psel;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_uBridgeIp0_penable = apbReg_uBridgeIp0.penable;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_uBridgeIp0_pwrite = apbReg_uBridgeIp0.pwrite;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_uBridgeIp0_pwdata = apbReg_uBridgeIp0.pwdata;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_uBridgeIp0.pready = apbReg_uBridgeIp0_pready;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_uBridgeIp0.prdata = apbReg_uBridgeIp0_prdata;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_uBridgeIp0.pslverr = apbReg_uBridgeIp0_pslverr;

    // a2c_apb_if.src
    a2c_apb_if #(.addr_t(apbAddrSt), .data_t(apbDataSt)) apbReg_uBridgeIp1();

    assign `A2C_HDL_BOUNDARY_DLY apbReg_uBridgeIp1_paddr = apbReg_uBridgeIp1.paddr;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_uBridgeIp1_psel = apbReg_uBridgeIp1.psel;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_uBridgeIp1_penable = apbReg_uBridgeIp1.penable;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_uBridgeIp1_pwrite = apbReg_uBridgeIp1.pwrite;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_uBridgeIp1_pwdata = apbReg_uBridgeIp1.pwdata;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_uBridgeIp1.pready = apbReg_uBridgeIp1_pready;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_uBridgeIp1.prdata = apbReg_uBridgeIp1_prdata;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_uBridgeIp1.pslverr = apbReg_uBridgeIp1_pslverr;

    // a2c_apb_if.dst
    a2c_apb_if #(.addr_t(apbAddrSt), .data_t(apbDataSt)) apbReg();

    assign `A2C_HDL_BOUNDARY_DLY apbReg.paddr = apbReg_paddr;
    assign `A2C_HDL_BOUNDARY_DLY apbReg.psel = apbReg_psel;
    assign `A2C_HDL_BOUNDARY_DLY apbReg.penable = apbReg_penable;
    assign `A2C_HDL_BOUNDARY_DLY apbReg.pwrite = apbReg_pwrite;
    assign `A2C_HDL_BOUNDARY_DLY apbReg.pwdata = apbReg_pwdata;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_pready = apbReg.pready;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_prdata = apbReg.prdata;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_pslverr = apbReg.pslverr;

    bridgeApbDecode dut (
        .apbReg_uBridgeIp0(apbReg_uBridgeIp0), // a2c_apb_if.src
        .apbReg_uBridgeIp1(apbReg_uBridgeIp1), // a2c_apb_if.src
        .apbReg(apbReg), // a2c_apb_if.dst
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
    apb_xcheck apbReg_uBridgeIp0_xcheck (.clk(clk), .rst_n(rst_n), .intf(apbReg_uBridgeIp0));
    apb_xcheck apbReg_uBridgeIp1_xcheck (.clk(clk), .rst_n(rst_n), .intf(apbReg_uBridgeIp1));
    apb_xcheck apbReg_xcheck (.clk(clk), .rst_n(rst_n), .intf(apbReg));
    `endif

endmodule : bridgeApbDecode_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _BRIDGEAPBDECODE_HDL_SV_WRAPPER_SV_GUARD_
