// Dual-port memory with a single clock for both ports.
// Modes: 1W1R (A read-only, B write-only), 1RW1R (A read-only, B read/write),
// 2RW (both read/write), RW+WO (A read/write, B write-only).
module memory_dp #(
    parameter DEPTH  = 2 ,
    parameter type data_t = logic [1:0],
    // 1: port A reads only and ignores writes.
    parameter bit PORTA_READ_ONLY = 1'b0,
    // 1: port B writes only; reads return zero.
    parameter bit PORTB_WRITE_ONLY = 1'b0)
(
    memory_if.dst mem_portA,
    memory_if.dst mem_portB,
    input clk
);

    // The widths go through localparams: Questa 2026.3 rejects $bits of an
    // interface port member in these typedefs (vsim-12078) when the member's
    // type is a packed struct sized by a parameter of the instantiating
    // module.
    localparam int ADDR_A_W = $bits(mem_portA.addr);
    localparam int ADDR_B_W = $bits(mem_portB.addr);
    typedef logic [ADDR_A_W-1:0] _addrA_t;
    typedef logic [ADDR_B_W-1:0] _addrB_t;
    typedef logic [$bits(data_t)-1:0] _data_t;

    /* verilator lint_off WIDTHTRUNC */
    _data_t mem [DEPTH-1:0];

    _addrA_t addrA;
    _addrB_t addrB;
    _data_t write_dataA, read_dataA;
    _data_t write_dataB, read_dataB;

    assign addrA = _addrA_t'(mem_portA.addr);
    assign write_dataA = _data_t'(mem_portA.write_data);
    assign addrB = _addrB_t'(mem_portB.addr);
    assign write_dataB = _data_t'(mem_portB.write_data);

    // All reads and writes in one always block per mode, so each storage bit
    // has a single driver. Reads are single cycle flop'd and return the old
    // contents on a same-address read and write. A read-only port has no write
    // statement at all, so the inferred RAM has only the write ports the mode
    // needs.
    generate
        if (PORTA_READ_ONLY && PORTB_WRITE_ONLY) begin : g_1w1r
            always @(posedge clk) begin
                if (mem_portB.enable && mem_portB.wr_en) begin
                    mem[addrB] <= write_dataB;
                end
                if (mem_portA.enable) begin
                    read_dataA <= mem[addrA];
                end
            end
            assign read_dataB = '0;
        end else if (PORTA_READ_ONLY) begin : g_1rw1r
            always @(posedge clk) begin
                if (mem_portB.enable && mem_portB.wr_en) begin
                    mem[addrB] <= write_dataB;
                end else if (mem_portB.enable) begin
                    read_dataB <= mem[addrB];
                end
                if (mem_portA.enable) begin
                    read_dataA <= mem[addrA];
                end
            end
        end else if (!PORTB_WRITE_ONLY) begin : g_2rw
            always @(posedge clk) begin
                if (mem_portA.enable && mem_portA.wr_en) begin
                    mem[addrA] <= write_dataA;
                end else if (mem_portA.enable) begin
                    read_dataA <= mem[addrA];
                end
                // After port A, so port B wins a same-address double write.
                // The second write to mem in this block is intended (SpyGlass W415a).
                // spyglass disable_block W415a
                if (mem_portB.enable && mem_portB.wr_en) begin
                    mem[addrB] <= write_dataB;
                end else if (mem_portB.enable) begin
                    read_dataB <= mem[addrB];
                end
                // spyglass enable_block W415a
            end
        end else begin : g_rw_wo
            always @(posedge clk) begin
                if (mem_portA.enable && mem_portA.wr_en) begin
                    mem[addrA] <= write_dataA;
                end else if (mem_portA.enable) begin
                    read_dataA <= mem[addrA];
                end
                // After port A, so port B wins a same-address double write.
                // The second write to mem in this block is intended (SpyGlass W415a).
                // spyglass disable_block W415a
                if (mem_portB.enable && mem_portB.wr_en) begin
                    mem[addrB] <= write_dataB;
                end
                // spyglass enable_block W415a
            end
            assign read_dataB = '0;
        end
    endgenerate

    assign mem_portA.read_data = data_t'(read_dataA);
    assign mem_portB.read_data = data_t'(read_dataB);

endmodule : memory_dp
