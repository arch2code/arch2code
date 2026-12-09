
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE
// GENERATED_CODE_PARAM --project=bfmBench --context=../yaml/multicycle.yaml
// GENERATED_CODE_BEGIN --template=package --fileMapKey=package_sv
package multicycle_package;
// Generated Import package statement(s)
import axiTypes_package::*;
import bfmBenchTypes_package::*;
localparam int unsigned MC_LANE_RL = 32'h0000_0000;  // Lane RL, rdy_vld api_list_size
localparam int unsigned MC_LANE_RK = 32'h0000_0001;  // Lane RK, rdy_vld api_list_tracker
localparam int unsigned MC_LANE_SF = 32'h0000_0002;  // Lane SF, axi4_stream fixed_size
localparam int unsigned MC_LANE_SL = 32'h0000_0003;  // Lane SL, axi4_stream api_list_size
localparam int unsigned MC_LANE_SK = 32'h0000_0004;  // Lane SK, axi4_stream api_list_tracker
localparam int unsigned MC_LANE_AF = 32'h0000_0005;  // Lane AF, axi_read fixed_size
localparam int unsigned MC_LANE_AL = 32'h0000_0006;  // Lane AL, axi_read api_list_size
localparam int unsigned MC_LANE_WF = 32'h0000_0007;  // Lane WF, axi_write fixed_size
localparam int unsigned MC_LANE_WL = 32'h0000_0008;  // Lane WL, axi_write api_list_size
localparam int unsigned MC_LANES = 32'h0000_0009;  // Lanes in each multicycle chain
localparam int unsigned MC_RV_BYTES = 32'h0000_0020;  // Largest rdy_vld burst in bytes, four 8-byte beats
localparam int unsigned MC_AS_BEATS = 32'h0000_0004;  // Largest axi4_stream burst in beats, and every fixed_size burst
localparam int unsigned MC_AX_BEATS = 32'h0000_0004;  // Beats in every burst of an AXI fixed_size lane
localparam int unsigned MC_AX_MAX_BEATS = 32'h0000_0100;  // Largest burst of an AXI api_list_size lane
localparam int unsigned MC_ID_BITS = 32'h0000_0004;  // TID and TDEST width
localparam int unsigned MC_AS_FIXED = 32'h0000_0001;  // MC parameter of an RTL axi4_stream lane whose bursts are all MC_AS_BEATS beats, AS_MC_FIXED in rtl/axi4StreamLanes.sv
localparam int unsigned MC_AS_CYCLE = 32'h0000_0002;  // MC parameter of an RTL axi4_stream lane whose bursts follow the cycle 3, 1, 4, 2, AS_MC_CYCLE in rtl/axi4StreamLanes.sv
localparam int unsigned MC_TAGS = 32'h0000_0100;  // Tags in the mcTag tracker, room for 8 per tracker lane of every model
localparam int unsigned MC_TAG_BYTES = 32'h0000_0400;  // Bytes each mcTag tag holds

// types
typedef logic[MC_ID_BITS-1:0] mcBit4T; //TID or TDEST field

// enums

// structures
typedef struct packed {
    mcBit4T id; //TID
} mcIdSt;

typedef struct packed {
    mcBit4T dest; //TDEST
} mcDestSt;

endpackage : multicycle_package
// GENERATED_CODE_END
