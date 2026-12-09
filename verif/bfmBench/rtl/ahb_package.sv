
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE
// GENERATED_CODE_PARAM --project=bfmBench --context=../yaml/ahb.yaml
// GENERATED_CODE_BEGIN --template=package --fileMapKey=package_sv
package ahb_package;
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
localparam int unsigned AH_LANE_A = 32'h0000_0000;  // Lane A, 12-bit address and 32-bit data
localparam int unsigned AH_LANE_B = 32'h0000_0001;  // Lane B, 16-bit address and 64-bit data; carries the oracle and misuse faults
localparam int unsigned AH_LANES = 32'h0000_0002;  // Lanes in each ahb chain
localparam int unsigned AH_WORDS = 32'h0000_0020;  // Words a subordinate lane keeps, addressed by haddr / bytes per word

// types
typedef logic[12-1:0] ahbAddr12T; //Lane A byte address; bit 11 selects the ERROR range
typedef logic[16-1:0] ahbAddr16T; //Lane B byte address; bit 15 selects the ERROR range
typedef logic[32-1:0] ahbData32T; //Lane A data
typedef logic[64-1:0] ahbData64T; //Lane B data

// enums

// structures
typedef struct packed {
    ahbAddr12T address; //
} ahbLaneAAddrSt;

typedef struct packed {
    ahbAddr16T address; //
} ahbLaneBAddrSt;

typedef struct packed {
    ahbData32T data; //
} ahbLaneADataSt;

typedef struct packed {
    ahbData64T data; //
} ahbLaneBDataSt;

endpackage : ahb_package
// GENERATED_CODE_END
