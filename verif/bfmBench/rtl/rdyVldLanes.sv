// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// One lane of the rdy_vld bench's RTL sender, relay and receiver. The blocks
// rdyVldSnd, rdyVldRelay and rdyVldRcv each hold four lanes: A, B and C
// with backpressure, N without. Each lane prints "XFER <lane> <clock>
// <data>" per transfer and "BENCH_ERROR ..." per failed check; the clock is
// the block's count of edges since reset release, so the first edge that can
// transfer is clock 1. The reporting blocks are simulation-only checkers,
// not flops of the design.

// Sends the lane's n payloads. Transfer k waits benchGap(k) idle clocks,
// then holds vld and data until the transfer. Lane N ignores rdy.
//
// With an ideal receiver (+stall=none and +rdy_mode other than data; lane N
// always) every transfer must land on the clock its own gap pattern gives,
// counted from clock 1 at reset release: pass criterion 2, G2, G4, G16.
//
// Faults: +bad_reset_vld raises lane A's vld in reset (R8 oracle). On lane B
// at transfer n/2: +bad_drop skips a payload, +bad_dup repeats one,
// +bad_corrupt flips bit 0, +bad_reorder swaps two, +bad_idle adds one idle
// clock its pattern does not have (G17).
module rdyVldSndLane #(
    parameter int unsigned LANE = 0,
    parameter bit NO_BACKPRESSURE = 1'b0
) (
    rdy_vld_if.src out,
    input logic [31:0] cyc,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    `include "bfmBenchGen.svh"

    localparam int unsigned W = $bits(out.data);

    logic [63:0] seed;
    logic [31:0] n;
    logic [31:0] faultAt;
    int unsigned gapMode;
    bit rateOn, rdyFree, badResetVld, badDrop, badDup, badCorrupt, badReorder, badIdle;
    string label;

    string s;
    int unsigned stallMode, rdyMode;

    initial begin
        seed = 64'd1;
        void'($value$plusargs("seed=%d", seed));
        n = 32'd256;
        void'($value$plusargs("n=%d", n));
        faultAt = n / 2;
        s = "";
        void'($value$plusargs("gap=%s", s));
        gapMode = benchModeOf(s);
        s = "";
        void'($value$plusargs("stall=%s", s));
        stallMode = benchModeOf(s);
        s = "";
        void'($value$plusargs("rdy_mode=%s", s));
        rdyMode = benchRdyModeOf(s);
        rdyFree = $test$plusargs("delayed");
        rateOn = !$test$plusargs("no_rate") && !rdyFree && (NO_BACKPRESSURE || (stallMode == BENCH_MODE_NONE && rdyMode != BENCH_RDY_DATA));
        badResetVld = LANE == 0 && $test$plusargs("bad_reset_vld");
        badDrop     = LANE == BENCH_LANE_B && $test$plusargs("bad_drop");
        badDup      = LANE == BENCH_LANE_B && $test$plusargs("bad_dup");
        badCorrupt  = LANE == BENCH_LANE_B && $test$plusargs("bad_corrupt");
        badReorder  = LANE == BENCH_LANE_B && $test$plusargs("bad_reorder");
        badIdle     = LANE == BENCH_LANE_B && $test$plusargs("bad_idle");
        label = $sformatf("%m");
    end

    `DFF_INST(logic, started)
    `DFF_INST(logic [31:0], idx)
    `DFF_INST(logic [31:0], gapLeft)
    `DFF_INST(logic [31:0], expClock)

    logic xfer;
    logic [191:0] word;

    // The payload index the sender puts on transfer i, which a fault changes.
    function automatic logic [31:0] payIndex(input logic [31:0] i);
        if (badDrop && i >= faultAt) begin
            return i + 32'd1;
        end
        if (badDup && i >= faultAt) begin
            return i - 32'd1;
        end
        if (badReorder && i == faultAt) begin
            return faultAt + 32'd1;
        end
        if (badReorder && i == faultAt + 32'd1) begin
            return faultAt;
        end
        return i;
    endfunction

    always_comb begin
        word = benchPayload(seed, LANE, W, 64'(payIndex(idx)));
        if (badCorrupt && idx == faultAt) begin
            word[0] = !word[0];
        end
        out.data = W'(word);
        out.vld = (started && gapLeft == '0 && idx < n) || (badResetVld && !rst_n);
        xfer = rst_n && out.vld && (out.rdy || NO_BACKPRESSURE);
        finished = started && idx == n;
    end

    always_comb begin
        n_started  = 1'b1;
        n_idx      = idx;
        n_gapLeft  = gapLeft;
        n_expClock = expClock;
        if (!started) begin
            n_gapLeft  = benchGap(gapMode, seed, LANE, '0, n);
            n_expClock = 32'd1 + benchGap(gapMode, seed, LANE, '0, n);
        end else if (xfer) begin
            n_idx      = idx + 32'd1;
            n_gapLeft  = benchGap(gapMode, seed, LANE, idx + 32'd1, n);
            n_expClock = expClock + 32'd1 + benchGap(gapMode, seed, LANE, idx + 32'd1, n);
            if (badIdle && idx + 32'd1 == faultAt) begin
                n_gapLeft = n_gapLeft + 32'd1;
            end
        end else if (gapLeft != '0) begin
            n_gapLeft = gapLeft - 32'd1;
        end
    end

    // R8 on its own output.
    // Synchronous-reset flops hold their reset value from the second edge in
    // reset, so the R8 check starts there.
    assert property (@(posedge clk) (!rst_n && $past(!rst_n)) |-> !out.vld)
        else $error("BENCH_ERROR %s R8: vld high in reset", label);

    bit ok = 1'b1;
    bit rdyAtFall;
    // R1 compares a pin at each rising edge with its value at the falling
    // edge before, so it starts once a falling edge has passed out of reset.
    bit fellLive = 1'b0;
    logic [31:0] first;
    assign pass = ok;

    always @(negedge clk) begin
        rdyAtFall <= out.rdy;
        fellLive  <= rst_n;
    end

    always @(posedge clk) begin
        if (fellLive && !rdyFree && out.rdy != rdyAtFall && ok) begin
            $display("BENCH_ERROR %s R1: rdy changed between the falling edge and clock %0d", label, cyc);
            ok <= 1'b0;
        end
        if (xfer) begin
            $display("XFER %s %0d %h", label, cyc, out.data);
            if (idx == '0) begin
                first <= cyc;
            end
            if (rateOn && cyc != expClock && ok) begin
                $display("BENCH_ERROR %s transfer %0d at clock %0d, expected clock %0d", label, idx, cyc, expClock);
                ok <= 1'b0;
            end
            if (idx + 32'd1 == n) begin
                $display("RATE %s transfers %0d first %0d last %0d", label, n, idx == '0 ? cyc : first, cyc);
            end
        end
    end

endmodule: rdyVldSndLane

// Receives and checks the lane's n payloads. Ready, per +rdy_mode: the
// +stall pattern, its own vld, or its own data. Lane N holds ready high.
//
// With an ideal sender (+gap=none and +rdy_mode other than data) every clock
// from the first transfer to the last on which ready is high must transfer:
// pass criterion 2, G2, G3. Under a stall pattern vld must be seen high with
// ready low at least once (R2, G13).
//
// Faults: +bad_lower drops lane B's ready after the sample point once, at
// transfer n/2, from a falling-edge flop (R4 misuse). +bad_stall stalls lane
// N for 3 clocks at transfer n/2 (R7 misuse). +bad_comb lowers lane B's
// ready while lane C's vld is high, an interlock between ports (R13 misuse).
// +bad_nodone is in rdyVldRcv.
module rdyVldRcvLane #(
    parameter int unsigned LANE = 0,
    parameter bit NO_BACKPRESSURE = 1'b0
) (
    rdy_vld_if.dst in,
    input logic [31:0] cyc,
    input logic interlock,
    output logic finished,
    output logic pass,
    input clk, rst_n
);
    `include "bfmBenchGen.svh"

    localparam int unsigned W = $bits(in.data);

    logic [63:0] seed;
    logic [31:0] n;
    logic [31:0] faultAt;
    int unsigned stallMode, rdyMode;
    bit rateOn, refuseSeen, badLower, badStall, badComb;
    string label;

    string s;
    int unsigned gapMode;

    initial begin
        seed = 64'd1;
        void'($value$plusargs("seed=%d", seed));
        n = 32'd256;
        void'($value$plusargs("n=%d", n));
        faultAt = n / 2;
        s = "";
        void'($value$plusargs("gap=%s", s));
        gapMode = benchModeOf(s);
        s = "";
        void'($value$plusargs("stall=%s", s));
        stallMode = benchModeOf(s);
        s = "";
        void'($value$plusargs("rdy_mode=%s", s));
        rdyMode = benchRdyModeOf(s);
        rateOn = !$test$plusargs("no_rate") && !$test$plusargs("delayed") && gapMode == BENCH_MODE_NONE && rdyMode != BENCH_RDY_DATA;
        badLower = LANE == BENCH_LANE_B && $test$plusargs("bad_lower");
        badStall = NO_BACKPRESSURE && $test$plusargs("bad_stall");
        badComb  = LANE == BENCH_LANE_B && $test$plusargs("bad_comb");
        label = $sformatf("%m");
    end

    `DFF_INST(logic [31:0], idx)
    `DFF_INST(logic, held)
    `DFF_INST(logic [1:0], stallLeft)
    `DFF_INST(logic, stalled)

    logic [W-1:0] dataBits;
    logic [W-1:0] expected;
    logic allowed;
    logic rdyBase;
    logic xfer;
    // Set from the falling edge after the sample point to the next falling
    // edge: misuse control R4, a falling-edge flop by design.
    logic lowerNow = 1'b0;
    logic lowered = 1'b0;

    always_comb begin
        dataBits = in.data;
        expected = W'(benchPayload(seed, LANE, W, 64'(idx)));
        if (NO_BACKPRESSURE) begin
            allowed = 1'b1;
            rdyBase = stallLeft == '0;
        end else begin
            case (rdyMode)
                BENCH_RDY_COMB: begin
                    allowed = 1'b1;
                    rdyBase = in.vld;
                end
                BENCH_RDY_DATA: begin
                    allowed = 1'b1;
                    rdyBase = !(in.vld && !dataBits[0] && !held);
                end
                default: begin
                    allowed = benchReady(stallMode, seed, LANE, cyc);
                    rdyBase = allowed;
                end
            endcase
        end
        in.rdy = rdyBase && !lowerNow && !(badComb && interlock);
        xfer = rst_n && in.vld && in.rdy;
        finished = idx == n;
    end

    always_comb begin
        n_idx       = xfer ? idx + 32'd1 : idx;
        n_held      = xfer ? 1'b0 : (in.vld && !in.rdy) ? 1'b1 : held;
        n_stallLeft = stallLeft != '0 ? stallLeft - 2'd1 : stallLeft;
        n_stalled   = stalled;
        if (badStall && !stalled && idx == faultAt) begin
            n_stallLeft = 2'd3;
            n_stalled   = 1'b1;
        end
    end

    always @(negedge clk) begin
        if (lowerNow) begin
            lowerNow <= 1'b0;
        end else if (badLower && !lowered && rst_n && idx == faultAt && in.vld && in.rdy) begin
            lowerNow <= 1'b1;
            lowered  <= 1'b1;
        end
    end

    // R3 and R8 on the pins a BFM or an RTL sender drives.
    // Synchronous-reset flops hold their reset value from the second edge in
    // reset, so the R8 check starts there.
    assert property (@(posedge clk) disable iff (!rst_n) (in.vld && !in.rdy) |=> (in.vld && $stable(in.data)))
        else $error("BENCH_ERROR %s R3: vld or data changed before the transfer", label);
    assert property (@(posedge clk) (!rst_n && $past(!rst_n)) |-> !in.vld)
        else $error("BENCH_ERROR %s R8: vld high in reset", label);

    bit ok = 1'b1;
    bit dataOk = 1'b1;
    bit vldAtFall;
    bit fellLive = 1'b0;
    logic [W-1:0] dataAtFall;
    logic [31:0] first;
    assign pass = ok && dataOk;

    always @(negedge clk) begin
        vldAtFall  <= in.vld;
        dataAtFall <= in.data;
        fellLive   <= rst_n;
    end

    always @(posedge clk) begin
        if (fellLive && (in.vld != vldAtFall || (in.vld && dataBits != dataAtFall)) && ok) begin
            $display("BENCH_ERROR %s R1: vld or data changed between the falling edge and clock %0d", label, cyc);
            ok <= 1'b0;
        end
        if (rst_n && in.vld && !in.rdy) begin
            refuseSeen <= 1'b1;
        end
        if (rst_n && rateOn && idx != '0 && idx < n && allowed && !in.vld && ok) begin
            $display("BENCH_ERROR %s ready at clock %0d with no beat offered, after %0d transfers", label, cyc, idx);
            ok <= 1'b0;
        end
        if (xfer) begin
            $display("XFER %s %0d %h", label, cyc, in.data);
            if (idx == '0) begin
                first <= cyc;
            end
            if (idx >= n && dataOk) begin
                $display("BENCH_ERROR %s transfer %0d beyond the %0d expected", label, idx, n);
                dataOk <= 1'b0;
            end else if (dataBits != expected && dataOk) begin
                $display("BENCH_ERROR %s transfer %0d is %h, expected %h", label, idx, dataBits, expected);
                dataOk <= 1'b0;
            end
            if (idx + 32'd1 == n) begin
                $display("RATE %s transfers %0d first %0d last %0d", label, n, idx == '0 ? cyc : first, cyc);
                if (stallMode != BENCH_MODE_NONE && rdyMode == BENCH_RDY_REG && !NO_BACKPRESSURE && !refuseSeen) begin
                    $display("BENCH_ERROR %s R2: vld never seen high with ready low under a stall pattern", label);
                    ok <= 1'b0;
                end
            end
        end
    end

endmodule: rdyVldRcvLane

// A two-entry stage. Input ready follows the fill level only, so the lane
// moves a beat per clock and has no combinational path between its ports
// (R13). It prints XFER on both ports, which carry the T3 timing checks:
// with ideal peers (+gap=none, +stall=none, +rdy_mode other than data) each
// port transfers on every clock from its first transfer to its n-th.
//
// Fault: +bad_comb lowers lane B's input ready while lane C's input vld is
// high, an interlock between ports (R13 misuse).
module rdyVldRelayLane #(
    parameter int unsigned LANE = 0,
    parameter bit NO_BACKPRESSURE = 1'b0
) (
    rdy_vld_if.dst in,
    rdy_vld_if.src out,
    input logic [31:0] cyc,
    input logic interlock,
    input clk, rst_n
);
    `include "bfmBenchGen.svh"

    localparam int unsigned W = $bits(in.data);

    logic [31:0] n;
    bit rateOn, rdyFree, badComb;
    string label;

    string s;
    int unsigned gapMode, stallMode, rdyMode;

    initial begin
        n = 32'd256;
        void'($value$plusargs("n=%d", n));
        s = "";
        void'($value$plusargs("gap=%s", s));
        gapMode = benchModeOf(s);
        s = "";
        void'($value$plusargs("stall=%s", s));
        stallMode = benchModeOf(s);
        s = "";
        void'($value$plusargs("rdy_mode=%s", s));
        rdyMode = benchRdyModeOf(s);
        rdyFree = $test$plusargs("delayed");
        rateOn = !$test$plusargs("no_rate") && !rdyFree && gapMode == BENCH_MODE_NONE && stallMode == BENCH_MODE_NONE
                 && rdyMode != BENCH_RDY_DATA;
        badComb = LANE == BENCH_LANE_B && $test$plusargs("bad_comb");
        label = $sformatf("%m");
    end

    `DFFNR_INST(logic [1:0][W-1:0], entries)
    `DFF_INST(logic, wrPtr)
    `DFF_INST(logic, rdPtr)
    `DFF_INST(logic [1:0], count)
    `DFF_INST(logic [31:0], inIdx)
    `DFF_INST(logic [31:0], outIdx)

    logic push, pop;

    always_comb begin
        in.rdy   = count != 2'd2 && !(badComb && interlock);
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
        n_count  = count + 2'(push) - 2'(pop);
        n_inIdx  = push ? inIdx + 32'd1 : inIdx;
        n_outIdx = pop ? outIdx + 32'd1 : outIdx;
    end

    // R3 and R8 on the input pins.
    // Synchronous-reset flops hold their reset value from the second edge in
    // reset, so the R8 check starts there.
    assert property (@(posedge clk) disable iff (!rst_n) (in.vld && !in.rdy) |=> (in.vld && $stable(in.data)))
        else $error("BENCH_ERROR %s R3: vld or data changed before the transfer", label);
    assert property (@(posedge clk) (!rst_n && $past(!rst_n)) |-> !in.vld)
        else $error("BENCH_ERROR %s R8: vld high in reset", label);

    bit ok = 1'b1;
    bit vldAtFall, rdyAtFall;
    bit fellLive = 1'b0;
    logic [W-1:0] dataAtFall;
    logic [W-1:0] dataBits;
    assign dataBits = in.data;

    always @(negedge clk) begin
        vldAtFall  <= in.vld;
        dataAtFall <= in.data;
        rdyAtFall  <= out.rdy;
        fellLive   <= rst_n;
    end

    always @(posedge clk) begin
        if (fellLive && (in.vld != vldAtFall || (in.vld && dataBits != dataAtFall) || (!rdyFree && out.rdy != rdyAtFall)) && ok) begin
            $display("BENCH_ERROR %s R1: a pin changed between the falling edge and clock %0d (vld %b->%b rdy %b->%b)",
                     label, cyc, vldAtFall, in.vld, rdyAtFall, out.rdy);
            ok <= 1'b0;
        end
        if (rst_n && rateOn && inIdx != '0 && inIdx < n && !push && ok) begin
            $display("BENCH_ERROR %s in: no transfer at clock %0d with ideal peers, after %0d transfers", label, cyc, inIdx);
            ok <= 1'b0;
        end
        if (rst_n && rateOn && outIdx != '0 && outIdx < n && !pop && ok) begin
            $display("BENCH_ERROR %s out: no transfer at clock %0d with ideal peers, after %0d transfers", label, cyc, outIdx);
            ok <= 1'b0;
        end
        if (push) begin
            $display("XFER %s.in %0d %h", label, cyc, in.data);
        end
        if (pop) begin
            $display("XFER %s.out %0d %h", label, cyc, out.data);
        end
    end

endmodule: rdyVldRelayLane
