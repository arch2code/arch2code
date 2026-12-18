`ifndef _AHBRCV_HDL_SV_WRAPPER_SV_GUARD_
`define _AHBRCV_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=ahbRcv
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module ahbRcv_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
    import ahb_package::*;
(
    // a2c_ahb_if.dst
    input bit [11:0] inA_haddr,
    input bit inA_hsel,
    input bit [1:0] inA_htrans,
    input bit inA_hwrite,
    input bit [2:0] inA_hsize,
    input bit [2:0] inA_hburst,
    input bit [3:0] inA_hprot,
    input bit inA_hmastlock,
    input bit [31:0] inA_hwdata,
    input bit inA_hready,
    output bit inA_hreadyout,
    output bit [31:0] inA_hrdata,
    output bit inA_hresp,

    // a2c_ahb_if.dst
    input bit [15:0] inB_haddr,
    input bit inB_hsel,
    input bit [1:0] inB_htrans,
    input bit inB_hwrite,
    input bit [2:0] inB_hsize,
    input bit [2:0] inB_hburst,
    input bit [3:0] inB_hprot,
    input bit inB_hmastlock,
    input bit [63:0] inB_hwdata,
    input bit inB_hready,
    output bit inB_hreadyout,
    output bit [63:0] inB_hrdata,
    output bit inB_hresp,

    // a2c_push_ack_if.src
    output bit done_push,
    output bit [1:0] done_data,
    input bit done_ack,

    input clk,
    input rst_n
);
    // a2c_ahb_if.dst
    a2c_ahb_if #(.addr_t(ahbLaneAAddrSt), .data_t(ahbLaneADataSt)) inA();

    assign `A2C_HDL_BOUNDARY_DLY inA.haddr = inA_haddr;
    assign `A2C_HDL_BOUNDARY_DLY inA.hsel = inA_hsel;
    assign `A2C_HDL_BOUNDARY_DLY inA.htrans = inA_htrans;
    assign `A2C_HDL_BOUNDARY_DLY inA.hwrite = inA_hwrite;
    assign `A2C_HDL_BOUNDARY_DLY inA.hsize = inA_hsize;
    assign `A2C_HDL_BOUNDARY_DLY inA.hburst = inA_hburst;
    assign `A2C_HDL_BOUNDARY_DLY inA.hprot = inA_hprot;
    assign `A2C_HDL_BOUNDARY_DLY inA.hmastlock = inA_hmastlock;
    assign `A2C_HDL_BOUNDARY_DLY inA.hwdata = inA_hwdata;
    assign `A2C_HDL_BOUNDARY_DLY inA.hready = inA_hready;
    assign `A2C_HDL_BOUNDARY_DLY inA_hreadyout = inA.hreadyout;
    assign `A2C_HDL_BOUNDARY_DLY inA_hrdata = inA.hrdata;
    assign `A2C_HDL_BOUNDARY_DLY inA_hresp = inA.hresp;

    // a2c_ahb_if.dst
    a2c_ahb_if #(.addr_t(ahbLaneBAddrSt), .data_t(ahbLaneBDataSt)) inB();

    assign `A2C_HDL_BOUNDARY_DLY inB.haddr = inB_haddr;
    assign `A2C_HDL_BOUNDARY_DLY inB.hsel = inB_hsel;
    assign `A2C_HDL_BOUNDARY_DLY inB.htrans = inB_htrans;
    assign `A2C_HDL_BOUNDARY_DLY inB.hwrite = inB_hwrite;
    assign `A2C_HDL_BOUNDARY_DLY inB.hsize = inB_hsize;
    assign `A2C_HDL_BOUNDARY_DLY inB.hburst = inB_hburst;
    assign `A2C_HDL_BOUNDARY_DLY inB.hprot = inB_hprot;
    assign `A2C_HDL_BOUNDARY_DLY inB.hmastlock = inB_hmastlock;
    assign `A2C_HDL_BOUNDARY_DLY inB.hwdata = inB_hwdata;
    assign `A2C_HDL_BOUNDARY_DLY inB.hready = inB_hready;
    assign `A2C_HDL_BOUNDARY_DLY inB_hreadyout = inB.hreadyout;
    assign `A2C_HDL_BOUNDARY_DLY inB_hrdata = inB.hrdata;
    assign `A2C_HDL_BOUNDARY_DLY inB_hresp = inB.hresp;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    ahbRcv dut (
        .inA(inA), // a2c_ahb_if.dst
        .inB(inB), // a2c_ahb_if.dst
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
    ahb_xcheck inA_xcheck (.clk(clk), .rst_n(rst_n), .intf(inA));
    ahb_xcheck inB_xcheck (.clk(clk), .rst_n(rst_n), .intf(inB));
    push_ack_xcheck done_xcheck (.clk(clk), .rst_n(rst_n), .intf(done));
    `endif

endmodule : ahbRcv_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _AHBRCV_HDL_SV_WRAPPER_SV_GUARD_
