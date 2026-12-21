// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=pushAckRelay
// GENERATED_CODE_BEGIN --template=uvmTb --section=header

`timescale 1ns/1ps

module pushAckRelay_uvm_tb
    import uvm_pkg::*;
    import pushAckRelay_uvm_test_pkg::*;

// GENERATED_CODE_END

// further package imports here

// GENERATED_CODE_BEGIN --template=uvmTb --section=body

(
    // push_ack_if.dst on the DUT
    output bit inA_push,
    output bit inA_data,
    input  bit inA_ack,

    // push_ack_if.dst on the DUT
    output bit inB_push,
    output bit [$bits(bfmBenchTypes_package::pay37St)-1:0] inB_data,
    input  bit inB_ack,

    // push_ack_if.dst on the DUT
    output bit inC_push,
    output bit [$bits(bfmBenchTypes_package::pay130St)-1:0] inC_data,
    input  bit inC_ack,

    // push_ack_if.src on the DUT
    input  bit outA_push,
    input  bit outA_data,
    output bit outA_ack,

    // push_ack_if.src on the DUT
    input  bit outB_push,
    input  bit [$bits(bfmBenchTypes_package::pay37St)-1:0] outB_data,
    output bit outB_ack,

    // push_ack_if.src on the DUT
    input  bit outC_push,
    input  bit [$bits(bfmBenchTypes_package::pay130St)-1:0] outC_data,
    output bit outC_ack,

    input clk,
    input rst_n,

    // completion, read by the SystemC side
    output bit uvm_done,
    output bit [31:0] uvm_errors,
    output bit rtl_dut,
    output bit model_dut,
    output bit uvm_reset_req
);

    push_ack_if #(.data_t(bfmBenchTypes_package::pay1St)) inA();
    push_ack_if #(.data_t(bfmBenchTypes_package::pay37St)) inB();
    push_ack_if #(.data_t(bfmBenchTypes_package::pay130St)) inC();
    push_ack_if #(.data_t(bfmBenchTypes_package::pay1St)) outA();
    push_ack_if #(.data_t(bfmBenchTypes_package::pay37St)) outB();
    push_ack_if #(.data_t(bfmBenchTypes_package::pay130St)) outC();
    a2c_clk_if clk_if(.clk(clk), .rst_n(rst_n));

`ifdef A2C_UVM_BOTH_DUT
    push_ack_if #(.data_t(bfmBenchTypes_package::pay1St)) inA_model();
    push_ack_if #(.data_t(bfmBenchTypes_package::pay37St)) inB_model();
    push_ack_if #(.data_t(bfmBenchTypes_package::pay130St)) inC_model();
    push_ack_if #(.data_t(bfmBenchTypes_package::pay1St)) outA_model();
    push_ack_if #(.data_t(bfmBenchTypes_package::pay37St)) outB_model();
    push_ack_if #(.data_t(bfmBenchTypes_package::pay130St)) outC_model();

    pushAckRelay_hdl_sv_wrapper dut (
        .inA_push(inA.push),
        .inA_data(inA.data),
        .inA_ack(inA.ack),
        .inB_push(inB.push),
        .inB_data(inB.data),
        .inB_ack(inB.ack),
        .inC_push(inC.push),
        .inC_data(inC.data),
        .inC_ack(inC.ack),
        .outA_push(outA.push),
        .outA_data(outA.data),
        .outA_ack(outA.ack),
        .outB_push(outB.push),
        .outB_data(outB.data),
        .outB_ack(outB.ack),
        .outC_push(outC.push),
        .outC_data(outC.data),
        .outC_ack(outC.ack),
        .clk(clk),
        .rst_n(rst_n)
    );

    assign inA_push = inA_model.push;
    assign inA_data = inA_model.data;
    assign inA_model.ack = inA_ack;
    assign inB_push = inB_model.push;
    assign inB_data = inB_model.data;
    assign inB_model.ack = inB_ack;
    assign inC_push = inC_model.push;
    assign inC_data = inC_model.data;
    assign inC_model.ack = inC_ack;
    assign outA_model.push = outA_push;
    assign outA_model.data = outA_data;
    assign outA_ack = outA_model.ack;
    assign outB_model.push = outB_push;
    assign outB_model.data = outB_data;
    assign outB_ack = outB_model.ack;
    assign outC_model.push = outC_push;
    assign outC_model.data = outC_data;
    assign outC_ack = outC_model.ack;
    assign rtl_dut = 1'b1;
    assign model_dut = 1'b1;
    assign uvm_reset_req = 1'b0;
`elsif A2C_UVM_RTL_DUT
    pushAckRelay_hdl_sv_wrapper dut (
        .inA_push(inA.push),
        .inA_data(inA.data),
        .inA_ack(inA.ack),
        .inB_push(inB.push),
        .inB_data(inB.data),
        .inB_ack(inB.ack),
        .inC_push(inC.push),
        .inC_data(inC.data),
        .inC_ack(inC.ack),
        .outA_push(outA.push),
        .outA_data(outA.data),
        .outA_ack(outA.ack),
        .outB_push(outB.push),
        .outB_data(outB.data),
        .outB_ack(outB.ack),
        .outC_push(outC.push),
        .outC_data(outC.data),
        .outC_ack(outC.ack),
        .clk(clk),
        .rst_n(rst_n)
    );

    assign inA_push = 1'b0;
    assign inA_data = 1'b0;
    assign inB_push = 1'b0;
    assign inB_data = '0;
    assign inC_push = 1'b0;
    assign inC_data = '0;
    assign outA_ack = 1'b0;
    assign outB_ack = 1'b0;
    assign outC_ack = 1'b0;
    assign rtl_dut = 1'b1;
    assign model_dut = 1'b0;
    assign uvm_reset_req = clk_if.reset_request;
`else
    assign inA_push = inA.push;
    assign inA_data = inA.data;
    assign inA.ack = inA_ack;
    assign inB_push = inB.push;
    assign inB_data = inB.data;
    assign inB.ack = inB_ack;
    assign inC_push = inC.push;
    assign inC_data = inC.data;
    assign inC.ack = inC_ack;
    assign outA.push = outA_push;
    assign outA.data = outA_data;
    assign outA_ack = outA.ack;
    assign outB.push = outB_push;
    assign outB.data = outB_data;
    assign outB_ack = outB.ack;
    assign outC.push = outC_push;
    assign outC.data = outC_data;
    assign outC_ack = outC.ack;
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
        uvm_config_db#(pushAckRelay_uvm_pkg::inA_vif_t)::set(null, "uvm_test_top.*", "inA", inA);
        uvm_config_db#(pushAckRelay_uvm_pkg::inB_vif_t)::set(null, "uvm_test_top.*", "inB", inB);
        uvm_config_db#(pushAckRelay_uvm_pkg::inC_vif_t)::set(null, "uvm_test_top.*", "inC", inC);
        uvm_config_db#(pushAckRelay_uvm_pkg::outA_vif_t)::set(null, "uvm_test_top.*", "outA", outA);
        uvm_config_db#(pushAckRelay_uvm_pkg::outB_vif_t)::set(null, "uvm_test_top.*", "outB", outB);
        uvm_config_db#(pushAckRelay_uvm_pkg::outC_vif_t)::set(null, "uvm_test_top.*", "outC", outC);
        uvm_config_db#(virtual a2c_clk_if)::set(null, "uvm_test_top.*", "clk", clk_if);
`ifdef A2C_UVM_BOTH_DUT
        uvm_config_db#(pushAckRelay_uvm_pkg::inA_vif_t)::set(null, "uvm_test_top.*", "inA_model", inA_model);
        uvm_config_db#(pushAckRelay_uvm_pkg::inB_vif_t)::set(null, "uvm_test_top.*", "inB_model", inB_model);
        uvm_config_db#(pushAckRelay_uvm_pkg::inC_vif_t)::set(null, "uvm_test_top.*", "inC_model", inC_model);
        uvm_config_db#(pushAckRelay_uvm_pkg::outA_vif_t)::set(null, "uvm_test_top.*", "outA_model", outA_model);
        uvm_config_db#(pushAckRelay_uvm_pkg::outB_vif_t)::set(null, "uvm_test_top.*", "outB_model", outB_model);
        uvm_config_db#(pushAckRelay_uvm_pkg::outC_vif_t)::set(null, "uvm_test_top.*", "outC_model", outC_model);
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

endmodule : pushAckRelay_uvm_tb

// GENERATED_CODE_END
