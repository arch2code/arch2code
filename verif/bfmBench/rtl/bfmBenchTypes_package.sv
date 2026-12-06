
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE
// GENERATED_CODE_PARAM --project=bfmBench --context=../yaml/bfmBenchTypes.yaml
// GENERATED_CODE_BEGIN --template=package --fileMapKey=package_sv
package bfmBenchTypes_package;

// types
typedef logic[1-1:0] benchBit1T; //1-bit payload field
typedef logic[2-1:0] benchBit2T; //2-bit payload field
typedef logic[37-1:0] benchBit37T; //37-bit payload field, wider than a 32-bit word
typedef logic[64-1:0] benchBit64T; //64-bit payload field
typedef logic[32-1:0] benchCountT; //Transfer count in a done report

// enums

// structures
typedef struct packed {
    benchBit1T d; //1-bit payload
} pay1St;

typedef struct packed {
    benchBit37T d; //37-bit payload
} pay37St;

typedef struct packed {
    benchBit2T hi; //Bits 129:128
    benchBit64T mid; //Bits 127:64
    benchBit64T lo; //Bits 63:0
} pay130St;

typedef struct packed {
    benchBit1T pass; //1 when every check of the endpoint passed
    benchCountT xfers; //Transfers the endpoint made, over all its lanes
} doneSt;

endpackage : bfmBenchTypes_package
// GENERATED_CODE_END
