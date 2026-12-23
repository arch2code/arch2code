`ifndef _VFSCOMB_HDL_SV_WRAPPER_SV_GUARD_
`define _VFSCOMB_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=vfsComb
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module vfsComb_hdl_sv_wrapper
    // Generated Import package statement(s)
    import vfs_package::*;
(
    // rdy_vld_if.dst
    input bit in_vld,
    input bit [7:0] in_data,
    output bit in_rdy,

    // rdy_vld_if.src
    output bit out_vld,
    output bit [23:0] out_data,
    input bit out_rdy,

    // status_if.src
    output bit lvl_data,

    input clk,
    input rst_n
);
    // rdy_vld_if.dst
    rdy_vld_if #(.data_t(vfsInSt)) in();

    assign `A2C_HDL_BOUNDARY_DLY in.vld = in_vld;
    assign `A2C_HDL_BOUNDARY_DLY in.data = in_data;
    assign `A2C_HDL_BOUNDARY_DLY in_rdy = in.rdy;

    // rdy_vld_if.src
    rdy_vld_if #(.data_t(vfsOutSt)) out();

    assign `A2C_HDL_BOUNDARY_DLY out_vld = out.vld;
    assign `A2C_HDL_BOUNDARY_DLY out_data = out.data;
    assign `A2C_HDL_BOUNDARY_DLY out.rdy = out_rdy;

    // status_if.src
    status_if #(.data_t(vfsLvlSt)) lvl();

    assign `A2C_HDL_BOUNDARY_DLY lvl_data = lvl.data;

    vfsComb dut (
        .in(in), // rdy_vld_if.dst
        .out(out), // rdy_vld_if.src
        .lvl(lvl), // status_if.src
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
    rdy_vld_xcheck out_xcheck (.clk(clk), .rst_n(rst_n), .intf(out));
    status_xcheck lvl_xcheck (.clk(clk), .rst_n(rst_n), .intf(lvl));
    `endif
    `endif

endmodule : vfsComb_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _VFSCOMB_HDL_SV_WRAPPER_SV_GUARD_
