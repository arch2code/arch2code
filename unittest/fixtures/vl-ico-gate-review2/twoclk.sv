// Finding 1: two clock ports, sequential logic on clka only. clkb is the clock of the
// domain that drives en (a status input); the RTL never uses it.
module twoclk_inner(
    input clka, input clkb, input rst_n, input bit en, input bit [7:0] din,
    output bit [7:0] q, output bit [7:0] comb_out
);
    bit [7:0] pipe [0:15];
    bit [7:0] acc;
    always_comb begin
        acc = din;
        for (int i = 0; i < 16; i++) acc = ((acc << 1) ^ {7'b0, acc[7]}) + (pipe[i] ^ din);
        comb_out = (acc ^ acc) ^ (q ^ din);
    end
    always_ff @(posedge clka) begin
        if (!rst_n) begin
            q <= 8'h0;
            for (int i = 0; i < 16; i++) pipe[i] <= 8'h0;
        end else if (en) begin
            q <= q + 8'h1;
            pipe[0] <= din;
            for (int i = 1; i < 16; i++) pipe[i] <= pipe[i-1] ^ q;
        end
    end
endmodule
module twoclk_hdl_sv_wrapper(
    input clka, input clkb, input rst_n, input bit en, input bit [7:0] din,
    output bit [7:0] q, output bit [7:0] comb_out
);
    twoclk_inner u(.clka(clka), .clkb(clkb), .rst_n(rst_n), .en(en), .din(din), .q(q), .comb_out(comb_out));
endmodule
