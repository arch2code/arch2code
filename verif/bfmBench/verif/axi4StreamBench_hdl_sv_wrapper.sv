`ifndef _AXI4STREAMBENCH_HDL_SV_WRAPPER_SV_GUARD_
`define _AXI4STREAMBENCH_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=axi4StreamBench
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module axi4StreamBench_hdl_sv_wrapper
    // Generated Import package statement(s)
    import axi4Stream_package::*;
    import bfmBenchTypes_package::*;
(
    // a2c_push_ack_if.src
    output bit sndDone_push,
    output bit [1:0] sndDone_data,
    input bit sndDone_ack,

    // a2c_push_ack_if.src
    output bit rcvDone_push,
    output bit [1:0] rcvDone_data,
    input bit rcvDone_ack,

    // a2c_push_ack_if.src
    output bit endsSndDone_push,
    output bit [1:0] endsSndDone_data,
    input bit endsSndDone_ack,

    // a2c_push_ack_if.src
    output bit endsRcvDone_push,
    output bit [1:0] endsRcvDone_data,
    input bit endsRcvDone_ack,

    input clk,
    input rst_n
);
    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) sndDone();

    assign `A2C_HDL_BOUNDARY_DLY sndDone_push = sndDone.push;
    assign `A2C_HDL_BOUNDARY_DLY sndDone_data = sndDone.data;
    assign `A2C_HDL_BOUNDARY_DLY sndDone.ack = sndDone_ack;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) rcvDone();

    assign `A2C_HDL_BOUNDARY_DLY rcvDone_push = rcvDone.push;
    assign `A2C_HDL_BOUNDARY_DLY rcvDone_data = rcvDone.data;
    assign `A2C_HDL_BOUNDARY_DLY rcvDone.ack = rcvDone_ack;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) endsSndDone();

    assign `A2C_HDL_BOUNDARY_DLY endsSndDone_push = endsSndDone.push;
    assign `A2C_HDL_BOUNDARY_DLY endsSndDone_data = endsSndDone.data;
    assign `A2C_HDL_BOUNDARY_DLY endsSndDone.ack = endsSndDone_ack;

    // a2c_push_ack_if.src
    a2c_push_ack_if #(.data_t(doneSt)) endsRcvDone();

    assign `A2C_HDL_BOUNDARY_DLY endsRcvDone_push = endsRcvDone.push;
    assign `A2C_HDL_BOUNDARY_DLY endsRcvDone_data = endsRcvDone.data;
    assign `A2C_HDL_BOUNDARY_DLY endsRcvDone.ack = endsRcvDone_ack;

    axi4StreamBench dut (
        .sndDone(sndDone), // a2c_push_ack_if.src
        .rcvDone(rcvDone), // a2c_push_ack_if.src
        .endsSndDone(endsSndDone), // a2c_push_ack_if.src
        .endsRcvDone(endsRcvDone), // a2c_push_ack_if.src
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
    push_ack_xcheck sndDone_xcheck (.clk(clk), .rst_n(rst_n), .intf(sndDone));
    push_ack_xcheck rcvDone_xcheck (.clk(clk), .rst_n(rst_n), .intf(rcvDone));
    push_ack_xcheck endsSndDone_xcheck (.clk(clk), .rst_n(rst_n), .intf(endsSndDone));
    push_ack_xcheck endsRcvDone_xcheck (.clk(clk), .rst_n(rst_n), .intf(endsRcvDone));
    `endif

endmodule : axi4StreamBench_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _AXI4STREAMBENCH_HDL_SV_WRAPPER_SV_GUARD_
