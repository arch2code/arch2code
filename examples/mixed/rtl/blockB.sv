// GENERATED_CODE_PARAM --block=blockB
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: blockB
module blockB
// Generated Import package statement(s)
import mixedInclude_package::*;
import mixedBlockC_package::*;
import mixed_package::*;
(
    a2c_req_ack_if.dst btod,
    a2c_notify_ack_if.dst startDone,
    a2c_rdy_vld_if.dst dupIf,
    a2c_apb_if.dst apbReg,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module
    a2c_rdy_vld_if #(.data_t(seeSt)) cStuffIf();
    a2c_rdy_vld_if #(.data_t(seeSt)) cStuff1();
    a2c_rdy_vld_if #(.data_t(seeSt)) cStuff2();
    a2c_rdy_vld_if #(.data_t(dSt)) dee0();
    a2c_rdy_vld_if #(.data_t(dSt)) dee1();
    a2c_rdy_vld_if #(.data_t(dSt)) loopDF();
    a2c_rdy_vld_if #(.data_t(dSt)) loopFF();
    a2c_rdy_vld_if #(.data_t(dSt)) loopFD();
    a2c_status_if #(.data_t(dRegSt)) rwD();
    a2c_status_if #(.data_t(bSizeRegSt)) roBsize();
    a2c_memory_if #(.data_t(seeSt), .addr_t(bSizeSt)) blockBTableExt();
    a2c_memory_if #(.data_t(test37BitRegSt), .addr_t(bSizeSt)) blockBTable37Bit();
    a2c_status_if #(.data_t(dRegSt)) rwArr [REGARR_N]();
    a2c_external_reg_if #(.data_t(dRegSt)) extArr [REGARR_N]();
    a2c_external_reg_if #(.data_t(dRegSt)) extFArr [EXTFARR_N]();
    a2c_status_if #(.data_t(dRegSt)) roFArr [EXTFARR_N]();

    // Memory Interfaces
    a2c_memory_if #(.data_t(seeSt), .addr_t(bSizeSt)) blockBTable0();
    a2c_memory_if #(.data_t(seeSt), .addr_t(bSizeSt)) blockBTable0_unused();
    a2c_memory_if #(.data_t(bigSt), .addr_t(bSizeSt)) blockBTable1_port1();
    a2c_memory_if #(.data_t(bigSt), .addr_t(bSizeSt)) blockBTable1_reg();
    a2c_memory_if #(.data_t(seeSt), .addr_t(bSizeSt)) blockBTable2_port1();
    a2c_memory_if #(.data_t(seeSt), .addr_t(bSizeSt)) blockBTable2_port2();
    a2c_memory_if #(.data_t(seeSt), .addr_t(bSizeSt)) blockBTable3_read();
    a2c_memory_if #(.data_t(seeSt), .addr_t(bSizeSt)) blockBTable3_write();
    a2c_memory_if #(.data_t(seeSt), .addr_t(bSizeSt)) blockBTableSP0();
    a2c_memory_if #(.data_t(nestedSt), .addr_t(bSizeSt)) blockBTableSP_bob();

// Instances
blockD uBlockD (
    .btod (btod),
    .blockBTable1 (blockBTable1_port1),
    .blockBTableSP (blockBTableSP_bob),
    .cStuffIf (cStuffIf),
    .dee0 (dee0),
    .dee1 (dee1),
    .outD (loopDF),
    .inD (loopFD),
    .rwD (rwD),
    .roBsize (roBsize),
    .blockBTableExt (blockBTableExt),
    .blockBTable37Bit (blockBTable37Bit),
    .rwArr (rwArr[2]),
    .extArr (extArr),
    .clk (clk),
    .rst_n (rst_n)
);

blockF #(.bob(BOB0), .fred(0)) uBlockF0 (
    .cStuffIf (cStuff1),
    .dStuffIf (dee0),
    .dSin (loopDF),
    .dSout (loopFF),
    .rwD (rwD),
    .rwArr (rwArr),
    .extFArr (extFArr[0]),
    .roFArr (roFArr[0]),
    .clk (clk),
    .rst_n (rst_n)
);

blockF #(.bob(BOB1), .fred(1)) uBlockF1 (
    .cStuffIf (cStuff2),
    .dStuffIf (dee1),
    .dSin (loopFF),
    .dSout (loopFD),
    .rwD (rwD),
    .rwArr (rwArr),
    .extFArr (extFArr[1]),
    .roFArr (roFArr[1]),
    .clk (clk),
    .rst_n (rst_n)
);

threeCs uThreeCs (
    .see0 (cStuffIf),
    .see1 (cStuff1),
    .see2 (cStuff2),
    .clk (clk),
    .rst_n (rst_n)
);

blockBRegs uBlockBRegs (
    .apbReg (apbReg),
    .blockBTable1 (blockBTable1_reg),
    .rwD (rwD),
    .roBsize (roBsize),
    .blockBTableExt (blockBTableExt),
    .blockBTable37Bit (blockBTable37Bit),
    .rwArr (rwArr),
    .extArr (extArr),
    .extFArr (extFArr),
    .roFArr (roFArr),
    .clk (clk),
    .rst_n (rst_n)
);

// Memory Instances
seeSt blockBTable0Mem [BSIZE-1:0];
memory_dp_ext #(.DEPTH(BSIZE), .data_t(seeSt), .PORTA_READ_ONLY(1'b0), .PORTB_WRITE_ONLY(1'b0)) uBlockBTable0 (
    .mem_portA (blockBTable0),
    .mem_portB (blockBTable0_unused),
    .mem (blockBTable0Mem),
    .clk (clk)
);

memory_dp #(.DEPTH(BSIZE), .data_t(bigSt), .PORTA_READ_ONLY(1'b0), .PORTB_WRITE_ONLY(1'b0)) uBlockBTable1 (
    .mem_portA (blockBTable1_port1),
    .mem_portB (blockBTable1_reg),
    .clk (clk)
);

memory_dp #(.DEPTH(BSIZE), .data_t(seeSt), .PORTA_READ_ONLY(1'b0), .PORTB_WRITE_ONLY(1'b0)) uBlockBTable2 (
    .mem_portA (blockBTable2_port1),
    .mem_portB (blockBTable2_port2),
    .clk (clk)
);

memory_dp #(.DEPTH(BSIZE), .data_t(seeSt), .PORTA_READ_ONLY(1'b0), .PORTB_WRITE_ONLY(1'b0)) uBlockBTable3 (
    .mem_portA (blockBTable3_read),
    .mem_portB (blockBTable3_write),
    .clk (clk)
);

memory_sp #(.DEPTH(BSIZE), .data_t(seeSt)) uBlockBTableSP0 (
    .mem_port (blockBTableSP0),
    .clk (clk)
);

memory_sp #(.DEPTH(BSIZE), .data_t(nestedSt)) uBlockBTableSP (
    .mem_port (blockBTableSP_bob),
    .clk (clk)
);

// GENERATED_CODE_END

endmodule: blockB