// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// The bench's seeded payload generator and timing patterns, included inside
// each lane module. model/bfmBenchGen.h is the same payload generator in C++;
// both give the same payload for a seed, lane and transfer index.
//
// Plusargs, read by every lane and by the models:
//   +seed=<n>        generator seed, default 1
//   +n=<n>           transfers per lane, default 256
//   +gap=<mode>      RTL sender idle clocks before each transfer
//   +stall=<mode>    RTL receiver ready pattern, one value per clock
//                    mode: none (default), alt, long or rand
//   +rdy_mode=<m>    RTL receiver ready: reg (the stall pattern, default),
//                    comb (ready follows its own vld, RV1) or data (ready
//                    falls for one clock on a fresh beat whose bit 0 is 0,
//                    so it follows its own data, G18)
//   +no_rate         turns off every clock check: the RTL endpoints' expected
//                    transfer clocks and the models' return points
//   +delayed         for a --delay run: turns off the RTL clock checks, and the
//                    R1 check of a rdy a src BFM drives, which a delayed send
//                    may raise in the low phase (systemc-interfaces.md, "Timed
//                    delays"). The models' return points stay checked.
// Faults, each on one lane: see the lane modules.

localparam int unsigned BENCH_MODE_NONE = 0;
localparam int unsigned BENCH_MODE_ALT  = 1;
localparam int unsigned BENCH_MODE_LONG = 2;
localparam int unsigned BENCH_MODE_RAND = 3;

localparam int unsigned BENCH_RDY_REG  = 0;
localparam int unsigned BENCH_RDY_COMB = 1;
localparam int unsigned BENCH_RDY_DATA = 2;

// Lane B carries the oracle and misuse faults; lane C's vld is the far end
// of the +bad_comb interlock.
localparam int unsigned BENCH_LANE_B = 1;

// splitmix64's finaliser.
function automatic logic [63:0] benchMix(input logic [63:0] x);
    logic [63:0] z;
    z = x + 64'h9E3779B97F4A7C15;
    z = (z ^ (z >> 30)) * 64'hBF58476D1CE4E5B9;
    z = (z ^ (z >> 27)) * 64'h94D049BB133111EB;
    return z ^ (z >> 31);
endfunction

// Bits [64w+63:64w] of transfer k's payload on a lane. Transfer 0 is all
// zeros, transfer 1 all ones, transfers 2 to width+1 walk a one up from bit
// 0, and the rest are random.
function automatic logic [63:0] benchWord(input logic [63:0] seed, input int unsigned lane, input int unsigned width,
                                          input logic [63:0] k, input int unsigned w);
    logic [63:0] bitIdx;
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
    return benchMix(seed ^ (64'(lane) << 56) ^ ((k << 2) | 64'(w)));
endfunction

// Transfer k's payload, 192 bits; the caller cuts it to the lane's width.
function automatic logic [191:0] benchPayload(input logic [63:0] seed, input int unsigned lane, input int unsigned width,
                                              input logic [63:0] k);
    return {benchWord(seed, lane, width, k, 2), benchWord(seed, lane, width, k, 1), benchWord(seed, lane, width, k, 0)};
endfunction

// Idle clocks an RTL sender leaves before transfer k.
function automatic logic [31:0] benchGap(input int unsigned mode, input logic [63:0] seed, input int unsigned lane,
                                         input logic [31:0] k, input logic [31:0] n);
    case (mode)
        BENCH_MODE_ALT:  return (k == 0) ? 32'd0 : 32'd1;
        BENCH_MODE_LONG: return (k == n / 2) ? 32'd16 : 32'd0;
        BENCH_MODE_RAND: return 32'(benchMix(seed ^ 64'h0000_0000_6761_7000 ^ (64'(lane) << 56) ^ 64'(k)) & 64'd3);
        default:         return 32'd0;
    endcase
endfunction

// An RTL receiver's ready pattern on clock c: every other clock, one stall
// of 16 clocks, or high on half the clocks at random.
function automatic logic benchReady(input int unsigned mode, input logic [63:0] seed, input int unsigned lane,
                                    input logic [31:0] c);
    logic [63:0] r;
    r = benchMix(seed ^ 64'h0000_0000_7374_6c00 ^ (64'(lane) << 56) ^ 64'(c));
    case (mode)
        BENCH_MODE_ALT:  return c[0];
        BENCH_MODE_LONG: return !(c >= 32'd16 && c < 32'd32);
        BENCH_MODE_RAND: return r[0];
        default:         return 1'b1;
    endcase
endfunction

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

function automatic int unsigned benchRdyModeOf(input string s);
    if (s == "" || s == "reg") begin
        return BENCH_RDY_REG;
    end
    if (s == "comb") begin
        return BENCH_RDY_COMB;
    end
    if (s == "data") begin
        return BENCH_RDY_DATA;
    end
    $fatal(1, "bench: unknown rdy_mode '%s'", s);
    return BENCH_RDY_REG;
endfunction
