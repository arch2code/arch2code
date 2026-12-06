
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE
// GENERATED_CODE_PARAM --project=bfmBench --context=../yaml/axi4Stream.yaml
// GENERATED_CODE_BEGIN --template=package --fileMapKey=package_sv
package axi4Stream_package;
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
localparam int unsigned AS_LANE_A = 32'h0000_0000;  // Lane A, 40-bit TDATA, no TUSER; its TVALID is the far end of the +bad_comb interlock
localparam int unsigned AS_LANE_B = 32'h0000_0001;  // Lane B, 64-bit TDATA with TUSER; carries the oracle and misuse faults
localparam int unsigned AS_LANE_N = 32'h0000_0002;  // Lane N, 64-bit TDATA, no TUSER, backpressure false
localparam int unsigned AS_LANES = 32'h0000_0003;  // Lanes in each axi4_stream chain
localparam int unsigned AS_ID_BITS = 32'h0000_0004;  // TID and TDEST width
localparam int unsigned AS_USER_BITS = 32'h0000_0008;  // TUSER width on lane B
localparam int unsigned AS_DATA_A_BITS = 32'h0000_0028;  // TDATA width on lane A, five bytes

// types
typedef logic[AS_ID_BITS-1:0] asBit4T; //TID or TDEST field
typedef logic[AS_USER_BITS-1:0] asBit8T; //TUSER field
typedef logic[AS_DATA_A_BITS-1:0] asBit40T; //40-bit TDATA field, five bytes

// enums

// structures
typedef struct packed {
    asBit40T d; //40-bit TDATA
} asData40St;

typedef struct packed {
    asBit4T id; //TID
} asIdSt;

typedef struct packed {
    asBit4T dest; //TDEST
} asDestSt;

typedef struct packed {
    asBit8T user; //TUSER
} asUserSt;

endpackage : axi4Stream_package
// GENERATED_CODE_END
