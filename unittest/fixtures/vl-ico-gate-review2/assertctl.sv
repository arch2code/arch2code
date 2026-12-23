// Finding 4: an immediate assertion whose error input stays high. Assertions are off while the
// design settles, then the testbench turns them on without touching any input.
module assertctl_inner(
    input clk, input bit err, input bit [7:0] d,
    output bit q, output bit [7:0] comb_out
);
    bit [7:0] acc;
    always_comb begin
        acc = d;
        for (int i = 0; i < 16; i++) acc = ((acc << 1) ^ {7'b0, acc[7]}) + (d ^ {7'b0, q});
        comb_out = (acc ^ acc) ^ (d ^ {7'b0, q});
    end
    always_ff @(posedge clk) begin
        q <= err;
        assert (!err) else $display("ASSERT_FAIL at %0t", $time);
    end
endmodule
module assertctl_hdl_sv_wrapper(
    input clk, input bit err, input bit [7:0] d,
    output bit q, output bit [7:0] comb_out
);
    assertctl_inner u(.clk(clk), .err(err), .d(d), .q(q), .comb_out(comb_out));
endmodule
