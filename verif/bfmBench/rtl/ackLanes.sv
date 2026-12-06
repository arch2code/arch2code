// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// One lane of the push_ack and notify_ack benches' RTL sender, relay and
// receiver. A lane takes the request, its data and the ack as plain signals,
// so a push_ack block connects push and data and a notify_ack block connects
// notify and leaves the data out (HAS_DATA 0, data always 0). Each lane prints
// "XFER <port> <clock> <data>" per transfer and "BENCH_ERROR ..." for the
// first failed check. The clock is the block's count of edges since reset
// release, so the first edge that can transfer is clock BENCH_FIRST_CLOCK.
//
// The design logic uses the rtl-core flop macros. The checks are
// simulation-only and sit in an `ifndef SYNTHESIS region per module, where the
// falling-edge samplers and the +bad_lower fault are raw processes, as in
// rdyVldLanes.sv.
//
// +ack_mode=<m> sets how an RTL relay or receiver acks: registered (default),
// a flop that rises the clock after the request and drops for a clock after
// each transfer, so one transfer per 2 clocks; or same, ack follows the
// request combinationally, one transfer per clock (rtl-interfaces section 4).
// A sender expects its peer to ack in that mode; in T1 the peer is a src BFM,
// which acks in the request's first clock, so T1 runs with +ack_mode=same.
// +rdy_mode=data, with +ack_mode=same, makes the ack fall for one clock on a
// fresh request whose data bit 0 is 0, so it follows its own data (G18).
// +out_same tells a relay that its output's peer acks in the request's first
// clock whatever +ack_mode says, as a src BFM does in T3.

localparam int unsigned ACK_REGISTERED = 0;
localparam int unsigned ACK_SAME       = 1;

function automatic int unsigned ackModeOf(input string s);
    if (s == "" || s == "registered") begin
        return ACK_REGISTERED;
    end
    if (s == "same") begin
        return ACK_SAME;
    end
    $fatal(1, "bench: unknown ack_mode '%s'", s);
    return ACK_REGISTERED;
endfunction

function automatic int unsigned ackModeArg();
    string s;
    s = "";
    void'($value$plusargs("ack_mode=%s", s));
    return ackModeOf(s);
endfunction

// Sends the lane's n requests. Request k waits benchGap(k) idle clocks, then
// holds the request and data until ack.
//
// While nothing downstream refuses on a pattern (+relay_stall=none,
// +stall=none, +rdy_mode other than data) every transfer must land on the
// clock its own gap pattern gives from BENCH_FIRST_CLOCK, one clock later
// against a registered ack: G2, G4, G16.
//
// Faults, on a RESET_FAULT lane: +bad_reset_vld raises the request in reset,
// with this lane's own R8 check off (G15). On a FAULTS lane, at transfer
// n/2: +bad_skip skips a payload and sends n-1, +bad_extra sends n+1,
// +bad_dup repeats one, +bad_corrupt flips data bit 0, +bad_reorder swaps
// two, +bad_idle adds an idle clock its pattern does not have (G17). R3
// misuse controls: +bad_drop lowers the request, and +bad_change flips data
// bit 0, for one clock once the request has waited a clock for its ack.
module ackSndLane
    import bfmBenchTypes_package::*;
#(
    parameter string BENCH = "",
    parameter int unsigned STREAM = 0,
    parameter int unsigned W = 1,
    parameter bit HAS_DATA = 1'b1,
    parameter bit FAULTS = 1'b0,
    parameter bit RESET_FAULT = 1'b0
) (
    output logic req,
    output logic [W-1:0] data,
    input logic ack,
    input benchCountT cyc,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

    benchCfgT cfg;
    benchCountT regAck;
    bit clockExact;
    bit badResetVld, badSkip, badExtra, badDup, badCorrupt, badReorder, badIdle, badDrop, badChange;
    benchCountT nSend;
    string label;

    initial begin
        cfg = benchConfig(BENCH);
        regAck = ackModeArg() == ACK_REGISTERED ? 32'd1 : 32'd0;
        clockExact = cfg.rateOn && cfg.relayStall == BENCH_MODE_NONE && cfg.stall == BENCH_MODE_NONE
                     && cfg.rdyMode != "data";
        badResetVld = cfg.selected && RESET_FAULT && $test$plusargs("bad_reset_vld");
        badSkip     = cfg.selected && FAULTS && $test$plusargs("bad_skip");
        badExtra    = cfg.selected && FAULTS && $test$plusargs("bad_extra");
        badDup      = cfg.selected && FAULTS && HAS_DATA && $test$plusargs("bad_dup");
        badCorrupt  = cfg.selected && FAULTS && HAS_DATA && $test$plusargs("bad_corrupt");
        badReorder  = cfg.selected && FAULTS && HAS_DATA && $test$plusargs("bad_reorder");
        badIdle     = cfg.selected && FAULTS && $test$plusargs("bad_idle");
        badDrop     = cfg.selected && FAULTS && $test$plusargs("bad_drop");
        badChange   = cfg.selected && FAULTS && HAS_DATA && $test$plusargs("bad_change");
        nSend = cfg.n + (badExtra ? 32'd1 : 32'd0) - (badSkip ? 32'd1 : 32'd0);
        label = $sformatf("%m");
    end

    `DFF_INST(logic, started)
    `DFF_INST(benchCountT, idx)
    `DFF_INST(benchCountT, gapLeft)
    `DFF_INST(benchCountT, expClock)
    `DFF_INST(logic, waited)
    `DFF_INST(logic, r3Done)

    logic xfer, offered, r3Now;
    logic [191:0] word;

    // The payload index the sender puts on transfer i, which a fault changes.
    function automatic benchCountT payIndex(input benchCountT i);
        if (badSkip && i >= cfg.faultAt) begin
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
        word = HAS_DATA ? benchPayload(cfg.seed, STREAM, 0, W, 64'(payIndex(idx))) : '0;
        if (badCorrupt && idx == cfg.faultAt) begin
            word[0] = !word[0];
        end
        offered = started && gapLeft == '0 && idx < nSend;
        r3Now = (badDrop || badChange) && !r3Done && offered && idx == cfg.faultAt && waited;
        if (badChange && r3Now) begin
            word[0] = !word[0];
        end
        data = W'(word);
        req = (offered && !(badDrop && r3Now)) || (badResetVld && !rst_n);
        finished = !cfg.selected || (started && idx == nSend);
    end

    assign xfer = rst_n && req && ack;

    always_comb begin
        n_started  = cfg.selected;
        n_idx      = idx;
        n_gapLeft  = gapLeft;
        n_expClock = expClock;
        n_waited   = rst_n && req && !xfer;
        n_r3Done   = r3Done || r3Now;
        if (!started) begin
            n_gapLeft  = benchGap(cfg.gap, cfg.seed, STREAM, '0, cfg.n);
            n_expClock = benchCountT'(BENCH_FIRST_CLOCK) + benchGap(cfg.gap, cfg.seed, STREAM, '0, cfg.n) + regAck;
        end else if (xfer) begin
            n_idx      = idx + 32'd1;
            n_gapLeft  = benchGap(cfg.gap, cfg.seed, STREAM, idx + 32'd1, cfg.n);
            n_expClock = expClock + 32'd1 + benchGap(cfg.gap, cfg.seed, STREAM, idx + 32'd1, cfg.n) + regAck;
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
    assert property (@(posedge clk) disable iff (badResetVld) (!rst_n && $past(!rst_n)) |-> !req)
        else $error("BENCH_ERROR %s R8: request high in reset", label);

    // R1 and R5 on the ack the peer drives: no change between the falling
    // edge and the rising edge, and high only with the request.
    logic ackAtFall;
    logic fellLive = 1'b0;

    always @(negedge clk) begin
        ackAtFall <= ack;
        fellLive  <= rst_n;
    end

    logic errR1, errR5, errClock;

    always_comb begin
        errR1 = fellLive && ack != ackAtFall;
        errR5 = rst_n && ack && !req;
        errClock = clockExact && xfer && cyc != expClock;
    end

    `DFF_INST(logic, bad)
    `DFF_INST(benchCountT, first)
    assign n_bad = bad || errR1 || errR5 || errClock;
    assign n_first = (xfer && idx == '0) ? cyc : first;
    assign pass = !bad;

    always @(posedge clk) begin
        if (errR1 && !bad) begin
            $display("BENCH_ERROR %s R1: ack changed between the falling edge and clock %0d", label, cyc);
        end
        if (errR5 && !bad) begin
            $display("BENCH_ERROR %s R5: ack high with no request at clock %0d", label, cyc);
        end
        if (errClock && !bad) begin
            $display("BENCH_ERROR %s transfer %0d at clock %0d, expected clock %0d", label, idx, cyc, expClock);
        end
        if (xfer) begin
            $display("XFER %s %0d %h", label, cyc, data);
            if (idx + 32'd1 == nSend) begin
                $display("RATE %s transfers %0d first %0d last %0d", label, nSend, idx == '0 ? cyc : first, cyc);
            end
        end
    end
`else
    assign pass = 1'b1;
`endif

endmodule: ackSndLane

// Receives and checks the lane's requests: n of them, and none after. Ack, per
// +ack_mode: registered or same, each gated by the +stall pattern on the
// clock the ack is high; or, with +rdy_mode=data, same and following its own
// data.
//
// Exact clocks: request k is due on the clock it reaches the receiver, and
// must transfer on the first clock at or after its due clock, one later
// against a registered ack, on which the pattern allows it, and never
// before. The first request is due on +rcv_first plus gap(0), and request k
// one clock after request k-1 plus gap(k). That holds while the relay does
// not refuse (+relay_stall=none), the ack does not follow data, and at most
// one of +gap and +stall is set: G2, G3, G4, G16. Under a stall pattern the
// request must be seen high with ack low at least once (R2, G13).
//
// Faults on a FAULTS lane: +bad_lower drops the ack after the sample point
// once, at transfer n/2, from a falling-edge flop (R4; it also breaks R1).
// +bad_comb lowers the ack while interlock (lane C's request) is high, an
// interlock between ports (R13). +bad_nodone is in the block.
module ackRcvLane
    import bfmBenchTypes_package::*;
#(
    parameter string BENCH = "",
    parameter int unsigned STREAM = 0,
    parameter int unsigned W = 1,
    parameter bit HAS_DATA = 1'b1,
    parameter bit FAULTS = 1'b0
) (
    input logic req,
    input logic [W-1:0] data,
    output logic ack,
    input benchCountT cyc,
    input logic interlock,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

    benchCfgT cfg;
    int unsigned mode;
    benchCountT regAck;
    bit dataMode, clockExact, checkR2, badLower, badComb;
    string label;

    initial begin
        cfg = benchConfig(BENCH);
        mode = ackModeArg();
        regAck = mode == ACK_REGISTERED ? 32'd1 : 32'd0;
        dataMode = HAS_DATA && mode == ACK_SAME && cfg.rdyMode == "data";
        clockExact = cfg.rateOn && cfg.relayStall == BENCH_MODE_NONE && !dataMode
                     && (cfg.gap == BENCH_MODE_NONE || cfg.stall == BENCH_MODE_NONE);
        checkR2  = cfg.stall != BENCH_MODE_NONE && !dataMode;
        badLower = cfg.selected && FAULTS && $test$plusargs("bad_lower");
        badComb  = cfg.selected && FAULTS && $test$plusargs("bad_comb");
        label = $sformatf("%m");
    end

    `DFF_INST(logic, started)
    `DFF_INST(benchCountT, idx)
    `DFF_INST(benchCountT, due)
    `DFF_INST(logic, held)
    `DFF_INST(logic, ackReg)

    logic allowedNow, ackBase, xfer;
    // Set by the +bad_lower fault in the checker region.
    logic lowerNow;

    always_comb begin
        allowedNow = benchReady(cfg.stall, cfg.seed, STREAM, cyc);
        if (mode == ACK_REGISTERED) begin
            ackBase = ackReg;
        end else begin
            ackBase = req && allowedNow && !(dataMode && !data[0] && !held);
        end
        ack = ackBase && !lowerNow && !(badComb && interlock);
        finished = !cfg.selected || idx >= cfg.n;
    end

    assign xfer = rst_n && req && ack;

    always_comb begin
        n_started = cfg.selected;
        n_idx     = xfer ? idx + 32'd1 : idx;
        n_due     = due;
        n_held    = xfer ? 1'b0 : req ? 1'b1 : held;
        n_ackReg  = rst_n && req && !ackReg && benchReady(cfg.stall, cfg.seed, STREAM, cyc + 32'd1);
        if (!started) begin
            n_due = cfg.rcvFirst + benchGap(cfg.gap, cfg.seed, STREAM, '0, cfg.n);
        end else if (xfer) begin
            n_due = cyc + 32'd1 + benchGap(cfg.gap, cfg.seed, STREAM, idx + 32'd1, cfg.n);
        end
    end

`ifndef SYNTHESIS
    // R3 and R8 on the pins a BFM or an RTL sender drives. Synchronous-reset
    // flops hold their reset value from the second edge in reset, so the R8
    // check starts there.
    assert property (@(posedge clk) disable iff (!rst_n) (req && !ack) |=> (req && $stable(data)))
        else $error("BENCH_ERROR %s R3: request or data changed before the ack", label);
    assert property (@(posedge clk) (!rst_n && $past(!rst_n)) |-> !req)
        else $error("BENCH_ERROR %s R8: request high in reset", label);

    logic reqAtFall;
    logic [W-1:0] dataAtFall;
    logic fellLive = 1'b0;
    logic lowered = 1'b0;
    initial lowerNow = 1'b0;

    // +bad_lower: ack low from the falling edge after the sample point to the
    // next falling edge.
    always @(negedge clk) begin
        reqAtFall  <= req;
        dataAtFall <= data;
        fellLive   <= rst_n;
        if (lowerNow) begin
            lowerNow <= 1'b0;
        end else if (badLower && !lowered && rst_n && idx == cfg.faultAt && req && ack) begin
            lowerNow <= 1'b1;
            lowered  <= 1'b1;
        end
    end

    `DFF_INST(logic, refuseSeen)
    logic [W-1:0] expected;
    logic errR1, errExtra, errData, errEarly, errMissed, errR2;

    always_comb begin
        expected  = HAS_DATA ? W'(benchPayload(cfg.seed, STREAM, 0, W, 64'(idx))) : '0;
        errR1     = fellLive && (req != reqAtFall || (req && data != dataAtFall));
        errExtra  = xfer && idx >= cfg.n;
        errData   = xfer && idx < cfg.n && data != expected;
        errEarly  = clockExact && xfer && idx < cfg.n && cyc < due + regAck;
        errMissed = clockExact && rst_n && started && allowedNow && !xfer && idx < cfg.n && cyc >= due + regAck;
        errR2     = checkR2 && xfer && idx + 32'd1 == cfg.n && !refuseSeen;
    end

    `DFF_INST(logic, bad)
    `DFF_INST(benchCountT, first)
    assign n_bad = bad || errR1 || errExtra || errData || errEarly || errMissed || errR2;
    assign n_refuseSeen = refuseSeen || (rst_n && req && !ack);
    assign n_first = (xfer && idx == '0) ? cyc : first;
    assign pass = !bad;

    always @(posedge clk) begin
        if (errR1 && !bad) begin
            $display("BENCH_ERROR %s R1: request or data changed between the falling edge and clock %0d", label, cyc);
        end
        if (errExtra && !bad) begin
            $display("BENCH_ERROR %s transfer %0d beyond the %0d expected, at clock %0d: %h", label, idx, cfg.n, cyc, data);
        end
        if (errData && !bad) begin
            $display("BENCH_ERROR %s transfer %0d is %h, expected %h", label, idx, data, expected);
        end
        if (errEarly && !bad) begin
            $display("BENCH_ERROR %s transfer %0d at clock %0d, before its due clock %0d", label, idx, cyc, due + regAck);
        end
        if (errMissed && !bad) begin
            $display("BENCH_ERROR %s no transfer at clock %0d, transfer %0d due at clock %0d", label, cyc, idx, due + regAck);
        end
        if (errR2 && !bad) begin
            $display("BENCH_ERROR %s R2: request never seen high with ack low under a stall pattern", label);
        end
        if (xfer) begin
            $display("XFER %s %0d %h", label, cyc, data);
            if (idx + 32'd1 == cfg.n) begin
                $display("RATE %s transfers %0d first %0d last %0d", label, cfg.n, idx == '0 ? cyc : first, cyc);
            end
        end
    end
`else
    assign lowerNow = 1'b0;
    assign pass = 1'b1;
`endif

endmodule: ackRcvLane

// A two-entry stage. Input ack, per +ack_mode: registered, set the clock
// before when the stage will have room; or same, following the request, the
// fill level and, with +rdy_mode=data, its own data (G18). Either is gated by
// the +relay_stall pattern on the clock the ack is high. It never follows the
// output side combinationally, so the lane has no combinational path between
// its ports (R13). It prints XFER on both ports.
//
// Exact clocks, while the receiver does not refuse on a pattern (+stall=none,
// no data mode): input request k must transfer on the first clock at or
// after its due clock, one later in registered mode, on which the pattern
// allows it, and never before; the first is due on BENCH_FIRST_CLOCK plus
// gap(0), and request k one clock after request k-1 plus gap(k). The output
// may be refused only for one clock per request, and only when its peer acks
// registered (+ack_mode=registered without +out_same). Under a relay pattern
// the request must be seen high with ack low at least once (R2, G13). Either
// port passing its n-th transfer is an error.
//
// Fault on a FAULTS lane: +bad_comb lowers the input ack while interlock
// (lane C's input request) is high, an interlock between ports (R13).
module ackRelayLane
    import bfmBenchTypes_package::*;
#(
    parameter string BENCH = "",
    parameter int unsigned STREAM = 0,
    parameter int unsigned W = 1,
    parameter bit HAS_DATA = 1'b1,
    parameter bit FAULTS = 1'b0
) (
    input logic inReq,
    input logic [W-1:0] inData,
    output logic inAck,
    output logic outReq,
    output logic [W-1:0] outData,
    input logic outAck,
    input benchCountT cyc,
    input logic interlock,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

    benchCfgT cfg;
    int unsigned mode;
    benchCountT regAck;
    bit dataMode, outSame, clockExact, checkR2, badComb;
    string label;

    initial begin
        cfg = benchConfig(BENCH);
        mode = ackModeArg();
        regAck = mode == ACK_REGISTERED ? 32'd1 : 32'd0;
        dataMode = HAS_DATA && mode == ACK_SAME && cfg.rdyMode == "data";
        outSame = mode == ACK_SAME || $test$plusargs("out_same");
        clockExact = cfg.rateOn && cfg.stall == BENCH_MODE_NONE && cfg.rdyMode != "data"
                     && (cfg.gap == BENCH_MODE_NONE || cfg.relayStall == BENCH_MODE_NONE);
        checkR2 = cfg.relayStall != BENCH_MODE_NONE && !dataMode;
        badComb = cfg.selected && FAULTS && $test$plusargs("bad_comb");
        label = $sformatf("%m");
    end

    `DFFNR_INST(logic [1:0][W-1:0], entries)
    `DFF_INST(logic, wrPtr)
    `DFF_INST(logic, rdPtr)
    `DFF_INST(logic [1:0], count)
    `DFF_INST(logic, started)
    `DFF_INST(benchCountT, inIdx)
    `DFF_INST(benchCountT, outIdx)
    `DFF_INST(benchCountT, inDue)
    `DFF_INST(logic, held)
    `DFF_INST(logic, ackReg)
    `DFF_INST(logic, outWaited)

    logic allowedNow, ackBase;
    logic push, pop;

    always_comb begin
        allowedNow = benchReady(cfg.relayStall, cfg.seed, STREAM, cyc);
        if (mode == ACK_REGISTERED) begin
            ackBase = ackReg;
        end else begin
            ackBase = inReq && count != 2'd2 && allowedNow && !(dataMode && !inData[0] && !held);
        end
        inAck   = ackBase && !(badComb && interlock);
        outReq  = count != '0;
        outData = entries[rdPtr];
    end

    assign push = rst_n && inReq && inAck;
    assign pop  = rst_n && outReq && outAck;

    always_comb begin
        n_entries = entries;
        n_wrPtr   = wrPtr;
        n_rdPtr   = rdPtr;
        if (push) begin
            n_entries[wrPtr] = inData;
            n_wrPtr = !wrPtr;
        end
        if (pop) begin
            n_rdPtr = !rdPtr;
        end
        n_count     = count + 2'(push) - 2'(pop);
        n_started   = cfg.selected;
        n_inIdx     = push ? inIdx + 32'd1 : inIdx;
        n_outIdx    = pop ? outIdx + 32'd1 : outIdx;
        n_held      = push ? 1'b0 : inReq ? 1'b1 : held;
        n_ackReg    = rst_n && inReq && !ackReg && n_count != 2'd2
                      && benchReady(cfg.relayStall, cfg.seed, STREAM, cyc + 32'd1);
        n_outWaited = rst_n && outReq && !pop;
        n_inDue     = inDue;
        if (!started) begin
            n_inDue = benchCountT'(BENCH_FIRST_CLOCK) + benchGap(cfg.gap, cfg.seed, STREAM, '0, cfg.n);
        end else if (push) begin
            n_inDue = cyc + 32'd1 + benchGap(cfg.gap, cfg.seed, STREAM, inIdx + 32'd1, cfg.n);
        end
    end

`ifndef SYNTHESIS
    // R3 and R8 on the input pins. Synchronous-reset flops hold their reset
    // value from the second edge in reset, so the R8 check starts there.
    assert property (@(posedge clk) disable iff (!rst_n) (inReq && !inAck) |=> (inReq && $stable(inData)))
        else $error("BENCH_ERROR %s R3: request or data changed before the ack", label);
    assert property (@(posedge clk) (!rst_n && $past(!rst_n)) |-> !inReq)
        else $error("BENCH_ERROR %s R8: request high in reset", label);

    logic reqAtFall, ackAtFall;
    logic [W-1:0] dataAtFall;
    logic fellLive = 1'b0;

    always @(negedge clk) begin
        reqAtFall  <= inReq;
        dataAtFall <= inData;
        ackAtFall  <= outAck;
        fellLive   <= rst_n;
    end

    `DFF_INST(logic, refuseSeen)
    logic errR1, errR5, errInExtra, errOutExtra, errEarly, errMissed, errRefused, errR2;

    always_comb begin
        errR1 = fellLive && (inReq != reqAtFall || (inReq && inData != dataAtFall) || outAck != ackAtFall);
        errR5       = rst_n && outAck && !outReq;
        errInExtra  = push && inIdx >= cfg.n;
        errOutExtra = pop && outIdx >= cfg.n;
        errEarly    = clockExact && push && inIdx < cfg.n && cyc < inDue + regAck;
        errMissed   = clockExact && rst_n && started && allowedNow && !push && inIdx < cfg.n && cyc >= inDue + regAck;
        errRefused  = clockExact && rst_n && outReq && !outAck && (outSame || outWaited);
        errR2       = checkR2 && push && inIdx + 32'd1 == cfg.n && !refuseSeen;
    end

    `DFF_INST(logic, bad)
    assign n_bad = bad || errR1 || errR5 || errInExtra || errOutExtra || errEarly || errMissed || errRefused || errR2;
    assign n_refuseSeen = refuseSeen || (rst_n && inReq && !inAck);

    always @(posedge clk) begin
        if (errR1 && !bad) begin
            $display("BENCH_ERROR %s R1: a pin changed between the falling edge and clock %0d (req %b->%b ack %b->%b)",
                     label, cyc, reqAtFall, inReq, ackAtFall, outAck);
        end
        if (errR5 && !bad) begin
            $display("BENCH_ERROR %s out: R5: ack high with no request at clock %0d", label, cyc);
        end
        if (errInExtra && !bad) begin
            $display("BENCH_ERROR %s in: transfer %0d beyond the %0d expected, at clock %0d: %h", label, inIdx, cfg.n, cyc, inData);
        end
        if (errOutExtra && !bad) begin
            $display("BENCH_ERROR %s out: transfer %0d beyond the %0d expected, at clock %0d", label, outIdx, cfg.n, cyc);
        end
        if (errEarly && !bad) begin
            $display("BENCH_ERROR %s in: transfer %0d at clock %0d, before its due clock %0d", label, inIdx, cyc, inDue + regAck);
        end
        if (errMissed && !bad) begin
            $display("BENCH_ERROR %s in: no transfer at clock %0d, transfer %0d due at clock %0d", label, cyc, inIdx, inDue + regAck);
        end
        if (errRefused && !bad) begin
            $display("BENCH_ERROR %s out: refused at clock %0d by a receiver that should not refuse", label, cyc);
        end
        if (errR2 && !bad) begin
            $display("BENCH_ERROR %s R2: request never seen high with ack low under a relay pattern", label);
        end
        if (push) begin
            $display("XFER %s.in %0d %h", label, cyc, inData);
        end
        if (pop) begin
            $display("XFER %s.out %0d %h", label, cyc, outData);
        end
    end
`endif

endmodule: ackRelayLane
