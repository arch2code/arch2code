`ifndef _AXIWRITESND_HDL_SV_WRAPPER_SV_GUARD_
`define _AXIWRITESND_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=axiWriteSnd
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module axiWriteSnd_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
    import axiTypes_package::*;
(
    // a2c_axi_write_if.src
    output bit [31:0] outA_awaddr,
    output bit [3:0] outA_awid,
    output bit [7:0] outA_awlen,
    output bit [2:0] outA_awsize,
    output bit [1:0] outA_awburst,
    output bit outA_awuser,
    output bit outA_awvalid,
    input bit outA_awready,
    output bit [31:0] outA_wdata,
    output bit [3:0] outA_wid,
    output bit [3:0] outA_wstrb,
    output bit outA_wlast,
    output bit outA_wuser,
    output bit outA_wvalid,
    input bit outA_wready,
    input bit [1:0] outA_bresp,
    input bit [3:0] outA_bid,
    input bit outA_buser,
    input bit outA_bvalid,
    output bit outA_bready,

    // a2c_axi_write_if.src
    output bit [39:0] outB_awaddr,
    output bit [1:0] outB_awid,
    output bit [7:0] outB_awlen,
    output bit [2:0] outB_awsize,
    output bit [1:0] outB_awburst,
    output bit [4:0] outB_awuser,
    output bit outB_awvalid,
    input bit outB_awready,
    output bit [127:0] outB_wdata,
    output bit [1:0] outB_wid,
    output bit [15:0] outB_wstrb,
    output bit outB_wlast,
    output bit [2:0] outB_wuser,
    output bit outB_wvalid,
    input bit outB_wready,
    input bit [1:0] outB_bresp,
    input bit [1:0] outB_bid,
    input bit [2:0] outB_buser,
    input bit outB_bvalid,
    output bit outB_bready,

    // a2c_push_ack_if.src
    output bit done_push,
    output bit [1:0] done_data,
    input bit done_ack,

    input clk,
    input rst_n
);
    // a2c_axi_write_if.src
    a2c_axi_write_if #(.addr_t(axiAddrASt), .data_t(axiDataASt), .strb_t(axiStrbASt)) outA();

    assign `A2C_HDL_BOUNDARY_DLY outA_awaddr = outA.awaddr;
    assign `A2C_HDL_BOUNDARY_DLY outA_awid = outA.awid;
    assign `A2C_HDL_BOUNDARY_DLY outA_awlen = outA.awlen;
    assign `A2C_HDL_BOUNDARY_DLY outA_awsize = outA.awsize;
    assign `A2C_HDL_BOUNDARY_DLY outA_awburst = outA.awburst;
    assign `A2C_HDL_BOUNDARY_DLY outA_awuser = outA.awuser;
    assign `A2C_HDL_BOUNDARY_DLY outA_awvalid = outA.awvalid;
    assign `A2C_HDL_BOUNDARY_DLY outA.awready = outA_awready;
    assign `A2C_HDL_BOUNDARY_DLY outA_wdata = outA.wdata;
    assign `A2C_HDL_BOUNDARY_DLY outA_wid = outA.wid;
    assign `A2C_HDL_BOUNDARY_DLY outA_wstrb = outA.wstrb;
    assign `A2C_HDL_BOUNDARY_DLY outA_wlast = outA.wlast;
    assign `A2C_HDL_BOUNDARY_DLY outA_wuser = outA.wuser;
    assign `A2C_HDL_BOUNDARY_DLY outA_wvalid = outA.wvalid;
    assign `A2C_HDL_BOUNDARY_DLY outA.wready = outA_wready;
    assign `A2C_HDL_BOUNDARY_DLY outA.bresp = outA_bresp;
    assign `A2C_HDL_BOUNDARY_DLY outA.bid = outA_bid;
    assign `A2C_HDL_BOUNDARY_DLY outA.buser = outA_buser;
    assign `A2C_HDL_BOUNDARY_DLY outA.bvalid = outA_bvalid;
    assign `A2C_HDL_BOUNDARY_DLY outA_bready = outA.bready;

    // a2c_axi_write_if.src
    a2c_axi_write_if #(.addr_t(axiAddrBSt), .data_t(axiDataBSt), .strb_t(axiStrbBSt), .awuser_t(axiUser5St), .wuser_t(axiUser3St), .buser_t(axiUser3St), .id_t(axiIdB2T)) outB();

    assign `A2C_HDL_BOUNDARY_DLY outB_awaddr = outB.awaddr;
    assign `A2C_HDL_BOUNDARY_DLY outB_awid = outB.awid;
    assign `A2C_HDL_BOUNDARY_DLY outB_awlen = outB.awlen;
    assign `A2C_HDL_BOUNDARY_DLY outB_awsize = outB.awsize;
    assign `A2C_HDL_BOUNDARY_DLY outB_awburst = outB.awburst;
    assign `A2C_HDL_BOUNDARY_DLY outB_awuser = outB.awuser;
    assign `A2C_HDL_BOUNDARY_DLY outB_awvalid = outB.awvalid;
    assign `A2C_HDL_BOUNDARY_DLY outB.awready = outB_awready;
    assign `A2C_HDL_BOUNDARY_DLY outB_wdata = outB.wdata;
    assign `A2C_HDL_BOUNDARY_DLY outB_wid = outB.wid;
    assign `A2C_HDL_BOUNDARY_DLY outB_wstrb = outB.wstrb;
    assign `A2C_HDL_BOUNDARY_DLY outB_wlast = outB.wlast;
    assign `A2C_HDL_BOUNDARY_DLY outB_wuser = outB.wuser;
    assign `A2C_HDL_BOUNDARY_DLY outB_wvalid = outB.wvalid;
    assign `A2C_HDL_BOUNDARY_DLY outB.wready = outB_wready;
    assign `A2C_HDL_BOUNDARY_DLY outB.bresp = outB_bresp;
    assign `A2C_HDL_BOUNDARY_DLY outB.bid = outB_bid;
    assign `A2C_HDL_BOUNDARY_DLY outB.buser = outB_buser;
    assign `A2C_HDL_BOUNDARY_DLY outB.bvalid = outB_bvalid;
    assign `A2C_HDL_BOUNDARY_DLY outB_bready = outB.bready;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    axiWriteSnd dut (
        .outA(outA), // a2c_axi_write_if.src
        .outB(outB), // a2c_axi_write_if.src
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
    axi_write_xcheck #(.CHECK_AWID(1'b0), .CHECK_AWUSER(1'b0), .CHECK_WID(1'b0), .CHECK_WUSER(1'b0), .CHECK_BID(1'b0), .CHECK_BUSER(1'b0)) outA_xcheck (.clk(clk), .rst_n(rst_n), .intf(outA));
    axi_write_xcheck #(.CHECK_AWID(1'b1), .CHECK_AWUSER(1'b1), .CHECK_WID(1'b1), .CHECK_WUSER(1'b1), .CHECK_BID(1'b1), .CHECK_BUSER(1'b1)) outB_xcheck (.clk(clk), .rst_n(rst_n), .intf(outB));
    push_ack_xcheck done_xcheck (.clk(clk), .rst_n(rst_n), .intf(done));
    `endif

endmodule : axiWriteSnd_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _AXIWRITESND_HDL_SV_WRAPPER_SV_GUARD_
