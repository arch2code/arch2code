`ifndef _MCSND_HDL_SV_WRAPPER_SV_GUARD_
`define _MCSND_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=mcSnd
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module mcSnd_hdl_sv_wrapper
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

    // a2c_push_ack_if.src
    output bit done_push,
    output bit [1:0] done_data,
    input bit done_ack,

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

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    mcSnd dut (
        .outRL(outRL), // a2c_rdy_vld_if.src
        .outRK(outRK), // a2c_rdy_vld_if.src
        .outSF(outSF), // a2c_axi4_stream_if.src
        .outSL(outSL), // a2c_axi4_stream_if.src
        .outSK(outSK), // a2c_axi4_stream_if.src
        .outAF(outAF), // a2c_axi_read_if.src
        .outAL(outAL), // a2c_axi_read_if.src
        .outWF(outWF), // a2c_axi_write_if.src
        .outWL(outWL), // a2c_axi_write_if.src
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
    rdy_vld_xcheck outRL_xcheck (.clk(clk), .rst_n(rst_n), .intf(outRL));
    rdy_vld_xcheck outRK_xcheck (.clk(clk), .rst_n(rst_n), .intf(outRK));
    axi4_stream_xcheck #(.CHECK_TUSER(1'b0)) outSF_xcheck (.clk(clk), .rst_n(rst_n), .intf(outSF));
    axi4_stream_xcheck #(.CHECK_TUSER(1'b0)) outSL_xcheck (.clk(clk), .rst_n(rst_n), .intf(outSL));
    axi4_stream_xcheck #(.CHECK_TUSER(1'b0)) outSK_xcheck (.clk(clk), .rst_n(rst_n), .intf(outSK));
    axi_read_xcheck #(.CHECK_ARID(1'b0), .CHECK_ARUSER(1'b0), .CHECK_RID(1'b0), .CHECK_RUSER(1'b0)) outAF_xcheck (.clk(clk), .rst_n(rst_n), .intf(outAF));
    axi_read_xcheck #(.CHECK_ARID(1'b0), .CHECK_ARUSER(1'b0), .CHECK_RID(1'b0), .CHECK_RUSER(1'b0)) outAL_xcheck (.clk(clk), .rst_n(rst_n), .intf(outAL));
    axi_write_xcheck #(.CHECK_AWID(1'b0), .CHECK_AWUSER(1'b0), .CHECK_WID(1'b0), .CHECK_WUSER(1'b0), .CHECK_BID(1'b0), .CHECK_BUSER(1'b0)) outWF_xcheck (.clk(clk), .rst_n(rst_n), .intf(outWF));
    axi_write_xcheck #(.CHECK_AWID(1'b0), .CHECK_AWUSER(1'b0), .CHECK_WID(1'b0), .CHECK_WUSER(1'b0), .CHECK_BID(1'b0), .CHECK_BUSER(1'b0)) outWL_xcheck (.clk(clk), .rst_n(rst_n), .intf(outWL));
    push_ack_xcheck done_xcheck (.clk(clk), .rst_n(rst_n), .intf(done));
    `endif

endmodule : mcSnd_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _MCSND_HDL_SV_WRAPPER_SV_GUARD_
