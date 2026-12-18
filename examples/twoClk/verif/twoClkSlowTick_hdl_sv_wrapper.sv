`ifndef _TWOCLKSLOWTICK_HDL_SV_WRAPPER_SV_GUARD_
`define _TWOCLKSLOWTICK_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=twoClkSlowTick
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module twoClkSlowTick_hdl_sv_wrapper
    // Generated Import package statement(s)
    import twoClkIp_package::*;
(
    // rdy_vld_if.src
    output bit out_vld,
    output bit [7:0] out_data,
    input bit out_rdy,

    input clkTick,
    input rstTick_n
);
    // rdy_vld_if.src
    rdy_vld_if #(.data_t(twoClkDataSt)) out();

    assign `A2C_HDL_BOUNDARY_DLY out_vld = out.vld;
    assign `A2C_HDL_BOUNDARY_DLY out_data = out.data;
    assign `A2C_HDL_BOUNDARY_DLY out.rdy = out_rdy;

    twoClkSlowTick dut (
        .out(out), // rdy_vld_if.src
        .clkTick(clkTick),
        .rstTick_n(rstTick_n)
    );

    `ifdef VCS_DEBUG
    // Module scope, so %m names this module and not the initial block.
    string a2c_waves_scope;
    initial if ($test$plusargs("fsdbTrace")) begin
        if (!$value$plusargs("a2c_waves_scope=%s", a2c_waves_scope)) a2c_waves_scope = $sformatf("%m");
        $fsdbDumpvars(0, "instance=", a2c_waves_scope, "+all");
    end
    `endif

    `ifndef VERILATOR
    `ifndef SYNTHESIS
    rdy_vld_xcheck out_xcheck (.clk(clkTick), .rst_n(rstTick_n), .intf(out));
    `endif
    `endif

endmodule : twoClkSlowTick_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _TWOCLKSLOWTICK_HDL_SV_WRAPPER_SV_GUARD_
