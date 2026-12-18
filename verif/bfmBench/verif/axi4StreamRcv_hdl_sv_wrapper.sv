`ifndef _AXI4STREAMRCV_HDL_SV_WRAPPER_SV_GUARD_
`define _AXI4STREAMRCV_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=axi4StreamRcv
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module axi4StreamRcv_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
    import axi4Stream_package::*;
(
    // a2c_axi4_stream_if.dst
    input bit inA_tvalid,
    output bit inA_tready,
    input bit [39:0] inA_tdata,
    input bit [4:0] inA_tstrb,
    input bit [4:0] inA_tkeep,
    input bit inA_tlast,
    input bit [3:0] inA_tid,
    input bit [3:0] inA_tdest,
    input bit inA_tuser,

    // a2c_axi4_stream_if.dst
    input bit inB_tvalid,
    output bit inB_tready,
    input bit [63:0] inB_tdata,
    input bit [7:0] inB_tstrb,
    input bit [7:0] inB_tkeep,
    input bit inB_tlast,
    input bit [3:0] inB_tid,
    input bit [3:0] inB_tdest,
    input bit [7:0] inB_tuser,

    // a2c_axi4_stream_if.dst
    input bit inN_tvalid,
    output bit inN_tready,
    input bit [63:0] inN_tdata,
    input bit [7:0] inN_tstrb,
    input bit [7:0] inN_tkeep,
    input bit inN_tlast,
    input bit [3:0] inN_tid,
    input bit [3:0] inN_tdest,
    input bit inN_tuser,

    // a2c_push_ack_if.src
    output bit done_push,
    output bit [1:0] done_data,
    input bit done_ack,

    input clk,
    input rst_n
);
    // a2c_axi4_stream_if.dst
    a2c_axi4_stream_if #(.tdata_t(asData40St), .tid_t(asIdSt), .tdest_t(asDestSt)) inA();

    assign `A2C_HDL_BOUNDARY_DLY inA.tvalid = inA_tvalid;
    assign `A2C_HDL_BOUNDARY_DLY inA_tready = inA.tready;
    assign `A2C_HDL_BOUNDARY_DLY inA.tdata = inA_tdata;
    assign `A2C_HDL_BOUNDARY_DLY inA.tstrb = inA_tstrb;
    assign `A2C_HDL_BOUNDARY_DLY inA.tkeep = inA_tkeep;
    assign `A2C_HDL_BOUNDARY_DLY inA.tlast = inA_tlast;
    assign `A2C_HDL_BOUNDARY_DLY inA.tid = inA_tid;
    assign `A2C_HDL_BOUNDARY_DLY inA.tdest = inA_tdest;
    assign `A2C_HDL_BOUNDARY_DLY inA.tuser = inA_tuser;

    // a2c_axi4_stream_if.dst
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(asIdSt), .tdest_t(asDestSt), .tuser_t(asUserSt)) inB();

    assign `A2C_HDL_BOUNDARY_DLY inB.tvalid = inB_tvalid;
    assign `A2C_HDL_BOUNDARY_DLY inB_tready = inB.tready;
    assign `A2C_HDL_BOUNDARY_DLY inB.tdata = inB_tdata;
    assign `A2C_HDL_BOUNDARY_DLY inB.tstrb = inB_tstrb;
    assign `A2C_HDL_BOUNDARY_DLY inB.tkeep = inB_tkeep;
    assign `A2C_HDL_BOUNDARY_DLY inB.tlast = inB_tlast;
    assign `A2C_HDL_BOUNDARY_DLY inB.tid = inB_tid;
    assign `A2C_HDL_BOUNDARY_DLY inB.tdest = inB_tdest;
    assign `A2C_HDL_BOUNDARY_DLY inB.tuser = inB_tuser;

    // a2c_axi4_stream_if.dst
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(asIdSt), .tdest_t(asDestSt)) inN();

    assign `A2C_HDL_BOUNDARY_DLY inN.tvalid = inN_tvalid;
    assign `A2C_HDL_BOUNDARY_DLY inN_tready = inN.tready;
    assign `A2C_HDL_BOUNDARY_DLY inN.tdata = inN_tdata;
    assign `A2C_HDL_BOUNDARY_DLY inN.tstrb = inN_tstrb;
    assign `A2C_HDL_BOUNDARY_DLY inN.tkeep = inN_tkeep;
    assign `A2C_HDL_BOUNDARY_DLY inN.tlast = inN_tlast;
    assign `A2C_HDL_BOUNDARY_DLY inN.tid = inN_tid;
    assign `A2C_HDL_BOUNDARY_DLY inN.tdest = inN_tdest;
    assign `A2C_HDL_BOUNDARY_DLY inN.tuser = inN_tuser;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    axi4StreamRcv dut (
        .inA(inA), // a2c_axi4_stream_if.dst
        .inB(inB), // a2c_axi4_stream_if.dst
        .inN(inN), // a2c_axi4_stream_if.dst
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
    axi4_stream_xcheck #(.CHECK_TUSER(1'b0)) inA_xcheck (.clk(clk), .rst_n(rst_n), .intf(inA));
    axi4_stream_xcheck #(.CHECK_TUSER(1'b1)) inB_xcheck (.clk(clk), .rst_n(rst_n), .intf(inB));
    axi4_stream_xcheck #(.CHECK_TUSER(1'b0)) inN_xcheck (.clk(clk), .rst_n(rst_n), .intf(inN));
    push_ack_xcheck done_xcheck (.clk(clk), .rst_n(rst_n), .intf(done));
    `endif

endmodule : axi4StreamRcv_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _AXI4STREAMRCV_HDL_SV_WRAPPER_SV_GUARD_
