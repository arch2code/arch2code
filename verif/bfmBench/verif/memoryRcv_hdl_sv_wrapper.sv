`ifndef _MEMORYRCV_HDL_SV_WRAPPER_SV_GUARD_
`define _MEMORYRCV_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=memoryRcv
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module memoryRcv_hdl_sv_wrapper
    // Generated Import package statement(s)
    import memory_package::*;
    import bfmBenchTypes_package::*;
(
    // a2c_memory_if.dst
    input bit [36:0] inA_write_data,
    output bit [36:0] inA_read_data,
    input bit [3:0] inA_addr,
    input bit inA_enable,
    input bit inA_wr_en,

    // a2c_memory_if.dst
    input bit [129:0] inB_write_data,
    output bit [129:0] inB_read_data,
    input bit [3:0] inB_addr,
    input bit inB_enable,
    input bit inB_wr_en,

    // a2c_push_ack_if.src
    output bit done_push,
    output bit [1:0] done_data,
    input bit done_ack,

    input clk,
    input rst_n
);
    // a2c_memory_if.dst
    a2c_memory_if #(.addr_t(meAddrSt), .data_t(pay37St)) inA();

    assign `A2C_HDL_BOUNDARY_DLY inA.write_data = inA_write_data;
    assign `A2C_HDL_BOUNDARY_DLY inA_read_data = inA.read_data;
    assign `A2C_HDL_BOUNDARY_DLY inA.addr = inA_addr;
    assign `A2C_HDL_BOUNDARY_DLY inA.enable = inA_enable;
    assign `A2C_HDL_BOUNDARY_DLY inA.wr_en = inA_wr_en;

    // a2c_memory_if.dst
    a2c_memory_if #(.addr_t(meAddrSt), .data_t(pay130St)) inB();

    assign `A2C_HDL_BOUNDARY_DLY inB.write_data = inB_write_data;
    assign `A2C_HDL_BOUNDARY_DLY inB_read_data = inB.read_data;
    assign `A2C_HDL_BOUNDARY_DLY inB.addr = inB_addr;
    assign `A2C_HDL_BOUNDARY_DLY inB.enable = inB_enable;
    assign `A2C_HDL_BOUNDARY_DLY inB.wr_en = inB_wr_en;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) done();

    assign `A2C_HDL_BOUNDARY_DLY done_push = done.push;
    assign `A2C_HDL_BOUNDARY_DLY done_data = done.data;
    assign `A2C_HDL_BOUNDARY_DLY done.ack = done_ack;

    memoryRcv dut (
        .inA(inA), // a2c_memory_if.dst
        .inB(inB), // a2c_memory_if.dst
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
    memory_xcheck inA_xcheck (.clk(clk), .rst_n(rst_n), .intf(inA));
    memory_xcheck inB_xcheck (.clk(clk), .rst_n(rst_n), .intf(inB));
    push_ack_xcheck done_xcheck (.clk(clk), .rst_n(rst_n), .intf(done));
    `endif

endmodule : memoryRcv_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _MEMORYRCV_HDL_SV_WRAPPER_SV_GUARD_
