
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE
// GENERATED_CODE_PARAM --project=bfmBenchCommon --context=../yaml/bfmBenchTypes.yaml
// GENERATED_CODE_BEGIN --template=package --fileMapKey=package_sv
package bfmBenchTypes_package;
localparam int unsigned BENCH_N_DEFAULT = 32'h0000_0100;  // Transfers per lane when +n= is not given
localparam int unsigned BENCH_FIRST_CLOCK = 32'h0000_0001;  // Clock count of the first edge out of reset that can transfer
localparam int unsigned BENCH_LONG_CLOCKS = 32'h0000_0010;  // Length of the long gap and the long stall patterns, in clocks
localparam int unsigned BENCH_DRAIN_NS = 32'h0000_01F4;  // Time the voter waits after the last done report, so a beat past the n-th still reaches its receiver

// types
typedef logic[1-1:0] benchBit1T; //1-bit payload field
typedef logic[2-1:0] benchBit2T; //2-bit payload field
typedef logic[37-1:0] benchBit37T; //37-bit payload field, wider than a 32-bit word
typedef logic[64-1:0] benchBit64T; //64-bit payload field, and the generator seed
typedef logic[32-1:0] benchCountT; //Transfer index, clock count or pattern length in the bench RTL

// enums

// structures
typedef struct packed {
    benchBit1T d; //1-bit payload
} pay1St;

typedef struct packed {
    benchBit37T d; //37-bit payload
} pay37St;

typedef struct packed {
    benchBit64T d; //64-bit payload, one beat of a multicycle burst
} pay64St;

typedef struct packed {
    benchBit2T hi; //Bits 129:128
    benchBit64T mid; //Bits 127:64
    benchBit64T lo; //Bits 63:0
} pay130St;

typedef struct packed {
    benchBit1T pass; //1 when every check of the endpoint passed
    benchBit1T ran; //1 when +bench= selected the endpoint's bench; 0 when it reported at once without traffic
} doneSt;

endpackage : bfmBenchTypes_package
// GENERATED_CODE_END
