// GENERATED_CODE_PARAM --block=blockB
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: blockB
module blockB
// Generated Import package statement(s)
import apbDecode_package::*;
(
    apb_if.dst apbReg,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module
    status_if #(.data_t(un0BRegSt)) rwUn0B();
    status_if #(.data_t(aSizeRegSt)) roB();
    status_if #(.data_t(alignRegSt)) rwAlign();
    status_if #(.data_t(rsvdRegSt)) roRsvd();
    status_if #(.data_t(un0ExtRegSt)) woB();
    status_if #(.data_t(un0ExtRegSt)) roWoEcho();
    status_if #(.data_t(onceSt)) w1B();
    status_if #(.data_t(un0ExtRegSt)) wo1B();
    status_if #(.data_t(un0ExtRegSt)) roWo1Echo();
    status_if #(.data_t(alignRegSt)) w1Align();
    status_if #(.data_t(arrRegSt)) w1Arr [REGARR_N]();

    // Memory Interfaces
    memory_if #(.data_t(bMemSt), .addr_t(bMemAddrSt)) blockBTable();
    memory_if #(.data_t(bMemSt), .addr_t(bMemAddrSt)) blockBTable_reg();

// Instances
blockBRegs ublockBRegs (
    .apbReg (apbReg),
    .blockBTable (blockBTable_reg),
    .rwUn0B (rwUn0B),
    .roB (roB),
    .rwAlign (rwAlign),
    .roRsvd (roRsvd),
    .woB (woB),
    .roWoEcho (roWoEcho),
    .w1B (w1B),
    .wo1B (wo1B),
    .roWo1Echo (roWo1Echo),
    .w1Align (w1Align),
    .w1Arr (w1Arr),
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

    // roWoEcho and roWo1Echo show firmware the values blockB holds in woB and wo1B, whose reads return 0.
    assign roWoEcho.data = woB.data;
    assign roWo1Echo.data = wo1B.data;

endmodule // blockB
