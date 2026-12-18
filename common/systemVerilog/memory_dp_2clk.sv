// Dual-port memory. Port A and port B have independent clocks (clkA / clkB).
// Modes: 1W1R (A read-only, B write-only), 1RW1R (A read-only, B read/write),
// 2RW (both read/write), RW+WO (A read/write, B write-only).
`include "a2c_if_names.svh"
module memory_dp_2clk #(
    parameter DEPTH  = 2 ,
    parameter type data_t = logic [1:0],
    // 1: port A reads only and ignores writes.
    parameter bit PORTA_READ_ONLY = 1'b0,
    // 1: port B writes only; reads return zero.
    parameter bit PORTB_WRITE_ONLY = 1'b0)
(
    `A2C_IF(memory).dst mem_portA,
    `A2C_IF(memory).dst mem_portB,
    input clkA,
    input clkB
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

    // Two writers on two clocks do not map to FPGA block RAM. Simulation and
    // an ASIC memory macro are supported uses, so this must not fail a build.
    generate if (!PORTA_READ_ONLY) begin : g_two_writer_info
        $info("memory_dp_2clk: two write ports on two clocks, for simulation or an ASIC memory macro");
    end endgenerate

    /* verilator lint_off WIDTHTRUNC */
    // Two writers on two clocks raise MULTIDRIVEN at the declaration, so the
    // waiver sits here and covers every mode.
    /* verilator lint_off MULTIDRIVEN */
    _data_t mem [DEPTH-1:0];
    /* verilator lint_on MULTIDRIVEN */

    // Port A

    _addrA_t addrA;
    _data_t write_dataA, read_dataA;

    assign addrA = _addrA_t'(mem_portA.addr);
    assign write_dataA = _data_t'(mem_portA.write_data);

    // single cycle flop'd output on reads
    generate if (PORTA_READ_ONLY) begin : g_portA_ro
        // No write path at all, rather than a write guarded by a constant, so
        // the inferred RAM has one write port.
        always @(posedge clkA) begin
            if (mem_portA.enable) begin
                read_dataA <= mem[addrA];
            end
        end
    end else begin : g_portA_rw
        always @(posedge clkA) begin
            if (mem_portA.enable && mem_portA.wr_en) begin
                mem[addrA] <= write_dataA;
            end else if (mem_portA.enable) begin
                read_dataA <= mem[addrA];
            end
        end
    end endgenerate

    assign mem_portA.read_data = data_t'(read_dataA);

    // Port B

    _addrB_t addrB;
    _data_t write_dataB, read_dataB;

    assign addrB = _addrB_t'(mem_portB.addr);
    assign write_dataB = _data_t'(mem_portB.write_data);

    // single cycle flop'd output on reads (port B runs on its own clock clkB)
    generate if (PORTB_WRITE_ONLY) begin : g_portB_wo
        always @(posedge clkB) begin
            if (mem_portB.enable && mem_portB.wr_en) begin
                mem[addrB] <= write_dataB;
            end
        end
        assign read_dataB = '0;
    end else begin : g_portB_rw
        always @(posedge clkB) begin
            if (mem_portB.enable && mem_portB.wr_en) begin
                mem[addrB] <= write_dataB;
            end else if (mem_portB.enable) begin
                read_dataB <= mem[addrB];
            end
        end
    end endgenerate

    assign mem_portB.read_data = data_t'(read_dataB);

endmodule : memory_dp_2clk
