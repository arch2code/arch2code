// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// One lane of the external_reg bench's RTL sender, which plays the register
// handler, and owner. Write k carries payload k, and the owner shows the
// written value inverted from the clock after the strobe. One clock after the
// last write the owner shows a marker, payload n of ID 1, with no write
// (ER6). Each lane prints "XFER <port> <clock> <write> <data>" per write and
// "BENCH_ERROR ..." for the first failed check. The clock is the block's
// count of edges since reset release, so the first edge that can write is
// clock BENCH_FIRST_CLOCK.
//
// The design logic uses the rtl-core flop macros. The checks are
// simulation-only and sit in an `ifndef SYNTHESIS region per module, where
// the falling-edge samplers and the +bad_r1 fault are raw processes, as in
// ackLanes.sv.

// Makes the lane's n writes: write k waits benchGap(k) idle clocks, and writes
// come one per clock otherwise. The strobe codes cycle through 2'b01, 2'b10
// and 2'b11 (ER1), and wdata carries other values between strobes (ER2). It
// checks rdata at every edge: 0 out of reset (ER3), each write's value from
// the clock after its strobe (ER4), and the marker two clocks after the last
// write (ER6).
//
// Faults, on a RESET_FAULT lane: +bad_reset_vld strobes in reset (G15). On a
// FAULTS lane, at write n/2: +bad_extra makes n+1 writes, +bad_corrupt flips
// wdata bit 0, +bad_idle adds an idle clock its pattern does not have,
// +bad_early cuts one idle clock from the gap its pattern gives (needs a gap
// at n/2, as +gap=alt has). R1 control: +bad_r1 lowers the strobe from the
// falling edge of its clock to the next falling edge, so the write moves a
// clock later.
module erSndLane
    import bfmBenchTypes_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter int unsigned W = 1,
    parameter bit FAULTS = 1'b0,
    parameter bit RESET_FAULT = 1'b0
) (
    output logic [1:0] write,
    output logic [W-1:0] wdata,
    input logic [W-1:0] rdata,
    input benchCountT cyc,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

`ifndef SYNTHESIS
    benchCfgT cfg;
    bit badResetVld, badExtra, badCorrupt, badIdle, badEarly, badR1;
    benchCountT nSend;
    string label;

    initial begin
        cfg = benchConfig(BENCH);
        badResetVld = cfg.selected && RESET_FAULT && $test$plusargs("bad_reset_vld");
        badExtra    = cfg.selected && FAULTS && $test$plusargs("bad_extra");
        badCorrupt  = cfg.selected && FAULTS && $test$plusargs("bad_corrupt");
        badIdle     = cfg.selected && FAULTS && $test$plusargs("bad_idle");
        badEarly    = cfg.selected && FAULTS && $test$plusargs("bad_early");
        badR1       = cfg.selected && FAULTS && $test$plusargs("bad_r1");
        nSend = cfg.n + (badExtra ? 32'd1 : 32'd0);
        label = $sformatf("%m");
    end
`else
    localparam benchCfgT cfg = BENCH_CFG_SYNTH;
    localparam bit badResetVld = 1'b0, badExtra = 1'b0, badCorrupt = 1'b0, badIdle = 1'b0, badEarly = 1'b0,
                   badR1 = 1'b0;
    localparam benchCountT nSend = BENCH_CFG_SYNTH.n;
`endif

    `DFF_INST(logic, started)
    `DFF_INST(benchCountT, idx)
    `DFF_INST(benchCountT, gapLeft)
    `DFF_INST(logic [1:0], tail)
    `DFF_INST(logic [W-1:0], expRd)

    logic offered, acc;
    logic [1:0] code;
    logic [W-1:0] word;
    // Set by the +bad_r1 fault in the checker region.
    logic r1Low;

    always_comb begin
        offered = started && gapLeft == '0 && idx < nSend;
        code    = 2'(idx % 32'd3) + 2'd1;
        word    = W'(benchPayload(cfg.seed, STREAM, 0, W, 64'(idx)));
        if (badCorrupt && idx == cfg.faultAt) begin
            word[0] = !word[0];
        end
        write = (offered && !r1Low) ? code : (badResetVld && !rst_n) ? 2'b01 : 2'b00;
        wdata = offered ? word : W'(benchPayload(cfg.seed, STREAM, 2, W, 64'(idx)));
        finished = !cfg.selected || (started && idx == nSend && tail == 2'd2);
    end

    assign acc = rst_n && offered && !r1Low;

    always_comb begin
        n_started = cfg.selected;
        n_idx     = idx;
        n_gapLeft = gapLeft;
        n_tail    = tail;
        n_expRd   = expRd;
        if (!started) begin
            n_gapLeft = benchGap(cfg.gap, cfg.seed, STREAM, '0, cfg.n);
        end else if (acc) begin
            n_idx     = idx + 32'd1;
            // No gap after the last write, so the marker check keeps to the
            // owner's clock.
            n_gapLeft = idx + 32'd1 < nSend ? benchGap(cfg.gap, cfg.seed, STREAM, idx + 32'd1, cfg.n) : '0;
            n_expRd   = ~word;
            if (badIdle && idx + 32'd1 == cfg.faultAt) begin
                n_gapLeft = n_gapLeft + 32'd1;
            end
            if (badEarly && idx + 32'd1 == cfg.faultAt && n_gapLeft != '0) begin
                n_gapLeft = n_gapLeft - 32'd1;
            end
        end else if (gapLeft != '0) begin
            n_gapLeft = gapLeft - 32'd1;
        end else if (idx == nSend && tail != 2'd2) begin
            n_tail = tail + 2'd1;
            if (tail == '0) begin
                n_expRd = W'(benchPayload(cfg.seed, STREAM, 1, W, 64'(cfg.n)));
            end
        end
    end

`ifndef SYNTHESIS
    // R8 on its own output. Synchronous-reset flops hold their reset value
    // from the second edge in reset, so the check starts there.
    assert property (@(posedge clk) disable iff (badResetVld) (!rst_n && $past(!rst_n)) |-> write == '0)
        else benchAssertFail($sformatf("%s R8: write strobe in reset", label));

    logic r1Done = 1'b0;
    initial r1Low = 1'b0;

    always @(negedge clk) begin
        if (r1Low) begin
            r1Low <= 1'b0;
        end else if (badR1 && !r1Done && rst_n && offered && idx == cfg.faultAt) begin
            r1Low  <= 1'b1;
            r1Done <= 1'b1;
        end
    end

    logic errRdata;

    always_comb begin
        errRdata = rst_n && started && rdata != expRd;
    end

    `DFF_INST(logic, bad)
    `DFF_INST(benchCountT, first)
    assign n_bad = bad || errRdata;
    assign n_first = (acc && idx == '0) ? cyc : first;
    assign pass = !bad;

    always @(posedge clk) begin
        if (errRdata && !bad) begin
            $display("BENCH_ERROR %s rdata at clock %0d is %h, expected %h", label, cyc, rdata, expRd);
        end
        if (acc) begin
            $display("XFER %s %0d %b %h", label, cyc, write, wdata);
            if (idx + 32'd1 == nSend) begin
                $display("RATE %s transfers %0d first %0d last %0d", label, nSend, idx == '0 ? cyc : first, cyc);
            end
        end
    end
`else
    assign r1Low = 1'b0;
    assign pass = 1'b1;
`endif

endmodule: erSndLane

// Owns the lane's register: takes wdata on each edge with any write bit set
// (ER1) and shows it inverted on rdata from the next clock, a flop. One clock
// after the n-th write it shows the marker. It checks each write against the
// sequence, n of them and none after.
//
// Exact clocks: write k is due one clock after write k-1 plus gap(k), the
// first on +rcv_first plus gap(0), and must come on its due clock, never
// before or after (ER5, ER7). The first write is checked against its clock
// on its own, since the due clock is not known before the first edge out of
// reset. A dst BFM drives a write the model issued in reset one step after
// the first edge out of reset, clock 0, so the owner takes it at clock 1,
// as from an RTL sender, and T2 runs with +rcv_first=1. It also checks R1 (no change of the strobe, or
// of wdata under it, between the falling and the rising edge) and R8 on the
// pins its peer drives.
//
// Faults on a FAULTS lane: +bad_level drives rdata from wdata in the strobe's
// own clock, a level that does not wait for the edge (R10). +bad_rdlate shows
// each value one clock late, through a second flop. +bad_marker shows no
// marker. +bad_nodone is in the block.
module erRcvLane
    import bfmBenchTypes_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter int unsigned W = 1,
    parameter bit FAULTS = 1'b0
) (
    input logic [1:0] write,
    input logic [W-1:0] wdata,
    output logic [W-1:0] rdata,
    input benchCountT cyc,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

`ifndef SYNTHESIS
    benchCfgT cfg;
    bit clockExact, badLevel, badRdlate, badMarker;
    string label;

    initial begin
        cfg = benchConfig(BENCH);
        clockExact = cfg.rateOn;
        badLevel   = cfg.selected && FAULTS && $test$plusargs("bad_level");
        badRdlate  = cfg.selected && FAULTS && $test$plusargs("bad_rdlate");
        badMarker  = cfg.selected && FAULTS && $test$plusargs("bad_marker");
        label = $sformatf("%m");
    end
`else
    localparam benchCfgT cfg = BENCH_CFG_SYNTH;
    localparam bit clockExact = 1'b1;
    localparam bit badLevel = 1'b0, badRdlate = 1'b0, badMarker = 1'b0;
`endif

    `DFF_INST(logic, started)
    `DFF_INST(benchCountT, idx)
    `DFF_INST(benchCountT, due)
    `DFF_INST(logic [W-1:0], q)
    `DFF_INST(logic [W-1:0], qLate)
    `DFF_INST(logic, markerDone)

    logic acc;

    assign n_qLate = q;

    assign acc = rst_n && write != '0;

    always_comb begin
        n_started    = cfg.selected;
        n_idx        = acc ? idx + 32'd1 : idx;
        n_due        = due;
        n_q          = q;
        n_markerDone = markerDone;
        if (acc) begin
            n_q = ~wdata;
        end else if (started && idx == cfg.n && !markerDone) begin
            n_markerDone = 1'b1;
            if (!badMarker) begin
                n_q = W'(benchPayload(cfg.seed, STREAM, 1, W, 64'(cfg.n)));
            end
        end
        if (acc) begin
            n_due = cyc + 32'd1 + benchGap(cfg.gap, cfg.seed, STREAM, idx + 32'd1, cfg.n);
        end else if (!started) begin
            n_due = cfg.rcvFirst + benchGap(cfg.gap, cfg.seed, STREAM, '0, cfg.n);
        end
        rdata = (badLevel && write != '0) ? ~wdata : badRdlate ? qLate : q;
        finished = !cfg.selected || markerDone;
    end

`ifndef SYNTHESIS
    // R8 on the pins the peer drives. Synchronous-reset flops hold their
    // reset value from the second edge in reset, so the check starts there.
    assert property (@(posedge clk) (!rst_n && $past(!rst_n)) |-> write == '0)
        else benchAssertFail($sformatf("%s R8: write strobe in reset", label));

    logic [1:0] writeAtFall;
    logic [W-1:0] wdataAtFall;
    logic fellLive = 1'b0;

    always @(negedge clk) begin
        writeAtFall <= write;
        wdataAtFall <= wdata;
        fellLive    <= rst_n;
    end

    logic [W-1:0] expected;
    logic errR1, errData, errExtra, errFirst, errEarly, errMissed;
    benchCountT firstDue;

    always_comb begin
        expected  = W'(benchPayload(cfg.seed, STREAM, 0, W, 64'(idx)));
        errR1     = fellLive && (write != writeAtFall || (write != '0 && wdata != wdataAtFall));
        errExtra  = acc && idx >= cfg.n;
        errData   = acc && idx < cfg.n && wdata != expected;
        firstDue  = cfg.rcvFirst + benchGap(cfg.gap, cfg.seed, STREAM, '0, cfg.n);
        errFirst  = clockExact && acc && idx == '0 && cyc != firstDue;
        errEarly  = clockExact && acc && idx < cfg.n && cyc < due;
        errMissed = clockExact && rst_n && started && write == '0 && idx < cfg.n && cyc >= due;
    end

    `DFF_INST(logic, bad)
    `DFF_INST(benchCountT, first)
    assign n_bad = bad || errR1 || errExtra || errData || errFirst || errEarly || errMissed;
    assign n_first = (acc && idx == '0) ? cyc : first;
    assign pass = !bad;

    always @(posedge clk) begin
        if (errR1 && !bad) begin
            $display("BENCH_ERROR %s R1: the strobe or its wdata changed between the falling edge and clock %0d", label,
                     cyc);
        end
        if (errExtra && !bad) begin
            $display("BENCH_ERROR %s write %0d beyond the %0d expected, at clock %0d: %h", label, idx, cfg.n, cyc, wdata);
        end
        if (errData && !bad) begin
            $display("BENCH_ERROR %s write %0d is %h, expected %h", label, idx, wdata, expected);
        end
        if (errFirst && !bad) begin
            $display("BENCH_ERROR %s first write at clock %0d, expected clock %0d", label, cyc, firstDue);
        end
        if (errEarly && !bad) begin
            $display("BENCH_ERROR %s write %0d at clock %0d, before its due clock %0d", label, idx, cyc, due);
        end
        if (errMissed && !bad) begin
            $display("BENCH_ERROR %s no write at clock %0d, write %0d due at clock %0d", label, cyc, idx, due);
        end
        if (acc) begin
            $display("XFER %s %0d %b %h", label, cyc, write, wdata);
            if (idx + 32'd1 == cfg.n) begin
                $display("RATE %s transfers %0d first %0d last %0d", label, cfg.n, idx == '0 ? cyc : first, cyc);
            end
        end
    end
`else
    assign pass = 1'b1;
`endif

endmodule: erRcvLane
