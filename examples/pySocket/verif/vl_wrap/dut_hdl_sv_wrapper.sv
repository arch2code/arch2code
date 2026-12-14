`ifndef _DUT_HDL_SV_WRAPPER_SV_GUARD_
`define _DUT_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=dut
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module dut_hdl_sv_wrapper
    // Generated Import package statement(s)
    import pySocket_tb_package::*;
(
    // a2c_req_ack_if.dst
    input bit test_req_ack_req,
    input bit [63:0] test_req_ack_data,
    output bit test_req_ack_ack,
    output bit [31:0] test_req_ack_rdata,

    // a2c_req_ack_if.dst
    input bit test2Python_req_ack_req,
    input bit [63:0] test2Python_req_ack_data,
    output bit test2Python_req_ack_ack,
    output bit [31:0] test2Python_req_ack_rdata,

    // a2c_req_ack_if.src
    output bit dut2Python_req_ack_req,
    output bit [63:0] dut2Python_req_ack_data,
    input bit dut2Python_req_ack_ack,
    input bit [31:0] dut2Python_req_ack_rdata,

    // a2c_push_ack_if.dst
    input bit test_push_ack_push,
    input bit [63:0] test_push_ack_data,
    output bit test_push_ack_ack,

    // a2c_pop_ack_if.dst
    input bit test_pop_ack_pop,
    output bit test_pop_ack_ack,
    output bit [31:0] test_pop_ack_rdata,

    // a2c_push_ack_if.src
    output bit dut2Python_push_ack_push,
    output bit [63:0] dut2Python_push_ack_data,
    input bit dut2Python_push_ack_ack,

    // a2c_pop_ack_if.src
    output bit dut2Python_pop_ack_pop,
    input bit dut2Python_pop_ack_ack,
    input bit [31:0] dut2Python_pop_ack_rdata,

    // a2c_notify_ack_if.dst
    input bit test_notify_ack_notify,
    output bit test_notify_ack_ack,

    // a2c_notify_ack_if.src
    output bit dut2Python_notify_ack_notify,
    input bit dut2Python_notify_ack_ack,

    // a2c_rdy_vld_if.dst
    input bit test_rdy_vld_vld,
    input bit [63:0] test_rdy_vld_data,
    output bit test_rdy_vld_rdy,

    // a2c_rdy_vld_if.src
    output bit dut2Python_rdy_vld_vld,
    output bit [63:0] dut2Python_rdy_vld_data,
    input bit dut2Python_rdy_vld_rdy,

    // a2c_axi4_stream_if.dst
    input bit test_axi4_stream_tvalid,
    output bit test_axi4_stream_tready,
    input bit [63:0] test_axi4_stream_tdata,
    input bit [7:0] test_axi4_stream_tstrb,
    input bit [7:0] test_axi4_stream_tkeep,
    input bit test_axi4_stream_tlast,
    input bit [7:0] test_axi4_stream_tid,
    input bit [7:0] test_axi4_stream_tdest,
    input bit test_axi4_stream_tuser,

    // a2c_axi4_stream_if.src
    output bit dut2Python_axi4_stream_tvalid,
    input bit dut2Python_axi4_stream_tready,
    output bit [63:0] dut2Python_axi4_stream_tdata,
    output bit [7:0] dut2Python_axi4_stream_tstrb,
    output bit [7:0] dut2Python_axi4_stream_tkeep,
    output bit dut2Python_axi4_stream_tlast,
    output bit [7:0] dut2Python_axi4_stream_tid,
    output bit [7:0] dut2Python_axi4_stream_tdest,
    output bit dut2Python_axi4_stream_tuser,

    input clk,
    input rst_n
);
    // a2c_req_ack_if.dst
    a2c_req_ack_if #(.data_t(p2s_message_st), .rdata_t(p2s_response_st)) test_req_ack();

    assign `A2C_HDL_BOUNDARY_DLY test_req_ack.req = test_req_ack_req;
    assign `A2C_HDL_BOUNDARY_DLY test_req_ack.data = test_req_ack_data;
    assign `A2C_HDL_BOUNDARY_DLY test_req_ack_ack = test_req_ack.ack;
    assign `A2C_HDL_BOUNDARY_DLY test_req_ack_rdata = test_req_ack.rdata;

    // a2c_req_ack_if.dst
    a2c_req_ack_if #(.data_t(p2s_message_st), .rdata_t(p2s_response_st)) test2Python_req_ack();

    assign `A2C_HDL_BOUNDARY_DLY test2Python_req_ack.req = test2Python_req_ack_req;
    assign `A2C_HDL_BOUNDARY_DLY test2Python_req_ack.data = test2Python_req_ack_data;
    assign `A2C_HDL_BOUNDARY_DLY test2Python_req_ack_ack = test2Python_req_ack.ack;
    assign `A2C_HDL_BOUNDARY_DLY test2Python_req_ack_rdata = test2Python_req_ack.rdata;

    // a2c_req_ack_if.src
    a2c_req_ack_if #(.data_t(p2s_message_st), .rdata_t(p2s_response_st)) dut2Python_req_ack();

    assign `A2C_HDL_BOUNDARY_DLY dut2Python_req_ack_req = dut2Python_req_ack.req;
    assign `A2C_HDL_BOUNDARY_DLY dut2Python_req_ack_data = dut2Python_req_ack.data;
    assign `A2C_HDL_BOUNDARY_DLY dut2Python_req_ack.ack = dut2Python_req_ack_ack;
    assign `A2C_HDL_BOUNDARY_DLY dut2Python_req_ack.rdata = dut2Python_req_ack_rdata;

    // a2c_push_ack_if.dst
    a2c_push_ack_if #(.data_t(p2s_message_st)) test_push_ack();

    assign `A2C_HDL_BOUNDARY_DLY test_push_ack.push = test_push_ack_push;
    assign `A2C_HDL_BOUNDARY_DLY test_push_ack.data = test_push_ack_data;
    assign `A2C_HDL_BOUNDARY_DLY test_push_ack_ack = test_push_ack.ack;

    // a2c_pop_ack_if.dst
    a2c_pop_ack_if #(.rdata_t(p2s_response_st)) test_pop_ack();

    assign `A2C_HDL_BOUNDARY_DLY test_pop_ack.pop = test_pop_ack_pop;
    assign `A2C_HDL_BOUNDARY_DLY test_pop_ack_ack = test_pop_ack.ack;
    assign `A2C_HDL_BOUNDARY_DLY test_pop_ack_rdata = test_pop_ack.rdata;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(p2s_message_st)) dut2Python_push_ack();

    assign `A2C_HDL_BOUNDARY_DLY dut2Python_push_ack_push = dut2Python_push_ack.push;
    assign `A2C_HDL_BOUNDARY_DLY dut2Python_push_ack_data = dut2Python_push_ack.data;
    assign `A2C_HDL_BOUNDARY_DLY dut2Python_push_ack.ack = dut2Python_push_ack_ack;

    // a2c_pop_ack_if.src
    a2c_pop_ack_if #(.rdata_t(p2s_response_st)) dut2Python_pop_ack();

    assign `A2C_HDL_BOUNDARY_DLY dut2Python_pop_ack_pop = dut2Python_pop_ack.pop;
    assign `A2C_HDL_BOUNDARY_DLY dut2Python_pop_ack.ack = dut2Python_pop_ack_ack;
    assign `A2C_HDL_BOUNDARY_DLY dut2Python_pop_ack.rdata = dut2Python_pop_ack_rdata;

    // a2c_notify_ack_if.dst
    a2c_notify_ack_if #() test_notify_ack();

    assign `A2C_HDL_BOUNDARY_DLY test_notify_ack.notify = test_notify_ack_notify;
    assign `A2C_HDL_BOUNDARY_DLY test_notify_ack_ack = test_notify_ack.ack;

    // a2c_notify_ack_if.src
    a2c_notify_ack_if #() dut2Python_notify_ack();

    assign `A2C_HDL_BOUNDARY_DLY dut2Python_notify_ack_notify = dut2Python_notify_ack.notify;
    assign `A2C_HDL_BOUNDARY_DLY dut2Python_notify_ack.ack = dut2Python_notify_ack_ack;

    // a2c_rdy_vld_if.dst
    a2c_rdy_vld_if #(.data_t(p2s_message_st)) test_rdy_vld();

    assign `A2C_HDL_BOUNDARY_DLY test_rdy_vld.vld = test_rdy_vld_vld;
    assign `A2C_HDL_BOUNDARY_DLY test_rdy_vld.data = test_rdy_vld_data;
    assign `A2C_HDL_BOUNDARY_DLY test_rdy_vld_rdy = test_rdy_vld.rdy;

    // a2c_rdy_vld_if.src
    a2c_rdy_vld_if #(.data_t(p2s_message_st)) dut2Python_rdy_vld();

    assign `A2C_HDL_BOUNDARY_DLY dut2Python_rdy_vld_vld = dut2Python_rdy_vld.vld;
    assign `A2C_HDL_BOUNDARY_DLY dut2Python_rdy_vld_data = dut2Python_rdy_vld.data;
    assign `A2C_HDL_BOUNDARY_DLY dut2Python_rdy_vld.rdy = dut2Python_rdy_vld_rdy;

    // a2c_axi4_stream_if.dst
    a2c_axi4_stream_if #(.tdata_t(p2s_message_st), .tid_t(axis_tid_st), .tdest_t(axis_tdest_st)) test_axi4_stream();

    assign `A2C_HDL_BOUNDARY_DLY test_axi4_stream.tvalid = test_axi4_stream_tvalid;
    assign `A2C_HDL_BOUNDARY_DLY test_axi4_stream_tready = test_axi4_stream.tready;
    assign `A2C_HDL_BOUNDARY_DLY test_axi4_stream.tdata = test_axi4_stream_tdata;
    assign `A2C_HDL_BOUNDARY_DLY test_axi4_stream.tstrb = test_axi4_stream_tstrb;
    assign `A2C_HDL_BOUNDARY_DLY test_axi4_stream.tkeep = test_axi4_stream_tkeep;
    assign `A2C_HDL_BOUNDARY_DLY test_axi4_stream.tlast = test_axi4_stream_tlast;
    assign `A2C_HDL_BOUNDARY_DLY test_axi4_stream.tid = test_axi4_stream_tid;
    assign `A2C_HDL_BOUNDARY_DLY test_axi4_stream.tdest = test_axi4_stream_tdest;
    assign `A2C_HDL_BOUNDARY_DLY test_axi4_stream.tuser = test_axi4_stream_tuser;

    // a2c_axi4_stream_if.src
    a2c_axi4_stream_if #(.tdata_t(p2s_message_st), .tid_t(axis_tid_st), .tdest_t(axis_tdest_st)) dut2Python_axi4_stream();

    assign `A2C_HDL_BOUNDARY_DLY dut2Python_axi4_stream_tvalid = dut2Python_axi4_stream.tvalid;
    assign `A2C_HDL_BOUNDARY_DLY dut2Python_axi4_stream.tready = dut2Python_axi4_stream_tready;
    assign `A2C_HDL_BOUNDARY_DLY dut2Python_axi4_stream_tdata = dut2Python_axi4_stream.tdata;
    assign `A2C_HDL_BOUNDARY_DLY dut2Python_axi4_stream_tstrb = dut2Python_axi4_stream.tstrb;
    assign `A2C_HDL_BOUNDARY_DLY dut2Python_axi4_stream_tkeep = dut2Python_axi4_stream.tkeep;
    assign `A2C_HDL_BOUNDARY_DLY dut2Python_axi4_stream_tlast = dut2Python_axi4_stream.tlast;
    assign `A2C_HDL_BOUNDARY_DLY dut2Python_axi4_stream_tid = dut2Python_axi4_stream.tid;
    assign `A2C_HDL_BOUNDARY_DLY dut2Python_axi4_stream_tdest = dut2Python_axi4_stream.tdest;
    assign `A2C_HDL_BOUNDARY_DLY dut2Python_axi4_stream_tuser = dut2Python_axi4_stream.tuser;

    dut dut (
        .test_req_ack(test_req_ack), // a2c_req_ack_if.dst
        .test2Python_req_ack(test2Python_req_ack), // a2c_req_ack_if.dst
        .dut2Python_req_ack(dut2Python_req_ack), // a2c_req_ack_if.src
        .test_push_ack(test_push_ack), // a2c_push_ack_if.dst
        .test_pop_ack(test_pop_ack), // a2c_pop_ack_if.dst
        .dut2Python_push_ack(dut2Python_push_ack), // a2c_push_ack_if.src
        .dut2Python_pop_ack(dut2Python_pop_ack), // a2c_pop_ack_if.src
        .test_notify_ack(test_notify_ack), // a2c_notify_ack_if.dst
        .dut2Python_notify_ack(dut2Python_notify_ack), // a2c_notify_ack_if.src
        .test_rdy_vld(test_rdy_vld), // a2c_rdy_vld_if.dst
        .dut2Python_rdy_vld(dut2Python_rdy_vld), // a2c_rdy_vld_if.src
        .test_axi4_stream(test_axi4_stream), // a2c_axi4_stream_if.dst
        .dut2Python_axi4_stream(dut2Python_axi4_stream), // a2c_axi4_stream_if.src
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
    req_ack_xcheck test_req_ack_xcheck (.clk(clk), .rst_n(rst_n), .intf(test_req_ack));
    req_ack_xcheck test2Python_req_ack_xcheck (.clk(clk), .rst_n(rst_n), .intf(test2Python_req_ack));
    req_ack_xcheck dut2Python_req_ack_xcheck (.clk(clk), .rst_n(rst_n), .intf(dut2Python_req_ack));
    push_ack_xcheck test_push_ack_xcheck (.clk(clk), .rst_n(rst_n), .intf(test_push_ack));
    pop_ack_xcheck test_pop_ack_xcheck (.clk(clk), .rst_n(rst_n), .intf(test_pop_ack));
    push_ack_xcheck dut2Python_push_ack_xcheck (.clk(clk), .rst_n(rst_n), .intf(dut2Python_push_ack));
    pop_ack_xcheck dut2Python_pop_ack_xcheck (.clk(clk), .rst_n(rst_n), .intf(dut2Python_pop_ack));
    notify_ack_xcheck test_notify_ack_xcheck (.clk(clk), .rst_n(rst_n), .intf(test_notify_ack));
    notify_ack_xcheck dut2Python_notify_ack_xcheck (.clk(clk), .rst_n(rst_n), .intf(dut2Python_notify_ack));
    rdy_vld_xcheck test_rdy_vld_xcheck (.clk(clk), .rst_n(rst_n), .intf(test_rdy_vld));
    rdy_vld_xcheck dut2Python_rdy_vld_xcheck (.clk(clk), .rst_n(rst_n), .intf(dut2Python_rdy_vld));
    axi4_stream_xcheck #(.CHECK_TUSER(1'b0)) test_axi4_stream_xcheck (.clk(clk), .rst_n(rst_n), .intf(test_axi4_stream));
    axi4_stream_xcheck #(.CHECK_TUSER(1'b0)) dut2Python_axi4_stream_xcheck (.clk(clk), .rst_n(rst_n), .intf(dut2Python_axi4_stream));
    `endif

endmodule : dut_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _DUT_HDL_SV_WRAPPER_SV_GUARD_
