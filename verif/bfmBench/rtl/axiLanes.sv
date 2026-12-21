// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// One lane of the axi_read and axi_write benches' RTL sender, relay and
// completer. A lane takes the AXI channel signals as plain vectors. Burst k of
// a lane follows axiBurstOf(k): a fixed cycle of 12 shapes covering INCR of 1,
// 2, 16 and 256 beats, FIXED of 1, 4 and 16, WRAP of 2, 4, 8 and 16, and a
// narrow INCR of 4 that starts one byte past alignment (AR1, AR10, AW1). With
// +axi_single every burst is one INCR beat instead (G2). A lane with
// FIXED_BEATS set, for a fixed_size multicycle channel, sends INCR bursts of
// that many beats instead of either. IDs alternate 0 and 1. The two top
// address bits give the response: 2 SLVERR on every seventh
// burst from burst 3, 3 DECERR on every seventh from burst 5, otherwise OKAY.
// Beat j of burst k carries payload (k << 9) | j; a write beat's strobes are
// random within the burst's size. Lane B binds USER: AxUSER is k, RUSER and
// WUSER are k + j, BUSER is k. Each lane prints "XFER <port>.<channel>
// <clock> <burst> <beat>" per beat and "BENCH_ERROR ..." for the first failed
// check. The clock is the block's count of edges since reset release.
//
// The design logic uses the rtl-core flop macros. Every output of an AXI port
// comes from a flop or from flops only (IHI 0022 section A3.2). The checks are
// simulation-only and sit in an `ifndef SYNTHESIS region per module, where the
// falling-edge samplers and the faults that act on them are raw processes.
//
// Patterns: +gap delays each AR or AW of an RTL sender; +stall drives the
// completer's ARREADY or AWREADY; +r_stall the sender's RREADY; +w_stall the
// completer's WREADY; +b_stall the sender's BREADY; +relay_stall the relay's
// input readies. Each draws on its own stream, so the patterns are apart
// (AR5, AW5).
//
// Exact-rate checks run while no pattern is set: the receiving end of a
// channel, once its first beat has come, takes a beat on every clock until
// its last, on R and on W (with +w_order=with), and with +axi_single also on
// AR, AW and B, where each burst is one beat.
//
// Under +delayed the R1 checks let a ready the peer drives rise in the low
// phase, but not fall there (+delayed in bfmBenchShared.svh).

typedef struct packed {
    logic [1:0] id;
    logic [7:0] len;
    logic [2:0] size;
    logic [1:0] burst;
    logic [63:0] addr;
    logic [1:0] resp;
} axiBenchBurstT;

localparam int unsigned AXI_BENCH_MAX_OUT = 16;

function automatic axiBenchBurstT axiBurstOf(input bfmBenchTypes_package::benchCountT k, input int unsigned aw,
                                             input int unsigned dw, input bit single, input int unsigned fixed = 0);
    axiBenchBurstT b;
    logic [2:0] full;
    logic [31:0] beats, tbl, r7;
    full = 3'($clog2(dw / 8));
    tbl = k % 32'd12;
    r7 = k % 32'd7;
    b.id = 2'(k % 32'd2);
    b.size = full;
    b.burst = 2'd1;
    b.addr = {20'd0, k, 12'd0};
    beats = 32'd1;
    if (fixed != 0) begin
        beats = fixed;
    end else if (!single) begin
        case (tbl)
            32'd1:   beats = 32'd2;
            32'd2:   beats = 32'd16;
            32'd3:   begin beats = 32'd1;  b.burst = 2'd0; end
            32'd4:   begin beats = 32'd4;  b.burst = 2'd0; end
            32'd5:   begin beats = 32'd16; b.burst = 2'd0; end
            32'd6:   begin beats = 32'd2;  b.burst = 2'd2; end
            32'd7:   begin beats = 32'd4;  b.burst = 2'd2; end
            32'd8:   begin beats = 32'd8;  b.burst = 2'd2; end
            32'd9:   begin beats = 32'd16; b.burst = 2'd2; end
            32'd10:  begin beats = 32'd4;  b.size = full - 3'd1; end
            32'd11:  beats = 32'd256;
            default: beats = 32'd1;
        endcase
    end
    b.len = 8'(beats - 32'd1);
    if (b.burst == 2'd2) begin
        b.addr = b.addr + (64'd1 << full);
    end else if (fixed == 0 && !single && tbl == 32'd10) begin
        b.addr = b.addr + 64'd1;
    end
    b.resp = r7 == 32'd3 ? 2'd2 : r7 == 32'd5 ? 2'd3 : 2'd0;
    b.addr[aw - 1 -: 2] = b.resp;
    return b;
endfunction

// The payload index of beat j of burst k.
function automatic logic [63:0] axiBeatIdx(input bfmBenchTypes_package::benchCountT k, input logic [8:0] j);
    return (64'(k) << 9) | 64'(j);
endfunction

// Beats of the lane's first n bursts.
function automatic bfmBenchTypes_package::benchCountT axiBeatsOf(input bfmBenchTypes_package::benchCountT n,
                                                                input bit single, input int unsigned fixed = 0);
    bfmBenchTypes_package::benchCountT total;
    axiBenchBurstT b;
    total = '0;
    for (bfmBenchTypes_package::benchCountT k = '0; k < n; k++) begin
        b = axiBurstOf(k, 64, 128, single, fixed);
        total = total + 32'(b.len) + 32'd1;
    end
    return total;
endfunction

// A two-entry stage: in_ready follows the fill level and the gate, out_valid
// is set when the stage holds a beat. One beat per clock, no combinational
// path between its ports.
module axiStage #(
    parameter int unsigned W = 1
) (
    input logic inValid,
    output logic inReady,
    input logic [W-1:0] inData,
    output logic outValid,
    input logic outReady,
    output logic [W-1:0] outData,
    input logic gate,
    input clk, rst_n
);
    `DFFNR_INST(logic [1:0][W-1:0], entries)
    `DFF_INST(logic, wrPtr)
    `DFF_INST(logic, rdPtr)
    `DFF_INST(logic [1:0], count)

    logic push, pop;

    always_comb begin
        inReady  = count != 2'd2 && gate;
        outValid = count != '0;
        outData  = entries[rdPtr];
        push = rst_n && inValid && inReady;
        pop  = rst_n && outValid && outReady;
        n_entries = entries;
        n_wrPtr = wrPtr;
        n_rdPtr = rdPtr;
        if (push) begin
            n_entries[wrPtr] = inData;
            n_wrPtr = !wrPtr;
        end
        if (pop) begin
            n_rdPtr = !rdPtr;
        end
        n_count = count + 2'(push) - 2'(pop);
    end
endmodule: axiStage

// Issues the lane's n read bursts and checks every R beat. AR k waits
// benchGap(k) idle clocks; at most AXI_BENCH_MAX_OUT bursts are outstanding.
// Each R beat must belong to the oldest outstanding burst of its RID and carry
// that burst's data, RRESP, RLAST on its last beat only, and RUSER (AR1 to
// AR4, AR7). R3 and R8 on the R pins; R1 on ARREADY and the R pins.
//
// Faults, on a RESET_FAULT lane: +bad_reset_vld raises ARVALID in reset, with
// this lane's own R8 check off. On a FAULTS lane: +bad_extra sends n+1 bursts;
// +bad_lower drops RREADY after the sample point of the first beat of burst
// n/2, from the falling edge to the next falling edge (R4 control). From AR
// n/2 on, once: +bad_r1 lowers ARVALID from the falling edge of a clock it
// rose in to the next falling edge (R1 control); +bad_drop=ar lowers it for
// one clock after it waited a clock (R3 control); +bad_addr flips ARADDR bit
// 12 of AR n/2; +bad_idle=ar adds an idle clock before AR n/2.
module axiRdSndLane
    import bfmBenchTypes_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter int unsigned AW = 32,
    parameter int unsigned DW = 32,
    parameter int unsigned IW = 4,
    parameter int unsigned AUW = 1,
    parameter int unsigned DUW = 1,
    parameter bit HAS_USER = 1'b0,
    parameter bit FAULTS = 1'b0,
    parameter bit RESET_FAULT = 1'b0,
    parameter int unsigned FIXED_BEATS = 0
) (
    output logic arvalid,
    input logic arready,
    output logic [IW-1:0] arid,
    output logic [AW-1:0] araddr,
    output logic [7:0] arlen,
    output logic [2:0] arsize,
    output logic [1:0] arburst,
    output logic [AUW-1:0] aruser,
    input logic rvalid,
    output logic rready,
    input logic [IW-1:0] rid,
    input logic [DW-1:0] rdata,
    input logic [1:0] rresp,
    input logic rlast,
    input logic [DUW-1:0] ruser,
    input benchCountT cyc,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

`ifndef SYNTHESIS
    benchCfgT cfg;
    int unsigned rStall;
    bit single, clockExact, badResetVld, badExtra, badLower, badR1, badDrop, badAddr, badIdle;
    benchCountT nSend, totalBeats;
    string label, s;

    initial begin
        cfg = benchConfig(BENCH);
        s = "";
        void'($value$plusargs("r_stall=%s", s));
        rStall = benchModeOf(s);
        single = $test$plusargs("axi_single");
        clockExact = cfg.rateOn && cfg.gap == BENCH_MODE_NONE && cfg.stall == BENCH_MODE_NONE
                     && cfg.relayStall == BENCH_MODE_NONE && rStall == BENCH_MODE_NONE;
        badResetVld = cfg.selected && RESET_FAULT && $test$plusargs("bad_reset_vld");
        badExtra    = cfg.selected && FAULTS && $test$plusargs("bad_extra");
        badLower    = cfg.selected && FAULTS && $test$plusargs("bad_lower");
        badR1       = cfg.selected && FAULTS && $test$plusargs("bad_r1");
        badAddr     = cfg.selected && FAULTS && $test$plusargs("bad_addr");
        s = "";
        void'($value$plusargs("bad_drop=%s", s));
        badDrop     = cfg.selected && FAULTS && s == "ar";
        s = "";
        void'($value$plusargs("bad_idle=%s", s));
        badIdle     = cfg.selected && FAULTS && s == "ar";
        nSend = cfg.n + (badExtra ? 32'd1 : 32'd0);
        totalBeats = axiBeatsOf(nSend, single, FIXED_BEATS);
        label = $sformatf("%m");
    end
`else
    localparam benchCfgT cfg = BENCH_CFG_SYNTH;
    localparam int unsigned rStall = BENCH_MODE_NONE;
    localparam bit single = 1'b0;
    localparam bit clockExact = 1'b1;
    localparam bit badResetVld = 1'b0, badExtra = 1'b0, badLower = 1'b0, badAddr = 1'b0, badIdle = 1'b0;
    localparam benchCountT nSend = BENCH_CFG_SYNTH.n;
    localparam benchCountT totalBeats = axiBeatsOf(BENCH_CFG_SYNTH.n, 1'b0, FIXED_BEATS);
`endif

    `DFF_INST(logic, started)
    `DFF_INST(benchCountT, arIdx)
    `DFF_INST(benchCountT, gapLeft)
    `DFF_INST(benchCountT, rDone)
    `DFF_INST(benchCountT, rBeats)
    `DFF_INST(logic [1:0][31:0], nextK)
    `DFF_INST(logic [1:0][8:0], beat)

    axiBenchBurstT arB, rB;
    logic arXfer, rXfer, idOk;
    benchCountT rK;
    // Set by the +bad_lower, +bad_r1 and +bad_drop faults in the checker region.
    logic lowerNow, arOff;

    always_comb begin
        arB = axiBurstOf(arIdx, AW, DW, single, FIXED_BEATS);
        arvalid = (started && gapLeft == '0 && arIdx < nSend && arIdx - rDone < benchCountT'(AXI_BENCH_MAX_OUT) && !arOff)
                  || (badResetVld && !rst_n);
        arid    = IW'(arB.id);
        araddr  = AW'(arB.addr);
        if (badAddr && arIdx == cfg.faultAt) begin
            araddr[12] = !araddr[12];
        end
        arlen   = arB.len;
        arsize  = arB.size;
        arburst = arB.burst;
        aruser  = HAS_USER ? AUW'(arIdx) : '0;
        rready  = benchReady(rStall, cfg.seed, STREAM + 16, cyc) && !lowerNow;
        idOk    = rid < IW'(2);
        rK      = idOk ? nextK[rid[0]] : '0;
        rB      = axiBurstOf(rK, AW, DW, single, FIXED_BEATS);
        finished = !cfg.selected || (started && rDone == nSend);
    end

    assign arXfer = rst_n && arvalid && arready;
    assign rXfer  = rst_n && rvalid && rready;

    always_comb begin
        n_started = cfg.selected;
        n_arIdx   = arXfer ? arIdx + 32'd1 : arIdx;
        n_gapLeft = gapLeft;
        n_rDone   = rDone;
        n_rBeats  = rXfer ? rBeats + 32'd1 : rBeats;
        n_nextK   = nextK;
        n_beat    = beat;
        if (!started) begin
            n_gapLeft = benchGap(cfg.gap, cfg.seed, STREAM, '0, cfg.n);
            n_nextK = {32'd1, 32'd0};
            n_beat = '0;
        end else if (arXfer) begin
            n_gapLeft = benchGap(cfg.gap, cfg.seed, STREAM, arIdx + 32'd1, cfg.n)
                        + ((badIdle && arIdx + 32'd1 == cfg.faultAt) ? 32'd1 : 32'd0);
        end else if (gapLeft != '0 && !arvalid) begin
            n_gapLeft = gapLeft - 32'd1;
        end
        if (rXfer && idOk) begin
            if (rlast) begin
                n_nextK[rid[0]] = rK + 32'd2;
                n_beat[rid[0]] = '0;
                n_rDone = rDone + 32'd1;
            end else begin
                n_beat[rid[0]] = beat[rid[0]] + 9'd1;
            end
        end
    end

`ifndef SYNTHESIS
    assert property (@(posedge clk) disable iff (badResetVld) (!rst_n && $past(!rst_n)) |-> !arvalid)
        else benchAssertFail($sformatf("%s R8: ARVALID high in reset", label));
    assert property (@(posedge clk) disable iff (!rst_n)
                     (rvalid && !rready) |=> (rvalid && $stable(rid) && $stable(rdata) && $stable(rresp) && $stable(rlast)
                                              && $stable(ruser)))
        else benchAssertFail($sformatf("%s R3: R beat dropped or changed before RREADY", label));
    assert property (@(posedge clk) (!rst_n && $past(!rst_n)) |-> !rvalid)
        else benchAssertFail($sformatf("%s R8: RVALID high in reset", label));

    logic readyAtFall, rvalidAtFall;
    logic [DW-1:0] rdataAtFall;
    logic fellLive = 1'b0;
    logic lowered = 1'b0;
    initial lowerNow = 1'b0;
    logic arWaited = 1'b0;
    logic r1Low = 1'b0, r1Done = 1'b0, dropNow = 1'b0, dropDone = 1'b0;
    assign arOff = r1Low || dropNow;

    always @(negedge clk) begin
        readyAtFall  <= arready;
        rvalidAtFall <= rvalid;
        rdataAtFall  <= rdata;
        fellLive     <= rst_n;
        if (lowerNow) begin
            lowerNow <= 1'b0;
        end else if (badLower && !lowered && rst_n && rK == cfg.faultAt && beat[0] == '0 && beat[1] == '0
                     && rvalid && rready) begin
            lowerNow <= 1'b1;
            lowered  <= 1'b1;
        end
        if (r1Low) begin
            r1Low <= 1'b0;
        end else if (badR1 && !r1Done && rst_n && arIdx >= cfg.faultAt && arvalid && !arWaited) begin
            r1Low  <= 1'b1;
            r1Done <= 1'b1;
        end
    end

    always @(posedge clk) begin
        arWaited <= rst_n && arvalid && !arready;
        if (dropNow) begin
            dropNow <= 1'b0;
        end else if (badDrop && !dropDone && rst_n && arIdx >= cfg.faultAt && arvalid && !arready) begin
            dropNow  <= 1'b1;
            dropDone <= 1'b1;
        end
    end

    `DFF_INST(logic, rSeen)
    logic [DW-1:0] expData;
    logic [8:0] j;
    logic errR1, errId, errUnissued, errData, errResp, errLast, errUser, errBubble;

    always_comb begin
        j = idOk ? beat[rid[0]] : '0;
        expData = DW'(benchPayload(cfg.seed, STREAM, 0, DW, axiBeatIdx(rK, j)));
        errR1   = fellLive && ((cfg.delayed ? (readyAtFall && !arready) : (arready != readyAtFall)) || rvalid != rvalidAtFall || (rvalid && rdata != rdataAtFall));
        errId   = rXfer && !idOk;
        errUnissued = rXfer && idOk && rK >= arIdx;
        errData = rXfer && idOk && rdata != expData;
        errResp = rXfer && idOk && rresp != rB.resp;
        errLast = rXfer && idOk && rlast != (j == {1'b0, rB.len});
        errUser = HAS_USER && rXfer && idOk && ruser != DUW'(rK + 32'(j));
        errBubble = clockExact && rSeen && rready && !rvalid && rBeats < totalBeats;
    end

    `DFF_INST(logic, bad)
    `DFF_INST(benchCountT, first)
    assign n_bad = bad || errR1 || errId || errUnissued || errData || errResp || errLast || errUser || errBubble;
    assign n_rSeen = rSeen || rXfer;
    assign n_first = (rXfer && rBeats == '0) ? cyc : first;
    assign pass = !bad;

    always @(posedge clk) begin
        if (errR1 && !bad) begin
            $display("BENCH_ERROR %s R1: ARREADY or an R pin changed between the falling edge and clock %0d", label, cyc);
        end
        if (errId && !bad) begin
            $display("BENCH_ERROR %s R beat with RID %0d, which no AR used", label, rid);
        end
        if (errUnissued && !bad) begin
            $display("BENCH_ERROR %s R beat of burst %0d at clock %0d, before its AR", label, rK, cyc);
        end
        if (errData && !bad) begin
            $display("BENCH_ERROR %s burst %0d beat %0d is %h, expected %h", label, rK, j, rdata, expData);
        end
        if (errResp && !bad) begin
            $display("BENCH_ERROR %s burst %0d beat %0d RRESP %0d, expected %0d", label, rK, j, rresp, rB.resp);
        end
        if (errLast && !bad) begin
            $display("BENCH_ERROR %s burst %0d beat %0d RLAST %0d, expected %0d", label, rK, j, rlast, !rlast);
        end
        if (errUser && !bad) begin
            $display("BENCH_ERROR %s burst %0d beat %0d RUSER %h, expected %h", label, rK, j, ruser, DUW'(rK + 32'(j)));
        end
        if (errBubble && !bad) begin
            $display("BENCH_ERROR %s no R beat at clock %0d, beat %0d due", label, cyc, rBeats);
        end
        if (arXfer) begin
            $display("XFER %s.ar %0d %0d", label, cyc, arIdx);
        end
        if (rXfer) begin
            $display("XFER %s.r %0d %0d %0d %h", label, cyc, rK, j, rdata);
            if (rBeats + 32'd1 == totalBeats) begin
                $display("RATE %s beats %0d first %0d last %0d", label, totalBeats, rBeats == '0 ? cyc : first, cyc);
            end
        end
    end
`else
    assign lowerNow = 1'b0;
    assign arOff = 1'b0;
    assign pass = 1'b1;
`endif

endmodule: axiRdSndLane

// Completes the lane's read bursts. ARREADY is a flop: room in its queue of
// four bursts and the +stall pattern. RVALID and the R fields come from
// flops; the R channel answers one burst after another, each beat on the
// clock after the last while RREADY allows. With +reorder it answers the
// newest queued burst whose ID has no older burst queued, so bursts of
// different IDs come back out of order and bursts of one ID never do (AR2).
// Checks: each AR against axiBurstOf, n of them and none after; R3 and R8 on
// the AR pins; R1 on the AR pins and RREADY. Under a stall pattern an AR must
// meet a clock the pattern refuses (G3). With +axi_single and no pattern, the
// first AR comes on clock +rcv_first and one on every clock after it to the
// n-th (G16).
//
// Faults on a FAULTS lane: +bad_lower drops ARREADY after the sample point of
// AR n/2, from the falling edge to the next falling edge (R4 control).
// +bad_corrupt flips RDATA bit 0 of burst n/2's first beat; +bad_last drops
// RLAST from burst n/2's last beat and raises it on its first; +bad_order
// answers the newest queued burst whatever its ID (G17). On the first beat of
// burst n/2 - 1, +bad_xid=<b> flips RID bit b; with +axi_single +gap=long and
// b = 0 that names burst n/2 before its AR. On burst n/2's first beat,
// +bad_resp flips RRESP bit 0.
// +bad_idle=r holds RVALID low for one clock before burst n/2's second beat.
// +bad_drop=r lowers RVALID for one clock after it waited a clock, from burst
// n/2 on, once (R3 control).
module axiRdRcvLane
    import bfmBenchTypes_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter int unsigned AW = 32,
    parameter int unsigned DW = 32,
    parameter int unsigned IW = 4,
    parameter int unsigned AUW = 1,
    parameter int unsigned DUW = 1,
    parameter bit HAS_USER = 1'b0,
    parameter bit FAULTS = 1'b0,
    parameter int unsigned FIXED_BEATS = 0
) (
    input logic arvalid,
    output logic arready,
    input logic [IW-1:0] arid,
    input logic [AW-1:0] araddr,
    input logic [7:0] arlen,
    input logic [2:0] arsize,
    input logic [1:0] arburst,
    input logic [AUW-1:0] aruser,
    output logic rvalid,
    input logic rready,
    output logic [IW-1:0] rid,
    output logic [DW-1:0] rdata,
    output logic [1:0] rresp,
    output logic rlast,
    output logic [DUW-1:0] ruser,
    input benchCountT cyc,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

`ifndef SYNTHESIS
    benchCfgT cfg;
    bit single, reorder, clockExact, checkStall, badLower, badCorrupt, badLast, badOrder, badResp, badIdle, badDrop;
    logic [IW-1:0] xidFlip;
    string label, s;
    int unsigned xidBit;

    initial begin
        cfg = benchConfig(BENCH);
        single = $test$plusargs("axi_single");
        reorder = $test$plusargs("reorder");
        clockExact = cfg.rateOn && single && cfg.gap == BENCH_MODE_NONE && cfg.stall == BENCH_MODE_NONE
                     && cfg.relayStall == BENCH_MODE_NONE;
        checkStall = cfg.stall != BENCH_MODE_NONE;
        badLower   = cfg.selected && FAULTS && $test$plusargs("bad_lower");
        badCorrupt = cfg.selected && FAULTS && $test$plusargs("bad_corrupt");
        badLast    = cfg.selected && FAULTS && $test$plusargs("bad_last");
        badOrder   = cfg.selected && FAULTS && $test$plusargs("bad_order");
        badResp    = cfg.selected && FAULTS && $test$plusargs("bad_resp");
        xidFlip = '0;
        if (cfg.selected && FAULTS && $value$plusargs("bad_xid=%d", xidBit)) begin
            xidFlip = IW'(1) << xidBit;
        end
        s = "";
        void'($value$plusargs("bad_idle=%s", s));
        badIdle    = cfg.selected && FAULTS && s == "r";
        s = "";
        void'($value$plusargs("bad_drop=%s", s));
        badDrop    = cfg.selected && FAULTS && s == "r";
        label = $sformatf("%m");
    end
`else
    localparam benchCfgT cfg = BENCH_CFG_SYNTH;
    localparam bit single = 1'b0;
    localparam bit reorder = 1'b0;
    localparam bit clockExact = 1'b1;
    localparam bit checkStall = 1'b0;
    localparam bit badLower = 1'b0, badCorrupt = 1'b0, badLast = 1'b0, badOrder = 1'b0, badResp = 1'b0;
    localparam logic [IW-1:0] xidFlip = '0;
`endif

    `DFF_INST(logic, started)
    `DFF_INST(benchCountT, arCnt)
    `DFF_INST(benchCountT, rDone)
    `DFF_INST(logic [3:0][31:0], q)
    `DFF_INST(logic [2:0], qCount)
    `DFF_INST(logic, arReadyQ)
    `DFF_INST(logic, rActive)
    `DFF_INST(benchCountT, rK)
    `DFF_INST(logic [8:0], rBeat)

    axiBenchBurstT rB;
    logic arXfer, rXfer, endBurst, pick;
    logic [1:0] sel;
    logic [2:0] count;
    logic [3:0][31:0] qq;
    // Set by the +bad_lower, +bad_idle and +bad_drop faults in the checker
    // region.
    logic lowerNow, rOff;

    // The queue entry the R channel answers next.
    function automatic logic [1:0] choose(input logic [3:0][31:0] e, input logic [2:0] c);
        logic [1:0] r;
        logic clash;
        r = '0;
        if (reorder || badOrder) begin
            for (int i = 0; i < 4; i++) begin
                if (3'(i) < c) begin
                    clash = 1'b0;
                    for (int m = 0; m < i; m++) begin
                        clash = clash || (e[m][0] == e[i][0]);
                    end
                    if (!clash || badOrder) begin
                        r = 2'(i);
                    end
                end
            end
        end
        return r;
    endfunction

    always_comb begin
        rB = axiBurstOf(rK, AW, DW, single, FIXED_BEATS);
        arready = arReadyQ && !lowerNow;
        rvalid  = rActive && !rOff;
        rid     = IW'(rB.id);
        rdata   = DW'(benchPayload(cfg.seed, STREAM, 0, DW, axiBeatIdx(rK, rBeat)));
        rresp   = rB.resp;
        if (rK == cfg.faultAt - 32'd1 && rBeat == '0) begin
            rid = rid ^ xidFlip;
        end
        if (rK == cfg.faultAt && rBeat == '0) begin
            rresp[0] = rresp[0] ^ badResp;
        end
        rlast   = rActive && rBeat == {1'b0, rB.len};
        ruser   = HAS_USER ? DUW'(rK + 32'(rBeat)) : '0;
        if (badCorrupt && rK == cfg.faultAt && rBeat == '0) begin
            rdata[0] = !rdata[0];
        end
        if (badLast && rK == cfg.faultAt && rB.len != '0 && (rBeat == '0 || rBeat == {1'b0, rB.len})) begin
            rlast = !rlast;
        end
        finished = !cfg.selected || rDone >= cfg.n;
    end

    assign arXfer = rst_n && arvalid && arready;
    assign rXfer  = rst_n && rvalid && rready;
    assign endBurst = rXfer && rBeat == {1'b0, rB.len};

    always_comb begin
        n_started = cfg.selected;
        n_arCnt   = arXfer ? arCnt + 32'd1 : arCnt;
        n_rDone   = endBurst ? rDone + 32'd1 : rDone;
        n_rActive = rActive;
        n_rK      = rK;
        n_rBeat   = rXfer ? rBeat + 9'd1 : rBeat;
        qq = q;
        count = qCount;
        sel = '0;
        if (endBurst) begin
            n_rActive = 1'b0;
        end
        pick = (!rActive || endBurst) && count != '0;
        if (pick) begin
            sel = choose(qq, count);
            n_rActive = 1'b1;
            n_rK = qq[sel];
            n_rBeat = '0;
            for (int i = 0; i < 3; i++) begin
                if (2'(i) >= sel) begin
                    qq[i] = qq[i + 1];
                end
            end
            count = count - 3'd1;
        end
        if (arXfer) begin
            qq[count[1:0]] = arCnt;
            count = count + 3'd1;
        end
        n_q = qq;
        n_qCount = count;
        n_arReadyQ = rst_n && count < 3'd4 && !(count == 3'd3 && !pick && arXfer)
                     && benchReady(cfg.stall, cfg.seed, STREAM, cyc + 32'd1);
    end

`ifndef SYNTHESIS
    assert property (@(posedge clk) disable iff (!rst_n)
                     (arvalid && !arready) |=> (arvalid && $stable(arid) && $stable(araddr) && $stable(arlen)
                                                && $stable(arsize) && $stable(arburst) && $stable(aruser)))
        else benchAssertFail($sformatf("%s R3: AR dropped or changed before ARREADY", label));
    assert property (@(posedge clk) (!rst_n && $past(!rst_n)) |-> !arvalid)
        else benchAssertFail($sformatf("%s R8: ARVALID high in reset", label));

    logic validAtFall, readyAtFall;
    logic [AW-1:0] addrAtFall;
    logic fellLive = 1'b0;
    logic lowered = 1'b0;
    initial lowerNow = 1'b0;
    logic idleNow = 1'b0, idleDone = 1'b0, dropNow = 1'b0, dropDone = 1'b0;
    assign rOff = idleNow || dropNow;

    always @(posedge clk) begin
        if (idleNow) begin
            idleNow <= 1'b0;
        end else if (badIdle && !idleDone && rst_n && n_rActive && n_rK == cfg.faultAt && n_rBeat == 9'd1) begin
            idleNow  <= 1'b1;
            idleDone <= 1'b1;
        end
        if (dropNow) begin
            dropNow <= 1'b0;
        end else if (badDrop && !dropDone && rst_n && rK >= cfg.faultAt && rvalid && !rready) begin
            dropNow  <= 1'b1;
            dropDone <= 1'b1;
        end
    end

    always @(negedge clk) begin
        validAtFall <= arvalid;
        addrAtFall  <= araddr;
        readyAtFall <= rready;
        fellLive    <= rst_n;
        if (lowerNow) begin
            lowerNow <= 1'b0;
        end else if (badLower && !lowered && rst_n && arCnt == cfg.faultAt && arvalid && arready) begin
            lowerNow <= 1'b1;
            lowered  <= 1'b1;
        end
    end

    `DFF_INST(logic, stallSeen)
    `DFF_INST(logic, arSeen)
    axiBenchBurstT expB;
    logic errR1, errExtra, errAr, errFirst, errBubble, errStall;

    always_comb begin
        expB = axiBurstOf(arCnt, AW, DW, single, FIXED_BEATS);
        errR1 = fellLive && (arvalid != validAtFall || (arvalid && araddr != addrAtFall) || (cfg.delayed ? (readyAtFall && !rready) : (rready != readyAtFall)));
        errExtra = arXfer && arCnt >= cfg.n;
        errAr = arXfer && arCnt < cfg.n
                && (arid != IW'(expB.id) || araddr != AW'(expB.addr) || arlen != expB.len || arsize != expB.size
                    || arburst != expB.burst || (HAS_USER && aruser != AUW'(arCnt)));
        errFirst = clockExact && arXfer && arCnt == '0 && cyc != cfg.rcvFirst;
        errBubble = clockExact && arSeen && arready && !arvalid && arCnt < cfg.n;
        errStall = checkStall && arXfer && arCnt + 32'd1 == cfg.n && !stallSeen;
    end

    `DFF_INST(logic, bad)
    `DFF_INST(benchCountT, first)
    assign n_bad = bad || errR1 || errExtra || errAr || errFirst || errBubble || errStall;
    assign n_stallSeen = stallSeen || (rst_n && arvalid && !arready);
    assign n_arSeen = arSeen || arXfer;
    assign n_first = (arXfer && arCnt == '0) ? cyc : first;
    assign pass = !bad;

    always @(posedge clk) begin
        if (errR1 && !bad) begin
            $display("BENCH_ERROR %s R1: an AR pin or RREADY changed between the falling edge and clock %0d", label, cyc);
        end
        if (errExtra && !bad) begin
            $display("BENCH_ERROR %s AR %0d beyond the %0d expected, at clock %0d", label, arCnt, cfg.n, cyc);
        end
        if (errAr && !bad) begin
            $display("BENCH_ERROR %s AR %0d is id %0d addr %h len %0d size %0d burst %0d, expected id %0d addr %h len %0d size %0d burst %0d",
                     label, arCnt, arid, araddr, arlen, arsize, arburst, expB.id, AW'(expB.addr), expB.len, expB.size, expB.burst);
        end
        if (errBubble && !bad) begin
            $display("BENCH_ERROR %s no AR at clock %0d, AR %0d due", label, cyc, arCnt);
        end
        if (errFirst && !bad) begin
            $display("BENCH_ERROR %s first AR at clock %0d, expected clock %0d", label, cyc, cfg.rcvFirst);
        end
        if (errStall && !bad) begin
            $display("BENCH_ERROR %s no AR met a clock the stall pattern refuses", label);
        end
        if (arXfer) begin
            $display("XFER %s.ar %0d %0d", label, cyc, arCnt);
            if (arCnt + 32'd1 == cfg.n) begin
                $display("RATE %s.ar transfers %0d first %0d last %0d", label, cfg.n, arCnt == '0 ? cyc : first, cyc);
            end
        end
        if (rXfer) begin
            $display("XFER %s.r %0d %0d %0d %h", label, cyc, rK, rBeat, rdata);
        end
    end
`else
    assign lowerNow = 1'b0;
    assign rOff = 1'b0;
    assign pass = 1'b1;
`endif

endmodule: axiRdRcvLane

// A register slice: a two-entry stage on AR and one on R. The +relay_stall
// pattern gates both stages' input readies. Checks R3 and R8 on the AR pins
// it takes and the R pins it takes, R1 on the pins its two peers drive, and
// that a transfer meets a clock the relay pattern refuses (G13).
//
// Faults on a FAULTS lane, from clock n/2 on, once each. <ch> is ar or r.
// +bad_relay_lower=<ch> lowers ARREADY to the sender or RREADY to the
// completer from the falling edge to the next falling edge (R1 control).
// +bad_relay_r1=<ch> lowers ARVALID to the completer or RVALID to the sender
// the same way, in a clock the beat did not wait in (R1 control).
// +bad_relay_drop=<ch> lowers that valid for one clock after the beat waited
// a clock (R3 control). +bad_relay_reset_vld=<ch> raises it in reset (R8
// control). A lowered ready or valid holds the stage, so no beat is lost.
// +bad_comb lowers ARREADY while interlock (lane A's ARVALID) is high, an
// interlock between ports (R13).
module axiRdRelayLane
    import bfmBenchTypes_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter int unsigned ARW = 1,
    parameter int unsigned RW = 1,
    parameter bit FAULTS = 1'b0
) (
    input logic inArvalid,
    output logic inArready,
    input logic [ARW-1:0] inAr,
    output logic inRvalid,
    input logic inRready,
    output logic [RW-1:0] inR,
    output logic outArvalid,
    input logic outArready,
    output logic [ARW-1:0] outAr,
    input logic outRvalid,
    output logic outRready,
    input logic [RW-1:0] outR,
    input logic interlock,
    input benchCountT cyc,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

`ifndef SYNTHESIS
    benchCfgT cfg;
    bit checkStall, badComb;
    string label, sLower, sR1, sDrop, sReset;

    initial begin
        cfg = benchConfig(BENCH);
        checkStall = cfg.relayStall != BENCH_MODE_NONE;
        sLower = "";
        sR1 = "";
        sDrop = "";
        sReset = "";
        if (cfg.selected && FAULTS) begin
            void'($value$plusargs("bad_relay_lower=%s", sLower));
            void'($value$plusargs("bad_relay_r1=%s", sR1));
            void'($value$plusargs("bad_relay_drop=%s", sDrop));
            void'($value$plusargs("bad_relay_reset_vld=%s", sReset));
        end
        badComb = cfg.selected && FAULTS && $test$plusargs("bad_comb");
        label = $sformatf("%m");
    end
`else
    localparam benchCfgT cfg = BENCH_CFG_SYNTH;
    localparam bit checkStall = 1'b0;
    localparam bit badComb = 1'b0;
`endif

    logic arGate, rGate;
    // always_comb, not assign: VCS rejects a member of cfg, which holds a string,
    // in a continuous assignment.
    always_comb arGate = benchReady(cfg.relayStall, cfg.seed, STREAM, cyc);
    always_comb rGate  = benchReady(cfg.relayStall, cfg.seed, STREAM + 16, cyc);

    // Set by the faults in the checker region.
    logic inArLow, outRLow, outArOff, inROff, outArReset, inRReset;
    logic arInReady, arOutValid, rInReady, rOutValid, inArBlock;

    assign inArBlock  = inArLow || (badComb && interlock);
    assign inArready  = arInReady && !inArBlock;
    assign outArvalid = (arOutValid && !outArOff) || outArReset;
    assign outRready  = rInReady && !outRLow;
    assign inRvalid   = (rOutValid && !inROff) || inRReset;

    axiStage #(.W(ARW)) uAr (.inValid(inArvalid && !inArBlock), .inReady(arInReady), .inData(inAr),
                             .outValid(arOutValid), .outReady(outArready && !outArOff), .outData(outAr),
                             .gate(arGate), .clk, .rst_n);
    axiStage #(.W(RW)) uR (.inValid(outRvalid && !outRLow), .inReady(rInReady), .inData(outR),
                           .outValid(rOutValid), .outReady(inRready && !inROff), .outData(inR),
                           .gate(rGate), .clk, .rst_n);

`ifndef SYNTHESIS
    assert property (@(posedge clk) disable iff (!rst_n) (inArvalid && !inArready) |=> (inArvalid && $stable(inAr)))
        else benchAssertFail($sformatf("%s R3: AR dropped or changed before ARREADY", label));
    assert property (@(posedge clk) disable iff (!rst_n) (outRvalid && !outRready) |=> (outRvalid && $stable(outR)))
        else benchAssertFail($sformatf("%s R3: R beat dropped or changed before RREADY", label));
    assert property (@(posedge clk) (!rst_n && $past(!rst_n)) |-> !(inArvalid || outRvalid))
        else benchAssertFail($sformatf("%s R8: ARVALID or RVALID high in reset", label));

    // The faults. A ready or valid lowered from a falling edge stays low to
    // the next falling edge; a dropped valid stays low for one clock.
    logic arWaited = 1'b0, rWaited = 1'b0;
    logic lowDone = 1'b0, r1Done = 1'b0, dropDone = 1'b0;
    logic outArR1 = 1'b0, inRR1 = 1'b0, outArDrop = 1'b0, inRDrop = 1'b0;
    initial begin
        inArLow = 1'b0;
        outRLow = 1'b0;
    end
    assign outArOff   = outArR1 || outArDrop;
    assign inROff     = inRR1 || inRDrop;
    assign outArReset = sReset == "ar" && !rst_n;
    assign inRReset   = sReset == "r" && !rst_n;

    always @(negedge clk) begin
        if (inArLow || outRLow) begin
            inArLow <= 1'b0;
            outRLow <= 1'b0;
        end else if (!lowDone && rst_n && cyc >= cfg.faultAt) begin
            if (sLower == "ar" && arInReady) begin
                inArLow <= 1'b1;
                lowDone <= 1'b1;
            end else if (sLower == "r" && rInReady) begin
                outRLow <= 1'b1;
                lowDone <= 1'b1;
            end
        end
        if (outArR1 || inRR1) begin
            outArR1 <= 1'b0;
            inRR1 <= 1'b0;
        end else if (!r1Done && rst_n && cyc >= cfg.faultAt) begin
            if (sR1 == "ar" && arOutValid && !arWaited) begin
                outArR1 <= 1'b1;
                r1Done <= 1'b1;
            end else if (sR1 == "r" && rOutValid && !rWaited) begin
                inRR1 <= 1'b1;
                r1Done <= 1'b1;
            end
        end
    end

    always @(posedge clk) begin
        arWaited <= rst_n && outArvalid && !outArready;
        rWaited  <= rst_n && inRvalid && !inRready;
        if (outArDrop || inRDrop) begin
            outArDrop <= 1'b0;
            inRDrop <= 1'b0;
        end else if (!dropDone && rst_n && cyc >= cfg.faultAt) begin
            if (sDrop == "ar" && outArvalid && !outArready) begin
                outArDrop <= 1'b1;
                dropDone <= 1'b1;
            end else if (sDrop == "r" && inRvalid && !inRready) begin
                inRDrop <= 1'b1;
                dropDone <= 1'b1;
            end
        end
    end

    // R1 on the pins the sender drives (in:) and the pins the completer
    // drives (out:). Under +delayed a ready may rise in the low phase.
    logic inArvAtFall, inRrAtFall, outArrAtFall, outRvAtFall;
    logic [ARW-1:0] inArAtFall;
    logic [RW-1:0] outRAtFall;
    logic fellLive = 1'b0;

    always @(negedge clk) begin
        inArvAtFall  <= inArvalid;
        inArAtFall   <= inAr;
        inRrAtFall   <= inRready;
        outArrAtFall <= outArready;
        outRvAtFall  <= outRvalid;
        outRAtFall   <= outR;
        fellLive     <= rst_n;
    end

    `DFF_INST(logic, stallSeen)
    `DFF_INST(benchCountT, arCnt)
    `DFF_INST(logic, bad)
    logic arXfer, errInR1, errOutR1, errStall;
    assign arXfer = rst_n && inArvalid && inArready;
    assign n_arCnt = arXfer ? arCnt + 32'd1 : arCnt;
    assign n_stallSeen = stallSeen || (rst_n && inArvalid && !arGate);
    // always_comb, not assign: VCS rejects a member of cfg, which holds a string,
    // in a continuous assignment.
    always_comb errInR1 = fellLive && (inArvalid != inArvAtFall || (inArvalid && inAr != inArAtFall)
                                       || (cfg.delayed ? (inRrAtFall && !inRready) : (inRready != inRrAtFall)));
    always_comb errOutR1 = fellLive && ((cfg.delayed ? (outArrAtFall && !outArready) : (outArready != outArrAtFall))
                                        || outRvalid != outRvAtFall || (outRvalid && outR != outRAtFall));
    always_comb errStall = checkStall && arXfer && arCnt + 32'd1 == cfg.n && !stallSeen;
    assign n_bad = bad || errInR1 || errOutR1 || errStall;

    always @(posedge clk) begin
        if (bad) begin
            benchRelay_package::failed = 1'b1;
        end
        if (errInR1 && !bad) begin
            $display("BENCH_ERROR %s in: R1: ARVALID, an AR pin or RREADY changed between the falling edge and clock %0d",
                     label, cyc);
        end
        if (errOutR1 && !bad) begin
            $display("BENCH_ERROR %s out: R1: ARREADY, RVALID or an R pin changed between the falling edge and clock %0d",
                     label, cyc);
        end
        if (errStall && !bad) begin
            $display("BENCH_ERROR %s no AR met a clock the relay pattern refuses", label);
        end
    end
`else
    assign inArLow = 1'b0;
    assign outRLow = 1'b0;
    assign outArOff = 1'b0;
    assign inROff = 1'b0;
    assign outArReset = 1'b0;
    assign inRReset = 1'b0;
`endif

endmodule: axiRdRelayLane

// Issues the lane's n write bursts and checks every B. AW k waits
// benchGap(k) idle clocks; at most AXI_BENCH_MAX_OUT bursts are outstanding.
// W beats follow +w_order: with (default), AW and W run apart; after, a
// burst's first W beat waits for its AW handshake; before, an AW waits until
// its burst's last W beat has transferred (AW2). WID equals AWID. Each B must
// belong to the oldest outstanding burst of its BID whose AW and last W have
// both transferred, and carry that burst's BRESP and BUSER (AW3, AW6, AW7).
// R3 and R8 on the B pins; R1 on AWREADY, WREADY and the B pins.
//
// Faults, on a RESET_FAULT lane: +bad_reset_vld raises AWVALID in reset, with
// this lane's own R8 check off. On a FAULTS lane: +bad_extra sends n+1
// bursts; +bad_corrupt flips WDATA bit 0 of burst n/2's first beat; +bad_lower
// drops BREADY after the sample point of burst n/2's B, from the falling edge
// to the next falling edge (R4 control). From burst n/2 on, once: +bad_r1
// lowers AWVALID from the falling edge of a clock it rose in to the next
// falling edge (R1 control); +bad_drop=<aw|w> lowers AWVALID or WVALID for one
// clock after it waited a clock (R3 control). +bad_addr flips AWADDR bit 12
// of AW n/2; +bad_idle=aw adds an idle clock before AW n/2.
module axiWrSndLane
    import bfmBenchTypes_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter int unsigned AW = 32,
    parameter int unsigned DW = 32,
    parameter int unsigned IW = 4,
    parameter int unsigned AUW = 1,
    parameter int unsigned WUW = 1,
    parameter int unsigned BUW = 1,
    parameter bit HAS_USER = 1'b0,
    parameter bit FAULTS = 1'b0,
    parameter bit RESET_FAULT = 1'b0,
    parameter int unsigned FIXED_BEATS = 0
) (
    output logic awvalid,
    input logic awready,
    output logic [IW-1:0] awid,
    output logic [AW-1:0] awaddr,
    output logic [7:0] awlen,
    output logic [2:0] awsize,
    output logic [1:0] awburst,
    output logic [AUW-1:0] awuser,
    output logic wvalid,
    input logic wready,
    output logic [IW-1:0] wid,
    output logic [DW-1:0] wdata,
    output logic [DW/8-1:0] wstrb,
    output logic wlast,
    output logic [WUW-1:0] wuser,
    input logic bvalid,
    output logic bready,
    input logic [IW-1:0] bid,
    input logic [1:0] bresp,
    input logic [BUW-1:0] buser,
    input benchCountT cyc,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

    localparam int unsigned SW = DW / 8;

`ifndef SYNTHESIS
    benchCfgT cfg;
    int unsigned bStall, wOrder;
    bit single, clockExact, badResetVld, badExtra, badCorrupt, badLower, badR1, badAddr, badIdle;
    benchCountT nSend;
    string label, s, sDrop;

    initial begin
        cfg = benchConfig(BENCH);
        s = "";
        void'($value$plusargs("b_stall=%s", s));
        bStall = benchModeOf(s);
        s = "";
        void'($value$plusargs("w_order=%s", s));
        wOrder = s == "after" ? 2 : s == "before" ? 1 : 0;
        single = $test$plusargs("axi_single");
        clockExact = cfg.rateOn && single && wOrder == 0 && cfg.gap == BENCH_MODE_NONE && cfg.stall == BENCH_MODE_NONE
                     && cfg.relayStall == BENCH_MODE_NONE && bStall == BENCH_MODE_NONE;
        badResetVld = cfg.selected && RESET_FAULT && $test$plusargs("bad_reset_vld");
        badExtra    = cfg.selected && FAULTS && $test$plusargs("bad_extra");
        badCorrupt  = cfg.selected && FAULTS && $test$plusargs("bad_corrupt");
        badLower    = cfg.selected && FAULTS && $test$plusargs("bad_lower");
        badR1       = cfg.selected && FAULTS && $test$plusargs("bad_r1");
        badAddr     = cfg.selected && FAULTS && $test$plusargs("bad_addr");
        s = "";
        void'($value$plusargs("bad_idle=%s", s));
        badIdle     = cfg.selected && FAULTS && s == "aw";
        sDrop = "";
        if (cfg.selected && FAULTS) begin
            void'($value$plusargs("bad_drop=%s", sDrop));
        end
        nSend = cfg.n + (badExtra ? 32'd1 : 32'd0);
        label = $sformatf("%m");
    end
`else
    localparam benchCfgT cfg = BENCH_CFG_SYNTH;
    localparam int unsigned bStall = BENCH_MODE_NONE;
    localparam int unsigned wOrder = 0;
    localparam bit single = 1'b0;
    localparam bit clockExact = 1'b1;
    localparam bit badResetVld = 1'b0, badExtra = 1'b0, badCorrupt = 1'b0, badLower = 1'b0, badAddr = 1'b0,
                   badIdle = 1'b0;
    localparam benchCountT nSend = BENCH_CFG_SYNTH.n;
`endif

    `DFF_INST(logic, started)
    `DFF_INST(benchCountT, awIdx)
    `DFF_INST(benchCountT, gapLeft)
    `DFF_INST(benchCountT, wIdx)
    `DFF_INST(logic [8:0], wBeat)
    `DFF_INST(benchCountT, bDone)
    `DFF_INST(logic [1:0][31:0], nextK)

    axiBenchBurstT awB, wB, bB;
    logic awXfer, wXfer, bXfer, idOk, awOrder, wOrderOk;
    benchCountT bK;
    logic [63:0] strbRand;
    // Set by the +bad_lower, +bad_r1 and +bad_drop faults in the checker region.
    logic lowerNow, awOff, wOff;

    always_comb begin
        awB = axiBurstOf(awIdx, AW, DW, single, FIXED_BEATS);
        wB  = axiBurstOf(wIdx, AW, DW, single, FIXED_BEATS);
        awOrder  = wOrder != 1 || wIdx > awIdx;
        wOrderOk = wOrder != 2 || awIdx > wIdx;
        awvalid = (started && gapLeft == '0 && awIdx < nSend && awIdx - bDone < benchCountT'(AXI_BENCH_MAX_OUT) && awOrder
                   && !awOff)
                  || (badResetVld && !rst_n);
        awid    = IW'(awB.id);
        awaddr  = AW'(awB.addr);
        if (badAddr && awIdx == cfg.faultAt) begin
            awaddr[12] = !awaddr[12];
        end
        awlen   = awB.len;
        awsize  = awB.size;
        awburst = awB.burst;
        awuser  = HAS_USER ? AUW'(awIdx) : '0;
        wvalid  = started && wIdx < nSend && wIdx - bDone < benchCountT'(AXI_BENCH_MAX_OUT) && wOrderOk && !wOff;
        wid     = IW'(wB.id);
        wdata   = DW'(benchPayload(cfg.seed, STREAM, 0, DW, axiBeatIdx(wIdx, wBeat)));
        if (badCorrupt && wIdx == cfg.faultAt && wBeat == '0) begin
            wdata[0] = !wdata[0];
        end
        strbRand = benchMix(cfg.seed ^ 64'h0000_0073_7472_6200 ^ (64'(STREAM) << 56) ^ (axiBeatIdx(wIdx, wBeat)));
        wstrb   = wB.size == 3'($clog2(SW)) ? SW'(strbRand) : SW'(strbRand) & SW'((1 << (1 << wB.size)) - 1);
        wlast   = wBeat == {1'b0, wB.len};
        wuser   = HAS_USER ? WUW'(wIdx + 32'(wBeat)) : '0;
        bready  = benchReady(bStall, cfg.seed, STREAM + 16, cyc) && !lowerNow;
        idOk    = bid < IW'(2);
        bK      = idOk ? nextK[bid[0]] : '0;
        bB      = axiBurstOf(bK, AW, DW, single, FIXED_BEATS);
        finished = !cfg.selected || (started && bDone == nSend);
    end

    assign awXfer = rst_n && awvalid && awready;
    assign wXfer  = rst_n && wvalid && wready;
    assign bXfer  = rst_n && bvalid && bready;

    always_comb begin
        n_started = cfg.selected;
        n_awIdx   = awXfer ? awIdx + 32'd1 : awIdx;
        n_gapLeft = gapLeft;
        n_wIdx    = wIdx;
        n_wBeat   = wBeat;
        n_bDone   = bXfer && idOk ? bDone + 32'd1 : bDone;
        n_nextK   = nextK;
        if (!started) begin
            n_gapLeft = benchGap(cfg.gap, cfg.seed, STREAM, '0, cfg.n);
            n_nextK = {32'd1, 32'd0};
        end else if (awXfer) begin
            n_gapLeft = benchGap(cfg.gap, cfg.seed, STREAM, awIdx + 32'd1, cfg.n)
                        + ((badIdle && awIdx + 32'd1 == cfg.faultAt) ? 32'd1 : 32'd0);
        end else if (gapLeft != '0 && !awvalid) begin
            n_gapLeft = gapLeft - 32'd1;
        end
        if (wXfer) begin
            if (wlast) begin
                n_wIdx = wIdx + 32'd1;
                n_wBeat = '0;
            end else begin
                n_wBeat = wBeat + 9'd1;
            end
        end
        if (bXfer && idOk) begin
            n_nextK[bid[0]] = bK + 32'd2;
        end
    end

`ifndef SYNTHESIS
    assert property (@(posedge clk) disable iff (badResetVld) (!rst_n && $past(!rst_n)) |-> !(awvalid || wvalid))
        else benchAssertFail($sformatf("%s R8: AWVALID or WVALID high in reset", label));
    assert property (@(posedge clk) disable iff (!rst_n)
                     (bvalid && !bready) |=> (bvalid && $stable(bid) && $stable(bresp) && $stable(buser)))
        else benchAssertFail($sformatf("%s R3: B dropped or changed before BREADY", label));
    assert property (@(posedge clk) (!rst_n && $past(!rst_n)) |-> !bvalid)
        else benchAssertFail($sformatf("%s R8: BVALID high in reset", label));

    logic awReadyAtFall, wReadyAtFall, bvalidAtFall;
    logic fellLive = 1'b0;
    logic lowered = 1'b0;
    initial lowerNow = 1'b0;
    logic awWaited = 1'b0;
    logic r1Low = 1'b0, r1Done = 1'b0, awDrop = 1'b0, wDrop = 1'b0, dropDone = 1'b0;
    assign awOff = r1Low || awDrop;
    assign wOff = wDrop;

    always @(negedge clk) begin
        awReadyAtFall <= awready;
        wReadyAtFall  <= wready;
        bvalidAtFall  <= bvalid;
        fellLive      <= rst_n;
        if (lowerNow) begin
            lowerNow <= 1'b0;
        end else if (badLower && !lowered && rst_n && bK == cfg.faultAt && bvalid && bready) begin
            lowerNow <= 1'b1;
            lowered  <= 1'b1;
        end
        if (r1Low) begin
            r1Low <= 1'b0;
        end else if (badR1 && !r1Done && rst_n && awIdx >= cfg.faultAt && awvalid && !awWaited) begin
            r1Low  <= 1'b1;
            r1Done <= 1'b1;
        end
    end

    always @(posedge clk) begin
        awWaited <= rst_n && awvalid && !awready;
        if (awDrop || wDrop) begin
            awDrop <= 1'b0;
            wDrop  <= 1'b0;
        end else if (!dropDone && rst_n) begin
            if (sDrop == "aw" && awIdx >= cfg.faultAt && awvalid && !awready) begin
                awDrop   <= 1'b1;
                dropDone <= 1'b1;
            end else if (sDrop == "w" && wIdx >= cfg.faultAt && wvalid && !wready) begin
                wDrop    <= 1'b1;
                dropDone <= 1'b1;
            end
        end
    end

    `DFF_INST(logic, bSeen)
    logic errR1, errId, errEarly, errResp, errUser, errBubble;

    always_comb begin
        errR1 = fellLive && ((cfg.delayed ? (awReadyAtFall && !awready) : (awready != awReadyAtFall)) || (cfg.delayed ? (wReadyAtFall && !wready) : (wready != wReadyAtFall)) || bvalid != bvalidAtFall);
        errId = bXfer && !idOk;
        errEarly = bXfer && idOk && (bK >= awIdx || bK >= wIdx);
        errResp = bXfer && idOk && bresp != bB.resp;
        errUser = HAS_USER && bXfer && idOk && buser != BUW'(bK);
        errBubble = clockExact && bSeen && bready && !bvalid && bDone < nSend;
    end

    `DFF_INST(logic, bad)
    `DFF_INST(benchCountT, first)
    assign n_bad = bad || errR1 || errId || errEarly || errResp || errUser || errBubble;
    assign n_bSeen = bSeen || bXfer;
    assign n_first = (bXfer && bDone == '0) ? cyc : first;
    assign pass = !bad;

    always @(posedge clk) begin
        if (errR1 && !bad) begin
            $display("BENCH_ERROR %s R1: AWREADY, WREADY or BVALID changed between the falling edge and clock %0d", label, cyc);
        end
        if (errId && !bad) begin
            $display("BENCH_ERROR %s B with BID %0d, which no AW used", label, bid);
        end
        if (errEarly && !bad) begin
            $display("BENCH_ERROR %s B of burst %0d at clock %0d, before its AW or its last W", label, bK, cyc);
        end
        if (errResp && !bad) begin
            $display("BENCH_ERROR %s burst %0d BRESP %0d, expected %0d", label, bK, bresp, bB.resp);
        end
        if (errUser && !bad) begin
            $display("BENCH_ERROR %s burst %0d BUSER %h, expected %h", label, bK, buser, BUW'(bK));
        end
        if (errBubble && !bad) begin
            $display("BENCH_ERROR %s no B at clock %0d, B %0d due", label, cyc, bDone);
        end
        if (awXfer) begin
            $display("XFER %s.aw %0d %0d", label, cyc, awIdx);
        end
        if (wXfer) begin
            $display("XFER %s.w %0d %0d %0d %h", label, cyc, wIdx, wBeat, wdata);
        end
        if (bXfer) begin
            $display("XFER %s.b %0d %0d", label, cyc, bK);
            if (bDone + 32'd1 == nSend) begin
                $display("RATE %s.b transfers %0d first %0d last %0d", label, nSend, bDone == '0 ? cyc : first, cyc);
            end
        end
    end
`else
    assign lowerNow = 1'b0;
    assign awOff = 1'b0;
    assign wOff = 1'b0;
    assign pass = 1'b1;
`endif

endmodule: axiWrSndLane

// Completes the lane's write bursts. AWREADY and WREADY are flops, driven by
// the +stall and +w_stall patterns; the completer takes W beats before their
// AW. BVALID and the B fields come from flops: burst k's B rises on the clock
// after both its AW and its last W beat have transferred, in burst order.
// Checks: each AW against axiBurstOf and each W beat's WID, WDATA, WSTRB,
// WLAST and WUSER, n bursts and none after; R3 and R8 on the AW and W pins;
// R1 on the AW and W pins and BREADY. Under a stall pattern an AW must meet a
// clock the pattern refuses (G3). With +w_order=with and no pattern, a W beat
// comes on every clock from the first to the last, and with +axi_single the
// first AW on clock +rcv_first and one on every clock after it to the n-th
// (G16).
//
// Faults on a FAULTS lane: +bad_lower drops AWREADY after the sample point of
// AW n/2, and +bad_wlower WREADY after the sample point of burst n/2's first
// W beat, from the falling edge to the next falling edge (R4 controls).
// +bad_early_b sends burst n/2's B as soon as its AW has transferred, before
// its last W (G17). On burst n/2's B, +bad_xid=<b> flips BID bit b and
// +bad_resp flips BRESP bit 0 and BUSER bit 0; +bad_idle=b holds it back one
// clock. +bad_drop=b lowers BVALID for one clock after it waited a clock, from
// burst n/2 on, once (R3 control).
module axiWrRcvLane
    import bfmBenchTypes_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter int unsigned AW = 32,
    parameter int unsigned DW = 32,
    parameter int unsigned IW = 4,
    parameter int unsigned AUW = 1,
    parameter int unsigned WUW = 1,
    parameter int unsigned BUW = 1,
    parameter bit HAS_USER = 1'b0,
    parameter bit FAULTS = 1'b0,
    parameter int unsigned FIXED_BEATS = 0
) (
    input logic awvalid,
    output logic awready,
    input logic [IW-1:0] awid,
    input logic [AW-1:0] awaddr,
    input logic [7:0] awlen,
    input logic [2:0] awsize,
    input logic [1:0] awburst,
    input logic [AUW-1:0] awuser,
    input logic wvalid,
    output logic wready,
    input logic [IW-1:0] wid,
    input logic [DW-1:0] wdata,
    input logic [DW/8-1:0] wstrb,
    input logic wlast,
    input logic [WUW-1:0] wuser,
    output logic bvalid,
    input logic bready,
    output logic [IW-1:0] bid,
    output logic [1:0] bresp,
    output logic [BUW-1:0] buser,
    input benchCountT cyc,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

    localparam int unsigned SW = DW / 8;

`ifndef SYNTHESIS
    benchCfgT cfg;
    int unsigned wStall, wOrder;
    bit single, awExact, wExact, checkStall, badLower, badWlower, badEarlyB, badResp, badIdle, badDrop;
    logic [IW-1:0] xidFlip;
    int unsigned xidBit;
    string label, s;

    initial begin
        cfg = benchConfig(BENCH);
        s = "";
        void'($value$plusargs("w_stall=%s", s));
        wStall = benchModeOf(s);
        s = "";
        void'($value$plusargs("w_order=%s", s));
        wOrder = s == "after" ? 2 : s == "before" ? 1 : 0;
        single = $test$plusargs("axi_single");
        wExact = cfg.rateOn && wOrder == 0 && cfg.gap == BENCH_MODE_NONE && cfg.stall == BENCH_MODE_NONE
                 && cfg.relayStall == BENCH_MODE_NONE && wStall == BENCH_MODE_NONE;
        awExact = wExact && single;
        checkStall = cfg.stall != BENCH_MODE_NONE;
        badLower  = cfg.selected && FAULTS && $test$plusargs("bad_lower");
        badWlower = cfg.selected && FAULTS && $test$plusargs("bad_wlower");
        badEarlyB = cfg.selected && FAULTS && $test$plusargs("bad_early_b");
        badResp   = cfg.selected && FAULTS && $test$plusargs("bad_resp");
        xidFlip = '0;
        if (cfg.selected && FAULTS && $value$plusargs("bad_xid=%d", xidBit)) begin
            xidFlip = IW'(1) << xidBit;
        end
        s = "";
        void'($value$plusargs("bad_idle=%s", s));
        badIdle   = cfg.selected && FAULTS && s == "b";
        s = "";
        void'($value$plusargs("bad_drop=%s", s));
        badDrop   = cfg.selected && FAULTS && s == "b";
        label = $sformatf("%m");
    end
`else
    localparam benchCfgT cfg = BENCH_CFG_SYNTH;
    localparam int unsigned wStall = BENCH_MODE_NONE;
    localparam int unsigned wOrder = 0;
    localparam bit single = 1'b0;
    localparam bit awExact = 1'b1;
    localparam bit wExact = 1'b1;
    localparam bit checkStall = 1'b0;
    localparam bit badLower = 1'b0, badWlower = 1'b0, badEarlyB = 1'b0, badResp = 1'b0, badIdle = 1'b0;
    localparam logic [IW-1:0] xidFlip = '0;
`endif

    `DFF_INST(logic, started)
    `DFF_INST(benchCountT, awCnt)
    `DFF_INST(benchCountT, wK)
    `DFF_INST(logic [8:0], wBeat)
    `DFF_INST(benchCountT, bK)
    `DFF_INST(logic, bvalidQ)
    `DFF_INST(logic, awReadyQ)
    `DFF_INST(logic, wReadyQ)
    `DFF_INST(logic, idled)

    axiBenchBurstT bB;
    logic awXfer, wXfer, bXfer, bNext, idleB;
    // Set by the +bad_lower, +bad_wlower and +bad_drop faults in the checker
    // region.
    logic lowerNow, wLowerNow, bDrop;

    always_comb begin
        bB = axiBurstOf(bK, AW, DW, single, FIXED_BEATS);
        awready = awReadyQ && !lowerNow;
        wready  = wReadyQ && !wLowerNow;
        bvalid  = bvalidQ && !bDrop;
        bid     = IW'(bB.id);
        bresp   = bB.resp;
        buser   = HAS_USER ? BUW'(bK) : '0;
        if (bK == cfg.faultAt) begin
            bid = bid ^ xidFlip;
            bresp[0] = bresp[0] ^ badResp;
            buser[0] = buser[0] ^ badResp;
        end
        finished = !cfg.selected || bK >= cfg.n;
    end

    assign awXfer = rst_n && awvalid && awready;
    assign wXfer  = rst_n && wvalid && wready;
    assign bXfer  = rst_n && bvalid && bready;

    always_comb begin
        n_started = cfg.selected;
        n_awCnt = awXfer ? awCnt + 32'd1 : awCnt;
        n_wK    = wK;
        n_wBeat = wBeat;
        if (wXfer) begin
            if (wlast) begin
                n_wK = wK + 32'd1;
                n_wBeat = '0;
            end else begin
                n_wBeat = wBeat + 9'd1;
            end
        end
        n_bK = bXfer ? bK + 32'd1 : bK;
        // The next B, once both its AW and its last W have transferred.
        bNext = n_awCnt > n_bK && (n_wK > n_bK || (badEarlyB && n_bK == cfg.faultAt));
        idleB = badIdle && bNext && n_bK == cfg.faultAt && !idled && (!bvalidQ || bXfer);
        n_idled = idled || idleB;
        n_bvalidQ = rst_n && (bvalidQ ? !bXfer || bNext : bNext) && !idleB;
        n_awReadyQ = rst_n && benchReady(cfg.stall, cfg.seed, STREAM, cyc + 32'd1);
        n_wReadyQ  = rst_n && benchReady(wStall, cfg.seed, STREAM + 32, cyc + 32'd1);
    end

`ifndef SYNTHESIS
    assert property (@(posedge clk) disable iff (!rst_n)
                     (awvalid && !awready) |=> (awvalid && $stable(awid) && $stable(awaddr) && $stable(awlen)
                                                && $stable(awsize) && $stable(awburst) && $stable(awuser)))
        else benchAssertFail($sformatf("%s R3: AW dropped or changed before AWREADY", label));
    assert property (@(posedge clk) disable iff (!rst_n)
                     (wvalid && !wready) |=> (wvalid && $stable(wid) && $stable(wdata) && $stable(wstrb) && $stable(wlast)
                                              && $stable(wuser)))
        else benchAssertFail($sformatf("%s R3: W beat dropped or changed before WREADY", label));
    assert property (@(posedge clk) (!rst_n && $past(!rst_n)) |-> !(awvalid || wvalid))
        else benchAssertFail($sformatf("%s R8: AWVALID or WVALID high in reset", label));

    logic awvAtFall, wvAtFall, readyAtFall;
    logic [DW-1:0] wdataAtFall;
    logic fellLive = 1'b0;
    logic lowered = 1'b0;
    logic wLowered = 1'b0;
    initial lowerNow = 1'b0;
    initial wLowerNow = 1'b0;
    logic dropDone = 1'b0;
    initial bDrop = 1'b0;

    always @(posedge clk) begin
        if (bDrop) begin
            bDrop <= 1'b0;
        end else if (badDrop && !dropDone && rst_n && bK >= cfg.faultAt && bvalid && !bready) begin
            bDrop    <= 1'b1;
            dropDone <= 1'b1;
        end
    end

    always @(negedge clk) begin
        awvAtFall   <= awvalid;
        wvAtFall    <= wvalid;
        wdataAtFall <= wdata;
        readyAtFall <= bready;
        fellLive    <= rst_n;
        if (lowerNow) begin
            lowerNow <= 1'b0;
        end else if (badLower && !lowered && rst_n && awCnt == cfg.faultAt && awvalid && awready) begin
            lowerNow <= 1'b1;
            lowered  <= 1'b1;
        end
        if (wLowerNow) begin
            wLowerNow <= 1'b0;
        end else if (badWlower && !wLowered && rst_n && wK == cfg.faultAt && wBeat == '0 && wvalid && wready) begin
            wLowerNow <= 1'b1;
            wLowered  <= 1'b1;
        end
    end

    `DFF_INST(logic, stallSeen)
    `DFF_INST(logic, awSeen)
    `DFF_INST(logic, wSeen)
    axiBenchBurstT awExp, wExp;
    logic [DW-1:0] expData;
    logic [SW-1:0] expStrb;
    logic [63:0] strbRand;
    logic errR1, errExtra, errAw, errW, errAwFirst, errAwBubble, errWBubble, errStall;
    benchCountT totalBeats, wBeats;

    initial begin
        totalBeats = axiBeatsOf(cfg.n, single, FIXED_BEATS);
    end
    `DFF_INST(benchCountT, wCount)
    assign n_wCount = wXfer ? wCount + 32'd1 : wCount;

    always_comb begin
        awExp = axiBurstOf(awCnt, AW, DW, single, FIXED_BEATS);
        wExp  = axiBurstOf(wK, AW, DW, single, FIXED_BEATS);
        expData = DW'(benchPayload(cfg.seed, STREAM, 0, DW, axiBeatIdx(wK, wBeat)));
        strbRand = benchMix(cfg.seed ^ 64'h0000_0073_7472_6200 ^ (64'(STREAM) << 56) ^ (axiBeatIdx(wK, wBeat)));
        expStrb = wExp.size == 3'($clog2(SW)) ? SW'(strbRand) : SW'(strbRand) & SW'((1 << (1 << wExp.size)) - 1);
        wBeats = wCount;
        errR1 = fellLive && (awvalid != awvAtFall || wvalid != wvAtFall || (wvalid && wdata != wdataAtFall)
                             || (cfg.delayed ? (readyAtFall && !bready) : (bready != readyAtFall)));
        errExtra = (awXfer && awCnt >= cfg.n) || (wXfer && wK >= cfg.n);
        errAw = awXfer && awCnt < cfg.n
                && (awid != IW'(awExp.id) || awaddr != AW'(awExp.addr) || awlen != awExp.len || awsize != awExp.size
                    || awburst != awExp.burst || (HAS_USER && awuser != AUW'(awCnt)));
        errW = wXfer && wK < cfg.n
               && (wid != IW'(wExp.id) || wdata != expData || wstrb != expStrb || wlast != (wBeat == {1'b0, wExp.len})
                   || (HAS_USER && wuser != WUW'(wK + 32'(wBeat))));
        errAwFirst = awExact && awXfer && awCnt == '0 && cyc != cfg.rcvFirst;
        errAwBubble = awExact && awSeen && awready && !awvalid && awCnt < cfg.n;
        errWBubble = wExact && wSeen && wready && !wvalid && wBeats < totalBeats;
        errStall = checkStall && awXfer && awCnt + 32'd1 == cfg.n && !stallSeen;
    end

    `DFF_INST(logic, bad)
    assign n_bad = bad || errR1 || errExtra || errAw || errW || errAwFirst || errAwBubble || errWBubble || errStall;
    assign n_stallSeen = stallSeen || (rst_n && awvalid && !awready);
    assign n_awSeen = awSeen || awXfer;
    assign n_wSeen = wSeen || wXfer;
    assign pass = !bad;

    always @(posedge clk) begin
        if (errR1 && !bad) begin
            $display("BENCH_ERROR %s R1: an AW or W pin or BREADY changed between the falling edge and clock %0d", label, cyc);
        end
        if (errExtra && !bad) begin
            $display("BENCH_ERROR %s burst %0d beyond the %0d expected, at clock %0d", label, awXfer ? awCnt : wK, cfg.n, cyc);
        end
        if (errAw && !bad) begin
            $display("BENCH_ERROR %s AW %0d is id %0d addr %h len %0d size %0d burst %0d, expected id %0d addr %h len %0d size %0d burst %0d",
                     label, awCnt, awid, awaddr, awlen, awsize, awburst, awExp.id, AW'(awExp.addr), awExp.len, awExp.size,
                     awExp.burst);
        end
        if (errW && !bad) begin
            $display("BENCH_ERROR %s burst %0d beat %0d is wid %0d %h strb %h last %0d, expected wid %0d %h strb %h last %0d",
                     label, wK, wBeat, wid, wdata, wstrb, wlast, wExp.id, expData, expStrb, wBeat == {1'b0, wExp.len});
        end
        if (errAwBubble && !bad) begin
            $display("BENCH_ERROR %s no AW at clock %0d, AW %0d due", label, cyc, awCnt);
        end
        if (errAwFirst && !bad) begin
            $display("BENCH_ERROR %s first AW at clock %0d, expected clock %0d", label, cyc, cfg.rcvFirst);
        end
        if (errWBubble && !bad) begin
            $display("BENCH_ERROR %s no W beat at clock %0d, beat %0d due", label, cyc, wBeats);
        end
        if (errStall && !bad) begin
            $display("BENCH_ERROR %s no AW met a clock the stall pattern refuses", label);
        end
        if (awXfer) begin
            $display("XFER %s.aw %0d %0d", label, cyc, awCnt);
        end
        if (wXfer) begin
            $display("XFER %s.w %0d %0d %0d %h", label, cyc, wK, wBeat, wdata);
            if (wBeats + 32'd1 == totalBeats) begin
                $display("RATE %s.w beats %0d last %0d", label, totalBeats, cyc);
            end
        end
        if (bXfer) begin
            $display("XFER %s.b %0d %0d", label, cyc, bK);
            if (bK + 32'd1 == cfg.n) begin
                $display("RATE %s.b transfers %0d last %0d", label, cfg.n, cyc);
            end
        end
    end
`else
    assign lowerNow = 1'b0;
    assign wLowerNow = 1'b0;
    assign bDrop = 1'b0;
    assign pass = 1'b1;
`endif

endmodule: axiWrRcvLane

// A register slice: a two-entry stage on AW, W and B. The +relay_stall
// pattern gates the three stages' input readies. Checks R3 and R8 on the AW,
// W and B pins it takes, R1 on the pins its two peers drive, and that an AW
// meets a clock the relay pattern refuses (G13).
//
// Faults on a FAULTS lane, from clock n/2 on, once each. <ch> is aw, w or b.
// +bad_relay_lower=<ch> lowers AWREADY or WREADY to the sender, or BREADY to
// the completer, from the falling edge to the next falling edge (R1 control).
// +bad_relay_r1=<ch> lowers AWVALID or WVALID to the completer, or BVALID to
// the sender, the same way, in a clock the beat did not wait in (R1
// control). +bad_relay_drop=<ch> lowers that valid for one clock after the
// beat waited a clock (R3 control). +bad_relay_reset_vld=<ch> raises it in
// reset (R8 control). A lowered ready or valid holds the stage, so no beat is
// lost. +bad_comb lowers AWREADY while WVALID is high, an interlock between
// two channels of one port (R13).
module axiWrRelayLane
    import bfmBenchTypes_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter int unsigned AWW = 1,
    parameter int unsigned WW = 1,
    parameter int unsigned BW = 1,
    parameter bit FAULTS = 1'b0
) (
    input logic inAwvalid,
    output logic inAwready,
    input logic [AWW-1:0] inAw,
    input logic inWvalid,
    output logic inWready,
    input logic [WW-1:0] inW,
    output logic inBvalid,
    input logic inBready,
    output logic [BW-1:0] inB,
    output logic outAwvalid,
    input logic outAwready,
    output logic [AWW-1:0] outAw,
    output logic outWvalid,
    input logic outWready,
    output logic [WW-1:0] outW,
    input logic outBvalid,
    output logic outBready,
    input logic [BW-1:0] outB,
    input benchCountT cyc,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

`ifndef SYNTHESIS
    benchCfgT cfg;
    bit checkStall, badComb;
    string label, sLower, sR1, sDrop, sReset;

    initial begin
        cfg = benchConfig(BENCH);
        checkStall = cfg.relayStall != BENCH_MODE_NONE;
        sLower = "";
        sR1 = "";
        sDrop = "";
        sReset = "";
        if (cfg.selected && FAULTS) begin
            void'($value$plusargs("bad_relay_lower=%s", sLower));
            void'($value$plusargs("bad_relay_r1=%s", sR1));
            void'($value$plusargs("bad_relay_drop=%s", sDrop));
            void'($value$plusargs("bad_relay_reset_vld=%s", sReset));
        end
        badComb = cfg.selected && FAULTS && $test$plusargs("bad_comb");
        label = $sformatf("%m");
    end
`else
    localparam benchCfgT cfg = BENCH_CFG_SYNTH;
    localparam bit checkStall = 1'b0;
    localparam bit badComb = 1'b0;
`endif

    logic awGate, wGate, bGate;
    // always_comb, not assign: VCS rejects a member of cfg, which holds a string,
    // in a continuous assignment.
    always_comb awGate = benchReady(cfg.relayStall, cfg.seed, STREAM, cyc);
    always_comb wGate  = benchReady(cfg.relayStall, cfg.seed, STREAM + 32, cyc);
    always_comb bGate  = benchReady(cfg.relayStall, cfg.seed, STREAM + 16, cyc);

    // Set by the faults in the checker region.
    logic inAwLow, inWLow, outBLow, outAwOff, outWOff, inBOff, outAwReset, outWReset, inBReset;
    logic awInReady, awOutValid, wInReady, wOutValid, bInReady, bOutValid, inAwBlock;

    assign inAwBlock  = inAwLow || (badComb && inWvalid);
    assign inAwready  = awInReady && !inAwBlock;
    assign inWready   = wInReady && !inWLow;
    assign outAwvalid = (awOutValid && !outAwOff) || outAwReset;
    assign outWvalid  = (wOutValid && !outWOff) || outWReset;
    assign outBready  = bInReady && !outBLow;
    assign inBvalid   = (bOutValid && !inBOff) || inBReset;

    axiStage #(.W(AWW)) uAw (.inValid(inAwvalid && !inAwBlock), .inReady(awInReady), .inData(inAw),
                             .outValid(awOutValid), .outReady(outAwready && !outAwOff), .outData(outAw),
                             .gate(awGate), .clk, .rst_n);
    axiStage #(.W(WW)) uW (.inValid(inWvalid && !inWLow), .inReady(wInReady), .inData(inW),
                           .outValid(wOutValid), .outReady(outWready && !outWOff), .outData(outW),
                           .gate(wGate), .clk, .rst_n);
    axiStage #(.W(BW)) uB (.inValid(outBvalid && !outBLow), .inReady(bInReady), .inData(outB),
                           .outValid(bOutValid), .outReady(inBready && !inBOff), .outData(inB),
                           .gate(bGate), .clk, .rst_n);

`ifndef SYNTHESIS
    assert property (@(posedge clk) disable iff (!rst_n) (inAwvalid && !inAwready) |=> (inAwvalid && $stable(inAw)))
        else benchAssertFail($sformatf("%s R3: AW dropped or changed before AWREADY", label));
    assert property (@(posedge clk) disable iff (!rst_n) (inWvalid && !inWready) |=> (inWvalid && $stable(inW)))
        else benchAssertFail($sformatf("%s R3: W beat dropped or changed before WREADY", label));
    assert property (@(posedge clk) disable iff (!rst_n) (outBvalid && !outBready) |=> (outBvalid && $stable(outB)))
        else benchAssertFail($sformatf("%s R3: B dropped or changed before BREADY", label));
    assert property (@(posedge clk) (!rst_n && $past(!rst_n)) |-> !(inAwvalid || inWvalid || outBvalid))
        else benchAssertFail($sformatf("%s R8: AWVALID, WVALID or BVALID high in reset", label));

    // The faults. A ready or valid lowered from a falling edge stays low to
    // the next falling edge; a dropped valid stays low for one clock.
    logic awWaited = 1'b0, wWaited = 1'b0, bWaited = 1'b0;
    logic lowDone = 1'b0, r1Done = 1'b0, dropDone = 1'b0;
    logic outAwR1 = 1'b0, outWR1 = 1'b0, inBR1 = 1'b0, outAwDrop = 1'b0, outWDrop = 1'b0, inBDrop = 1'b0;
    initial begin
        inAwLow = 1'b0;
        inWLow = 1'b0;
        outBLow = 1'b0;
    end
    assign outAwOff   = outAwR1 || outAwDrop;
    assign outWOff    = outWR1 || outWDrop;
    assign inBOff     = inBR1 || inBDrop;
    assign outAwReset = sReset == "aw" && !rst_n;
    assign outWReset  = sReset == "w" && !rst_n;
    assign inBReset   = sReset == "b" && !rst_n;

    always @(negedge clk) begin
        if (inAwLow || inWLow || outBLow) begin
            inAwLow <= 1'b0;
            inWLow <= 1'b0;
            outBLow <= 1'b0;
        end else if (!lowDone && rst_n && cyc >= cfg.faultAt) begin
            if (sLower == "aw" && awInReady) begin
                inAwLow <= 1'b1;
                lowDone <= 1'b1;
            end else if (sLower == "w" && wInReady) begin
                inWLow <= 1'b1;
                lowDone <= 1'b1;
            end else if (sLower == "b" && bInReady) begin
                outBLow <= 1'b1;
                lowDone <= 1'b1;
            end
        end
        if (outAwR1 || outWR1 || inBR1) begin
            outAwR1 <= 1'b0;
            outWR1 <= 1'b0;
            inBR1 <= 1'b0;
        end else if (!r1Done && rst_n && cyc >= cfg.faultAt) begin
            if (sR1 == "aw" && awOutValid && !awWaited) begin
                outAwR1 <= 1'b1;
                r1Done <= 1'b1;
            end else if (sR1 == "w" && wOutValid && !wWaited) begin
                outWR1 <= 1'b1;
                r1Done <= 1'b1;
            end else if (sR1 == "b" && bOutValid && !bWaited) begin
                inBR1 <= 1'b1;
                r1Done <= 1'b1;
            end
        end
    end

    always @(posedge clk) begin
        awWaited <= rst_n && outAwvalid && !outAwready;
        wWaited  <= rst_n && outWvalid && !outWready;
        bWaited  <= rst_n && inBvalid && !inBready;
        if (outAwDrop || outWDrop || inBDrop) begin
            outAwDrop <= 1'b0;
            outWDrop <= 1'b0;
            inBDrop <= 1'b0;
        end else if (!dropDone && rst_n && cyc >= cfg.faultAt) begin
            if (sDrop == "aw" && outAwvalid && !outAwready) begin
                outAwDrop <= 1'b1;
                dropDone <= 1'b1;
            end else if (sDrop == "w" && outWvalid && !outWready) begin
                outWDrop <= 1'b1;
                dropDone <= 1'b1;
            end else if (sDrop == "b" && inBvalid && !inBready) begin
                inBDrop <= 1'b1;
                dropDone <= 1'b1;
            end
        end
    end

    // R1 on the pins the sender drives (in:) and the pins the completer
    // drives (out:). Under +delayed a ready may rise in the low phase.
    logic inAwvAtFall, inWvAtFall, inBrAtFall, outAwrAtFall, outWrAtFall, outBvAtFall;
    logic [AWW-1:0] inAwAtFall;
    logic [WW-1:0] inWAtFall;
    logic [BW-1:0] outBAtFall;
    logic fellLive = 1'b0;

    always @(negedge clk) begin
        inAwvAtFall  <= inAwvalid;
        inAwAtFall   <= inAw;
        inWvAtFall   <= inWvalid;
        inWAtFall    <= inW;
        inBrAtFall   <= inBready;
        outAwrAtFall <= outAwready;
        outWrAtFall  <= outWready;
        outBvAtFall  <= outBvalid;
        outBAtFall   <= outB;
        fellLive     <= rst_n;
    end

    `DFF_INST(logic, stallSeen)
    `DFF_INST(benchCountT, awCnt)
    `DFF_INST(logic, bad)
    logic awXfer, errInR1, errOutR1, errStall;
    assign awXfer = rst_n && inAwvalid && inAwready;
    assign n_awCnt = awXfer ? awCnt + 32'd1 : awCnt;
    assign n_stallSeen = stallSeen || (rst_n && inAwvalid && !awGate);
    // always_comb, not assign: VCS rejects a member of cfg, which holds a string,
    // in a continuous assignment.
    always_comb errInR1 = fellLive && (inAwvalid != inAwvAtFall || (inAwvalid && inAw != inAwAtFall)
                                       || inWvalid != inWvAtFall || (inWvalid && inW != inWAtFall)
                                       || (cfg.delayed ? (inBrAtFall && !inBready) : (inBready != inBrAtFall)));
    always_comb errOutR1 = fellLive && ((cfg.delayed ? (outAwrAtFall && !outAwready) : (outAwready != outAwrAtFall))
                                        || (cfg.delayed ? (outWrAtFall && !outWready) : (outWready != outWrAtFall))
                                        || outBvalid != outBvAtFall || (outBvalid && outB != outBAtFall));
    always_comb errStall = checkStall && awXfer && awCnt + 32'd1 == cfg.n && !stallSeen;
    assign n_bad = bad || errInR1 || errOutR1 || errStall;

    always @(posedge clk) begin
        if (bad) begin
            benchRelay_package::failed = 1'b1;
        end
        if (errInR1 && !bad) begin
            $display("BENCH_ERROR %s in: R1: an AW or W pin or BREADY changed between the falling edge and clock %0d",
                     label, cyc);
        end
        if (errOutR1 && !bad) begin
            $display("BENCH_ERROR %s out: R1: AWREADY, WREADY or a B pin changed between the falling edge and clock %0d",
                     label, cyc);
        end
        if (errStall && !bad) begin
            $display("BENCH_ERROR %s no AW met a clock the relay pattern refuses", label);
        end
    end
`else
    assign inAwLow = 1'b0;
    assign inWLow = 1'b0;
    assign outBLow = 1'b0;
    assign outAwOff = 1'b0;
    assign outWOff = 1'b0;
    assign inBOff = 1'b0;
    assign outAwReset = 1'b0;
    assign outWReset = 1'b0;
    assign inBReset = 1'b0;
`endif

endmodule: axiWrRelayLane
