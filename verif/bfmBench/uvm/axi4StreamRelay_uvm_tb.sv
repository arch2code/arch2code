// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axi4StreamRelay
// GENERATED_CODE_BEGIN --template=uvmTb --section=header

`timescale 1ns/1ps

module axi4StreamRelay_uvm_tb
    import uvm_pkg::*;
    import axi4StreamRelay_uvm_test_pkg::*;

// GENERATED_CODE_END

// further package imports here

// GENERATED_CODE_BEGIN --template=uvmTb --section=body

(
    // axi4_stream_if.dst on the DUT
    output bit inA_tvalid,
    input  bit inA_tready,
    output bit [$bits(axi4Stream_package::asData40St)-1:0] inA_tdata,
    output bit [4:0] inA_tstrb,
    output bit [4:0] inA_tkeep,
    output bit inA_tlast,
    output bit [$bits(axi4Stream_package::asIdSt)-1:0] inA_tid,
    output bit [$bits(axi4Stream_package::asDestSt)-1:0] inA_tdest,
    output bit inA_tuser,

    // axi4_stream_if.dst on the DUT
    output bit inB_tvalid,
    input  bit inB_tready,
    output bit [$bits(bfmBenchTypes_package::pay64St)-1:0] inB_tdata,
    output bit [7:0] inB_tstrb,
    output bit [7:0] inB_tkeep,
    output bit inB_tlast,
    output bit [$bits(axi4Stream_package::asIdSt)-1:0] inB_tid,
    output bit [$bits(axi4Stream_package::asDestSt)-1:0] inB_tdest,
    output bit [$bits(axi4Stream_package::asUserSt)-1:0] inB_tuser,

    // axi4_stream_if.dst on the DUT
    output bit inN_tvalid,
    input  bit inN_tready,
    output bit [$bits(bfmBenchTypes_package::pay64St)-1:0] inN_tdata,
    output bit [7:0] inN_tstrb,
    output bit [7:0] inN_tkeep,
    output bit inN_tlast,
    output bit [$bits(axi4Stream_package::asIdSt)-1:0] inN_tid,
    output bit [$bits(axi4Stream_package::asDestSt)-1:0] inN_tdest,
    output bit inN_tuser,

    // axi4_stream_if.src on the DUT
    input  bit outA_tvalid,
    output bit outA_tready,
    input  bit [$bits(axi4Stream_package::asData40St)-1:0] outA_tdata,
    input  bit [4:0] outA_tstrb,
    input  bit [4:0] outA_tkeep,
    input  bit outA_tlast,
    input  bit [$bits(axi4Stream_package::asIdSt)-1:0] outA_tid,
    input  bit [$bits(axi4Stream_package::asDestSt)-1:0] outA_tdest,
    input  bit outA_tuser,

    // axi4_stream_if.src on the DUT
    input  bit outB_tvalid,
    output bit outB_tready,
    input  bit [$bits(bfmBenchTypes_package::pay64St)-1:0] outB_tdata,
    input  bit [7:0] outB_tstrb,
    input  bit [7:0] outB_tkeep,
    input  bit outB_tlast,
    input  bit [$bits(axi4Stream_package::asIdSt)-1:0] outB_tid,
    input  bit [$bits(axi4Stream_package::asDestSt)-1:0] outB_tdest,
    input  bit [$bits(axi4Stream_package::asUserSt)-1:0] outB_tuser,

    // axi4_stream_if.src on the DUT
    input  bit outN_tvalid,
    output bit outN_tready,
    input  bit [$bits(bfmBenchTypes_package::pay64St)-1:0] outN_tdata,
    input  bit [7:0] outN_tstrb,
    input  bit [7:0] outN_tkeep,
    input  bit outN_tlast,
    input  bit [$bits(axi4Stream_package::asIdSt)-1:0] outN_tid,
    input  bit [$bits(axi4Stream_package::asDestSt)-1:0] outN_tdest,
    input  bit outN_tuser,

    input clk,
    input rst_n,

    // completion, read by the SystemC side
    output bit uvm_done,
    output bit [31:0] uvm_errors,
    output bit rtl_dut,
    output bit model_dut,
    output bit uvm_reset_req
);

    axi4_stream_if #(.tdata_t(axi4Stream_package::asData40St), .tid_t(axi4Stream_package::asIdSt), .tdest_t(axi4Stream_package::asDestSt)) inA();
    axi4_stream_if #(.tdata_t(bfmBenchTypes_package::pay64St), .tid_t(axi4Stream_package::asIdSt), .tdest_t(axi4Stream_package::asDestSt), .tuser_t(axi4Stream_package::asUserSt)) inB();
    axi4_stream_if #(.tdata_t(bfmBenchTypes_package::pay64St), .tid_t(axi4Stream_package::asIdSt), .tdest_t(axi4Stream_package::asDestSt)) inN();
    axi4_stream_if #(.tdata_t(axi4Stream_package::asData40St), .tid_t(axi4Stream_package::asIdSt), .tdest_t(axi4Stream_package::asDestSt)) outA();
    axi4_stream_if #(.tdata_t(bfmBenchTypes_package::pay64St), .tid_t(axi4Stream_package::asIdSt), .tdest_t(axi4Stream_package::asDestSt), .tuser_t(axi4Stream_package::asUserSt)) outB();
    axi4_stream_if #(.tdata_t(bfmBenchTypes_package::pay64St), .tid_t(axi4Stream_package::asIdSt), .tdest_t(axi4Stream_package::asDestSt)) outN();
    a2c_clk_if clk_if(.clk(clk), .rst_n(rst_n));

`ifdef A2C_UVM_BOTH_DUT
    axi4_stream_if #(.tdata_t(axi4Stream_package::asData40St), .tid_t(axi4Stream_package::asIdSt), .tdest_t(axi4Stream_package::asDestSt)) inA_model();
    axi4_stream_if #(.tdata_t(bfmBenchTypes_package::pay64St), .tid_t(axi4Stream_package::asIdSt), .tdest_t(axi4Stream_package::asDestSt), .tuser_t(axi4Stream_package::asUserSt)) inB_model();
    axi4_stream_if #(.tdata_t(bfmBenchTypes_package::pay64St), .tid_t(axi4Stream_package::asIdSt), .tdest_t(axi4Stream_package::asDestSt)) inN_model();
    axi4_stream_if #(.tdata_t(axi4Stream_package::asData40St), .tid_t(axi4Stream_package::asIdSt), .tdest_t(axi4Stream_package::asDestSt)) outA_model();
    axi4_stream_if #(.tdata_t(bfmBenchTypes_package::pay64St), .tid_t(axi4Stream_package::asIdSt), .tdest_t(axi4Stream_package::asDestSt), .tuser_t(axi4Stream_package::asUserSt)) outB_model();
    axi4_stream_if #(.tdata_t(bfmBenchTypes_package::pay64St), .tid_t(axi4Stream_package::asIdSt), .tdest_t(axi4Stream_package::asDestSt)) outN_model();

    axi4StreamRelay_hdl_sv_wrapper dut (
        .inA_tvalid(inA.tvalid),
        .inA_tready(inA.tready),
        .inA_tdata(inA.tdata),
        .inA_tstrb(inA.tstrb),
        .inA_tkeep(inA.tkeep),
        .inA_tlast(inA.tlast),
        .inA_tid(inA.tid),
        .inA_tdest(inA.tdest),
        .inA_tuser(inA.tuser),
        .inB_tvalid(inB.tvalid),
        .inB_tready(inB.tready),
        .inB_tdata(inB.tdata),
        .inB_tstrb(inB.tstrb),
        .inB_tkeep(inB.tkeep),
        .inB_tlast(inB.tlast),
        .inB_tid(inB.tid),
        .inB_tdest(inB.tdest),
        .inB_tuser(inB.tuser),
        .inN_tvalid(inN.tvalid),
        .inN_tready(inN.tready),
        .inN_tdata(inN.tdata),
        .inN_tstrb(inN.tstrb),
        .inN_tkeep(inN.tkeep),
        .inN_tlast(inN.tlast),
        .inN_tid(inN.tid),
        .inN_tdest(inN.tdest),
        .inN_tuser(inN.tuser),
        .outA_tvalid(outA.tvalid),
        .outA_tready(outA.tready),
        .outA_tdata(outA.tdata),
        .outA_tstrb(outA.tstrb),
        .outA_tkeep(outA.tkeep),
        .outA_tlast(outA.tlast),
        .outA_tid(outA.tid),
        .outA_tdest(outA.tdest),
        .outA_tuser(outA.tuser),
        .outB_tvalid(outB.tvalid),
        .outB_tready(outB.tready),
        .outB_tdata(outB.tdata),
        .outB_tstrb(outB.tstrb),
        .outB_tkeep(outB.tkeep),
        .outB_tlast(outB.tlast),
        .outB_tid(outB.tid),
        .outB_tdest(outB.tdest),
        .outB_tuser(outB.tuser),
        .outN_tvalid(outN.tvalid),
        .outN_tready(outN.tready),
        .outN_tdata(outN.tdata),
        .outN_tstrb(outN.tstrb),
        .outN_tkeep(outN.tkeep),
        .outN_tlast(outN.tlast),
        .outN_tid(outN.tid),
        .outN_tdest(outN.tdest),
        .outN_tuser(outN.tuser),
        .clk(clk),
        .rst_n(rst_n)
    );

    assign inA_tvalid = inA_model.tvalid;
    assign inA_model.tready = inA_tready;
    assign inA_tdata = inA_model.tdata;
    assign inA_tstrb = inA_model.tstrb;
    assign inA_tkeep = inA_model.tkeep;
    assign inA_tlast = inA_model.tlast;
    assign inA_tid = inA_model.tid;
    assign inA_tdest = inA_model.tdest;
    assign inA_tuser = inA_model.tuser;
    assign inB_tvalid = inB_model.tvalid;
    assign inB_model.tready = inB_tready;
    assign inB_tdata = inB_model.tdata;
    assign inB_tstrb = inB_model.tstrb;
    assign inB_tkeep = inB_model.tkeep;
    assign inB_tlast = inB_model.tlast;
    assign inB_tid = inB_model.tid;
    assign inB_tdest = inB_model.tdest;
    assign inB_tuser = inB_model.tuser;
    assign inN_tvalid = inN_model.tvalid;
    assign inN_model.tready = inN_tready;
    assign inN_tdata = inN_model.tdata;
    assign inN_tstrb = inN_model.tstrb;
    assign inN_tkeep = inN_model.tkeep;
    assign inN_tlast = inN_model.tlast;
    assign inN_tid = inN_model.tid;
    assign inN_tdest = inN_model.tdest;
    assign inN_tuser = inN_model.tuser;
    assign outA_model.tvalid = outA_tvalid;
    assign outA_tready = outA_model.tready;
    assign outA_model.tdata = outA_tdata;
    assign outA_model.tstrb = outA_tstrb;
    assign outA_model.tkeep = outA_tkeep;
    assign outA_model.tlast = outA_tlast;
    assign outA_model.tid = outA_tid;
    assign outA_model.tdest = outA_tdest;
    assign outA_model.tuser = outA_tuser;
    assign outB_model.tvalid = outB_tvalid;
    assign outB_tready = outB_model.tready;
    assign outB_model.tdata = outB_tdata;
    assign outB_model.tstrb = outB_tstrb;
    assign outB_model.tkeep = outB_tkeep;
    assign outB_model.tlast = outB_tlast;
    assign outB_model.tid = outB_tid;
    assign outB_model.tdest = outB_tdest;
    assign outB_model.tuser = outB_tuser;
    assign outN_model.tvalid = outN_tvalid;
    assign outN_tready = outN_model.tready;
    assign outN_model.tdata = outN_tdata;
    assign outN_model.tstrb = outN_tstrb;
    assign outN_model.tkeep = outN_tkeep;
    assign outN_model.tlast = outN_tlast;
    assign outN_model.tid = outN_tid;
    assign outN_model.tdest = outN_tdest;
    assign outN_model.tuser = outN_tuser;
    assign rtl_dut = 1'b1;
    assign model_dut = 1'b1;
    assign uvm_reset_req = 1'b0;
`elsif A2C_UVM_RTL_DUT
    axi4StreamRelay_hdl_sv_wrapper dut (
        .inA_tvalid(inA.tvalid),
        .inA_tready(inA.tready),
        .inA_tdata(inA.tdata),
        .inA_tstrb(inA.tstrb),
        .inA_tkeep(inA.tkeep),
        .inA_tlast(inA.tlast),
        .inA_tid(inA.tid),
        .inA_tdest(inA.tdest),
        .inA_tuser(inA.tuser),
        .inB_tvalid(inB.tvalid),
        .inB_tready(inB.tready),
        .inB_tdata(inB.tdata),
        .inB_tstrb(inB.tstrb),
        .inB_tkeep(inB.tkeep),
        .inB_tlast(inB.tlast),
        .inB_tid(inB.tid),
        .inB_tdest(inB.tdest),
        .inB_tuser(inB.tuser),
        .inN_tvalid(inN.tvalid),
        .inN_tready(inN.tready),
        .inN_tdata(inN.tdata),
        .inN_tstrb(inN.tstrb),
        .inN_tkeep(inN.tkeep),
        .inN_tlast(inN.tlast),
        .inN_tid(inN.tid),
        .inN_tdest(inN.tdest),
        .inN_tuser(inN.tuser),
        .outA_tvalid(outA.tvalid),
        .outA_tready(outA.tready),
        .outA_tdata(outA.tdata),
        .outA_tstrb(outA.tstrb),
        .outA_tkeep(outA.tkeep),
        .outA_tlast(outA.tlast),
        .outA_tid(outA.tid),
        .outA_tdest(outA.tdest),
        .outA_tuser(outA.tuser),
        .outB_tvalid(outB.tvalid),
        .outB_tready(outB.tready),
        .outB_tdata(outB.tdata),
        .outB_tstrb(outB.tstrb),
        .outB_tkeep(outB.tkeep),
        .outB_tlast(outB.tlast),
        .outB_tid(outB.tid),
        .outB_tdest(outB.tdest),
        .outB_tuser(outB.tuser),
        .outN_tvalid(outN.tvalid),
        .outN_tready(outN.tready),
        .outN_tdata(outN.tdata),
        .outN_tstrb(outN.tstrb),
        .outN_tkeep(outN.tkeep),
        .outN_tlast(outN.tlast),
        .outN_tid(outN.tid),
        .outN_tdest(outN.tdest),
        .outN_tuser(outN.tuser),
        .clk(clk),
        .rst_n(rst_n)
    );

    assign inA_tvalid = 1'b0;
    assign inA_tdata = '0;
    assign inA_tstrb = '0;
    assign inA_tkeep = '0;
    assign inA_tlast = 1'b0;
    assign inA_tid = '0;
    assign inA_tdest = '0;
    assign inA_tuser = 1'b0;
    assign inB_tvalid = 1'b0;
    assign inB_tdata = '0;
    assign inB_tstrb = '0;
    assign inB_tkeep = '0;
    assign inB_tlast = 1'b0;
    assign inB_tid = '0;
    assign inB_tdest = '0;
    assign inB_tuser = '0;
    assign inN_tvalid = 1'b0;
    assign inN_tdata = '0;
    assign inN_tstrb = '0;
    assign inN_tkeep = '0;
    assign inN_tlast = 1'b0;
    assign inN_tid = '0;
    assign inN_tdest = '0;
    assign inN_tuser = 1'b0;
    assign outA_tready = 1'b0;
    assign outB_tready = 1'b0;
    assign outN_tready = 1'b0;
    assign rtl_dut = 1'b1;
    assign model_dut = 1'b0;
    assign uvm_reset_req = clk_if.reset_request;
`else
    assign inA_tvalid = inA.tvalid;
    assign inA.tready = inA_tready;
    assign inA_tdata = inA.tdata;
    assign inA_tstrb = inA.tstrb;
    assign inA_tkeep = inA.tkeep;
    assign inA_tlast = inA.tlast;
    assign inA_tid = inA.tid;
    assign inA_tdest = inA.tdest;
    assign inA_tuser = inA.tuser;
    assign inB_tvalid = inB.tvalid;
    assign inB.tready = inB_tready;
    assign inB_tdata = inB.tdata;
    assign inB_tstrb = inB.tstrb;
    assign inB_tkeep = inB.tkeep;
    assign inB_tlast = inB.tlast;
    assign inB_tid = inB.tid;
    assign inB_tdest = inB.tdest;
    assign inB_tuser = inB.tuser;
    assign inN_tvalid = inN.tvalid;
    assign inN.tready = inN_tready;
    assign inN_tdata = inN.tdata;
    assign inN_tstrb = inN.tstrb;
    assign inN_tkeep = inN.tkeep;
    assign inN_tlast = inN.tlast;
    assign inN_tid = inN.tid;
    assign inN_tdest = inN.tdest;
    assign inN_tuser = inN.tuser;
    assign outA.tvalid = outA_tvalid;
    assign outA_tready = outA.tready;
    assign outA.tdata = outA_tdata;
    assign outA.tstrb = outA_tstrb;
    assign outA.tkeep = outA_tkeep;
    assign outA.tlast = outA_tlast;
    assign outA.tid = outA_tid;
    assign outA.tdest = outA_tdest;
    assign outA.tuser = outA_tuser;
    assign outB.tvalid = outB_tvalid;
    assign outB_tready = outB.tready;
    assign outB.tdata = outB_tdata;
    assign outB.tstrb = outB_tstrb;
    assign outB.tkeep = outB_tkeep;
    assign outB.tlast = outB_tlast;
    assign outB.tid = outB_tid;
    assign outB.tdest = outB_tdest;
    assign outB.tuser = outB_tuser;
    assign outN.tvalid = outN_tvalid;
    assign outN_tready = outN.tready;
    assign outN.tdata = outN_tdata;
    assign outN.tstrb = outN_tstrb;
    assign outN.tkeep = outN_tkeep;
    assign outN.tlast = outN_tlast;
    assign outN.tid = outN_tid;
    assign outN.tdest = outN_tdest;
    assign outN.tuser = outN_tuser;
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
        uvm_config_db#(axi4StreamRelay_uvm_pkg::inA_vif_t)::set(null, "uvm_test_top.*", "inA", inA);
        uvm_config_db#(axi4StreamRelay_uvm_pkg::inB_vif_t)::set(null, "uvm_test_top.*", "inB", inB);
        uvm_config_db#(axi4StreamRelay_uvm_pkg::inN_vif_t)::set(null, "uvm_test_top.*", "inN", inN);
        uvm_config_db#(axi4StreamRelay_uvm_pkg::outA_vif_t)::set(null, "uvm_test_top.*", "outA", outA);
        uvm_config_db#(axi4StreamRelay_uvm_pkg::outB_vif_t)::set(null, "uvm_test_top.*", "outB", outB);
        uvm_config_db#(axi4StreamRelay_uvm_pkg::outN_vif_t)::set(null, "uvm_test_top.*", "outN", outN);
        uvm_config_db#(virtual a2c_clk_if)::set(null, "uvm_test_top.*", "clk", clk_if);
`ifdef A2C_UVM_BOTH_DUT
        uvm_config_db#(axi4StreamRelay_uvm_pkg::inA_vif_t)::set(null, "uvm_test_top.*", "inA_model", inA_model);
        uvm_config_db#(axi4StreamRelay_uvm_pkg::inB_vif_t)::set(null, "uvm_test_top.*", "inB_model", inB_model);
        uvm_config_db#(axi4StreamRelay_uvm_pkg::inN_vif_t)::set(null, "uvm_test_top.*", "inN_model", inN_model);
        uvm_config_db#(axi4StreamRelay_uvm_pkg::outA_vif_t)::set(null, "uvm_test_top.*", "outA_model", outA_model);
        uvm_config_db#(axi4StreamRelay_uvm_pkg::outB_vif_t)::set(null, "uvm_test_top.*", "outB_model", outB_model);
        uvm_config_db#(axi4StreamRelay_uvm_pkg::outN_vif_t)::set(null, "uvm_test_top.*", "outN_model", outN_model);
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

endmodule : axi4StreamRelay_uvm_tb

// GENERATED_CODE_END
