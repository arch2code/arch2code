
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE
// GENERATED_CODE_PARAM --project=apbDecode --context=apbDecode.yaml
// GENERATED_CODE_BEGIN --template=package --fileMapKey=package_sv
package apbDecode_package;
localparam int unsigned ASIZE = 32'h0000_001D;  // The size of A
localparam int unsigned DWORD = 32'h0000_0020;  // size of a double word
localparam int unsigned REGARR_N = 32'h0000_0004;  // Number of elements of the rwArr and roArr register arrays
localparam int unsigned ROARR_BIAS = 32'h0000_1000;  // Added to each roArr element blockA derives from rwArr
localparam int unsigned MEMORYA_WORDS = 32'h0000_0013;  // Address wordlines for memory A
localparam int unsigned MEMORYA_WORDS_LOG2 = 32'h0000_0005;  // Address wordlines for memory A log2
localparam int unsigned MEMORYA_WIDTH = 32'h0000_003F;  // Bit width of content for memory A, more than 32, less than 64
localparam int unsigned MEMORYB_WORDS = 32'h0000_0015;  // Address wordlines for memory B
localparam int unsigned MEMORYB_WORDS_LOG2 = 32'h0000_0005;  // Address wordlines for memory B log2

// types
typedef logic[37-1:0] thirtySevenBitT; //Used as a thirty seven bit register structure
typedef logic[ASIZE-1:0] aSizeT; //type of width ASIZE
typedef logic[DWORD-1:0] apbAddrT; //for addressing register via APB
typedef logic[DWORD-1:0] apbDataT; //for the data sent or received via APB
typedef logic[MEMORYA_WORDS_LOG2-1:0] aAddrBitsT; //size of memory A address in bits
typedef logic[MEMORYA_WIDTH-1:0] aDataBitsT; //size of memory A data in bits
typedef logic[MEMORYB_WORDS_LOG2-1:0] bAddrBitsT; //size of memory B address in bits
typedef logic[3-1:0] u3T; //three bit integral type
typedef logic[4-1:0] u4T; //four bit integral type
typedef logic[8-1:0] u8T; //Byte integral type
typedef logic[16-1:0] u16T; //sixteen bit integral type
typedef logic[32-1:0] u32T; //thirty two bit integral type
typedef logic[64-1:0] u64T; //sixty four bit integral type

// enums
typedef enum logic[1-1:0] {          //Generated type for addressing top instances
    ADDR_ID_TOP_UBLOCKA = 0, // uBlockA instance address
    ADDR_ID_TOP_UBLOCKB = 1 // uBlockB instance address
} addr_id_top;

// structures
typedef struct packed {
    thirtySevenBitT a; //
} aRegSt;

typedef struct packed {
    u8T fa; //[23:16] - byte 2
    u16T fb; //[15:0] - bytes 0-1
} un0BRegSt;

typedef struct packed {
    u8T fa; //[47:40] - byte 5
    u32T fb; //[39:8] - bytes 1-4
    u8T fc; //[7:0] - byte 0
} un0ARegSt;

typedef struct packed {
    u8T fa; //[31:24] - byte 3
    u16T fb; //[23:8] - bytes 1-2
    u8T fc; //[7:0] - byte 0
} un0ExtRegSt;

typedef struct packed {
    aSizeT index; //
} aSizeRegSt;

typedef struct packed {
    u16T d; //Register array element payload
} arrRegSt;

typedef struct packed {
    u8T hi; //High byte
    logic [3:0] reserved1; //Reserved
    u4T tag; //Tag nibble
    u8T mid; //Middle byte
    logic [4:0] reserved0; //Reserved
    u3T lo; //Low bits
} alignRegSt;

typedef struct packed {
    u16T hi; //[47:32] - word 1
    u16T mid; //[31:16] - word 0
    u16T lo; //[15:0] - word 0
} onceSt;

typedef struct packed {
    u8T hi; //Copy of rwAlign mid
    logic [3:0] rsvd; //Reserved
    u4T lo; //Copy of rwAlign tag
} rsvdRegSt;

typedef struct packed {
    apbAddrT address; //
} apbAddrSt;

typedef struct packed {
    apbDataT data; //
} apbDataSt;

typedef struct packed {
    aAddrBitsT address; //
} aMemAddrSt;

typedef struct packed {
    aDataBitsT data; //
} aMemSt;

typedef struct packed {
    bAddrBitsT address; //
} bMemAddrSt;

typedef struct packed {
    u32T [3-1:0] data; //
} bMemSt;

endpackage : apbDecode_package
// GENERATED_CODE_END
