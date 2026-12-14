`ifndef _IPBRIDGE_HDL_SV_WRAPPER_SV_GUARD_
`define _IPBRIDGE_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=ipBridge
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module ipBridge_hdl_sv_wrapper
    // Generated Import package statement(s)
    import ip_package::*;
    import shared_types_package::*;
    import ipBridge_package::*;
(
    // a2c_push_ack_if.dst
    input bit data8In_push,
    input bit [8:0] data8In_data,
    output bit data8In_ack,

    // a2c_push_ack_if.dst
    input bit data70In_push,
    input bit [70:0] data70In_data,
    output bit data70In_ack,

    // a2c_apb_if.dst
    input bit [31:0] apbReg_paddr,
    input bit apbReg_psel,
    input bit apbReg_penable,
    input bit apbReg_pwrite,
    input bit [31:0] apbReg_pwdata,
    output bit apbReg_pready,
    output bit [31:0] apbReg_prdata,
    output bit apbReg_pslverr,

    input clk,
    input rst_n
);
    // a2c_push_ack_if.dst
    a2c_push_ack_if #(.data_t(data8St)) data8In();

    assign `A2C_HDL_BOUNDARY_DLY data8In.push = data8In_push;
    assign `A2C_HDL_BOUNDARY_DLY data8In.data = data8In_data;
    assign `A2C_HDL_BOUNDARY_DLY data8In_ack = data8In.ack;

    // a2c_push_ack_if.dst
    a2c_push_ack_if #(.data_t(data70St)) data70In();

    assign `A2C_HDL_BOUNDARY_DLY data70In.push = data70In_push;
    assign `A2C_HDL_BOUNDARY_DLY data70In.data = data70In_data;
    assign `A2C_HDL_BOUNDARY_DLY data70In_ack = data70In.ack;

    // a2c_apb_if.dst
    a2c_apb_if #(.addr_t(apbAddrSt), .data_t(apbDataSt)) apbReg();

    assign `A2C_HDL_BOUNDARY_DLY apbReg.paddr = apbReg_paddr;
    assign `A2C_HDL_BOUNDARY_DLY apbReg.psel = apbReg_psel;
    assign `A2C_HDL_BOUNDARY_DLY apbReg.penable = apbReg_penable;
    assign `A2C_HDL_BOUNDARY_DLY apbReg.pwrite = apbReg_pwrite;
    assign `A2C_HDL_BOUNDARY_DLY apbReg.pwdata = apbReg_pwdata;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_pready = apbReg.pready;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_prdata = apbReg.prdata;
    assign `A2C_HDL_BOUNDARY_DLY apbReg_pslverr = apbReg.pslverr;

    ipBridge dut (
        .data8In(data8In), // a2c_push_ack_if.dst
        .data70In(data70In), // a2c_push_ack_if.dst
        .apbReg(apbReg), // a2c_apb_if.dst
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
    push_ack_xcheck data8In_xcheck (.clk(clk), .rst_n(rst_n), .intf(data8In));
    push_ack_xcheck data70In_xcheck (.clk(clk), .rst_n(rst_n), .intf(data70In));
    apb_xcheck apbReg_xcheck (.clk(clk), .rst_n(rst_n), .intf(apbReg));
    `endif

endmodule : ipBridge_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _IPBRIDGE_HDL_SV_WRAPPER_SV_GUARD_
