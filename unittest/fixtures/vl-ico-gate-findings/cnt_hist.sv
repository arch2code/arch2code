module cnt(input logic clk, input logic rst_n, input logic [7:0] d, output logic [7:0] q2,
           input logic x0,
           input logic x1,
           input logic x2,
           input logic x3,
           input logic x4,
           input logic x5,
           input logic x6,
           input logic x7,
           input logic x8,
           input logic x9,
           input logic x10,
           input logic x11,
           input logic x12,
           input logic x13,
           input logic x14,
           input logic x15,
           input logic x16,
           input logic x17,
           input logic x18,
           input logic x19,
           input logic x20,
           input logic x21,
           input logic x22,
           input logic x23,
           output logic [7:0] q, output logic [15:0] n, output logic y);
  // q2 is a history stage: it must hold the value q had BEFORE the edge

  // single clock used only as an edge trigger; d, rst_n and x* are plain inputs.
  // y is combinational from x*, so the ico region has real work and is not inlined.
  assign y = ^{x0, x1, x2, x3, x4, x5, x6, x7, x8, x9, x10, x11, x12, x13, x14, x15, x16, x17, x18, x19, x20, x21, x22, x23};
  always_ff @(posedge clk) begin
    if (!rst_n) begin q <= 8'h00; q2 <= 8'h00; n <= 16'h0; end
    else begin q <= d; q2 <= q; n <= n + 16'h1; end
  end
endmodule
