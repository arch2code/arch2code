// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// The part of the bench every interface type shares, included inside each
// lane module: the seeded payload generator, the timing patterns and the run
// options. model/bfmBenchShared.h is the same in C++; both give the same
// payload for a seed, stream, ID and transfer index.
//
// Plusargs. +bench=<name> selects one bench; every other bench sends nothing
// and reports done at once, and the options below apply to the selected bench
// only.
//   +seed=<n>         generator seed, decimal or 0x hex, default 1
//   +n=<n>            transfers per lane, default BENCH_N_DEFAULT
//   +gap=<mode>       RTL sender idle clocks before each transfer
//   +relay_stall=<m>  RTL relay input ready pattern, one value per clock
//   +stall=<mode>     RTL receiver ready pattern, one value per clock
//                     mode: none (default), alt, long or rand
//   +rdy_mode=<m>     how an RTL relay or receiver drives ready; per type
//   +ack_mode=<m>     ack types: registered (default) or same-clock ack
//                     from an RTL relay or receiver; +out_same tells an RTL
//                     relay its output's peer acks in the request's clock.
//                     See verif/bfmBench/rtl/ackLanes.sv
//   +rcv_first=<n>    the clock of an RTL receiver's first transfer with
//                     ideal peers, default BENCH_FIRST_CLOCK; set per
//                     topology, since each hop adds a clock
//   +snd_first=<n>    the first clock an RTL sender's peer can take a
//                     request, default BENCH_FIRST_CLOCK; a pop_ack relay
//                     that has popped nothing yet cannot answer
//   +no_rate          turns off every clock check
//   +delayed          for a --delay run, which the voter checks: turns off
//                     the exact-clock checks, and lets a ready a BFM drives
//                     for a model's read rise in the low phase: rdy_vld rdy,
//                     and the AXI readies, RREADY and BREADY included
//                     (systemc-interfaces, "Ports that face HDL"). A ready may
//                     still not fall there.
// Faults: see each type's lane modules.
//
// The plusargs and the string bench name are simulation-only. Under
// SYNTHESIS a lane takes BENCH_CFG_SYNTH, the options a selected bench gets
// with no plusargs, and every fault is off.

localparam int unsigned BENCH_MODE_NONE = 0;
localparam int unsigned BENCH_MODE_ALT  = 1;
localparam int unsigned BENCH_MODE_LONG = 2;
localparam int unsigned BENCH_MODE_RAND = 3;

typedef struct {
    bit selected;
    benchBit64T seed;
    benchCountT n;
    benchCountT faultAt;
    benchCountT rcvFirst;
    benchCountT sndFirst;
    int unsigned gap;
    int unsigned relayStall;
    int unsigned stall;
`ifndef SYNTHESIS
    string rdyMode;
`endif
    bit rateOn;
    bit delayed;
} benchCfgT;

// splitmix64's finaliser.
function automatic benchBit64T benchMix(input benchBit64T x);
    benchBit64T z;
    z = x + 64'h9E3779B97F4A7C15;
    z = (z ^ (z >> 30)) * 64'hBF58476D1CE4E5B9;
    z = (z ^ (z >> 27)) * 64'h94D049BB133111EB;
    return z ^ (z >> 31);
endfunction

// Bits [64w+63:64w] of transfer k's payload on one stream and ID. Transfer 0
// is all zeros, transfer 1 all ones, transfers 2 to width+1 walk a one up
// from bit 0, and the rest are random.
function automatic benchBit64T benchWord(input benchBit64T seed, input int unsigned stream, input int unsigned id,
                                         input int unsigned width, input benchBit64T k, input int unsigned w);
    benchBit64T bitIdx;
    if (k == 64'd0) begin
        return '0;
    end
    if (k == 64'd1) begin
        return '1;
    end
    if (k < 64'(width) + 64'd2) begin
        bitIdx = k - 64'd2;
        return (bitIdx[63:6] == 58'(w)) ? (64'd1 << bitIdx[5:0]) : '0;
    end
    return benchMix(seed ^ (64'(stream) << 56) ^ (64'(id) << 40) ^ ((k << 2) | 64'(w)));
endfunction

// Transfer k's payload, 192 bits; the caller cuts it to the port's width.
function automatic logic [191:0] benchPayload(input benchBit64T seed, input int unsigned stream, input int unsigned id,
                                              input int unsigned width, input benchBit64T k);
    return {benchWord(seed, stream, id, width, k, 2), benchWord(seed, stream, id, width, k, 1),
            benchWord(seed, stream, id, width, k, 0)};
endfunction

// Idle clocks an RTL sender leaves before transfer k.
function automatic benchCountT benchGap(input int unsigned mode, input benchBit64T seed, input int unsigned stream,
                                        input benchCountT k, input benchCountT n);
    case (mode)
        BENCH_MODE_ALT:  return (k == 0) ? 32'd0 : 32'd1;
        BENCH_MODE_LONG: return (k == n / 2) ? benchCountT'(BENCH_LONG_CLOCKS) : 32'd0;
        BENCH_MODE_RAND: return 32'(benchMix(seed ^ 64'h0000_0000_6761_7000 ^ (64'(stream) << 56) ^ 64'(k)) & 64'd3);
        default:         return 32'd0;
    endcase
endfunction

// A ready pattern's value on clock c: every other clock, one stall of
// BENCH_LONG_CLOCKS clocks, or high on half the clocks at random.
function automatic logic benchReady(input int unsigned mode, input benchBit64T seed, input int unsigned stream,
                                    input benchCountT c);
    benchBit64T r;
    r = benchMix(seed ^ 64'h0000_0000_7374_6c00 ^ (64'(stream) << 56) ^ 64'(c));
    case (mode)
        BENCH_MODE_ALT:  return c[0];
        BENCH_MODE_LONG: return !(c >= benchCountT'(BENCH_LONG_CLOCKS) && c < benchCountT'(2 * BENCH_LONG_CLOCKS));
        BENCH_MODE_RAND: return r[0];
        default:         return 1'b1;
    endcase
endfunction

`ifndef SYNTHESIS
// a for c, b otherwise. A ?: between two string literals is a packed vector
// on VCS, so the checks' messages pick their words here.
function automatic string benchStr(input bit c, input string a, input string b);
    if (c) begin
        return a;
    end
    return b;
endfunction

// The fail action of every SVA check in a lane. model/benchVote.h logs
// "BENCH_ERROR <msg>", fails the run and stops it, so the first failure ends
// the run the same way on Verilator and Xcelium, the two simulators the rows
// run on. A $error leaves the stop to the simulator: Verilator stops, Xcelium
// runs on.
import "DPI-C" function void benchAssertFail(input string msg);

function automatic int unsigned benchModeOf(input string s);
    if (s == "" || s == "none") begin
        return BENCH_MODE_NONE;
    end
    if (s == "alt") begin
        return BENCH_MODE_ALT;
    end
    if (s == "long") begin
        return BENCH_MODE_LONG;
    end
    if (s == "rand") begin
        return BENCH_MODE_RAND;
    end
    $fatal(1, "bench: unknown pattern mode '%s'", s);
    return BENCH_MODE_NONE;
endfunction

function automatic bit benchSelected(input string bench);
    string s;
    s = "";
    void'($value$plusargs("bench=%s", s));
    return s == bench;
endfunction

// The run options as the bench named BENCH sees them. An unselected bench
// gets the defaults and sends nothing.
function automatic benchCfgT benchConfig(input string bench);
    benchCfgT c;
    string s;
    c.selected = benchSelected(bench);
    c.seed = 64'd1;
    c.n = benchCountT'(BENCH_N_DEFAULT);
    c.rcvFirst = benchCountT'(BENCH_FIRST_CLOCK);
    c.sndFirst = benchCountT'(BENCH_FIRST_CLOCK);
    c.gap = BENCH_MODE_NONE;
    c.relayStall = BENCH_MODE_NONE;
    c.stall = BENCH_MODE_NONE;
    c.rdyMode = "";
    c.rateOn = 1'b0;
    c.delayed = 1'b0;
    if (c.selected) begin
        // Decimal, or hex after 0x as the launcher's random seeds are; the
        // models read it the same way.
        s = "";
        void'($value$plusargs("seed=%s", s));
        if (s.len() > 2 && s.substr(0, 1) == "0x") begin
            void'($sscanf(s.substr(2, s.len() - 1), "%h", c.seed));
        end else if (s.len() > 0) begin
            void'($sscanf(s, "%d", c.seed));
        end
        void'($value$plusargs("n=%d", c.n));
        void'($value$plusargs("rcv_first=%d", c.rcvFirst));
        void'($value$plusargs("snd_first=%d", c.sndFirst));
        if (c.sndFirst < benchCountT'(BENCH_FIRST_CLOCK)) begin
            $fatal(1, "BENCH_ERROR %s: +snd_first=%0d is below the first clock out of reset, %0d", bench, c.sndFirst,
                   BENCH_FIRST_CLOCK);
        end
        s = "";
        void'($value$plusargs("gap=%s", s));
        c.gap = benchModeOf(s);
        s = "";
        void'($value$plusargs("relay_stall=%s", s));
        c.relayStall = benchModeOf(s);
        s = "";
        void'($value$plusargs("stall=%s", s));
        c.stall = benchModeOf(s);
        void'($value$plusargs("rdy_mode=%s", c.rdyMode));
        c.delayed = $test$plusargs("delayed");
        // The exact-clock rule: each check also needs the patterns on its
        // path to be ones it can follow, which the lane states.
        c.rateOn = !$test$plusargs("no_rate") && !c.delayed;
    end
    c.faultAt = c.n / 2;
    return c;
endfunction
`else
localparam benchCfgT BENCH_CFG_SYNTH = '{
    selected: 1'b1, seed: 64'd1, n: benchCountT'(BENCH_N_DEFAULT), faultAt: benchCountT'(BENCH_N_DEFAULT / 2),
    rcvFirst: benchCountT'(BENCH_FIRST_CLOCK), sndFirst: benchCountT'(BENCH_FIRST_CLOCK), gap: BENCH_MODE_NONE,
    relayStall: BENCH_MODE_NONE, stall: BENCH_MODE_NONE, rateOn: 1'b1, delayed: 1'b0};
`endif
