`ifndef _RDYVLDCLK2BENCH_HDL_SV_WRAPPER_SV_GUARD_
`define _RDYVLDCLK2BENCH_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=rdyVldClk2Bench
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module rdyVldClk2Bench_hdl_sv_wrapper
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
(
    // push_ack_if.src
    output bit sndDone_push,
    output bit [1:0] sndDone_data,
    input bit sndDone_ack,

    // push_ack_if.src
    output bit rcvDone_push,
    output bit [1:0] rcvDone_data,
    input bit rcvDone_ack,

    input clk2,
    input rst2_n
);
    // push_ack_if.src
    push_ack_if #(.data_t(doneSt)) sndDone();

    assign `A2C_HDL_BOUNDARY_DLY sndDone_push = sndDone.push;
    assign `A2C_HDL_BOUNDARY_DLY sndDone_data = sndDone.data;
    assign `A2C_HDL_BOUNDARY_DLY sndDone.ack = sndDone_ack;

    // push_ack_if.src
    push_ack_if #(.data_t(doneSt)) rcvDone();

    assign `A2C_HDL_BOUNDARY_DLY rcvDone_push = rcvDone.push;
    assign `A2C_HDL_BOUNDARY_DLY rcvDone_data = rcvDone.data;
    assign `A2C_HDL_BOUNDARY_DLY rcvDone.ack = rcvDone_ack;

    rdyVldClk2Bench dut (
        .sndDone(sndDone), // push_ack_if.src
        .rcvDone(rcvDone), // push_ack_if.src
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
    `ifndef SYNTHESIS
    push_ack_xcheck sndDone_xcheck (.clk(clk2), .rst_n(rst2_n), .intf(sndDone));
    push_ack_xcheck rcvDone_xcheck (.clk(clk2), .rst_n(rst2_n), .intf(rcvDone));
    `endif
    `endif

endmodule : rdyVldClk2Bench_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _RDYVLDCLK2BENCH_HDL_SV_WRAPPER_SV_GUARD_
