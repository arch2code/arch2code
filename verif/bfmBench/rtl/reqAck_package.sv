
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE
// GENERATED_CODE_PARAM --project=bfmBench --context=../yaml/reqAck.yaml
// GENERATED_CODE_BEGIN --template=package --fileMapKey=package_sv
package reqAck_package;
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
localparam int unsigned RA_LANE_A = 32'h0000_0000;  // Lane A, 1-bit payload
localparam int unsigned RA_LANE_B = 32'h0000_0001;  // Lane B, 37-bit payload; carries the oracle and misuse faults
localparam int unsigned RA_LANE_C = 32'h0000_0002;  // Lane C, 130-bit payload; its req is the far end of the +bad_comb interlock
localparam int unsigned RA_LANES = 32'h0000_0003;  // Lanes in each req_ack chain

// types

// enums

// structures
endpackage : reqAck_package
// GENERATED_CODE_END
