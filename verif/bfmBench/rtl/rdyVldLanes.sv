// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// One lane of the rdy_vld bench's RTL sender, relay and receiver. Each lane
// prints "XFER <port> <clock> <data>" per transfer and "BENCH_ERROR ..." for
// the first failed check. The clock is the block's count of edges since reset
// release, so the first edge that can transfer is clock BENCH_FIRST_CLOCK.
//
// The design logic uses the rtl-core flop macros. The checks are
// simulation-only and sit in an `ifndef SYNTHESIS region per module. In
// those regions the falling-edge samplers and the faults that act on the
// falling edge are raw processes, because a flop on the falling edge is what
// rule R1 forbids, so only a raw process can break it or see it broken. The
// test plan records this as a bench-only departure from rtl-core.
//
// +rdy_mode=<m> sets how an RTL relay or receiver drives ready: reg (its
// pattern, default), comb (the receiver's ready follows its own vld, RV1) or
// data (ready falls for one clock on a fresh beat whose bit 0 is 0, so it
// follows its own data, G18).

localparam int unsigned RV_RDY_REG  = 0;
localparam int unsigned RV_RDY_COMB = 1;
localparam int unsigned RV_RDY_DATA = 2;

`ifndef SYNTHESIS
function automatic int unsigned rvRdyModeOf(input string s);
    if (s == "" || s == "reg") begin
        return RV_RDY_REG;
    end
    if (s == "comb") begin
        return RV_RDY_COMB;
    end
    if (s == "data") begin
        return RV_RDY_DATA;
    end
    $fatal(1, "bench: unknown rdy_mode '%s'", s);
    return RV_RDY_REG;
endfunction
`endif

// Sends the lane's n payloads. Transfer k waits benchGap(k) idle clocks, then
// holds vld and data until the transfer. Lane N ignores rdy.
//
// While nothing downstream refuses (+relay_stall=none, +stall=none,
// +rdy_mode other than data; lane N always) every transfer must land on the
// clock its own gap pattern gives, from BENCH_FIRST_CLOCK: G2, G4, G16.
//
// Faults on a RESET_FAULT lane: +bad_reset_vld raises vld in reset, with this
// lane's own R8 check off, so the next hop's check must catch it (G15). On a
// FAULTS lane, at transfer n/2: +bad_drop skips a payload and sends n-1, +bad_extra sends
// n+1, +bad_dup repeats one, +bad_corrupt flips bit 0, +bad_reorder swaps
// two, +bad_idle adds an idle clock its pattern does not have (G17);
// +bad_r1 flips data bit 0 on the falling edge for one clock, +bad_r3
// lowers vld for one clock after the first refusal from n/2 on, and
// +bad_change, from n/2 on, flips data bit 0 with vld held for the clock
// after the first refusal, once; data depends on flops only, so a relay
// whose rdy follows data bit 0 forms no combinational loop. +bad_r2
// raises vld only while rdy is high, for the whole run (S4 controls). On lane
// N, +honour_rdy holds each payload until rdy is high, which a
// backpressure: false producer may do (RV11).
module rdyVldSndLane
    import bfmBenchTypes_package::*;
    import rdyVld_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter bit NO_BACKPRESSURE = 1'b0,
    parameter bit FAULTS = 1'b0,
    parameter bit RESET_FAULT = 1'b0
) (
    rdy_vld_if.src out,
    input benchCountT cyc,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

    localparam int unsigned W = $bits(out.data);

`ifndef SYNTHESIS
    benchCfgT cfg;
    bit clockExact;
    bit badResetVld, badDrop, badExtra, badDup, badCorrupt, badReorder, badIdle, badR1, badR2, badR3, badChange;
    bit honourRdy;
    benchCountT nSend;
    string label;

    initial begin
        cfg = benchConfig(BENCH);
        clockExact = cfg.rateOn && (NO_BACKPRESSURE || (cfg.relayStall == BENCH_MODE_NONE && cfg.stall == BENCH_MODE_NONE
                                                        && rvRdyModeOf(cfg.rdyMode) != RV_RDY_DATA));
        badResetVld = cfg.selected && RESET_FAULT && $test$plusargs("bad_reset_vld");
        badDrop     = cfg.selected && FAULTS && $test$plusargs("bad_drop");
        badExtra    = cfg.selected && FAULTS && $test$plusargs("bad_extra");
        badDup      = cfg.selected && FAULTS && $test$plusargs("bad_dup");
        badCorrupt  = cfg.selected && FAULTS && $test$plusargs("bad_corrupt");
        badReorder  = cfg.selected && FAULTS && $test$plusargs("bad_reorder");
        badIdle     = cfg.selected && FAULTS && $test$plusargs("bad_idle");
        badR1       = cfg.selected && FAULTS && $test$plusargs("bad_r1");
        badR2       = cfg.selected && FAULTS && $test$plusargs("bad_r2");
        badR3       = cfg.selected && FAULTS && $test$plusargs("bad_r3");
        badChange   = cfg.selected && FAULTS && $test$plusargs("bad_change");
        honourRdy   = cfg.selected && NO_BACKPRESSURE && $test$plusargs("honour_rdy");
        nSend = cfg.n + (badExtra ? 32'd1 : 32'd0) - (badDrop ? 32'd1 : 32'd0);
        label = $sformatf("%m");
    end
`else
    localparam benchCfgT cfg = BENCH_CFG_SYNTH;
    localparam bit clockExact = 1'b1;
    localparam bit badResetVld = 1'b0, badDrop = 1'b0, badExtra = 1'b0, badDup = 1'b0, badCorrupt = 1'b0,
                   badReorder = 1'b0, badIdle = 1'b0, badR1 = 1'b0, badR2 = 1'b0, badR3 = 1'b0, badChange = 1'b0;
    localparam bit honourRdy = 1'b0;
    localparam benchCountT nSend = BENCH_CFG_SYNTH.n;
`endif

    `DFF_INST(logic, started)
    `DFF_INST(benchCountT, idx)
    `DFF_INST(benchCountT, gapLeft)
    `DFF_INST(benchCountT, expClock)
    `DFF_INST(logic, withdraw)
    `DFF_INST(logic, withdrawn)
    `DFF_INST(logic, change)
    `DFF_INST(logic, changed)

    logic xfer;
    logic [191:0] word;
    // Set by the +bad_r1 fault in the checker region.
    logic r1Flip;

    // The payload index the sender puts on transfer i, which a fault changes.
    function automatic benchCountT payIndex(input benchCountT i);
        if (badDrop && i >= cfg.faultAt) begin
            return i + 32'd1;
        end
        if (badDup && i >= cfg.faultAt) begin
            return i - 32'd1;
        end
        if (badReorder && i == cfg.faultAt) begin
            return cfg.faultAt + 32'd1;
        end
        if (badReorder && i == cfg.faultAt + 32'd1) begin
            return cfg.faultAt;
        end
        return i;
    endfunction

    always_comb begin
        word = benchPayload(cfg.seed, STREAM, 0, W, 64'(payIndex(idx)));
        if (badCorrupt && idx == cfg.faultAt) begin
            word[0] = !word[0];
        end
        word[0] = word[0] ^ r1Flip ^ change;
        out.data = W'(word);
    end

    // Kept apart from the data path, which the relay's ready may follow
    // under +rdy_mode=data, so +bad_r2's vld from rdy makes no loop.
    always_comb begin
        out.vld = (started && gapLeft == '0 && idx < nSend && !withdraw && (out.rdy || !badR2)) || (badResetVld && !rst_n);
        xfer = rst_n && out.vld && (out.rdy || (NO_BACKPRESSURE && !honourRdy));
        finished = !cfg.selected || (started && idx == nSend);
    end

    always_comb begin
        n_started   = cfg.selected;
        n_idx       = idx;
        n_gapLeft   = gapLeft;
        n_expClock  = expClock;
        n_withdraw  = badR3 && !withdrawn && idx >= cfg.faultAt && out.vld && !out.rdy;
        n_withdrawn = withdrawn || n_withdraw;
        n_changed   = changed || change;
        n_change    = badChange && !n_changed && idx >= cfg.faultAt && out.vld && !out.rdy;
        if (!started) begin
            n_gapLeft  = benchGap(cfg.gap, cfg.seed, STREAM, '0, cfg.n);
            n_expClock = benchCountT'(BENCH_FIRST_CLOCK) + benchGap(cfg.gap, cfg.seed, STREAM, '0, cfg.n);
        end else if (xfer) begin
            n_idx      = idx + 32'd1;
            n_gapLeft  = benchGap(cfg.gap, cfg.seed, STREAM, idx + 32'd1, cfg.n);
            n_expClock = expClock + 32'd1 + benchGap(cfg.gap, cfg.seed, STREAM, idx + 32'd1, cfg.n);
            if (badIdle && idx + 32'd1 == cfg.faultAt) begin
                n_gapLeft = n_gapLeft + 32'd1;
            end
        end else if (gapLeft != '0) begin
            n_gapLeft = gapLeft - 32'd1;
        end
    end

`ifndef SYNTHESIS
    // R8 on its own output. Synchronous-reset flops hold their reset value
    // from the second edge in reset, so the check starts there.
    assert property (@(posedge clk) disable iff (badResetVld) (!rst_n && $past(!rst_n)) |-> !out.vld)
        else benchAssertFail($sformatf("%s R8: vld high in reset", label));

    // R1 compares a pin at each rising edge with its value at the falling
    // edge before, so it starts once a falling edge has passed out of reset.
    logic rdyAtFall;
    logic fellLive = 1'b0;
    logic r1Done = 1'b0;
    initial r1Flip = 1'b0;

    always @(negedge clk) begin
        rdyAtFall <= out.rdy;
        fellLive  <= rst_n;
        if (r1Flip) begin
            r1Flip <= 1'b0;
        end else if (badR1 && !r1Done && rst_n && started && idx == cfg.faultAt) begin
            r1Flip <= 1'b1;
            r1Done <= 1'b1;
        end
    end

    logic errR1, errClock;

    always_comb begin
        errR1 = fellLive && (cfg.delayed ? (rdyAtFall && !out.rdy) : (out.rdy != rdyAtFall));
        errClock = clockExact && xfer && cyc != expClock;
    end

    `DFF_INST(logic, bad)
    `DFF_INST(benchCountT, first)
    assign n_bad = bad || errR1 || errClock;
    assign n_first = (xfer && idx == '0) ? cyc : first;
    assign pass = !bad;

    always @(posedge clk) begin
        if (errR1 && !bad) begin
            $display("BENCH_ERROR %s R1: rdy changed between the falling edge and clock %0d", label, cyc);
        end
        if (errClock && !bad) begin
            $display("BENCH_ERROR %s transfer %0d at clock %0d, expected clock %0d", label, idx, cyc, expClock);
        end
        if (xfer) begin
            $display("XFER %s %0d %h", label, cyc, out.data);
            if (idx + 32'd1 == nSend) begin
                $display("RATE %s transfers %0d first %0d last %0d", label, nSend, idx == '0 ? cyc : first, cyc);
            end
        end
    end
`else
    assign r1Flip = 1'b0;
    assign pass = 1'b1;
`endif

endmodule: rdyVldSndLane

// Receives and checks the lane's payloads: n of them, and none after. Ready,
// per +rdy_mode: the +stall pattern, its own vld, or its own data. Lane N
// holds ready high.
//
// Exact clocks: beat k must transfer on the first clock at or after its due
// clock on which ready is high, and never before. The first beat is due on
// +rcv_first plus gap(0), and beat k one clock after beat k-1 plus gap(k).
// That holds while the relay does not refuse (+relay_stall=none), ready does
// not follow data, and at most one of +gap and +stall is set: G2, G3, G4,
// G16. Under a stall pattern vld must be seen high with ready low at least
// once (R2, G13).
//
// BEATS is the lane's burst length. Under +rcv_store_bursts a model relay
// upstream reads each burst from a src BFM, which hands it over once its last
// beat has transferred, so the first beat is due BEATS-1 clocks later; with a
// gap pattern as well the clocks of a burst lane are not followed. BEATS 0 is
// a burst length that changes from burst to burst, whose clocks are not
// followed under +rcv_store_bursts.
//
// Faults: +bad_lower drops a FAULTS lane's ready after the sample point once,
// at transfer n/2, from a falling-edge flop (RV7; it also breaks R1).
// +bad_stall stalls lane N for RV_STALL_CLOCKS clocks at transfer n/2 (RV8).
// +bad_comb lowers a FAULTS lane's ready while interlock (lane C's vld) is
// high, an interlock between ports (R13). +bad_nodone is in the block.
module rdyVldRcvLane
    import bfmBenchTypes_package::*;
    import rdyVld_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter bit NO_BACKPRESSURE = 1'b0,
    parameter int unsigned BEATS = 1,
    parameter bit FAULTS = 1'b0
) (
    rdy_vld_if.dst in,
    input benchCountT cyc,
    input logic interlock,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

    localparam int unsigned W = $bits(in.data);

`ifndef SYNTHESIS
    benchCfgT cfg;
    int unsigned rdyMode;
    bit clockExact, checkR2, badLower, badStall, badComb;
    benchCountT storeWait;
    string label;

    initial begin
        cfg = benchConfig(BENCH);
        rdyMode = NO_BACKPRESSURE ? RV_RDY_REG : rvRdyModeOf(cfg.rdyMode);
        storeWait = cfg.selected && $test$plusargs("rcv_store_bursts") && BEATS != 0 ? benchCountT'(BEATS - 1) : '0;
        clockExact = cfg.rateOn && cfg.relayStall == BENCH_MODE_NONE && rdyMode != RV_RDY_DATA
                     && (cfg.gap == BENCH_MODE_NONE || cfg.stall == BENCH_MODE_NONE || NO_BACKPRESSURE)
                     && !(storeWait != '0 && cfg.gap != BENCH_MODE_NONE)
                     && !(BEATS == 0 && cfg.selected && $test$plusargs("rcv_store_bursts"));
        checkR2  = cfg.stall != BENCH_MODE_NONE && rdyMode == RV_RDY_REG && !NO_BACKPRESSURE;
        badLower = cfg.selected && FAULTS && $test$plusargs("bad_lower");
        badStall = cfg.selected && NO_BACKPRESSURE && $test$plusargs("bad_stall");
        badComb  = cfg.selected && FAULTS && $test$plusargs("bad_comb");
        label = $sformatf("%m");
    end
`else
    localparam benchCfgT cfg = BENCH_CFG_SYNTH;
    localparam int unsigned rdyMode = RV_RDY_REG;
    localparam bit clockExact = 1'b1;
    localparam bit checkR2 = 1'b0;
    localparam bit badLower = 1'b0, badStall = 1'b0, badComb = 1'b0;
    localparam benchCountT storeWait = '0;
`endif

    `DFF_INST(logic, started)
    `DFF_INST(benchCountT, idx)
    `DFF_INST(benchCountT, due)
    `DFF_INST(logic, held)
    `DFF_INST(benchCountT, stallLeft)
    `DFF_INST(logic, stalled)

    logic [W-1:0] dataBits;
    logic rdyBase;
    logic xfer;
    // Set by the +bad_lower fault in the checker region.
    logic lowerNow;

    always_comb begin
        dataBits = in.data;
        if (NO_BACKPRESSURE) begin
            rdyBase = stallLeft == '0;
        end else begin
            case (rdyMode)
                RV_RDY_COMB: rdyBase = in.vld;
                RV_RDY_DATA: rdyBase = !(in.vld && !dataBits[0] && !held);
                default:     rdyBase = benchReady(cfg.stall, cfg.seed, STREAM, cyc);
            endcase
        end
        in.rdy = rdyBase && !lowerNow && !(badComb && interlock);
        xfer = rst_n && in.vld && in.rdy;
        finished = !cfg.selected || idx >= cfg.n;
    end

    always_comb begin
        n_started   = cfg.selected;
        n_idx       = xfer ? idx + 32'd1 : idx;
        n_due       = due;
        n_held      = xfer ? 1'b0 : (in.vld && !in.rdy) ? 1'b1 : held;
        n_stallLeft = stallLeft != '0 ? stallLeft - 32'd1 : stallLeft;
        n_stalled   = stalled;
        if (!started) begin
            n_due = cfg.rcvFirst + storeWait + benchGap(cfg.gap, cfg.seed, STREAM, '0, cfg.n);
        end else if (xfer) begin
            n_due = cyc + 32'd1 + benchGap(cfg.gap, cfg.seed, STREAM, idx + 32'd1, cfg.n);
        end
        if (badStall && !stalled && idx == cfg.faultAt) begin
            n_stallLeft = benchCountT'(RV_STALL_CLOCKS);
            n_stalled   = 1'b1;
        end
    end

`ifndef SYNTHESIS
    // R3 and R8 on the pins a BFM or an RTL sender drives. Synchronous-reset
    // flops hold their reset value from the second edge in reset, so the R8
    // check starts there.
    assert property (@(posedge clk) disable iff (!rst_n) (in.vld && !in.rdy) |=> (in.vld && $stable(in.data)))
        else benchAssertFail($sformatf("%s R3: vld or data changed before the transfer", label));
    assert property (@(posedge clk) (!rst_n && $past(!rst_n)) |-> !in.vld)
        else benchAssertFail($sformatf("%s R8: vld high in reset", label));

    logic vldAtFall;
    logic [W-1:0] dataAtFall;
    logic fellLive = 1'b0;
    logic lowered = 1'b0;
    initial lowerNow = 1'b0;

    // +bad_lower: ready low from the falling edge after the sample point to
    // the next falling edge.
    always @(negedge clk) begin
        vldAtFall  <= in.vld;
        dataAtFall <= in.data;
        fellLive   <= rst_n;
        if (lowerNow) begin
            lowerNow <= 1'b0;
        end else if (badLower && !lowered && rst_n && idx == cfg.faultAt && in.vld && in.rdy) begin
            lowerNow <= 1'b1;
            lowered  <= 1'b1;
        end
    end

    `DFF_INST(logic, refuseSeen)
    logic [W-1:0] expected;
    logic errR1, errExtra, errData, errEarly, errMissed, errR2;

    always_comb begin
        expected  = W'(benchPayload(cfg.seed, STREAM, 0, W, 64'(idx)));
        errR1     = fellLive && (in.vld != vldAtFall || (in.vld && dataBits != dataAtFall));
        errExtra  = xfer && idx >= cfg.n;
        errData   = xfer && idx < cfg.n && dataBits != expected;
        errEarly  = clockExact && xfer && idx < cfg.n && cyc < due;
        errMissed = clockExact && rst_n && started && in.rdy && !in.vld && idx < cfg.n && cyc >= due;
        errR2     = checkR2 && xfer && idx + 32'd1 == cfg.n && !refuseSeen;
    end

    `DFF_INST(logic, bad)
    `DFF_INST(benchCountT, first)
    assign n_bad = bad || errR1 || errExtra || errData || errEarly || errMissed || errR2;
    assign n_refuseSeen = refuseSeen || (rst_n && in.vld && !in.rdy);
    assign n_first = (xfer && idx == '0) ? cyc : first;
    assign pass = !bad;

    always @(posedge clk) begin
        if (errR1 && !bad) begin
            $display("BENCH_ERROR %s R1: vld or data changed between the falling edge and clock %0d", label, cyc);
        end
        if (errExtra && !bad) begin
            $display("BENCH_ERROR %s transfer %0d beyond the %0d expected, at clock %0d: %h", label, idx, cfg.n, cyc, dataBits);
        end
        if (errData && !bad) begin
            $display("BENCH_ERROR %s transfer %0d is %h, expected %h", label, idx, dataBits, expected);
        end
        if (errEarly && !bad) begin
            $display("BENCH_ERROR %s transfer %0d at clock %0d, before its due clock %0d", label, idx, cyc, due);
        end
        if (errMissed && !bad) begin
            $display("BENCH_ERROR %s ready at clock %0d with no beat offered, transfer %0d due at clock %0d", label, cyc, idx, due);
        end
        if (errR2 && !bad) begin
            $display("BENCH_ERROR %s R2: vld never seen high with ready low under a stall pattern", label);
        end
        if (xfer) begin
            $display("XFER %s %0d %h", label, cyc, in.data);
            if (idx + 32'd1 == cfg.n) begin
                $display("RATE %s transfers %0d first %0d last %0d", label, cfg.n, idx == '0 ? cyc : first, cyc);
            end
        end
    end
`else
    assign lowerNow = 1'b0;
    assign pass = 1'b1;
`endif

endmodule: rdyVldRcvLane

// A two-entry stage. Input ready follows the fill level, the +relay_stall
// pattern and, under +rdy_mode=data, its own data (G18): low for one clock
// while data bit 0 is 0, and high again once vld has been refused. It never
// follows vld, so the +bad_r2 sender, whose vld follows ready, makes no loop,
// and never the output side, so the lane has no combinational path between
// its ports (R13). Lane N ignores the pattern. It prints XFER on both ports.
//
// Exact clocks, while the receiver does not refuse (+stall=none, +rdy_mode
// other than data): input beat k must transfer on the first clock at or
// after its due clock on which the pattern allows it, and never before; the
// first is due on BENCH_FIRST_CLOCK plus gap(0), and beat k one clock after
// beat k-1 plus gap(k). The output must never be refused. Under a relay
// pattern vld must be seen high with ready low at least once (R2, RV6, G13).
// Either port passing its n-th transfer is an error.
//
// Fault: +bad_comb lowers a FAULTS lane's input ready while interlock (lane
// C's input vld) is high, an interlock between ports (R13).
module rdyVldRelayLane
    import bfmBenchTypes_package::*;
    import rdyVld_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter bit NO_BACKPRESSURE = 1'b0,
    parameter bit FAULTS = 1'b0
) (
    rdy_vld_if.dst in,
    rdy_vld_if.src out,
    input benchCountT cyc,
    input logic interlock,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

    localparam int unsigned W = $bits(in.data);

`ifndef SYNTHESIS
    benchCfgT cfg;
    int unsigned rdyMode;
    bit clockExact, checkR2, badComb;
    string label;

    initial begin
        cfg = benchConfig(BENCH);
        rdyMode = NO_BACKPRESSURE ? RV_RDY_REG : rvRdyModeOf(cfg.rdyMode);
        clockExact = cfg.rateOn && cfg.stall == BENCH_MODE_NONE && rvRdyModeOf(cfg.rdyMode) != RV_RDY_DATA
                     && (cfg.gap == BENCH_MODE_NONE || cfg.relayStall == BENCH_MODE_NONE || NO_BACKPRESSURE);
        checkR2 = cfg.relayStall != BENCH_MODE_NONE && rdyMode == RV_RDY_REG && !NO_BACKPRESSURE;
        badComb = cfg.selected && FAULTS && $test$plusargs("bad_comb");
        label = $sformatf("%m");
    end
`else
    localparam benchCfgT cfg = BENCH_CFG_SYNTH;
    localparam int unsigned rdyMode = RV_RDY_REG;
    localparam bit clockExact = 1'b1;
    localparam bit checkR2 = 1'b0;
    localparam bit badComb = 1'b0;
`endif

    `DFFNR_INST(logic [1:0][W-1:0], entries)
    `DFF_INST(logic, wrPtr)
    `DFF_INST(logic, rdPtr)
    `DFF_INST(logic [1:0], count)
    `DFF_INST(logic, started)
    `DFF_INST(benchCountT, inIdx)
    `DFF_INST(benchCountT, outIdx)
    `DFF_INST(benchCountT, inDue)
    `DFF_INST(logic, held)

    logic [W-1:0] dataBits;
    logic allowed;
    logic push, pop;

    always_comb begin
        dataBits = in.data;
        allowed  = NO_BACKPRESSURE || benchReady(cfg.relayStall, cfg.seed, STREAM, cyc);
        in.rdy   = count != 2'd2 && allowed && !(rdyMode == RV_RDY_DATA && !dataBits[0] && !held)
                   && !(badComb && interlock);
    end

    always_comb begin
        out.vld  = count != '0;
        out.data = entries[rdPtr];
        push = rst_n && in.vld && in.rdy;
        pop  = rst_n && out.vld && out.rdy;
    end

    always_comb begin
        n_entries = entries;
        n_wrPtr   = wrPtr;
        n_rdPtr   = rdPtr;
        if (push) begin
            n_entries[wrPtr] = in.data;
            n_wrPtr = !wrPtr;
        end
        if (pop) begin
            n_rdPtr = !rdPtr;
        end
        n_count   = count + 2'(push) - 2'(pop);
        n_started = cfg.selected;
        n_inIdx   = push ? inIdx + 32'd1 : inIdx;
        n_outIdx  = pop ? outIdx + 32'd1 : outIdx;
        n_held    = push ? 1'b0 : (in.vld && !in.rdy) ? 1'b1 : held;
        n_inDue   = inDue;
        if (!started) begin
            n_inDue = benchCountT'(BENCH_FIRST_CLOCK) + benchGap(cfg.gap, cfg.seed, STREAM, '0, cfg.n);
        end else if (push) begin
            n_inDue = cyc + 32'd1 + benchGap(cfg.gap, cfg.seed, STREAM, inIdx + 32'd1, cfg.n);
        end
    end

`ifndef SYNTHESIS
    // R3 and R8 on the input pins. Synchronous-reset flops hold their reset
    // value from the second edge in reset, so the R8 check starts there.
    assert property (@(posedge clk) disable iff (!rst_n) (in.vld && !in.rdy) |=> (in.vld && $stable(in.data)))
        else benchAssertFail($sformatf("%s R3: vld or data changed before the transfer", label));
    assert property (@(posedge clk) (!rst_n && $past(!rst_n)) |-> !in.vld)
        else benchAssertFail($sformatf("%s R8: vld high in reset", label));

    logic vldAtFall, rdyAtFall;
    logic [W-1:0] dataAtFall;
    logic fellLive = 1'b0;

    always @(negedge clk) begin
        vldAtFall  <= in.vld;
        dataAtFall <= in.data;
        rdyAtFall  <= out.rdy;
        fellLive   <= rst_n;
    end

    `DFF_INST(logic, refuseSeen)
    logic errR1, errInExtra, errOutExtra, errEarly, errMissed, errRefused, errR2;

    always_comb begin
        errR1 = fellLive && (in.vld != vldAtFall || (in.vld && dataBits != dataAtFall)
                             || (cfg.delayed ? (rdyAtFall && !out.rdy) : (out.rdy != rdyAtFall)));
        errInExtra  = push && inIdx >= cfg.n;
        errOutExtra = pop && outIdx >= cfg.n;
        errEarly    = clockExact && push && inIdx < cfg.n && cyc < inDue;
        errMissed   = clockExact && rst_n && started && in.rdy && !in.vld && inIdx < cfg.n && cyc >= inDue;
        errRefused  = clockExact && rst_n && out.vld && !out.rdy;
        errR2       = checkR2 && push && inIdx + 32'd1 == cfg.n && !refuseSeen;
    end

    `DFF_INST(logic, bad)
    assign n_bad = bad || errR1 || errInExtra || errOutExtra || errEarly || errMissed || errRefused || errR2;
    assign n_refuseSeen = refuseSeen || (rst_n && in.vld && !in.rdy);

    always @(posedge clk) begin
        if (errR1 && !bad) begin
            $display("BENCH_ERROR %s R1: a pin changed between the falling edge and clock %0d (vld %b->%b rdy %b->%b)",
                     label, cyc, vldAtFall, in.vld, rdyAtFall, out.rdy);
        end
        if (errInExtra && !bad) begin
            $display("BENCH_ERROR %s in: transfer %0d beyond the %0d expected, at clock %0d: %h", label, inIdx, cfg.n, cyc, dataBits);
        end
        if (errOutExtra && !bad) begin
            $display("BENCH_ERROR %s out: transfer %0d beyond the %0d expected, at clock %0d", label, outIdx, cfg.n, cyc);
        end
        if (errEarly && !bad) begin
            $display("BENCH_ERROR %s in: transfer %0d at clock %0d, before its due clock %0d", label, inIdx, cyc, inDue);
        end
        if (errMissed && !bad) begin
            $display("BENCH_ERROR %s in: ready at clock %0d with no beat offered, transfer %0d due at clock %0d", label, cyc, inIdx, inDue);
        end
        if (errRefused && !bad) begin
            $display("BENCH_ERROR %s out: refused at clock %0d by a receiver that should not refuse", label, cyc);
        end
        if (errR2 && !bad) begin
            $display("BENCH_ERROR %s R2: vld never seen high with ready low under a relay pattern", label);
        end
        if (push) begin
            $display("XFER %s.in %0d %h", label, cyc, in.data);
        end
        if (pop) begin
            $display("XFER %s.out %0d %h", label, cyc, out.data);
        end
    end
`endif

endmodule: rdyVldRelayLane
