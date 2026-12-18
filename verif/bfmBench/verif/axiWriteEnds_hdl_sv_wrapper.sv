`ifndef _AXIWRITEENDS_HDL_SV_WRAPPER_SV_GUARD_
`define _AXIWRITEENDS_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=axiWriteEnds
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module axiWriteEnds_hdl_sv_wrapper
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
    output bit sndDone_push,
    output bit [1:0] sndDone_data,
    input bit sndDone_ack,

    // a2c_push_ack_if.src
    output bit rcvDone_push,
    output bit [1:0] rcvDone_data,
    input bit rcvDone_ack,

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
    a2c_push_ack_if #(.data_t(doneSt)) sndDone();

    assign `A2C_HDL_BOUNDARY_DLY sndDone_push = sndDone.push;
    assign `A2C_HDL_BOUNDARY_DLY sndDone_data = sndDone.data;
    assign `A2C_HDL_BOUNDARY_DLY sndDone.ack = sndDone_ack;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) rcvDone();

    assign `A2C_HDL_BOUNDARY_DLY rcvDone_push = rcvDone.push;
    assign `A2C_HDL_BOUNDARY_DLY rcvDone_data = rcvDone.data;
    assign `A2C_HDL_BOUNDARY_DLY rcvDone.ack = rcvDone_ack;

    axiWriteEnds dut (
        .outA(outA), // a2c_axi_write_if.src
        .outB(outB), // a2c_axi_write_if.src
        .inA(inA), // a2c_axi_write_if.dst
        .inB(inB), // a2c_axi_write_if.dst
        .sndDone(sndDone), // a2c_push_ack_if.src
        .rcvDone(rcvDone), // a2c_push_ack_if.src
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
    axi_write_xcheck #(.CHECK_AWID(1'b0), .CHECK_AWUSER(1'b0), .CHECK_WID(1'b0), .CHECK_WUSER(1'b0), .CHECK_BID(1'b0), .CHECK_BUSER(1'b0)) inA_xcheck (.clk(clk), .rst_n(rst_n), .intf(inA));
    axi_write_xcheck #(.CHECK_AWID(1'b1), .CHECK_AWUSER(1'b1), .CHECK_WID(1'b1), .CHECK_WUSER(1'b1), .CHECK_BID(1'b1), .CHECK_BUSER(1'b1)) inB_xcheck (.clk(clk), .rst_n(rst_n), .intf(inB));
    push_ack_xcheck sndDone_xcheck (.clk(clk), .rst_n(rst_n), .intf(sndDone));
    push_ack_xcheck rcvDone_xcheck (.clk(clk), .rst_n(rst_n), .intf(rcvDone));
    `endif

endmodule : axiWriteEnds_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _AXIWRITEENDS_HDL_SV_WRAPPER_SV_GUARD_
