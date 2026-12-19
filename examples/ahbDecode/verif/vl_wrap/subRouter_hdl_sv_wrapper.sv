`ifndef _SUBROUTER_HDL_SV_WRAPPER_SV_GUARD_
`define _SUBROUTER_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=subRouter
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module subRouter_hdl_sv_wrapper
    // Generated Import package statement(s)
    import ahbDecode_package::*;
(
    // ahb_if.src
    output bit [31:0] ahbReg_uLeafC_haddr,
    output bit ahbReg_uLeafC_hsel,
    output bit [1:0] ahbReg_uLeafC_htrans,
    output bit ahbReg_uLeafC_hwrite,
    output bit [2:0] ahbReg_uLeafC_hsize,
    output bit [2:0] ahbReg_uLeafC_hburst,
    output bit [3:0] ahbReg_uLeafC_hprot,
    output bit ahbReg_uLeafC_hmastlock,
    output bit [31:0] ahbReg_uLeafC_hwdata,
    output bit ahbReg_uLeafC_hready,
    input bit ahbReg_uLeafC_hreadyout,
    input bit [31:0] ahbReg_uLeafC_hrdata,
    input bit ahbReg_uLeafC_hresp,

    // ahb_if.dst
    input bit [31:0] ahbReg_haddr,
    input bit ahbReg_hsel,
    input bit [1:0] ahbReg_htrans,
    input bit ahbReg_hwrite,
    input bit [2:0] ahbReg_hsize,
    input bit [2:0] ahbReg_hburst,
    input bit [3:0] ahbReg_hprot,
    input bit ahbReg_hmastlock,
    input bit [31:0] ahbReg_hwdata,
    input bit ahbReg_hready,
    output bit ahbReg_hreadyout,
    output bit [31:0] ahbReg_hrdata,
    output bit ahbReg_hresp,

    input clk,
    input rst_n
);
    // ahb_if.src
    ahb_if #(.addr_t(ahbRegAddrSt), .data_t(ahbRegDataSt)) ahbReg_uLeafC();

    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafC_haddr = ahbReg_uLeafC.haddr;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafC_hsel = ahbReg_uLeafC.hsel;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafC_htrans = ahbReg_uLeafC.htrans;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafC_hwrite = ahbReg_uLeafC.hwrite;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafC_hsize = ahbReg_uLeafC.hsize;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafC_hburst = ahbReg_uLeafC.hburst;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafC_hprot = ahbReg_uLeafC.hprot;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafC_hmastlock = ahbReg_uLeafC.hmastlock;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafC_hwdata = ahbReg_uLeafC.hwdata;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafC_hready = ahbReg_uLeafC.hready;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafC.hreadyout = ahbReg_uLeafC_hreadyout;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafC.hrdata = ahbReg_uLeafC_hrdata;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafC.hresp = ahbReg_uLeafC_hresp;

    // ahb_if.dst
    ahb_if #(.addr_t(ahbRegAddrSt), .data_t(ahbRegDataSt)) ahbReg();

    assign `A2C_HDL_BOUNDARY_DLY ahbReg.haddr = ahbReg_haddr;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg.hsel = ahbReg_hsel;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg.htrans = ahbReg_htrans;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg.hwrite = ahbReg_hwrite;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg.hsize = ahbReg_hsize;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg.hburst = ahbReg_hburst;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg.hprot = ahbReg_hprot;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg.hmastlock = ahbReg_hmastlock;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg.hwdata = ahbReg_hwdata;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg.hready = ahbReg_hready;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_hreadyout = ahbReg.hreadyout;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_hrdata = ahbReg.hrdata;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_hresp = ahbReg.hresp;

    subRouter dut (
        .ahbReg_uLeafC(ahbReg_uLeafC), // ahb_if.src
        .ahbReg(ahbReg), // ahb_if.dst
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
    ahb_xcheck ahbReg_uLeafC_xcheck (.clk(clk), .rst_n(rst_n), .intf(ahbReg_uLeafC));
    ahb_xcheck ahbReg_xcheck (.clk(clk), .rst_n(rst_n), .intf(ahbReg));
    `endif
    `endif

endmodule : subRouter_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _SUBROUTER_HDL_SV_WRAPPER_SV_GUARD_
