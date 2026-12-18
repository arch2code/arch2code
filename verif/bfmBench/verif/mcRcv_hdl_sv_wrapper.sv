`ifndef _MCRCV_HDL_SV_WRAPPER_SV_GUARD_
`define _MCRCV_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=mcRcv
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module mcRcv_hdl_sv_wrapper
    // Generated Import package statement(s)
    import axiTypes_package::*;
    import multicycle_package::*;
    import bfmBenchTypes_package::*;
(
    // a2c_rdy_vld_if.dst
    input bit inRL_vld,
    input bit [63:0] inRL_data,
    output bit inRL_rdy,

    // a2c_rdy_vld_if.dst
    input bit inRK_vld,
    input bit [63:0] inRK_data,
    output bit inRK_rdy,

    // a2c_axi4_stream_if.dst
    input bit inSF_tvalid,
    output bit inSF_tready,
    input bit [63:0] inSF_tdata,
    input bit [7:0] inSF_tstrb,
    input bit [7:0] inSF_tkeep,
    input bit inSF_tlast,
    input bit [3:0] inSF_tid,
    input bit [3:0] inSF_tdest,
    input bit inSF_tuser,

    // a2c_axi4_stream_if.dst
    input bit inSL_tvalid,
    output bit inSL_tready,
    input bit [63:0] inSL_tdata,
    input bit [7:0] inSL_tstrb,
    input bit [7:0] inSL_tkeep,
    input bit inSL_tlast,
    input bit [3:0] inSL_tid,
    input bit [3:0] inSL_tdest,
    input bit inSL_tuser,

    // a2c_axi4_stream_if.dst
    input bit inSK_tvalid,
    output bit inSK_tready,
    input bit [63:0] inSK_tdata,
    input bit [7:0] inSK_tstrb,
    input bit [7:0] inSK_tkeep,
    input bit inSK_tlast,
    input bit [3:0] inSK_tid,
    input bit [3:0] inSK_tdest,
    input bit inSK_tuser,

    // a2c_axi_read_if.dst
    input bit [31:0] inAF_araddr,
    input bit [3:0] inAF_arid,
    input bit [7:0] inAF_arlen,
    input bit [2:0] inAF_arsize,
    input bit [1:0] inAF_arburst,
    input bit inAF_aruser,
    input bit inAF_arvalid,
    output bit inAF_arready,
    output bit [31:0] inAF_rdata,
    output bit [3:0] inAF_rid,
    output bit [1:0] inAF_rresp,
    output bit inAF_rlast,
    output bit inAF_ruser,
    output bit inAF_rvalid,
    input bit inAF_rready,

    // a2c_axi_read_if.dst
    input bit [31:0] inAL_araddr,
    input bit [3:0] inAL_arid,
    input bit [7:0] inAL_arlen,
    input bit [2:0] inAL_arsize,
    input bit [1:0] inAL_arburst,
    input bit inAL_aruser,
    input bit inAL_arvalid,
    output bit inAL_arready,
    output bit [31:0] inAL_rdata,
    output bit [3:0] inAL_rid,
    output bit [1:0] inAL_rresp,
    output bit inAL_rlast,
    output bit inAL_ruser,
    output bit inAL_rvalid,
    input bit inAL_rready,

    // a2c_axi_write_if.dst
    input bit [31:0] inWF_awaddr,
    input bit [3:0] inWF_awid,
    input bit [7:0] inWF_awlen,
    input bit [2:0] inWF_awsize,
    input bit [1:0] inWF_awburst,
    input bit inWF_awuser,
    input bit inWF_awvalid,
    output bit inWF_awready,
    input bit [31:0] inWF_wdata,
    input bit [3:0] inWF_wid,
    input bit [3:0] inWF_wstrb,
    input bit inWF_wlast,
    input bit inWF_wuser,
    input bit inWF_wvalid,
    output bit inWF_wready,
    output bit [1:0] inWF_bresp,
    output bit [3:0] inWF_bid,
    output bit inWF_buser,
    output bit inWF_bvalid,
    input bit inWF_bready,

    // a2c_axi_write_if.dst
    input bit [31:0] inWL_awaddr,
    input bit [3:0] inWL_awid,
    input bit [7:0] inWL_awlen,
    input bit [2:0] inWL_awsize,
    input bit [1:0] inWL_awburst,
    input bit inWL_awuser,
    input bit inWL_awvalid,
    output bit inWL_awready,
    input bit [31:0] inWL_wdata,
    input bit [3:0] inWL_wid,
    input bit [3:0] inWL_wstrb,
    input bit inWL_wlast,
    input bit inWL_wuser,
    input bit inWL_wvalid,
    output bit inWL_wready,
    output bit [1:0] inWL_bresp,
    output bit [3:0] inWL_bid,
    output bit inWL_buser,
    output bit inWL_bvalid,
    input bit inWL_bready,

    // a2c_push_ack_if.src
    output bit done_push,
    output bit [1:0] done_data,
    input bit done_ack,

    input clk,
    input rst_n
);
    // a2c_rdy_vld_if.dst
    a2c_rdy_vld_if #(.data_t(pay64St)) inRL();

    assign `A2C_HDL_BOUNDARY_DLY inRL.vld = inRL_vld;
    assign `A2C_HDL_BOUNDARY_DLY inRL.data = inRL_data;
    assign `A2C_HDL_BOUNDARY_DLY inRL_rdy = inRL.rdy;

    // a2c_rdy_vld_if.dst
    a2c_rdy_vld_if #(.data_t(pay64St)) inRK();

    assign `A2C_HDL_BOUNDARY_DLY inRK.vld = inRK_vld;
    assign `A2C_HDL_BOUNDARY_DLY inRK.data = inRK_data;
    assign `A2C_HDL_BOUNDARY_DLY inRK_rdy = inRK.rdy;

    // a2c_axi4_stream_if.dst
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(mcIdSt), .tdest_t(mcDestSt)) inSF();

    assign `A2C_HDL_BOUNDARY_DLY inSF.tvalid = inSF_tvalid;
    assign `A2C_HDL_BOUNDARY_DLY inSF_tready = inSF.tready;
    assign `A2C_HDL_BOUNDARY_DLY inSF.tdata = inSF_tdata;
    assign `A2C_HDL_BOUNDARY_DLY inSF.tstrb = inSF_tstrb;
    assign `A2C_HDL_BOUNDARY_DLY inSF.tkeep = inSF_tkeep;
    assign `A2C_HDL_BOUNDARY_DLY inSF.tlast = inSF_tlast;
    assign `A2C_HDL_BOUNDARY_DLY inSF.tid = inSF_tid;
    assign `A2C_HDL_BOUNDARY_DLY inSF.tdest = inSF_tdest;
    assign `A2C_HDL_BOUNDARY_DLY inSF.tuser = inSF_tuser;

    // a2c_axi4_stream_if.dst
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(mcIdSt), .tdest_t(mcDestSt)) inSL();

    assign `A2C_HDL_BOUNDARY_DLY inSL.tvalid = inSL_tvalid;
    assign `A2C_HDL_BOUNDARY_DLY inSL_tready = inSL.tready;
    assign `A2C_HDL_BOUNDARY_DLY inSL.tdata = inSL_tdata;
    assign `A2C_HDL_BOUNDARY_DLY inSL.tstrb = inSL_tstrb;
    assign `A2C_HDL_BOUNDARY_DLY inSL.tkeep = inSL_tkeep;
    assign `A2C_HDL_BOUNDARY_DLY inSL.tlast = inSL_tlast;
    assign `A2C_HDL_BOUNDARY_DLY inSL.tid = inSL_tid;
    assign `A2C_HDL_BOUNDARY_DLY inSL.tdest = inSL_tdest;
    assign `A2C_HDL_BOUNDARY_DLY inSL.tuser = inSL_tuser;

    // a2c_axi4_stream_if.dst
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(mcIdSt), .tdest_t(mcDestSt)) inSK();

    assign `A2C_HDL_BOUNDARY_DLY inSK.tvalid = inSK_tvalid;
    assign `A2C_HDL_BOUNDARY_DLY inSK_tready = inSK.tready;
    assign `A2C_HDL_BOUNDARY_DLY inSK.tdata = inSK_tdata;
    assign `A2C_HDL_BOUNDARY_DLY inSK.tstrb = inSK_tstrb;
    assign `A2C_HDL_BOUNDARY_DLY inSK.tkeep = inSK_tkeep;
    assign `A2C_HDL_BOUNDARY_DLY inSK.tlast = inSK_tlast;
    assign `A2C_HDL_BOUNDARY_DLY inSK.tid = inSK_tid;
    assign `A2C_HDL_BOUNDARY_DLY inSK.tdest = inSK_tdest;
    assign `A2C_HDL_BOUNDARY_DLY inSK.tuser = inSK_tuser;

    // a2c_axi_read_if.dst
    a2c_axi_read_if #(.addr_t(axiAddrASt), .data_t(axiDataASt)) inAF();

    assign `A2C_HDL_BOUNDARY_DLY inAF.araddr = inAF_araddr;
    assign `A2C_HDL_BOUNDARY_DLY inAF.arid = inAF_arid;
    assign `A2C_HDL_BOUNDARY_DLY inAF.arlen = inAF_arlen;
    assign `A2C_HDL_BOUNDARY_DLY inAF.arsize = inAF_arsize;
    assign `A2C_HDL_BOUNDARY_DLY inAF.arburst = inAF_arburst;
    assign `A2C_HDL_BOUNDARY_DLY inAF.aruser = inAF_aruser;
    assign `A2C_HDL_BOUNDARY_DLY inAF.arvalid = inAF_arvalid;
    assign `A2C_HDL_BOUNDARY_DLY inAF_arready = inAF.arready;
    assign `A2C_HDL_BOUNDARY_DLY inAF_rdata = inAF.rdata;
    assign `A2C_HDL_BOUNDARY_DLY inAF_rid = inAF.rid;
    assign `A2C_HDL_BOUNDARY_DLY inAF_rresp = inAF.rresp;
    assign `A2C_HDL_BOUNDARY_DLY inAF_rlast = inAF.rlast;
    assign `A2C_HDL_BOUNDARY_DLY inAF_ruser = inAF.ruser;
    assign `A2C_HDL_BOUNDARY_DLY inAF_rvalid = inAF.rvalid;
    assign `A2C_HDL_BOUNDARY_DLY inAF.rready = inAF_rready;

    // a2c_axi_read_if.dst
    a2c_axi_read_if #(.addr_t(axiAddrASt), .data_t(axiDataASt)) inAL();

    assign `A2C_HDL_BOUNDARY_DLY inAL.araddr = inAL_araddr;
    assign `A2C_HDL_BOUNDARY_DLY inAL.arid = inAL_arid;
    assign `A2C_HDL_BOUNDARY_DLY inAL.arlen = inAL_arlen;
    assign `A2C_HDL_BOUNDARY_DLY inAL.arsize = inAL_arsize;
    assign `A2C_HDL_BOUNDARY_DLY inAL.arburst = inAL_arburst;
    assign `A2C_HDL_BOUNDARY_DLY inAL.aruser = inAL_aruser;
    assign `A2C_HDL_BOUNDARY_DLY inAL.arvalid = inAL_arvalid;
    assign `A2C_HDL_BOUNDARY_DLY inAL_arready = inAL.arready;
    assign `A2C_HDL_BOUNDARY_DLY inAL_rdata = inAL.rdata;
    assign `A2C_HDL_BOUNDARY_DLY inAL_rid = inAL.rid;
    assign `A2C_HDL_BOUNDARY_DLY inAL_rresp = inAL.rresp;
    assign `A2C_HDL_BOUNDARY_DLY inAL_rlast = inAL.rlast;
    assign `A2C_HDL_BOUNDARY_DLY inAL_ruser = inAL.ruser;
    assign `A2C_HDL_BOUNDARY_DLY inAL_rvalid = inAL.rvalid;
    assign `A2C_HDL_BOUNDARY_DLY inAL.rready = inAL_rready;

    // a2c_axi_write_if.dst
    a2c_axi_write_if #(.addr_t(axiAddrASt), .data_t(axiDataASt), .strb_t(axiStrbASt)) inWF();

    assign `A2C_HDL_BOUNDARY_DLY inWF.awaddr = inWF_awaddr;
    assign `A2C_HDL_BOUNDARY_DLY inWF.awid = inWF_awid;
    assign `A2C_HDL_BOUNDARY_DLY inWF.awlen = inWF_awlen;
    assign `A2C_HDL_BOUNDARY_DLY inWF.awsize = inWF_awsize;
    assign `A2C_HDL_BOUNDARY_DLY inWF.awburst = inWF_awburst;
    assign `A2C_HDL_BOUNDARY_DLY inWF.awuser = inWF_awuser;
    assign `A2C_HDL_BOUNDARY_DLY inWF.awvalid = inWF_awvalid;
    assign `A2C_HDL_BOUNDARY_DLY inWF_awready = inWF.awready;
    assign `A2C_HDL_BOUNDARY_DLY inWF.wdata = inWF_wdata;
    assign `A2C_HDL_BOUNDARY_DLY inWF.wid = inWF_wid;
    assign `A2C_HDL_BOUNDARY_DLY inWF.wstrb = inWF_wstrb;
    assign `A2C_HDL_BOUNDARY_DLY inWF.wlast = inWF_wlast;
    assign `A2C_HDL_BOUNDARY_DLY inWF.wuser = inWF_wuser;
    assign `A2C_HDL_BOUNDARY_DLY inWF.wvalid = inWF_wvalid;
    assign `A2C_HDL_BOUNDARY_DLY inWF_wready = inWF.wready;
    assign `A2C_HDL_BOUNDARY_DLY inWF_bresp = inWF.bresp;
    assign `A2C_HDL_BOUNDARY_DLY inWF_bid = inWF.bid;
    assign `A2C_HDL_BOUNDARY_DLY inWF_buser = inWF.buser;
    assign `A2C_HDL_BOUNDARY_DLY inWF_bvalid = inWF.bvalid;
    assign `A2C_HDL_BOUNDARY_DLY inWF.bready = inWF_bready;

    // a2c_axi_write_if.dst
    a2c_axi_write_if #(.addr_t(axiAddrASt), .data_t(axiDataASt), .strb_t(axiStrbASt)) inWL();

    assign `A2C_HDL_BOUNDARY_DLY inWL.awaddr = inWL_awaddr;
    assign `A2C_HDL_BOUNDARY_DLY inWL.awid = inWL_awid;
    assign `A2C_HDL_BOUNDARY_DLY inWL.awlen = inWL_awlen;
    assign `A2C_HDL_BOUNDARY_DLY inWL.awsize = inWL_awsize;
    assign `A2C_HDL_BOUNDARY_DLY inWL.awburst = inWL_awburst;
    assign `A2C_HDL_BOUNDARY_DLY inWL.awuser = inWL_awuser;
    assign `A2C_HDL_BOUNDARY_DLY inWL.awvalid = inWL_awvalid;
    assign `A2C_HDL_BOUNDARY_DLY inWL_awready = inWL.awready;
    assign `A2C_HDL_BOUNDARY_DLY inWL.wdata = inWL_wdata;
    assign `A2C_HDL_BOUNDARY_DLY inWL.wid = inWL_wid;
    assign `A2C_HDL_BOUNDARY_DLY inWL.wstrb = inWL_wstrb;
    assign `A2C_HDL_BOUNDARY_DLY inWL.wlast = inWL_wlast;
    assign `A2C_HDL_BOUNDARY_DLY inWL.wuser = inWL_wuser;
    assign `A2C_HDL_BOUNDARY_DLY inWL.wvalid = inWL_wvalid;
    assign `A2C_HDL_BOUNDARY_DLY inWL_wready = inWL.wready;
    assign `A2C_HDL_BOUNDARY_DLY inWL_bresp = inWL.bresp;
    assign `A2C_HDL_BOUNDARY_DLY inWL_bid = inWL.bid;
    assign `A2C_HDL_BOUNDARY_DLY inWL_buser = inWL.buser;
    assign `A2C_HDL_BOUNDARY_DLY inWL_bvalid = inWL.bvalid;
    assign `A2C_HDL_BOUNDARY_DLY inWL.bready = inWL_bready;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    mcRcv dut (
        .inRL(inRL), // a2c_rdy_vld_if.dst
        .inRK(inRK), // a2c_rdy_vld_if.dst
        .inSF(inSF), // a2c_axi4_stream_if.dst
        .inSL(inSL), // a2c_axi4_stream_if.dst
        .inSK(inSK), // a2c_axi4_stream_if.dst
        .inAF(inAF), // a2c_axi_read_if.dst
        .inAL(inAL), // a2c_axi_read_if.dst
        .inWF(inWF), // a2c_axi_write_if.dst
        .inWL(inWL), // a2c_axi_write_if.dst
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
    rdy_vld_xcheck inRL_xcheck (.clk(clk), .rst_n(rst_n), .intf(inRL));
    rdy_vld_xcheck inRK_xcheck (.clk(clk), .rst_n(rst_n), .intf(inRK));
    axi4_stream_xcheck #(.CHECK_TUSER(1'b0)) inSF_xcheck (.clk(clk), .rst_n(rst_n), .intf(inSF));
    axi4_stream_xcheck #(.CHECK_TUSER(1'b0)) inSL_xcheck (.clk(clk), .rst_n(rst_n), .intf(inSL));
    axi4_stream_xcheck #(.CHECK_TUSER(1'b0)) inSK_xcheck (.clk(clk), .rst_n(rst_n), .intf(inSK));
    axi_read_xcheck #(.CHECK_ARID(1'b0), .CHECK_ARUSER(1'b0), .CHECK_RID(1'b0), .CHECK_RUSER(1'b0)) inAF_xcheck (.clk(clk), .rst_n(rst_n), .intf(inAF));
    axi_read_xcheck #(.CHECK_ARID(1'b0), .CHECK_ARUSER(1'b0), .CHECK_RID(1'b0), .CHECK_RUSER(1'b0)) inAL_xcheck (.clk(clk), .rst_n(rst_n), .intf(inAL));
    axi_write_xcheck #(.CHECK_AWID(1'b0), .CHECK_AWUSER(1'b0), .CHECK_WID(1'b0), .CHECK_WUSER(1'b0), .CHECK_BID(1'b0), .CHECK_BUSER(1'b0)) inWF_xcheck (.clk(clk), .rst_n(rst_n), .intf(inWF));
    axi_write_xcheck #(.CHECK_AWID(1'b0), .CHECK_AWUSER(1'b0), .CHECK_WID(1'b0), .CHECK_WUSER(1'b0), .CHECK_BID(1'b0), .CHECK_BUSER(1'b0)) inWL_xcheck (.clk(clk), .rst_n(rst_n), .intf(inWL));
    push_ack_xcheck done_xcheck (.clk(clk), .rst_n(rst_n), .intf(done));
    `endif

endmodule : mcRcv_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _MCRCV_HDL_SV_WRAPPER_SV_GUARD_
