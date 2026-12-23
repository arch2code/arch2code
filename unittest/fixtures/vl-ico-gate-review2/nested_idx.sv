// Finding 3: does Verilator emit a destination whose subscript holds a subscript?
module nested_idx_hdl_sv_wrapper(input clk, input bit [1:0] idx, input bit d, output bit out);
    bit tmp [0:1];
    always_comb begin
        tmp[0] = 1'b0;
        tmp[1] = 1'b0;
        tmp[idx[0]] = d;
        out = tmp[0];
    end
endmodule
