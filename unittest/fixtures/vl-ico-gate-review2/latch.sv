// Finding 2: a latch held by an input enable, read by a flop. held has no direct combinational
// output; comb_out is the only output cone.
module latch_inner(
    input clk, input bit en, input bit [7:0] d,
    output bit [7:0] q, output bit [7:0] comb_out
);
    bit [7:0] held;
    always_latch if (en) held = d;
    always_ff @(posedge clk) q <= held;
    bit [7:0] acc;
    always_comb begin
        acc = d;
        for (int i = 0; i < 16; i++) acc = ((acc << 1) ^ {7'b0, acc[7]}) + (q ^ d);
        comb_out = (acc ^ acc) ^ (q ^ d);
    end
endmodule
module latch_hdl_sv_wrapper(
    input clk, input bit en, input bit [7:0] d,
    output bit [7:0] q, output bit [7:0] comb_out
);
    latch_inner u(.clk(clk), .en(en), .d(d), .q(q), .comb_out(comb_out));
endmodule
