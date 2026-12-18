`ifndef _AXIREADSND_HDL_SV_WRAPPER_SV_GUARD_
`define _AXIREADSND_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=axiReadSnd
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module axiReadSnd_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
    import axiTypes_package::*;
(
    // a2c_axi_read_if.src
    output bit [31:0] outA_araddr,
    output bit [3:0] outA_arid,
    output bit [7:0] outA_arlen,
    output bit [2:0] outA_arsize,
    output bit [1:0] outA_arburst,
    output bit outA_aruser,
    output bit outA_arvalid,
    input bit outA_arready,
    input bit [31:0] outA_rdata,
    input bit [3:0] outA_rid,
    input bit [1:0] outA_rresp,
    input bit outA_rlast,
    input bit outA_ruser,
    input bit outA_rvalid,
    output bit outA_rready,

    // a2c_axi_read_if.src
    output bit [39:0] outB_araddr,
    output bit [1:0] outB_arid,
    output bit [7:0] outB_arlen,
    output bit [2:0] outB_arsize,
    output bit [1:0] outB_arburst,
    output bit [4:0] outB_aruser,
    output bit outB_arvalid,
    input bit outB_arready,
    input bit [127:0] outB_rdata,
    input bit [1:0] outB_rid,
    input bit [1:0] outB_rresp,
    input bit outB_rlast,
    input bit [2:0] outB_ruser,
    input bit outB_rvalid,
    output bit outB_rready,

    // a2c_push_ack_if.src
    output bit done_push,
    output bit [1:0] done_data,
    input bit done_ack,

    input clk,
    input rst_n
);
    // a2c_axi_read_if.src
    a2c_axi_read_if #(.addr_t(axiAddrASt), .data_t(axiDataASt)) outA();

    assign `A2C_HDL_BOUNDARY_DLY outA_araddr = outA.araddr;
    assign `A2C_HDL_BOUNDARY_DLY outA_arid = outA.arid;
    assign `A2C_HDL_BOUNDARY_DLY outA_arlen = outA.arlen;
    assign `A2C_HDL_BOUNDARY_DLY outA_arsize = outA.arsize;
    assign `A2C_HDL_BOUNDARY_DLY outA_arburst = outA.arburst;
    assign `A2C_HDL_BOUNDARY_DLY outA_aruser = outA.aruser;
    assign `A2C_HDL_BOUNDARY_DLY outA_arvalid = outA.arvalid;
    assign `A2C_HDL_BOUNDARY_DLY outA.arready = outA_arready;
    assign `A2C_HDL_BOUNDARY_DLY outA.rdata = outA_rdata;
    assign `A2C_HDL_BOUNDARY_DLY outA.rid = outA_rid;
    assign `A2C_HDL_BOUNDARY_DLY outA.rresp = outA_rresp;
    assign `A2C_HDL_BOUNDARY_DLY outA.rlast = outA_rlast;
    assign `A2C_HDL_BOUNDARY_DLY outA.ruser = outA_ruser;
    assign `A2C_HDL_BOUNDARY_DLY outA.rvalid = outA_rvalid;
    assign `A2C_HDL_BOUNDARY_DLY outA_rready = outA.rready;

    // a2c_axi_read_if.src
    a2c_axi_read_if #(.addr_t(axiAddrBSt), .data_t(axiDataBSt), .aruser_t(axiUser5St), .ruser_t(axiUser3St), .id_t(axiIdB2T)) outB();

    assign `A2C_HDL_BOUNDARY_DLY outB_araddr = outB.araddr;
    assign `A2C_HDL_BOUNDARY_DLY outB_arid = outB.arid;
    assign `A2C_HDL_BOUNDARY_DLY outB_arlen = outB.arlen;
    assign `A2C_HDL_BOUNDARY_DLY outB_arsize = outB.arsize;
    assign `A2C_HDL_BOUNDARY_DLY outB_arburst = outB.arburst;
    assign `A2C_HDL_BOUNDARY_DLY outB_aruser = outB.aruser;
    assign `A2C_HDL_BOUNDARY_DLY outB_arvalid = outB.arvalid;
    assign `A2C_HDL_BOUNDARY_DLY outB.arready = outB_arready;
    assign `A2C_HDL_BOUNDARY_DLY outB.rdata = outB_rdata;
    assign `A2C_HDL_BOUNDARY_DLY outB.rid = outB_rid;
    assign `A2C_HDL_BOUNDARY_DLY outB.rresp = outB_rresp;
    assign `A2C_HDL_BOUNDARY_DLY outB.rlast = outB_rlast;
    assign `A2C_HDL_BOUNDARY_DLY outB.ruser = outB_ruser;
    assign `A2C_HDL_BOUNDARY_DLY outB.rvalid = outB_rvalid;
    assign `A2C_HDL_BOUNDARY_DLY outB_rready = outB.rready;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    axiReadSnd dut (
        .outA(outA), // a2c_axi_read_if.src
        .outB(outB), // a2c_axi_read_if.src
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
    axi_read_xcheck #(.CHECK_ARID(1'b0), .CHECK_ARUSER(1'b0), .CHECK_RID(1'b0), .CHECK_RUSER(1'b0)) outA_xcheck (.clk(clk), .rst_n(rst_n), .intf(outA));
    axi_read_xcheck #(.CHECK_ARID(1'b1), .CHECK_ARUSER(1'b1), .CHECK_RID(1'b1), .CHECK_RUSER(1'b1)) outB_xcheck (.clk(clk), .rst_n(rst_n), .intf(outB));
    push_ack_xcheck done_xcheck (.clk(clk), .rst_n(rst_n), .intf(done));
    `endif

endmodule : axiReadSnd_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _AXIREADSND_HDL_SV_WRAPPER_SV_GUARD_
