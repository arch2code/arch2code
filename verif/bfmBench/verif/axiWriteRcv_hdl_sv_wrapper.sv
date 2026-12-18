`ifndef _AXIWRITERCV_HDL_SV_WRAPPER_SV_GUARD_
`define _AXIWRITERCV_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=axiWriteRcv
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module axiWriteRcv_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
    import axiTypes_package::*;
(
    // a2c_axi_write_if.dst
    input bit [31:0] inA_awaddr,
    input bit [3:0] inA_awid,
    input bit [7:0] inA_awlen,
    input bit [2:0] inA_awsize,
    input bit [1:0] inA_awburst,
    input bit inA_awuser,
    input bit inA_awvalid,
    output bit inA_awready,
    input bit [31:0] inA_wdata,
    input bit [3:0] inA_wid,
    input bit [3:0] inA_wstrb,
    input bit inA_wlast,
    input bit inA_wuser,
    input bit inA_wvalid,
    output bit inA_wready,
    output bit [1:0] inA_bresp,
    output bit [3:0] inA_bid,
    output bit inA_buser,
    output bit inA_bvalid,
    input bit inA_bready,

    // a2c_axi_write_if.dst
    input bit [39:0] inB_awaddr,
    input bit [1:0] inB_awid,
    input bit [7:0] inB_awlen,
    input bit [2:0] inB_awsize,
    input bit [1:0] inB_awburst,
    input bit [4:0] inB_awuser,
    input bit inB_awvalid,
    output bit inB_awready,
    input bit [127:0] inB_wdata,
    input bit [1:0] inB_wid,
    input bit [15:0] inB_wstrb,
    input bit inB_wlast,
    input bit [2:0] inB_wuser,
    input bit inB_wvalid,
    output bit inB_wready,
    output bit [1:0] inB_bresp,
    output bit [1:0] inB_bid,
    output bit [2:0] inB_buser,
    output bit inB_bvalid,
    input bit inB_bready,

    // a2c_push_ack_if.src
    output bit done_push,
    output bit [1:0] done_data,
    input bit done_ack,

    input clk,
    input rst_n
);
    // a2c_axi_write_if.dst
    a2c_axi_write_if #(.addr_t(axiAddrASt), .data_t(axiDataASt), .strb_t(axiStrbASt)) inA();

    assign `A2C_HDL_BOUNDARY_DLY inA.awaddr = inA_awaddr;
    assign `A2C_HDL_BOUNDARY_DLY inA.awid = inA_awid;
    assign `A2C_HDL_BOUNDARY_DLY inA.awlen = inA_awlen;
    assign `A2C_HDL_BOUNDARY_DLY inA.awsize = inA_awsize;
    assign `A2C_HDL_BOUNDARY_DLY inA.awburst = inA_awburst;
    assign `A2C_HDL_BOUNDARY_DLY inA.awuser = inA_awuser;
    assign `A2C_HDL_BOUNDARY_DLY inA.awvalid = inA_awvalid;
    assign `A2C_HDL_BOUNDARY_DLY inA_awready = inA.awready;
    assign `A2C_HDL_BOUNDARY_DLY inA.wdata = inA_wdata;
    assign `A2C_HDL_BOUNDARY_DLY inA.wid = inA_wid;
    assign `A2C_HDL_BOUNDARY_DLY inA.wstrb = inA_wstrb;
    assign `A2C_HDL_BOUNDARY_DLY inA.wlast = inA_wlast;
    assign `A2C_HDL_BOUNDARY_DLY inA.wuser = inA_wuser;
    assign `A2C_HDL_BOUNDARY_DLY inA.wvalid = inA_wvalid;
    assign `A2C_HDL_BOUNDARY_DLY inA_wready = inA.wready;
    assign `A2C_HDL_BOUNDARY_DLY inA_bresp = inA.bresp;
    assign `A2C_HDL_BOUNDARY_DLY inA_bid = inA.bid;
    assign `A2C_HDL_BOUNDARY_DLY inA_buser = inA.buser;
    assign `A2C_HDL_BOUNDARY_DLY inA_bvalid = inA.bvalid;
    assign `A2C_HDL_BOUNDARY_DLY inA.bready = inA_bready;

    // a2c_axi_write_if.dst
    a2c_axi_write_if #(.addr_t(axiAddrBSt), .data_t(axiDataBSt), .strb_t(axiStrbBSt), .awuser_t(axiUser5St), .wuser_t(axiUser3St), .buser_t(axiUser3St), .id_t(axiIdB2T)) inB();

    assign `A2C_HDL_BOUNDARY_DLY inB.awaddr = inB_awaddr;
    assign `A2C_HDL_BOUNDARY_DLY inB.awid = inB_awid;
    assign `A2C_HDL_BOUNDARY_DLY inB.awlen = inB_awlen;
    assign `A2C_HDL_BOUNDARY_DLY inB.awsize = inB_awsize;
    assign `A2C_HDL_BOUNDARY_DLY inB.awburst = inB_awburst;
    assign `A2C_HDL_BOUNDARY_DLY inB.awuser = inB_awuser;
    assign `A2C_HDL_BOUNDARY_DLY inB.awvalid = inB_awvalid;
    assign `A2C_HDL_BOUNDARY_DLY inB_awready = inB.awready;
    assign `A2C_HDL_BOUNDARY_DLY inB.wdata = inB_wdata;
    assign `A2C_HDL_BOUNDARY_DLY inB.wid = inB_wid;
    assign `A2C_HDL_BOUNDARY_DLY inB.wstrb = inB_wstrb;
    assign `A2C_HDL_BOUNDARY_DLY inB.wlast = inB_wlast;
    assign `A2C_HDL_BOUNDARY_DLY inB.wuser = inB_wuser;
    assign `A2C_HDL_BOUNDARY_DLY inB.wvalid = inB_wvalid;
    assign `A2C_HDL_BOUNDARY_DLY inB_wready = inB.wready;
    assign `A2C_HDL_BOUNDARY_DLY inB_bresp = inB.bresp;
    assign `A2C_HDL_BOUNDARY_DLY inB_bid = inB.bid;
    assign `A2C_HDL_BOUNDARY_DLY inB_buser = inB.buser;
    assign `A2C_HDL_BOUNDARY_DLY inB_bvalid = inB.bvalid;
    assign `A2C_HDL_BOUNDARY_DLY inB.bready = inB_bready;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    axiWriteRcv dut (
        .inA(inA), // a2c_axi_write_if.dst
        .inB(inB), // a2c_axi_write_if.dst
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
    axi_write_xcheck #(.CHECK_AWID(1'b0), .CHECK_AWUSER(1'b0), .CHECK_WID(1'b0), .CHECK_WUSER(1'b0), .CHECK_BID(1'b0), .CHECK_BUSER(1'b0)) inA_xcheck (.clk(clk), .rst_n(rst_n), .intf(inA));
    axi_write_xcheck #(.CHECK_AWID(1'b1), .CHECK_AWUSER(1'b1), .CHECK_WID(1'b1), .CHECK_WUSER(1'b1), .CHECK_BID(1'b1), .CHECK_BUSER(1'b1)) inB_xcheck (.clk(clk), .rst_n(rst_n), .intf(inB));
    push_ack_xcheck done_xcheck (.clk(clk), .rst_n(rst_n), .intf(done));
    `endif

endmodule : axiWriteRcv_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _AXIWRITERCV_HDL_SV_WRAPPER_SV_GUARD_
