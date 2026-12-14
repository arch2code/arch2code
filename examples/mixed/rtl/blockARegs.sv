// GENERATED_CODE_PARAM --block=blockARegs
// GENERATED_CODE_BEGIN --template=moduleRegs
module blockARegs
    // Generated Import package statement(s)
    import mixedInclude_package::*;
    import mixed_package::*;
    #(
        parameter bit APB_READY_1WS = 0
    )
    (
        a2c_apb_if.dst apbReg,
        a2c_status_if.dst roA,
        a2c_memory_if.src blockATableLocal,
        a2c_memory_if.src blockATable37Bit,
        input clk,
        input rst_n
    );

    apbAddrSt apb_addr;
    assign apb_addr = apbAddrSt'(apbReg.paddr) & 32'hff;
    // Register/memory address offsets for decode documentation
    localparam int unsigned REG_BLOCKA_BLOCKATABLE37BIT = 32'h00000000; // Local 37-bit memory register - serviced directly by blockA with 8-byte stride
    localparam int unsigned REG_BLOCKA_BLOCKATABLE37BIT_SIZE = 32'h00000050; // Decode range size
    localparam int unsigned REG_BLOCKA_BLOCKATABLELOCAL = 32'h00000080; // Local memory register - serviced directly by blockA
    localparam int unsigned REG_BLOCKA_BLOCKATABLELOCAL_SIZE = 32'h00000028; // Decode range size
    localparam int unsigned REG_BLOCKA_ROA = 32'h000000c0; // A Read Only register

    aRegSt roA_reg;
    assign roA_reg = roA.data;

    // blockATableLocal
    aRegSt nxt_blockATableLocal_data, blockATableLocal_data;
    bSizeSt blockATableLocal_addr;

    logic blockATableLocal_update_0;
    logic nxt_blockATableLocal_rd_enable, blockATableLocal_rd_enable, blockATableLocal_rd_capture;
    logic blockATableLocal_wr_enable;

    `DFF_DOM(clk, rst_n, blockATableLocal_addr, bSizeSt'((apb_addr - REG_BLOCKA_BLOCKATABLELOCAL) >> 2))
    `DFF_DOM(clk, rst_n, blockATableLocal_wr_enable, blockATableLocal_update_0)
    `DFF_DOM(clk, rst_n, blockATableLocal_rd_enable, nxt_blockATableLocal_rd_enable)
    `DFF_DOM(clk, rst_n, blockATableLocal_rd_capture, blockATableLocal_rd_enable)

    `DFFEN_DOM(clk, rst_n, blockATableLocal_data[6:0], nxt_blockATableLocal_data[6:0], blockATableLocal_update_0)

    assign blockATableLocal.enable      = blockATableLocal_rd_enable | blockATableLocal_wr_enable;
    assign blockATableLocal.wr_en       = blockATableLocal_wr_enable;
    assign blockATableLocal.addr        = blockATableLocal_addr;
    assign blockATableLocal.write_data  = blockATableLocal_data;

    // blockATable37Bit
    test37BitRegSt nxt_blockATable37Bit_data, blockATable37Bit_data;
    bSizeSt blockATable37Bit_addr;

    logic blockATable37Bit_update_0;
    logic blockATable37Bit_update_1;
    logic nxt_blockATable37Bit_rd_enable, blockATable37Bit_rd_enable, blockATable37Bit_rd_capture;
    logic blockATable37Bit_wr_enable;

    `DFF_DOM(clk, rst_n, blockATable37Bit_addr, bSizeSt'((apb_addr - REG_BLOCKA_BLOCKATABLE37BIT) >> 3))
    `DFF_DOM(clk, rst_n, blockATable37Bit_wr_enable, blockATable37Bit_update_1)
    `DFF_DOM(clk, rst_n, blockATable37Bit_rd_enable, nxt_blockATable37Bit_rd_enable)
    `DFF_DOM(clk, rst_n, blockATable37Bit_rd_capture, blockATable37Bit_rd_enable)

    `DFFEN_DOM(clk, rst_n, blockATable37Bit_data[31:0], nxt_blockATable37Bit_data[31:0], blockATable37Bit_update_0)
    `DFFEN_DOM(clk, rst_n, blockATable37Bit_data[36:32], nxt_blockATable37Bit_data[36:32], blockATable37Bit_update_1)

    assign blockATable37Bit.enable      = blockATable37Bit_rd_enable | blockATable37Bit_wr_enable;
    assign blockATable37Bit.wr_en       = blockATable37Bit_wr_enable;
    assign blockATable37Bit.addr        = blockATable37Bit_addr;
    assign blockATable37Bit.write_data  = blockATable37Bit_data;

    logic wr_select;
    logic rd_select;
    assign wr_select = apbReg.psel & apbReg.penable & apbReg.pwrite & rst_n;
    assign rd_select = apbReg.psel & apbReg.penable & !apbReg.pwrite & rst_n;

    logic nxt_wr_ready, wr_ready;
    always_comb begin
        nxt_wr_ready = 1'b0;
        blockATableLocal_update_0 = 1'b0;
        nxt_blockATableLocal_data = blockATableLocal_data;
        blockATable37Bit_update_0 = 1'b0;
        blockATable37Bit_update_1 = 1'b0;
        nxt_blockATable37Bit_data = blockATable37Bit_data;
        if (wr_select) begin
            case (apb_addr) inside
                [REG_BLOCKA_BLOCKATABLELOCAL:REG_BLOCKA_BLOCKATABLELOCAL + REG_BLOCKA_BLOCKATABLELOCAL_SIZE - 32'd4]: begin
                    case (2'(apb_addr - REG_BLOCKA_BLOCKATABLELOCAL))
                        2'h0: begin
                            blockATableLocal_update_0 = 1'b1;
                            nxt_blockATableLocal_data[6:0] = apbReg.pwdata[6:0];
                        end
                        default: ;
                    endcase
                end
                [REG_BLOCKA_BLOCKATABLE37BIT:REG_BLOCKA_BLOCKATABLE37BIT + REG_BLOCKA_BLOCKATABLE37BIT_SIZE - 32'd4]: begin
                    case (3'(apb_addr - REG_BLOCKA_BLOCKATABLE37BIT))
                        3'h0: begin
                            blockATable37Bit_update_0 = 1'b1;
                            nxt_blockATable37Bit_data[31:0] = apbReg.pwdata[31:0];
                        end
                        3'h4: begin
                            blockATable37Bit_update_1 = 1'b1;
                            nxt_blockATable37Bit_data[36:32] = apbReg.pwdata[4:0];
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
        nxt_blockATableLocal_rd_enable = 1'b0;
        nxt_blockATable37Bit_rd_enable = 1'b0;
        if (rd_select) begin
            case (apb_addr) inside
                REG_BLOCKA_ROA : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(roA_reg[6:0]);
                end
                [REG_BLOCKA_BLOCKATABLELOCAL:REG_BLOCKA_BLOCKATABLELOCAL + REG_BLOCKA_BLOCKATABLELOCAL_SIZE - 32'd4]: begin
                    case (2'(apb_addr - REG_BLOCKA_BLOCKATABLELOCAL))
                        2'h0: begin
                            if (blockATableLocal_rd_capture) begin
                                nxt_rd_ready = 1'b1;
                                nxt_rd_data = apbDataSt'(blockATableLocal.read_data[6:0]);
                            end
                        end
                        default: begin
                            nxt_rd_ready = 1'b1;
                            nxt_rd_data = '0;
                        end
                    endcase
                    nxt_blockATableLocal_rd_enable = (2'(apb_addr - REG_BLOCKA_BLOCKATABLELOCAL) inside {2'h0}) & ~blockATableLocal_rd_capture;
                end
                [REG_BLOCKA_BLOCKATABLE37BIT:REG_BLOCKA_BLOCKATABLE37BIT + REG_BLOCKA_BLOCKATABLE37BIT_SIZE - 32'd4]: begin
                    case (3'(apb_addr - REG_BLOCKA_BLOCKATABLE37BIT))
                        3'h0: begin
                            if (blockATable37Bit_rd_capture) begin
                                nxt_rd_ready = 1'b1;
                                nxt_rd_data = apbDataSt'(blockATable37Bit.read_data[31:0]);
                            end
                        end
                        3'h4: begin
                            if (blockATable37Bit_rd_capture) begin
                                nxt_rd_ready = 1'b1;
                                nxt_rd_data = apbDataSt'(blockATable37Bit.read_data[36:32]);
                            end
                        end
                        default: begin
                            nxt_rd_ready = 1'b1;
                            nxt_rd_data = '0;
                        end
                    endcase
                    nxt_blockATable37Bit_rd_enable = (3'(apb_addr - REG_BLOCKA_BLOCKATABLE37BIT) inside {3'h0, 3'h4}) & ~blockATable37Bit_rd_capture;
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
