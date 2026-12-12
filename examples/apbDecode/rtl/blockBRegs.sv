// GENERATED_CODE_PARAM --block=blockBRegs
// GENERATED_CODE_BEGIN --template=moduleRegs
module blockBRegs
    // Generated Import package statement(s)
    import apbDecode_package::*;
    #(
        parameter bit APB_READY_1WS = 0
    )
    (
        apb_if.dst apbReg,
        status_if.src rwUn0B,
        status_if.dst roB,
        status_if.src rwAlign,
        status_if.dst roRsvd,
        status_if.src woB,
        status_if.dst roWoEcho,
        status_if.src w1B,
        status_if.src wo1B,
        status_if.dst roWo1Echo,
        status_if.src w1Align,
        status_if.src w1Arr [REGARR_N],
        memory_if.src blockBTable,
        input clk,
        input rst_n
    );

    apbAddrSt apb_addr;
    assign apb_addr = apbAddrSt'(apbReg.paddr) & 32'h3ff;
    // Register/memory address offsets for decode documentation
    localparam int unsigned REG_BLOCKB_BLOCKBTABLE = 32'h00000000; // Table to test memory access from cpu
    localparam int unsigned REG_BLOCKB_BLOCKBTABLE_SIZE = 32'h00000150; // Decode range size
    localparam int unsigned REG_BLOCKB_W1ARR = 32'h00000200; // A Write Once register array
    localparam int unsigned REG_BLOCKB_W1ARR_STRIDE = 32'h00000008; // w1Arr element stride
    localparam int unsigned REG_BLOCKB_W1ARR_0 = REG_BLOCKB_W1ARR + 0 * REG_BLOCKB_W1ARR_STRIDE; // w1Arr[0]
    localparam int unsigned REG_BLOCKB_W1ARR_1 = REG_BLOCKB_W1ARR + 1 * REG_BLOCKB_W1ARR_STRIDE; // w1Arr[1]
    localparam int unsigned REG_BLOCKB_W1ARR_2 = REG_BLOCKB_W1ARR + 2 * REG_BLOCKB_W1ARR_STRIDE; // w1Arr[2]
    localparam int unsigned REG_BLOCKB_W1ARR_3 = REG_BLOCKB_W1ARR + 3 * REG_BLOCKB_W1ARR_STRIDE; // w1Arr[3]
    localparam int unsigned REG_BLOCKB_RWUN0B = 32'h00000220; // A unaligned three bytes Read Write register
    localparam int unsigned REG_BLOCKB_ROB = 32'h00000228; // A Read Only register
    localparam int unsigned REG_BLOCKB_RWALIGN = 32'h00000230; // A Read Write register whose fields align pads
    localparam int unsigned REG_BLOCKB_RORSVD = 32'h00000238; // A Read Only register with a reserved field, driven from rwAlign
    localparam int unsigned REG_BLOCKB_WOB = 32'h00000240; // A Write Only register; reads return 0
    localparam int unsigned REG_BLOCKB_ROWOECHO = 32'h00000248; // A Read Only register blockB drives from woB
    localparam int unsigned REG_BLOCKB_W1B = 32'h00000250; // A Write Once register wider than the bus; each field takes its first write after reset
    localparam int unsigned REG_BLOCKB_WO1B = 32'h00000258; // A Write Once register whose reads return 0
    localparam int unsigned REG_BLOCKB_ROWO1ECHO = 32'h00000260; // A Read Only register blockB drives from wo1B
    localparam int unsigned REG_BLOCKB_W1ALIGN = 32'h00000268; // A Write Once register whose align padding is Reserved fields, each write-once

    un0BRegSt rwUn0B_reg;
    logic rwUn0B_reg_update_0;
    assign rwUn0B.data = rwUn0B_reg;
    `DFFREN_DOM(clk, rst_n, rwUn0B_reg[23:0], apbReg.pwdata[23:0], rwUn0B_reg_update_0, 24'h00000000)

    aSizeRegSt roB_reg;
    assign roB_reg = roB.data;

    alignRegSt rwAlign_reg;
    logic rwAlign_reg_update_0;
    assign rwAlign.data = rwAlign_reg;
    `DFFREN_DOM(clk, rst_n, rwAlign_reg[31:0], apbReg.pwdata[31:0], rwAlign_reg_update_0, 32'h00000000)

    rsvdRegSt roRsvd_reg;
    assign roRsvd_reg = roRsvd.data;

    un0ExtRegSt woB_reg;
    logic woB_reg_update_0;
    assign woB.data = woB_reg;
    `DFFREN_DOM(clk, rst_n, woB_reg[31:0], apbReg.pwdata[31:0], woB_reg_update_0, 32'h00000000)

    un0ExtRegSt roWoEcho_reg;
    assign roWoEcho_reg = roWoEcho.data;

    onceSt w1B_reg;
    logic w1B_reg_update_0;
    logic w1B_reg_written_1; // write-once: field mid written since reset
    logic w1B_reg_written_2; // write-once: field lo written since reset
    logic w1B_reg_update_1;
    logic w1B_reg_written_0; // write-once: field hi written since reset
    assign w1B.data = w1B_reg;
    `DFF_DOM(clk, rst_n, w1B_reg_written_1, w1B_reg_written_1 | w1B_reg_update_0)
    `DFFREN_DOM(clk, rst_n, w1B_reg[31:16], apbReg.pwdata[31:16], w1B_reg_update_0 & ~w1B_reg_written_1, 16'h0000a5a5)
    `DFF_DOM(clk, rst_n, w1B_reg_written_2, w1B_reg_written_2 | w1B_reg_update_0)
    `DFFREN_DOM(clk, rst_n, w1B_reg[15:0], apbReg.pwdata[15:0], w1B_reg_update_0 & ~w1B_reg_written_2, 16'h0000a5a5)
    `DFF_DOM(clk, rst_n, w1B_reg_written_0, w1B_reg_written_0 | w1B_reg_update_1)
    `DFFREN_DOM(clk, rst_n, w1B_reg[47:32], apbReg.pwdata[15:0], w1B_reg_update_1 & ~w1B_reg_written_0, 16'h00000000)

    un0ExtRegSt wo1B_reg;
    logic wo1B_reg_update_0;
    logic wo1B_reg_written_0; // write-once: field fa written since reset
    logic wo1B_reg_written_1; // write-once: field fb written since reset
    logic wo1B_reg_written_2; // write-once: field fc written since reset
    assign wo1B.data = wo1B_reg;
    `DFF_DOM(clk, rst_n, wo1B_reg_written_0, wo1B_reg_written_0 | wo1B_reg_update_0)
    `DFFREN_DOM(clk, rst_n, wo1B_reg[31:24], apbReg.pwdata[31:24], wo1B_reg_update_0 & ~wo1B_reg_written_0, 8'h00000000)
    `DFF_DOM(clk, rst_n, wo1B_reg_written_1, wo1B_reg_written_1 | wo1B_reg_update_0)
    `DFFREN_DOM(clk, rst_n, wo1B_reg[23:8], apbReg.pwdata[23:8], wo1B_reg_update_0 & ~wo1B_reg_written_1, 16'h00000000)
    `DFF_DOM(clk, rst_n, wo1B_reg_written_2, wo1B_reg_written_2 | wo1B_reg_update_0)
    `DFFREN_DOM(clk, rst_n, wo1B_reg[7:0], apbReg.pwdata[7:0], wo1B_reg_update_0 & ~wo1B_reg_written_2, 8'h00000000)

    un0ExtRegSt roWo1Echo_reg;
    assign roWo1Echo_reg = roWo1Echo.data;

    alignRegSt w1Align_reg;
    logic w1Align_reg_update_0;
    logic w1Align_reg_written_0; // write-once: field hi written since reset
    logic w1Align_reg_written_1; // write-once: field reserved1 written since reset
    logic w1Align_reg_written_2; // write-once: field tag written since reset
    logic w1Align_reg_written_3; // write-once: field mid written since reset
    logic w1Align_reg_written_4; // write-once: field reserved0 written since reset
    logic w1Align_reg_written_5; // write-once: field lo written since reset
    assign w1Align.data = w1Align_reg;
    `DFF_DOM(clk, rst_n, w1Align_reg_written_0, w1Align_reg_written_0 | w1Align_reg_update_0)
    `DFFREN_DOM(clk, rst_n, w1Align_reg[31:24], apbReg.pwdata[31:24], w1Align_reg_update_0 & ~w1Align_reg_written_0, 8'h00000000)
    `DFF_DOM(clk, rst_n, w1Align_reg_written_1, w1Align_reg_written_1 | w1Align_reg_update_0)
    `DFFREN_DOM(clk, rst_n, w1Align_reg[23:20], apbReg.pwdata[23:20], w1Align_reg_update_0 & ~w1Align_reg_written_1, 4'h00000000)
    `DFF_DOM(clk, rst_n, w1Align_reg_written_2, w1Align_reg_written_2 | w1Align_reg_update_0)
    `DFFREN_DOM(clk, rst_n, w1Align_reg[19:16], apbReg.pwdata[19:16], w1Align_reg_update_0 & ~w1Align_reg_written_2, 4'h00000000)
    `DFF_DOM(clk, rst_n, w1Align_reg_written_3, w1Align_reg_written_3 | w1Align_reg_update_0)
    `DFFREN_DOM(clk, rst_n, w1Align_reg[15:8], apbReg.pwdata[15:8], w1Align_reg_update_0 & ~w1Align_reg_written_3, 8'h00000000)
    `DFF_DOM(clk, rst_n, w1Align_reg_written_4, w1Align_reg_written_4 | w1Align_reg_update_0)
    `DFFREN_DOM(clk, rst_n, w1Align_reg[7:3], apbReg.pwdata[7:3], w1Align_reg_update_0 & ~w1Align_reg_written_4, 5'h00000000)
    `DFF_DOM(clk, rst_n, w1Align_reg_written_5, w1Align_reg_written_5 | w1Align_reg_update_0)
    `DFFREN_DOM(clk, rst_n, w1Align_reg[2:0], apbReg.pwdata[2:0], w1Align_reg_update_0 & ~w1Align_reg_written_5, 3'h00000000)

    arrRegSt w1Arr_0_reg;
    logic w1Arr_0_reg_update_0;
    logic w1Arr_0_reg_written_0; // write-once: field d written since reset
    assign w1Arr[0].data = w1Arr_0_reg;
    `DFF_DOM(clk, rst_n, w1Arr_0_reg_written_0, w1Arr_0_reg_written_0 | w1Arr_0_reg_update_0)
    `DFFREN_DOM(clk, rst_n, w1Arr_0_reg[15:0], apbReg.pwdata[15:0], w1Arr_0_reg_update_0 & ~w1Arr_0_reg_written_0, 16'h00000000)

    arrRegSt w1Arr_1_reg;
    logic w1Arr_1_reg_update_0;
    logic w1Arr_1_reg_written_0; // write-once: field d written since reset
    assign w1Arr[1].data = w1Arr_1_reg;
    `DFF_DOM(clk, rst_n, w1Arr_1_reg_written_0, w1Arr_1_reg_written_0 | w1Arr_1_reg_update_0)
    `DFFREN_DOM(clk, rst_n, w1Arr_1_reg[15:0], apbReg.pwdata[15:0], w1Arr_1_reg_update_0 & ~w1Arr_1_reg_written_0, 16'h00000000)

    arrRegSt w1Arr_2_reg;
    logic w1Arr_2_reg_update_0;
    logic w1Arr_2_reg_written_0; // write-once: field d written since reset
    assign w1Arr[2].data = w1Arr_2_reg;
    `DFF_DOM(clk, rst_n, w1Arr_2_reg_written_0, w1Arr_2_reg_written_0 | w1Arr_2_reg_update_0)
    `DFFREN_DOM(clk, rst_n, w1Arr_2_reg[15:0], apbReg.pwdata[15:0], w1Arr_2_reg_update_0 & ~w1Arr_2_reg_written_0, 16'h00000000)

    arrRegSt w1Arr_3_reg;
    logic w1Arr_3_reg_update_0;
    logic w1Arr_3_reg_written_0; // write-once: field d written since reset
    assign w1Arr[3].data = w1Arr_3_reg;
    `DFF_DOM(clk, rst_n, w1Arr_3_reg_written_0, w1Arr_3_reg_written_0 | w1Arr_3_reg_update_0)
    `DFFREN_DOM(clk, rst_n, w1Arr_3_reg[15:0], apbReg.pwdata[15:0], w1Arr_3_reg_update_0 & ~w1Arr_3_reg_written_0, 16'h00000000)

    // blockBTable
    bMemSt nxt_blockBTable_data, blockBTable_data;
    bMemAddrSt blockBTable_addr;

    logic blockBTable_update_0;
    logic blockBTable_update_1;
    logic blockBTable_update_2;
    logic nxt_blockBTable_rd_enable, blockBTable_rd_enable, blockBTable_rd_capture;
    logic blockBTable_wr_enable;

    `DFF_DOM(clk, rst_n, blockBTable_addr, bMemAddrSt'((apb_addr - REG_BLOCKB_BLOCKBTABLE) >> 4))
    `DFF_DOM(clk, rst_n, blockBTable_wr_enable, blockBTable_update_2)
    `DFF_DOM(clk, rst_n, blockBTable_rd_enable, nxt_blockBTable_rd_enable)
    `DFF_DOM(clk, rst_n, blockBTable_rd_capture, blockBTable_rd_enable)

    `DFFEN_DOM(clk, rst_n, blockBTable_data[31:0], nxt_blockBTable_data[31:0], blockBTable_update_0)
    `DFFEN_DOM(clk, rst_n, blockBTable_data[63:32], nxt_blockBTable_data[63:32], blockBTable_update_1)
    `DFFEN_DOM(clk, rst_n, blockBTable_data[95:64], nxt_blockBTable_data[95:64], blockBTable_update_2)

    assign blockBTable.enable      = blockBTable_rd_enable | blockBTable_wr_enable;
    assign blockBTable.wr_en       = blockBTable_wr_enable;
    assign blockBTable.addr        = blockBTable_addr;
    assign blockBTable.write_data  = blockBTable_data;

    logic wr_select;
    logic rd_select;
    assign wr_select = apbReg.psel & apbReg.penable & apbReg.pwrite & rst_n;
    assign rd_select = apbReg.psel & apbReg.penable & !apbReg.pwrite & rst_n;

    logic nxt_wr_ready, wr_ready;
    always_comb begin
        nxt_wr_ready = 1'b0;
        rwUn0B_reg_update_0 = 1'b0;
        rwAlign_reg_update_0 = 1'b0;
        woB_reg_update_0 = 1'b0;
        w1B_reg_update_0 = 1'b0;
        w1B_reg_update_1 = 1'b0;
        wo1B_reg_update_0 = 1'b0;
        w1Align_reg_update_0 = 1'b0;
        w1Arr_0_reg_update_0 = 1'b0;
        w1Arr_1_reg_update_0 = 1'b0;
        w1Arr_2_reg_update_0 = 1'b0;
        w1Arr_3_reg_update_0 = 1'b0;
        blockBTable_update_0 = 1'b0;
        blockBTable_update_1 = 1'b0;
        blockBTable_update_2 = 1'b0;
        nxt_blockBTable_data = blockBTable_data;
        if (wr_select) begin
            case (apb_addr) inside
                REG_BLOCKB_RWUN0B : begin
                    rwUn0B_reg_update_0 = 1'b1;
                end
                REG_BLOCKB_RWALIGN : begin
                    rwAlign_reg_update_0 = 1'b1;
                end
                REG_BLOCKB_WOB : begin
                    woB_reg_update_0 = 1'b1;
                end
                REG_BLOCKB_W1B : begin
                    w1B_reg_update_0 = 1'b1;
                end
                REG_BLOCKB_W1B + 32'd4 : begin
                    w1B_reg_update_1 = 1'b1;
                end
                REG_BLOCKB_WO1B : begin
                    wo1B_reg_update_0 = 1'b1;
                end
                REG_BLOCKB_W1ALIGN : begin
                    w1Align_reg_update_0 = 1'b1;
                end
                REG_BLOCKB_W1ARR_0 : begin
                    w1Arr_0_reg_update_0 = 1'b1;
                end
                REG_BLOCKB_W1ARR_1 : begin
                    w1Arr_1_reg_update_0 = 1'b1;
                end
                REG_BLOCKB_W1ARR_2 : begin
                    w1Arr_2_reg_update_0 = 1'b1;
                end
                REG_BLOCKB_W1ARR_3 : begin
                    w1Arr_3_reg_update_0 = 1'b1;
                end
                [REG_BLOCKB_BLOCKBTABLE:REG_BLOCKB_BLOCKBTABLE + REG_BLOCKB_BLOCKBTABLE_SIZE - 32'd4]: begin
                    case (4'(apb_addr - REG_BLOCKB_BLOCKBTABLE))
                        4'h0: begin
                            blockBTable_update_0 = 1'b1;
                            nxt_blockBTable_data[31:0] = apbReg.pwdata[31:0];
                        end
                        4'h4: begin
                            blockBTable_update_1 = 1'b1;
                            nxt_blockBTable_data[63:32] = apbReg.pwdata[31:0];
                        end
                        4'h8: begin
                            blockBTable_update_2 = 1'b1;
                            nxt_blockBTable_data[95:64] = apbReg.pwdata[31:0];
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
        nxt_blockBTable_rd_enable = 1'b0;
        if (rd_select) begin
            case (apb_addr) inside
                REG_BLOCKB_RWUN0B : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(rwUn0B_reg[23:0]);
                end
                REG_BLOCKB_ROB : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(roB_reg[28:0]);
                end
                REG_BLOCKB_RWALIGN : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(rwAlign_reg[31:0]);
                end
                REG_BLOCKB_RORSVD : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(roRsvd_reg[15:0]);
                end
                REG_BLOCKB_WOB : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = '0;
                end
                REG_BLOCKB_ROWOECHO : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(roWoEcho_reg[31:0]);
                end
                REG_BLOCKB_W1B : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(w1B_reg[31:0]);
                end
                REG_BLOCKB_W1B + 32'd4 : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(w1B_reg[47:32]);
                end
                REG_BLOCKB_WO1B : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = '0;
                end
                REG_BLOCKB_ROWO1ECHO : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(roWo1Echo_reg[31:0]);
                end
                REG_BLOCKB_W1ALIGN : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(w1Align_reg[31:0]);
                end
                REG_BLOCKB_W1ARR_0 : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(w1Arr_0_reg[15:0]);
                end
                REG_BLOCKB_W1ARR_1 : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(w1Arr_1_reg[15:0]);
                end
                REG_BLOCKB_W1ARR_2 : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(w1Arr_2_reg[15:0]);
                end
                REG_BLOCKB_W1ARR_3 : begin
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = apbDataSt'(w1Arr_3_reg[15:0]);
                end
                [REG_BLOCKB_BLOCKBTABLE:REG_BLOCKB_BLOCKBTABLE + REG_BLOCKB_BLOCKBTABLE_SIZE - 32'd4]: begin
                    case (4'(apb_addr - REG_BLOCKB_BLOCKBTABLE))
                        4'h0: begin
                            if (blockBTable_rd_capture) begin
                                nxt_rd_ready = 1'b1;
                                nxt_rd_data = apbDataSt'(blockBTable.read_data[31:0]);
                            end
                        end
                        4'h4: begin
                            if (blockBTable_rd_capture) begin
                                nxt_rd_ready = 1'b1;
                                nxt_rd_data = apbDataSt'(blockBTable.read_data[63:32]);
                            end
                        end
                        4'h8: begin
                            if (blockBTable_rd_capture) begin
                                nxt_rd_ready = 1'b1;
                                nxt_rd_data = apbDataSt'(blockBTable.read_data[95:64]);
                            end
                        end
                        default: begin
                            nxt_rd_ready = 1'b1;
                            nxt_rd_data = '0;
                        end
                    endcase
                    nxt_blockBTable_rd_enable = (4'(apb_addr - REG_BLOCKB_BLOCKBTABLE) inside {4'h0, 4'h4, 4'h8}) & ~blockBTable_rd_capture;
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

endmodule : blockBRegs
// GENERATED_CODE_END
