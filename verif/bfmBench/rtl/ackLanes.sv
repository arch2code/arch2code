// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// One lane of the push_ack, notify_ack, req_ack and pop_ack benches' RTL
// sender, relay and receiver. A lane takes the request, its data, the ack and
// the rdata as plain signals, so a push_ack block connects push and data, a
// notify_ack block connects notify and leaves the data out (HAS_DATA 0, data
// always 0), and a pop_ack block leaves the data out and connects rdata. KIND
// says what a completer answers: nothing, the request's data inverted
// (req_ack), or payload k for request k (pop_ack); the requester checks each
// answer, and the R6 check on rdata. Each lane prints "XFER <port> <clock>
// <data>" per transfer, with the rdata on pop_ack, and "BENCH_ERROR ..." for
// the first failed check. The clock is the block's count of edges since reset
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

localparam int unsigned ACK_KIND_PUSH = 0;
localparam int unsigned ACK_KIND_REQ  = 1;
localparam int unsigned ACK_KIND_POP  = 2;

localparam int unsigned ACK_REGISTERED = 0;
localparam int unsigned ACK_SAME       = 1;

`ifndef SYNTHESIS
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
`endif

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
// two, +bad_idle adds an idle clock its pattern does not have, +bad_early
// cuts one idle clock from the gap its pattern gives (G17; needs a gap at n/2,
// as +gap=alt has). R3 misuse controls: +bad_drop lowers the request, and
// +bad_change flips data bit 0, for one clock once the request has waited a
// clock for its ack. R1 control: +bad_r1 lowers the request from the falling
// edge of its first clock to the next falling edge. A pop_ack sender has no
// payload to skip, so its payload faults are in the receiver.
//
// A req_ack or pop_ack sender checks the rdata of each transfer, and R6: no
// rdata change between the falling edge and the rising edge while ack is
// high. Its first transfer is due no earlier than +snd_first, the first clock
// a pop_ack relay can answer.
module ackSndLane
    import bfmBenchTypes_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter int unsigned W = 1,
    parameter bit HAS_DATA = 1'b1,
    parameter bit FAULTS = 1'b0,
    parameter bit RESET_FAULT = 1'b0,
    parameter int unsigned KIND = ACK_KIND_PUSH,
    parameter int unsigned RW = 1
) (
    output logic req,
    output logic [W-1:0] data,
    input logic ack,
    input logic [RW-1:0] rdata,
    input benchCountT cyc,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

`ifndef SYNTHESIS
    benchCfgT cfg;
    benchCountT regAck;
    bit clockExact;
    bit badResetVld, badSkip, badExtra, badDup, badCorrupt, badReorder, badIdle, badEarly, badDrop, badChange, badR1;
    benchCountT nSend;
    string label;

    initial begin
        cfg = benchConfig(BENCH);
        regAck = ackModeArg() == ACK_REGISTERED ? 32'd1 : 32'd0;
        clockExact = cfg.rateOn && cfg.relayStall == BENCH_MODE_NONE && cfg.stall == BENCH_MODE_NONE
                     && cfg.rdyMode != "data";
        badResetVld = cfg.selected && RESET_FAULT && $test$plusargs("bad_reset_vld");
        badSkip     = cfg.selected && FAULTS && KIND != ACK_KIND_POP && $test$plusargs("bad_skip");
        badExtra    = cfg.selected && FAULTS && $test$plusargs("bad_extra");
        badDup      = cfg.selected && FAULTS && HAS_DATA && $test$plusargs("bad_dup");
        badCorrupt  = cfg.selected && FAULTS && HAS_DATA && $test$plusargs("bad_corrupt");
        badReorder  = cfg.selected && FAULTS && HAS_DATA && $test$plusargs("bad_reorder");
        badIdle     = cfg.selected && FAULTS && $test$plusargs("bad_idle");
        badEarly    = cfg.selected && FAULTS && $test$plusargs("bad_early");
        badDrop     = cfg.selected && FAULTS && $test$plusargs("bad_drop");
        badChange   = cfg.selected && FAULTS && HAS_DATA && $test$plusargs("bad_change");
        badR1       = cfg.selected && FAULTS && $test$plusargs("bad_r1");
        nSend = cfg.n + (badExtra ? 32'd1 : 32'd0) - (badSkip ? 32'd1 : 32'd0);
        label = $sformatf("%m");
    end
`else
    localparam benchCfgT cfg = BENCH_CFG_SYNTH;
    localparam benchCountT regAck = 32'd1;
    localparam bit clockExact = 1'b1;
    localparam bit badResetVld = 1'b0, badSkip = 1'b0, badExtra = 1'b0, badDup = 1'b0, badCorrupt = 1'b0,
                   badReorder = 1'b0, badIdle = 1'b0, badEarly = 1'b0, badDrop = 1'b0, badChange = 1'b0, badR1 = 1'b0;
    localparam benchCountT nSend = BENCH_CFG_SYNTH.n;
`endif

    `DFF_INST(logic, started)
    `DFF_INST(benchCountT, idx)
    `DFF_INST(benchCountT, gapLeft)
    `DFF_INST(benchCountT, expClock)
    `DFF_INST(logic, waited)
    `DFF_INST(logic, r3Done)

    logic xfer, offered, r3Now;
    logic [191:0] word;
    benchCountT firstAt;
    // Set by the +bad_r1 fault in the checker region.
    logic r1Low;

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
        req = (offered && !(badDrop && r3Now) && !r1Low) || (badResetVld && !rst_n);
        finished = !cfg.selected || (started && idx == nSend);
    end

    assign xfer = rst_n && req && ack;

    always_comb begin
        n_started  = cfg.selected;
        n_idx      = idx;
        n_gapLeft  = gapLeft;
        n_expClock = expClock;
        firstAt    = '0;
        n_waited   = rst_n && req && !xfer;
        n_r3Done   = r3Done || r3Now;
        if (!started) begin
            n_gapLeft  = benchGap(cfg.gap, cfg.seed, STREAM, '0, cfg.n);
            firstAt    = benchCountT'(BENCH_FIRST_CLOCK) + benchGap(cfg.gap, cfg.seed, STREAM, '0, cfg.n);
            n_expClock = (firstAt > cfg.sndFirst ? firstAt : cfg.sndFirst) + regAck;
        end else if (xfer) begin
            n_idx      = idx + 32'd1;
            n_gapLeft  = benchGap(cfg.gap, cfg.seed, STREAM, idx + 32'd1, cfg.n);
            n_expClock = expClock + 32'd1 + benchGap(cfg.gap, cfg.seed, STREAM, idx + 32'd1, cfg.n) + regAck;
            if (badIdle && idx + 32'd1 == cfg.faultAt) begin
                n_gapLeft = n_gapLeft + 32'd1;
            end
            if (badEarly && idx + 32'd1 == cfg.faultAt && n_gapLeft != '0) begin
                n_gapLeft = n_gapLeft - 32'd1;
            end
        end else if (gapLeft != '0) begin
            n_gapLeft = gapLeft - 32'd1;
        end
    end

`ifndef SYNTHESIS
    // R8 on its own output. Synchronous-reset flops hold their reset value
    // from the second edge in reset, so the check starts there.
    assert property (@(posedge clk) disable iff (badResetVld) (!rst_n && $past(!rst_n)) |-> !req)
        else benchAssertFail($sformatf("%s R8: request high in reset", label));

    // R1 and R5 on the ack the peer drives: no change between the falling
    // edge and the rising edge, and high only with the request.
    logic ackAtFall;
    logic [RW-1:0] rdataAtFall;
    logic fellLive = 1'b0;
    logic r1Done = 1'b0;
    initial r1Low = 1'b0;

    always @(negedge clk) begin
        ackAtFall   <= ack;
        rdataAtFall <= rdata;
        fellLive    <= rst_n;
        if (r1Low) begin
            r1Low <= 1'b0;
        end else if (badR1 && !r1Done && rst_n && offered && idx == cfg.faultAt && !waited) begin
            r1Low  <= 1'b1;
            r1Done <= 1'b1;
        end
    end

    logic [RW-1:0] expRdata;
    logic errR1, errR5, errR6, errRdata, errClock;

    always_comb begin
        if (KIND == ACK_KIND_REQ) begin
            expRdata = RW'(~data);
        end else if (KIND == ACK_KIND_POP) begin
            expRdata = RW'(benchPayload(cfg.seed, STREAM, 0, RW, 64'(idx)));
        end else begin
            expRdata = '0;
        end
        errR1 = fellLive && ack != ackAtFall;
        errR5 = rst_n && ack && !req;
        errR6 = KIND != ACK_KIND_PUSH && fellLive && ack && rdata != rdataAtFall;
        errRdata = KIND != ACK_KIND_PUSH && xfer && rdata != expRdata;
        errClock = clockExact && xfer && cyc != expClock;
    end

    `DFF_INST(logic, bad)
    `DFF_INST(benchCountT, first)
    assign n_bad = bad || errR1 || errR5 || errR6 || errRdata || errClock;
    assign n_first = (xfer && idx == '0) ? cyc : first;
    assign pass = !bad;

    always @(posedge clk) begin
        if (errR1 && !bad) begin
            $display("BENCH_ERROR %s R1: ack changed between the falling edge and clock %0d", label, cyc);
        end
        if (errR5 && !bad) begin
            $display("BENCH_ERROR %s R5: ack high with no request at clock %0d", label, cyc);
        end
        if (errR6 && !bad) begin
            $display("BENCH_ERROR %s R6: rdata changed between the falling edge and clock %0d", label, cyc);
        end
        if (errRdata && !bad) begin
            $display("BENCH_ERROR %s transfer %0d answer is %h, expected %h", label, idx, rdata, expRdata);
        end
        if (errClock && !bad) begin
            $display("BENCH_ERROR %s transfer %0d at clock %0d, expected clock %0d", label, idx, cyc, expClock);
        end
        if (xfer && KIND == ACK_KIND_POP) begin
            $display("XFER %s %0d %h", label, cyc, rdata);
        end else if (xfer) begin
            $display("XFER %s %0d %h", label, cyc, data);
        end
        if (xfer) begin
            if (idx + 32'd1 == nSend) begin
                $display("RATE %s transfers %0d first %0d last %0d", label, nSend, idx == '0 ? cyc : first, cyc);
            end
        end
    end
`else
    assign r1Low = 1'b0;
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
// one of +gap and +stall is set: G2, G3, G4, G16. Under a stall pattern a
// request must meet a clock the pattern refuses at least once, which shows
// the pattern took effect (G3).
//
// Faults on a FAULTS lane: +bad_lower drops the ack after the sample point
// once, at transfer n/2, from a falling-edge flop (R4; it also breaks R1).
// +bad_comb lowers the ack while interlock (lane C's request) is high, an
// interlock between ports (R13). +bad_r5 raises the ack for one clock, the
// first clock after the lane starts with no request (R5 control on the relay).
// +bad_same acks in the request's first clock whatever +ack_mode says (G7
// control). +bad_rdata flips rdata bit 0 from the falling edge of transfer
// n/2 to the next falling edge (R6 control). On req_ack, +bad_answer flips
// bit 0 of transfer n/2's answer. On pop_ack the payload faults act on the
// answers: +bad_skip, +bad_dup, +bad_reorder and +bad_corrupt, as the sender
// applies them to its data. +bad_nodone is in the block.
//
// A pop_ack receiver feeds a relay that pops ahead of its sender, so the
// sender's gaps do not reach it: request k is due on the first clock it is on
// the pins at or after the clock after transfer k-1.
module ackRcvLane
    import bfmBenchTypes_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter int unsigned W = 1,
    parameter bit HAS_DATA = 1'b1,
    parameter bit FAULTS = 1'b0,
    parameter int unsigned KIND = ACK_KIND_PUSH,
    parameter int unsigned RW = 1
) (
    input logic req,
    input logic [W-1:0] data,
    output logic ack,
    output logic [RW-1:0] rdata,
    input benchCountT cyc,
    input logic interlock,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

`ifndef SYNTHESIS
    benchCfgT cfg;
    int unsigned mode;
    benchCountT regAck;
    bit dataMode, clockExact, checkStall, badLower, badComb, badR5, badSame;
    bit badRdata, badAnswer, badSkip, badDup, badReorder, badCorrupt;
    string label;

    initial begin
        cfg = benchConfig(BENCH);
        mode = ackModeArg();
        regAck = mode == ACK_REGISTERED ? 32'd1 : 32'd0;
        dataMode = HAS_DATA && mode == ACK_SAME && cfg.rdyMode == "data";
        clockExact = cfg.rateOn && cfg.relayStall == BENCH_MODE_NONE && !dataMode
                     && (cfg.gap == BENCH_MODE_NONE || cfg.stall == BENCH_MODE_NONE);
        checkStall = cfg.stall != BENCH_MODE_NONE && !dataMode;
        badLower = cfg.selected && FAULTS && $test$plusargs("bad_lower");
        badComb  = cfg.selected && FAULTS && $test$plusargs("bad_comb");
        badR5    = cfg.selected && FAULTS && $test$plusargs("bad_r5");
        badSame  = cfg.selected && FAULTS && $test$plusargs("bad_same");
        badRdata   = cfg.selected && FAULTS && KIND != ACK_KIND_PUSH && $test$plusargs("bad_rdata");
        badAnswer  = cfg.selected && FAULTS && KIND == ACK_KIND_REQ && $test$plusargs("bad_answer");
        badSkip    = cfg.selected && FAULTS && KIND == ACK_KIND_POP && $test$plusargs("bad_skip");
        badDup     = cfg.selected && FAULTS && KIND == ACK_KIND_POP && $test$plusargs("bad_dup");
        badReorder = cfg.selected && FAULTS && KIND == ACK_KIND_POP && $test$plusargs("bad_reorder");
        badCorrupt = cfg.selected && FAULTS && KIND == ACK_KIND_POP && $test$plusargs("bad_corrupt");
        label = $sformatf("%m");
    end
`else
    localparam benchCfgT cfg = BENCH_CFG_SYNTH;
    localparam int unsigned mode = ACK_REGISTERED;
    localparam benchCountT regAck = 32'd1;
    localparam bit dataMode = 1'b0;
    localparam bit clockExact = 1'b1;
    localparam bit checkStall = 1'b0;
    localparam bit badLower = 1'b0, badComb = 1'b0, badR5 = 1'b0, badSame = 1'b0, badRdata = 1'b0, badAnswer = 1'b0,
                   badSkip = 1'b0, badDup = 1'b0, badReorder = 1'b0, badCorrupt = 1'b0;
`endif

    // The payload index a pop_ack receiver answers transfer i with, which a
    // fault changes.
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

    `DFF_INST(logic, started)
    `DFF_INST(benchCountT, idx)
    `DFF_INST(benchCountT, due)
    `DFF_INST(logic, held)
    `DFF_INST(logic, ackReg)
    `DFF_INST(logic, r5Done)

    logic allowedNow, ackBase, xfer, r5Now;
    logic [RW-1:0] answer;
    // Set by the +bad_lower and +bad_rdata faults in the checker region.
    logic lowerNow, rdataFlip;

    always_comb begin
        allowedNow = benchReady(cfg.stall, cfg.seed, STREAM, cyc);
        if (mode == ACK_REGISTERED && !badSame) begin
            ackBase = ackReg;
        end else begin
            ackBase = req && allowedNow && !(dataMode && !data[0] && !held);
        end
        r5Now = badR5 && !r5Done && started && rst_n && !req;
        ack = (ackBase && !lowerNow && !(badComb && interlock)) || r5Now;
        finished = !cfg.selected || idx >= cfg.n;
        if (KIND == ACK_KIND_REQ) begin
            answer = RW'(~data);
            if (badAnswer && idx == cfg.faultAt) begin
                answer[0] = !answer[0];
            end
        end else if (KIND == ACK_KIND_POP) begin
            answer = RW'(benchPayload(cfg.seed, STREAM, 0, RW, 64'(payIndex(idx))));
            if (badCorrupt && idx == cfg.faultAt) begin
                answer[0] = !answer[0];
            end
        end else begin
            answer = '0;
        end
        rdata = answer ^ RW'(rdataFlip);
    end

    assign xfer = rst_n && req && ack;

    always_comb begin
        n_started = cfg.selected;
        n_idx     = xfer ? idx + 32'd1 : idx;
        n_due     = due;
        n_held    = xfer ? 1'b0 : req ? 1'b1 : held;
        n_ackReg  = rst_n && req && !ackReg && benchReady(cfg.stall, cfg.seed, STREAM, cyc + 32'd1);
        n_r5Done  = r5Done || r5Now;
        if (KIND == ACK_KIND_POP) begin
            if (!started) begin
                n_due = benchCountT'(BENCH_FIRST_CLOCK);
            end else if (xfer || (!req && cyc >= due)) begin
                n_due = cyc + 32'd1;
            end
        end else if (!started) begin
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
        else benchAssertFail($sformatf("%s R3: request or data changed before the ack", label));
    assert property (@(posedge clk) (!rst_n && $past(!rst_n)) |-> !req)
        else benchAssertFail($sformatf("%s R8: request high in reset", label));

    logic reqAtFall;
    logic [W-1:0] dataAtFall;
    logic fellLive = 1'b0;
    logic lowered = 1'b0;
    logic flipped = 1'b0;
    initial lowerNow = 1'b0;
    initial rdataFlip = 1'b0;

    // +bad_lower: ack low, and +bad_rdata: rdata bit 0 flipped, from the
    // falling edge after the sample point to the next falling edge.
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
        if (rdataFlip) begin
            rdataFlip <= 1'b0;
        end else if (badRdata && !flipped && rst_n && idx == cfg.faultAt && req && ack) begin
            rdataFlip <= 1'b1;
            flipped   <= 1'b1;
        end
    end

    `DFF_INST(logic, stallSeen)
    logic [W-1:0] expected;
    logic errR1, errExtra, errData, errEarly, errMissed, errStall;

    always_comb begin
        expected  = HAS_DATA ? W'(benchPayload(cfg.seed, STREAM, 0, W, 64'(idx))) : '0;
        errR1     = fellLive && (req != reqAtFall || (req && data != dataAtFall));
        errExtra  = xfer && idx >= cfg.n;
        errData   = xfer && idx < cfg.n && data != expected;
        errEarly  = clockExact && xfer && idx < cfg.n && cyc < due + regAck;
        errMissed = clockExact && rst_n && started && allowedNow && !xfer && idx < cfg.n && cyc >= due + regAck
                    && (KIND != ACK_KIND_POP || req);
        errStall  = checkStall && xfer && idx + 32'd1 == cfg.n && !stallSeen;
    end

    `DFF_INST(logic, bad)
    `DFF_INST(benchCountT, first)
    assign n_bad = bad || errR1 || errExtra || errData || errEarly || errMissed || errStall;
    assign n_stallSeen = stallSeen || (rst_n && req && !allowedNow);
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
        if (errStall && !bad) begin
            $display("BENCH_ERROR %s no request met a clock the stall pattern refuses", label);
        end
        if (xfer && KIND == ACK_KIND_POP) begin
            $display("XFER %s %0d %h", label, cyc, rdata);
        end else if (xfer) begin
            $display("XFER %s %0d %h", label, cyc, data);
        end
        if (xfer) begin
            if (idx + 32'd1 == cfg.n) begin
                $display("RATE %s transfers %0d first %0d last %0d", label, cfg.n, idx == '0 ? cyc : first, cyc);
            end
        end
    end
`else
    assign lowerNow = 1'b0;
    assign rdataFlip = 1'b0;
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
// a request must meet a clock the pattern refuses at least once, which shows
// the pattern took effect (G13). Either port passing its n-th transfer is an
// error.
//
// Faults on a FAULTS lane: +bad_comb lowers the input ack while interlock
// (lane C's input request) is high, an interlock between ports (R13).
// +bad_r5 raises the input ack for one clock, the first clock after the lane
// starts with no request (R5 control on the sender). At transfer n/2: +bad_relay_lower drops the
// input ack after the sample point once, from a falling-edge flop (R1 control
// on the sender); +bad_relay_r1 lowers the output request from the falling
// edge of its first clock to the next falling edge (R1 control on the
// receiver); +bad_relay_drop lowers the output request for one clock once it
// has waited a clock for its ack (R3 control on the receiver). +bad_rdata
// flips the input rdata's bit 0 from the falling edge of transfer n/2 to the
// next falling edge (R6 control on the sender).
//
// A req_ack relay answers its input with the request's data inverted and
// checks the rdata of each output transfer, and R6 on it. A pop_ack relay's
// entries hold answers instead: it pops ahead on its output while it has
// room, n times in all, and acks its input while it holds an answer. So its
// input ack follows the fill level and its pattern, never the timing of its
// output, and its input check is on the request instead of the transfer: a
// request may not rise before its due clock, and must be on the pins from
// then until it transfers.
module ackRelayLane
    import bfmBenchTypes_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter int unsigned W = 1,
    parameter bit HAS_DATA = 1'b1,
    parameter bit FAULTS = 1'b0,
    parameter int unsigned KIND = ACK_KIND_PUSH,
    parameter int unsigned RW = 1
) (
    input logic inReq,
    input logic [W-1:0] inData,
    output logic inAck,
    output logic [RW-1:0] inRdata,
    output logic outReq,
    output logic [W-1:0] outData,
    input logic outAck,
    input logic [RW-1:0] outRdata,
    input benchCountT cyc,
    input logic interlock,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

    // An entry holds a request's data, or on pop_ack an answer.
    localparam int unsigned EW = KIND == ACK_KIND_POP ? RW : W;

`ifndef SYNTHESIS
    benchCfgT cfg;
    int unsigned mode;
    benchCountT regAck;
    bit dataMode, outSame, clockExact, checkStall, badComb, badR5, badLower, badOutR1, badOutDrop, badRdata;
    string label;

    initial begin
        cfg = benchConfig(BENCH);
        mode = ackModeArg();
        regAck = mode == ACK_REGISTERED ? 32'd1 : 32'd0;
        dataMode = HAS_DATA && mode == ACK_SAME && cfg.rdyMode == "data";
        outSame = mode == ACK_SAME || $test$plusargs("out_same");
        clockExact = cfg.rateOn && cfg.stall == BENCH_MODE_NONE && cfg.rdyMode != "data"
                     && (cfg.gap == BENCH_MODE_NONE || cfg.relayStall == BENCH_MODE_NONE);
        checkStall = cfg.relayStall != BENCH_MODE_NONE && !dataMode;
        badComb    = cfg.selected && FAULTS && $test$plusargs("bad_comb");
        badR5      = cfg.selected && FAULTS && $test$plusargs("bad_r5");
        badLower   = cfg.selected && FAULTS && $test$plusargs("bad_relay_lower");
        badOutR1   = cfg.selected && FAULTS && $test$plusargs("bad_relay_r1");
        badOutDrop = cfg.selected && FAULTS && $test$plusargs("bad_relay_drop");
        badRdata   = cfg.selected && FAULTS && KIND != ACK_KIND_PUSH && $test$plusargs("bad_rdata");
        label = $sformatf("%m");
    end
`else
    localparam benchCfgT cfg = BENCH_CFG_SYNTH;
    localparam int unsigned mode = ACK_REGISTERED;
    localparam benchCountT regAck = 32'd1;
    localparam bit dataMode = 1'b0;
    localparam bit outSame = 1'b0;
    localparam bit clockExact = 1'b1;
    localparam bit checkStall = 1'b0;
    localparam bit badComb = 1'b0, badR5 = 1'b0, badLower = 1'b0, badOutR1 = 1'b0, badOutDrop = 1'b0, badRdata = 1'b0;
`endif

    `DFFNR_INST(logic [1:0][EW-1:0], entries)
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
    `DFF_INST(logic, r5Done)
    `DFF_INST(logic, dropDone)

    logic allowedNow, ackBase, r5Now, dropNow, canTake, outWants;
    // push and pop are the input and output transfers; fill and drain move
    // the entries, which on pop_ack fill from the output.
    logic push, pop, fill, drain;
    // Set by the +bad_relay_lower, +bad_relay_r1 and +bad_rdata faults in the
    // checker region.
    logic lowerNow, outR1Low, rdataFlip;

    always_comb begin
        allowedNow = benchReady(cfg.relayStall, cfg.seed, STREAM, cyc);
        if (KIND == ACK_KIND_POP) begin
            canTake  = count != '0;
            outWants = started && count != 2'd2 && outIdx < cfg.n;
        end else begin
            canTake  = count != 2'd2;
            outWants = count != '0;
        end
        if (mode == ACK_REGISTERED) begin
            ackBase = ackReg;
        end else begin
            ackBase = inReq && canTake && allowedNow && !(dataMode && !inData[0] && !held);
        end
        r5Now   = badR5 && !r5Done && started && rst_n && !inReq;
        dropNow = badOutDrop && !dropDone && outWants && outWaited && outIdx == cfg.faultAt;
        inAck   = (ackBase && !lowerNow && !(badComb && interlock)) || r5Now;
        outReq  = outWants && !dropNow && !outR1Low;
        outData = KIND == ACK_KIND_POP ? '0 : W'(entries[rdPtr]);
        if (KIND == ACK_KIND_REQ) begin
            inRdata = RW'(~inData);
        end else if (KIND == ACK_KIND_POP) begin
            inRdata = RW'(entries[rdPtr]);
        end else begin
            inRdata = '0;
        end
        inRdata = inRdata ^ RW'(rdataFlip);
    end

    assign push  = rst_n && inReq && inAck;
    assign pop   = rst_n && outReq && outAck;
    assign fill  = KIND == ACK_KIND_POP ? pop : push;
    assign drain = KIND == ACK_KIND_POP ? push : pop;

    always_comb begin
        n_entries = entries;
        n_wrPtr   = wrPtr;
        n_rdPtr   = rdPtr;
        if (fill) begin
            n_entries[wrPtr] = KIND == ACK_KIND_POP ? EW'(outRdata) : EW'(inData);
            n_wrPtr = !wrPtr;
        end
        if (drain) begin
            n_rdPtr = !rdPtr;
        end
        n_count     = count + 2'(fill) - 2'(drain);
        n_started   = cfg.selected;
        n_inIdx     = push ? inIdx + 32'd1 : inIdx;
        n_outIdx    = pop ? outIdx + 32'd1 : outIdx;
        n_held      = push ? 1'b0 : inReq ? 1'b1 : held;
        n_ackReg    = rst_n && inReq && !ackReg && (KIND == ACK_KIND_POP ? n_count != '0 : n_count != 2'd2)
                      && benchReady(cfg.relayStall, cfg.seed, STREAM, cyc + 32'd1);
        n_outWaited = rst_n && outReq && !pop;
        n_r5Done    = r5Done || r5Now;
        n_dropDone  = dropDone || dropNow;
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
        else benchAssertFail($sformatf("%s R3: request or data changed before the ack", label));
    assert property (@(posedge clk) (!rst_n && $past(!rst_n)) |-> !inReq)
        else benchAssertFail($sformatf("%s R8: request high in reset", label));

    logic reqAtFall, ackAtFall;
    logic [W-1:0] dataAtFall;
    logic [RW-1:0] rdataAtFall;
    logic fellLive = 1'b0;
    logic lowered = 1'b0;
    logic outR1Done = 1'b0;
    logic flipped = 1'b0;
    initial lowerNow = 1'b0;
    initial outR1Low = 1'b0;
    initial rdataFlip = 1'b0;

    // +bad_relay_lower, +bad_relay_r1 and +bad_rdata, each from a falling
    // edge to the next.
    always @(negedge clk) begin
        reqAtFall   <= inReq;
        dataAtFall  <= inData;
        ackAtFall   <= outAck;
        rdataAtFall <= outRdata;
        fellLive    <= rst_n;
        if (rdataFlip) begin
            rdataFlip <= 1'b0;
        end else if (badRdata && !flipped && rst_n && inIdx == cfg.faultAt && inReq && inAck) begin
            rdataFlip <= 1'b1;
            flipped   <= 1'b1;
        end
        if (lowerNow) begin
            lowerNow <= 1'b0;
        end else if (badLower && !lowered && rst_n && inIdx == cfg.faultAt && inReq && inAck) begin
            lowerNow <= 1'b1;
            lowered  <= 1'b1;
        end
        if (outR1Low) begin
            outR1Low <= 1'b0;
        end else if (badOutR1 && !outR1Done && rst_n && outIdx == cfg.faultAt && outReq && !outWaited) begin
            outR1Low  <= 1'b1;
            outR1Done <= 1'b1;
        end
    end

    `DFF_INST(logic, stallSeen)
    logic [RW-1:0] expRdata;
    logic errR1, errR5, errR6, errRdata, errInExtra, errOutExtra, errEarly, errMissed, errRefused, errStall;

    always_comb begin
        if (KIND == ACK_KIND_REQ) begin
            expRdata = RW'(~outData);
        end else if (KIND == ACK_KIND_POP) begin
            expRdata = RW'(benchPayload(cfg.seed, STREAM, 0, RW, 64'(outIdx)));
        end else begin
            expRdata = '0;
        end
        errR1 = fellLive && (inReq != reqAtFall || (inReq && inData != dataAtFall) || outAck != ackAtFall);
        errR5       = rst_n && outAck && !outReq;
        errR6       = KIND != ACK_KIND_PUSH && fellLive && outAck && outRdata != rdataAtFall;
        errRdata    = KIND != ACK_KIND_PUSH && pop && outRdata != expRdata;
        errOutExtra = pop && outIdx >= cfg.n;
        if (KIND == ACK_KIND_POP) begin
            errInExtra = rst_n && inReq && inIdx >= cfg.n;
            errEarly   = clockExact && inReq && !held && inIdx < cfg.n && cyc < inDue;
            errMissed  = clockExact && rst_n && started && !inReq && inIdx < cfg.n && cyc >= inDue;
        end else begin
            errInExtra = push && inIdx >= cfg.n;
            errEarly   = clockExact && push && inIdx < cfg.n && cyc < inDue + regAck;
            errMissed  = clockExact && rst_n && started && allowedNow && !push && inIdx < cfg.n && cyc >= inDue + regAck;
        end
        errRefused  = clockExact && rst_n && outReq && !outAck && (outSame || outWaited);
        errStall    = checkStall && push && inIdx + 32'd1 == cfg.n && !stallSeen;
    end

    `DFF_INST(logic, bad)
    assign n_bad = bad || errR1 || errR5 || errR6 || errRdata || errInExtra || errOutExtra || errEarly || errMissed
                   || errRefused || errStall;
    assign n_stallSeen = stallSeen || (rst_n && inReq && !allowedNow);

    always @(posedge clk) begin
        if (bad) begin
            benchRelay_package::failed = 1'b1;
        end
        if (errR1 && !bad) begin
            $display("BENCH_ERROR %s R1: a pin changed between the falling edge and clock %0d (req %b->%b ack %b->%b)",
                     label, cyc, reqAtFall, inReq, ackAtFall, outAck);
        end
        if (errR5 && !bad) begin
            $display("BENCH_ERROR %s out: R5: ack high with no request at clock %0d", label, cyc);
        end
        if (errR6 && !bad) begin
            $display("BENCH_ERROR %s out: R6: rdata changed between the falling edge and clock %0d", label, cyc);
        end
        if (errRdata && !bad) begin
            $display("BENCH_ERROR %s out: transfer %0d answer is %h, expected %h", label, outIdx, outRdata, expRdata);
        end
        if (errInExtra && !bad && KIND == ACK_KIND_POP) begin
            $display("BENCH_ERROR %s in: request %0d beyond the %0d expected, at clock %0d", label, inIdx, cfg.n, cyc);
        end else if (errInExtra && !bad) begin
            $display("BENCH_ERROR %s in: transfer %0d beyond the %0d expected, at clock %0d: %h", label, inIdx, cfg.n, cyc, inData);
        end
        if (errOutExtra && !bad) begin
            $display("BENCH_ERROR %s out: transfer %0d beyond the %0d expected, at clock %0d", label, outIdx, cfg.n, cyc);
        end
        if (errEarly && !bad && KIND == ACK_KIND_POP) begin
            $display("BENCH_ERROR %s in: request %0d raised at clock %0d, before its due clock %0d", label, inIdx, cyc, inDue);
        end else if (errEarly && !bad) begin
            $display("BENCH_ERROR %s in: transfer %0d at clock %0d, before its due clock %0d", label, inIdx, cyc, inDue + regAck);
        end
        if (errMissed && !bad && KIND == ACK_KIND_POP) begin
            $display("BENCH_ERROR %s in: no request at clock %0d, request %0d due at clock %0d", label, cyc, inIdx, inDue);
        end else if (errMissed && !bad) begin
            $display("BENCH_ERROR %s in: no transfer at clock %0d, transfer %0d due at clock %0d", label, cyc, inIdx, inDue + regAck);
        end
        if (errRefused && !bad) begin
            $display("BENCH_ERROR %s out: refused at clock %0d by a receiver that should not refuse", label, cyc);
        end
        if (errStall && !bad) begin
            $display("BENCH_ERROR %s no request met a clock the relay pattern refuses", label);
        end
        if (push && KIND == ACK_KIND_POP) begin
            $display("XFER %s.in %0d %h", label, cyc, inRdata);
        end else if (push) begin
            $display("XFER %s.in %0d %h", label, cyc, inData);
        end
        if (pop && KIND == ACK_KIND_POP) begin
            $display("XFER %s.out %0d %h", label, cyc, outRdata);
        end else if (pop) begin
            $display("XFER %s.out %0d %h", label, cyc, outData);
        end
    end
`else
    assign lowerNow = 1'b0;
    assign outR1Low = 1'b0;
    assign rdataFlip = 1'b0;
`endif

endmodule: ackRelayLane
