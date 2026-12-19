`ifndef _TWOCLKSINK_HDL_SV_WRAPPER_SV_GUARD_
`define _TWOCLKSINK_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=twoClkSink
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module twoClkSink_hdl_sv_wrapper
    // Generated Import package statement(s)
    import twoClkIp_package::*;
(
    // rdy_vld_if.dst
    input bit in_vld,
    input bit [7:0] in_data,
    output bit in_rdy,

    input clk,
    input rst_n
);
    // rdy_vld_if.dst
    rdy_vld_if #(.data_t(twoClkDataSt)) in();

    assign `A2C_HDL_BOUNDARY_DLY in.vld = in_vld;
    assign `A2C_HDL_BOUNDARY_DLY in.data = in_data;
    assign `A2C_HDL_BOUNDARY_DLY in_rdy = in.rdy;

    twoClkSink dut (
        .in(in), // rdy_vld_if.dst
        .clk(clk),
        .rst_n(rst_n)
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
    rdy_vld_xcheck in_xcheck (.clk(clk), .rst_n(rst_n), .intf(in));
    `endif
    `endif

endmodule : twoClkSink_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _TWOCLKSINK_HDL_SV_WRAPPER_SV_GUARD_
