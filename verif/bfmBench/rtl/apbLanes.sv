// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// One lane of the apb bench's RTL sender, relay and completer. A lane takes
// the APB signals as plain vectors, AW address bits and DW data bits. Transfer
// k of a lane is pair j = k/2: an even k writes payload j to apbAddr(j), and
// the odd k after it reads the same address back. An address with its top bit
// set is in the PSLVERR range: the completer answers both transfers with
// PSLVERR, stores nothing and returns 0. Each lane prints "XFER <port> <clock>
// <data>" per completed transfer, with PRDATA on a read, and "BENCH_ERROR ..."
// for the first failed check. The clock is the block's count of edges since
// reset release.
//
// The design logic uses the rtl-core flop macros. The checks are
// simulation-only and sit in an `ifndef SYNTHESIS region per module, where the
// falling-edge samplers and the faults that act on them are raw processes.
//
// +snd_wait=<n> tells a sender how many wait states its completer adds to
// every transfer with no stall pattern: 0 against a zero-time model through
// the src BFM (T1), 1 through the RTL bridge (T4) or the model bridge between
// two BFMs (T5). +rcv_dead=<n> tells a completer how many clocks pass between
// a completion and the next setup beyond APB's minimum of none: 0 from the
// dst BFM (T2), 1 behind either bridge (T4, T5).

// The byte address of pair j: word (5j + stream) mod AP_WORDS at bit 2, with
// the top bit set on every eighth pair, starting with pair 5.
function automatic logic [63:0] apbAddrOf(input int unsigned stream, input bfmBenchTypes_package::benchCountT j,
                                          input int unsigned aw);
    logic [63:0] a;
    logic [31:0] w;
    w = j * 32'd5 + 32'(stream);
    w = w % 32'(apb_package::AP_WORDS);
    a = {30'd0, w, 2'b00};
    if (j % 32'd8 == 32'd5) begin
        a[aw - 1] = 1'b1;
    end
    return a;
endfunction

// Plays the lane's n transfers. Transfer k waits benchGap(k) idle clocks with
// PSEL low, then a setup clock, then access clocks until PREADY. With no gap,
// the next setup follows the completing edge, so back-to-back transfers
// complete one per 2 clocks (AP1).
//
// While nothing refuses on a pattern (+stall=none, +relay_stall=none) every
// completion must land on the clock its own gap pattern and +snd_wait give.
// Every completion checks PSLVERR, and a read checks PRDATA, against the
// pair's write (AP4, AP5). R1 and R6 on the completer's pins: PREADY, PRDATA
// and PSLVERR do not change between the falling edge and the rising edge.
//
// Faults, on a RESET_FAULT lane: +bad_reset_vld raises PSEL in reset, with
// this lane's own R8 check off. On a FAULTS lane, at transfer n/2:
// +bad_extra sends n+1 transfers, +bad_corrupt flips PWDATA bit 0 of the
// write, +bad_idle adds an idle clock its pattern does not have, +bad_early
// cuts one idle clock from the gap its pattern gives (needs a gap at n/2, as
// +gap=alt has). R3 misuse control: +bad_drop lowers PSEL and PENABLE for one
// clock once the access phase has waited a clock for PREADY, then raises both
// again, back in the access phase, so the src BFM's held call can complete.
// +bad_penable does the same to PENABLE alone, with PSEL held high (AP10
// control).
// +bad_setup holds transfer n/2's setup phase for a second clock (R3
// control). +bad_r1 flips PWDATA bit 0 of a read from the falling edge in its
// setup phase to the rising edge that completes it, from transfer n/2 on,
// once (R1 control).
module apbSndLane
    import bfmBenchTypes_package::*;
    import apb_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter int unsigned AW = 8,
    parameter int unsigned DW = 32,
    parameter bit FAULTS = 1'b0,
    parameter bit RESET_FAULT = 1'b0
) (
    output logic psel,
    output logic penable,
    output logic pwrite,
    output logic [AW-1:0] paddr,
    output logic [DW-1:0] pwdata,
    input logic pready,
    input logic [DW-1:0] prdata,
    input logic pslverr,
    input benchCountT cyc,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

`ifndef SYNTHESIS
    benchCfgT cfg;
    benchCountT sndWait;
    bit clockExact;
    bit badResetVld, badExtra, badCorrupt, badIdle, badEarly, badDrop, badSetup, badR1, badPenable;
    benchCountT nSend;
    string label;

    initial begin
        cfg = benchConfig(BENCH);
        sndWait = '0;
        void'($value$plusargs("snd_wait=%d", sndWait));
        clockExact = cfg.rateOn && cfg.relayStall == BENCH_MODE_NONE && cfg.stall == BENCH_MODE_NONE;
        badResetVld = cfg.selected && RESET_FAULT && $test$plusargs("bad_reset_vld");
        badExtra    = cfg.selected && FAULTS && $test$plusargs("bad_extra");
        badCorrupt  = cfg.selected && FAULTS && $test$plusargs("bad_corrupt");
        badIdle     = cfg.selected && FAULTS && $test$plusargs("bad_idle");
        badEarly    = cfg.selected && FAULTS && $test$plusargs("bad_early");
        badDrop     = cfg.selected && FAULTS && $test$plusargs("bad_drop");
        badSetup    = cfg.selected && FAULTS && $test$plusargs("bad_setup");
        badR1       = cfg.selected && FAULTS && $test$plusargs("bad_r1");
        badPenable  = cfg.selected && FAULTS && $test$plusargs("bad_penable");
        nSend = cfg.n + (badExtra ? 32'd1 : 32'd0);
        label = $sformatf("%m");
    end
`else
    localparam benchCfgT cfg = BENCH_CFG_SYNTH;
    localparam benchCountT sndWait = '0;
    localparam bit clockExact = 1'b1;
    localparam bit badResetVld = 1'b0, badExtra = 1'b0, badCorrupt = 1'b0, badIdle = 1'b0, badEarly = 1'b0,
                   badDrop = 1'b0, badSetup = 1'b0, badPenable = 1'b0;
    localparam benchCountT nSend = BENCH_CFG_SYNTH.n;
`endif

    `DFF_INST(logic, started)
    `DFF_INST(benchCountT, idx)
    `DFF_INST(benchCountT, gapLeft)
    `DFF_INST(logic, inAccess)
    `DFF_INST(benchCountT, expClock)
    `DFF_INST(logic, waited)
    `DFF_INST(logic, dropDone)
    `DFF_INST(logic, setupDone)

    logic offered, xfer, dropNow, penableNow, setupHold;
    // Set by the +bad_r1 fault in the checker region.
    logic r1Flip;
    benchCountT pair, firstAt;
    logic [DW-1:0] wdata;

    always_comb begin
        pair = idx >> 1;
        offered = started && gapLeft == '0 && idx < nSend;
        dropNow = badDrop && !dropDone && offered && inAccess && waited && idx == cfg.faultAt;
        penableNow = badPenable && !dropDone && offered && inAccess && waited && idx == cfg.faultAt;
        wdata = DW'(benchPayload(cfg.seed, STREAM, 0, DW, 64'(pair)));
        if (badCorrupt && idx == cfg.faultAt) begin
            wdata[0] = !wdata[0];
        end
        psel    = (offered && !dropNow) || (badResetVld && !rst_n);
        penable = offered && inAccess && !dropNow && !penableNow;
        pwrite  = offered && !idx[0];
        paddr   = offered ? AW'(apbAddrOf(STREAM, pair, AW)) : '0;
        pwdata  = (offered && !idx[0]) ? wdata : '0;
        pwdata[0] = pwdata[0] ^ r1Flip;
        setupHold = badSetup && !setupDone && offered && !inAccess && idx == cfg.faultAt;
        finished = !cfg.selected || (started && idx == nSend);
    end

    assign xfer = rst_n && psel && penable && pready;

    always_comb begin
        n_started  = cfg.selected;
        n_idx      = idx;
        n_gapLeft  = gapLeft;
        n_expClock = expClock;
        n_inAccess = rst_n && offered && !xfer && !setupHold;
        n_waited   = rst_n && penable && !xfer;
        n_dropDone = dropDone || dropNow || penableNow;
        n_setupDone = setupDone || setupHold;
        firstAt    = '0;
        if (!started) begin
            n_gapLeft  = benchGap(cfg.gap, cfg.seed, STREAM, '0, cfg.n);
            firstAt    = benchCountT'(BENCH_FIRST_CLOCK) + benchGap(cfg.gap, cfg.seed, STREAM, '0, cfg.n);
            n_expClock = (firstAt > cfg.sndFirst ? firstAt : cfg.sndFirst) + 32'd1 + sndWait;
        end else if (xfer) begin
            n_idx      = idx + 32'd1;
            n_gapLeft  = benchGap(cfg.gap, cfg.seed, STREAM, idx + 32'd1, cfg.n);
            n_expClock = expClock + 32'd2 + benchGap(cfg.gap, cfg.seed, STREAM, idx + 32'd1, cfg.n) + sndWait;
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
    assert property (@(posedge clk) disable iff (badResetVld) (!rst_n && $past(!rst_n)) |-> !psel)
        else benchAssertFail($sformatf("%s R8: PSEL high in reset", label));

    logic readyAtFall, slverrAtFall;
    logic [DW-1:0] rdataAtFall;
    logic fellLive = 1'b0;

    always @(negedge clk) begin
        readyAtFall  <= pready;
        rdataAtFall  <= prdata;
        slverrAtFall <= pslverr;
        fellLive     <= rst_n;
    end

    // +bad_r1: armed at the falling edge of a read's setup phase, so setup
    // and access carry the same flipped PWDATA, cleared by the rising edge
    // that completes the read.
    logic r1Armed = 1'b0, r1Seen = 1'b0;
    assign r1Flip = r1Armed && !r1Seen;
    always @(negedge clk) begin
        if (badR1 && !r1Armed && rst_n && idx >= cfg.faultAt && psel && !penable && !pwrite) begin
            r1Armed <= 1'b1;
        end
    end
    always @(posedge clk) begin
        if (r1Armed && psel && penable && pready) begin
            r1Seen <= 1'b1;
        end
    end

    logic expErr;
    logic [DW-1:0] expRdata;
    logic errR1, errR6, errResp, errRdata, errClock;

    always_comb begin
        expErr   = apbAddrOf(STREAM, pair, AW) >> (AW - 1) != '0;
        expRdata = DW'(benchPayload(cfg.seed, STREAM, 0, DW, 64'(pair)));
        errR1    = fellLive && pready != readyAtFall;
        errR6    = fellLive && pready && (prdata != rdataAtFall || pslverr != slverrAtFall);
        errResp  = xfer && pslverr != expErr;
        errRdata = xfer && !pwrite && !expErr && prdata != expRdata;
        errClock = clockExact && xfer && cyc != expClock;
    end

    `DFF_INST(logic, bad)
    `DFF_INST(benchCountT, first)
    assign n_bad = bad || errR1 || errR6 || errResp || errRdata || errClock;
    assign n_first = (xfer && idx == '0) ? cyc : first;
    assign pass = !bad;

    always @(posedge clk) begin
        if (errR1 && !bad) begin
            $display("BENCH_ERROR %s R1: PREADY changed between the falling edge and clock %0d", label, cyc);
        end
        if (errR6 && !bad) begin
            $display("BENCH_ERROR %s R6: PRDATA or PSLVERR changed between the falling edge and clock %0d", label, cyc);
        end
        if (errResp && !bad) begin
            $display("BENCH_ERROR %s transfer %0d PSLVERR is %0d, expected %0d", label, idx, pslverr, expErr);
        end
        if (errRdata && !bad) begin
            $display("BENCH_ERROR %s transfer %0d read %h, expected %h", label, idx, prdata, expRdata);
        end
        if (errClock && !bad) begin
            $display("BENCH_ERROR %s transfer %0d at clock %0d, expected clock %0d", label, idx, cyc, expClock);
        end
        if (xfer) begin
            $display("XFER %s %0d %s %h %h", label, cyc, benchStr(pwrite, "w", "r"), paddr, pwrite ? pwdata : prdata);
            if (idx + 32'd1 == nSend) begin
                $display("RATE %s transfers %0d first %0d last %0d", label, nSend, idx == '0 ? cyc : first, cyc);
            end
        end
    end
`else
    assign r1Flip = 1'b0;
    assign pass = 1'b1;
`endif

endmodule: apbSndLane

// Completes and checks the lane's transfers: n of them, and none after. It
// keeps AP_WORDS words, addressed by PADDR[5:2]. PREADY follows the access
// phase and the +stall pattern on the clock, so each clock the pattern
// refuses is a wait state (AP2), and PRDATA and PSLVERR come with it.
//
// Exact clocks, while the relay does not refuse (+relay_stall=none): the
// first setup phase is due on +rcv_first plus gap(0), and setup k on the
// clock after completion k-1, plus gap(k) and +rcv_dead. A setup may come
// neither earlier nor later. Under a stall pattern a transfer must meet a
// clock the pattern refuses at least once, which shows the pattern took
// effect (G3). R3 and R8 on the requester's pins (AP8): an access phase
// follows each setup, and PADDR, PWRITE and PWDATA hold until PREADY.
//
// Faults on a FAULTS lane: +bad_lower drops PREADY after the sample point of
// transfer n/2, from the falling edge to the next falling edge (R4 control).
// +bad_rdata flips PRDATA bit 0 the same way on the read n/2+1 (R6 control).
// +bad_slverr flips PSLVERR on transfer n/2. +bad_nodone is in the block.
module apbRcvLane
    import bfmBenchTypes_package::*;
    import apb_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter int unsigned AW = 8,
    parameter int unsigned DW = 32,
    parameter bit FAULTS = 1'b0
) (
    input logic psel,
    input logic penable,
    input logic pwrite,
    input logic [AW-1:0] paddr,
    input logic [DW-1:0] pwdata,
    output logic pready,
    output logic [DW-1:0] prdata,
    output logic pslverr,
    input benchCountT cyc,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

`ifndef SYNTHESIS
    benchCfgT cfg;
    benchCountT rcvDead;
    bit clockExact, checkStall, badLower, badRdata, badSlverr;
    string label;

    initial begin
        cfg = benchConfig(BENCH);
        rcvDead = '0;
        void'($value$plusargs("rcv_dead=%d", rcvDead));
        clockExact = cfg.rateOn && cfg.relayStall == BENCH_MODE_NONE;
        checkStall = cfg.stall != BENCH_MODE_NONE;
        badLower = cfg.selected && FAULTS && $test$plusargs("bad_lower");
        badRdata = cfg.selected && FAULTS && $test$plusargs("bad_rdata");
        badSlverr = cfg.selected && FAULTS && $test$plusargs("bad_slverr");
        label = $sformatf("%m");
    end
`else
    localparam benchCfgT cfg = BENCH_CFG_SYNTH;
    localparam benchCountT rcvDead = '0;
    localparam bit clockExact = 1'b1;
    localparam bit checkStall = 1'b0;
    localparam bit badLower = 1'b0, badRdata = 1'b0, badSlverr = 1'b0;
`endif

    `DFFNR_INST(logic [AP_WORDS-1:0][DW-1:0], mem)
    `DFF_INST(logic, started)
    `DFF_INST(benchCountT, idx)
    `DFF_INST(benchCountT, due)

    logic access, setup, isErr, allowedNow, xfer;
    logic [3:0] word;
    // Set by the +bad_lower and +bad_rdata faults in the checker region.
    logic lowerNow, rdataFlip;

    always_comb begin
        access = psel && penable;
        setup = psel && !penable;
        isErr = paddr[AW-1];
        word = paddr[5:2];
        allowedNow = benchReady(cfg.stall, cfg.seed, STREAM, cyc);
        pready  = access && allowedNow && !lowerNow;
        pslverr = access && (isErr ^ (badSlverr && idx == cfg.faultAt));
        prdata  = (access && !pwrite && !isErr) ? mem[word] ^ DW'(rdataFlip) : '0;
        finished = !cfg.selected || idx >= cfg.n;
    end

    assign xfer = rst_n && access && pready;

    always_comb begin
        n_mem = mem;
        if (xfer && pwrite && !isErr) begin
            n_mem[word] = pwdata;
        end
        n_started = cfg.selected;
        n_idx = xfer ? idx + 32'd1 : idx;
        n_due = due;
        if (!started) begin
            n_due = cfg.rcvFirst + benchGap(cfg.gap, cfg.seed, STREAM, '0, cfg.n);
        end else if (xfer) begin
            n_due = cyc + 32'd1 + benchGap(cfg.gap, cfg.seed, STREAM, idx + 32'd1, cfg.n) + rcvDead;
        end
    end

`ifndef SYNTHESIS
    // R3 and R8 on the pins a BFM or an RTL requester drives. Synchronous-
    // reset flops hold their reset value from the second edge in reset, so the
    // R8 check starts there.
    assert property (@(posedge clk) disable iff (!rst_n)
                     (psel && !penable) |=> (psel && penable && $stable(paddr) && $stable(pwrite) && $stable(pwdata)))
        else benchAssertFail($sformatf("%s R3: no access phase with the setup phase's address, direction and data", label));
    assert property (@(posedge clk) disable iff (!rst_n)
                     (access && !pready) |=> (access && $stable(paddr) && $stable(pwrite) && $stable(pwdata)))
        else benchAssertFail($sformatf("%s R3: access phase ended or changed before PREADY", label));
    assert property (@(posedge clk) (!rst_n && $past(!rst_n)) |-> !psel)
        else benchAssertFail($sformatf("%s R8: PSEL high in reset", label));

    logic selAtFall, enAtFall, writeAtFall;
    logic [AW-1:0] addrAtFall;
    logic [DW-1:0] wdataAtFall;
    logic fellLive = 1'b0;
    logic lowered = 1'b0;
    logic flipped = 1'b0;
    initial lowerNow = 1'b0;
    initial rdataFlip = 1'b0;

    always @(negedge clk) begin
        selAtFall   <= psel;
        enAtFall    <= penable;
        writeAtFall <= pwrite;
        addrAtFall  <= paddr;
        wdataAtFall <= pwdata;
        fellLive    <= rst_n;
        if (lowerNow) begin
            lowerNow <= 1'b0;
        end else if (badLower && !lowered && rst_n && idx == cfg.faultAt && pready) begin
            lowerNow <= 1'b1;
            lowered  <= 1'b1;
        end
        if (rdataFlip) begin
            rdataFlip <= 1'b0;
        end else if (badRdata && !flipped && rst_n && idx == cfg.faultAt + 32'd1 && pready) begin
            rdataFlip <= 1'b1;
            flipped   <= 1'b1;
        end
    end

    `DFF_INST(logic, stallSeen)
    benchCountT pair;
    logic expWrite;
    logic [AW-1:0] expAddr;
    logic [DW-1:0] expData;
    logic errR1, errExtra, errData, errEarly, errMissed, errStall;

    always_comb begin
        pair     = idx >> 1;
        expWrite = !idx[0];
        expAddr  = AW'(apbAddrOf(STREAM, pair, AW));
        expData  = DW'(benchPayload(cfg.seed, STREAM, 0, DW, 64'(pair)));
        errR1    = fellLive && (psel != selAtFall || penable != enAtFall
                                || (psel && (pwrite != writeAtFall || paddr != addrAtFall || pwdata != wdataAtFall)));
        errExtra = xfer && idx >= cfg.n;
        errData  = xfer && idx < cfg.n && (pwrite != expWrite || paddr != expAddr || (pwrite && pwdata != expData));
        errEarly = clockExact && rst_n && setup && idx < cfg.n && cyc < due;
        errMissed = clockExact && rst_n && started && !psel && idx < cfg.n && cyc >= due;
        errStall = checkStall && xfer && idx + 32'd1 == cfg.n && !stallSeen;
    end

    `DFF_INST(logic, bad)
    `DFF_INST(benchCountT, first)
    assign n_bad = bad || errR1 || errExtra || errData || errEarly || errMissed || errStall;
    assign n_stallSeen = stallSeen || (rst_n && access && !allowedNow);
    assign n_first = (xfer && idx == '0) ? cyc : first;
    assign pass = !bad;

    always @(posedge clk) begin
        if (errR1 && !bad) begin
            $display("BENCH_ERROR %s R1: a requester pin changed between the falling edge and clock %0d", label, cyc);
        end
        if (errExtra && !bad) begin
            $display("BENCH_ERROR %s transfer %0d beyond the %0d expected, at clock %0d", label, idx, cfg.n, cyc);
        end
        if (errData && !bad) begin
            $display("BENCH_ERROR %s transfer %0d is %s %h %h, expected %s %h %h", label, idx, benchStr(pwrite, "w", "r"), paddr,
                     pwdata, benchStr(expWrite, "w", "r"), expAddr, expWrite ? expData : '0);
        end
        if (errEarly && !bad) begin
            $display("BENCH_ERROR %s setup phase of transfer %0d at clock %0d, before its due clock %0d", label, idx, cyc, due);
        end
        if (errMissed && !bad) begin
            $display("BENCH_ERROR %s no setup phase at clock %0d, transfer %0d due at clock %0d", label, cyc, idx, due);
        end
        if (errStall && !bad) begin
            $display("BENCH_ERROR %s no transfer met a clock the stall pattern refuses", label);
        end
        if (xfer) begin
            $display("XFER %s %0d %s %h %h", label, cyc, benchStr(pwrite, "w", "r"), paddr, pwrite ? pwdata : prdata);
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

endmodule: apbRcvLane

// A bridge: a completer port in and a requester port out. The output's setup
// and access phases follow the input's combinationally until the output
// completes, and PSEL stays low in reset; the response is then held in flops and returned on the input
// with PREADY on the next clock, so the bridge adds one wait state and no
// PREADY, PRDATA or PSLVERR follows another port combinationally (R13). The
// +relay_stall pattern gates the input's PREADY. It prints XFER on both
// ports.
//
// Checks: R3 and R8 on the input pins; R1 on the input's requester pins; R1
// and R6 on the output's response pins. While the completer does not refuse
// on a pattern (+stall=none), the output may not wait. Under a relay pattern
// a transfer must meet a clock the pattern refuses at least once (G13).
// Either port passing its n-th transfer is an error.
//
// Faults on a FAULTS lane, from transfer n/2 on, once each:
// +bad_relay_lower lowers the input's PREADY from the falling edge to the
// next falling edge (R1 control); +bad_relay_rdata flips the input's PRDATA
// bit 0 the same way on a read (R6 control); +bad_relay_r1 flips the
// output's PWDATA bit 0 on a read from the falling edge in its setup phase
// to the rising edge that completes it (R1 control); +bad_relay_setup holds the output's PENABLE
// low in the clock after a setup phase (R3 control). +bad_relay_reset_vld
// raises the output's PSEL in reset (R8 control). +bad_comb lowers the
// input's PREADY while interlock (lane A's input PSEL) is high, an interlock
// between ports (R13).
module apbRelayLane
    import bfmBenchTypes_package::*;
    import apb_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter int unsigned AW = 8,
    parameter int unsigned DW = 32,
    parameter bit FAULTS = 1'b0
) (
    input logic inSel,
    input logic inEn,
    input logic inWrite,
    input logic [AW-1:0] inAddr,
    input logic [DW-1:0] inWdata,
    output logic inReady,
    output logic [DW-1:0] inRdata,
    output logic inSlverr,
    output logic outSel,
    output logic outEn,
    output logic outWrite,
    output logic [AW-1:0] outAddr,
    output logic [DW-1:0] outWdata,
    input logic outReady,
    input logic [DW-1:0] outRdata,
    input logic outSlverr,
    input logic interlock,
    input benchCountT cyc,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

`ifndef SYNTHESIS
    benchCfgT cfg;
    bit clockExact, checkStall, badLower, badRdata, badR1, badSetup, badComb, badResetVld;
    string label;

    initial begin
        cfg = benchConfig(BENCH);
        clockExact = cfg.rateOn && cfg.stall == BENCH_MODE_NONE;
        checkStall = cfg.relayStall != BENCH_MODE_NONE;
        badLower = cfg.selected && FAULTS && $test$plusargs("bad_relay_lower");
        badRdata = cfg.selected && FAULTS && $test$plusargs("bad_relay_rdata");
        badR1    = cfg.selected && FAULTS && $test$plusargs("bad_relay_r1");
        badSetup = cfg.selected && FAULTS && $test$plusargs("bad_relay_setup");
        badComb  = cfg.selected && FAULTS && $test$plusargs("bad_comb");
        badResetVld = cfg.selected && FAULTS && $test$plusargs("bad_relay_reset_vld");
        label = $sformatf("%m");
    end
`else
    localparam benchCfgT cfg = BENCH_CFG_SYNTH;
    localparam bit clockExact = 1'b1;
    localparam bit checkStall = 1'b0;
    localparam bit badComb = 1'b0, badResetVld = 1'b0;
`endif

    `DFF_INST(logic, done)
    `DFFNR_INST(logic [DW-1:0], rdataQ)
    `DFF_INST(logic, slverrQ)
    `DFF_INST(benchCountT, inIdx)
    `DFF_INST(benchCountT, outIdx)

    logic allowedNow, inXfer, outXfer;
    // Set by the faults in the checker region.
    logic lowerNow, rdataFlip, r1Flip, enHold;

    always_comb begin
        allowedNow = benchReady(cfg.relayStall, cfg.seed, STREAM, cyc);
        outSel   = (rst_n && inSel && !done) || (badResetVld && !rst_n);
        outEn    = inEn && !done && !enHold;
        outWrite = outSel && inWrite;
        outAddr  = outSel ? inAddr : '0;
        outWdata = outSel ? inWdata : '0;
        outWdata[0] = outWdata[0] ^ r1Flip;
        inReady  = done && allowedNow && !lowerNow && !(badComb && interlock);
        inRdata  = done ? rdataQ : '0;
        inRdata[0] = inRdata[0] ^ rdataFlip;
        inSlverr = done && slverrQ;
    end

    assign outXfer = rst_n && outSel && outEn && outReady;
    assign inXfer  = rst_n && inSel && inEn && inReady;

    always_comb begin
        n_done    = rst_n && (done ? !inXfer : outXfer);
        n_rdataQ  = outXfer ? outRdata : rdataQ;
        n_slverrQ = outXfer ? outSlverr : slverrQ;
        n_inIdx   = inXfer ? inIdx + 32'd1 : inIdx;
        n_outIdx  = outXfer ? outIdx + 32'd1 : outIdx;
    end

`ifndef SYNTHESIS
    assert property (@(posedge clk) disable iff (!rst_n)
                     (inSel && !inEn) |=> (inSel && inEn && $stable(inAddr) && $stable(inWrite) && $stable(inWdata)))
        else benchAssertFail($sformatf("%s R3: no access phase with the setup phase's address, direction and data", label));
    assert property (@(posedge clk) disable iff (!rst_n)
                     (inSel && inEn && !inReady) |=> (inSel && inEn && $stable(inAddr) && $stable(inWrite) && $stable(inWdata)))
        else benchAssertFail($sformatf("%s R3: access phase ended or changed before PREADY", label));
    assert property (@(posedge clk) (!rst_n && $past(!rst_n)) |-> !inSel)
        else benchAssertFail($sformatf("%s R8: PSEL high in reset", label));

    // The faults. A ready or read data changed from a falling edge stays so
    // to the next falling edge; +bad_relay_r1 is armed at the falling edge of
    // a read's setup phase and cleared by the rising edge that completes it.
    logic lowered = 1'b0, flipped = 1'b0, r1Armed = 1'b0, r1Seen = 1'b0, held = 1'b0;
    initial begin
        lowerNow = 1'b0;
        rdataFlip = 1'b0;
        enHold = 1'b0;
    end
    assign r1Flip = r1Armed && !r1Seen;

    always @(negedge clk) begin
        if (lowerNow) begin
            lowerNow <= 1'b0;
        end else if (badLower && !lowered && rst_n && inIdx >= cfg.faultAt && inReady) begin
            lowerNow <= 1'b1;
            lowered  <= 1'b1;
        end
        if (rdataFlip) begin
            rdataFlip <= 1'b0;
        end else if (badRdata && !flipped && rst_n && inIdx >= cfg.faultAt && inReady && !inWrite) begin
            rdataFlip <= 1'b1;
            flipped   <= 1'b1;
        end
        if (badR1 && !r1Armed && rst_n && outIdx >= cfg.faultAt && outSel && !outEn && !outWrite) begin
            r1Armed <= 1'b1;
        end
    end

    always @(posedge clk) begin
        if (r1Armed && outSel && outEn && outReady) begin
            r1Seen <= 1'b1;
        end
        if (enHold) begin
            enHold <= 1'b0;
        end else if (badSetup && !held && rst_n && outIdx >= cfg.faultAt && outSel && !outEn) begin
            enHold <= 1'b1;
            held   <= 1'b1;
        end
    end

    logic readyAtFall, slverrAtFall, selAtFall, enAtFall, writeAtFall;
    logic [DW-1:0] rdataAtFall, wdataAtFall;
    logic [AW-1:0] addrAtFall;
    logic fellLive = 1'b0;

    always @(negedge clk) begin
        readyAtFall  <= outReady;
        rdataAtFall  <= outRdata;
        slverrAtFall <= outSlverr;
        selAtFall    <= inSel;
        enAtFall     <= inEn;
        writeAtFall  <= inWrite;
        addrAtFall   <= inAddr;
        wdataAtFall  <= inWdata;
        fellLive     <= rst_n;
    end

    `DFF_INST(logic, stallSeen)
    logic errInR1, errR1, errR6, errWaited, errInExtra, errOutExtra, errStall;

    always_comb begin
        errInR1     = fellLive && (inSel != selAtFall || inEn != enAtFall
                                   || (inSel && (inWrite != writeAtFall || inAddr != addrAtFall || inWdata != wdataAtFall)));
        errR1       = fellLive && outReady != readyAtFall;
        errR6       = fellLive && outReady && (outRdata != rdataAtFall || outSlverr != slverrAtFall);
        errWaited   = clockExact && rst_n && outSel && outEn && !outReady;
        errInExtra  = inXfer && inIdx >= cfg.n;
        errOutExtra = outXfer && outIdx >= cfg.n;
        errStall    = checkStall && inXfer && inIdx + 32'd1 == cfg.n && !stallSeen;
    end

    `DFF_INST(logic, bad)
    assign n_bad = bad || errInR1 || errR1 || errR6 || errWaited || errInExtra || errOutExtra || errStall;
    assign n_stallSeen = stallSeen || (rst_n && done && !allowedNow);

    always @(posedge clk) begin
        if (bad) begin
            benchRelay_package::failed = 1'b1;
        end
        if (errInR1 && !bad) begin
            $display("BENCH_ERROR %s in: R1: a requester pin changed between the falling edge and clock %0d", label, cyc);
        end
        if (errR1 && !bad) begin
            $display("BENCH_ERROR %s out: R1: PREADY changed between the falling edge and clock %0d", label, cyc);
        end
        if (errR6 && !bad) begin
            $display("BENCH_ERROR %s out: R6: PRDATA or PSLVERR changed between the falling edge and clock %0d", label, cyc);
        end
        if (errWaited && !bad) begin
            $display("BENCH_ERROR %s out: wait state at clock %0d from a completer that should not wait", label, cyc);
        end
        if (errInExtra && !bad) begin
            $display("BENCH_ERROR %s in: transfer %0d beyond the %0d expected, at clock %0d", label, inIdx, cfg.n, cyc);
        end
        if (errOutExtra && !bad) begin
            $display("BENCH_ERROR %s out: transfer %0d beyond the %0d expected, at clock %0d", label, outIdx, cfg.n, cyc);
        end
        if (errStall && !bad) begin
            $display("BENCH_ERROR %s no transfer met a clock the relay pattern refuses", label);
        end
        if (inXfer) begin
            $display("XFER %s.in %0d %s %h %h", label, cyc, benchStr(inWrite, "w", "r"), inAddr, inWrite ? inWdata : inRdata);
        end
        if (outXfer) begin
            $display("XFER %s.out %0d %s %h %h", label, cyc, benchStr(outWrite, "w", "r"), outAddr, outWrite ? outWdata : outRdata);
        end
    end
`else
    assign lowerNow = 1'b0;
    assign rdataFlip = 1'b0;
    assign r1Flip = 1'b0;
    assign enHold = 1'b0;
`endif

endmodule: apbRelayLane
