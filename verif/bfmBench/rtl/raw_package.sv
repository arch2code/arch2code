
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE
// GENERATED_CODE_PARAM --project=bfmBench --context=../yaml/raw.yaml
// GENERATED_CODE_BEGIN --template=package --fileMapKey=package_sv
package raw_package;
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
localparam int unsigned RW_LANE_A = 32'h0000_0000;  // Lane A, 37-bit word; carries the oracle and misuse faults
localparam int unsigned RW_LANE_B = 32'h0000_0001;  // Lane B, 1-bit word
localparam int unsigned RW_LANE_C = 32'h0000_0002;  // Lane C, 130-bit struct word
localparam int unsigned RW_LANES = 32'h0000_0003;  // Lanes in the raw bench

// types

// enums

// structures
endpackage : raw_package
// GENERATED_CODE_END
