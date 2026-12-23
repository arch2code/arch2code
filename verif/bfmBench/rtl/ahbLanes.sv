// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// One lane of the ahb bench's RTL manager, relay and subordinate, as
// model/ahbLanes.h. A lane takes the AHB-Lite signals as plain vectors, AW
// address bits and DW data bits, and every transfer is DW bits wide. Burst b
// of a lane belongs to pair p = b/2: an even b writes the pair's burst and the
// odd b after it reads it back. The pair's shape cycles on p % 10 through
// SINGLE, INCR of 3, INCR4, INCR8, INCR16, WRAP4, WRAP8, WRAP16, an INCR of 4
// that starts two beats below 1 KB and so splits into two INCR bursts there,
// and a SINGLE in the ERROR range, the addresses with their top bit set.
// Pairs with p % 10 of 2 and 3 are locked, each burst a lock sequence of its
// own, so the manager drives one IDLE with HMASTLOCK low between two locked
// bursts. Beat i of pair p carries payload p*16 + i.
//
// The design logic uses the rtl-core flop macros. The checks are
// simulation-only and sit in an `ifndef SYNTHESIS region per module, where the
// falling-edge samplers and the faults that act on them are raw processes.
//
// +snd_wait=<n> tells a manager how many wait states its subordinate adds to
// every OKAY transfer: 0 against a zero-time model through the src BFM (T1),
// 1 through the RTL bridge (T4). With no +snd_wait the manager does not count
// wait states. +rcv_dense tells a subordinate that the manager sends with no
// gap, so each transfer is taken on the clock after the one before, one clock
// later after an ERROR or between two locked bursts (T2).

// HTRANS and HBURST codes (AMBA AHB-Lite, ARM IHI 0033).
localparam logic [1:0] AH_IDLE = 2'd0, AH_BUSY = 2'd1, AH_NONSEQ = 2'd2, AH_SEQ = 2'd3;
localparam logic [2:0] AH_SINGLE = 3'd0, AH_INCR = 3'd1, AH_WRAP4 = 3'd2, AH_INCR4 = 3'd3, AH_WRAP8 = 3'd4,
                       AH_INCR8 = 3'd5, AH_WRAP16 = 3'd6, AH_INCR16 = 3'd7;

// Pair shape, beats, lock, ERROR range and burst code of burst b.
function automatic int unsigned ahbShapeOf(input bfmBenchTypes_package::benchCountT b);
    return int'((b >> 1) % 32'd10);
endfunction

function automatic bfmBenchTypes_package::benchCountT ahbLenOf(input bfmBenchTypes_package::benchCountT b);
    case (ahbShapeOf(b))
        1:       return 32'd3;
        2, 5, 8: return 32'd4;
        3, 6:    return 32'd8;
        4, 7:    return 32'd16;
        default: return 32'd1;
    endcase
endfunction

function automatic logic ahbLockedOf(input bfmBenchTypes_package::benchCountT b);
    return ahbShapeOf(b) == 2 || ahbShapeOf(b) == 3;
endfunction

function automatic logic ahbErrOf(input bfmBenchTypes_package::benchCountT b);
    return ahbShapeOf(b) == 9;
endfunction

function automatic logic [2:0] ahbBurstOf(input bfmBenchTypes_package::benchCountT b);
    case (ahbShapeOf(b))
        1, 8:    return AH_INCR;
        2:       return AH_INCR4;
        3:       return AH_INCR8;
        4:       return AH_INCR16;
        5:       return AH_WRAP4;
        6:       return AH_WRAP8;
        7:       return AH_WRAP16;
        default: return AH_SINGLE;
    endcase
endfunction

// Transfers in the first n bursts.
function automatic bfmBenchTypes_package::benchCountT ahbTotalOf(input bfmBenchTypes_package::benchCountT n);
    bfmBenchTypes_package::benchCountT t;
    t = '0;
    for (bfmBenchTypes_package::benchCountT b = '0; b < n; b++) begin
        t += ahbLenOf(b);
    end
    return t;
endfunction

// NONSEQ on a burst's first beat and on the beat that starts the second half
// of the split INCR, SEQ otherwise.
function automatic logic [1:0] ahbTransOf(input bfmBenchTypes_package::benchCountT b,
                                          input bfmBenchTypes_package::benchCountT i);
    return (i == '0 || (ahbShapeOf(b) == 8 && i == 32'd2)) ? AH_NONSEQ : AH_SEQ;
endfunction

// The byte address of beat i of burst b, for transfers of `bytes` bytes and
// an aw-bit address: a 128-byte window per pair, in the upper 1 KB on odd
// pairs; a WRAP starts two beats into its window.
function automatic logic [63:0] ahbAddrOf(input int unsigned stream, input bfmBenchTypes_package::benchCountT b,
                                          input bfmBenchTypes_package::benchCountT i, input int unsigned bytes,
                                          input int unsigned aw);
    logic [63:0] p, win, start, span, base;
    int unsigned s;
    p = 64'(b >> 1);
    s = ahbShapeOf(b);
    win = (((p * 64'd7 + 64'(stream)) % 64'd8) << 7) | ((p % 64'd2) << 10);
    start = win;
    if (s == 8) begin
        start = 64'h400 - 64'(2 * bytes);
    end else if (s >= 5 && s <= 7) begin
        start = win + 64'(2 * bytes);
    end else if (s == 9) begin
        start = win | (64'd1 << (aw - 1));
    end
    if (s >= 5 && s <= 7) begin
        span = 64'(ahbLenOf(b)) * 64'(bytes);
        base = start & ~(span - 64'd1);
        return base + ((start - base + 64'(i) * 64'(bytes)) % span);
    end
    return start + 64'(i) * 64'(bytes);
endfunction

// Plays the lane's n bursts as a pipelined manager: the address phase of the
// next transfer goes out during the data phase of the one before, and HREADY
// follows HREADYOUT. Burst b waits benchGap(b) IDLE clocks before its first
// beat, and beat i > 0 of a burst waits benchGap(16b + i) BUSY clocks with the
// beat's address and control. An IDLE or BUSY address phase counts only at an
// edge with HREADY high, so no pending address phase changes during a wait
// state.
//
// Every completion checks HRESP and a read checks HRDATA against the pair's
// write (H3). An ERROR must take two cycles, the first with HREADYOUT low (H3).
// HREADYOUT, HRDATA and HRESP must not change between the falling edge and the
// rising edge. With +snd_wait and no pattern that refuses, every OKAY transfer
// must have exactly that many wait states (H6).
//
// Faults on a RESET_FAULT lane: +bad_reset_vld raises a NONSEQ in reset, with
// this lane's own reset check off. On a FAULTS lane, at burst n/2: +bad_extra
// sends n+1 bursts, +bad_corrupt flips HWDATA bit 0 of the first beat,
// +bad_hsize drives HSIZE one step wider than the bus, +bad_align sets
// HADDR bit 0, +bad_1k sends the split INCR from there on as one burst across
// 1 KB, and +bad_busy drives one BUSY before the first SINGLE. From burst n/2
// on, once: +bad_hready lowers HREADY for one clock while HREADYOUT is high,
// at an address phase with no data phase, and the lane holds that address
// phase for the clock (H6 control). Legal control:
// +err_cancel drives IDLE in the second cycle of every ERROR and sends the
// cancelled transfer again after it.
module ahbSndLane
    import bfmBenchTypes_package::*;
    import ahb_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter int unsigned AW = 12,
    parameter int unsigned DW = 32,
    parameter bit FAULTS = 1'b0,
    parameter bit RESET_FAULT = 1'b0
) (
    output logic hsel,
    output logic [AW-1:0] haddr,
    output logic [1:0] htrans,
    output logic hwrite,
    output logic [2:0] hsize,
    output logic [2:0] hburst,
    output logic [3:0] hprot,
    output logic hmastlock,
    output logic [DW-1:0] hwdata,
    output logic hready,
    input logic hreadyout,
    input logic [DW-1:0] hrdata,
    input logic hresp,
    input benchCountT cyc,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

    localparam int unsigned BYTES = DW / 8;
    localparam logic [2:0] SIZE = 3'($clog2(BYTES));

`ifndef SYNTHESIS
    benchCfgT cfg;
    int sndWait;
    bit waitExact;
    bit badResetVld, badExtra, badCorrupt, badHsize, badAlign, bad1k, badBusy, errCancel, badHready;
    benchCountT nSend;
    string label;

    initial begin
        cfg = benchConfig(BENCH);
        sndWait = -1;
        void'($value$plusargs("snd_wait=%d", sndWait));
        waitExact = sndWait >= 0 && cfg.rateOn && cfg.stall == BENCH_MODE_NONE && cfg.relayStall == BENCH_MODE_NONE;
        badResetVld = cfg.selected && RESET_FAULT && $test$plusargs("bad_reset_vld");
        badExtra    = cfg.selected && FAULTS && $test$plusargs("bad_extra");
        badCorrupt  = cfg.selected && FAULTS && $test$plusargs("bad_corrupt");
        badHsize    = cfg.selected && FAULTS && $test$plusargs("bad_hsize");
        badAlign    = cfg.selected && FAULTS && $test$plusargs("bad_align");
        bad1k       = cfg.selected && FAULTS && $test$plusargs("bad_1k");
        badBusy     = cfg.selected && FAULTS && $test$plusargs("bad_busy");
        errCancel   = cfg.selected && FAULTS && $test$plusargs("err_cancel");
        badHready   = cfg.selected && FAULTS && $test$plusargs("bad_hready");
        nSend = cfg.n + (badExtra ? 32'd1 : 32'd0);
        label = $sformatf("%m");
    end
`else
    localparam benchCfgT cfg = BENCH_CFG_SYNTH;
    localparam bit badResetVld = 1'b0, badCorrupt = 1'b0, badHsize = 1'b0, badAlign = 1'b0, bad1k = 1'b0,
                   badBusy = 1'b0, errCancel = 1'b0, badHready = 1'b0;
    localparam benchCountT nSend = BENCH_CFG_SYNTH.n;
`endif

    `DFF_INST(logic, started)
    `DFF_INST(benchCountT, burst)
    `DFF_INST(benchCountT, beat)
    `DFF_INST(benchCountT, gapLeft)
    `DFF_INST(logic, lockIdle)
    `DFF_INST(logic, dpVld)
    `DFF_INST(benchCountT, dpBurst)
    `DFF_INST(benchCountT, dpBeat)
    `DFF_INST(logic, errFirst)
    `DFF_INST(benchCountT, waits)
    `DFF_INST(logic, busyDone)
    `DFF_INST(logic, hreadyDone)

    logic apAvail, busyNow, badBusyNow, cancelNow, take, newBurst, faultBeat, hreadyLow;
    logic [1:0] trans;
    logic [DW-1:0] wdata;
    benchCountT lenNow, nextGap, dpNum;

    always_comb begin
        lenNow    = ahbLenOf(burst);
        faultBeat = burst == cfg.faultAt && beat == '0;
        cancelNow = errCancel && dpVld && errFirst;
        badBusyNow = badBusy && !busyDone && started && burst >= cfg.faultAt && burst < nSend && gapLeft == '0 &&
                     !lockIdle && lenNow == 32'd1 && beat == '0;
        apAvail   = started && burst < nSend && gapLeft == '0 && !lockIdle && !cancelNow && !badBusyNow;
        trans     = ahbTransOf(burst, beat);
        if (bad1k && burst >= cfg.faultAt && ahbShapeOf(burst) == 8 && beat == 32'd2) begin
            trans = AH_SEQ;
        end
        busyNow   = started && burst < nSend && !apAvail && !cancelNow && trans == AH_SEQ && gapLeft != '0;
        hsel      = apAvail || busyNow || badBusyNow || (badResetVld && !rst_n);
        htrans    = apAvail ? trans : ((busyNow || badBusyNow) ? AH_BUSY : ((badResetVld && !rst_n) ? AH_NONSEQ : AH_IDLE));
        haddr     = '0;
        hwrite    = 1'b0;
        hsize     = '0;
        hburst    = '0;
        hprot     = '0;
        hmastlock = 1'b0;
        if (apAvail || busyNow || badBusyNow) begin
            haddr     = AW'(ahbAddrOf(STREAM, burst, beat, BYTES, AW));
            hwrite    = !burst[0];
            hsize     = SIZE;
            hburst    = ahbBurstOf(burst);
            hprot     = 4'((burst >> 1) & 32'hf);
            hmastlock = ahbLockedOf(burst);
            if (badHsize && faultBeat) begin
                hsize = SIZE + 3'd1;
            end
            if (badAlign && faultBeat) begin
                haddr[0] = 1'b1;
            end
        end
        dpNum = (dpBurst >> 1) * 32'd16 + dpBeat;
        wdata = DW'(benchPayload(cfg.seed, STREAM, 0, DW, 64'(dpNum)));
        if (badCorrupt && dpBurst == cfg.faultAt && dpBeat == '0) begin
            wdata[0] = !wdata[0];
        end
        hwdata    = (dpVld && !dpBurst[0]) ? wdata : '0;
        finished  = !cfg.selected || (started && burst == nSend && !dpVld);
        hreadyLow = badHready && !hreadyDone && rst_n && apAvail && !dpVld && burst >= cfg.faultAt;
    end

    // HREADY follows HREADYOUT on a point-to-point link, except in the clock
    // +bad_hready lowers it.
    assign hready = hreadyout && !hreadyLow;
    assign take = rst_n && hready;

    always_comb begin
        n_started  = cfg.selected;
        n_burst    = burst;
        n_beat     = beat;
        n_gapLeft  = gapLeft;
        n_lockIdle = lockIdle;
        n_dpVld    = dpVld;
        n_dpBurst  = dpBurst;
        n_dpBeat   = dpBeat;
        n_errFirst = errFirst;
        n_waits    = waits;
        n_busyDone = busyDone;
        n_hreadyDone = hreadyDone || hreadyLow;
        newBurst   = 1'b0;
        nextGap    = '0;
        if (!rst_n) begin
            n_dpVld = 1'b0;
        end else if (!started) begin
            n_gapLeft = benchGap(cfg.gap, cfg.seed, STREAM, '0, cfg.n);
        end else if (take) begin
            n_dpVld    = apAvail;
            n_errFirst = 1'b0;
            n_waits    = '0;
            if (apAvail) begin
                n_dpBurst = burst;
                n_dpBeat  = beat;
                newBurst  = beat + 32'd1 == lenNow;
                if (newBurst) begin
                    n_burst = burst + 32'd1;
                    n_beat  = '0;
                    nextGap = benchGap(cfg.gap, cfg.seed, STREAM, burst + 32'd1, cfg.n);
                end else begin
                    n_beat  = beat + 32'd1;
                    nextGap = benchGap(cfg.gap, cfg.seed, STREAM, (burst << 4) + beat + 32'd1, cfg.n);
                end
                n_gapLeft  = nextGap;
                n_lockIdle = newBurst && ahbLockedOf(burst) && ahbLockedOf(burst + 32'd1) && nextGap == '0;
            end else if (badBusyNow) begin
                n_busyDone = 1'b1;
            end else if (gapLeft != '0) begin
                n_gapLeft = gapLeft - 32'd1;
            end else if (lockIdle) begin
                n_lockIdle = 1'b0;
            end
        end else if (dpVld) begin
            if (hresp) begin
                n_errFirst = 1'b1;
            end else begin
                n_waits = waits + 32'd1;
            end
        end
    end

`ifndef SYNTHESIS
    // Reset check on its own output. Synchronous-reset flops hold their reset
    // value from the second edge in reset, so the check starts there.
    assert property (@(posedge clk) disable iff (badResetVld) (!rst_n && $past(!rst_n)) |-> !(hsel && htrans[1]))
        else benchAssertFail($sformatf("%s reset: a transfer in reset", label));

    logic readyAtFall, respAtFall;
    logic [DW-1:0] rdataAtFall;
    logic fellLive = 1'b0;

    always @(negedge clk) begin
        readyAtFall <= hreadyout;
        rdataAtFall <= hrdata;
        respAtFall  <= hresp;
        fellLive    <= rst_n && dpVld;
    end

    logic complete, expErr;
    logic [DW-1:0] expRdata;
    logic errR1, errR6, errResp, errRdata, err1, errWait;

    always_comb begin
        complete = rst_n && hreadyout && dpVld;
        expErr   = ahbErrOf(dpBurst);
        expRdata = DW'(benchPayload(cfg.seed, STREAM, 0, DW, 64'(dpNum)));
        errR1    = fellLive && hreadyout != readyAtFall;
        errR6    = fellLive && hreadyout && (hrdata != rdataAtFall || hresp != respAtFall);
        errResp  = complete && hresp != expErr;
        errRdata = complete && dpBurst[0] && !expErr && hrdata != expRdata;
        err1     = complete && hresp && !errFirst;
        errWait  = waitExact && complete && !expErr && waits != benchCountT'(sndWait);
    end

    `DFF_INST(logic, bad)
    `DFF_INST(benchCountT, first)
    `DFF_INST(benchCountT, count)
    assign n_bad = bad || errR1 || errR6 || errResp || errRdata || err1 || errWait;
    assign n_first = (complete && count == '0) ? cyc : first;
    assign n_count = count + (complete ? 32'd1 : 32'd0);
    assign pass = !bad;

    always @(posedge clk) begin
        if (errR1 && !bad) begin
            $display("BENCH_ERROR %s R1: HREADYOUT changed between the falling edge and clock %0d", label, cyc);
        end
        if (errR6 && !bad) begin
            $display("BENCH_ERROR %s R6: HRDATA or HRESP changed between the falling edge and clock %0d", label, cyc);
        end
        if (err1 && !bad) begin
            $display("BENCH_ERROR %s burst %0d beat %0d single-cycle ERROR at clock %0d", label, dpBurst, dpBeat, cyc);
        end
        if (errResp && !bad) begin
            $display("BENCH_ERROR %s burst %0d beat %0d HRESP is %0d, expected %0d", label, dpBurst, dpBeat, hresp, expErr);
        end
        if (errRdata && !bad) begin
            $display("BENCH_ERROR %s burst %0d beat %0d read %h, expected %h", label, dpBurst, dpBeat, hrdata, expRdata);
        end
        if (errWait && !bad) begin
            $display("BENCH_ERROR %s burst %0d beat %0d had %0d wait states at clock %0d, expected %0d", label, dpBurst,
                     dpBeat, waits, cyc, sndWait);
        end
        if (complete) begin
            $display("XFER %s %0d %s %0d %0d %h", label, cyc, benchStr(!dpBurst[0], "w", "r"), dpBurst, dpBeat,
                     !dpBurst[0] ? hwdata : hrdata);
            if (dpBurst + 32'd1 == nSend && dpBeat + 32'd1 == ahbLenOf(dpBurst)) begin
                $display("RATE %s transfers %0d first %0d last %0d", label, count + 32'd1, count == '0 ? cyc : first, cyc);
            end
        end
    end
`else
    assign pass = 1'b1;
`endif

endmodule: ahbSndLane

// Subordinate-side protocol checks on a manager's pins, for the RTL
// subordinate (SUB) and the RTL relay's input: no transfer in reset from the
// second edge in it, HSIZE no wider than the bus, HADDR aligned to HSIZE, no
// SEQ that crosses a 1 KB boundary, and no BUSY in a SINGLE burst. Each stops
// the run. +no_sub_check turns the subordinates' checks off, so a row can
// show that the relay's input check fires.
module ahbSubCheck
    import bfmBenchTypes_package::*;
#(
    parameter int unsigned AW = 12,
    parameter int unsigned DW = 32,
    parameter bit SUB = 1'b1
) (
    input logic hsel,
    input logic [AW-1:0] haddr,
    input logic [1:0] htrans,
    input logic [2:0] hsize,
    input logic [2:0] hburst,
    input logic hready,
    input clk, rst_n
);
`ifndef SYNTHESIS
    `include "bfmBenchShared.svh"

    localparam logic [2:0] SIZE = 3'($clog2(DW / 8));
    string label;
    bit off;
    initial begin
        label = $sformatf("%m");
        off = SUB && $test$plusargs("no_sub_check");
    end

    // An action block runs after the edge, so each message prints the values
    // the assertion sampled.
    logic take;
    logic [AW-1:0] lastAddr;
    assign take = rst_n && hready && hsel && htrans[1];
    always @(posedge clk) begin
        if (take) begin
            lastAddr <= haddr;
        end
    end

    assert property (@(posedge clk) disable iff (off) (!rst_n && $past(!rst_n)) |-> !(hsel && htrans[1]))
        else benchAssertFail($sformatf("%s reset: a transfer in reset", label));
    assert property (@(posedge clk) disable iff (off) take |-> hsize <= SIZE)
        else benchAssertFail($sformatf("%s HSIZE %0d is wider than the %0d-bit bus", label, $sampled(hsize), DW));
    assert property (@(posedge clk) disable iff (off) take |-> (haddr & AW'((32'd1 << hsize) - 32'd1)) == '0)
        else benchAssertFail($sformatf("%s HADDR %h is not aligned to HSIZE %0d", label, $sampled(haddr), $sampled(hsize)));
    assert property (@(posedge clk) disable iff (off) (take && htrans == AH_SEQ) |-> haddr[AW-1:10] == lastAddr[AW-1:10])
        else benchAssertFail($sformatf("%s SEQ to %h crosses the 1 KB boundary after %h", label, $sampled(haddr), $sampled(lastAddr)));
    assert property (@(posedge clk) disable iff (off) (rst_n && hsel && htrans == AH_BUSY) |-> hburst != AH_SINGLE)
        else benchAssertFail($sformatf("%s BUSY in a SINGLE burst", label));
`endif
endmodule: ahbSubCheck

// Serves the lane's transfers. Each transfer's address phase is checked
// against the script when the subordinate takes it, and a write's HWDATA when
// its data phase completes. HREADYOUT follows the stall pattern, so a clock
// the pattern refuses is a wait state (H2). An address in the ERROR range gets
// a two-cycle ERROR (H3); the subordinate stores nothing there.
//
// With +rcv_dense every take has an exact clock: the first on +rcv_first,
// default 1, the next on the clock after the one before (H1). Under a stall
// pattern a transfer must meet a clock the pattern refuses at least once,
// which shows the pattern took effect (G3).
//
// Faults on a FAULTS lane, from transfer n/2: +bad_lower lowers HREADYOUT from
// the falling edge before a completion to the next rising edge, once;
// +bad_rdata flips HRDATA bit 0 the same way on a read; +bad_err1 answers
// every ERROR in one cycle.
module ahbRcvLane
    import bfmBenchTypes_package::*;
    import ahb_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter int unsigned AW = 12,
    parameter int unsigned DW = 32,
    parameter bit FAULTS = 1'b0
) (
    input logic hsel,
    input logic [AW-1:0] haddr,
    input logic [1:0] htrans,
    input logic hwrite,
    input logic [2:0] hsize,
    input logic [2:0] hburst,
    input logic [3:0] hprot,
    input logic hmastlock,
    input logic [DW-1:0] hwdata,
    input logic hready,
    output logic hreadyout,
    output logic [DW-1:0] hrdata,
    output logic hresp,
    input benchCountT cyc,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

    localparam int unsigned BYTES = DW / 8;
    localparam int unsigned WORD_BITS = $clog2(AH_WORDS);

`ifndef SYNTHESIS
    benchCfgT cfg;
    bit dense, checkStall, badLower, badRdata, badErr1;
    benchCountT total, rcvFirst;
    string label;

    initial begin
        cfg = benchConfig(BENCH);
        dense    = $test$plusargs("rcv_dense") && cfg.rateOn && cfg.stall == BENCH_MODE_NONE;
        checkStall = cfg.stall != BENCH_MODE_NONE;
        rcvFirst = 32'd1;
        void'($value$plusargs("rcv_first=%d", rcvFirst));
        badLower = cfg.selected && FAULTS && $test$plusargs("bad_lower");
        badRdata = cfg.selected && FAULTS && $test$plusargs("bad_rdata");
        badErr1  = cfg.selected && FAULTS && $test$plusargs("bad_err1");
        total = ahbTotalOf(cfg.n);
        label = $sformatf("%m");
    end
`else
    localparam benchCfgT cfg = BENCH_CFG_SYNTH;
    localparam bit badErr1 = 1'b0;
    localparam benchCountT total = ahbTotalOf(BENCH_CFG_SYNTH.n);
`endif

    `DFF_INST(logic, dpVld)
    `DFF_INST(logic [AW-1:0], dpAddr)
    `DFF_INST(logic, dpWrite)
    `DFF_INST(logic, errPhase)
    `DFF_INST(benchCountT, k)
    `DFFNR_INST(logic [AH_WORDS-1:0][DW-1:0], mem)

    logic take, complete, allowedNow, dpErr, readyNow;
    // Set by the +bad_lower and +bad_rdata faults in the checker region.
    logic lowerNow, rdataFlip;
    logic [WORD_BITS-1:0] word;

    always_comb begin
        allowedNow = benchReady(cfg.stall, cfg.seed, STREAM, cyc);
        dpErr      = dpAddr[AW-1];
        word       = WORD_BITS'(dpAddr >> $clog2(BYTES));
        hresp      = 1'b0;
        hrdata     = '0;
        readyNow   = 1'b1;
        if (dpVld && dpErr) begin
            readyNow = errPhase || (badErr1 && allowedNow);
            hresp    = errPhase || allowedNow;
        end else if (dpVld) begin
            readyNow = allowedNow;
            hrdata   = dpWrite ? '0 : mem[word] ^ DW'(rdataFlip);
        end
        hreadyout  = readyNow && !lowerNow;
        take       = rst_n && hready && hsel && htrans[1];
        complete   = rst_n && dpVld && hreadyout;
        finished   = !cfg.selected || (k == total && !dpVld);
    end

    always_comb begin
        n_dpVld    = dpVld;
        n_dpAddr   = dpAddr;
        n_dpWrite  = dpWrite;
        n_errPhase = errPhase;
        n_k        = k;
        n_mem      = mem;
        if (!rst_n) begin
            n_dpVld    = 1'b0;
            n_errPhase = 1'b0;
        end else begin
            if (complete) begin
                n_dpVld    = 1'b0;
                n_errPhase = 1'b0;
                if (dpWrite && !dpErr) begin
                    n_mem[word] = hwdata;
                end
            end else if (dpVld && dpErr && hresp) begin
                n_errPhase = 1'b1;
            end
            if (take) begin
                n_dpVld   = 1'b1;
                n_dpAddr  = haddr;
                n_dpWrite = hwrite;
                n_k       = k + 32'd1;
            end
        end
    end

    ahbSubCheck #(.AW(AW), .DW(DW)) uCheck (.hsel, .haddr, .htrans, .hsize, .hburst, .hready, .clk, .rst_n);

`ifndef SYNTHESIS
    // The script position of the next transfer, and of the one in its data
    // phase.
    benchCountT sb = '0, si = '0, dpB = '0, dpI = '0, lastTake = '0;
    logic lastErr = 1'b0;
    always @(posedge clk) begin
        if (!rst_n) begin
            sb <= '0;
            si <= '0;
        end else if (take) begin
            dpB <= sb;
            dpI <= si;
            lastTake <= cyc;
            lastErr <= haddr[AW-1];
            if (si + 32'd1 == ahbLenOf(sb)) begin
                sb <= sb + 32'd1;
                si <= '0;
            end else begin
                si <= si + 32'd1;
            end
        end
    end

    // +bad_lower and +bad_rdata act from the falling edge before a completion
    // to the rising edge, once: armed at that falling edge, cleared by the
    // rising edge after it.
    logic lowerArmed = 1'b0, lowerSeen = 1'b0, rdataArmed = 1'b0, rdataSeen = 1'b0;
    assign lowerNow = lowerArmed && !lowerSeen;
    assign rdataFlip = rdataArmed && !rdataSeen;
    always @(negedge clk) begin
        if (badLower && !lowerArmed && rst_n && dpVld && !dpErr && readyNow && k > cfg.faultAt) begin
            lowerArmed <= 1'b1;
        end
        if (badRdata && !rdataArmed && rst_n && dpVld && !dpErr && !dpWrite && readyNow && k > cfg.faultAt) begin
            rdataArmed <= 1'b1;
        end
    end
    always @(posedge clk) begin
        if (lowerArmed) begin
            lowerSeen <= 1'b1;
        end
        if (rdataArmed) begin
            rdataSeen <= 1'b1;
        end
    end

    `DFF_INST(logic, stallSeen)
    logic [63:0] expAddr;
    logic [DW-1:0] expWdata;
    logic errScript, errExtra, errWdata, errDense, errStall;
    benchCountT dueAt, dpNum;

    always_comb begin
        expAddr   = ahbAddrOf(STREAM, sb, si, BYTES, AW);
        dpNum     = (dpB >> 1) * 32'd16 + dpI;
        expWdata  = DW'(benchPayload(cfg.seed, STREAM, 0, DW, 64'(dpNum)));
        errExtra  = take && k >= total;
        errScript = take && !errExtra && (haddr != AW'(expAddr) || htrans != ahbTransOf(sb, si) ||
                    hburst != ahbBurstOf(sb) || hwrite != !sb[0] || hsize != 3'($clog2(BYTES)) ||
                    hprot != 4'((sb >> 1) & 32'hf) || hmastlock != ahbLockedOf(sb));
        errWdata  = complete && dpWrite && !dpErr && hwdata != expWdata;
        dueAt     = k == '0 ? rcvFirst :
                    lastTake + 32'd1 + (lastErr ? 32'd1 : 32'd0) +
                    ((si == '0 && sb != '0 && ahbLockedOf(sb) && ahbLockedOf(sb - 32'd1)) ? 32'd1 : 32'd0);
        errDense  = dense && take && k < total && cyc != dueAt;
        errStall  = checkStall && complete && k == total && !stallSeen;
    end

    `DFF_INST(logic, bad)
    assign n_stallSeen = stallSeen || (rst_n && dpVld && !allowedNow);
    assign n_bad = bad || errScript || errExtra || errWdata || errDense || errStall;
    assign pass = !bad;

    always @(posedge clk) begin
        if (errExtra) begin
            $display("BENCH_ERROR %s transfer %0d beyond the %0d expected, at clock %0d", label, k, total, cyc);
        end
        if (errScript && !bad) begin
            $display("BENCH_ERROR %s burst %0d beat %0d is %s %h trans %0d burst %0d size %0d prot %0d lock %0d, expected %s %h trans %0d burst %0d lock %0d",
                     label, sb, si, benchStr(hwrite, "w", "r"), haddr, htrans, hburst, hsize, hprot, hmastlock,
                     benchStr(!sb[0], "w", "r"), AW'(expAddr), ahbTransOf(sb, si), ahbBurstOf(sb), ahbLockedOf(sb));
        end
        if (errWdata && !bad) begin
            $display("BENCH_ERROR %s burst %0d beat %0d wrote %h, expected %h", label, dpB, dpI, hwdata, expWdata);
        end
        if (errDense && !bad) begin
            $display("BENCH_ERROR %s burst %0d beat %0d taken at clock %0d, expected clock %0d", label, sb, si, cyc, dueAt);
        end
        if (errStall && !bad) begin
            $display("BENCH_ERROR %s no transfer met a clock the stall pattern refuses", label);
        end
        if (take) begin
            $display("XFER %s %0d %s %h", label, cyc, benchStr(hwrite, "w", "r"), haddr);
        end
        if (complete && k == total) begin
            $display("RATE %s transfers %0d last %0d", label, total, cyc);
        end
    end
`else
    assign lowerNow = 1'b0;
    assign rdataFlip = 1'b0;
    assign pass = 1'b1;
`endif

endmodule: ahbRcvLane

// A bridge: a subordinate port in and a manager port out. While it has no
// transfer of its own in progress, or its input completes at the coming edge,
// the input's address phase passes straight to the output, so both take a
// transfer at the same edge. Otherwise the output shows a pending SEQ as BUSY
// and a pending NONSEQ as IDLE. The output's response is registered, so the
// input completes a clock after the output, and an ERROR on the input takes
// its two cycles after the output's. HREADYOUT, HRDATA and HRESP on the input
// come from flops. The relay stall pattern withholds the registered response.
// HWDATA passes straight through, as the output's data phase lies inside the
// input's.
//
// In reset the output drives IDLE with HSEL low, so a manager's transfer in
// reset reaches only the relay's input check.
//
// Checks: the input's protocol (ahbSubCheck), that the output takes exactly
// the transfers the input takes, that an ERROR on the output takes two
// cycles, and that HREADYOUT, HRDATA and HRESP on the output do not change
// between the falling edge and the rising edge. Under a relay pattern a
// transfer must meet a clock the pattern refuses at least once (G13). A
// failed check fails the receivers' done reports through
// benchRelay_package::failed.
//
// Faults on a FAULTS lane: +bad_relay_reset_vld raises a NONSEQ on the output
// in reset. From output transfer n/2 on, once each: +bad_relay_hsize drives
// the output's HSIZE one step wider, +bad_relay_align sets its HADDR bit 0,
// +bad_relay_1k shows the NONSEQ that starts the split INCR's second half,
// at 1 KB, as SEQ, and +bad_relay_busy shows a pending SINGLE as BUSY.
module ahbRelayLane
    import bfmBenchTypes_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter int unsigned AW = 12,
    parameter int unsigned DW = 32,
    parameter bit FAULTS = 1'b0
) (
    input logic inSel,
    input logic [AW-1:0] inAddr,
    input logic [1:0] inTrans,
    input logic inWrite,
    input logic [2:0] inSize,
    input logic [2:0] inBurst,
    input logic [3:0] inProt,
    input logic inLock,
    input logic [DW-1:0] inWdata,
    input logic inReady,
    output logic inReadyOut,
    output logic [DW-1:0] inRdata,
    output logic inResp,
    output logic outSel,
    output logic [AW-1:0] outAddr,
    output logic [1:0] outTrans,
    output logic outWrite,
    output logic [2:0] outSize,
    output logic [2:0] outBurst,
    output logic [3:0] outProt,
    output logic outLock,
    output logic [DW-1:0] outWdata,
    output logic outReady,
    input logic outReadyOut,
    input logic [DW-1:0] outRdata,
    input logic outResp,
    input benchCountT cyc,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

`ifndef SYNTHESIS
    benchCfgT cfg;
    bit badRelayResetVld, badRelayHsize, badRelayAlign, badRelay1k, badRelayBusy, checkStall;
    benchCountT total;
    string label;
    initial begin
        cfg = benchConfig(BENCH);
        badRelayResetVld = cfg.selected && FAULTS && $test$plusargs("bad_relay_reset_vld");
        badRelayHsize = cfg.selected && FAULTS && $test$plusargs("bad_relay_hsize");
        badRelayAlign = cfg.selected && FAULTS && $test$plusargs("bad_relay_align");
        badRelay1k = cfg.selected && FAULTS && $test$plusargs("bad_relay_1k");
        badRelayBusy = cfg.selected && FAULTS && $test$plusargs("bad_relay_busy");
        checkStall = cfg.relayStall != BENCH_MODE_NONE;
        total = ahbTotalOf(cfg.n);
        label = $sformatf("%m");
    end
`else
    localparam benchCfgT cfg = BENCH_CFG_SYNTH;
    localparam bit badRelayResetVld = 1'b0;
`endif

    `DFF_INST(logic, inDp)
    `DFF_INST(logic, inDpWrite)
    `DFF_INST(logic, outDp)
    `DFF_INST(logic, respReady)
    `DFF_INST(logic, respErr)
    `DFF_INST(logic [DW-1:0], respData)
    `DFF_INST(logic, errFirstDone)

    logic allowedNow, free, inTake, outTake, outDone, passing;
    // Set by the output faults in the checker region; faultNow when one acts.
    logic armSize, armAlign, arm1k, armBusy, faultNow;

    always_comb begin
        allowedNow = benchReady(cfg.relayStall, cfg.seed, STREAM, cyc);
        inReadyOut = !inDp || (respReady && (respErr ? errFirstDone : allowedNow));
        inResp     = inDp && respReady && respErr && (errFirstDone || allowedNow);
        inRdata    = (inDp && respReady && !inDpWrite && !respErr) ? respData : '0;
        free       = !inDp || inReadyOut;
        outSel     = rst_n && inSel && (free || inTrans[0]);
        outTrans   = !rst_n ? AH_IDLE : (free ? inTrans : (inTrans[0] ? AH_BUSY : AH_IDLE));
        outAddr    = inAddr;
        outWrite   = inWrite;
        outSize    = inSize;
        outBurst   = inBurst;
        outProt    = inProt;
        outLock    = inLock;
        passing    = rst_n && inSel && free && inTrans[1];
        faultNow   = 1'b0;
        if (armSize && passing) begin
            outSize  = inSize + 3'd1;
            faultNow = 1'b1;
        end
        if (armAlign && passing) begin
            outAddr[0] = 1'b1;
            faultNow   = 1'b1;
        end
        if (arm1k && passing && inTrans == AH_NONSEQ && inBurst == AH_INCR && inAddr[9:0] == '0) begin
            outTrans = AH_SEQ;
            faultNow = 1'b1;
        end
        if (armBusy && rst_n && inSel && !free && inTrans == AH_NONSEQ && inBurst == AH_SINGLE) begin
            outSel   = 1'b1;
            outTrans = AH_BUSY;
            faultNow = 1'b1;
        end
        if (!rst_n && badRelayResetVld) begin
            outSel   = 1'b1;
            outTrans = AH_NONSEQ;
        end
        outWdata   = inWdata;
        outReady   = outReadyOut;
    end

    // Apart from the block above: inReady returns inReadyOut through the
    // manager.
    assign inTake  = rst_n && inReady && inSel && inTrans[1];
    assign outTake = rst_n && outReadyOut && outSel && outTrans[1];
    assign outDone = rst_n && outDp && outReadyOut;

    always_comb begin
        n_inDp         = inDp;
        n_inDpWrite    = inDpWrite;
        n_outDp        = outDp;
        n_respReady    = respReady;
        n_respErr      = respErr;
        n_respData     = respData;
        n_errFirstDone = errFirstDone;
        if (!rst_n) begin
            n_inDp      = 1'b0;
            n_outDp     = 1'b0;
            n_respReady = 1'b0;
        end else begin
            if (outDone) begin
                n_outDp     = 1'b0;
                n_respReady = 1'b1;
                n_respErr   = outResp;
                n_respData  = outRdata;
            end
            if (inDp && respReady && respErr && !errFirstDone && allowedNow) begin
                n_errFirstDone = 1'b1;
            end
            if (inDp && inReadyOut) begin
                n_inDp         = 1'b0;
                n_respReady    = 1'b0;
                n_errFirstDone = 1'b0;
            end
            if (inTake) begin
                n_inDp      = 1'b1;
                n_inDpWrite = inWrite;
            end
            if (outTake) begin
                n_outDp = 1'b1;
            end
        end
    end

    ahbSubCheck #(.AW(AW), .DW(DW), .SUB(1'b0)) uIn (.hsel(inSel), .haddr(inAddr), .htrans(inTrans), .hsize(inSize),
                                                      .hburst(inBurst), .hready(inReady), .clk, .rst_n);

`ifndef SYNTHESIS
    // The output faults arm from output transfer n/2 and act once, until the
    // output takes the transfer they change.
    benchCountT outIdx = '0;
    logic faultDone = 1'b0;
    always_comb begin
        armSize  = badRelayHsize && !faultDone && outIdx >= cfg.faultAt;
        armAlign = badRelayAlign && !faultDone && outIdx >= cfg.faultAt;
        arm1k    = badRelay1k && !faultDone && outIdx >= cfg.faultAt;
        armBusy  = badRelayBusy && !faultDone && outIdx >= cfg.faultAt;
    end
    always @(posedge clk) begin
        if (outTake) begin
            outIdx <= outIdx + 32'd1;
        end
        if (faultNow && rst_n && outReadyOut) begin
            faultDone <= 1'b1;
        end
    end

    logic readyAtFall, respAtFall;
    logic [DW-1:0] rdataAtFall;
    logic fellLive = 1'b0;
    logic outErrFirst = 1'b0;

    always @(negedge clk) begin
        readyAtFall <= outReadyOut;
        rdataAtFall <= outRdata;
        respAtFall  <= outResp;
        fellLive    <= rst_n && outDp;
    end
    always @(posedge clk) begin
        outErrFirst <= rst_n && outDp && !outReadyOut && outResp;
    end

    `DFF_INST(logic, stallSeen)
    `DFF_INST(benchCountT, inDone)
    logic inComplete, errTake, err1, errR1, errR6, errStall;
    always_comb begin
        inComplete = rst_n && inDp && inReadyOut;
        errTake  = inTake != outTake;
        err1     = outDone && outResp && !outErrFirst;
        errR1    = fellLive && outReadyOut != readyAtFall;
        errR6    = fellLive && outReadyOut && (outRdata != rdataAtFall || outResp != respAtFall);
        errStall = checkStall && inComplete && inDone + 32'd1 == total && !stallSeen;
    end

    `DFF_INST(logic, bad)
    assign n_stallSeen = stallSeen || (rst_n && inDp && respReady && !allowedNow);
    assign n_inDone = inDone + (inComplete ? 32'd1 : 32'd0);
    assign n_bad = bad || errTake || err1 || errR1 || errR6 || errStall;

    always @(posedge clk) begin
        if (n_bad) begin
            benchRelay_package::failed = 1'b1;
        end
        if (errTake && !bad) begin
            $display("BENCH_ERROR %s the output took %0d transfers where the input took %0d, at clock %0d", label,
                     outTake, inTake, cyc);
        end
        if (err1 && !bad) begin
            $display("BENCH_ERROR %s out: single-cycle ERROR at clock %0d", label, cyc);
        end
        if (errR1 && !bad) begin
            $display("BENCH_ERROR %s out: R1: HREADYOUT changed between the falling edge and clock %0d", label, cyc);
        end
        if (errR6 && !bad) begin
            $display("BENCH_ERROR %s out: R6: HRDATA or HRESP changed between the falling edge and clock %0d", label, cyc);
        end
        if (errStall && !bad) begin
            $display("BENCH_ERROR %s no transfer met a clock the relay pattern refuses", label);
        end
    end
`else
    assign armSize = 1'b0;
    assign armAlign = 1'b0;
    assign arm1k = 1'b0;
    assign armBusy = 1'b0;
`endif

endmodule: ahbRelayLane
