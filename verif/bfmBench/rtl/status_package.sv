
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE
// GENERATED_CODE_PARAM --project=bfmBench --context=../yaml/status.yaml
// GENERATED_CODE_BEGIN --template=package --fileMapKey=package_sv
package status_package;
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
localparam int unsigned ST_LANE_A = 32'h0000_0000;  // Lane A, 37-bit value; carries the oracle and misuse faults
localparam int unsigned ST_LANE_B = 32'h0000_0001;  // Lane B, 1-bit value
localparam int unsigned ST_LANE_C = 32'h0000_0002;  // Lane C, 130-bit struct value
localparam int unsigned ST_LANES = 32'h0000_0003;  // Lanes in the status bench

// types

// enums

// structures
endpackage : status_package
// GENERATED_CODE_END
