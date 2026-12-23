
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE
// GENERATED_CODE_PARAM --project=clkGate --context=../../yaml/clkGate.yaml
// GENERATED_CODE_BEGIN --template=package --fileMapKey=package_sv
package clkGate_package;
localparam int unsigned CLK_GATE_EDGE_BITS = 32'h0000_0020;  // Width of an edge index

// types
typedef logic[CLK_GATE_EDGE_BITS-1:0] clkGateEdgeT; //An edge index of a gated clock's free-running grid
typedef logic[1-1:0] clkGateOnT; //1: the clock runs from the edge on

// enums

// structures
typedef struct packed {
    clkGateEdgeT edge; //First edge the change applies to
    clkGateOnT on; //1: runs, 0: stopped
} clkGateEnSt;

typedef struct packed {
    clkGateEdgeT first; //First edge of the range
    clkGateEdgeT last; //Last edge of the range
} clkGateRangeSt;

typedef struct packed {
    clkGateEdgeT count; //Running edges in the range
} clkGateCountSt;

endpackage : clkGate_package
// GENERATED_CODE_END
