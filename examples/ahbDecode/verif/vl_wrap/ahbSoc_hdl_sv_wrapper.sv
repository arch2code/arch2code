`ifndef _AHBSOC_HDL_SV_WRAPPER_SV_GUARD_
`define _AHBSOC_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=ahbSoc
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module ahbSoc_hdl_sv_wrapper
    // Generated Import package statement(s)
    import ahbDecode_package::*;
(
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

    ahbSoc dut (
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
    ahb_xcheck ahbReg_xcheck (.clk(clk), .rst_n(rst_n), .intf(ahbReg));
    `endif
    `endif

endmodule : ahbSoc_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _AHBSOC_HDL_SV_WRAPPER_SV_GUARD_
