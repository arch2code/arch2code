// Finding 11: $printtimescale on every rising edge of a design whose state is constant.
module printts_inner(
    input clk, input rst_n, input bit en, input bit [7:0] din,
    output bit [7:0] q, output bit [7:0] comb_out
);
    bit [7:0] pipe [0:15];
    bit [7:0] acc;
    always_comb begin
        acc = din;
        for (int i = 0; i < 16; i++) acc = ((acc << 1) ^ {7'b0, acc[7]}) + (pipe[i] ^ din);
        comb_out = (acc ^ acc) ^ (q ^ din);
    end
    always_ff @(posedge clk) begin
        $printtimescale;
        if (!rst_n) begin
            q <= 8'h0;
            for (int i = 0; i < 16; i++) pipe[i] <= 8'h0;
        end else if (en) begin
            q <= q + din;
            pipe[0] <= din;
            for (int i = 1; i < 16; i++) pipe[i] <= pipe[i-1] ^ q;
        end
    end
endmodule
module printts_hdl_sv_wrapper(
    input clk, input rst_n, input bit en, input bit [7:0] din,
    output bit [7:0] q, output bit [7:0] comb_out
);
    printts_inner u(.clk(clk), .rst_n(rst_n), .en(en), .din(din), .q(q), .comb_out(comb_out));
endmodule
