`ifndef _VCGLVL_HDL_SV_WRAPPER_SV_GUARD_
`define _VCGLVL_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=vcgLvl
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module vcgLvl_hdl_sv_wrapper
    // Generated Import package statement(s)
    import vcg_package::*;
(
    // status_if.src
    output bit [7:0] lvl_data,

    // rdy_vld_if.src
    output bit beat_vld,
    output bit [7:0] beat_data,
    input bit beat_rdy,

    input clk,
    input rst_n
);
    // status_if.src
    status_if #(.data_t(vcgLvlSt)) lvl();

    assign `A2C_HDL_BOUNDARY_DLY lvl_data = lvl.data;

    // rdy_vld_if.src
    rdy_vld_if #(.data_t(vcgBeatSt)) beat();

    assign `A2C_HDL_BOUNDARY_DLY beat_vld = beat.vld;
    assign `A2C_HDL_BOUNDARY_DLY beat_data = beat.data;
    assign `A2C_HDL_BOUNDARY_DLY beat.rdy = beat_rdy;

    vcgLvl dut (
        .lvl(lvl), // status_if.src
        .beat(beat), // rdy_vld_if.src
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
    status_xcheck lvl_xcheck (.clk(clk), .rst_n(rst_n), .intf(lvl));
    rdy_vld_xcheck beat_xcheck (.clk(clk), .rst_n(rst_n), .intf(beat));
    `endif
    `endif

endmodule : vcgLvl_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _VCGLVL_HDL_SV_WRAPPER_SV_GUARD_
