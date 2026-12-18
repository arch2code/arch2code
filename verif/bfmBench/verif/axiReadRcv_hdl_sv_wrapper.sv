`ifndef _AXIREADRCV_HDL_SV_WRAPPER_SV_GUARD_
`define _AXIREADRCV_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=axiReadRcv
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module axiReadRcv_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
    import axiTypes_package::*;
(
    // a2c_axi_read_if.dst
    input bit [31:0] inA_araddr,
    input bit [3:0] inA_arid,
    input bit [7:0] inA_arlen,
    input bit [2:0] inA_arsize,
    input bit [1:0] inA_arburst,
    input bit inA_aruser,
    input bit inA_arvalid,
    output bit inA_arready,
    output bit [31:0] inA_rdata,
    output bit [3:0] inA_rid,
    output bit [1:0] inA_rresp,
    output bit inA_rlast,
    output bit inA_ruser,
    output bit inA_rvalid,
    input bit inA_rready,

    // a2c_axi_read_if.dst
    input bit [39:0] inB_araddr,
    input bit [1:0] inB_arid,
    input bit [7:0] inB_arlen,
    input bit [2:0] inB_arsize,
    input bit [1:0] inB_arburst,
    input bit [4:0] inB_aruser,
    input bit inB_arvalid,
    output bit inB_arready,
    output bit [127:0] inB_rdata,
    output bit [1:0] inB_rid,
    output bit [1:0] inB_rresp,
    output bit inB_rlast,
    output bit [2:0] inB_ruser,
    output bit inB_rvalid,
    input bit inB_rready,

    // a2c_push_ack_if.src
    output bit done_push,
    output bit [1:0] done_data,
    input bit done_ack,

    input clk,
    input rst_n
);
    // a2c_axi_read_if.dst
    a2c_axi_read_if #(.addr_t(axiAddrASt), .data_t(axiDataASt)) inA();

    assign `A2C_HDL_BOUNDARY_DLY inA.araddr = inA_araddr;
    assign `A2C_HDL_BOUNDARY_DLY inA.arid = inA_arid;
    assign `A2C_HDL_BOUNDARY_DLY inA.arlen = inA_arlen;
    assign `A2C_HDL_BOUNDARY_DLY inA.arsize = inA_arsize;
    assign `A2C_HDL_BOUNDARY_DLY inA.arburst = inA_arburst;
    assign `A2C_HDL_BOUNDARY_DLY inA.aruser = inA_aruser;
    assign `A2C_HDL_BOUNDARY_DLY inA.arvalid = inA_arvalid;
    assign `A2C_HDL_BOUNDARY_DLY inA_arready = inA.arready;
    assign `A2C_HDL_BOUNDARY_DLY inA_rdata = inA.rdata;
    assign `A2C_HDL_BOUNDARY_DLY inA_rid = inA.rid;
    assign `A2C_HDL_BOUNDARY_DLY inA_rresp = inA.rresp;
    assign `A2C_HDL_BOUNDARY_DLY inA_rlast = inA.rlast;
    assign `A2C_HDL_BOUNDARY_DLY inA_ruser = inA.ruser;
    assign `A2C_HDL_BOUNDARY_DLY inA_rvalid = inA.rvalid;
    assign `A2C_HDL_BOUNDARY_DLY inA.rready = inA_rready;

    // a2c_axi_read_if.dst
    a2c_axi_read_if #(.addr_t(axiAddrBSt), .data_t(axiDataBSt), .aruser_t(axiUser5St), .ruser_t(axiUser3St), .id_t(axiIdB2T)) inB();

    assign `A2C_HDL_BOUNDARY_DLY inB.araddr = inB_araddr;
    assign `A2C_HDL_BOUNDARY_DLY inB.arid = inB_arid;
    assign `A2C_HDL_BOUNDARY_DLY inB.arlen = inB_arlen;
    assign `A2C_HDL_BOUNDARY_DLY inB.arsize = inB_arsize;
    assign `A2C_HDL_BOUNDARY_DLY inB.arburst = inB_arburst;
    assign `A2C_HDL_BOUNDARY_DLY inB.aruser = inB_aruser;
    assign `A2C_HDL_BOUNDARY_DLY inB.arvalid = inB_arvalid;
    assign `A2C_HDL_BOUNDARY_DLY inB_arready = inB.arready;
    assign `A2C_HDL_BOUNDARY_DLY inB_rdata = inB.rdata;
    assign `A2C_HDL_BOUNDARY_DLY inB_rid = inB.rid;
    assign `A2C_HDL_BOUNDARY_DLY inB_rresp = inB.rresp;
    assign `A2C_HDL_BOUNDARY_DLY inB_rlast = inB.rlast;
    assign `A2C_HDL_BOUNDARY_DLY inB_ruser = inB.ruser;
    assign `A2C_HDL_BOUNDARY_DLY inB_rvalid = inB.rvalid;
    assign `A2C_HDL_BOUNDARY_DLY inB.rready = inB_rready;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    axiReadRcv dut (
        .inA(inA), // a2c_axi_read_if.dst
        .inB(inB), // a2c_axi_read_if.dst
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
    axi_read_xcheck #(.CHECK_ARID(1'b0), .CHECK_ARUSER(1'b0), .CHECK_RID(1'b0), .CHECK_RUSER(1'b0)) inA_xcheck (.clk(clk), .rst_n(rst_n), .intf(inA));
    axi_read_xcheck #(.CHECK_ARID(1'b1), .CHECK_ARUSER(1'b1), .CHECK_RID(1'b1), .CHECK_RUSER(1'b1)) inB_xcheck (.clk(clk), .rst_n(rst_n), .intf(inB));
    push_ack_xcheck done_xcheck (.clk(clk), .rst_n(rst_n), .intf(done));
    `endif

endmodule : axiReadRcv_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _AXIREADRCV_HDL_SV_WRAPPER_SV_GUARD_
