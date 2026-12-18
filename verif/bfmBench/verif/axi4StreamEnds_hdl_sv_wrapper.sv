`ifndef _AXI4STREAMENDS_HDL_SV_WRAPPER_SV_GUARD_
`define _AXI4STREAMENDS_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=axi4StreamEnds
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module axi4StreamEnds_hdl_sv_wrapper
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
    a2c_push_ack_if #(.data_t(doneSt)) sndDone();

    assign `A2C_HDL_BOUNDARY_DLY sndDone_push = sndDone.push;
    assign `A2C_HDL_BOUNDARY_DLY sndDone_data = sndDone.data;
    assign `A2C_HDL_BOUNDARY_DLY sndDone.ack = sndDone_ack;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) rcvDone();

    assign `A2C_HDL_BOUNDARY_DLY rcvDone_push = rcvDone.push;
    assign `A2C_HDL_BOUNDARY_DLY rcvDone_data = rcvDone.data;
    assign `A2C_HDL_BOUNDARY_DLY rcvDone.ack = rcvDone_ack;

    axi4StreamEnds dut (
        .outA(outA), // a2c_axi4_stream_if.src
        .outB(outB), // a2c_axi4_stream_if.src
        .outN(outN), // a2c_axi4_stream_if.src
        .inA(inA), // a2c_axi4_stream_if.dst
        .inB(inB), // a2c_axi4_stream_if.dst
        .inN(inN), // a2c_axi4_stream_if.dst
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
    axi4_stream_xcheck #(.CHECK_TUSER(1'b0)) outA_xcheck (.clk(clk), .rst_n(rst_n), .intf(outA));
    axi4_stream_xcheck #(.CHECK_TUSER(1'b1)) outB_xcheck (.clk(clk), .rst_n(rst_n), .intf(outB));
    axi4_stream_xcheck #(.CHECK_TUSER(1'b0)) outN_xcheck (.clk(clk), .rst_n(rst_n), .intf(outN));
    axi4_stream_xcheck #(.CHECK_TUSER(1'b0)) inA_xcheck (.clk(clk), .rst_n(rst_n), .intf(inA));
    axi4_stream_xcheck #(.CHECK_TUSER(1'b1)) inB_xcheck (.clk(clk), .rst_n(rst_n), .intf(inB));
    axi4_stream_xcheck #(.CHECK_TUSER(1'b0)) inN_xcheck (.clk(clk), .rst_n(rst_n), .intf(inN));
    push_ack_xcheck sndDone_xcheck (.clk(clk), .rst_n(rst_n), .intf(sndDone));
    push_ack_xcheck rcvDone_xcheck (.clk(clk), .rst_n(rst_n), .intf(rcvDone));
    `endif

endmodule : axi4StreamEnds_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _AXI4STREAMENDS_HDL_SV_WRAPPER_SV_GUARD_
