// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiWriteRelay
// GENERATED_CODE_BEGIN --template=uvmTb --section=header

`timescale 1ns/1ps

module axiWriteRelay_uvm_tb
    import uvm_pkg::*;
    import axiWriteRelay_uvm_test_pkg::*;

// GENERATED_CODE_END

// further package imports here

// GENERATED_CODE_BEGIN --template=uvmTb --section=body

(
    // axi_write_if.dst on the DUT
    output bit [$bits(axiTypes_package::axiAddrASt)-1:0] inA_awaddr,
    output bit [3:0] inA_awid,
    output bit [7:0] inA_awlen,
    output bit [2:0] inA_awsize,
    output bit [1:0] inA_awburst,
    output bit inA_awuser,
    output bit inA_awvalid,
    input  bit inA_awready,
    output bit [$bits(axiTypes_package::axiDataASt)-1:0] inA_wdata,
    output bit [3:0] inA_wid,
    output bit [$bits(axiTypes_package::axiStrbASt)-1:0] inA_wstrb,
    output bit inA_wlast,
    output bit inA_wuser,
    output bit inA_wvalid,
    input  bit inA_wready,
    input  bit [1:0] inA_bresp,
    input  bit [3:0] inA_bid,
    input  bit inA_buser,
    input  bit inA_bvalid,
    output bit inA_bready,

    // axi_write_if.dst on the DUT
    output bit [$bits(axiTypes_package::axiAddrBSt)-1:0] inB_awaddr,
    output bit [$bits(axiTypes_package::axiIdB2T)-1:0] inB_awid,
    output bit [7:0] inB_awlen,
    output bit [2:0] inB_awsize,
    output bit [1:0] inB_awburst,
    output bit [$bits(axiTypes_package::axiUser5St)-1:0] inB_awuser,
    output bit inB_awvalid,
    input  bit inB_awready,
    output bit [$bits(axiTypes_package::axiDataBSt)-1:0] inB_wdata,
    output bit [$bits(axiTypes_package::axiIdB2T)-1:0] inB_wid,
    output bit [$bits(axiTypes_package::axiStrbBSt)-1:0] inB_wstrb,
    output bit inB_wlast,
    output bit [$bits(axiTypes_package::axiUser3St)-1:0] inB_wuser,
    output bit inB_wvalid,
    input  bit inB_wready,
    input  bit [1:0] inB_bresp,
    input  bit [$bits(axiTypes_package::axiIdB2T)-1:0] inB_bid,
    input  bit [$bits(axiTypes_package::axiUser3St)-1:0] inB_buser,
    input  bit inB_bvalid,
    output bit inB_bready,

    // axi_write_if.src on the DUT
    input  bit [$bits(axiTypes_package::axiAddrASt)-1:0] outA_awaddr,
    input  bit [3:0] outA_awid,
    input  bit [7:0] outA_awlen,
    input  bit [2:0] outA_awsize,
    input  bit [1:0] outA_awburst,
    input  bit outA_awuser,
    input  bit outA_awvalid,
    output bit outA_awready,
    input  bit [$bits(axiTypes_package::axiDataASt)-1:0] outA_wdata,
    input  bit [3:0] outA_wid,
    input  bit [$bits(axiTypes_package::axiStrbASt)-1:0] outA_wstrb,
    input  bit outA_wlast,
    input  bit outA_wuser,
    input  bit outA_wvalid,
    output bit outA_wready,
    output bit [1:0] outA_bresp,
    output bit [3:0] outA_bid,
    output bit outA_buser,
    output bit outA_bvalid,
    input  bit outA_bready,

    // axi_write_if.src on the DUT
    input  bit [$bits(axiTypes_package::axiAddrBSt)-1:0] outB_awaddr,
    input  bit [$bits(axiTypes_package::axiIdB2T)-1:0] outB_awid,
    input  bit [7:0] outB_awlen,
    input  bit [2:0] outB_awsize,
    input  bit [1:0] outB_awburst,
    input  bit [$bits(axiTypes_package::axiUser5St)-1:0] outB_awuser,
    input  bit outB_awvalid,
    output bit outB_awready,
    input  bit [$bits(axiTypes_package::axiDataBSt)-1:0] outB_wdata,
    input  bit [$bits(axiTypes_package::axiIdB2T)-1:0] outB_wid,
    input  bit [$bits(axiTypes_package::axiStrbBSt)-1:0] outB_wstrb,
    input  bit outB_wlast,
    input  bit [$bits(axiTypes_package::axiUser3St)-1:0] outB_wuser,
    input  bit outB_wvalid,
    output bit outB_wready,
    output bit [1:0] outB_bresp,
    output bit [$bits(axiTypes_package::axiIdB2T)-1:0] outB_bid,
    output bit [$bits(axiTypes_package::axiUser3St)-1:0] outB_buser,
    output bit outB_bvalid,
    input  bit outB_bready,

    input clk,
    input rst_n,

    // completion, read by the SystemC side
    output bit uvm_done,
    output bit [31:0] uvm_errors,
    output bit rtl_dut,
    output bit model_dut,
    output bit uvm_reset_req
);

    axi_write_if #(.addr_t(axiTypes_package::axiAddrASt), .data_t(axiTypes_package::axiDataASt), .strb_t(axiTypes_package::axiStrbASt)) inA();
    axi_write_if #(.addr_t(axiTypes_package::axiAddrBSt), .data_t(axiTypes_package::axiDataBSt), .strb_t(axiTypes_package::axiStrbBSt), .awuser_t(axiTypes_package::axiUser5St), .wuser_t(axiTypes_package::axiUser3St), .buser_t(axiTypes_package::axiUser3St), .id_t(axiTypes_package::axiIdB2T)) inB();
    axi_write_if #(.addr_t(axiTypes_package::axiAddrASt), .data_t(axiTypes_package::axiDataASt), .strb_t(axiTypes_package::axiStrbASt)) outA();
    axi_write_if #(.addr_t(axiTypes_package::axiAddrBSt), .data_t(axiTypes_package::axiDataBSt), .strb_t(axiTypes_package::axiStrbBSt), .awuser_t(axiTypes_package::axiUser5St), .wuser_t(axiTypes_package::axiUser3St), .buser_t(axiTypes_package::axiUser3St), .id_t(axiTypes_package::axiIdB2T)) outB();
    a2c_clk_if clk_if(.clk(clk), .rst_n(rst_n));

`ifdef A2C_UVM_BOTH_DUT
    axi_write_if #(.addr_t(axiTypes_package::axiAddrASt), .data_t(axiTypes_package::axiDataASt), .strb_t(axiTypes_package::axiStrbASt)) inA_model();
    axi_write_if #(.addr_t(axiTypes_package::axiAddrBSt), .data_t(axiTypes_package::axiDataBSt), .strb_t(axiTypes_package::axiStrbBSt), .awuser_t(axiTypes_package::axiUser5St), .wuser_t(axiTypes_package::axiUser3St), .buser_t(axiTypes_package::axiUser3St), .id_t(axiTypes_package::axiIdB2T)) inB_model();
    axi_write_if #(.addr_t(axiTypes_package::axiAddrASt), .data_t(axiTypes_package::axiDataASt), .strb_t(axiTypes_package::axiStrbASt)) outA_model();
    axi_write_if #(.addr_t(axiTypes_package::axiAddrBSt), .data_t(axiTypes_package::axiDataBSt), .strb_t(axiTypes_package::axiStrbBSt), .awuser_t(axiTypes_package::axiUser5St), .wuser_t(axiTypes_package::axiUser3St), .buser_t(axiTypes_package::axiUser3St), .id_t(axiTypes_package::axiIdB2T)) outB_model();

    axiWriteRelay_hdl_sv_wrapper dut (
        .inA_awaddr(inA.awaddr),
        .inA_awid(inA.awid),
        .inA_awlen(inA.awlen),
        .inA_awsize(inA.awsize),
        .inA_awburst(inA.awburst),
        .inA_awuser(inA.awuser),
        .inA_awvalid(inA.awvalid),
        .inA_awready(inA.awready),
        .inA_wdata(inA.wdata),
        .inA_wid(inA.wid),
        .inA_wstrb(inA.wstrb),
        .inA_wlast(inA.wlast),
        .inA_wuser(inA.wuser),
        .inA_wvalid(inA.wvalid),
        .inA_wready(inA.wready),
        .inA_bresp(inA.bresp),
        .inA_bid(inA.bid),
        .inA_buser(inA.buser),
        .inA_bvalid(inA.bvalid),
        .inA_bready(inA.bready),
        .inB_awaddr(inB.awaddr),
        .inB_awid(inB.awid),
        .inB_awlen(inB.awlen),
        .inB_awsize(inB.awsize),
        .inB_awburst(inB.awburst),
        .inB_awuser(inB.awuser),
        .inB_awvalid(inB.awvalid),
        .inB_awready(inB.awready),
        .inB_wdata(inB.wdata),
        .inB_wid(inB.wid),
        .inB_wstrb(inB.wstrb),
        .inB_wlast(inB.wlast),
        .inB_wuser(inB.wuser),
        .inB_wvalid(inB.wvalid),
        .inB_wready(inB.wready),
        .inB_bresp(inB.bresp),
        .inB_bid(inB.bid),
        .inB_buser(inB.buser),
        .inB_bvalid(inB.bvalid),
        .inB_bready(inB.bready),
        .outA_awaddr(outA.awaddr),
        .outA_awid(outA.awid),
        .outA_awlen(outA.awlen),
        .outA_awsize(outA.awsize),
        .outA_awburst(outA.awburst),
        .outA_awuser(outA.awuser),
        .outA_awvalid(outA.awvalid),
        .outA_awready(outA.awready),
        .outA_wdata(outA.wdata),
        .outA_wid(outA.wid),
        .outA_wstrb(outA.wstrb),
        .outA_wlast(outA.wlast),
        .outA_wuser(outA.wuser),
        .outA_wvalid(outA.wvalid),
        .outA_wready(outA.wready),
        .outA_bresp(outA.bresp),
        .outA_bid(outA.bid),
        .outA_buser(outA.buser),
        .outA_bvalid(outA.bvalid),
        .outA_bready(outA.bready),
        .outB_awaddr(outB.awaddr),
        .outB_awid(outB.awid),
        .outB_awlen(outB.awlen),
        .outB_awsize(outB.awsize),
        .outB_awburst(outB.awburst),
        .outB_awuser(outB.awuser),
        .outB_awvalid(outB.awvalid),
        .outB_awready(outB.awready),
        .outB_wdata(outB.wdata),
        .outB_wid(outB.wid),
        .outB_wstrb(outB.wstrb),
        .outB_wlast(outB.wlast),
        .outB_wuser(outB.wuser),
        .outB_wvalid(outB.wvalid),
        .outB_wready(outB.wready),
        .outB_bresp(outB.bresp),
        .outB_bid(outB.bid),
        .outB_buser(outB.buser),
        .outB_bvalid(outB.bvalid),
        .outB_bready(outB.bready),
        .clk(clk),
        .rst_n(rst_n)
    );

    assign inA_awaddr = inA_model.awaddr;
    assign inA_awid = inA_model.awid;
    assign inA_awlen = inA_model.awlen;
    assign inA_awsize = inA_model.awsize;
    assign inA_awburst = inA_model.awburst;
    assign inA_awuser = inA_model.awuser;
    assign inA_awvalid = inA_model.awvalid;
    assign inA_model.awready = inA_awready;
    assign inA_wdata = inA_model.wdata;
    assign inA_wid = inA_model.wid;
    assign inA_wstrb = inA_model.wstrb;
    assign inA_wlast = inA_model.wlast;
    assign inA_wuser = inA_model.wuser;
    assign inA_wvalid = inA_model.wvalid;
    assign inA_model.wready = inA_wready;
    assign inA_model.bresp = inA_bresp;
    assign inA_model.bid = inA_bid;
    assign inA_model.buser = inA_buser;
    assign inA_model.bvalid = inA_bvalid;
    assign inA_bready = inA_model.bready;
    assign inB_awaddr = inB_model.awaddr;
    assign inB_awid = inB_model.awid;
    assign inB_awlen = inB_model.awlen;
    assign inB_awsize = inB_model.awsize;
    assign inB_awburst = inB_model.awburst;
    assign inB_awuser = inB_model.awuser;
    assign inB_awvalid = inB_model.awvalid;
    assign inB_model.awready = inB_awready;
    assign inB_wdata = inB_model.wdata;
    assign inB_wid = inB_model.wid;
    assign inB_wstrb = inB_model.wstrb;
    assign inB_wlast = inB_model.wlast;
    assign inB_wuser = inB_model.wuser;
    assign inB_wvalid = inB_model.wvalid;
    assign inB_model.wready = inB_wready;
    assign inB_model.bresp = inB_bresp;
    assign inB_model.bid = inB_bid;
    assign inB_model.buser = inB_buser;
    assign inB_model.bvalid = inB_bvalid;
    assign inB_bready = inB_model.bready;
    assign outA_model.awaddr = outA_awaddr;
    assign outA_model.awid = outA_awid;
    assign outA_model.awlen = outA_awlen;
    assign outA_model.awsize = outA_awsize;
    assign outA_model.awburst = outA_awburst;
    assign outA_model.awuser = outA_awuser;
    assign outA_model.awvalid = outA_awvalid;
    assign outA_awready = outA_model.awready;
    assign outA_model.wdata = outA_wdata;
    assign outA_model.wid = outA_wid;
    assign outA_model.wstrb = outA_wstrb;
    assign outA_model.wlast = outA_wlast;
    assign outA_model.wuser = outA_wuser;
    assign outA_model.wvalid = outA_wvalid;
    assign outA_wready = outA_model.wready;
    assign outA_bresp = outA_model.bresp;
    assign outA_bid = outA_model.bid;
    assign outA_buser = outA_model.buser;
    assign outA_bvalid = outA_model.bvalid;
    assign outA_model.bready = outA_bready;
    assign outB_model.awaddr = outB_awaddr;
    assign outB_model.awid = outB_awid;
    assign outB_model.awlen = outB_awlen;
    assign outB_model.awsize = outB_awsize;
    assign outB_model.awburst = outB_awburst;
    assign outB_model.awuser = outB_awuser;
    assign outB_model.awvalid = outB_awvalid;
    assign outB_awready = outB_model.awready;
    assign outB_model.wdata = outB_wdata;
    assign outB_model.wid = outB_wid;
    assign outB_model.wstrb = outB_wstrb;
    assign outB_model.wlast = outB_wlast;
    assign outB_model.wuser = outB_wuser;
    assign outB_model.wvalid = outB_wvalid;
    assign outB_wready = outB_model.wready;
    assign outB_bresp = outB_model.bresp;
    assign outB_bid = outB_model.bid;
    assign outB_buser = outB_model.buser;
    assign outB_bvalid = outB_model.bvalid;
    assign outB_model.bready = outB_bready;
    assign rtl_dut = 1'b1;
    assign model_dut = 1'b1;
    assign uvm_reset_req = 1'b0;
`elsif A2C_UVM_RTL_DUT
    axiWriteRelay_hdl_sv_wrapper dut (
        .inA_awaddr(inA.awaddr),
        .inA_awid(inA.awid),
        .inA_awlen(inA.awlen),
        .inA_awsize(inA.awsize),
        .inA_awburst(inA.awburst),
        .inA_awuser(inA.awuser),
        .inA_awvalid(inA.awvalid),
        .inA_awready(inA.awready),
        .inA_wdata(inA.wdata),
        .inA_wid(inA.wid),
        .inA_wstrb(inA.wstrb),
        .inA_wlast(inA.wlast),
        .inA_wuser(inA.wuser),
        .inA_wvalid(inA.wvalid),
        .inA_wready(inA.wready),
        .inA_bresp(inA.bresp),
        .inA_bid(inA.bid),
        .inA_buser(inA.buser),
        .inA_bvalid(inA.bvalid),
        .inA_bready(inA.bready),
        .inB_awaddr(inB.awaddr),
        .inB_awid(inB.awid),
        .inB_awlen(inB.awlen),
        .inB_awsize(inB.awsize),
        .inB_awburst(inB.awburst),
        .inB_awuser(inB.awuser),
        .inB_awvalid(inB.awvalid),
        .inB_awready(inB.awready),
        .inB_wdata(inB.wdata),
        .inB_wid(inB.wid),
        .inB_wstrb(inB.wstrb),
        .inB_wlast(inB.wlast),
        .inB_wuser(inB.wuser),
        .inB_wvalid(inB.wvalid),
        .inB_wready(inB.wready),
        .inB_bresp(inB.bresp),
        .inB_bid(inB.bid),
        .inB_buser(inB.buser),
        .inB_bvalid(inB.bvalid),
        .inB_bready(inB.bready),
        .outA_awaddr(outA.awaddr),
        .outA_awid(outA.awid),
        .outA_awlen(outA.awlen),
        .outA_awsize(outA.awsize),
        .outA_awburst(outA.awburst),
        .outA_awuser(outA.awuser),
        .outA_awvalid(outA.awvalid),
        .outA_awready(outA.awready),
        .outA_wdata(outA.wdata),
        .outA_wid(outA.wid),
        .outA_wstrb(outA.wstrb),
        .outA_wlast(outA.wlast),
        .outA_wuser(outA.wuser),
        .outA_wvalid(outA.wvalid),
        .outA_wready(outA.wready),
        .outA_bresp(outA.bresp),
        .outA_bid(outA.bid),
        .outA_buser(outA.buser),
        .outA_bvalid(outA.bvalid),
        .outA_bready(outA.bready),
        .outB_awaddr(outB.awaddr),
        .outB_awid(outB.awid),
        .outB_awlen(outB.awlen),
        .outB_awsize(outB.awsize),
        .outB_awburst(outB.awburst),
        .outB_awuser(outB.awuser),
        .outB_awvalid(outB.awvalid),
        .outB_awready(outB.awready),
        .outB_wdata(outB.wdata),
        .outB_wid(outB.wid),
        .outB_wstrb(outB.wstrb),
        .outB_wlast(outB.wlast),
        .outB_wuser(outB.wuser),
        .outB_wvalid(outB.wvalid),
        .outB_wready(outB.wready),
        .outB_bresp(outB.bresp),
        .outB_bid(outB.bid),
        .outB_buser(outB.buser),
        .outB_bvalid(outB.bvalid),
        .outB_bready(outB.bready),
        .clk(clk),
        .rst_n(rst_n)
    );

    assign inA_awaddr = '0;
    assign inA_awid = '0;
    assign inA_awlen = '0;
    assign inA_awsize = '0;
    assign inA_awburst = '0;
    assign inA_awuser = 1'b0;
    assign inA_awvalid = 1'b0;
    assign inA_wdata = '0;
    assign inA_wid = '0;
    assign inA_wstrb = '0;
    assign inA_wlast = 1'b0;
    assign inA_wuser = 1'b0;
    assign inA_wvalid = 1'b0;
    assign inA_bready = 1'b0;
    assign inB_awaddr = '0;
    assign inB_awid = '0;
    assign inB_awlen = '0;
    assign inB_awsize = '0;
    assign inB_awburst = '0;
    assign inB_awuser = '0;
    assign inB_awvalid = 1'b0;
    assign inB_wdata = '0;
    assign inB_wid = '0;
    assign inB_wstrb = '0;
    assign inB_wlast = 1'b0;
    assign inB_wuser = '0;
    assign inB_wvalid = 1'b0;
    assign inB_bready = 1'b0;
    assign outA_awready = 1'b0;
    assign outA_wready = 1'b0;
    assign outA_bresp = '0;
    assign outA_bid = '0;
    assign outA_buser = 1'b0;
    assign outA_bvalid = 1'b0;
    assign outB_awready = 1'b0;
    assign outB_wready = 1'b0;
    assign outB_bresp = '0;
    assign outB_bid = '0;
    assign outB_buser = '0;
    assign outB_bvalid = 1'b0;
    assign rtl_dut = 1'b1;
    assign model_dut = 1'b0;
    assign uvm_reset_req = clk_if.reset_request;
`else
    assign inA_awaddr = inA.awaddr;
    assign inA_awid = inA.awid;
    assign inA_awlen = inA.awlen;
    assign inA_awsize = inA.awsize;
    assign inA_awburst = inA.awburst;
    assign inA_awuser = inA.awuser;
    assign inA_awvalid = inA.awvalid;
    assign inA.awready = inA_awready;
    assign inA_wdata = inA.wdata;
    assign inA_wid = inA.wid;
    assign inA_wstrb = inA.wstrb;
    assign inA_wlast = inA.wlast;
    assign inA_wuser = inA.wuser;
    assign inA_wvalid = inA.wvalid;
    assign inA.wready = inA_wready;
    assign inA.bresp = inA_bresp;
    assign inA.bid = inA_bid;
    assign inA.buser = inA_buser;
    assign inA.bvalid = inA_bvalid;
    assign inA_bready = inA.bready;
    assign inB_awaddr = inB.awaddr;
    assign inB_awid = inB.awid;
    assign inB_awlen = inB.awlen;
    assign inB_awsize = inB.awsize;
    assign inB_awburst = inB.awburst;
    assign inB_awuser = inB.awuser;
    assign inB_awvalid = inB.awvalid;
    assign inB.awready = inB_awready;
    assign inB_wdata = inB.wdata;
    assign inB_wid = inB.wid;
    assign inB_wstrb = inB.wstrb;
    assign inB_wlast = inB.wlast;
    assign inB_wuser = inB.wuser;
    assign inB_wvalid = inB.wvalid;
    assign inB.wready = inB_wready;
    assign inB.bresp = inB_bresp;
    assign inB.bid = inB_bid;
    assign inB.buser = inB_buser;
    assign inB.bvalid = inB_bvalid;
    assign inB_bready = inB.bready;
    assign outA.awaddr = outA_awaddr;
    assign outA.awid = outA_awid;
    assign outA.awlen = outA_awlen;
    assign outA.awsize = outA_awsize;
    assign outA.awburst = outA_awburst;
    assign outA.awuser = outA_awuser;
    assign outA.awvalid = outA_awvalid;
    assign outA_awready = outA.awready;
    assign outA.wdata = outA_wdata;
    assign outA.wid = outA_wid;
    assign outA.wstrb = outA_wstrb;
    assign outA.wlast = outA_wlast;
    assign outA.wuser = outA_wuser;
    assign outA.wvalid = outA_wvalid;
    assign outA_wready = outA.wready;
    assign outA_bresp = outA.bresp;
    assign outA_bid = outA.bid;
    assign outA_buser = outA.buser;
    assign outA_bvalid = outA.bvalid;
    assign outA.bready = outA_bready;
    assign outB.awaddr = outB_awaddr;
    assign outB.awid = outB_awid;
    assign outB.awlen = outB_awlen;
    assign outB.awsize = outB_awsize;
    assign outB.awburst = outB_awburst;
    assign outB.awuser = outB_awuser;
    assign outB.awvalid = outB_awvalid;
    assign outB_awready = outB.awready;
    assign outB.wdata = outB_wdata;
    assign outB.wid = outB_wid;
    assign outB.wstrb = outB_wstrb;
    assign outB.wlast = outB_wlast;
    assign outB.wuser = outB_wuser;
    assign outB.wvalid = outB_wvalid;
    assign outB_wready = outB.wready;
    assign outB_bresp = outB.bresp;
    assign outB_bid = outB.bid;
    assign outB_buser = outB.buser;
    assign outB_bvalid = outB.bvalid;
    assign outB.bready = outB_bready;
    assign rtl_dut = 1'b0;
    assign model_dut = 1'b1;
    assign uvm_reset_req = 1'b0;
`endif

    // Each SystemC BFM contract break, such as a model that stalls a
    // backpressure: false producer, becomes an A2C_BFM_CONTRACT UVM_ERROR,
    // which a test can expect with a report catcher (a2c_expected_error).
    // On a lane that also has a monitor, one fault can raise both the
    // monitor's A2C_STALL or A2C_HOLD and A2C_BFM_CONTRACT.
    // UVM owns the verdict on every break, also on one that fails a run
    // outside UVM. SystemC fails the run on any break still queued when
    // run_test() returns.
    import "DPI-C" function string a2c_bfm_contract_break();
    bit bfm_breaks_open = 1'b1;
    always @(negedge clk) begin
        string bfm_break;
        if (bfm_breaks_open) begin
            for (bfm_break = a2c_bfm_contract_break(); bfm_break != ""; bfm_break = a2c_bfm_contract_break()) begin
                uvm_report_error("A2C_BFM_CONTRACT", bfm_break, UVM_NONE);
            end
        end
    end

`ifdef VCS_DEBUG
    // +fsdbTrace dumps this module, the whole SV testbench, or the scope
    // +a2c_waves_scope names. The variable is at module scope, so %m names
    // this module and not the initial block.
    string a2c_waves_scope;
    initial if ($test$plusargs("fsdbTrace")) begin
        if (!$value$plusargs("a2c_waves_scope=%s", a2c_waves_scope)) a2c_waves_scope = $sformatf("%m");
        $display("A2C_WAVES: dumping %s", a2c_waves_scope);
        $fsdbDumpvars(0, "instance=", a2c_waves_scope, "+all");
    end
`endif

    // run_test() returns after the report phase because finish_on_completion
    // is off, and SystemC ends the simulation through its end-of-test vote.
    // A UVM_FATAL calls $finish inside run_test(), so uvm_done stays low and
    // the SystemC side fails the run.
    initial begin
        uvm_report_server srv;
        uvm_done = 1'b0;
        uvm_errors = '0;
        uvm_config_db#(axiWriteRelay_uvm_pkg::inA_vif_t)::set(null, "uvm_test_top.*", "inA", inA);
        uvm_config_db#(axiWriteRelay_uvm_pkg::inB_vif_t)::set(null, "uvm_test_top.*", "inB", inB);
        uvm_config_db#(axiWriteRelay_uvm_pkg::outA_vif_t)::set(null, "uvm_test_top.*", "outA", outA);
        uvm_config_db#(axiWriteRelay_uvm_pkg::outB_vif_t)::set(null, "uvm_test_top.*", "outB", outB);
        uvm_config_db#(virtual a2c_clk_if)::set(null, "uvm_test_top.*", "clk", clk_if);
`ifdef A2C_UVM_BOTH_DUT
        uvm_config_db#(axiWriteRelay_uvm_pkg::inA_vif_t)::set(null, "uvm_test_top.*", "inA_model", inA_model);
        uvm_config_db#(axiWriteRelay_uvm_pkg::inB_vif_t)::set(null, "uvm_test_top.*", "inB_model", inB_model);
        uvm_config_db#(axiWriteRelay_uvm_pkg::outA_vif_t)::set(null, "uvm_test_top.*", "outA_model", outA_model);
        uvm_config_db#(axiWriteRelay_uvm_pkg::outB_vif_t)::set(null, "uvm_test_top.*", "outB_model", outB_model);
        uvm_config_db#(bit)::set(null, "uvm_test_top.*", "a2c_dual_dut", 1'b1);
`else
        uvm_config_db#(bit)::set(null, "uvm_test_top.*", "a2c_dual_dut", 1'b0);
`endif
`ifdef A2C_UVM_BOTH_DUT
        uvm_config_db#(bit)::set(null, "uvm_test_top.*", "a2c_model_dut", 1'b0);
`elsif A2C_UVM_RTL_DUT
        uvm_config_db#(bit)::set(null, "uvm_test_top.*", "a2c_model_dut", 1'b0);
`else
        uvm_config_db#(bit)::set(null, "uvm_test_top.*", "a2c_model_dut", 1'b1);
`endif
        uvm_root::get().finish_on_completion = 0;
        run_test();
        bfm_breaks_open = 1'b0;
        srv = uvm_report_server::get_server();
        uvm_errors = srv.get_severity_count(UVM_ERROR) + srv.get_severity_count(UVM_FATAL);
        @(posedge clk);
        uvm_done = 1'b1;
    end

// GENERATED_CODE_END

// user module body here

// GENERATED_CODE_BEGIN --template=uvmTb --section=footer

endmodule : axiWriteRelay_uvm_tb

// GENERATED_CODE_END
