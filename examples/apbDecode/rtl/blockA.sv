// GENERATED_CODE_PARAM --block=blockA
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: blockA
module blockA
// Generated Import package statement(s)
import apbDecode_package::*;
(
    a2c_apb_if.dst apbReg,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module
    a2c_status_if #(.data_t(aRegSt)) roA();
    a2c_status_if #(.data_t(un0ARegSt)) rwUn0A();
    a2c_status_if #(.data_t(un0ARegSt)) roUn0A();
    a2c_external_reg_if #(.data_t(un0ExtRegSt)) extA();
    a2c_status_if #(.data_t(arrRegSt)) rwArr [REGARR_N]();
    a2c_status_if #(.data_t(arrRegSt)) roArr [REGARR_N]();

    // Memory Interfaces
    a2c_memory_if #(.data_t(aMemSt), .addr_t(aMemAddrSt)) blockATable0();
    a2c_memory_if #(.data_t(aMemSt), .addr_t(aMemAddrSt)) blockATable0_reg();
    a2c_memory_if #(.data_t(aMemSt), .addr_t(aMemAddrSt)) blockATableX();
    a2c_memory_if #(.data_t(aMemSt), .addr_t(aMemAddrSt)) blockATableX_unused();
    a2c_memory_if #(.data_t(aMemSt), .addr_t(aMemAddrSt)) blockATable1();
    a2c_memory_if #(.data_t(aMemSt), .addr_t(aMemAddrSt)) blockATable1_reg();

// Instances
blockARegs ublockARegs (
    .apbReg (apbReg),
    .blockATable0 (blockATable0_reg),
    .blockATable1 (blockATable1_reg),
    .roA (roA),
    .rwUn0A (rwUn0A),
    .roUn0A (roUn0A),
    .extA (extA),
    .rwArr (rwArr),
    .roArr (roArr),
    .clk (clk),
    .rst_n (rst_n)
);

// Memory Instances
memory_dp #(.DEPTH(MEMORYA_WORDS), .data_t(aMemSt), .PORTA_READ_ONLY(1'b0), .PORTB_WRITE_ONLY(1'b0)) uBlockATable0 (
    .mem_portA (blockATable0),
    .mem_portB (blockATable0_reg),
    .clk (clk)
);

memory_dp #(.DEPTH(MEMORYA_WORDS), .data_t(aMemSt), .PORTA_READ_ONLY(1'b0), .PORTB_WRITE_ONLY(1'b0)) uBlockATableX (
    .mem_portA (blockATableX),
    .mem_portB (blockATableX_unused),
    .clk (clk)
);

memory_dp #(.DEPTH(MEMORYA_WORDS), .data_t(aMemSt), .PORTA_READ_ONLY(1'b0), .PORTB_WRITE_ONLY(1'b0)) uBlockATable1 (
    .mem_portA (blockATable1),
    .mem_portB (blockATable1_reg),
    .clk (clk)
);

// GENERATED_CODE_END

    assign roA.data.a = 37'h1063686172;

    assign roUn0A.data = rwUn0A.data;

    // blockA owns rwArr and roArr and uses the arrays directly.
    // roArr[i] = rwArr[(i+1) % N] + i + ROARR_BIAS, so a wrong element index shows up in the readback.
    for (genvar gi = 0; gi < REGARR_N; gi++) begin : gen_roArr
        assign roArr[gi].data.d = rwArr[(gi + 1) % REGARR_N].data.d + u16T'(gi) + u16T'(ROARR_BIAS);
    end

    // LocalRegAccess parity: reproduce the model blockA startup thread so the
    // RTL block establishes the same power-up state the model seeds locally.

    // extA local write {fa='a', fb=0x1234, fc='c'}: power-up seed value,
    // then capture subsequent bus write pulses (extA.write) as before.
    localparam un0ExtRegSt EXTA_SEED = '{fa: 8'h61, fb: 16'h1234, fc: 8'h63};
    `DFFR_INST(un0ExtRegSt, extAReg, EXTA_SEED)
    always_comb begin
        n_extAReg = extAReg;
        if (|extA.write) begin
            n_extAReg = extA.wdata;
        end
    end

    assign extA.rdata = extAReg;

    // blockATable1[0x5] = 0x2a782d645e49c378: one-shot local write on port A
    // after power-up, then leave port A idle so a bus (port B) read sees it.
    `DFF_INST(logic, seedDone)
    always_comb begin
        n_seedDone = 1'b1;

        blockATable1.addr       = '0;
        blockATable1.write_data = '0;
        blockATable1.wr_en      = 1'b0;
        blockATable1.enable     = 1'b0;
        if (!seedDone) begin
            blockATable1.addr.address    = aAddrBitsT'(5);
            blockATable1.write_data.data = aDataBitsT'(64'h2a782d645e49c378);
            blockATable1.wr_en           = 1'b1;
            blockATable1.enable          = 1'b1;
        end
    end


endmodule // blockA
