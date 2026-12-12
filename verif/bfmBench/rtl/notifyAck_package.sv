
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE
// GENERATED_CODE_PARAM --project=bfmBench --context=../yaml/notifyAck.yaml
// GENERATED_CODE_BEGIN --template=package --fileMapKey=package_sv
package notifyAck_package;
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
localparam int unsigned NA_LANE_A = 32'h0000_0000;  // Lane A
localparam int unsigned NA_LANE_B = 32'h0000_0001;  // Lane B; carries the oracle and misuse faults
localparam int unsigned NA_LANE_C = 32'h0000_0002;  // Lane C; its notify is the far end of the +bad_comb interlock
localparam int unsigned NA_LANES = 32'h0000_0003;  // Lanes in each notify_ack chain

// types

// enums

// structures
endpackage : notifyAck_package
// GENERATED_CODE_END
