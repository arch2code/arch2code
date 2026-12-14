// Fixture for unittest/test_memory_param_addr.py. Each memory model sits on a
// a2c_memory_if whose address type is a packed struct sized by a parameter of the
// instantiating module, as the generated RTL of a parameterized block declares
// it (examples/simple_ip/ip/rtl/ip.sv). Questa 2026.3 rejected $bits of such a
// port member in a typedef (vsim-12078). Each model writes two words through
// port A and reads them back. Prints TB_PASS on success; a mismatch ends in
// $fatal.
module memory_param_addr_blk #(parameter int unsigned DEPTH = 64) (input logic clk);
    typedef logic [$clog2(DEPTH)-1:0] idxT;
    typedef struct packed { idxT address; } addrSt;
    typedef logic [17:0] dataT;

    a2c_memory_if #(.data_t(dataT), .addr_t(addrSt)) sp();
    a2c_memory_if #(.data_t(dataT), .addr_t(addrSt)) spx();
    a2c_memory_if #(.data_t(dataT), .addr_t(addrSt)) dpA();
    a2c_memory_if #(.data_t(dataT), .addr_t(addrSt)) dpB();
    a2c_memory_if #(.data_t(dataT), .addr_t(addrSt)) d2A();
    a2c_memory_if #(.data_t(dataT), .addr_t(addrSt)) d2B();
    a2c_memory_if #(.data_t(dataT), .addr_t(addrSt)) dxA();
    a2c_memory_if #(.data_t(dataT), .addr_t(addrSt)) dxB();
    logic [17:0] spx_mem [DEPTH-1:0];
    logic [17:0] dx_mem [DEPTH-1:0];

    memory_sp #(.DEPTH(DEPTH), .data_t(dataT)) u_sp (.mem_port(sp), .clk(clk));
    memory_sp_ext #(.DEPTH(DEPTH), .data_t(dataT)) u_spx (.mem_port(spx), .mem(spx_mem), .clk(clk));
    memory_dp #(.DEPTH(DEPTH), .data_t(dataT)) u_dp (.mem_portA(dpA), .mem_portB(dpB), .clk(clk));
    memory_dp_2clk #(.DEPTH(DEPTH), .data_t(dataT)) u_d2 (.mem_portA(d2A), .mem_portB(d2B), .clkA(clk), .clkB(clk));
    memory_dp_ext #(.DEPTH(DEPTH), .data_t(dataT)) u_dx (.mem_portA(dxA), .mem_portB(dxB), .mem(dx_mem), .clk(clk));

    task automatic drive(input logic en, input logic wr, input idxT a, input dataT d);
        sp.enable = en;  sp.wr_en = wr;  sp.addr = '{address: a};  sp.write_data = d;
        spx.enable = en; spx.wr_en = wr; spx.addr = '{address: a}; spx.write_data = d;
        dpA.enable = en; dpA.wr_en = wr; dpA.addr = '{address: a}; dpA.write_data = d;
        d2A.enable = en; d2A.wr_en = wr; d2A.addr = '{address: a}; d2A.write_data = d;
        dxA.enable = en; dxA.wr_en = wr; dxA.addr = '{address: a}; dxA.write_data = d;
    endtask

    task automatic check(input string what, input dataT got, input dataT exp);
        if (got !== exp) $fatal(1, "memory_param_addr_tb: %s read 0x%0h, expected 0x%0h", what, got, exp);
    endtask

    initial begin
        dpB.enable = 0; dpB.wr_en = 0; dpB.addr = '0; dpB.write_data = '0;
        d2B.enable = 0; d2B.wr_en = 0; d2B.addr = '0; d2B.write_data = '0;
        dxB.enable = 0; dxB.wr_en = 0; dxB.addr = '0; dxB.write_data = '0;
        drive(0, 0, '0, '0);
        // Two words, the second at the last index the parameter allows.
        @(negedge clk); drive(1, 1, idxT'(5), 18'h2a5a5);
        @(negedge clk); drive(1, 1, idxT'(DEPTH - 1), 18'h15a5a);
        @(negedge clk); drive(1, 0, idxT'(5), '0);
        @(negedge clk); drive(1, 0, idxT'(DEPTH - 1), '0);
        check("memory_sp", sp.read_data, 18'h2a5a5);
        check("memory_sp_ext", spx.read_data, 18'h2a5a5);
        check("memory_dp", dpA.read_data, 18'h2a5a5);
        check("memory_dp_2clk", d2A.read_data, 18'h2a5a5);
        check("memory_dp_ext", dxA.read_data, 18'h2a5a5);
        @(negedge clk); drive(0, 0, '0, '0);
        check("memory_sp", sp.read_data, 18'h15a5a);
        check("memory_sp_ext", spx.read_data, 18'h15a5a);
        check("memory_dp", dpA.read_data, 18'h15a5a);
        check("memory_dp_2clk", d2A.read_data, 18'h15a5a);
        check("memory_dp_ext", dxA.read_data, 18'h15a5a);
        check("memory_sp_ext mem", spx_mem[DEPTH - 1], 18'h15a5a);
        check("memory_dp_ext mem", dx_mem[5], 18'h2a5a5);
        $display("TB_PASS");
        $finish;
    end
endmodule

module memory_param_addr_tb;
    logic clk = 1'b0;
    always #5 clk = ~clk;
    // A value other than the default, so the address width comes from the override.
    memory_param_addr_blk #(.DEPTH(48)) u_blk (.clk(clk));
endmodule
