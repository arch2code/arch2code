// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// One lane of the status and raw benches' RTL sender and receiver. Neither
// type has a handshake: the sender drives a level and the receiver samples it
// at every edge. Value k is payload k+1, so value 0 is all ones and differs
// from the 0 the pins hold out of reset. Value k is held for 1 + levelGap(k+1)
// clocks, where levelGap is the +gap pattern plus +long_hold=<n> clocks before
// value n/2. Each lane prints "XFER <port> <clock> <data>" per value and
// "BENCH_ERROR ..." for the first failed check. The clock is the block's count
// of edges since reset release, so the first edge that can load a value is
// clock BENCH_FIRST_CLOCK.
//
// The design logic uses the rtl-core flop macros. The checks are
// simulation-only and sit in an `ifndef SYNTHESIS region per module.

// Loads value 0 at the edge of clock +snd_first plus levelGap(0), and value k
// 1 + levelGap(k) clocks after value k-1. The receiver sees each value from
// the next clock.
//
// Faults, on a RESET_FAULT lane: +bad_reset_vld drives all ones in reset
// (R8). On a FAULTS lane, at value n/2: +bad_skip drives value n/2+1 in its
// place, +bad_corrupt flips bit 0, +bad_idle holds the value before it one
// clock longer than its pattern, +bad_early loads it one clock early (needs a
// gap at n/2, as +gap=alt has), and +bad_extra loads n+1 values.
module levelSndLane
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
    output logic [W-1:0] data,
    input benchCountT cyc,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

`ifndef SYNTHESIS
    benchCfgT cfg;
    benchCountT longHold;
    bit badResetVld, badSkip, badCorrupt, badIdle, badEarly, badExtra;
    benchCountT nSend;
    string label;

    initial begin
        cfg = benchConfig(BENCH);
        longHold = '0;
        if (cfg.selected) begin
            void'($value$plusargs("long_hold=%d", longHold));
        end
        badResetVld = cfg.selected && RESET_FAULT && $test$plusargs("bad_reset_vld");
        badSkip     = cfg.selected && FAULTS && $test$plusargs("bad_skip");
        badCorrupt  = cfg.selected && FAULTS && $test$plusargs("bad_corrupt");
        badIdle     = cfg.selected && FAULTS && $test$plusargs("bad_idle");
        badEarly    = cfg.selected && FAULTS && $test$plusargs("bad_early");
        badExtra    = cfg.selected && FAULTS && $test$plusargs("bad_extra");
        nSend = cfg.n + (badExtra ? 32'd1 : 32'd0);
        label = $sformatf("%m");
    end
`else
    localparam benchCfgT cfg = BENCH_CFG_SYNTH;
    localparam benchCountT longHold = '0;
    localparam bit badResetVld = 1'b0, badSkip = 1'b0, badCorrupt = 1'b0, badIdle = 1'b0, badEarly = 1'b0,
                   badExtra = 1'b0;
    localparam benchCountT nSend = BENCH_CFG_SYNTH.n;
`endif

    // Idle clocks before value k.
    function automatic benchCountT levelGap(input benchCountT k);
        return benchGap(cfg.gap, cfg.seed, STREAM, k, cfg.n) + (k == cfg.faultAt ? longHold : '0);
    endfunction

    `DFF_INST(logic, started)
    `DFF_INST(benchCountT, idx)
    `DFF_INST(benchCountT, due)
    `DFF_INST(logic [1:0], tail)
    `DFF_INST(logic [W-1:0], q)

    logic load;
    logic [W-1:0] word;

    always_comb begin
        load = rst_n && started && idx < nSend && cyc == due;
        word = W'(benchPayload(cfg.seed, STREAM, 0, W, 64'(idx) + ((badSkip && idx == cfg.faultAt) ? 64'd2 : 64'd1)));
        if (badCorrupt && idx == cfg.faultAt) begin
            word[0] = !word[0];
        end
        data = (badResetVld && !rst_n) ? '1 : q;
        finished = !cfg.selected || (started && idx == nSend && tail == 2'd2);
    end

    always_comb begin
        n_started = cfg.selected;
        n_idx     = idx;
        n_due     = due;
        n_tail    = tail;
        n_q       = q;
        if (!started) begin
            n_due = cfg.sndFirst + levelGap('0);
        end else if (load) begin
            n_idx = idx + 32'd1;
            n_q   = word;
            n_due = cyc + 32'd1 + levelGap(idx + 32'd1);
            if (badIdle && idx + 32'd1 == cfg.faultAt) begin
                n_due = n_due + 32'd1;
            end
            if (badEarly && idx + 32'd1 == cfg.faultAt && levelGap(idx + 32'd1) != '0) begin
                n_due = n_due - 32'd1;
            end
        end else if (idx == nSend && tail != 2'd2) begin
            // Two clocks after the last value, so a receiver has sampled it
            // before the done report.
            n_tail = tail + 2'd1;
        end
    end

`ifndef SYNTHESIS
    // R8 on its own output. Synchronous-reset flops hold their reset value
    // from the second edge in reset, so the check starts there.
    assert property (@(posedge clk) disable iff (badResetVld) (!rst_n && $past(!rst_n)) |-> data == '0)
        else benchAssertFail($sformatf("%s R8: data not 0 in reset", label));

    `DFF_INST(benchCountT, first)
    assign n_first = (load && idx == '0) ? cyc : first;
    assign pass = 1'b1;

    always @(posedge clk) begin
        if (load) begin
            $display("XFER %s %0d %h", label, cyc, word);
            if (idx + 32'd1 == nSend) begin
                $display("RATE %s transfers %0d first %0d last %0d", label, nSend, idx == '0 ? cyc : first, cyc);
            end
        end
    end
`else
    assign pass = 1'b1;
`endif

endmodule: levelSndLane

// Waits for the first value that is not 0, which must come at clock
// +rcv_first plus levelGap(0) (ST1), then checks the pins on every clock: value
// k from its due clock, 1 + levelGap(k) clocks after value k-1, held until
// value k+1 is due (ST2). After value n-1 it keeps checking, and any change is
// a value after the last. It also checks R8 on the pins. On a MID lane under
// +sc_mid the model writes each value 7 ns after the edge, in the low phase,
// and a status or raw dst BFM drives such a write one step after the next
// rising edge, as a handshake dst BFM drives a low-phase answer, so the first
// value is due at clock +rcv_first plus 1 plus levelGap(0) (ST5, RW5).
module levelRcvLane
    import bfmBenchTypes_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter int unsigned W = 1,
    parameter bit MID = 1'b0
) (
    input logic [W-1:0] data,
    input benchCountT cyc,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

`ifndef SYNTHESIS
    benchCfgT cfg;
    benchCountT longHold;
    benchCountT firstAt;
    string label;

    initial begin
        cfg = benchConfig(BENCH);
        longHold = '0;
        if (cfg.selected) begin
            void'($value$plusargs("long_hold=%d", longHold));
        end
        firstAt = cfg.rcvFirst + ((MID && cfg.selected && $test$plusargs("sc_mid")) ? 32'd1 : 32'd0);
        label = $sformatf("%m");
    end
`else
    localparam benchCfgT cfg = BENCH_CFG_SYNTH;
    localparam benchCountT longHold = '0;
    localparam benchCountT firstAt = cfg.rcvFirst;
`endif

    function automatic benchCountT levelGap(input benchCountT k);
        return benchGap(cfg.gap, cfg.seed, STREAM, k, cfg.n) + (k == cfg.faultAt ? longHold : '0);
    endfunction

    function automatic logic [W-1:0] value(input benchCountT k);
        return W'(benchPayload(cfg.seed, STREAM, 0, W, 64'(k) + 64'd1));
    endfunction

    // synced: value 0 has come. idx: the value now due. due: the clock value
    // idx+1 is due.
    `DFF_INST(logic, synced)
    `DFF_INST(benchCountT, idx)
    `DFF_INST(benchCountT, due)

    logic live, arrive, next;
    benchCountT k;
    logic [W-1:0] expected;

    always_comb begin
        live     = rst_n && cfg.selected;
        arrive   = live && !synced && data != '0;
        next     = live && synced && idx + 32'd1 < cfg.n && cyc == due;
        k        = next ? idx + 32'd1 : idx;
        expected = value(k);
        finished = !cfg.selected || (synced && idx + 32'd1 == cfg.n);
    end

    always_comb begin
        n_synced = synced || arrive;
        n_idx    = k;
        n_due    = due;
        if (arrive || next) begin
            n_due = cyc + 32'd1 + levelGap(k + 32'd1);
        end
    end

`ifndef SYNTHESIS
    // R8 on the pins. Synchronous-reset flops hold their reset value from the
    // second edge in reset, so the check starts there.
    assert property (@(posedge clk) (!rst_n && $past(!rst_n)) |-> data == '0)
        else benchAssertFail($sformatf("%s R8: data not 0 in reset", label));

    logic lastHeld, errFirst, errValue, errAfter;

    always_comb begin
        lastHeld = live && synced && idx + 32'd1 == cfg.n;
        errFirst = arrive && cyc != firstAt + levelGap('0);
        errValue = (arrive || (live && synced && !lastHeld)) && data != expected;
        errAfter = lastHeld && data != expected;
    end

    `DFF_INST(logic, bad)
    `DFF_INST(benchCountT, first)
    assign n_bad = bad || errFirst || errValue || errAfter;
    assign n_first = arrive ? cyc : first;
    assign pass = !bad;

    always @(posedge clk) begin
        if (errFirst && !bad) begin
            $display("BENCH_ERROR %s first value at clock %0d, expected at clock %0d", label, cyc,
                     firstAt + levelGap('0));
        end
        if (errValue && !bad) begin
            $display("BENCH_ERROR %s value %0d at clock %0d is %h, expected %h", label, k, cyc, data, expected);
        end
        if (errAfter && !bad) begin
            $display("BENCH_ERROR %s value changed to %h at clock %0d, after the last of %0d values", label, data, cyc,
                     cfg.n);
        end
        if (arrive || next) begin
            $display("XFER %s %0d %h", label, cyc, data);
            if (k + 32'd1 == cfg.n) begin
                $display("RATE %s transfers %0d first %0d last %0d", label, cfg.n, arrive ? cyc : first, cyc);
            end
        end
    end
`else
    assign pass = 1'b1;
`endif

endmodule: levelRcvLane
