
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE
// GENERATED_CODE_PARAM --project=bfmBench --context=../yaml/apb.yaml
// GENERATED_CODE_BEGIN --template=package --fileMapKey=package_sv
package apb_package;
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
localparam int unsigned AP_LANE_A = 32'h0000_0000;  // Lane A, 8-bit address and 32-bit data
localparam int unsigned AP_LANE_B = 32'h0000_0001;  // Lane B, 12-bit address and 37-bit data; carries the oracle and misuse faults
localparam int unsigned AP_LANES = 32'h0000_0002;  // Lanes in each apb chain
localparam int unsigned AP_WORDS = 32'h0000_0010;  // Words a completer lane keeps, addressed by paddr[5:2]

// types
typedef logic[8-1:0] apbAddr8T; //Lane A byte address; bit 7 selects the PSLVERR range
typedef logic[12-1:0] apbAddr12T; //Lane B byte address; bit 11 selects the PSLVERR range
typedef logic[32-1:0] apbData32T; //Lane A data

// enums

// structures
typedef struct packed {
    apbAddr8T address; //
} apbAddr8St;

typedef struct packed {
    apbAddr12T address; //
} apbAddr12St;

typedef struct packed {
    apbData32T data; //
} apbData32St;

typedef struct packed {
    benchBit37T data; //
} apbData37St;

endpackage : apb_package
// GENERATED_CODE_END
