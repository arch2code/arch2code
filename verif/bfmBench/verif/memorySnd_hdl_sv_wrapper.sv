`ifndef _MEMORYSND_HDL_SV_WRAPPER_SV_GUARD_
`define _MEMORYSND_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=memorySnd
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module memorySnd_hdl_sv_wrapper
    // Generated Import package statement(s)
    import memory_package::*;
    import bfmBenchTypes_package::*;
(
    // a2c_memory_if.src
    output bit [36:0] outA_write_data,
    input bit [36:0] outA_read_data,
    output bit [3:0] outA_addr,
    output bit outA_enable,
    output bit outA_wr_en,

    // a2c_memory_if.src
    output bit [129:0] outB_write_data,
    input bit [129:0] outB_read_data,
    output bit [3:0] outB_addr,
    output bit outB_enable,
    output bit outB_wr_en,

    // a2c_push_ack_if.src
    output bit done_push,
    output bit [1:0] done_data,
    input bit done_ack,

    input clk,
    input rst_n
);
    // a2c_memory_if.src
    a2c_memory_if #(.addr_t(meAddrSt), .data_t(pay37St)) outA();

    assign `A2C_HDL_BOUNDARY_DLY outA_write_data = outA.write_data;
    assign `A2C_HDL_BOUNDARY_DLY outA.read_data = outA_read_data;
    assign `A2C_HDL_BOUNDARY_DLY outA_addr = outA.addr;
    assign `A2C_HDL_BOUNDARY_DLY outA_enable = outA.enable;
    assign `A2C_HDL_BOUNDARY_DLY outA_wr_en = outA.wr_en;

    // a2c_memory_if.src
    a2c_memory_if #(.addr_t(meAddrSt), .data_t(pay130St)) outB();

    assign `A2C_HDL_BOUNDARY_DLY outB_write_data = outB.write_data;
    assign `A2C_HDL_BOUNDARY_DLY outB.read_data = outB_read_data;
    assign `A2C_HDL_BOUNDARY_DLY outB_addr = outB.addr;
    assign `A2C_HDL_BOUNDARY_DLY outB_enable = outB.enable;
    assign `A2C_HDL_BOUNDARY_DLY outB_wr_en = outB.wr_en;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    memorySnd dut (
        .outA(outA), // a2c_memory_if.src
        .outB(outB), // a2c_memory_if.src
        .done(done), // a2c_push_ack_if.src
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
    memory_xcheck outA_xcheck (.clk(clk), .rst_n(rst_n), .intf(outA));
    memory_xcheck outB_xcheck (.clk(clk), .rst_n(rst_n), .intf(outB));
    push_ack_xcheck done_xcheck (.clk(clk), .rst_n(rst_n), .intf(done));
    `endif

endmodule : memorySnd_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _MEMORYSND_HDL_SV_WRAPPER_SV_GUARD_
