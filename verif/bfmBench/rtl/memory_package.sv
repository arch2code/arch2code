
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE
// GENERATED_CODE_PARAM --project=bfmBench --context=../yaml/memory.yaml
// GENERATED_CODE_BEGIN --template=package --fileMapKey=package_sv
package memory_package;
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
localparam int unsigned ME_LANE_A = 32'h0000_0000;  // Lane A, 37-bit words; carries the oracle and misuse faults
localparam int unsigned ME_LANE_B = 32'h0000_0001;  // Lane B, 130-bit struct words
localparam int unsigned ME_LANES = 32'h0000_0002;  // Lanes in the memory bench
localparam int unsigned ME_DEPTH = 32'h0000_0010;  // Words behind each lane

// types
typedef logic[4-1:0] meAddrT; //Word address, ME_DEPTH words

// enums

// structures
typedef struct packed {
    meAddrT a; //Word address
} meAddrSt;

endpackage : memory_package
// GENERATED_CODE_END
