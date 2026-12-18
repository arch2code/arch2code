`ifndef _AXI4STREAMSND_HDL_SV_WRAPPER_SV_GUARD_
`define _AXI4STREAMSND_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=axi4StreamSnd
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module axi4StreamSnd_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
    import axi4Stream_package::*;
(
    // a2c_axi4_stream_if.src
    output bit outA_tvalid,
    input bit outA_tready,
    output bit [39:0] outA_tdata,
    output bit [4:0] outA_tstrb,
    output bit [4:0] outA_tkeep,
    output bit outA_tlast,
    output bit [3:0] outA_tid,
    output bit [3:0] outA_tdest,
    output bit outA_tuser,

    // a2c_axi4_stream_if.src
    output bit outB_tvalid,
    input bit outB_tready,
    output bit [63:0] outB_tdata,
    output bit [7:0] outB_tstrb,
    output bit [7:0] outB_tkeep,
    output bit outB_tlast,
    output bit [3:0] outB_tid,
    output bit [3:0] outB_tdest,
    output bit [7:0] outB_tuser,

    // a2c_axi4_stream_if.src
    output bit outN_tvalid,
    input bit outN_tready,
    output bit [63:0] outN_tdata,
    output bit [7:0] outN_tstrb,
    output bit [7:0] outN_tkeep,
    output bit outN_tlast,
    output bit [3:0] outN_tid,
    output bit [3:0] outN_tdest,
    output bit outN_tuser,

    // a2c_push_ack_if.src
    output bit done_push,
    output bit [1:0] done_data,
    input bit done_ack,

    input clk,
    input rst_n
);
    // a2c_axi4_stream_if.src
    a2c_axi4_stream_if #(.tdata_t(asData40St), .tid_t(asIdSt), .tdest_t(asDestSt)) outA();

    assign `A2C_HDL_BOUNDARY_DLY outA_tvalid = outA.tvalid;
    assign `A2C_HDL_BOUNDARY_DLY outA.tready = outA_tready;
    assign `A2C_HDL_BOUNDARY_DLY outA_tdata = outA.tdata;
    assign `A2C_HDL_BOUNDARY_DLY outA_tstrb = outA.tstrb;
    assign `A2C_HDL_BOUNDARY_DLY outA_tkeep = outA.tkeep;
    assign `A2C_HDL_BOUNDARY_DLY outA_tlast = outA.tlast;
    assign `A2C_HDL_BOUNDARY_DLY outA_tid = outA.tid;
    assign `A2C_HDL_BOUNDARY_DLY outA_tdest = outA.tdest;
    assign `A2C_HDL_BOUNDARY_DLY outA_tuser = outA.tuser;

    // a2c_axi4_stream_if.src
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(asIdSt), .tdest_t(asDestSt), .tuser_t(asUserSt)) outB();

    assign `A2C_HDL_BOUNDARY_DLY outB_tvalid = outB.tvalid;
    assign `A2C_HDL_BOUNDARY_DLY outB.tready = outB_tready;
    assign `A2C_HDL_BOUNDARY_DLY outB_tdata = outB.tdata;
    assign `A2C_HDL_BOUNDARY_DLY outB_tstrb = outB.tstrb;
    assign `A2C_HDL_BOUNDARY_DLY outB_tkeep = outB.tkeep;
    assign `A2C_HDL_BOUNDARY_DLY outB_tlast = outB.tlast;
    assign `A2C_HDL_BOUNDARY_DLY outB_tid = outB.tid;
    assign `A2C_HDL_BOUNDARY_DLY outB_tdest = outB.tdest;
    assign `A2C_HDL_BOUNDARY_DLY outB_tuser = outB.tuser;

    // a2c_axi4_stream_if.src
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(asIdSt), .tdest_t(asDestSt)) outN();

    assign `A2C_HDL_BOUNDARY_DLY outN_tvalid = outN.tvalid;
    assign `A2C_HDL_BOUNDARY_DLY outN.tready = outN_tready;
    assign `A2C_HDL_BOUNDARY_DLY outN_tdata = outN.tdata;
    assign `A2C_HDL_BOUNDARY_DLY outN_tstrb = outN.tstrb;
    assign `A2C_HDL_BOUNDARY_DLY outN_tkeep = outN.tkeep;
    assign `A2C_HDL_BOUNDARY_DLY outN_tlast = outN.tlast;
    assign `A2C_HDL_BOUNDARY_DLY outN_tid = outN.tid;
    assign `A2C_HDL_BOUNDARY_DLY outN_tdest = outN.tdest;
    assign `A2C_HDL_BOUNDARY_DLY outN_tuser = outN.tuser;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    axi4StreamSnd dut (
        .outA(outA), // a2c_axi4_stream_if.src
        .outB(outB), // a2c_axi4_stream_if.src
        .outN(outN), // a2c_axi4_stream_if.src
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
    axi4_stream_xcheck #(.CHECK_TUSER(1'b0)) outA_xcheck (.clk(clk), .rst_n(rst_n), .intf(outA));
    axi4_stream_xcheck #(.CHECK_TUSER(1'b1)) outB_xcheck (.clk(clk), .rst_n(rst_n), .intf(outB));
    axi4_stream_xcheck #(.CHECK_TUSER(1'b0)) outN_xcheck (.clk(clk), .rst_n(rst_n), .intf(outN));
    push_ack_xcheck done_xcheck (.clk(clk), .rst_n(rst_n), .intf(done));
    `endif

endmodule : axi4StreamSnd_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _AXI4STREAMSND_HDL_SV_WRAPPER_SV_GUARD_
