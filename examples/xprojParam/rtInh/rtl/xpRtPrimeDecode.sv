//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=xpRtPrimeDecode
// GENERATED_CODE_BEGIN --template=apbDecodeModule
//module as defined by block: xpRtPrimeDecode
module xpRtPrimeDecode
// Generated Import package statement(s)
import shared_types_package::*;
(
    a2c_apb_if.src apbReg_uWrap,
    a2c_apb_if.dst cpu_main,
    input clk, rst_n
);

apbAddrSt apb_addr;
assign apb_addr = apbAddrSt'(cpu_main.paddr) & apbAddrSt'(32'hfff_ffff);
//signals for interface cpu_main
apbAddrSt paddr_q;
`DFF_DOM(clk, rst_n, paddr_q, cpu_main.paddr)
apbDataSt pwdata_q;
`DFF_DOM(clk, rst_n, pwdata_q, cpu_main.pwdata)
logic penable_q;
`DFF_DOM(clk, rst_n, penable_q, cpu_main.penable)
logic pwrite_q;
`DFF_DOM(clk, rst_n, pwrite_q, cpu_main.pwrite)

logic pready;
logic set_trans_active;
logic trans_active;
`SCFF_DOM(clk, rst_n, trans_active, set_trans_active, pready)

//signals for interface apbReg_uWrap
logic apbReg_uWrap_psel;
logic apbReg_uWrap_next_psel;
`SCFF_DOM(clk, rst_n, apbReg_uWrap_psel, apbReg_uWrap_next_psel, apbReg_uWrap.pready)

assign apbReg_uWrap.paddr   = paddr_q;
assign apbReg_uWrap.penable = penable_q & apbReg_uWrap_psel;
assign apbReg_uWrap.psel    = apbReg_uWrap_psel;
assign apbReg_uWrap.pwrite  = pwrite_q;
assign apbReg_uWrap.pwdata  = pwdata_q;

always_comb begin
    apbReg_uWrap_next_psel = 1'b0;
    set_trans_active = 1'b0;
    if (cpu_main.psel & ~trans_active) begin
        set_trans_active = 1'b1;
        if (apb_addr >= apbAddrSt'(32'h100_0000)) begin
            // unmapped, selects no child
        end else begin
            apbReg_uWrap_next_psel = '1;
        end
    end
end

logic cpu_main_next_pready;
apbDataSt cpu_main_next_prdata, prdata;
logic cpu_main_next_pslverr, pslverr;
always_comb begin
    cpu_main_next_pready  = '0;
    cpu_main_next_prdata  = '0;
    cpu_main_next_pslverr = '0;
    if (apbReg_uWrap_psel) begin
        cpu_main_next_pready  = apbReg_uWrap.pready;
        cpu_main_next_prdata  = apbReg_uWrap.prdata;
        cpu_main_next_pslverr = apbReg_uWrap.pslverr;
    end else if (trans_active & ~pready) begin
        cpu_main_next_pready  = 1'b1;
        cpu_main_next_prdata  = apbDataSt'(32'hBADD_C0DE);
    end
end

`DFF_DOM(clk, rst_n, pready, cpu_main_next_pready)
`DFF_DOM(clk, rst_n, prdata, cpu_main_next_prdata)
`DFF_DOM(clk, rst_n, pslverr, cpu_main_next_pslverr)
assign cpu_main.pready  = pready;
assign cpu_main.prdata  = prdata;
assign cpu_main.pslverr = pslverr;

endmodule: xpRtPrimeDecode
// GENERATED_CODE_END
