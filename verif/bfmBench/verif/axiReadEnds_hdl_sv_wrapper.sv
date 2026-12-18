`ifndef _AXIREADENDS_HDL_SV_WRAPPER_SV_GUARD_
`define _AXIREADENDS_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=axiReadEnds
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module axiReadEnds_hdl_sv_wrapper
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
    a2c_push_ack_if #(.data_t(doneSt)) sndDone();

    assign `A2C_HDL_BOUNDARY_DLY sndDone_push = sndDone.push;
    assign `A2C_HDL_BOUNDARY_DLY sndDone_data = sndDone.data;
    assign `A2C_HDL_BOUNDARY_DLY sndDone.ack = sndDone_ack;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) rcvDone();

    assign `A2C_HDL_BOUNDARY_DLY rcvDone_push = rcvDone.push;
    assign `A2C_HDL_BOUNDARY_DLY rcvDone_data = rcvDone.data;
    assign `A2C_HDL_BOUNDARY_DLY rcvDone.ack = rcvDone_ack;

    axiReadEnds dut (
        .outA(outA), // a2c_axi_read_if.src
        .outB(outB), // a2c_axi_read_if.src
        .inA(inA), // a2c_axi_read_if.dst
        .inB(inB), // a2c_axi_read_if.dst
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
    axi_read_xcheck #(.CHECK_ARID(1'b0), .CHECK_ARUSER(1'b0), .CHECK_RID(1'b0), .CHECK_RUSER(1'b0)) outA_xcheck (.clk(clk), .rst_n(rst_n), .intf(outA));
    axi_read_xcheck #(.CHECK_ARID(1'b1), .CHECK_ARUSER(1'b1), .CHECK_RID(1'b1), .CHECK_RUSER(1'b1)) outB_xcheck (.clk(clk), .rst_n(rst_n), .intf(outB));
    axi_read_xcheck #(.CHECK_ARID(1'b0), .CHECK_ARUSER(1'b0), .CHECK_RID(1'b0), .CHECK_RUSER(1'b0)) inA_xcheck (.clk(clk), .rst_n(rst_n), .intf(inA));
    axi_read_xcheck #(.CHECK_ARID(1'b1), .CHECK_ARUSER(1'b1), .CHECK_RID(1'b1), .CHECK_RUSER(1'b1)) inB_xcheck (.clk(clk), .rst_n(rst_n), .intf(inB));
    push_ack_xcheck sndDone_xcheck (.clk(clk), .rst_n(rst_n), .intf(sndDone));
    push_ack_xcheck rcvDone_xcheck (.clk(clk), .rst_n(rst_n), .intf(rcvDone));
    `endif

endmodule : axiReadEnds_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _AXIREADENDS_HDL_SV_WRAPPER_SV_GUARD_
