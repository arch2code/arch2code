`ifndef _BLOCKA_HDL_SV_WRAPPER_SV_GUARD_
`define _BLOCKA_HDL_SV_WRAPPER_SV_GUARD_

// GENERATED_CODE_PARAM --block=blockA
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper

`include "hdlBoundary.svh"

module blockA_hdl_sv_wrapper
    // Generated Import package statement(s)
    import mixedInclude_package::*;
    import mixedBlockC_package::*;
    import mixed_package::*;
(
    // a2c_req_ack_if.src
    output bit aStuffIf_req,
    output bit [3:0] aStuffIf_data,
    input bit aStuffIf_ack,
    input bit aStuffIf_rdata,

    // a2c_rdy_vld_if.src
    output bit cStuffIf_vld,
    output bit [4:0] cStuffIf_data,
    input bit cStuffIf_rdy,

    // a2c_notify_ack_if.src
    output bit startDone_notify,
    input bit startDone_ack,

    // a2c_rdy_vld_if.src
    output bit dupIf_vld,
    output bit [4:0] dupIf_data,
    input bit dupIf_rdy,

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
    // a2c_req_ack_if.src
    a2c_req_ack_if #(.data_t(aSt), .rdata_t(aASt)) aStuffIf();

    assign `A2C_HDL_BOUNDARY_DLY aStuffIf_req = aStuffIf.req;
    assign `A2C_HDL_BOUNDARY_DLY aStuffIf_data = aStuffIf.data;
    assign `A2C_HDL_BOUNDARY_DLY aStuffIf.ack = aStuffIf_ack;
    assign `A2C_HDL_BOUNDARY_DLY aStuffIf.rdata = aStuffIf_rdata;

    // a2c_rdy_vld_if.src
    a2c_rdy_vld_if #(.data_t(seeSt)) cStuffIf();

    assign `A2C_HDL_BOUNDARY_DLY cStuffIf_vld = cStuffIf.vld;
    assign `A2C_HDL_BOUNDARY_DLY cStuffIf_data = cStuffIf.data;
    assign `A2C_HDL_BOUNDARY_DLY cStuffIf.rdy = cStuffIf_rdy;

    // a2c_notify_ack_if.src
    a2c_notify_ack_if #() startDone();

    assign `A2C_HDL_BOUNDARY_DLY startDone_notify = startDone.notify;
    assign `A2C_HDL_BOUNDARY_DLY startDone.ack = startDone_ack;

    // a2c_rdy_vld_if.src
    a2c_rdy_vld_if #(.data_t(seeSt)) dupIf();

    assign `A2C_HDL_BOUNDARY_DLY dupIf_vld = dupIf.vld;
    assign `A2C_HDL_BOUNDARY_DLY dupIf_data = dupIf.data;
    assign `A2C_HDL_BOUNDARY_DLY dupIf.rdy = dupIf_rdy;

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

    blockA dut (
        .aStuffIf(aStuffIf), // a2c_req_ack_if.src
        .cStuffIf(cStuffIf), // a2c_rdy_vld_if.src
        .startDone(startDone), // a2c_notify_ack_if.src
        .dupIf(dupIf), // a2c_rdy_vld_if.src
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
    req_ack_xcheck aStuffIf_xcheck (.clk(clk), .rst_n(rst_n), .intf(aStuffIf));
    rdy_vld_xcheck cStuffIf_xcheck (.clk(clk), .rst_n(rst_n), .intf(cStuffIf));
    notify_ack_xcheck startDone_xcheck (.clk(clk), .rst_n(rst_n), .intf(startDone));
    rdy_vld_xcheck dupIf_xcheck (.clk(clk), .rst_n(rst_n), .intf(dupIf));
    apb_xcheck apbReg_xcheck (.clk(clk), .rst_n(rst_n), .intf(apbReg));
    `endif

endmodule : blockA_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _BLOCKA_HDL_SV_WRAPPER_SV_GUARD_
