// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiReadRelay
// GENERATED_CODE_BEGIN --template=uvmTb --section=header

`timescale 1ns/1ps

module axiReadRelay_uvm_tb
    import uvm_pkg::*;
    import axiReadRelay_uvm_test_pkg::*;

// GENERATED_CODE_END

// further package imports here

// GENERATED_CODE_BEGIN --template=uvmTb --section=body

(
    // axi_read_if.dst on the DUT
    output bit [$bits(axiTypes_package::axiAddrASt)-1:0] inA_araddr,
    output bit [3:0] inA_arid,
    output bit [7:0] inA_arlen,
    output bit [2:0] inA_arsize,
    output bit [1:0] inA_arburst,
    output bit inA_aruser,
    output bit inA_arvalid,
    input  bit inA_arready,
    input  bit [$bits(axiTypes_package::axiDataASt)-1:0] inA_rdata,
    input  bit [3:0] inA_rid,
    input  bit [1:0] inA_rresp,
    input  bit inA_rlast,
    input  bit inA_ruser,
    input  bit inA_rvalid,
    output bit inA_rready,

    // axi_read_if.dst on the DUT
    output bit [$bits(axiTypes_package::axiAddrBSt)-1:0] inB_araddr,
    output bit [$bits(axiTypes_package::axiIdB2T)-1:0] inB_arid,
    output bit [7:0] inB_arlen,
    output bit [2:0] inB_arsize,
    output bit [1:0] inB_arburst,
    output bit [$bits(axiTypes_package::axiUser5St)-1:0] inB_aruser,
    output bit inB_arvalid,
    input  bit inB_arready,
    input  bit [$bits(axiTypes_package::axiDataBSt)-1:0] inB_rdata,
    input  bit [$bits(axiTypes_package::axiIdB2T)-1:0] inB_rid,
    input  bit [1:0] inB_rresp,
    input  bit inB_rlast,
    input  bit [$bits(axiTypes_package::axiUser3St)-1:0] inB_ruser,
    input  bit inB_rvalid,
    output bit inB_rready,

    // axi_read_if.src on the DUT
    input  bit [$bits(axiTypes_package::axiAddrASt)-1:0] outA_araddr,
    input  bit [3:0] outA_arid,
    input  bit [7:0] outA_arlen,
    input  bit [2:0] outA_arsize,
    input  bit [1:0] outA_arburst,
    input  bit outA_aruser,
    input  bit outA_arvalid,
    output bit outA_arready,
    output bit [$bits(axiTypes_package::axiDataASt)-1:0] outA_rdata,
    output bit [3:0] outA_rid,
    output bit [1:0] outA_rresp,
    output bit outA_rlast,
    output bit outA_ruser,
    output bit outA_rvalid,
    input  bit outA_rready,

    // axi_read_if.src on the DUT
    input  bit [$bits(axiTypes_package::axiAddrBSt)-1:0] outB_araddr,
    input  bit [$bits(axiTypes_package::axiIdB2T)-1:0] outB_arid,
    input  bit [7:0] outB_arlen,
    input  bit [2:0] outB_arsize,
    input  bit [1:0] outB_arburst,
    input  bit [$bits(axiTypes_package::axiUser5St)-1:0] outB_aruser,
    input  bit outB_arvalid,
    output bit outB_arready,
    output bit [$bits(axiTypes_package::axiDataBSt)-1:0] outB_rdata,
    output bit [$bits(axiTypes_package::axiIdB2T)-1:0] outB_rid,
    output bit [1:0] outB_rresp,
    output bit outB_rlast,
    output bit [$bits(axiTypes_package::axiUser3St)-1:0] outB_ruser,
    output bit outB_rvalid,
    input  bit outB_rready,

    input clk,
    input rst_n,

    // completion, read by the SystemC side
    output bit uvm_done,
    output bit [31:0] uvm_errors,
    output bit rtl_dut,
    output bit model_dut,
    output bit uvm_reset_req
);

    axi_read_if #(.addr_t(axiTypes_package::axiAddrASt), .data_t(axiTypes_package::axiDataASt)) inA();
    axi_read_if #(.addr_t(axiTypes_package::axiAddrBSt), .data_t(axiTypes_package::axiDataBSt), .aruser_t(axiTypes_package::axiUser5St), .ruser_t(axiTypes_package::axiUser3St), .id_t(axiTypes_package::axiIdB2T)) inB();
    axi_read_if #(.addr_t(axiTypes_package::axiAddrASt), .data_t(axiTypes_package::axiDataASt)) outA();
    axi_read_if #(.addr_t(axiTypes_package::axiAddrBSt), .data_t(axiTypes_package::axiDataBSt), .aruser_t(axiTypes_package::axiUser5St), .ruser_t(axiTypes_package::axiUser3St), .id_t(axiTypes_package::axiIdB2T)) outB();
    a2c_clk_if clk_if(.clk(clk), .rst_n(rst_n));

`ifdef A2C_UVM_BOTH_DUT
    axi_read_if #(.addr_t(axiTypes_package::axiAddrASt), .data_t(axiTypes_package::axiDataASt)) inA_model();
    axi_read_if #(.addr_t(axiTypes_package::axiAddrBSt), .data_t(axiTypes_package::axiDataBSt), .aruser_t(axiTypes_package::axiUser5St), .ruser_t(axiTypes_package::axiUser3St), .id_t(axiTypes_package::axiIdB2T)) inB_model();
    axi_read_if #(.addr_t(axiTypes_package::axiAddrASt), .data_t(axiTypes_package::axiDataASt)) outA_model();
    axi_read_if #(.addr_t(axiTypes_package::axiAddrBSt), .data_t(axiTypes_package::axiDataBSt), .aruser_t(axiTypes_package::axiUser5St), .ruser_t(axiTypes_package::axiUser3St), .id_t(axiTypes_package::axiIdB2T)) outB_model();

    axiReadRelay_hdl_sv_wrapper dut (
        .inA_araddr(inA.araddr),
        .inA_arid(inA.arid),
        .inA_arlen(inA.arlen),
        .inA_arsize(inA.arsize),
        .inA_arburst(inA.arburst),
        .inA_aruser(inA.aruser),
        .inA_arvalid(inA.arvalid),
        .inA_arready(inA.arready),
        .inA_rdata(inA.rdata),
        .inA_rid(inA.rid),
        .inA_rresp(inA.rresp),
        .inA_rlast(inA.rlast),
        .inA_ruser(inA.ruser),
        .inA_rvalid(inA.rvalid),
        .inA_rready(inA.rready),
        .inB_araddr(inB.araddr),
        .inB_arid(inB.arid),
        .inB_arlen(inB.arlen),
        .inB_arsize(inB.arsize),
        .inB_arburst(inB.arburst),
        .inB_aruser(inB.aruser),
        .inB_arvalid(inB.arvalid),
        .inB_arready(inB.arready),
        .inB_rdata(inB.rdata),
        .inB_rid(inB.rid),
        .inB_rresp(inB.rresp),
        .inB_rlast(inB.rlast),
        .inB_ruser(inB.ruser),
        .inB_rvalid(inB.rvalid),
        .inB_rready(inB.rready),
        .outA_araddr(outA.araddr),
        .outA_arid(outA.arid),
        .outA_arlen(outA.arlen),
        .outA_arsize(outA.arsize),
        .outA_arburst(outA.arburst),
        .outA_aruser(outA.aruser),
        .outA_arvalid(outA.arvalid),
        .outA_arready(outA.arready),
        .outA_rdata(outA.rdata),
        .outA_rid(outA.rid),
        .outA_rresp(outA.rresp),
        .outA_rlast(outA.rlast),
        .outA_ruser(outA.ruser),
        .outA_rvalid(outA.rvalid),
        .outA_rready(outA.rready),
        .outB_araddr(outB.araddr),
        .outB_arid(outB.arid),
        .outB_arlen(outB.arlen),
        .outB_arsize(outB.arsize),
        .outB_arburst(outB.arburst),
        .outB_aruser(outB.aruser),
        .outB_arvalid(outB.arvalid),
        .outB_arready(outB.arready),
        .outB_rdata(outB.rdata),
        .outB_rid(outB.rid),
        .outB_rresp(outB.rresp),
        .outB_rlast(outB.rlast),
        .outB_ruser(outB.ruser),
        .outB_rvalid(outB.rvalid),
        .outB_rready(outB.rready),
        .clk(clk),
        .rst_n(rst_n)
    );

    assign inA_araddr = inA_model.araddr;
    assign inA_arid = inA_model.arid;
    assign inA_arlen = inA_model.arlen;
    assign inA_arsize = inA_model.arsize;
    assign inA_arburst = inA_model.arburst;
    assign inA_aruser = inA_model.aruser;
    assign inA_arvalid = inA_model.arvalid;
    assign inA_model.arready = inA_arready;
    assign inA_model.rdata = inA_rdata;
    assign inA_model.rid = inA_rid;
    assign inA_model.rresp = inA_rresp;
    assign inA_model.rlast = inA_rlast;
    assign inA_model.ruser = inA_ruser;
    assign inA_model.rvalid = inA_rvalid;
    assign inA_rready = inA_model.rready;
    assign inB_araddr = inB_model.araddr;
    assign inB_arid = inB_model.arid;
    assign inB_arlen = inB_model.arlen;
    assign inB_arsize = inB_model.arsize;
    assign inB_arburst = inB_model.arburst;
    assign inB_aruser = inB_model.aruser;
    assign inB_arvalid = inB_model.arvalid;
    assign inB_model.arready = inB_arready;
    assign inB_model.rdata = inB_rdata;
    assign inB_model.rid = inB_rid;
    assign inB_model.rresp = inB_rresp;
    assign inB_model.rlast = inB_rlast;
    assign inB_model.ruser = inB_ruser;
    assign inB_model.rvalid = inB_rvalid;
    assign inB_rready = inB_model.rready;
    assign outA_model.araddr = outA_araddr;
    assign outA_model.arid = outA_arid;
    assign outA_model.arlen = outA_arlen;
    assign outA_model.arsize = outA_arsize;
    assign outA_model.arburst = outA_arburst;
    assign outA_model.aruser = outA_aruser;
    assign outA_model.arvalid = outA_arvalid;
    assign outA_arready = outA_model.arready;
    assign outA_rdata = outA_model.rdata;
    assign outA_rid = outA_model.rid;
    assign outA_rresp = outA_model.rresp;
    assign outA_rlast = outA_model.rlast;
    assign outA_ruser = outA_model.ruser;
    assign outA_rvalid = outA_model.rvalid;
    assign outA_model.rready = outA_rready;
    assign outB_model.araddr = outB_araddr;
    assign outB_model.arid = outB_arid;
    assign outB_model.arlen = outB_arlen;
    assign outB_model.arsize = outB_arsize;
    assign outB_model.arburst = outB_arburst;
    assign outB_model.aruser = outB_aruser;
    assign outB_model.arvalid = outB_arvalid;
    assign outB_arready = outB_model.arready;
    assign outB_rdata = outB_model.rdata;
    assign outB_rid = outB_model.rid;
    assign outB_rresp = outB_model.rresp;
    assign outB_rlast = outB_model.rlast;
    assign outB_ruser = outB_model.ruser;
    assign outB_rvalid = outB_model.rvalid;
    assign outB_model.rready = outB_rready;
    assign rtl_dut = 1'b1;
    assign model_dut = 1'b1;
    assign uvm_reset_req = 1'b0;
`elsif A2C_UVM_RTL_DUT
    axiReadRelay_hdl_sv_wrapper dut (
        .inA_araddr(inA.araddr),
        .inA_arid(inA.arid),
        .inA_arlen(inA.arlen),
        .inA_arsize(inA.arsize),
        .inA_arburst(inA.arburst),
        .inA_aruser(inA.aruser),
        .inA_arvalid(inA.arvalid),
        .inA_arready(inA.arready),
        .inA_rdata(inA.rdata),
        .inA_rid(inA.rid),
        .inA_rresp(inA.rresp),
        .inA_rlast(inA.rlast),
        .inA_ruser(inA.ruser),
        .inA_rvalid(inA.rvalid),
        .inA_rready(inA.rready),
        .inB_araddr(inB.araddr),
        .inB_arid(inB.arid),
        .inB_arlen(inB.arlen),
        .inB_arsize(inB.arsize),
        .inB_arburst(inB.arburst),
        .inB_aruser(inB.aruser),
        .inB_arvalid(inB.arvalid),
        .inB_arready(inB.arready),
        .inB_rdata(inB.rdata),
        .inB_rid(inB.rid),
        .inB_rresp(inB.rresp),
        .inB_rlast(inB.rlast),
        .inB_ruser(inB.ruser),
        .inB_rvalid(inB.rvalid),
        .inB_rready(inB.rready),
        .outA_araddr(outA.araddr),
        .outA_arid(outA.arid),
        .outA_arlen(outA.arlen),
        .outA_arsize(outA.arsize),
        .outA_arburst(outA.arburst),
        .outA_aruser(outA.aruser),
        .outA_arvalid(outA.arvalid),
        .outA_arready(outA.arready),
        .outA_rdata(outA.rdata),
        .outA_rid(outA.rid),
        .outA_rresp(outA.rresp),
        .outA_rlast(outA.rlast),
        .outA_ruser(outA.ruser),
        .outA_rvalid(outA.rvalid),
        .outA_rready(outA.rready),
        .outB_araddr(outB.araddr),
        .outB_arid(outB.arid),
        .outB_arlen(outB.arlen),
        .outB_arsize(outB.arsize),
        .outB_arburst(outB.arburst),
        .outB_aruser(outB.aruser),
        .outB_arvalid(outB.arvalid),
        .outB_arready(outB.arready),
        .outB_rdata(outB.rdata),
        .outB_rid(outB.rid),
        .outB_rresp(outB.rresp),
        .outB_rlast(outB.rlast),
        .outB_ruser(outB.ruser),
        .outB_rvalid(outB.rvalid),
        .outB_rready(outB.rready),
        .clk(clk),
        .rst_n(rst_n)
    );

    assign inA_araddr = '0;
    assign inA_arid = '0;
    assign inA_arlen = '0;
    assign inA_arsize = '0;
    assign inA_arburst = '0;
    assign inA_aruser = 1'b0;
    assign inA_arvalid = 1'b0;
    assign inA_rready = 1'b0;
    assign inB_araddr = '0;
    assign inB_arid = '0;
    assign inB_arlen = '0;
    assign inB_arsize = '0;
    assign inB_arburst = '0;
    assign inB_aruser = '0;
    assign inB_arvalid = 1'b0;
    assign inB_rready = 1'b0;
    assign outA_arready = 1'b0;
    assign outA_rdata = '0;
    assign outA_rid = '0;
    assign outA_rresp = '0;
    assign outA_rlast = 1'b0;
    assign outA_ruser = 1'b0;
    assign outA_rvalid = 1'b0;
    assign outB_arready = 1'b0;
    assign outB_rdata = '0;
    assign outB_rid = '0;
    assign outB_rresp = '0;
    assign outB_rlast = 1'b0;
    assign outB_ruser = '0;
    assign outB_rvalid = 1'b0;
    assign rtl_dut = 1'b1;
    assign model_dut = 1'b0;
    assign uvm_reset_req = clk_if.reset_request;
`else
    assign inA_araddr = inA.araddr;
    assign inA_arid = inA.arid;
    assign inA_arlen = inA.arlen;
    assign inA_arsize = inA.arsize;
    assign inA_arburst = inA.arburst;
    assign inA_aruser = inA.aruser;
    assign inA_arvalid = inA.arvalid;
    assign inA.arready = inA_arready;
    assign inA.rdata = inA_rdata;
    assign inA.rid = inA_rid;
    assign inA.rresp = inA_rresp;
    assign inA.rlast = inA_rlast;
    assign inA.ruser = inA_ruser;
    assign inA.rvalid = inA_rvalid;
    assign inA_rready = inA.rready;
    assign inB_araddr = inB.araddr;
    assign inB_arid = inB.arid;
    assign inB_arlen = inB.arlen;
    assign inB_arsize = inB.arsize;
    assign inB_arburst = inB.arburst;
    assign inB_aruser = inB.aruser;
    assign inB_arvalid = inB.arvalid;
    assign inB.arready = inB_arready;
    assign inB.rdata = inB_rdata;
    assign inB.rid = inB_rid;
    assign inB.rresp = inB_rresp;
    assign inB.rlast = inB_rlast;
    assign inB.ruser = inB_ruser;
    assign inB.rvalid = inB_rvalid;
    assign inB_rready = inB.rready;
    assign outA.araddr = outA_araddr;
    assign outA.arid = outA_arid;
    assign outA.arlen = outA_arlen;
    assign outA.arsize = outA_arsize;
    assign outA.arburst = outA_arburst;
    assign outA.aruser = outA_aruser;
    assign outA.arvalid = outA_arvalid;
    assign outA_arready = outA.arready;
    assign outA_rdata = outA.rdata;
    assign outA_rid = outA.rid;
    assign outA_rresp = outA.rresp;
    assign outA_rlast = outA.rlast;
    assign outA_ruser = outA.ruser;
    assign outA_rvalid = outA.rvalid;
    assign outA.rready = outA_rready;
    assign outB.araddr = outB_araddr;
    assign outB.arid = outB_arid;
    assign outB.arlen = outB_arlen;
    assign outB.arsize = outB_arsize;
    assign outB.arburst = outB_arburst;
    assign outB.aruser = outB_aruser;
    assign outB.arvalid = outB_arvalid;
    assign outB_arready = outB.arready;
    assign outB_rdata = outB.rdata;
    assign outB_rid = outB.rid;
    assign outB_rresp = outB.rresp;
    assign outB_rlast = outB.rlast;
    assign outB_ruser = outB.ruser;
    assign outB_rvalid = outB.rvalid;
    assign outB.rready = outB_rready;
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
        uvm_config_db#(axiReadRelay_uvm_pkg::inA_vif_t)::set(null, "uvm_test_top.*", "inA", inA);
        uvm_config_db#(axiReadRelay_uvm_pkg::inB_vif_t)::set(null, "uvm_test_top.*", "inB", inB);
        uvm_config_db#(axiReadRelay_uvm_pkg::outA_vif_t)::set(null, "uvm_test_top.*", "outA", outA);
        uvm_config_db#(axiReadRelay_uvm_pkg::outB_vif_t)::set(null, "uvm_test_top.*", "outB", outB);
        uvm_config_db#(virtual a2c_clk_if)::set(null, "uvm_test_top.*", "clk", clk_if);
`ifdef A2C_UVM_BOTH_DUT
        uvm_config_db#(axiReadRelay_uvm_pkg::inA_vif_t)::set(null, "uvm_test_top.*", "inA_model", inA_model);
        uvm_config_db#(axiReadRelay_uvm_pkg::inB_vif_t)::set(null, "uvm_test_top.*", "inB_model", inB_model);
        uvm_config_db#(axiReadRelay_uvm_pkg::outA_vif_t)::set(null, "uvm_test_top.*", "outA_model", outA_model);
        uvm_config_db#(axiReadRelay_uvm_pkg::outB_vif_t)::set(null, "uvm_test_top.*", "outB_model", outB_model);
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

endmodule : axiReadRelay_uvm_tb

// GENERATED_CODE_END
