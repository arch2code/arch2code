
//
// GENERATED_CODE_PARAM --project=vlFallSkip --context=../../yaml/vfs.yaml
// GENERATED_CODE_BEGIN --template=package --fileMapKey=package_sv
package vfs_package;
localparam int unsigned VFS_BEATS = 32'h0000_0040;  // Beats each source sends and each sink takes

// types
typedef logic[8-1:0] vfsByteT; //Data byte
typedef logic[1-1:0] vfsBitT; //One-bit level

// enums

// structures
typedef struct packed {
    vfsByteT val; //Sample the source sends
} vfsInSt;

typedef struct packed {
    vfsByteT cnt; //Beats the leaf has sent before this one
    vfsByteT a; //First clock-dependent value the leaf samples
    vfsByteT b; //Second clock-dependent value the leaf samples
} vfsOutSt;

typedef struct packed {
    vfsBitT lvl; //Level the leaf drives from its clock logic
} vfsLvlSt;

endpackage : vfs_package
// GENERATED_CODE_END
