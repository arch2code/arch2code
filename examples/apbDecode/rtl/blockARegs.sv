// GENERATED_CODE_PARAM --block=blockARegs
// GENERATED_CODE_BEGIN --template=moduleRegs
module blockARegs
    // Generated Import package statement(s)
    import apbDecode_package::*;
    #(
        parameter bit APB_READY_1WS = 0
    )
    (
        a2c_apb_if.dst apbReg,
        a2c_status_if.dst roA,
        a2c_status_if.src rwUn0A,
        a2c_status_if.dst roUn0A,
        a2c_external_reg_if.src extA,
        a2c_status_if.src rwArr [REGARR_N],
        a2c_status_if.dst roArr [REGARR_N],
        a2c_memory_if.src blockATable0,
        a2c_memory_if.src blockATable1,
        input clk,
        input rst_n
    );

    apbAddrSt apb_addr;
    assign apb_addr = apbAddrSt'(apbReg.paddr) & 32'h3ff;
    // Register/memory address offsets for decode documentation
    localparam int unsigned REG_BLOCKA_BLOCKATABLE0 = 32'h00000000; // Table0 to test memory access from cpu
    localparam int unsigned REG_BLOCKA_BLOCKATABLE0_SIZE = 32'h00000098; // Decode range size
    localparam int unsigned REG_BLOCKA_BLOCKATABLE1 = 32'h00000100; // Table1 to test memory access from cpu
    localparam int unsigned REG_BLOCKA_BLOCKATABLE1_SIZE = 32'h00000098; // Decode range size
    localparam int unsigned REG_BLOCKA_RWARR = 32'h00000200; // A Read Write register array
    localparam int unsigned REG_BLOCKA_RWARR_STRIDE = 32'h00000008; // rwArr element stride
    localparam int unsigned REG_BLOCKA_RWARR_0 = REG_BLOCKA_RWARR + 0 * REG_BLOCKA_RWARR_STRIDE; // rwArr[0]
    localparam int unsigned REG_BLOCKA_RWARR_1 = REG_BLOCKA_RWARR + 1 * REG_BLOCKA_RWARR_STRIDE; // rwArr[1]
    localparam int unsigned REG_BLOCKA_RWARR_2 = REG_BLOCKA_RWARR + 2 * REG_BLOCKA_RWARR_STRIDE; // rwArr[2]
    localparam int unsigned REG_BLOCKA_RWARR_3 = REG_BLOCKA_RWARR + 3 * REG_BLOCKA_RWARR_STRIDE; // rwArr[3]
    localparam int unsigned REG_BLOCKA_ROARR = 32'h00000220; // A Read Only register array
    localparam int unsigned REG_BLOCKA_ROARR_STRIDE = 32'h00000008; // roArr element stride
    localparam int unsigned REG_BLOCKA_ROARR_0 = REG_BLOCKA_ROARR + 0 * REG_BLOCKA_ROARR_STRIDE; // roArr[0]
    localparam int unsigned REG_BLOCKA_ROARR_1 = REG_BLOCKA_ROARR + 1 * REG_BLOCKA_ROARR_STRIDE; // roArr[1]
    localparam int unsigned REG_BLOCKA_ROARR_2 = REG_BLOCKA_ROARR + 2 * REG_BLOCKA_ROARR_STRIDE; // roArr[2]
    localparam int unsigned REG_BLOCKA_ROARR_3 = REG_BLOCKA_ROARR + 3 * REG_BLOCKA_ROARR_STRIDE; // roArr[3]
    localparam int unsigned REG_BLOCKA_ROA = 32'h00000240; // A Read Only register
    localparam int unsigned REG_BLOCKA_RWUN0A = 32'h00000248; // A unaligned Read Write register
    localparam int unsigned REG_BLOCKA_ROUN0A = 32'h00000250; // A unaligned Read Only register
    localparam int unsigned REG_BLOCKA_EXTA = 32'h00000258; // A unaligned Read Only register defined externally

    aRegSt roA_reg;
    assign roA_reg = roA.data;

    un0ARegSt rwUn0A_reg;
    logic rwUn0A_reg_update_0;
    logic rwUn0A_reg_update_1;
    assign rwUn0A.data = rwUn0A_reg;
    `DFFREN_DOM(clk, rst_n, rwUn0A_reg[31:0], apbReg.pwdata[31:0], rwUn0A_reg_update_0, 32'h34abcdef)
    `DFFREN_DOM(clk, rst_n, rwUn0A_reg[47:32], apbReg.pwdata[15:0], rwUn0A_reg_update_1, 16'h00000012)

    un0ARegSt roUn0A_reg;
    assign roUn0A_reg = roUn0A.data;

    un0ExtRegSt extA_reg;
    assign extA_reg = extA.rdata;

    arrRegSt rwArr_0_reg;
    logic rwArr_0_reg_update_0;
    assign rwArr[0].data = rwArr_0_reg;
    `DFFREN_DOM(clk, rst_n, rwArr_0_reg[15:0], apbReg.pwdata[15:0], rwArr_0_reg_update_0, 16'h00000000)

    arrRegSt rwArr_1_reg;
    logic rwArr_1_reg_update_0;
    assign rwArr[1].data = rwArr_1_reg;
    `DFFREN_DOM(clk, rst_n, rwArr_1_reg[15:0], apbReg.pwdata[15:0], rwArr_1_reg_update_0, 16'h00000000)

    arrRegSt rwArr_2_reg;
    logic rwArr_2_reg_update_0;
    assign rwArr[2].data = rwArr_2_reg;
    `DFFREN_DOM(clk, rst_n, rwArr_2_reg[15:0], apbReg.pwdata[15:0], rwArr_2_reg_update_0, 16'h00000000)

    arrRegSt rwArr_3_reg;
    logic rwArr_3_reg_update_0;
    assign rwArr[3].data = rwArr_3_reg;
    `DFFREN_DOM(clk, rst_n, rwArr_3_reg[15:0], apbReg.pwdata[15:0], rwArr_3_reg_update_0, 16'h00000000)

    arrRegSt roArr_0_reg;
    assign roArr_0_reg = roArr[0].data;

    arrRegSt roArr_1_reg;
    assign roArr_1_reg = roArr[1].data;

    arrRegSt roArr_2_reg;
    assign roArr_2_reg = roArr[2].data;

    arrRegSt roArr_3_reg;
    assign roArr_3_reg = roArr[3].data;

    // blockATable0
    aMemSt nxt_blockATable0_data, blockATable0_data;
    aMemAddrSt blockATable0_addr;

    logic blockATable0_update_0;
    logic blockATable0_update_1;
    logic nxt_blockATable0_rd_enable, blockATable0_rd_enable, blockATable0_rd_capture;
    logic blockATable0_wr_enable;

    `DFF_DOM(clk, rst_n, blockATable0_addr, aMemAddrSt'((apb_addr - REG_BLOCKA_BLOCKATABLE0) >> 3))
    `DFF_DOM(clk, rst_n, blockATable0_wr_enable, blockATable0_update_1)
    `DFF_DOM(clk, rst_n, blockATable0_rd_enable, nxt_blockATable0_rd_enable)
    `DFF_DOM(clk, rst_n, blockATable0_rd_capture, blockATable0_rd_enable)

    `DFFEN_DOM(clk, rst_n, blockATable0_data[31:0], nxt_blockATable0_data[31:0], blockATable0_update_0)
    `DFFEN_DOM(clk, rst_n, blockATable0_data[62:32], nxt_blockATable0_data[62:32], blockATable0_update_1)

    assign blockATable0.enable      = blockATable0_rd_enable | blockATable0_wr_enable;
    assign blockATable0.wr_en       = blockATable0_wr_enable;
    assign blockATable0.addr        = blockATable0_addr;
    assign blockATable0.write_data  = blockATable0_data;

    // blockATable1
    aMemSt nxt_blockATable1_data, blockATable1_data;
    aMemAddrSt blockATable1_addr;

    logic blockATable1_update_0;
    logic blockATable1_update_1;
    logic nxt_blockATable1_rd_enable, blockATable1_rd_enable, blockATable1_rd_capture;
    logic blockATable1_wr_enable;

    `DFF_DOM(clk, rst_n, blockATable1_addr, aMemAddrSt'((apb_addr - REG_BLOCKA_BLOCKATABLE1) >> 3))
    `DFF_DOM(clk, rst_n, blockATable1_wr_enable, blockATable1_update_1)
    `DFF_DOM(clk, rst_n, blockATable1_rd_enable, nxt_blockATable1_rd_enable)
    `DFF_DOM(clk, rst_n, blockATable1_rd_capture, blockATable1_rd_enable)

    `DFFEN_DOM(clk, rst_n, blockATable1_data[31:0], nxt_blockATable1_data[31:0], blockATable1_update_0)
    `DFFEN_DOM(clk, rst_n, blockATable1_data[62:32], nxt_blockATable1_data[62:32], blockATable1_update_1)

    assign blockATable1.enable      = blockATable1_rd_enable | blockATable1_wr_enable;
    assign blockATable1.wr_en       = blockATable1_wr_enable;
    assign blockATable1.addr        = blockATable1_addr;
    assign blockATable1.write_data  = blockATable1_data;

    logic wr_select;
    logic rd_select;
    assign wr_select = apbReg.psel & apbReg.penable & apbReg.pwrite & rst_n;
    assign rd_select = apbReg.psel & apbReg.penable & !apbReg.pwrite & rst_n;

    logic nxt_wr_ready, wr_ready;
    always_comb begin
        nxt_wr_ready = 1'b0;
        rwUn0A_reg_update_0 = 1'b0;
        rwUn0A_reg_update_1 = 1'b0;
        extA.write = '0;
        extA.wdata = '0;
        rwArr_0_reg_update_0 = 1'b0;
        rwArr_1_reg_update_0 = 1'b0;
        rwArr_2_reg_update_0 = 1'b0;
        rwArr_3_reg_update_0 = 1'b0;
        blockATable0_update_0 = 1'b0;
        blockATable0_update_1 = 1'b0;
        nxt_blockATable0_data = blockATable0_data;
        blockATable1_update_0 = 1'b0;
        blockATable1_update_1 = 1'b0;
        nxt_blockATable1_data = blockATable1_data;
        if (wr_select) begin
            case (apb_addr) inside
                REG_BLOCKA_RWUN0A : begin
                    rwUn0A_reg_update_0 = 1'b1;
                end
                REG_BLOCKA_RWUN0A + 32'd4 : begin
                    rwUn0A_reg_update_1 = 1'b1;
                end
                REG_BLOCKA_EXTA : begin
                    extA.write = 1;
                    extA.wdata[31:0] = apbReg.pwdata[31:0];
                end
                REG_BLOCKA_RWARR_0 : begin
                    rwArr_0_reg_update_0 = 1'b1;
                end
                REG_BLOCKA_RWARR_1 : begin
                    rwArr_1_reg_update_0 = 1'b1;
                end
                REG_BLOCKA_RWARR_2 : begin
                    rwArr_2_reg_update_0 = 1'b1;
                end
                REG_BLOCKA_RWARR_3 : begin
                    rwArr_3_reg_update_0 = 1'b1;
                end
                [REG_BLOCKA_BLOCKATABLE0:REG_BLOCKA_BLOCKATABLE0 + REG_BLOCKA_BLOCKATABLE0_SIZE - 32'd4]: begin
                    case (3'(apb_addr - REG_BLOCKA_BLOCKATABLE0))
                        3'h0: begin
                            blockATable0_update_0 = 1'b1;
                            nxt_blockATable0_data[31:0] = apbReg.pwdata[31:0];
                        end
                        3'h4: begin
                            blockATable0_update_1 = 1'b1;
                            nxt_blockATable0_data[62:32] = apbReg.pwdata[30:0];
                        end
                        default: ;
                    endcase
                end
                [REG_BLOCKA_BLOCKATABLE1:REG_BLOCKA_BLOCKATABLE1 + REG_BLOCKA_BLOCKATABLE1_SIZE - 32'd4]: begin
                    case (3'(apb_addr - REG_BLOCKA_BLOCKATABLE1))
                        3'h0: begin
                            blockATable1_update_0 = 1'b1;
                            nxt_blockATable1_data[31:0] = apbReg.pwdata[31:0];
                        end
                        3'h4: begin
                            blockATable1_update_1 = 1'b1;
                            nxt_blockATable1_data[62:32] = apbReg.pwdata[30:0];
                        end
                        default: ;
                    endcase
                end
                default: ; // unmapped/ro write: silently ignored (ACK below)
            endcase
            nxt_wr_ready = 1'b1;
        end
    end

    logic nxt_rd_ready, rd_ready;
    apbDataSt nxt_rd_data, rd_data;
    always_comb begin
        nxt_rd_ready = 1'b0;
        nxt_rd_data = '0;
        nxt_blockATable0_rd_enable = 1'b0;
        nxt_blockATable1_rd_enable = 1'b0;
        if (rd_select) begin
            case (apb_addr) inside
                REG_BLOCKA_ROA : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(roA_reg[31:0]);
                end
                REG_BLOCKA_ROA + 32'd4 : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(roA_reg[36:32]);
                end
                REG_BLOCKA_RWUN0A : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(rwUn0A_reg[31:0]);
                end
                REG_BLOCKA_RWUN0A + 32'd4 : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(rwUn0A_reg[47:32]);
                end
                REG_BLOCKA_ROUN0A : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(roUn0A_reg[31:0]);
                end
                REG_BLOCKA_ROUN0A + 32'd4 : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(roUn0A_reg[47:32]);
                end
                REG_BLOCKA_EXTA : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(extA_reg[31:0]);
                end
                REG_BLOCKA_RWARR_0 : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(rwArr_0_reg[15:0]);
                end
                REG_BLOCKA_RWARR_1 : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(rwArr_1_reg[15:0]);
                end
                REG_BLOCKA_RWARR_2 : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(rwArr_2_reg[15:0]);
                end
                REG_BLOCKA_RWARR_3 : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(rwArr_3_reg[15:0]);
                end
                REG_BLOCKA_ROARR_0 : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(roArr_0_reg[15:0]);
                end
                REG_BLOCKA_ROARR_1 : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(roArr_1_reg[15:0]);
                end
                REG_BLOCKA_ROARR_2 : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(roArr_2_reg[15:0]);
                end
                REG_BLOCKA_ROARR_3 : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(roArr_3_reg[15:0]);
                end
                [REG_BLOCKA_BLOCKATABLE0:REG_BLOCKA_BLOCKATABLE0 + REG_BLOCKA_BLOCKATABLE0_SIZE - 32'd4]: begin
                    case (3'(apb_addr - REG_BLOCKA_BLOCKATABLE0))
                        3'h0: begin
                            if (blockATable0_rd_capture) begin
                                nxt_rd_ready = 1'b1;
                                nxt_rd_data = apbDataSt'(blockATable0.read_data[31:0]);
                            end
                        end
                        3'h4: begin
                            if (blockATable0_rd_capture) begin
                                nxt_rd_ready = 1'b1;
                                nxt_rd_data = apbDataSt'(blockATable0.read_data[62:32]);
                            end
                        end
                        default: begin
                            nxt_rd_ready = 1'b1;
                            nxt_rd_data = '0;
                        end
                    endcase
                    nxt_blockATable0_rd_enable = (3'(apb_addr - REG_BLOCKA_BLOCKATABLE0) inside {3'h0, 3'h4}) & ~blockATable0_rd_capture;
                end
                [REG_BLOCKA_BLOCKATABLE1:REG_BLOCKA_BLOCKATABLE1 + REG_BLOCKA_BLOCKATABLE1_SIZE - 32'd4]: begin
                    case (3'(apb_addr - REG_BLOCKA_BLOCKATABLE1))
                        3'h0: begin
                            if (blockATable1_rd_capture) begin
                                nxt_rd_ready = 1'b1;
                                nxt_rd_data = apbDataSt'(blockATable1.read_data[31:0]);
                            end
                        end
                        3'h4: begin
                            if (blockATable1_rd_capture) begin
                                nxt_rd_ready = 1'b1;
                                nxt_rd_data = apbDataSt'(blockATable1.read_data[62:32]);
                            end
                        end
                        default: begin
                            nxt_rd_ready = 1'b1;
                            nxt_rd_data = '0;
                        end
                    endcase
                    nxt_blockATable1_rd_enable = (3'(apb_addr - REG_BLOCKA_BLOCKATABLE1) inside {3'h0, 3'h4}) & ~blockATable1_rd_capture;
                end
                default: begin // unmapped read: ACK with 32'hBADD_C0DE (never stall, never error)
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(32'hBADD_C0DE);
                end
            endcase
        end
    end

    // Update APB ready and read data. Every access completes without
    // error, though the front end may add wait states. Unmapped reads return
    // 32'hBADD_C0DE.
    generate if (APB_READY_1WS)
        begin
            `DFFR_DOM(clk, rst_n, wr_ready,   nxt_wr_ready,   '0)
            `DFFR_DOM(clk, rst_n, rd_ready,   nxt_rd_ready,   '0)
            `DFFR_DOM(clk, rst_n, rd_data,    nxt_rd_data,    '0)
        end else begin
            assign wr_ready   = nxt_wr_ready;
            assign rd_ready   = nxt_rd_ready;
            assign rd_data    = nxt_rd_data;
        end
    endgenerate

    // Update the APB interface
    assign apbReg.prdata  = rd_data;
    assign apbReg.pready  = rd_ready | wr_ready;
    assign apbReg.pslverr = 1'b0;

endmodule : blockARegs
// GENERATED_CODE_END
