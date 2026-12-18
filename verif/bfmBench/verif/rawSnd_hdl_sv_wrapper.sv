`ifndef _RAWSND_HDL_SV_WRAPPER_SV_GUARD_
`define _RAWSND_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=rawSnd
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module rawSnd_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
(
    // raw_if.src
    output bit [36:0] outA_data,

    // raw_if.src
    output bit outB_data,

    // raw_if.src
    output bit [129:0] outC_data,

    // push_ack_if.src
    output bit done_push,
    output bit [1:0] done_data,
    input bit done_ack,

    input clk,
    input rst_n
);
    // raw_if.src
    raw_if #(.data_t(pay37St)) outA();

    assign `A2C_HDL_BOUNDARY_DLY outA_data = outA.data;

    // raw_if.src
    raw_if #(.data_t(pay1St)) outB();

    assign `A2C_HDL_BOUNDARY_DLY outB_data = outB.data;

    // raw_if.src
    raw_if #(.data_t(pay130St)) outC();

    assign `A2C_HDL_BOUNDARY_DLY outC_data = outC.data;

    // push_ack_if.src
    push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    rawSnd dut (
        .outA(outA), // raw_if.src
        .outB(outB), // raw_if.src
        .outC(outC), // raw_if.src
        .done(done), // push_ack_if.src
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
    raw_xcheck outA_xcheck (.clk(clk), .rst_n(rst_n), .intf(outA));
    raw_xcheck outB_xcheck (.clk(clk), .rst_n(rst_n), .intf(outB));
    raw_xcheck outC_xcheck (.clk(clk), .rst_n(rst_n), .intf(outC));
    push_ack_xcheck done_xcheck (.clk(clk), .rst_n(rst_n), .intf(done));
    `endif
    `endif

endmodule : rawSnd_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _RAWSND_HDL_SV_WRAPPER_SV_GUARD_
