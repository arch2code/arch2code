`ifndef _AHBROUTER_HDL_SV_WRAPPER_SV_GUARD_
`define _AHBROUTER_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=ahbRouter
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module ahbRouter_hdl_sv_wrapper
    // Generated Import package statement(s)
    import ahbDecode_package::*;
(
    // a2c_ahb_if.src
    output bit [31:0] ahbReg_uLeafA_haddr,
    output bit ahbReg_uLeafA_hsel,
    output bit [1:0] ahbReg_uLeafA_htrans,
    output bit ahbReg_uLeafA_hwrite,
    output bit [2:0] ahbReg_uLeafA_hsize,
    output bit [2:0] ahbReg_uLeafA_hburst,
    output bit [3:0] ahbReg_uLeafA_hprot,
    output bit ahbReg_uLeafA_hmastlock,
    output bit [31:0] ahbReg_uLeafA_hwdata,
    output bit ahbReg_uLeafA_hready,
    input bit ahbReg_uLeafA_hreadyout,
    input bit [31:0] ahbReg_uLeafA_hrdata,
    input bit ahbReg_uLeafA_hresp,

    // a2c_ahb_if.src
    output bit [31:0] ahbReg_uLeafB_haddr,
    output bit ahbReg_uLeafB_hsel,
    output bit [1:0] ahbReg_uLeafB_htrans,
    output bit ahbReg_uLeafB_hwrite,
    output bit [2:0] ahbReg_uLeafB_hsize,
    output bit [2:0] ahbReg_uLeafB_hburst,
    output bit [3:0] ahbReg_uLeafB_hprot,
    output bit ahbReg_uLeafB_hmastlock,
    output bit [31:0] ahbReg_uLeafB_hwdata,
    output bit ahbReg_uLeafB_hready,
    input bit ahbReg_uLeafB_hreadyout,
    input bit [31:0] ahbReg_uLeafB_hrdata,
    input bit ahbReg_uLeafB_hresp,

    // a2c_ahb_if.src
    output bit [31:0] ahbReg_uSubSys_haddr,
    output bit ahbReg_uSubSys_hsel,
    output bit [1:0] ahbReg_uSubSys_htrans,
    output bit ahbReg_uSubSys_hwrite,
    output bit [2:0] ahbReg_uSubSys_hsize,
    output bit [2:0] ahbReg_uSubSys_hburst,
    output bit [3:0] ahbReg_uSubSys_hprot,
    output bit ahbReg_uSubSys_hmastlock,
    output bit [31:0] ahbReg_uSubSys_hwdata,
    output bit ahbReg_uSubSys_hready,
    input bit ahbReg_uSubSys_hreadyout,
    input bit [31:0] ahbReg_uSubSys_hrdata,
    input bit ahbReg_uSubSys_hresp,

    // a2c_ahb_if.dst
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
    // a2c_ahb_if.src
    a2c_ahb_if #(.addr_t(ahbRegAddrSt), .data_t(ahbRegDataSt)) ahbReg_uLeafA();

    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafA_haddr = ahbReg_uLeafA.haddr;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafA_hsel = ahbReg_uLeafA.hsel;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafA_htrans = ahbReg_uLeafA.htrans;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafA_hwrite = ahbReg_uLeafA.hwrite;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafA_hsize = ahbReg_uLeafA.hsize;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafA_hburst = ahbReg_uLeafA.hburst;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafA_hprot = ahbReg_uLeafA.hprot;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafA_hmastlock = ahbReg_uLeafA.hmastlock;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafA_hwdata = ahbReg_uLeafA.hwdata;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafA_hready = ahbReg_uLeafA.hready;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafA.hreadyout = ahbReg_uLeafA_hreadyout;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafA.hrdata = ahbReg_uLeafA_hrdata;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafA.hresp = ahbReg_uLeafA_hresp;

    // a2c_ahb_if.src
    a2c_ahb_if #(.addr_t(ahbRegAddrSt), .data_t(ahbRegDataSt)) ahbReg_uLeafB();

    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafB_haddr = ahbReg_uLeafB.haddr;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafB_hsel = ahbReg_uLeafB.hsel;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafB_htrans = ahbReg_uLeafB.htrans;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafB_hwrite = ahbReg_uLeafB.hwrite;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafB_hsize = ahbReg_uLeafB.hsize;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafB_hburst = ahbReg_uLeafB.hburst;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafB_hprot = ahbReg_uLeafB.hprot;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafB_hmastlock = ahbReg_uLeafB.hmastlock;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafB_hwdata = ahbReg_uLeafB.hwdata;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafB_hready = ahbReg_uLeafB.hready;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafB.hreadyout = ahbReg_uLeafB_hreadyout;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafB.hrdata = ahbReg_uLeafB_hrdata;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uLeafB.hresp = ahbReg_uLeafB_hresp;

    // a2c_ahb_if.src
    a2c_ahb_if #(.addr_t(ahbRegAddrSt), .data_t(ahbRegDataSt)) ahbReg_uSubSys();

    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uSubSys_haddr = ahbReg_uSubSys.haddr;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uSubSys_hsel = ahbReg_uSubSys.hsel;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uSubSys_htrans = ahbReg_uSubSys.htrans;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uSubSys_hwrite = ahbReg_uSubSys.hwrite;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uSubSys_hsize = ahbReg_uSubSys.hsize;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uSubSys_hburst = ahbReg_uSubSys.hburst;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uSubSys_hprot = ahbReg_uSubSys.hprot;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uSubSys_hmastlock = ahbReg_uSubSys.hmastlock;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uSubSys_hwdata = ahbReg_uSubSys.hwdata;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uSubSys_hready = ahbReg_uSubSys.hready;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uSubSys.hreadyout = ahbReg_uSubSys_hreadyout;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uSubSys.hrdata = ahbReg_uSubSys_hrdata;
    assign `A2C_HDL_BOUNDARY_DLY ahbReg_uSubSys.hresp = ahbReg_uSubSys_hresp;

    // a2c_ahb_if.dst
    a2c_ahb_if #(.addr_t(ahbRegAddrSt), .data_t(ahbRegDataSt)) ahbReg();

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

    ahbRouter dut (
        .ahbReg_uLeafA(ahbReg_uLeafA), // a2c_ahb_if.src
        .ahbReg_uLeafB(ahbReg_uLeafB), // a2c_ahb_if.src
        .ahbReg_uSubSys(ahbReg_uSubSys), // a2c_ahb_if.src
        .ahbReg(ahbReg), // a2c_ahb_if.dst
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
    ahb_xcheck ahbReg_uLeafA_xcheck (.clk(clk), .rst_n(rst_n), .intf(ahbReg_uLeafA));
    ahb_xcheck ahbReg_uLeafB_xcheck (.clk(clk), .rst_n(rst_n), .intf(ahbReg_uLeafB));
    ahb_xcheck ahbReg_uSubSys_xcheck (.clk(clk), .rst_n(rst_n), .intf(ahbReg_uSubSys));
    ahb_xcheck ahbReg_xcheck (.clk(clk), .rst_n(rst_n), .intf(ahbReg));
    `endif

endmodule : ahbRouter_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _AHBROUTER_HDL_SV_WRAPPER_SV_GUARD_
