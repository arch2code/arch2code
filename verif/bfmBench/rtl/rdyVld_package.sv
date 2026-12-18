
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE
// GENERATED_CODE_PARAM --project=bfmBench --context=../yaml/rdyVld.yaml
// GENERATED_CODE_BEGIN --template=package --fileMapKey=package_sv
package rdyVld_package;
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
localparam int unsigned RV_LANE_A = 32'h0000_0000;  // Lane A, 1-bit payload
localparam int unsigned RV_LANE_B = 32'h0000_0001;  // Lane B, 37-bit payload; carries the oracle and misuse faults
localparam int unsigned RV_LANE_C = 32'h0000_0002;  // Lane C, 130-bit payload; its vld is the far end of the +bad_comb interlock
localparam int unsigned RV_LANE_N = 32'h0000_0003;  // Lane N, 37-bit payload, backpressure false
localparam int unsigned RV_LANE_M1 = 32'h0000_0004;  // Lane M1, multicycle, 1-beat bursts
localparam int unsigned RV_LANE_M2 = 32'h0000_0005;  // Lane M2, multicycle, 2-beat bursts
localparam int unsigned RV_LANE_M4 = 32'h0000_0006;  // Lane M4, multicycle, 4-beat bursts
localparam int unsigned RV_LANES = 32'h0000_0007;  // Lanes in each rdy_vld chain
localparam int unsigned RV_STALL_CLOCKS = 32'h0000_0003;  // Clocks the +bad_stall receiver holds lane N's rdy low

// types

// enums

// structures
endpackage : rdyVld_package
// GENERATED_CODE_END
