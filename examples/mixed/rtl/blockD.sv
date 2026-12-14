// GENERATED_CODE_PARAM --block=blockD
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: blockD
module blockD
// Generated Import package statement(s)
import mixedInclude_package::*;
import mixedBlockC_package::*;
import mixed_package::*;
(
    a2c_rdy_vld_if.src cStuffIf,
    a2c_rdy_vld_if.src dee0,
    a2c_rdy_vld_if.src dee1,
    a2c_rdy_vld_if.src outD,
    a2c_rdy_vld_if.dst inD,
    a2c_req_ack_if.dst btod,
    a2c_status_if.dst rwD,
    a2c_status_if.src roBsize,
    a2c_memory_if.dst blockBTableExt,
    a2c_memory_if.dst blockBTable37Bit,
    a2c_status_if.dst rwArr,
    a2c_external_reg_if.dst extArr [REGARR_N],
    a2c_memory_if.src blockBTable1,
    a2c_memory_if.src blockBTableSP,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END

// Memory storage for blockBTable37Bit (external listener)
test37BitRegSt blockBTable37Bit_mem [0:BSIZE-1];

// Initialize memory with pattern (i << 32) | i
always_ff @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        for (int i = 0; i < BSIZE; i++) begin
            blockBTable37Bit_mem[i] <= test37BitRegSt'({i[4:0], i[31:0]});
        end
    end else if (blockBTable37Bit.enable && blockBTable37Bit.wr_en) begin
        blockBTable37Bit_mem[blockBTable37Bit.addr] <= blockBTable37Bit.write_data;
    end
end

// Memory storage for blockBTableExt (external listener)
seeSt blockBTableExt_mem [0:BSIZE-1];

// Initialize to zeros
always_ff @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        for (int i = 0; i < BSIZE; i++) begin
            blockBTableExt_mem[i] <= seeSt'(0);
        end
    end else if (blockBTableExt.enable && blockBTableExt.wr_en) begin
        blockBTableExt_mem[blockBTableExt.addr] <= blockBTableExt.write_data;
    end
end

// Reads return the addressed row one cycle after enable, as the register
// handler captures it; a row past BSIZE reads as zero.
test37BitRegSt blockBTable37Bit_rd_data;
`DFFEN(blockBTable37Bit_rd_data,
       (blockBTable37Bit.addr.index < bSizeT'(BSIZE)) ? blockBTable37Bit_mem[blockBTable37Bit.addr.index] : '0,
       blockBTable37Bit.enable & ~blockBTable37Bit.wr_en)
assign blockBTable37Bit.read_data = blockBTable37Bit_rd_data;

seeSt blockBTableExt_rd_data;
`DFFEN(blockBTableExt_rd_data,
       (blockBTableExt.addr.index < bSizeT'(BSIZE)) ? blockBTableExt_mem[blockBTableExt.addr.index] : '0,
       blockBTableExt.enable & ~blockBTableExt.wr_en)
assign blockBTableExt.read_data = blockBTableExt_rd_data;

// Stands in for the blockD model's port1 write, so blockBTable1 row 0 holds
// BLOCKBTABLE1_SEED once out of reset. The flag sets only out of reset, so the
// write also fires when the reset style gives flops no reset.
localparam bigSt BLOCKBTABLE1_SEED = bigSt'(64'h1234_5678_1234_5678);
logic blockBTable1_seeded;
`DFF(blockBTable1_seeded, blockBTable1_seeded | rst_n)
assign blockBTable1.enable     = rst_n & ~blockBTable1_seeded;
assign blockBTable1.wr_en      = rst_n & ~blockBTable1_seeded;
assign blockBTable1.addr       = '0;
assign blockBTable1.write_data = BLOCKBTABLE1_SEED;


// extArr element i reads back its last write + rwArr + i.
for (genvar gi = 0; gi < REGARR_N; gi++) begin : gen_extArr
    dRegSt extWdata;
    `DFFEN(extWdata, extArr[gi].wdata, |extArr[gi].write)
    assign extArr[gi].rdata.d = extWdata.d + rwArr.data.d + sevenBitT'(gi);
end

endmodule: blockD
