
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE
// GENERATED_CODE_PARAM --project=bfmBench --context=../yaml/axiTypes.yaml
// GENERATED_CODE_BEGIN --template=package --fileMapKey=package_sv
package axiTypes_package;
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
localparam int unsigned AX_LANE_A = 32'h0000_0000;  // Lane A, 32-bit address and data; ID and USER unbound
localparam int unsigned AX_LANE_B = 32'h0000_0001;  // Lane B, 40-bit address and 128-bit data, 2-bit ID and USER bound; carries the oracle and misuse faults
localparam int unsigned AX_LANES = 32'h0000_0002;  // Lanes in each AXI chain

// types
typedef logic[32-1:0] axiAddr32T; //Lane A byte address
typedef logic[40-1:0] axiAddr40T; //Lane B byte address
typedef logic[32-1:0] axiWord32T; //Lane A data
typedef logic[4-1:0] axiStrb4T; //Lane A write strobes
typedef logic[16-1:0] axiStrb16T; //Lane B write strobes
typedef logic[2-1:0] axiIdB2T; //Lane B transaction ID
typedef logic[3-1:0] axiUser3T; //A 3-bit USER sideband
typedef logic[5-1:0] axiUser5T; //A 5-bit USER sideband

// enums

// structures
typedef struct packed {
    axiAddr32T addr; //Byte address
} axiAddrASt;

typedef struct packed {
    axiAddr40T addr; //Byte address
} axiAddrBSt;

typedef struct packed {
    axiWord32T d; //Data
} axiDataASt;

typedef struct packed {
    benchBit64T hi; //Bits 127:64
    benchBit64T lo; //Bits 63:0
} axiDataBSt;

typedef struct packed {
    axiStrb4T s; //Strobes
} axiStrbASt;

typedef struct packed {
    axiStrb16T s; //Strobes
} axiStrbBSt;

typedef struct packed {
    axiUser3T u; //USER
} axiUser3St;

typedef struct packed {
    axiUser5T u; //USER
} axiUser5St;

endpackage : axiTypes_package
// GENERATED_CODE_END
