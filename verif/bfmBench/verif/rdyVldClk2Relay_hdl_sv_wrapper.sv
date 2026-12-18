`ifndef _RDYVLDCLK2RELAY_HDL_SV_WRAPPER_SV_GUARD_
`define _RDYVLDCLK2RELAY_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=rdyVldClk2Relay
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module rdyVldClk2Relay_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
(
    // a2c_rdy_vld_if.dst
    input bit inA_vld,
    input bit inA_data,
    output bit inA_rdy,

    // a2c_rdy_vld_if.dst
    input bit inB_vld,
    input bit [36:0] inB_data,
    output bit inB_rdy,

    // a2c_rdy_vld_if.src
    output bit outA_vld,
    output bit outA_data,
    input bit outA_rdy,

    // a2c_rdy_vld_if.src
    output bit outB_vld,
    output bit [36:0] outB_data,
    input bit outB_rdy,

    input clk2,
    input rst2_n
);
    // a2c_rdy_vld_if.dst
    a2c_rdy_vld_if #(.data_t(pay1St)) inA();

    assign `A2C_HDL_BOUNDARY_DLY inA.vld = inA_vld;
    assign `A2C_HDL_BOUNDARY_DLY inA.data = inA_data;
    assign `A2C_HDL_BOUNDARY_DLY inA_rdy = inA.rdy;

    // a2c_rdy_vld_if.dst
    a2c_rdy_vld_if #(.data_t(pay37St)) inB();

    assign `A2C_HDL_BOUNDARY_DLY inB.vld = inB_vld;
    assign `A2C_HDL_BOUNDARY_DLY inB.data = inB_data;
    assign `A2C_HDL_BOUNDARY_DLY inB_rdy = inB.rdy;

    // a2c_rdy_vld_if.src
    a2c_rdy_vld_if #(.data_t(pay1St)) outA();

    assign `A2C_HDL_BOUNDARY_DLY outA_vld = outA.vld;
    assign `A2C_HDL_BOUNDARY_DLY outA_data = outA.data;
    assign `A2C_HDL_BOUNDARY_DLY outA.rdy = outA_rdy;

    // a2c_rdy_vld_if.src
    a2c_rdy_vld_if #(.data_t(pay37St)) outB();

    assign `A2C_HDL_BOUNDARY_DLY outB_vld = outB.vld;
    assign `A2C_HDL_BOUNDARY_DLY outB_data = outB.data;
    assign `A2C_HDL_BOUNDARY_DLY outB.rdy = outB_rdy;

    rdyVldClk2Relay dut (
        .inA(inA), // a2c_rdy_vld_if.dst
        .inB(inB), // a2c_rdy_vld_if.dst
        .outA(outA), // a2c_rdy_vld_if.src
        .outB(outB), // a2c_rdy_vld_if.src
        .clk2(clk2),
        .rst2_n(rst2_n)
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
    rdy_vld_xcheck inA_xcheck (.clk(clk2), .rst_n(rst2_n), .intf(inA));
    rdy_vld_xcheck inB_xcheck (.clk(clk2), .rst_n(rst2_n), .intf(inB));
    rdy_vld_xcheck outA_xcheck (.clk(clk2), .rst_n(rst2_n), .intf(outA));
    rdy_vld_xcheck outB_xcheck (.clk(clk2), .rst_n(rst2_n), .intf(outB));
    `endif

endmodule : rdyVldClk2Relay_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _RDYVLDCLK2RELAY_HDL_SV_WRAPPER_SV_GUARD_
