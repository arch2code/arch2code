// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldRelay
// GENERATED_CODE_BEGIN --template=uvmTb --section=header

`timescale 1ns/1ps

module rdyVldRelay_uvm_tb
    import uvm_pkg::*;
    import rdyVldRelay_uvm_test_pkg::*;

// GENERATED_CODE_END

// further package imports here

// GENERATED_CODE_BEGIN --template=uvmTb --section=body

(
    // rdy_vld_if.dst on the DUT
    output bit inA_vld,
    output bit inA_data,
    input  bit inA_rdy,

    // rdy_vld_if.dst on the DUT
    output bit inB_vld,
    output bit [$bits(bfmBenchTypes_package::pay37St)-1:0] inB_data,
    input  bit inB_rdy,

    // rdy_vld_if.dst on the DUT
    output bit inC_vld,
    output bit [$bits(bfmBenchTypes_package::pay130St)-1:0] inC_data,
    input  bit inC_rdy,

    // rdy_vld_if.dst on the DUT
    output bit inN_vld,
    output bit [$bits(bfmBenchTypes_package::pay37St)-1:0] inN_data,
    input  bit inN_rdy,

    // rdy_vld_if.dst on the DUT
    output bit inM1_vld,
    output bit [$bits(bfmBenchTypes_package::pay64St)-1:0] inM1_data,
    input  bit inM1_rdy,

    // rdy_vld_if.dst on the DUT
    output bit inM2_vld,
    output bit [$bits(bfmBenchTypes_package::pay64St)-1:0] inM2_data,
    input  bit inM2_rdy,

    // rdy_vld_if.dst on the DUT
    output bit inM4_vld,
    output bit [$bits(bfmBenchTypes_package::pay64St)-1:0] inM4_data,
    input  bit inM4_rdy,

    // rdy_vld_if.src on the DUT
    input  bit outA_vld,
    input  bit outA_data,
    output bit outA_rdy,

    // rdy_vld_if.src on the DUT
    input  bit outB_vld,
    input  bit [$bits(bfmBenchTypes_package::pay37St)-1:0] outB_data,
    output bit outB_rdy,

    // rdy_vld_if.src on the DUT
    input  bit outC_vld,
    input  bit [$bits(bfmBenchTypes_package::pay130St)-1:0] outC_data,
    output bit outC_rdy,

    // rdy_vld_if.src on the DUT
    input  bit outN_vld,
    input  bit [$bits(bfmBenchTypes_package::pay37St)-1:0] outN_data,
    output bit outN_rdy,

    // rdy_vld_if.src on the DUT
    input  bit outM1_vld,
    input  bit [$bits(bfmBenchTypes_package::pay64St)-1:0] outM1_data,
    output bit outM1_rdy,

    // rdy_vld_if.src on the DUT
    input  bit outM2_vld,
    input  bit [$bits(bfmBenchTypes_package::pay64St)-1:0] outM2_data,
    output bit outM2_rdy,

    // rdy_vld_if.src on the DUT
    input  bit outM4_vld,
    input  bit [$bits(bfmBenchTypes_package::pay64St)-1:0] outM4_data,
    output bit outM4_rdy,

    input clk,
    input rst_n,

    // completion, read by the SystemC side
    output bit uvm_done,
    output bit [31:0] uvm_errors,
    output bit rtl_dut,
    output bit model_dut,
    output bit uvm_reset_req
);

    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay1St)) inA();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay37St)) inB();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay130St)) inC();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay37St)) inN();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay64St)) inM1();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay64St)) inM2();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay64St)) inM4();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay1St)) outA();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay37St)) outB();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay130St)) outC();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay37St)) outN();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay64St)) outM1();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay64St)) outM2();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay64St)) outM4();
    a2c_clk_if clk_if(.clk(clk), .rst_n(rst_n));

`ifdef A2C_UVM_BOTH_DUT
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay1St)) inA_model();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay37St)) inB_model();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay130St)) inC_model();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay37St)) inN_model();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay64St)) inM1_model();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay64St)) inM2_model();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay64St)) inM4_model();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay1St)) outA_model();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay37St)) outB_model();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay130St)) outC_model();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay37St)) outN_model();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay64St)) outM1_model();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay64St)) outM2_model();
    rdy_vld_if #(.data_t(bfmBenchTypes_package::pay64St)) outM4_model();

    rdyVldRelay_hdl_sv_wrapper dut (
        .inA_vld(inA.vld),
        .inA_data(inA.data),
        .inA_rdy(inA.rdy),
        .inB_vld(inB.vld),
        .inB_data(inB.data),
        .inB_rdy(inB.rdy),
        .inC_vld(inC.vld),
        .inC_data(inC.data),
        .inC_rdy(inC.rdy),
        .inN_vld(inN.vld),
        .inN_data(inN.data),
        .inN_rdy(inN.rdy),
        .inM1_vld(inM1.vld),
        .inM1_data(inM1.data),
        .inM1_rdy(inM1.rdy),
        .inM2_vld(inM2.vld),
        .inM2_data(inM2.data),
        .inM2_rdy(inM2.rdy),
        .inM4_vld(inM4.vld),
        .inM4_data(inM4.data),
        .inM4_rdy(inM4.rdy),
        .outA_vld(outA.vld),
        .outA_data(outA.data),
        .outA_rdy(outA.rdy),
        .outB_vld(outB.vld),
        .outB_data(outB.data),
        .outB_rdy(outB.rdy),
        .outC_vld(outC.vld),
        .outC_data(outC.data),
        .outC_rdy(outC.rdy),
        .outN_vld(outN.vld),
        .outN_data(outN.data),
        .outN_rdy(outN.rdy),
        .outM1_vld(outM1.vld),
        .outM1_data(outM1.data),
        .outM1_rdy(outM1.rdy),
        .outM2_vld(outM2.vld),
        .outM2_data(outM2.data),
        .outM2_rdy(outM2.rdy),
        .outM4_vld(outM4.vld),
        .outM4_data(outM4.data),
        .outM4_rdy(outM4.rdy),
        .clk(clk),
        .rst_n(rst_n)
    );

    assign inA_vld = inA_model.vld;
    assign inA_data = inA_model.data;
    assign inA_model.rdy = inA_rdy;
    assign inB_vld = inB_model.vld;
    assign inB_data = inB_model.data;
    assign inB_model.rdy = inB_rdy;
    assign inC_vld = inC_model.vld;
    assign inC_data = inC_model.data;
    assign inC_model.rdy = inC_rdy;
    assign inN_vld = inN_model.vld;
    assign inN_data = inN_model.data;
    assign inN_model.rdy = inN_rdy;
    assign inM1_vld = inM1_model.vld;
    assign inM1_data = inM1_model.data;
    assign inM1_model.rdy = inM1_rdy;
    assign inM2_vld = inM2_model.vld;
    assign inM2_data = inM2_model.data;
    assign inM2_model.rdy = inM2_rdy;
    assign inM4_vld = inM4_model.vld;
    assign inM4_data = inM4_model.data;
    assign inM4_model.rdy = inM4_rdy;
    assign outA_model.vld = outA_vld;
    assign outA_model.data = outA_data;
    assign outA_rdy = outA_model.rdy;
    assign outB_model.vld = outB_vld;
    assign outB_model.data = outB_data;
    assign outB_rdy = outB_model.rdy;
    assign outC_model.vld = outC_vld;
    assign outC_model.data = outC_data;
    assign outC_rdy = outC_model.rdy;
    assign outN_model.vld = outN_vld;
    assign outN_model.data = outN_data;
    assign outN_rdy = outN_model.rdy;
    assign outM1_model.vld = outM1_vld;
    assign outM1_model.data = outM1_data;
    assign outM1_rdy = outM1_model.rdy;
    assign outM2_model.vld = outM2_vld;
    assign outM2_model.data = outM2_data;
    assign outM2_rdy = outM2_model.rdy;
    assign outM4_model.vld = outM4_vld;
    assign outM4_model.data = outM4_data;
    assign outM4_rdy = outM4_model.rdy;
    assign rtl_dut = 1'b1;
    assign model_dut = 1'b1;
    assign uvm_reset_req = 1'b0;
`elsif A2C_UVM_RTL_DUT
    rdyVldRelay_hdl_sv_wrapper dut (
        .inA_vld(inA.vld),
        .inA_data(inA.data),
        .inA_rdy(inA.rdy),
        .inB_vld(inB.vld),
        .inB_data(inB.data),
        .inB_rdy(inB.rdy),
        .inC_vld(inC.vld),
        .inC_data(inC.data),
        .inC_rdy(inC.rdy),
        .inN_vld(inN.vld),
        .inN_data(inN.data),
        .inN_rdy(inN.rdy),
        .inM1_vld(inM1.vld),
        .inM1_data(inM1.data),
        .inM1_rdy(inM1.rdy),
        .inM2_vld(inM2.vld),
        .inM2_data(inM2.data),
        .inM2_rdy(inM2.rdy),
        .inM4_vld(inM4.vld),
        .inM4_data(inM4.data),
        .inM4_rdy(inM4.rdy),
        .outA_vld(outA.vld),
        .outA_data(outA.data),
        .outA_rdy(outA.rdy),
        .outB_vld(outB.vld),
        .outB_data(outB.data),
        .outB_rdy(outB.rdy),
        .outC_vld(outC.vld),
        .outC_data(outC.data),
        .outC_rdy(outC.rdy),
        .outN_vld(outN.vld),
        .outN_data(outN.data),
        .outN_rdy(outN.rdy),
        .outM1_vld(outM1.vld),
        .outM1_data(outM1.data),
        .outM1_rdy(outM1.rdy),
        .outM2_vld(outM2.vld),
        .outM2_data(outM2.data),
        .outM2_rdy(outM2.rdy),
        .outM4_vld(outM4.vld),
        .outM4_data(outM4.data),
        .outM4_rdy(outM4.rdy),
        .clk(clk),
        .rst_n(rst_n)
    );

    assign inA_vld = 1'b0;
    assign inA_data = 1'b0;
    assign inB_vld = 1'b0;
    assign inB_data = '0;
    assign inC_vld = 1'b0;
    assign inC_data = '0;
    assign inN_vld = 1'b0;
    assign inN_data = '0;
    assign inM1_vld = 1'b0;
    assign inM1_data = '0;
    assign inM2_vld = 1'b0;
    assign inM2_data = '0;
    assign inM4_vld = 1'b0;
    assign inM4_data = '0;
    assign outA_rdy = 1'b0;
    assign outB_rdy = 1'b0;
    assign outC_rdy = 1'b0;
    assign outN_rdy = 1'b0;
    assign outM1_rdy = 1'b0;
    assign outM2_rdy = 1'b0;
    assign outM4_rdy = 1'b0;
    assign rtl_dut = 1'b1;
    assign model_dut = 1'b0;
    assign uvm_reset_req = clk_if.reset_request;
`else
    assign inA_vld = inA.vld;
    assign inA_data = inA.data;
    assign inA.rdy = inA_rdy;
    assign inB_vld = inB.vld;
    assign inB_data = inB.data;
    assign inB.rdy = inB_rdy;
    assign inC_vld = inC.vld;
    assign inC_data = inC.data;
    assign inC.rdy = inC_rdy;
    assign inN_vld = inN.vld;
    assign inN_data = inN.data;
    assign inN.rdy = inN_rdy;
    assign inM1_vld = inM1.vld;
    assign inM1_data = inM1.data;
    assign inM1.rdy = inM1_rdy;
    assign inM2_vld = inM2.vld;
    assign inM2_data = inM2.data;
    assign inM2.rdy = inM2_rdy;
    assign inM4_vld = inM4.vld;
    assign inM4_data = inM4.data;
    assign inM4.rdy = inM4_rdy;
    assign outA.vld = outA_vld;
    assign outA.data = outA_data;
    assign outA_rdy = outA.rdy;
    assign outB.vld = outB_vld;
    assign outB.data = outB_data;
    assign outB_rdy = outB.rdy;
    assign outC.vld = outC_vld;
    assign outC.data = outC_data;
    assign outC_rdy = outC.rdy;
    assign outN.vld = outN_vld;
    assign outN.data = outN_data;
    assign outN_rdy = outN.rdy;
    assign outM1.vld = outM1_vld;
    assign outM1.data = outM1_data;
    assign outM1_rdy = outM1.rdy;
    assign outM2.vld = outM2_vld;
    assign outM2.data = outM2_data;
    assign outM2_rdy = outM2.rdy;
    assign outM4.vld = outM4_vld;
    assign outM4.data = outM4_data;
    assign outM4_rdy = outM4.rdy;
    assign rtl_dut = 1'b0;
    assign model_dut = 1'b1;
    assign uvm_reset_req = 1'b0;
`endif

    // Each SystemC BFM contract break, such as a model that stalls a
    // backpressure: false producer, becomes an A2C_BFM_CONTRACT UVM_ERROR,
    // which a test can expect with a report catcher (a2c_expected_error).
    // On a lane that also has a monitor, one fault can raise both the
    // monitor's A2C_STALL or A2C_HOLD and A2C_BFM_CONTRACT.
    // UVM owns the verdict on every break, also on one that fails a run
    // outside UVM. SystemC fails the run on any break still queued when
    // run_test() returns.
    import "DPI-C" function string a2c_bfm_contract_break();
    bit bfm_breaks_open = 1'b1;
    always @(negedge clk) begin
        string bfm_break;
        if (bfm_breaks_open) begin
            for (bfm_break = a2c_bfm_contract_break(); bfm_break != ""; bfm_break = a2c_bfm_contract_break()) begin
                uvm_report_error("A2C_BFM_CONTRACT", bfm_break, UVM_NONE);
            end
        end
    end

`ifdef VCS_DEBUG
    // +fsdbTrace dumps this module, the whole SV testbench, or the scope
    // +a2c_waves_scope names. The variable is at module scope, so %m names
    // this module and not the initial block.
    string a2c_waves_scope;
    initial if ($test$plusargs("fsdbTrace")) begin
        if (!$value$plusargs("a2c_waves_scope=%s", a2c_waves_scope)) a2c_waves_scope = $sformatf("%m");
        $display("A2C_WAVES: dumping %s", a2c_waves_scope);
        $fsdbDumpvars(0, "instance=", a2c_waves_scope, "+all");
    end
`endif

    // run_test() returns after the report phase because finish_on_completion
    // is off, and SystemC ends the simulation through its end-of-test vote.
    // A UVM_FATAL calls $finish inside run_test(), so uvm_done stays low and
    // the SystemC side fails the run.
    initial begin
        uvm_report_server srv;
        uvm_done = 1'b0;
        uvm_errors = '0;
        uvm_config_db#(rdyVldRelay_uvm_pkg::inA_vif_t)::set(null, "uvm_test_top.*", "inA", inA);
        uvm_config_db#(rdyVldRelay_uvm_pkg::inB_vif_t)::set(null, "uvm_test_top.*", "inB", inB);
        uvm_config_db#(rdyVldRelay_uvm_pkg::inC_vif_t)::set(null, "uvm_test_top.*", "inC", inC);
        uvm_config_db#(rdyVldRelay_uvm_pkg::inN_vif_t)::set(null, "uvm_test_top.*", "inN", inN);
        uvm_config_db#(rdyVldRelay_uvm_pkg::inM1_vif_t)::set(null, "uvm_test_top.*", "inM1", inM1);
        uvm_config_db#(rdyVldRelay_uvm_pkg::inM2_vif_t)::set(null, "uvm_test_top.*", "inM2", inM2);
        uvm_config_db#(rdyVldRelay_uvm_pkg::inM4_vif_t)::set(null, "uvm_test_top.*", "inM4", inM4);
        uvm_config_db#(rdyVldRelay_uvm_pkg::outA_vif_t)::set(null, "uvm_test_top.*", "outA", outA);
        uvm_config_db#(rdyVldRelay_uvm_pkg::outB_vif_t)::set(null, "uvm_test_top.*", "outB", outB);
        uvm_config_db#(rdyVldRelay_uvm_pkg::outC_vif_t)::set(null, "uvm_test_top.*", "outC", outC);
        uvm_config_db#(rdyVldRelay_uvm_pkg::outN_vif_t)::set(null, "uvm_test_top.*", "outN", outN);
        uvm_config_db#(rdyVldRelay_uvm_pkg::outM1_vif_t)::set(null, "uvm_test_top.*", "outM1", outM1);
        uvm_config_db#(rdyVldRelay_uvm_pkg::outM2_vif_t)::set(null, "uvm_test_top.*", "outM2", outM2);
        uvm_config_db#(rdyVldRelay_uvm_pkg::outM4_vif_t)::set(null, "uvm_test_top.*", "outM4", outM4);
        uvm_config_db#(virtual a2c_clk_if)::set(null, "uvm_test_top.*", "clk", clk_if);
`ifdef A2C_UVM_BOTH_DUT
        uvm_config_db#(rdyVldRelay_uvm_pkg::inA_vif_t)::set(null, "uvm_test_top.*", "inA_model", inA_model);
        uvm_config_db#(rdyVldRelay_uvm_pkg::inB_vif_t)::set(null, "uvm_test_top.*", "inB_model", inB_model);
        uvm_config_db#(rdyVldRelay_uvm_pkg::inC_vif_t)::set(null, "uvm_test_top.*", "inC_model", inC_model);
        uvm_config_db#(rdyVldRelay_uvm_pkg::inN_vif_t)::set(null, "uvm_test_top.*", "inN_model", inN_model);
        uvm_config_db#(rdyVldRelay_uvm_pkg::inM1_vif_t)::set(null, "uvm_test_top.*", "inM1_model", inM1_model);
        uvm_config_db#(rdyVldRelay_uvm_pkg::inM2_vif_t)::set(null, "uvm_test_top.*", "inM2_model", inM2_model);
        uvm_config_db#(rdyVldRelay_uvm_pkg::inM4_vif_t)::set(null, "uvm_test_top.*", "inM4_model", inM4_model);
        uvm_config_db#(rdyVldRelay_uvm_pkg::outA_vif_t)::set(null, "uvm_test_top.*", "outA_model", outA_model);
        uvm_config_db#(rdyVldRelay_uvm_pkg::outB_vif_t)::set(null, "uvm_test_top.*", "outB_model", outB_model);
        uvm_config_db#(rdyVldRelay_uvm_pkg::outC_vif_t)::set(null, "uvm_test_top.*", "outC_model", outC_model);
        uvm_config_db#(rdyVldRelay_uvm_pkg::outN_vif_t)::set(null, "uvm_test_top.*", "outN_model", outN_model);
        uvm_config_db#(rdyVldRelay_uvm_pkg::outM1_vif_t)::set(null, "uvm_test_top.*", "outM1_model", outM1_model);
        uvm_config_db#(rdyVldRelay_uvm_pkg::outM2_vif_t)::set(null, "uvm_test_top.*", "outM2_model", outM2_model);
        uvm_config_db#(rdyVldRelay_uvm_pkg::outM4_vif_t)::set(null, "uvm_test_top.*", "outM4_model", outM4_model);
        uvm_config_db#(bit)::set(null, "uvm_test_top.*", "a2c_dual_dut", 1'b1);
`else
        uvm_config_db#(bit)::set(null, "uvm_test_top.*", "a2c_dual_dut", 1'b0);
`endif
`ifdef A2C_UVM_BOTH_DUT
        uvm_config_db#(bit)::set(null, "uvm_test_top.*", "a2c_model_dut", 1'b0);
`elsif A2C_UVM_RTL_DUT
        uvm_config_db#(bit)::set(null, "uvm_test_top.*", "a2c_model_dut", 1'b0);
`else
        uvm_config_db#(bit)::set(null, "uvm_test_top.*", "a2c_model_dut", 1'b1);
`endif
        uvm_root::get().finish_on_completion = 0;
        run_test();
        bfm_breaks_open = 1'b0;
        srv = uvm_report_server::get_server();
        uvm_errors = srv.get_severity_count(UVM_ERROR) + srv.get_severity_count(UVM_FATAL);
        @(posedge clk);
        uvm_done = 1'b1;
    end

// GENERATED_CODE_END

// user module body here

// GENERATED_CODE_BEGIN --template=uvmTb --section=footer

endmodule : rdyVldRelay_uvm_tb

// GENERATED_CODE_END
