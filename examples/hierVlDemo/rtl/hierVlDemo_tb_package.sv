
// 
// GENERATED_CODE_PARAM --project=hierVlDemo --context=../../yaml/hierVlDemo_tb.yaml
// GENERATED_CODE_BEGIN --template=package --fileMapKey=package_sv
package hierVlDemo_tb_package;
// Generated Import package statement(s)
import hierVlSharedTypes_package::*;
/* verilator lint_off UNUSEDPARAM */
localparam int unsigned AXIS_T1_FRAME_BEATS = 32'h0000_0400;  // Beats in one axi4str_t1 frame, sent as one burst
localparam int unsigned AXIS_T2_FRAME_BEATS = 32'h0000_1000;  // Beats in one axi4str_t2 frame: each 256-bit t1 beat splits into four 64-bit t2 beats
/* verilator lint_on UNUSEDPARAM */

// types
typedef logic[4-1:0] bv4_t; //Bit Vector 4 bits
typedef logic[8-1:0] bv8_t; //Bit Vector 8 bits
typedef logic[16-1:0] bv16_t; //Bit Vector 16 bits
typedef logic[64-1:0] bv64_t; //Bit Vector 64 bits
typedef logic[256-1:0] bv256_t; //Bit Vector 256 bits

// enums

// structures
typedef struct packed {
    bv256_t data; //
} data_t1_t;

typedef struct packed {
    bv4_t tid; //
} tid_t1_t;

typedef struct packed {
    bv4_t tid; //
} tdest_t1_t;

typedef struct packed {
    bv16_t parity; //
} tuser_t1_t;

typedef struct packed {
    bv64_t data; //
} data_t2_t;

typedef struct packed {
    bv4_t tid; //
} tid_t2_t;

typedef struct packed {
    bv4_t tid; //
} tdest_t2_t;

typedef struct packed {
    bv4_t parity; //
} tuser_t2_t;

endpackage : hierVlDemo_tb_package
// GENERATED_CODE_END
