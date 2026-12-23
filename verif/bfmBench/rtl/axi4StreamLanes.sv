// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// One lane of the axi4_stream bench's RTL sender, relay and receiver. Each
// packs a beat's signals into one word, {TUSER, TDEST, TID, TLAST, TKEEP,
// TSTRB, TDATA} with TUSER only when HAS_USER is set, and runs it through the
// rdy_vld lane of rdyVldLanes.sv with TVALID as vld and TREADY as rdy. Every
// field is the seeded generator's payload for the lane, so TLAST, TKEEP and
// TSTRB take every value, and every rdy_vld check, pattern and fault applies
// unchanged. An unbound TUSER is driven 0. The checks of the rdy_vld lanes
// print the beat word; the lane's path ends in .uLane.
//
// A lane with MC set carries packets of a multicycle channel, so TLAST marks
// each burst's last beat instead of taking the payload's bit. The sender
// drives it from asBurstLast(), and the receiver checks it there, then hands
// the rdy_vld lane the payload's bit so that lane's checks apply unchanged.
// Faults on a sender lane with TLAST_FAULT set, which needs MC set:
//   +bad_tlast      inverts TLAST on transfer n/2 (AS_MC_FIXED)
//   +bad_tlast_end  clears TLAST on the last beat of the burst that holds
//                   transfer n/2 (AS_MC_FIXED)
//   +bad_tlast_run  clears TLAST on transfers n/2 to n/2+7, so the burst
//                   runs past MC_AS_BEATS beats (AS_MC_CYCLE)
// On a NO_BACKPRESSURE lane, +honour_rdy makes the rdy_vld lane hold each
// beat until TREADY, so the transfer count follows TREADY too (RV11).

`include "bfmBenchName.svh"

localparam int unsigned AS_MC_NONE  = 0;
localparam int unsigned AS_MC_FIXED = 1;
localparam int unsigned AS_MC_CYCLE = 2;

// Whether transfer k of n is a burst's last beat: every fourth beat under
// AS_MC_FIXED, else the last of each burst of the cycle 3, 1, 4, 2; and the
// n-th, which ends the last burst early. mcBursts() in model/mcLanes.h.
function automatic logic asBurstLast(input int unsigned mc, input bfmBenchTypes_package::benchCountT k,
                                     input bfmBenchTypes_package::benchCountT n);
    bfmBenchTypes_package::benchCountT r;
    if (k + 32'd1 == n) begin
        return 1'b1;
    end
    if (mc == AS_MC_FIXED) begin
        return k % 32'd4 == 32'd3;
    end
    r = k % 32'd10;
    return r == 32'd2 || r == 32'd3 || r == 32'd7 || r == 32'd9;
endfunction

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
    parameter bit RESET_FAULT = 1'b0,
    parameter int unsigned MC = AS_MC_NONE,
    parameter bit TLAST_FAULT = 1'b0
) (
    axi4_stream_if.src out,
    input benchCountT cyc,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

    localparam int unsigned W = $bits(out.tdata) + $bits(out.tstrb) + $bits(out.tkeep) + 1 + $bits(out.tid)
                                + $bits(out.tdest) + (HAS_USER ? $bits(out.tuser) : 0);

    rdy_vld_if #(.data_t(logic [W-1:0])) beat();

    rdyVldSndLane #(`BENCH_NAME(BENCH) .STREAM(STREAM), .NO_BACKPRESSURE(NO_BACKPRESSURE), .FAULTS(FAULTS), .RESET_FAULT(RESET_FAULT)) uLane (
        .out(beat), .cyc, .finished, .pass, .clk, .rst_n);

    assign out.tvalid = beat.vld;
    assign beat.rdy   = out.tready;

`ifndef SYNTHESIS
    benchCfgT cfg;
    bit badTlast, badTlastEnd, badTlastRun, honourRdy;
    initial begin
        cfg = benchConfig(BENCH);
        honourRdy   = cfg.selected && NO_BACKPRESSURE && $test$plusargs("honour_rdy");
        // $test$plusargs matches a prefix, so +bad_tlast excludes the longer names.
        badTlast    = cfg.selected && TLAST_FAULT && MC == AS_MC_FIXED && $test$plusargs("bad_tlast")
                      && !$test$plusargs("bad_tlast_end") && !$test$plusargs("bad_tlast_run");
        badTlastEnd = cfg.selected && TLAST_FAULT && MC == AS_MC_FIXED && $test$plusargs("bad_tlast_end");
        badTlastRun = cfg.selected && TLAST_FAULT && MC == AS_MC_CYCLE && $test$plusargs("bad_tlast_run");
    end
`else
    localparam benchCfgT cfg = BENCH_CFG_SYNTH;
    localparam bit badTlast = 1'b0;
    localparam bit badTlastEnd = 1'b0;
    localparam bit badTlastRun = 1'b0;
    localparam bit honourRdy = 1'b0;
`endif

    // Transfers so far, for TLAST.
    `DFF_INST(benchCountT, k)
    assign n_k = k + benchCountT'(rst_n && out.tvalid && (out.tready || (NO_BACKPRESSURE && !honourRdy)));

    logic payloadLast, tlast;
    always_comb begin
        tlast = payloadLast;
        if (MC != AS_MC_NONE) begin
            tlast = (asBurstLast(MC, k, cfg.n) ^ (badTlast && k == cfg.faultAt))
                    && !(badTlastEnd && k == (cfg.faultAt | benchCountT'(3)))
                    && !(badTlastRun && k >= cfg.faultAt && k < cfg.faultAt + benchCountT'(8));
        end
    end
    assign out.tlast = tlast;

    if (HAS_USER) begin: gen_user
        assign {out.tuser, out.tdest, out.tid, payloadLast, out.tkeep, out.tstrb, out.tdata} = beat.data;
    end else begin: gen_noUser
        assign {out.tdest, out.tid, payloadLast, out.tkeep, out.tstrb, out.tdata} = beat.data;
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
    parameter bit FAULTS = 1'b0,
    parameter int unsigned MC = AS_MC_NONE,
    parameter int unsigned BEATS = 1
) (
    axi4_stream_if.dst in,
    input benchCountT cyc,
    input logic interlock,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

    localparam int unsigned W = $bits(in.tdata) + $bits(in.tstrb) + $bits(in.tkeep) + 1 + $bits(in.tid)
                                + $bits(in.tdest) + (HAS_USER ? $bits(in.tuser) : 0);
    localparam int unsigned LAST_BIT = $bits(in.tdata) + $bits(in.tstrb) + $bits(in.tkeep);

    rdy_vld_if #(.data_t(logic [W-1:0])) beat();
    logic lanePass;

    rdyVldRcvLane #(`BENCH_NAME(BENCH) .STREAM(STREAM), .NO_BACKPRESSURE(NO_BACKPRESSURE), .BEATS(BEATS), .FAULTS(FAULTS)) uLane (
        .in(beat), .cyc, .interlock, .finished, .pass(lanePass), .clk, .rst_n);

    assign beat.vld  = in.tvalid;
    assign in.tready = beat.rdy;

`ifndef SYNTHESIS
    benchCfgT cfg;
    string label;
    initial begin
        cfg = benchConfig(BENCH);
        label = $sformatf("%m");
    end
`else
    localparam benchCfgT cfg = BENCH_CFG_SYNTH;
`endif

    // Transfers so far, for TLAST.
    `DFF_INST(benchCountT, k)
    logic xfer;
    assign xfer = rst_n && in.tvalid && in.tready;
    assign n_k = k + benchCountT'(xfer);

    logic [191:0] word;
    logic tlast;
    always_comb begin
        word = benchPayload(cfg.seed, STREAM, 0, W, 64'(k));
        tlast = MC != AS_MC_NONE ? word[LAST_BIT] : in.tlast;
    end

    if (HAS_USER) begin: gen_user
        assign beat.data = {in.tuser, in.tdest, in.tid, tlast, in.tkeep, in.tstrb, in.tdata};
    end else begin: gen_noUser
        assign beat.data = {in.tdest, in.tid, tlast, in.tkeep, in.tstrb, in.tdata};
    end

`ifndef SYNTHESIS
    logic errTlast;
    assign errTlast = MC != AS_MC_NONE && xfer && k < cfg.n && in.tlast != asBurstLast(MC, k, cfg.n);

    `DFF_INST(logic, tlastBad)
    assign n_tlastBad = tlastBad || errTlast;
    assign pass = lanePass && !tlastBad;

    always @(posedge clk) begin
        if (errTlast && !tlastBad) begin
            $display("BENCH_ERROR %s TLAST %0d on transfer %0d, expected %0d", label, in.tlast, k, !in.tlast);
        end
    end
`else
    assign pass = lanePass;
`endif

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
