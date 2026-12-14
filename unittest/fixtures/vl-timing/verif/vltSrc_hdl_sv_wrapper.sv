`ifndef _VLTSRC_HDL_SV_WRAPPER_SV_GUARD_
`define _VLTSRC_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=vltSrc
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module vltSrc_hdl_sv_wrapper
    // Generated Import package statement(s)
    import vlt_package::*;
(
    // a2c_push_ack_if.src
    output bit out_push,
    output bit [31:0] out_data,
    input bit out_ack,

    input clk,
    input rst_n
);
    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(vltSt)) out();

    assign `A2C_HDL_BOUNDARY_DLY out_push = out.push;
    assign `A2C_HDL_BOUNDARY_DLY out_data = out.data;
    assign `A2C_HDL_BOUNDARY_DLY out.ack = out_ack;

    vltSrc dut (
        .out(out), // a2c_push_ack_if.src
        .clk(clk),
        .rst_n(rst_n)
    );

    `ifdef VCS_DEBUG
    initial if ($test$plusargs("fsdbTrace")) begin
        $fsdbDumpvars($sformatf("%m"), "+all");
    end
    `endif

endmodule : vltSrc_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _VLTSRC_HDL_SV_WRAPPER_SV_GUARD_
