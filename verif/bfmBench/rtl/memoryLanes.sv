// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// One lane of the memory bench's RTL sender and receiver. Both play the
// seeded access sequence of memoryLanes.svh. A write's data is payload k.
// Each lane prints "XFER <port> <clock> W|R <word> <data>" per access, the
// sender a read's word at its return, and "BENCH_ERROR ..." for the first
// failed check. The clock is the block's count of edges since reset release,
// so the first edge that can access is clock BENCH_FIRST_CLOCK.
//
// The design logic uses the rtl-core flop macros. The checks are
// simulation-only and sit in an `ifndef SYNTHESIS region per module, where
// the falling-edge samplers and the faults that act from a falling edge are
// raw processes, as in ackLanes.sv.

// Makes the lane's n accesses: access k waits benchGap(k) idle clocks, and
// accesses come one per clock otherwise. It checks each read's word on the
// next clock against its own copy of the words (ME1, ME2), that read data
// holds until the next read (ME4), and that read data does not change
// between the falling edge and the rising edge (R6).
//
// Faults, on a RESET_FAULT lane: +bad_reset_vld raises enable in reset (G15).
// On a FAULTS lane, at access n/2: +bad_extra makes n+1 accesses,
// +bad_corrupt flips address bit 0, +bad_idle adds an idle clock its pattern
// does not have, +bad_early cuts one idle clock from the gap its pattern gives
// (needs a gap at n/2, as +gap=alt has). R1 control: +bad_r1 lowers enable
// from the falling edge of the access's clock to the next falling edge, so
// the access moves a clock later.
module memSndLane
    import bfmBenchTypes_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter int unsigned W = 1,
    parameter int unsigned AW = 1,
    parameter int unsigned DEPTH = 2,
    parameter bit FAULTS = 1'b0,
    parameter bit RESET_FAULT = 1'b0
) (
    output logic enable,
    output logic wrEn,
    output logic [AW-1:0] addr,
    output logic [W-1:0] wdata,
    input logic [W-1:0] rdata,
    input benchCountT cyc,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"
    `include "memoryLanes.svh"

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
    `DFFNR_INST(logic [DEPTH-1:0][W-1:0], words)
    `DFF_INST(logic, readDue)
    `DFF_INST(logic, haveRead)
    `DFFNR_INST(logic [W-1:0], expRd)
    `DFF_INST(benchCountT, readIdx)
    `DFF_INST(logic [AW-1:0], readSlot)

    logic offered, isWrite, acc;
    logic [AW-1:0] slot;
    logic [W-1:0] word;
    // Set by the +bad_r1 fault in the checker region.
    logic r1Low;

    always_comb begin
        offered = started && gapLeft == '0 && idx < nSend;
        isWrite = memWrite(cfg.seed, STREAM, 64'(idx));
        slot    = AW'(memAddr(cfg.seed, STREAM, 64'(idx)));
        word    = W'(benchPayload(cfg.seed, STREAM, 0, W, 64'(idx)));
        enable  = (offered && !r1Low) || (badResetVld && !rst_n);
        wrEn    = offered && isWrite;
        addr    = offered ? slot ^ AW'(badCorrupt && idx == cfg.faultAt) : '0;
        wdata   = offered && isWrite ? word : '0;
        finished = !cfg.selected || (started && idx == nSend && !readDue);
    end

    assign acc = rst_n && offered && !r1Low;

    always_comb begin
        n_started  = cfg.selected;
        n_idx      = idx;
        n_gapLeft  = gapLeft;
        n_words    = words;
        n_readDue  = 1'b0;
        n_haveRead = haveRead;
        n_expRd    = expRd;
        n_readIdx  = readIdx;
        n_readSlot = readSlot;
        if (!started) begin
            n_gapLeft = benchGap(cfg.gap, cfg.seed, STREAM, '0, cfg.n);
        end else if (acc) begin
            n_idx     = idx + 32'd1;
            n_gapLeft = benchGap(cfg.gap, cfg.seed, STREAM, idx + 32'd1, cfg.n);
            if (badIdle && idx + 32'd1 == cfg.faultAt) begin
                n_gapLeft = n_gapLeft + 32'd1;
            end
            if (badEarly && idx + 32'd1 == cfg.faultAt && n_gapLeft != '0) begin
                n_gapLeft = n_gapLeft - 32'd1;
            end
            if (isWrite) begin
                n_words[slot] = word;
            end else begin
                n_readDue  = 1'b1;
                n_haveRead = 1'b1;
                n_expRd    = words[slot];
                n_readIdx  = idx;
                n_readSlot = slot;
            end
        end else if (gapLeft != '0) begin
            n_gapLeft = gapLeft - 32'd1;
        end
    end

`ifndef SYNTHESIS
    // R8 on its own output. Synchronous-reset flops hold their reset value
    // from the second edge in reset, so the check starts there.
    assert property (@(posedge clk) disable iff (badResetVld) (!rst_n && $past(!rst_n)) |-> !enable)
        else benchAssertFail($sformatf("%s R8: enable high in reset", label));

    logic [W-1:0] rdataAtFall;
    logic fellLive = 1'b0;
    logic r1Done = 1'b0;
    initial r1Low = 1'b0;

    always @(negedge clk) begin
        rdataAtFall <= rdata;
        fellLive    <= rst_n;
        if (r1Low) begin
            r1Low <= 1'b0;
        end else if (badR1 && !r1Done && rst_n && offered && idx == cfg.faultAt) begin
            r1Low  <= 1'b1;
            r1Done <= 1'b1;
        end
    end

    logic errRead, errHold, errR6;

    always_comb begin
        errRead = readDue && rdata != expRd;
        errHold = haveRead && !readDue && rdata != expRd;
        errR6   = haveRead && fellLive && rdata != rdataAtFall;
    end

    `DFF_INST(logic, bad)
    `DFF_INST(benchCountT, first)
    assign n_bad = bad || errRead || errHold || errR6;
    assign n_first = (acc && idx == '0) ? cyc : first;
    assign pass = !bad;

    always @(posedge clk) begin
        if (errRead && !bad) begin
            $display("BENCH_ERROR %s read %0d of word %0d at clock %0d is %h, expected %h", label, readIdx, readSlot, cyc,
                     rdata, expRd);
        end
        if (errHold && !bad) begin
            $display("BENCH_ERROR %s read data changed to %h at clock %0d with no read, expected %h held", label, rdata,
                     cyc, expRd);
        end
        if (errR6 && !bad) begin
            $display("BENCH_ERROR %s R6: read data changed between the falling edge and clock %0d", label, cyc);
        end
        if (readDue) begin
            $display("XFER %s %0d R %0d %h", label, cyc, readSlot, rdata);
        end
        if (acc && isWrite) begin
            $display("XFER %s %0d W %0d %h", label, cyc, addr, wdata);
        end
        if (acc && idx + 32'd1 == nSend) begin
            $display("RATE %s transfers %0d first %0d last %0d", label, nSend, idx == '0 ? cyc : first, cyc);
        end
    end
`else
    assign r1Low = 1'b0;
    assign pass = 1'b1;
`endif

endmodule: memSndLane

// Serves the lane's accesses from its words, with read data registered: a
// read's word is on read_data from the clock after its access until the next
// read. It checks each access against the sequence, n of them and none after.
//
// Exact clocks: access k is due one clock after access k-1 plus gap(k), the
// first on +rcv_first plus gap(0), and must come on its due clock, never
// before or after (ME1, ME3). It also checks R1 (no pin change between the
// falling and the rising edge) and R8 on the pins its peer drives.
//
// Faults on a FAULTS lane: +bad_latency gives reads two clocks of latency
// (ME7). +bad_hold loads the first write from access n/2 on into read data,
// as if the port wrote through (ME4 control). +bad_rdata flips read data bit
// 0 from the falling edge after the first read from access n/2 on to the next
// falling edge (ME9, R6 control). +bad_nodone is in the block.
module memRcvLane
    import bfmBenchTypes_package::*;
#(
`ifndef SYNTHESIS
    parameter string BENCH = "",
`endif
    parameter int unsigned STREAM = 0,
    parameter int unsigned W = 1,
    parameter int unsigned AW = 1,
    parameter int unsigned DEPTH = 2,
    parameter bit FAULTS = 1'b0
) (
    input logic enable,
    input logic wrEn,
    input logic [AW-1:0] addr,
    input logic [W-1:0] wdata,
    output logic [W-1:0] rdata,
    input benchCountT cyc,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"
    `include "memoryLanes.svh"

`ifndef SYNTHESIS
    benchCfgT cfg;
    bit clockExact, badLatency, badHold, badRdata;
    string label;

    initial begin
        cfg = benchConfig(BENCH);
        clockExact = cfg.rateOn;
        badLatency = cfg.selected && FAULTS && $test$plusargs("bad_latency");
        badHold    = cfg.selected && FAULTS && $test$plusargs("bad_hold");
        badRdata   = cfg.selected && FAULTS && $test$plusargs("bad_rdata");
        label = $sformatf("%m");
    end
`else
    localparam benchCfgT cfg = BENCH_CFG_SYNTH;
    localparam bit clockExact = 1'b1;
    localparam bit badLatency = 1'b0, badHold = 1'b0, badRdata = 1'b0;
`endif

    `DFF_INST(logic, started)
    `DFF_INST(benchCountT, idx)
    `DFF_INST(benchCountT, due)
    `DFFNR_INST(logic [DEPTH-1:0][W-1:0], words)
    `DFF_INST(logic [W-1:0], rd)
    `DFF_INST(logic [W-1:0], rd2)
    `DFF_INST(logic, holdDone)
    `DFF_INST(logic, readLast)

    logic acc;
    // Set by the +bad_rdata fault in the checker region.
    logic rdataFlip;

    assign acc = rst_n && enable;

    always_comb begin
        n_started  = cfg.selected;
        n_idx      = acc ? idx + 32'd1 : idx;
        n_due      = due;
        n_words    = words;
        n_rd       = rd;
        n_rd2      = rd;
        n_holdDone = holdDone;
        n_readLast = acc && !wrEn && idx >= cfg.faultAt;
        if (acc && wrEn) begin
            n_words[addr] = wdata;
            if (badHold && !holdDone && idx >= cfg.faultAt) begin
                n_rd       = wdata;
                n_holdDone = 1'b1;
            end
        end else if (acc) begin
            n_rd = words[addr];
        end
        if (!started) begin
            n_due = cfg.rcvFirst + benchGap(cfg.gap, cfg.seed, STREAM, '0, cfg.n);
        end else if (acc) begin
            n_due = cyc + 32'd1 + benchGap(cfg.gap, cfg.seed, STREAM, idx + 32'd1, cfg.n);
        end
        rdata = (badLatency ? rd2 : rd) ^ W'(rdataFlip);
        finished = !cfg.selected || idx >= cfg.n;
    end

`ifndef SYNTHESIS
    // R8 on the pins the peer drives. Synchronous-reset flops hold their
    // reset value from the second edge in reset, so the check starts there.
    assert property (@(posedge clk) (!rst_n && $past(!rst_n)) |-> !enable)
        else benchAssertFail($sformatf("%s R8: enable high in reset", label));

    logic enAtFall, wrAtFall;
    logic [AW-1:0] addrAtFall;
    logic [W-1:0] wdataAtFall;
    logic fellLive = 1'b0;
    logic flipped = 1'b0;
    initial rdataFlip = 1'b0;

    always @(negedge clk) begin
        enAtFall    <= enable;
        wrAtFall    <= wrEn;
        addrAtFall  <= addr;
        wdataAtFall <= wdata;
        fellLive    <= rst_n;
        if (rdataFlip) begin
            rdataFlip <= 1'b0;
        end else if (badRdata && !flipped && rst_n && readLast) begin
            rdataFlip <= 1'b1;
            flipped   <= 1'b1;
        end
    end

    logic expWrite;
    logic [AW-1:0] expAddr;
    logic [W-1:0] expData;
    logic errR1, errAccess, errExtra, errEarly, errMissed;

    always_comb begin
        expWrite  = memWrite(cfg.seed, STREAM, 64'(idx));
        expAddr   = AW'(memAddr(cfg.seed, STREAM, 64'(idx)));
        expData   = W'(benchPayload(cfg.seed, STREAM, 0, W, 64'(idx)));
        errR1     = fellLive && (enable != enAtFall
                                 || (enable && (wrEn != wrAtFall || addr != addrAtFall || wdata != wdataAtFall)));
        errExtra  = acc && idx >= cfg.n;
        errAccess = acc && idx < cfg.n && (wrEn != expWrite || addr != expAddr || (wrEn && wdata != expData));
        errEarly  = clockExact && acc && idx < cfg.n && cyc < due;
        errMissed = clockExact && rst_n && started && !enable && idx < cfg.n && cyc >= due;
    end

    `DFF_INST(logic, bad)
    `DFF_INST(benchCountT, first)
    assign n_bad = bad || errR1 || errExtra || errAccess || errEarly || errMissed;
    assign n_first = (acc && idx == '0) ? cyc : first;
    assign pass = !bad;

    always @(posedge clk) begin
        if (errR1 && !bad) begin
            $display("BENCH_ERROR %s R1: an access pin changed between the falling edge and clock %0d", label, cyc);
        end
        if (errExtra && !bad) begin
            $display("BENCH_ERROR %s access %0d beyond the %0d expected, at clock %0d", label, idx, cfg.n, cyc);
        end
        if (errAccess && !bad) begin
            $display("BENCH_ERROR %s access %0d is %s %0d %h, expected %s %0d %h", label, idx, benchStr(wrEn, "W", "R"), addr,
                     wrEn ? wdata : '0, benchStr(expWrite, "W", "R"), expAddr, expWrite ? expData : '0);
        end
        if (errEarly && !bad) begin
            $display("BENCH_ERROR %s access %0d at clock %0d, before its due clock %0d", label, idx, cyc, due);
        end
        if (errMissed && !bad) begin
            $display("BENCH_ERROR %s no access at clock %0d, access %0d due at clock %0d", label, cyc, idx, due);
        end
        if (acc) begin
            $display("XFER %s %0d %s %0d %h", label, cyc, benchStr(wrEn, "W", "R"), addr, wrEn ? wdata : '0);
            if (idx + 32'd1 == cfg.n) begin
                $display("RATE %s transfers %0d first %0d last %0d", label, cfg.n, idx == '0 ? cyc : first, cyc);
            end
        end
    end
`else
    assign rdataFlip = 1'b0;
    assign pass = 1'b1;
`endif

endmodule: memRcvLane
