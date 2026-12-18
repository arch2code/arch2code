// GENERATED_CODE_PARAM --block=blockB
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: blockB
module blockB
// Generated Import package statement(s)
import apbDecode_package::*;
(
    a2c_apb_if.dst apbReg,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module
    a2c_status_if #(.data_t(un0BRegSt)) rwUn0B();
    a2c_status_if #(.data_t(aSizeRegSt)) roB();
    a2c_status_if #(.data_t(alignRegSt)) rwAlign();
    a2c_status_if #(.data_t(rsvdRegSt)) roRsvd();

    // Memory Interfaces
    a2c_memory_if #(.data_t(bMemSt), .addr_t(bMemAddrSt)) blockBTable();
    a2c_memory_if #(.data_t(bMemSt), .addr_t(bMemAddrSt)) blockBTable_reg();

// Instances
blockBRegs ublockBRegs (
    .apbReg (apbReg),
    .blockBTable (blockBTable_reg),
    .rwUn0B (rwUn0B),
    .roB (roB),
    .rwAlign (rwAlign),
    .roRsvd (roRsvd),
    .clk (clk),
    .rst_n (rst_n)
);

// Memory Instances
memory_dp #(.DEPTH(MEMORYB_WORDS), .data_t(bMemSt), .PORTA_READ_ONLY(1'b0), .PORTB_WRITE_ONLY(1'b0)) uBlockBTable (
    .mem_portA (blockBTable),
    .mem_portB (blockBTable_reg),
    .clk (clk)
);

// GENERATED_CODE_END

    assign roB.data = aSizeT'(29'h1b45f720);

    // roRsvd carries rwAlign.mid in hi and rwAlign.tag in lo, so a misplaced field reads back wrong.
    assign roRsvd.data = '{hi: rwAlign.data.mid, rsvd: '0, lo: rwAlign.data.tag};

endmodule // blockB
