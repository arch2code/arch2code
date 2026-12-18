
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE
// GENERATED_CODE_PARAM --project=bfmBench --context=../yaml/externalReg.yaml
// GENERATED_CODE_BEGIN --template=package --fileMapKey=package_sv
package externalReg_package;
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
localparam int unsigned ER_LANE_A = 32'h0000_0000;  // Lane A, 37-bit register; carries the oracle and misuse faults
localparam int unsigned ER_LANE_B = 32'h0000_0001;  // Lane B, 130-bit struct register
localparam int unsigned ER_LANES = 32'h0000_0002;  // Lanes in the external_reg bench

// types

// enums

// structures
endpackage : externalReg_package
// GENERATED_CODE_END
