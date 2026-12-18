`ifndef _AHBSND_HDL_SV_WRAPPER_SV_GUARD_
`define _AHBSND_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=ahbSnd
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module ahbSnd_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
    import ahb_package::*;
(
    // a2c_ahb_if.src
    output bit [11:0] outA_haddr,
    output bit outA_hsel,
    output bit [1:0] outA_htrans,
    output bit outA_hwrite,
    output bit [2:0] outA_hsize,
    output bit [2:0] outA_hburst,
    output bit [3:0] outA_hprot,
    output bit outA_hmastlock,
    output bit [31:0] outA_hwdata,
    output bit outA_hready,
    input bit outA_hreadyout,
    input bit [31:0] outA_hrdata,
    input bit outA_hresp,

    // a2c_ahb_if.src
    output bit [15:0] outB_haddr,
    output bit outB_hsel,
    output bit [1:0] outB_htrans,
    output bit outB_hwrite,
    output bit [2:0] outB_hsize,
    output bit [2:0] outB_hburst,
    output bit [3:0] outB_hprot,
    output bit outB_hmastlock,
    output bit [63:0] outB_hwdata,
    output bit outB_hready,
    input bit outB_hreadyout,
    input bit [63:0] outB_hrdata,
    input bit outB_hresp,

    // a2c_push_ack_if.src
    output bit done_push,
    output bit [1:0] done_data,
    input bit done_ack,

    input clk,
    input rst_n
);
    // a2c_ahb_if.src
    a2c_ahb_if #(.addr_t(ahbLaneAAddrSt), .data_t(ahbLaneADataSt)) outA();

    assign `A2C_HDL_BOUNDARY_DLY outA_haddr = outA.haddr;
    assign `A2C_HDL_BOUNDARY_DLY outA_hsel = outA.hsel;
    assign `A2C_HDL_BOUNDARY_DLY outA_htrans = outA.htrans;
    assign `A2C_HDL_BOUNDARY_DLY outA_hwrite = outA.hwrite;
    assign `A2C_HDL_BOUNDARY_DLY outA_hsize = outA.hsize;
    assign `A2C_HDL_BOUNDARY_DLY outA_hburst = outA.hburst;
    assign `A2C_HDL_BOUNDARY_DLY outA_hprot = outA.hprot;
    assign `A2C_HDL_BOUNDARY_DLY outA_hmastlock = outA.hmastlock;
    assign `A2C_HDL_BOUNDARY_DLY outA_hwdata = outA.hwdata;
    assign `A2C_HDL_BOUNDARY_DLY outA_hready = outA.hready;
    assign `A2C_HDL_BOUNDARY_DLY outA.hreadyout = outA_hreadyout;
    assign `A2C_HDL_BOUNDARY_DLY outA.hrdata = outA_hrdata;
    assign `A2C_HDL_BOUNDARY_DLY outA.hresp = outA_hresp;

    // a2c_ahb_if.src
    a2c_ahb_if #(.addr_t(ahbLaneBAddrSt), .data_t(ahbLaneBDataSt)) outB();

    assign `A2C_HDL_BOUNDARY_DLY outB_haddr = outB.haddr;
    assign `A2C_HDL_BOUNDARY_DLY outB_hsel = outB.hsel;
    assign `A2C_HDL_BOUNDARY_DLY outB_htrans = outB.htrans;
    assign `A2C_HDL_BOUNDARY_DLY outB_hwrite = outB.hwrite;
    assign `A2C_HDL_BOUNDARY_DLY outB_hsize = outB.hsize;
    assign `A2C_HDL_BOUNDARY_DLY outB_hburst = outB.hburst;
    assign `A2C_HDL_BOUNDARY_DLY outB_hprot = outB.hprot;
    assign `A2C_HDL_BOUNDARY_DLY outB_hmastlock = outB.hmastlock;
    assign `A2C_HDL_BOUNDARY_DLY outB_hwdata = outB.hwdata;
    assign `A2C_HDL_BOUNDARY_DLY outB_hready = outB.hready;
    assign `A2C_HDL_BOUNDARY_DLY outB.hreadyout = outB_hreadyout;
    assign `A2C_HDL_BOUNDARY_DLY outB.hrdata = outB_hrdata;
    assign `A2C_HDL_BOUNDARY_DLY outB.hresp = outB_hresp;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    ahbSnd dut (
        .outA(outA), // a2c_ahb_if.src
        .outB(outB), // a2c_ahb_if.src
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
    ahb_xcheck outA_xcheck (.clk(clk), .rst_n(rst_n), .intf(outA));
    ahb_xcheck outB_xcheck (.clk(clk), .rst_n(rst_n), .intf(outB));
    push_ack_xcheck done_xcheck (.clk(clk), .rst_n(rst_n), .intf(done));
    `endif

endmodule : ahbSnd_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _AHBSND_HDL_SV_WRAPPER_SV_GUARD_
