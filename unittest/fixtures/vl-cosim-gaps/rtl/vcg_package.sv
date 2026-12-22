
//
// GENERATED_CODE_PARAM --project=vlCosimGaps --context=../../yaml/vcg.yaml
// GENERATED_CODE_BEGIN --template=package --fileMapKey=package_sv
package vcg_package;
localparam int unsigned VCG_BEATS = 32'h0000_0030;  // Beats vcgLvl sends and vcgSnk takes
localparam int unsigned VCG_TAKEN = 32'h0000_00FF;  // Status vcgLvl shows from the edge that takes a beat to its next beat

// types
typedef logic[8-1:0] vcgByteT; //Beat value and status

// enums

// structures
typedef struct packed {
    vcgByteT lvl; //The value of the beat on offer, or VCG_TAKEN
} vcgLvlSt;

typedef struct packed {
    vcgByteT val; //Beat value, 1 to VCG_BEATS
} vcgBeatSt;

endpackage : vcg_package
// GENERATED_CODE_END
