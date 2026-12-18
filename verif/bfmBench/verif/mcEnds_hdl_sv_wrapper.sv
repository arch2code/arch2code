`ifndef _MCENDS_HDL_SV_WRAPPER_SV_GUARD_
`define _MCENDS_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=mcEnds
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module mcEnds_hdl_sv_wrapper
    // Generated Import package statement(s)
    import axiTypes_package::*;
    import multicycle_package::*;
    import bfmBenchTypes_package::*;
(
    // a2c_rdy_vld_if.src
    output bit outRL_vld,
    output bit [63:0] outRL_data,
    input bit outRL_rdy,

    // a2c_rdy_vld_if.src
    output bit outRK_vld,
    output bit [63:0] outRK_data,
    input bit outRK_rdy,

    // a2c_axi4_stream_if.src
    output bit outSF_tvalid,
    input bit outSF_tready,
    output bit [63:0] outSF_tdata,
    output bit [7:0] outSF_tstrb,
    output bit [7:0] outSF_tkeep,
    output bit outSF_tlast,
    output bit [3:0] outSF_tid,
    output bit [3:0] outSF_tdest,
    output bit outSF_tuser,

    // a2c_axi4_stream_if.src
    output bit outSL_tvalid,
    input bit outSL_tready,
    output bit [63:0] outSL_tdata,
    output bit [7:0] outSL_tstrb,
    output bit [7:0] outSL_tkeep,
    output bit outSL_tlast,
    output bit [3:0] outSL_tid,
    output bit [3:0] outSL_tdest,
    output bit outSL_tuser,

    // a2c_axi4_stream_if.src
    output bit outSK_tvalid,
    input bit outSK_tready,
    output bit [63:0] outSK_tdata,
    output bit [7:0] outSK_tstrb,
    output bit [7:0] outSK_tkeep,
    output bit outSK_tlast,
    output bit [3:0] outSK_tid,
    output bit [3:0] outSK_tdest,
    output bit outSK_tuser,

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

    // a2c_axi_read_if.src
    output bit [31:0] outAF_araddr,
    output bit [3:0] outAF_arid,
    output bit [7:0] outAF_arlen,
    output bit [2:0] outAF_arsize,
    output bit [1:0] outAF_arburst,
    output bit outAF_aruser,
    output bit outAF_arvalid,
    input bit outAF_arready,
    input bit [31:0] outAF_rdata,
    input bit [3:0] outAF_rid,
    input bit [1:0] outAF_rresp,
    input bit outAF_rlast,
    input bit outAF_ruser,
    input bit outAF_rvalid,
    output bit outAF_rready,

    // a2c_axi_read_if.src
    output bit [31:0] outAL_araddr,
    output bit [3:0] outAL_arid,
    output bit [7:0] outAL_arlen,
    output bit [2:0] outAL_arsize,
    output bit [1:0] outAL_arburst,
    output bit outAL_aruser,
    output bit outAL_arvalid,
    input bit outAL_arready,
    input bit [31:0] outAL_rdata,
    input bit [3:0] outAL_rid,
    input bit [1:0] outAL_rresp,
    input bit outAL_rlast,
    input bit outAL_ruser,
    input bit outAL_rvalid,
    output bit outAL_rready,

    // a2c_axi_write_if.src
    output bit [31:0] outWF_awaddr,
    output bit [3:0] outWF_awid,
    output bit [7:0] outWF_awlen,
    output bit [2:0] outWF_awsize,
    output bit [1:0] outWF_awburst,
    output bit outWF_awuser,
    output bit outWF_awvalid,
    input bit outWF_awready,
    output bit [31:0] outWF_wdata,
    output bit [3:0] outWF_wid,
    output bit [3:0] outWF_wstrb,
    output bit outWF_wlast,
    output bit outWF_wuser,
    output bit outWF_wvalid,
    input bit outWF_wready,
    input bit [1:0] outWF_bresp,
    input bit [3:0] outWF_bid,
    input bit outWF_buser,
    input bit outWF_bvalid,
    output bit outWF_bready,

    // a2c_axi_write_if.src
    output bit [31:0] outWL_awaddr,
    output bit [3:0] outWL_awid,
    output bit [7:0] outWL_awlen,
    output bit [2:0] outWL_awsize,
    output bit [1:0] outWL_awburst,
    output bit outWL_awuser,
    output bit outWL_awvalid,
    input bit outWL_awready,
    output bit [31:0] outWL_wdata,
    output bit [3:0] outWL_wid,
    output bit [3:0] outWL_wstrb,
    output bit outWL_wlast,
    output bit outWL_wuser,
    output bit outWL_wvalid,
    input bit outWL_wready,
    input bit [1:0] outWL_bresp,
    input bit [3:0] outWL_bid,
    input bit outWL_buser,
    input bit outWL_bvalid,
    output bit outWL_bready,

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
    // a2c_rdy_vld_if.src
    a2c_rdy_vld_if #(.data_t(pay64St)) outRL();

    assign `A2C_HDL_BOUNDARY_DLY outRL_vld = outRL.vld;
    assign `A2C_HDL_BOUNDARY_DLY outRL_data = outRL.data;
    assign `A2C_HDL_BOUNDARY_DLY outRL.rdy = outRL_rdy;

    // a2c_rdy_vld_if.src
    a2c_rdy_vld_if #(.data_t(pay64St)) outRK();

    assign `A2C_HDL_BOUNDARY_DLY outRK_vld = outRK.vld;
    assign `A2C_HDL_BOUNDARY_DLY outRK_data = outRK.data;
    assign `A2C_HDL_BOUNDARY_DLY outRK.rdy = outRK_rdy;

    // a2c_axi4_stream_if.src
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(mcIdSt), .tdest_t(mcDestSt)) outSF();

    assign `A2C_HDL_BOUNDARY_DLY outSF_tvalid = outSF.tvalid;
    assign `A2C_HDL_BOUNDARY_DLY outSF.tready = outSF_tready;
    assign `A2C_HDL_BOUNDARY_DLY outSF_tdata = outSF.tdata;
    assign `A2C_HDL_BOUNDARY_DLY outSF_tstrb = outSF.tstrb;
    assign `A2C_HDL_BOUNDARY_DLY outSF_tkeep = outSF.tkeep;
    assign `A2C_HDL_BOUNDARY_DLY outSF_tlast = outSF.tlast;
    assign `A2C_HDL_BOUNDARY_DLY outSF_tid = outSF.tid;
    assign `A2C_HDL_BOUNDARY_DLY outSF_tdest = outSF.tdest;
    assign `A2C_HDL_BOUNDARY_DLY outSF_tuser = outSF.tuser;

    // a2c_axi4_stream_if.src
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(mcIdSt), .tdest_t(mcDestSt)) outSL();

    assign `A2C_HDL_BOUNDARY_DLY outSL_tvalid = outSL.tvalid;
    assign `A2C_HDL_BOUNDARY_DLY outSL.tready = outSL_tready;
    assign `A2C_HDL_BOUNDARY_DLY outSL_tdata = outSL.tdata;
    assign `A2C_HDL_BOUNDARY_DLY outSL_tstrb = outSL.tstrb;
    assign `A2C_HDL_BOUNDARY_DLY outSL_tkeep = outSL.tkeep;
    assign `A2C_HDL_BOUNDARY_DLY outSL_tlast = outSL.tlast;
    assign `A2C_HDL_BOUNDARY_DLY outSL_tid = outSL.tid;
    assign `A2C_HDL_BOUNDARY_DLY outSL_tdest = outSL.tdest;
    assign `A2C_HDL_BOUNDARY_DLY outSL_tuser = outSL.tuser;

    // a2c_axi4_stream_if.src
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(mcIdSt), .tdest_t(mcDestSt)) outSK();

    assign `A2C_HDL_BOUNDARY_DLY outSK_tvalid = outSK.tvalid;
    assign `A2C_HDL_BOUNDARY_DLY outSK.tready = outSK_tready;
    assign `A2C_HDL_BOUNDARY_DLY outSK_tdata = outSK.tdata;
    assign `A2C_HDL_BOUNDARY_DLY outSK_tstrb = outSK.tstrb;
    assign `A2C_HDL_BOUNDARY_DLY outSK_tkeep = outSK.tkeep;
    assign `A2C_HDL_BOUNDARY_DLY outSK_tlast = outSK.tlast;
    assign `A2C_HDL_BOUNDARY_DLY outSK_tid = outSK.tid;
    assign `A2C_HDL_BOUNDARY_DLY outSK_tdest = outSK.tdest;
    assign `A2C_HDL_BOUNDARY_DLY outSK_tuser = outSK.tuser;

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

    // a2c_axi_read_if.src
    a2c_axi_read_if #(.addr_t(axiAddrASt), .data_t(axiDataASt)) outAF();

    assign `A2C_HDL_BOUNDARY_DLY outAF_araddr = outAF.araddr;
    assign `A2C_HDL_BOUNDARY_DLY outAF_arid = outAF.arid;
    assign `A2C_HDL_BOUNDARY_DLY outAF_arlen = outAF.arlen;
    assign `A2C_HDL_BOUNDARY_DLY outAF_arsize = outAF.arsize;
    assign `A2C_HDL_BOUNDARY_DLY outAF_arburst = outAF.arburst;
    assign `A2C_HDL_BOUNDARY_DLY outAF_aruser = outAF.aruser;
    assign `A2C_HDL_BOUNDARY_DLY outAF_arvalid = outAF.arvalid;
    assign `A2C_HDL_BOUNDARY_DLY outAF.arready = outAF_arready;
    assign `A2C_HDL_BOUNDARY_DLY outAF.rdata = outAF_rdata;
    assign `A2C_HDL_BOUNDARY_DLY outAF.rid = outAF_rid;
    assign `A2C_HDL_BOUNDARY_DLY outAF.rresp = outAF_rresp;
    assign `A2C_HDL_BOUNDARY_DLY outAF.rlast = outAF_rlast;
    assign `A2C_HDL_BOUNDARY_DLY outAF.ruser = outAF_ruser;
    assign `A2C_HDL_BOUNDARY_DLY outAF.rvalid = outAF_rvalid;
    assign `A2C_HDL_BOUNDARY_DLY outAF_rready = outAF.rready;

    // a2c_axi_read_if.src
    a2c_axi_read_if #(.addr_t(axiAddrASt), .data_t(axiDataASt)) outAL();

    assign `A2C_HDL_BOUNDARY_DLY outAL_araddr = outAL.araddr;
    assign `A2C_HDL_BOUNDARY_DLY outAL_arid = outAL.arid;
    assign `A2C_HDL_BOUNDARY_DLY outAL_arlen = outAL.arlen;
    assign `A2C_HDL_BOUNDARY_DLY outAL_arsize = outAL.arsize;
    assign `A2C_HDL_BOUNDARY_DLY outAL_arburst = outAL.arburst;
    assign `A2C_HDL_BOUNDARY_DLY outAL_aruser = outAL.aruser;
    assign `A2C_HDL_BOUNDARY_DLY outAL_arvalid = outAL.arvalid;
    assign `A2C_HDL_BOUNDARY_DLY outAL.arready = outAL_arready;
    assign `A2C_HDL_BOUNDARY_DLY outAL.rdata = outAL_rdata;
    assign `A2C_HDL_BOUNDARY_DLY outAL.rid = outAL_rid;
    assign `A2C_HDL_BOUNDARY_DLY outAL.rresp = outAL_rresp;
    assign `A2C_HDL_BOUNDARY_DLY outAL.rlast = outAL_rlast;
    assign `A2C_HDL_BOUNDARY_DLY outAL.ruser = outAL_ruser;
    assign `A2C_HDL_BOUNDARY_DLY outAL.rvalid = outAL_rvalid;
    assign `A2C_HDL_BOUNDARY_DLY outAL_rready = outAL.rready;

    // a2c_axi_write_if.src
    a2c_axi_write_if #(.addr_t(axiAddrASt), .data_t(axiDataASt), .strb_t(axiStrbASt)) outWF();

    assign `A2C_HDL_BOUNDARY_DLY outWF_awaddr = outWF.awaddr;
    assign `A2C_HDL_BOUNDARY_DLY outWF_awid = outWF.awid;
    assign `A2C_HDL_BOUNDARY_DLY outWF_awlen = outWF.awlen;
    assign `A2C_HDL_BOUNDARY_DLY outWF_awsize = outWF.awsize;
    assign `A2C_HDL_BOUNDARY_DLY outWF_awburst = outWF.awburst;
    assign `A2C_HDL_BOUNDARY_DLY outWF_awuser = outWF.awuser;
    assign `A2C_HDL_BOUNDARY_DLY outWF_awvalid = outWF.awvalid;
    assign `A2C_HDL_BOUNDARY_DLY outWF.awready = outWF_awready;
    assign `A2C_HDL_BOUNDARY_DLY outWF_wdata = outWF.wdata;
    assign `A2C_HDL_BOUNDARY_DLY outWF_wid = outWF.wid;
    assign `A2C_HDL_BOUNDARY_DLY outWF_wstrb = outWF.wstrb;
    assign `A2C_HDL_BOUNDARY_DLY outWF_wlast = outWF.wlast;
    assign `A2C_HDL_BOUNDARY_DLY outWF_wuser = outWF.wuser;
    assign `A2C_HDL_BOUNDARY_DLY outWF_wvalid = outWF.wvalid;
    assign `A2C_HDL_BOUNDARY_DLY outWF.wready = outWF_wready;
    assign `A2C_HDL_BOUNDARY_DLY outWF.bresp = outWF_bresp;
    assign `A2C_HDL_BOUNDARY_DLY outWF.bid = outWF_bid;
    assign `A2C_HDL_BOUNDARY_DLY outWF.buser = outWF_buser;
    assign `A2C_HDL_BOUNDARY_DLY outWF.bvalid = outWF_bvalid;
    assign `A2C_HDL_BOUNDARY_DLY outWF_bready = outWF.bready;

    // a2c_axi_write_if.src
    a2c_axi_write_if #(.addr_t(axiAddrASt), .data_t(axiDataASt), .strb_t(axiStrbASt)) outWL();

    assign `A2C_HDL_BOUNDARY_DLY outWL_awaddr = outWL.awaddr;
    assign `A2C_HDL_BOUNDARY_DLY outWL_awid = outWL.awid;
    assign `A2C_HDL_BOUNDARY_DLY outWL_awlen = outWL.awlen;
    assign `A2C_HDL_BOUNDARY_DLY outWL_awsize = outWL.awsize;
    assign `A2C_HDL_BOUNDARY_DLY outWL_awburst = outWL.awburst;
    assign `A2C_HDL_BOUNDARY_DLY outWL_awuser = outWL.awuser;
    assign `A2C_HDL_BOUNDARY_DLY outWL_awvalid = outWL.awvalid;
    assign `A2C_HDL_BOUNDARY_DLY outWL.awready = outWL_awready;
    assign `A2C_HDL_BOUNDARY_DLY outWL_wdata = outWL.wdata;
    assign `A2C_HDL_BOUNDARY_DLY outWL_wid = outWL.wid;
    assign `A2C_HDL_BOUNDARY_DLY outWL_wstrb = outWL.wstrb;
    assign `A2C_HDL_BOUNDARY_DLY outWL_wlast = outWL.wlast;
    assign `A2C_HDL_BOUNDARY_DLY outWL_wuser = outWL.wuser;
    assign `A2C_HDL_BOUNDARY_DLY outWL_wvalid = outWL.wvalid;
    assign `A2C_HDL_BOUNDARY_DLY outWL.wready = outWL_wready;
    assign `A2C_HDL_BOUNDARY_DLY outWL.bresp = outWL_bresp;
    assign `A2C_HDL_BOUNDARY_DLY outWL.bid = outWL_bid;
    assign `A2C_HDL_BOUNDARY_DLY outWL.buser = outWL_buser;
    assign `A2C_HDL_BOUNDARY_DLY outWL.bvalid = outWL_bvalid;
    assign `A2C_HDL_BOUNDARY_DLY outWL_bready = outWL.bready;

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
    a2c_push_ack_if #(.data_t(doneSt)) sndDone();

    assign `A2C_HDL_BOUNDARY_DLY sndDone_push = sndDone.push;
    assign `A2C_HDL_BOUNDARY_DLY sndDone_data = sndDone.data;
    assign `A2C_HDL_BOUNDARY_DLY sndDone.ack = sndDone_ack;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) rcvDone();

    assign `A2C_HDL_BOUNDARY_DLY rcvDone_push = rcvDone.push;
    assign `A2C_HDL_BOUNDARY_DLY rcvDone_data = rcvDone.data;
    assign `A2C_HDL_BOUNDARY_DLY rcvDone.ack = rcvDone_ack;

    mcEnds dut (
        .outRL(outRL), // a2c_rdy_vld_if.src
        .outRK(outRK), // a2c_rdy_vld_if.src
        .outSF(outSF), // a2c_axi4_stream_if.src
        .outSL(outSL), // a2c_axi4_stream_if.src
        .outSK(outSK), // a2c_axi4_stream_if.src
        .inRL(inRL), // a2c_rdy_vld_if.dst
        .inRK(inRK), // a2c_rdy_vld_if.dst
        .inSF(inSF), // a2c_axi4_stream_if.dst
        .inSL(inSL), // a2c_axi4_stream_if.dst
        .inSK(inSK), // a2c_axi4_stream_if.dst
        .outAF(outAF), // a2c_axi_read_if.src
        .outAL(outAL), // a2c_axi_read_if.src
        .outWF(outWF), // a2c_axi_write_if.src
        .outWL(outWL), // a2c_axi_write_if.src
        .inAF(inAF), // a2c_axi_read_if.dst
        .inAL(inAL), // a2c_axi_read_if.dst
        .inWF(inWF), // a2c_axi_write_if.dst
        .inWL(inWL), // a2c_axi_write_if.dst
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
    rdy_vld_xcheck outRL_xcheck (.clk(clk), .rst_n(rst_n), .intf(outRL));
    rdy_vld_xcheck outRK_xcheck (.clk(clk), .rst_n(rst_n), .intf(outRK));
    axi4_stream_xcheck #(.CHECK_TUSER(1'b0)) outSF_xcheck (.clk(clk), .rst_n(rst_n), .intf(outSF));
    axi4_stream_xcheck #(.CHECK_TUSER(1'b0)) outSL_xcheck (.clk(clk), .rst_n(rst_n), .intf(outSL));
    axi4_stream_xcheck #(.CHECK_TUSER(1'b0)) outSK_xcheck (.clk(clk), .rst_n(rst_n), .intf(outSK));
    rdy_vld_xcheck inRL_xcheck (.clk(clk), .rst_n(rst_n), .intf(inRL));
    rdy_vld_xcheck inRK_xcheck (.clk(clk), .rst_n(rst_n), .intf(inRK));
    axi4_stream_xcheck #(.CHECK_TUSER(1'b0)) inSF_xcheck (.clk(clk), .rst_n(rst_n), .intf(inSF));
    axi4_stream_xcheck #(.CHECK_TUSER(1'b0)) inSL_xcheck (.clk(clk), .rst_n(rst_n), .intf(inSL));
    axi4_stream_xcheck #(.CHECK_TUSER(1'b0)) inSK_xcheck (.clk(clk), .rst_n(rst_n), .intf(inSK));
    axi_read_xcheck #(.CHECK_ARID(1'b0), .CHECK_ARUSER(1'b0), .CHECK_RID(1'b0), .CHECK_RUSER(1'b0)) outAF_xcheck (.clk(clk), .rst_n(rst_n), .intf(outAF));
    axi_read_xcheck #(.CHECK_ARID(1'b0), .CHECK_ARUSER(1'b0), .CHECK_RID(1'b0), .CHECK_RUSER(1'b0)) outAL_xcheck (.clk(clk), .rst_n(rst_n), .intf(outAL));
    axi_write_xcheck #(.CHECK_AWID(1'b0), .CHECK_AWUSER(1'b0), .CHECK_WID(1'b0), .CHECK_WUSER(1'b0), .CHECK_BID(1'b0), .CHECK_BUSER(1'b0)) outWF_xcheck (.clk(clk), .rst_n(rst_n), .intf(outWF));
    axi_write_xcheck #(.CHECK_AWID(1'b0), .CHECK_AWUSER(1'b0), .CHECK_WID(1'b0), .CHECK_WUSER(1'b0), .CHECK_BID(1'b0), .CHECK_BUSER(1'b0)) outWL_xcheck (.clk(clk), .rst_n(rst_n), .intf(outWL));
    axi_read_xcheck #(.CHECK_ARID(1'b0), .CHECK_ARUSER(1'b0), .CHECK_RID(1'b0), .CHECK_RUSER(1'b0)) inAF_xcheck (.clk(clk), .rst_n(rst_n), .intf(inAF));
    axi_read_xcheck #(.CHECK_ARID(1'b0), .CHECK_ARUSER(1'b0), .CHECK_RID(1'b0), .CHECK_RUSER(1'b0)) inAL_xcheck (.clk(clk), .rst_n(rst_n), .intf(inAL));
    axi_write_xcheck #(.CHECK_AWID(1'b0), .CHECK_AWUSER(1'b0), .CHECK_WID(1'b0), .CHECK_WUSER(1'b0), .CHECK_BID(1'b0), .CHECK_BUSER(1'b0)) inWF_xcheck (.clk(clk), .rst_n(rst_n), .intf(inWF));
    axi_write_xcheck #(.CHECK_AWID(1'b0), .CHECK_AWUSER(1'b0), .CHECK_WID(1'b0), .CHECK_WUSER(1'b0), .CHECK_BID(1'b0), .CHECK_BUSER(1'b0)) inWL_xcheck (.clk(clk), .rst_n(rst_n), .intf(inWL));
    push_ack_xcheck sndDone_xcheck (.clk(clk), .rst_n(rst_n), .intf(sndDone));
    push_ack_xcheck rcvDone_xcheck (.clk(clk), .rst_n(rst_n), .intf(rcvDone));
    `endif

endmodule : mcEnds_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _MCENDS_HDL_SV_WRAPPER_SV_GUARD_
