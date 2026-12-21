// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=popAckRelay
// GENERATED_CODE_BEGIN --template=uvmTb --section=header

`timescale 1ns/1ps

module popAckRelay_uvm_tb
    import uvm_pkg::*;
    import popAckRelay_uvm_test_pkg::*;

// GENERATED_CODE_END

// further package imports here

// GENERATED_CODE_BEGIN --template=uvmTb --section=body

(
    // pop_ack_if.dst on the DUT
    output bit inA_pop,
    input  bit inA_ack,
    input  bit inA_rdata,

    // pop_ack_if.dst on the DUT
    output bit inB_pop,
    input  bit inB_ack,
    input  bit [$bits(bfmBenchTypes_package::pay37St)-1:0] inB_rdata,

    // pop_ack_if.dst on the DUT
    output bit inC_pop,
    input  bit inC_ack,
    input  bit [$bits(bfmBenchTypes_package::pay130St)-1:0] inC_rdata,

    // pop_ack_if.src on the DUT
    input  bit outA_pop,
    output bit outA_ack,
    output bit outA_rdata,

    // pop_ack_if.src on the DUT
    input  bit outB_pop,
    output bit outB_ack,
    output bit [$bits(bfmBenchTypes_package::pay37St)-1:0] outB_rdata,

    // pop_ack_if.src on the DUT
    input  bit outC_pop,
    output bit outC_ack,
    output bit [$bits(bfmBenchTypes_package::pay130St)-1:0] outC_rdata,

    input clk,
    input rst_n,

    // completion, read by the SystemC side
    output bit uvm_done,
    output bit [31:0] uvm_errors,
    output bit rtl_dut,
    output bit model_dut,
    output bit uvm_reset_req
);

    pop_ack_if #(.rdata_t(bfmBenchTypes_package::pay1St)) inA();
    pop_ack_if #(.rdata_t(bfmBenchTypes_package::pay37St)) inB();
    pop_ack_if #(.rdata_t(bfmBenchTypes_package::pay130St)) inC();
    pop_ack_if #(.rdata_t(bfmBenchTypes_package::pay1St)) outA();
    pop_ack_if #(.rdata_t(bfmBenchTypes_package::pay37St)) outB();
    pop_ack_if #(.rdata_t(bfmBenchTypes_package::pay130St)) outC();
    a2c_clk_if clk_if(.clk(clk), .rst_n(rst_n));

`ifdef A2C_UVM_BOTH_DUT
    pop_ack_if #(.rdata_t(bfmBenchTypes_package::pay1St)) inA_model();
    pop_ack_if #(.rdata_t(bfmBenchTypes_package::pay37St)) inB_model();
    pop_ack_if #(.rdata_t(bfmBenchTypes_package::pay130St)) inC_model();
    pop_ack_if #(.rdata_t(bfmBenchTypes_package::pay1St)) outA_model();
    pop_ack_if #(.rdata_t(bfmBenchTypes_package::pay37St)) outB_model();
    pop_ack_if #(.rdata_t(bfmBenchTypes_package::pay130St)) outC_model();

    popAckRelay_hdl_sv_wrapper dut (
        .inA_pop(inA.pop),
        .inA_ack(inA.ack),
        .inA_rdata(inA.rdata),
        .inB_pop(inB.pop),
        .inB_ack(inB.ack),
        .inB_rdata(inB.rdata),
        .inC_pop(inC.pop),
        .inC_ack(inC.ack),
        .inC_rdata(inC.rdata),
        .outA_pop(outA.pop),
        .outA_ack(outA.ack),
        .outA_rdata(outA.rdata),
        .outB_pop(outB.pop),
        .outB_ack(outB.ack),
        .outB_rdata(outB.rdata),
        .outC_pop(outC.pop),
        .outC_ack(outC.ack),
        .outC_rdata(outC.rdata),
        .clk(clk),
        .rst_n(rst_n)
    );

    assign inA_pop = inA_model.pop;
    assign inA_model.ack = inA_ack;
    assign inA_model.rdata = inA_rdata;
    assign inB_pop = inB_model.pop;
    assign inB_model.ack = inB_ack;
    assign inB_model.rdata = inB_rdata;
    assign inC_pop = inC_model.pop;
    assign inC_model.ack = inC_ack;
    assign inC_model.rdata = inC_rdata;
    assign outA_model.pop = outA_pop;
    assign outA_ack = outA_model.ack;
    assign outA_rdata = outA_model.rdata;
    assign outB_model.pop = outB_pop;
    assign outB_ack = outB_model.ack;
    assign outB_rdata = outB_model.rdata;
    assign outC_model.pop = outC_pop;
    assign outC_ack = outC_model.ack;
    assign outC_rdata = outC_model.rdata;
    assign rtl_dut = 1'b1;
    assign model_dut = 1'b1;
    assign uvm_reset_req = 1'b0;
`elsif A2C_UVM_RTL_DUT
    popAckRelay_hdl_sv_wrapper dut (
        .inA_pop(inA.pop),
        .inA_ack(inA.ack),
        .inA_rdata(inA.rdata),
        .inB_pop(inB.pop),
        .inB_ack(inB.ack),
        .inB_rdata(inB.rdata),
        .inC_pop(inC.pop),
        .inC_ack(inC.ack),
        .inC_rdata(inC.rdata),
        .outA_pop(outA.pop),
        .outA_ack(outA.ack),
        .outA_rdata(outA.rdata),
        .outB_pop(outB.pop),
        .outB_ack(outB.ack),
        .outB_rdata(outB.rdata),
        .outC_pop(outC.pop),
        .outC_ack(outC.ack),
        .outC_rdata(outC.rdata),
        .clk(clk),
        .rst_n(rst_n)
    );

    assign inA_pop = 1'b0;
    assign inB_pop = 1'b0;
    assign inC_pop = 1'b0;
    assign outA_ack = 1'b0;
    assign outA_rdata = 1'b0;
    assign outB_ack = 1'b0;
    assign outB_rdata = '0;
    assign outC_ack = 1'b0;
    assign outC_rdata = '0;
    assign rtl_dut = 1'b1;
    assign model_dut = 1'b0;
    assign uvm_reset_req = clk_if.reset_request;
`else
    assign inA_pop = inA.pop;
    assign inA.ack = inA_ack;
    assign inA.rdata = inA_rdata;
    assign inB_pop = inB.pop;
    assign inB.ack = inB_ack;
    assign inB.rdata = inB_rdata;
    assign inC_pop = inC.pop;
    assign inC.ack = inC_ack;
    assign inC.rdata = inC_rdata;
    assign outA.pop = outA_pop;
    assign outA_ack = outA.ack;
    assign outA_rdata = outA.rdata;
    assign outB.pop = outB_pop;
    assign outB_ack = outB.ack;
    assign outB_rdata = outB.rdata;
    assign outC.pop = outC_pop;
    assign outC_ack = outC.ack;
    assign outC_rdata = outC.rdata;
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
        uvm_config_db#(popAckRelay_uvm_pkg::inA_vif_t)::set(null, "uvm_test_top.*", "inA", inA);
        uvm_config_db#(popAckRelay_uvm_pkg::inB_vif_t)::set(null, "uvm_test_top.*", "inB", inB);
        uvm_config_db#(popAckRelay_uvm_pkg::inC_vif_t)::set(null, "uvm_test_top.*", "inC", inC);
        uvm_config_db#(popAckRelay_uvm_pkg::outA_vif_t)::set(null, "uvm_test_top.*", "outA", outA);
        uvm_config_db#(popAckRelay_uvm_pkg::outB_vif_t)::set(null, "uvm_test_top.*", "outB", outB);
        uvm_config_db#(popAckRelay_uvm_pkg::outC_vif_t)::set(null, "uvm_test_top.*", "outC", outC);
        uvm_config_db#(virtual a2c_clk_if)::set(null, "uvm_test_top.*", "clk", clk_if);
`ifdef A2C_UVM_BOTH_DUT
        uvm_config_db#(popAckRelay_uvm_pkg::inA_vif_t)::set(null, "uvm_test_top.*", "inA_model", inA_model);
        uvm_config_db#(popAckRelay_uvm_pkg::inB_vif_t)::set(null, "uvm_test_top.*", "inB_model", inB_model);
        uvm_config_db#(popAckRelay_uvm_pkg::inC_vif_t)::set(null, "uvm_test_top.*", "inC_model", inC_model);
        uvm_config_db#(popAckRelay_uvm_pkg::outA_vif_t)::set(null, "uvm_test_top.*", "outA_model", outA_model);
        uvm_config_db#(popAckRelay_uvm_pkg::outB_vif_t)::set(null, "uvm_test_top.*", "outB_model", outB_model);
        uvm_config_db#(popAckRelay_uvm_pkg::outC_vif_t)::set(null, "uvm_test_top.*", "outC_model", outC_model);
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

endmodule : popAckRelay_uvm_tb

// GENERATED_CODE_END
