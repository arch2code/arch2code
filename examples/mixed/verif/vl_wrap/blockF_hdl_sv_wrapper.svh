`ifndef _BLOCKF_HDL_SV_WRAPPER_SVH_GUARD_
`define _BLOCKF_HDL_SV_WRAPPER_SVH_GUARD_

// GENERATED_CODE_PARAM --block=blockF
// GENERATED_CODE_BEGIN --template=module_hdl_sv_wrapper --section=body

`include "hdlBoundary.svh"

module blockF_hdl_sv_wrapper
    // Generated Import package statement(s)
    import mixed_package::*;
    import mixedBlockC_package::*;
#(
    parameter bob,
    parameter fred
) (
    // rdy_vld_if.src
    output bit cStuffIf_vld,
    output bit [4:0] cStuffIf_data,
    input bit cStuffIf_rdy,

    // rdy_vld_if.dst
    input bit dStuffIf_vld,
    input bit [6:0] dStuffIf_data,
    output bit dStuffIf_rdy,

    // rdy_vld_if.dst
    input bit dSin_vld,
    input bit [6:0] dSin_data,
    output bit dSin_rdy,

    // rdy_vld_if.src
    output bit dSout_vld,
    output bit [6:0] dSout_data,
    input bit dSout_rdy,

    // status_if.dst
    input bit [6:0] rwD_data,

    // status_if.dst [REGARR_N]
    input bit [6:0] rwArr_0_data,
    input bit [6:0] rwArr_1_data,
    input bit [6:0] rwArr_2_data,
    input bit [6:0] rwArr_3_data,

    // external_reg_if.dst
    input bit [6:0] extFArr_wdata,
    output bit [6:0] extFArr_rdata,
    input bit [1:0] extFArr_write,

    // status_if.src
    output bit [6:0] roFArr_data,

    input clk,
    input rst_n
);
    // rdy_vld_if.src
    rdy_vld_if #(.data_t(seeSt)) cStuffIf();

    assign `A2C_HDL_BOUNDARY_DLY cStuffIf_vld = cStuffIf.vld;
    assign `A2C_HDL_BOUNDARY_DLY cStuffIf_data = cStuffIf.data;
    assign `A2C_HDL_BOUNDARY_DLY cStuffIf.rdy = cStuffIf_rdy;

    // rdy_vld_if.dst
    rdy_vld_if #(.data_t(dSt)) dStuffIf();

    assign `A2C_HDL_BOUNDARY_DLY dStuffIf.vld = dStuffIf_vld;
    assign `A2C_HDL_BOUNDARY_DLY dStuffIf.data = dStuffIf_data;
    assign `A2C_HDL_BOUNDARY_DLY dStuffIf_rdy = dStuffIf.rdy;

    // rdy_vld_if.dst
    rdy_vld_if #(.data_t(dSt)) dSin();

    assign `A2C_HDL_BOUNDARY_DLY dSin.vld = dSin_vld;
    assign `A2C_HDL_BOUNDARY_DLY dSin.data = dSin_data;
    assign `A2C_HDL_BOUNDARY_DLY dSin_rdy = dSin.rdy;

    // rdy_vld_if.src
    rdy_vld_if #(.data_t(dSt)) dSout();

    assign `A2C_HDL_BOUNDARY_DLY dSout_vld = dSout.vld;
    assign `A2C_HDL_BOUNDARY_DLY dSout_data = dSout.data;
    assign `A2C_HDL_BOUNDARY_DLY dSout.rdy = dSout_rdy;

    // status_if.dst
    status_if #(.data_t(dRegSt)) rwD();

    assign `A2C_HDL_BOUNDARY_DLY rwD.data = rwD_data;

    // status_if.dst [REGARR_N]
    status_if #(.data_t(dRegSt)) rwArr [REGARR_N]();

    assign `A2C_HDL_BOUNDARY_DLY rwArr[0].data = rwArr_0_data;
    assign `A2C_HDL_BOUNDARY_DLY rwArr[1].data = rwArr_1_data;
    assign `A2C_HDL_BOUNDARY_DLY rwArr[2].data = rwArr_2_data;
    assign `A2C_HDL_BOUNDARY_DLY rwArr[3].data = rwArr_3_data;

    // external_reg_if.dst
    external_reg_if #(.data_t(dRegSt)) extFArr();

    assign `A2C_HDL_BOUNDARY_DLY extFArr.wdata = extFArr_wdata;
    assign `A2C_HDL_BOUNDARY_DLY extFArr_rdata = extFArr.rdata;
    assign `A2C_HDL_BOUNDARY_DLY extFArr.write = extFArr_write;

    // status_if.src
    status_if #(.data_t(dRegSt)) roFArr();

    assign `A2C_HDL_BOUNDARY_DLY roFArr_data = roFArr.data;

    blockF #(.bob(bob), .fred(fred)) dut (
        .cStuffIf(cStuffIf), // rdy_vld_if.src
        .dStuffIf(dStuffIf), // rdy_vld_if.dst
        .dSin(dSin), // rdy_vld_if.dst
        .dSout(dSout), // rdy_vld_if.src
        .rwD(rwD), // status_if.dst
        .rwArr(rwArr), // status_if.dst [REGARR_N]
        .extFArr(extFArr), // external_reg_if.dst
        .roFArr(roFArr), // status_if.src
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
    rdy_vld_xcheck cStuffIf_xcheck (.clk(clk), .rst_n(rst_n), .intf(cStuffIf));
    rdy_vld_xcheck dStuffIf_xcheck (.clk(clk), .rst_n(rst_n), .intf(dStuffIf));
    rdy_vld_xcheck dSin_xcheck (.clk(clk), .rst_n(rst_n), .intf(dSin));
    rdy_vld_xcheck dSout_xcheck (.clk(clk), .rst_n(rst_n), .intf(dSout));
    status_xcheck rwD_xcheck (.clk(clk), .rst_n(rst_n), .intf(rwD));
    status_xcheck rwArr_0_xcheck (.clk(clk), .rst_n(rst_n), .intf(rwArr[0]));
    status_xcheck rwArr_1_xcheck (.clk(clk), .rst_n(rst_n), .intf(rwArr[1]));
    status_xcheck rwArr_2_xcheck (.clk(clk), .rst_n(rst_n), .intf(rwArr[2]));
    status_xcheck rwArr_3_xcheck (.clk(clk), .rst_n(rst_n), .intf(rwArr[3]));
    external_reg_xcheck extFArr_xcheck (.clk(clk), .rst_n(rst_n), .intf(extFArr));
    status_xcheck roFArr_xcheck (.clk(clk), .rst_n(rst_n), .intf(roFArr));
    `endif
    `endif

endmodule : blockF_hdl_sv_wrapper

// GENERATED_CODE_END

`endif // _BLOCKF_HDL_SV_WRAPPER_SVH_GUARD_
