// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// One lane of the axi4_stream bench's RTL sender, relay and receiver. Each
// packs a beat's signals into one word, {TUSER, TDEST, TID, TLAST, TKEEP,
// TSTRB, TDATA} with TUSER only when HAS_USER is set, and runs it through the
// rdy_vld lane of rdyVldLanes.sv with TVALID as vld and TREADY as rdy. Every
// field is the seeded generator's payload for the lane, so TLAST, TKEEP and
// TSTRB take every value, and every rdy_vld check, pattern and fault applies
// unchanged. An unbound TUSER is driven 0. The checks of the rdy_vld lanes
// print the beat word; the lane's path ends in .uLane.

`include "bfmBenchName.svh"

module axi4StreamSndLane
    import bfmBenchTypes_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter bit NO_BACKPRESSURE = 1'b0,
    parameter bit HAS_USER = 1'b0,
    parameter bit FAULTS = 1'b0,
    parameter bit RESET_FAULT = 1'b0
) (
    axi4_stream_if.src out,
    input benchCountT cyc,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    localparam int unsigned W = $bits(out.tdata) + $bits(out.tstrb) + $bits(out.tkeep) + 1 + $bits(out.tid)
                                + $bits(out.tdest) + (HAS_USER ? $bits(out.tuser) : 0);

    rdy_vld_if #(.data_t(logic [W-1:0])) beat();

    rdyVldSndLane #(`BENCH_NAME(BENCH) .STREAM(STREAM), .NO_BACKPRESSURE(NO_BACKPRESSURE), .FAULTS(FAULTS), .RESET_FAULT(RESET_FAULT)) uLane (
        .out(beat), .cyc, .finished, .pass, .clk, .rst_n);

    assign out.tvalid = beat.vld;
    assign beat.rdy   = out.tready;

    if (HAS_USER) begin: gen_user
        assign {out.tuser, out.tdest, out.tid, out.tlast, out.tkeep, out.tstrb, out.tdata} = beat.data;
    end else begin: gen_noUser
        assign {out.tdest, out.tid, out.tlast, out.tkeep, out.tstrb, out.tdata} = beat.data;
        assign out.tuser = '0;
    end

endmodule: axi4StreamSndLane

module axi4StreamRcvLane
    import bfmBenchTypes_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter bit NO_BACKPRESSURE = 1'b0,
    parameter bit HAS_USER = 1'b0,
    parameter bit FAULTS = 1'b0
) (
    axi4_stream_if.dst in,
    input benchCountT cyc,
    input logic interlock,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    localparam int unsigned W = $bits(in.tdata) + $bits(in.tstrb) + $bits(in.tkeep) + 1 + $bits(in.tid)
                                + $bits(in.tdest) + (HAS_USER ? $bits(in.tuser) : 0);

    rdy_vld_if #(.data_t(logic [W-1:0])) beat();

    rdyVldRcvLane #(`BENCH_NAME(BENCH) .STREAM(STREAM), .NO_BACKPRESSURE(NO_BACKPRESSURE), .FAULTS(FAULTS)) uLane (
        .in(beat), .cyc, .interlock, .finished, .pass, .clk, .rst_n);

    assign beat.vld  = in.tvalid;
    assign in.tready = beat.rdy;

    if (HAS_USER) begin: gen_user
        assign beat.data = {in.tuser, in.tdest, in.tid, in.tlast, in.tkeep, in.tstrb, in.tdata};
    end else begin: gen_noUser
        assign beat.data = {in.tdest, in.tid, in.tlast, in.tkeep, in.tstrb, in.tdata};
    end

endmodule: axi4StreamRcvLane

module axi4StreamRelayLane
    import bfmBenchTypes_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter bit NO_BACKPRESSURE = 1'b0,
    parameter bit HAS_USER = 1'b0,
    parameter bit FAULTS = 1'b0
) (
    axi4_stream_if.dst in,
    axi4_stream_if.src out,
    input benchCountT cyc,
    input logic interlock,
    input clk, rst_n
);
    localparam int unsigned W = $bits(in.tdata) + $bits(in.tstrb) + $bits(in.tkeep) + 1 + $bits(in.tid)
                                + $bits(in.tdest) + (HAS_USER ? $bits(in.tuser) : 0);

    rdy_vld_if #(.data_t(logic [W-1:0])) inBeat();
    rdy_vld_if #(.data_t(logic [W-1:0])) outBeat();

    rdyVldRelayLane #(`BENCH_NAME(BENCH) .STREAM(STREAM), .NO_BACKPRESSURE(NO_BACKPRESSURE), .FAULTS(FAULTS)) uLane (
        .in(inBeat), .out(outBeat), .cyc, .interlock, .clk, .rst_n);

    assign inBeat.vld  = in.tvalid;
    assign in.tready   = inBeat.rdy;
    assign out.tvalid  = outBeat.vld;
    assign outBeat.rdy = out.tready;

    if (HAS_USER) begin: gen_user
        assign inBeat.data = {in.tuser, in.tdest, in.tid, in.tlast, in.tkeep, in.tstrb, in.tdata};
        assign {out.tuser, out.tdest, out.tid, out.tlast, out.tkeep, out.tstrb, out.tdata} = outBeat.data;
    end else begin: gen_noUser
        assign inBeat.data = {in.tdest, in.tid, in.tlast, in.tkeep, in.tstrb, in.tdata};
        assign {out.tdest, out.tid, out.tlast, out.tkeep, out.tstrb, out.tdata} = outBeat.data;
        assign out.tuser = '0;
    end

endmodule: axi4StreamRelayLane
