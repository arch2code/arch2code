// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldRelay
// GENERATED_CODE_BEGIN --template=uvmPkg --section=header

package rdyVldRelay_uvm_pkg;
    import uvm_pkg::*;
    `include "uvm_macros.svh"
    import rdy_vld_uvm_pkg::*;
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=uvmPkg --section=items

    typedef rdy_vld_agent #(.data_t(pay1St)) inA_agent_t;
    typedef inA_agent_t::item_t inA_item_t;
    typedef inA_agent_t::config_t inA_config_t;
    typedef virtual a2c_rdy_vld_if #(.data_t(pay1St)) inA_vif_t;
    typedef rdy_vld_agent #(.data_t(pay37St)) inB_agent_t;
    typedef inB_agent_t::item_t inB_item_t;
    typedef inB_agent_t::config_t inB_config_t;
    typedef virtual a2c_rdy_vld_if #(.data_t(pay37St)) inB_vif_t;
    typedef rdy_vld_agent #(.data_t(pay130St)) inC_agent_t;
    typedef inC_agent_t::item_t inC_item_t;
    typedef inC_agent_t::config_t inC_config_t;
    typedef virtual a2c_rdy_vld_if #(.data_t(pay130St)) inC_vif_t;
    typedef rdy_vld_agent #(.data_t(pay37St)) inN_agent_t;
    typedef inN_agent_t::item_t inN_item_t;
    typedef inN_agent_t::config_t inN_config_t;
    typedef virtual a2c_rdy_vld_if #(.data_t(pay37St)) inN_vif_t;
    typedef rdy_vld_agent #(.data_t(pay64St)) inM1_agent_t;
    typedef inM1_agent_t::item_t inM1_item_t;
    typedef inM1_agent_t::config_t inM1_config_t;
    typedef virtual a2c_rdy_vld_if #(.data_t(pay64St)) inM1_vif_t;
    typedef rdy_vld_agent #(.data_t(pay64St)) inM2_agent_t;
    typedef inM2_agent_t::item_t inM2_item_t;
    typedef inM2_agent_t::config_t inM2_config_t;
    typedef virtual a2c_rdy_vld_if #(.data_t(pay64St)) inM2_vif_t;
    typedef rdy_vld_agent #(.data_t(pay64St)) inM4_agent_t;
    typedef inM4_agent_t::item_t inM4_item_t;
    typedef inM4_agent_t::config_t inM4_config_t;
    typedef virtual a2c_rdy_vld_if #(.data_t(pay64St)) inM4_vif_t;
    typedef rdy_vld_agent #(.data_t(pay1St)) outA_agent_t;
    typedef outA_agent_t::item_t outA_item_t;
    typedef outA_agent_t::config_t outA_config_t;
    typedef virtual a2c_rdy_vld_if #(.data_t(pay1St)) outA_vif_t;
    typedef rdy_vld_agent #(.data_t(pay37St)) outB_agent_t;
    typedef outB_agent_t::item_t outB_item_t;
    typedef outB_agent_t::config_t outB_config_t;
    typedef virtual a2c_rdy_vld_if #(.data_t(pay37St)) outB_vif_t;
    typedef rdy_vld_agent #(.data_t(pay130St)) outC_agent_t;
    typedef outC_agent_t::item_t outC_item_t;
    typedef outC_agent_t::config_t outC_config_t;
    typedef virtual a2c_rdy_vld_if #(.data_t(pay130St)) outC_vif_t;
    typedef rdy_vld_agent #(.data_t(pay37St)) outN_agent_t;
    typedef outN_agent_t::item_t outN_item_t;
    typedef outN_agent_t::config_t outN_config_t;
    typedef virtual a2c_rdy_vld_if #(.data_t(pay37St)) outN_vif_t;
    typedef rdy_vld_agent #(.data_t(pay64St)) outM1_agent_t;
    typedef outM1_agent_t::item_t outM1_item_t;
    typedef outM1_agent_t::config_t outM1_config_t;
    typedef virtual a2c_rdy_vld_if #(.data_t(pay64St)) outM1_vif_t;
    typedef rdy_vld_agent #(.data_t(pay64St)) outM2_agent_t;
    typedef outM2_agent_t::item_t outM2_item_t;
    typedef outM2_agent_t::config_t outM2_config_t;
    typedef virtual a2c_rdy_vld_if #(.data_t(pay64St)) outM2_vif_t;
    typedef rdy_vld_agent #(.data_t(pay64St)) outM4_agent_t;
    typedef outM4_agent_t::item_t outM4_item_t;
    typedef outM4_agent_t::config_t outM4_config_t;
    typedef virtual a2c_rdy_vld_if #(.data_t(pay64St)) outM4_vif_t;

    class rdyVldRelay_env extends uvm_env;
        inA_agent_t inA_agent;
        inB_agent_t inB_agent;
        inC_agent_t inC_agent;
        inN_agent_t inN_agent;
        inM1_agent_t inM1_agent;
        inM2_agent_t inM2_agent;
        inM4_agent_t inM4_agent;
        outA_agent_t outA_agent;
        outB_agent_t outB_agent;
        outC_agent_t outC_agent;
        outN_agent_t outN_agent;
        outM1_agent_t outM1_agent;
        outM2_agent_t outM2_agent;
        outM4_agent_t outM4_agent;
        a2c_uvm_pkg::a2c_txn_counter #(outA_item_t) outA_counter;
        a2c_uvm_pkg::a2c_txn_counter #(outB_item_t) outB_counter;
        a2c_uvm_pkg::a2c_txn_counter #(outC_item_t) outC_counter;
        a2c_uvm_pkg::a2c_txn_counter #(outN_item_t) outN_counter;
        a2c_uvm_pkg::a2c_txn_counter #(outM1_item_t) outM1_counter;
        a2c_uvm_pkg::a2c_txn_counter #(outM2_item_t) outM2_counter;
        a2c_uvm_pkg::a2c_txn_counter #(outM4_item_t) outM4_counter;
        a2c_uvm_pkg::a2c_txn_digest #(inA_item_t) inA_digest;
        a2c_uvm_pkg::a2c_txn_digest #(inB_item_t) inB_digest;
        a2c_uvm_pkg::a2c_txn_digest #(inC_item_t) inC_digest;
        a2c_uvm_pkg::a2c_txn_digest #(inN_item_t) inN_digest;
        a2c_uvm_pkg::a2c_txn_digest #(inM1_item_t) inM1_digest;
        a2c_uvm_pkg::a2c_txn_digest #(inM2_item_t) inM2_digest;
        a2c_uvm_pkg::a2c_txn_digest #(inM4_item_t) inM4_digest;
        a2c_uvm_pkg::a2c_txn_digest #(outA_item_t) outA_digest;
        a2c_uvm_pkg::a2c_txn_digest #(outB_item_t) outB_digest;
        a2c_uvm_pkg::a2c_txn_digest #(outC_item_t) outC_digest;
        a2c_uvm_pkg::a2c_txn_digest #(outN_item_t) outN_digest;
        a2c_uvm_pkg::a2c_txn_digest #(outM1_item_t) outM1_digest;
        a2c_uvm_pkg::a2c_txn_digest #(outM2_item_t) outM2_digest;
        a2c_uvm_pkg::a2c_txn_digest #(outM4_item_t) outM4_digest;
        virtual a2c_clk_if clk_vif;
        // Paired mode, set from a2c_dual_dut: each agent also drives and
        // monitors the model DUT's <port>_model pins, and comparators lists the
        // agents' model_cmp comparators.
        bit dual_dut;
        a2c_uvm_pkg::a2c_comparator_base comparators[$];

        `uvm_component_utils(rdyVldRelay_env)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void build_phase(uvm_phase phase);
            inA_config_t inA_cfg;
            inB_config_t inB_cfg;
            inC_config_t inC_cfg;
            inN_config_t inN_cfg;
            inM1_config_t inM1_cfg;
            inM2_config_t inM2_cfg;
            inM4_config_t inM4_cfg;
            outA_config_t outA_cfg;
            outB_config_t outB_cfg;
            outC_config_t outC_cfg;
            outN_config_t outN_cfg;
            outM1_config_t outM1_cfg;
            outM2_config_t outM2_cfg;
            outM4_config_t outM4_cfg;
            super.build_phase(phase);
            if (!uvm_config_db#(bit)::get(this, "", "a2c_dual_dut", dual_dut)) begin
                `uvm_fatal("A2C_CFG", "no a2c_dual_dut setting")
            end
            if (!uvm_config_db#(virtual a2c_clk_if)::get(this, "", "clk", clk_vif)) begin
                `uvm_fatal("A2C_CFG", "no virtual a2c_clk_if 'clk'")
            end

            inA_cfg = inA_config_t::type_id::create("inA_cfg");
            if (!inA_cfg.randomize()) `uvm_fatal("A2C_RAND", "inA_cfg: randomize() failed")
            if (!uvm_config_db#(inA_vif_t)::get(this, "", "inA", inA_cfg.vif)) begin
                `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'inA'")
            end
            if (dual_dut) begin
                if (!uvm_config_db#(inA_vif_t)::get(this, "", "inA_model", inA_cfg.model_vif)) begin
                    `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'inA_model'")
                end
            end
            inA_cfg.clk_vif = clk_vif;
            inA_cfg.role = a2c_uvm_pkg::A2C_SRC;
            inA_cfg.port_name = "inA";
            inA_cfg.no_backpressure = 0;
            uvm_config_db#(inA_config_t)::set(this, "inA_agent", "cfg", inA_cfg);
            inA_agent = inA_agent_t::type_id::create("inA_agent", this);
            inA_digest = a2c_uvm_pkg::a2c_txn_digest#(inA_item_t)::type_id::create("inA_digest", this);
            inA_digest.port_name = "inA";
            inA_digest.dual = dual_dut;

            inB_cfg = inB_config_t::type_id::create("inB_cfg");
            if (!inB_cfg.randomize()) `uvm_fatal("A2C_RAND", "inB_cfg: randomize() failed")
            if (!uvm_config_db#(inB_vif_t)::get(this, "", "inB", inB_cfg.vif)) begin
                `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'inB'")
            end
            if (dual_dut) begin
                if (!uvm_config_db#(inB_vif_t)::get(this, "", "inB_model", inB_cfg.model_vif)) begin
                    `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'inB_model'")
                end
            end
            inB_cfg.clk_vif = clk_vif;
            inB_cfg.role = a2c_uvm_pkg::A2C_SRC;
            inB_cfg.port_name = "inB";
            inB_cfg.no_backpressure = 0;
            uvm_config_db#(inB_config_t)::set(this, "inB_agent", "cfg", inB_cfg);
            inB_agent = inB_agent_t::type_id::create("inB_agent", this);
            inB_digest = a2c_uvm_pkg::a2c_txn_digest#(inB_item_t)::type_id::create("inB_digest", this);
            inB_digest.port_name = "inB";
            inB_digest.dual = dual_dut;

            inC_cfg = inC_config_t::type_id::create("inC_cfg");
            if (!inC_cfg.randomize()) `uvm_fatal("A2C_RAND", "inC_cfg: randomize() failed")
            if (!uvm_config_db#(inC_vif_t)::get(this, "", "inC", inC_cfg.vif)) begin
                `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'inC'")
            end
            if (dual_dut) begin
                if (!uvm_config_db#(inC_vif_t)::get(this, "", "inC_model", inC_cfg.model_vif)) begin
                    `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'inC_model'")
                end
            end
            inC_cfg.clk_vif = clk_vif;
            inC_cfg.role = a2c_uvm_pkg::A2C_SRC;
            inC_cfg.port_name = "inC";
            inC_cfg.no_backpressure = 0;
            uvm_config_db#(inC_config_t)::set(this, "inC_agent", "cfg", inC_cfg);
            inC_agent = inC_agent_t::type_id::create("inC_agent", this);
            inC_digest = a2c_uvm_pkg::a2c_txn_digest#(inC_item_t)::type_id::create("inC_digest", this);
            inC_digest.port_name = "inC";
            inC_digest.dual = dual_dut;

            inN_cfg = inN_config_t::type_id::create("inN_cfg");
            if (!inN_cfg.randomize()) `uvm_fatal("A2C_RAND", "inN_cfg: randomize() failed")
            if (!uvm_config_db#(inN_vif_t)::get(this, "", "inN", inN_cfg.vif)) begin
                `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'inN'")
            end
            if (dual_dut) begin
                if (!uvm_config_db#(inN_vif_t)::get(this, "", "inN_model", inN_cfg.model_vif)) begin
                    `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'inN_model'")
                end
            end
            inN_cfg.clk_vif = clk_vif;
            inN_cfg.role = a2c_uvm_pkg::A2C_SRC;
            inN_cfg.port_name = "inN";
            inN_cfg.no_backpressure = 1;
            uvm_config_db#(inN_config_t)::set(this, "inN_agent", "cfg", inN_cfg);
            inN_agent = inN_agent_t::type_id::create("inN_agent", this);
            inN_digest = a2c_uvm_pkg::a2c_txn_digest#(inN_item_t)::type_id::create("inN_digest", this);
            inN_digest.port_name = "inN";
            inN_digest.dual = dual_dut;

            inM1_cfg = inM1_config_t::type_id::create("inM1_cfg");
            if (!inM1_cfg.randomize()) `uvm_fatal("A2C_RAND", "inM1_cfg: randomize() failed")
            if (!uvm_config_db#(inM1_vif_t)::get(this, "", "inM1", inM1_cfg.vif)) begin
                `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'inM1'")
            end
            if (dual_dut) begin
                if (!uvm_config_db#(inM1_vif_t)::get(this, "", "inM1_model", inM1_cfg.model_vif)) begin
                    `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'inM1_model'")
                end
            end
            inM1_cfg.clk_vif = clk_vif;
            inM1_cfg.role = a2c_uvm_pkg::A2C_SRC;
            inM1_cfg.port_name = "inM1";
            inM1_cfg.no_backpressure = 0;
            uvm_config_db#(inM1_config_t)::set(this, "inM1_agent", "cfg", inM1_cfg);
            inM1_agent = inM1_agent_t::type_id::create("inM1_agent", this);
            inM1_digest = a2c_uvm_pkg::a2c_txn_digest#(inM1_item_t)::type_id::create("inM1_digest", this);
            inM1_digest.port_name = "inM1";
            inM1_digest.dual = dual_dut;

            inM2_cfg = inM2_config_t::type_id::create("inM2_cfg");
            if (!inM2_cfg.randomize()) `uvm_fatal("A2C_RAND", "inM2_cfg: randomize() failed")
            if (!uvm_config_db#(inM2_vif_t)::get(this, "", "inM2", inM2_cfg.vif)) begin
                `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'inM2'")
            end
            if (dual_dut) begin
                if (!uvm_config_db#(inM2_vif_t)::get(this, "", "inM2_model", inM2_cfg.model_vif)) begin
                    `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'inM2_model'")
                end
            end
            inM2_cfg.clk_vif = clk_vif;
            inM2_cfg.role = a2c_uvm_pkg::A2C_SRC;
            inM2_cfg.port_name = "inM2";
            inM2_cfg.no_backpressure = 0;
            uvm_config_db#(inM2_config_t)::set(this, "inM2_agent", "cfg", inM2_cfg);
            inM2_agent = inM2_agent_t::type_id::create("inM2_agent", this);
            inM2_digest = a2c_uvm_pkg::a2c_txn_digest#(inM2_item_t)::type_id::create("inM2_digest", this);
            inM2_digest.port_name = "inM2";
            inM2_digest.dual = dual_dut;

            inM4_cfg = inM4_config_t::type_id::create("inM4_cfg");
            if (!inM4_cfg.randomize()) `uvm_fatal("A2C_RAND", "inM4_cfg: randomize() failed")
            if (!uvm_config_db#(inM4_vif_t)::get(this, "", "inM4", inM4_cfg.vif)) begin
                `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'inM4'")
            end
            if (dual_dut) begin
                if (!uvm_config_db#(inM4_vif_t)::get(this, "", "inM4_model", inM4_cfg.model_vif)) begin
                    `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'inM4_model'")
                end
            end
            inM4_cfg.clk_vif = clk_vif;
            inM4_cfg.role = a2c_uvm_pkg::A2C_SRC;
            inM4_cfg.port_name = "inM4";
            inM4_cfg.no_backpressure = 0;
            uvm_config_db#(inM4_config_t)::set(this, "inM4_agent", "cfg", inM4_cfg);
            inM4_agent = inM4_agent_t::type_id::create("inM4_agent", this);
            inM4_digest = a2c_uvm_pkg::a2c_txn_digest#(inM4_item_t)::type_id::create("inM4_digest", this);
            inM4_digest.port_name = "inM4";
            inM4_digest.dual = dual_dut;

            outA_cfg = outA_config_t::type_id::create("outA_cfg");
            if (!outA_cfg.randomize()) `uvm_fatal("A2C_RAND", "outA_cfg: randomize() failed")
            if (!uvm_config_db#(outA_vif_t)::get(this, "", "outA", outA_cfg.vif)) begin
                `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'outA'")
            end
            if (dual_dut) begin
                if (!uvm_config_db#(outA_vif_t)::get(this, "", "outA_model", outA_cfg.model_vif)) begin
                    `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'outA_model'")
                end
            end
            outA_cfg.clk_vif = clk_vif;
            outA_cfg.role = a2c_uvm_pkg::A2C_DST;
            outA_cfg.port_name = "outA";
            outA_cfg.no_backpressure = 0;
            uvm_config_db#(outA_config_t)::set(this, "outA_agent", "cfg", outA_cfg);
            outA_agent = outA_agent_t::type_id::create("outA_agent", this);
            outA_counter = a2c_uvm_pkg::a2c_txn_counter#(outA_item_t)::type_id::create("outA_counter", this);
            outA_counter.port_name = "outA";
            outA_counter.dual = dual_dut;
            outA_counter.clk_vif = clk_vif;
            outA_digest = a2c_uvm_pkg::a2c_txn_digest#(outA_item_t)::type_id::create("outA_digest", this);
            outA_digest.port_name = "outA";
            outA_digest.dual = dual_dut;

            outB_cfg = outB_config_t::type_id::create("outB_cfg");
            if (!outB_cfg.randomize()) `uvm_fatal("A2C_RAND", "outB_cfg: randomize() failed")
            if (!uvm_config_db#(outB_vif_t)::get(this, "", "outB", outB_cfg.vif)) begin
                `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'outB'")
            end
            if (dual_dut) begin
                if (!uvm_config_db#(outB_vif_t)::get(this, "", "outB_model", outB_cfg.model_vif)) begin
                    `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'outB_model'")
                end
            end
            outB_cfg.clk_vif = clk_vif;
            outB_cfg.role = a2c_uvm_pkg::A2C_DST;
            outB_cfg.port_name = "outB";
            outB_cfg.no_backpressure = 0;
            uvm_config_db#(outB_config_t)::set(this, "outB_agent", "cfg", outB_cfg);
            outB_agent = outB_agent_t::type_id::create("outB_agent", this);
            outB_counter = a2c_uvm_pkg::a2c_txn_counter#(outB_item_t)::type_id::create("outB_counter", this);
            outB_counter.port_name = "outB";
            outB_counter.dual = dual_dut;
            outB_counter.clk_vif = clk_vif;
            outB_digest = a2c_uvm_pkg::a2c_txn_digest#(outB_item_t)::type_id::create("outB_digest", this);
            outB_digest.port_name = "outB";
            outB_digest.dual = dual_dut;

            outC_cfg = outC_config_t::type_id::create("outC_cfg");
            if (!outC_cfg.randomize()) `uvm_fatal("A2C_RAND", "outC_cfg: randomize() failed")
            if (!uvm_config_db#(outC_vif_t)::get(this, "", "outC", outC_cfg.vif)) begin
                `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'outC'")
            end
            if (dual_dut) begin
                if (!uvm_config_db#(outC_vif_t)::get(this, "", "outC_model", outC_cfg.model_vif)) begin
                    `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'outC_model'")
                end
            end
            outC_cfg.clk_vif = clk_vif;
            outC_cfg.role = a2c_uvm_pkg::A2C_DST;
            outC_cfg.port_name = "outC";
            outC_cfg.no_backpressure = 0;
            uvm_config_db#(outC_config_t)::set(this, "outC_agent", "cfg", outC_cfg);
            outC_agent = outC_agent_t::type_id::create("outC_agent", this);
            outC_counter = a2c_uvm_pkg::a2c_txn_counter#(outC_item_t)::type_id::create("outC_counter", this);
            outC_counter.port_name = "outC";
            outC_counter.dual = dual_dut;
            outC_counter.clk_vif = clk_vif;
            outC_digest = a2c_uvm_pkg::a2c_txn_digest#(outC_item_t)::type_id::create("outC_digest", this);
            outC_digest.port_name = "outC";
            outC_digest.dual = dual_dut;

            outN_cfg = outN_config_t::type_id::create("outN_cfg");
            if (!outN_cfg.randomize()) `uvm_fatal("A2C_RAND", "outN_cfg: randomize() failed")
            if (!uvm_config_db#(outN_vif_t)::get(this, "", "outN", outN_cfg.vif)) begin
                `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'outN'")
            end
            if (dual_dut) begin
                if (!uvm_config_db#(outN_vif_t)::get(this, "", "outN_model", outN_cfg.model_vif)) begin
                    `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'outN_model'")
                end
            end
            outN_cfg.clk_vif = clk_vif;
            outN_cfg.role = a2c_uvm_pkg::A2C_DST;
            outN_cfg.port_name = "outN";
            outN_cfg.no_backpressure = 1;
            uvm_config_db#(outN_config_t)::set(this, "outN_agent", "cfg", outN_cfg);
            outN_agent = outN_agent_t::type_id::create("outN_agent", this);
            outN_counter = a2c_uvm_pkg::a2c_txn_counter#(outN_item_t)::type_id::create("outN_counter", this);
            outN_counter.port_name = "outN";
            outN_counter.dual = dual_dut;
            outN_counter.clk_vif = clk_vif;
            outN_digest = a2c_uvm_pkg::a2c_txn_digest#(outN_item_t)::type_id::create("outN_digest", this);
            outN_digest.port_name = "outN";
            outN_digest.dual = dual_dut;

            outM1_cfg = outM1_config_t::type_id::create("outM1_cfg");
            if (!outM1_cfg.randomize()) `uvm_fatal("A2C_RAND", "outM1_cfg: randomize() failed")
            if (!uvm_config_db#(outM1_vif_t)::get(this, "", "outM1", outM1_cfg.vif)) begin
                `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'outM1'")
            end
            if (dual_dut) begin
                if (!uvm_config_db#(outM1_vif_t)::get(this, "", "outM1_model", outM1_cfg.model_vif)) begin
                    `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'outM1_model'")
                end
            end
            outM1_cfg.clk_vif = clk_vif;
            outM1_cfg.role = a2c_uvm_pkg::A2C_DST;
            outM1_cfg.port_name = "outM1";
            outM1_cfg.no_backpressure = 0;
            uvm_config_db#(outM1_config_t)::set(this, "outM1_agent", "cfg", outM1_cfg);
            outM1_agent = outM1_agent_t::type_id::create("outM1_agent", this);
            outM1_counter = a2c_uvm_pkg::a2c_txn_counter#(outM1_item_t)::type_id::create("outM1_counter", this);
            outM1_counter.port_name = "outM1";
            outM1_counter.dual = dual_dut;
            outM1_counter.clk_vif = clk_vif;
            outM1_digest = a2c_uvm_pkg::a2c_txn_digest#(outM1_item_t)::type_id::create("outM1_digest", this);
            outM1_digest.port_name = "outM1";
            outM1_digest.dual = dual_dut;

            outM2_cfg = outM2_config_t::type_id::create("outM2_cfg");
            if (!outM2_cfg.randomize()) `uvm_fatal("A2C_RAND", "outM2_cfg: randomize() failed")
            if (!uvm_config_db#(outM2_vif_t)::get(this, "", "outM2", outM2_cfg.vif)) begin
                `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'outM2'")
            end
            if (dual_dut) begin
                if (!uvm_config_db#(outM2_vif_t)::get(this, "", "outM2_model", outM2_cfg.model_vif)) begin
                    `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'outM2_model'")
                end
            end
            outM2_cfg.clk_vif = clk_vif;
            outM2_cfg.role = a2c_uvm_pkg::A2C_DST;
            outM2_cfg.port_name = "outM2";
            outM2_cfg.no_backpressure = 0;
            uvm_config_db#(outM2_config_t)::set(this, "outM2_agent", "cfg", outM2_cfg);
            outM2_agent = outM2_agent_t::type_id::create("outM2_agent", this);
            outM2_counter = a2c_uvm_pkg::a2c_txn_counter#(outM2_item_t)::type_id::create("outM2_counter", this);
            outM2_counter.port_name = "outM2";
            outM2_counter.dual = dual_dut;
            outM2_counter.clk_vif = clk_vif;
            outM2_digest = a2c_uvm_pkg::a2c_txn_digest#(outM2_item_t)::type_id::create("outM2_digest", this);
            outM2_digest.port_name = "outM2";
            outM2_digest.dual = dual_dut;

            outM4_cfg = outM4_config_t::type_id::create("outM4_cfg");
            if (!outM4_cfg.randomize()) `uvm_fatal("A2C_RAND", "outM4_cfg: randomize() failed")
            if (!uvm_config_db#(outM4_vif_t)::get(this, "", "outM4", outM4_cfg.vif)) begin
                `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'outM4'")
            end
            if (dual_dut) begin
                if (!uvm_config_db#(outM4_vif_t)::get(this, "", "outM4_model", outM4_cfg.model_vif)) begin
                    `uvm_fatal("A2C_CFG", "no virtual a2c_rdy_vld_if 'outM4_model'")
                end
            end
            outM4_cfg.clk_vif = clk_vif;
            outM4_cfg.role = a2c_uvm_pkg::A2C_DST;
            outM4_cfg.port_name = "outM4";
            outM4_cfg.no_backpressure = 0;
            uvm_config_db#(outM4_config_t)::set(this, "outM4_agent", "cfg", outM4_cfg);
            outM4_agent = outM4_agent_t::type_id::create("outM4_agent", this);
            outM4_counter = a2c_uvm_pkg::a2c_txn_counter#(outM4_item_t)::type_id::create("outM4_counter", this);
            outM4_counter.port_name = "outM4";
            outM4_counter.dual = dual_dut;
            outM4_counter.clk_vif = clk_vif;
            outM4_digest = a2c_uvm_pkg::a2c_txn_digest#(outM4_item_t)::type_id::create("outM4_digest", this);
            outM4_digest.port_name = "outM4";
            outM4_digest.dual = dual_dut;
        endfunction

        virtual function void connect_phase(uvm_phase phase);
            outA_agent.mon.ap.connect(outA_counter.analysis_export);
            outB_agent.mon.ap.connect(outB_counter.analysis_export);
            outC_agent.mon.ap.connect(outC_counter.analysis_export);
            outN_agent.mon.ap.connect(outN_counter.analysis_export);
            outM1_agent.mon.ap.connect(outM1_counter.analysis_export);
            outM2_agent.mon.ap.connect(outM2_counter.analysis_export);
            outM4_agent.mon.ap.connect(outM4_counter.analysis_export);
            inA_digest.watch(inA_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);
            inB_digest.watch(inB_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);
            inC_digest.watch(inC_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);
            inN_digest.watch(inN_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);
            inM1_digest.watch(inM1_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);
            inM2_digest.watch(inM2_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);
            inM4_digest.watch(inM4_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);
            outA_digest.watch(outA_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);
            outB_digest.watch(outB_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);
            outC_digest.watch(outC_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);
            outN_digest.watch(outN_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);
            outM1_digest.watch(outM1_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);
            outM2_digest.watch(outM2_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);
            outM4_digest.watch(outM4_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);
            if (dual_dut) begin
                outA_agent.model_mon.ap.connect(outA_counter.model_export);
                outB_agent.model_mon.ap.connect(outB_counter.model_export);
                outC_agent.model_mon.ap.connect(outC_counter.model_export);
                outN_agent.model_mon.ap.connect(outN_counter.model_export);
                outM1_agent.model_mon.ap.connect(outM1_counter.model_export);
                outM2_agent.model_mon.ap.connect(outM2_counter.model_export);
                outM4_agent.model_mon.ap.connect(outM4_counter.model_export);
                inA_digest.watch(inA_agent.model_mon, a2c_uvm_pkg::A2C_MODEL_LANE);
                inB_digest.watch(inB_agent.model_mon, a2c_uvm_pkg::A2C_MODEL_LANE);
                inC_digest.watch(inC_agent.model_mon, a2c_uvm_pkg::A2C_MODEL_LANE);
                inN_digest.watch(inN_agent.model_mon, a2c_uvm_pkg::A2C_MODEL_LANE);
                inM1_digest.watch(inM1_agent.model_mon, a2c_uvm_pkg::A2C_MODEL_LANE);
                inM2_digest.watch(inM2_agent.model_mon, a2c_uvm_pkg::A2C_MODEL_LANE);
                inM4_digest.watch(inM4_agent.model_mon, a2c_uvm_pkg::A2C_MODEL_LANE);
                outA_digest.watch(outA_agent.model_mon, a2c_uvm_pkg::A2C_MODEL_LANE);
                outB_digest.watch(outB_agent.model_mon, a2c_uvm_pkg::A2C_MODEL_LANE);
                outC_digest.watch(outC_agent.model_mon, a2c_uvm_pkg::A2C_MODEL_LANE);
                outN_digest.watch(outN_agent.model_mon, a2c_uvm_pkg::A2C_MODEL_LANE);
                outM1_digest.watch(outM1_agent.model_mon, a2c_uvm_pkg::A2C_MODEL_LANE);
                outM2_digest.watch(outM2_agent.model_mon, a2c_uvm_pkg::A2C_MODEL_LANE);
                outM4_digest.watch(outM4_agent.model_mon, a2c_uvm_pkg::A2C_MODEL_LANE);
                if (inA_agent.model_cmp != null) begin
                    comparators.push_back(inA_agent.model_cmp);
                    inA_digest.cmp = inA_agent.model_cmp;
                end
                if (inB_agent.model_cmp != null) begin
                    comparators.push_back(inB_agent.model_cmp);
                    inB_digest.cmp = inB_agent.model_cmp;
                end
                if (inC_agent.model_cmp != null) begin
                    comparators.push_back(inC_agent.model_cmp);
                    inC_digest.cmp = inC_agent.model_cmp;
                end
                if (inN_agent.model_cmp != null) begin
                    comparators.push_back(inN_agent.model_cmp);
                    inN_digest.cmp = inN_agent.model_cmp;
                end
                if (inM1_agent.model_cmp != null) begin
                    comparators.push_back(inM1_agent.model_cmp);
                    inM1_digest.cmp = inM1_agent.model_cmp;
                end
                if (inM2_agent.model_cmp != null) begin
                    comparators.push_back(inM2_agent.model_cmp);
                    inM2_digest.cmp = inM2_agent.model_cmp;
                end
                if (inM4_agent.model_cmp != null) begin
                    comparators.push_back(inM4_agent.model_cmp);
                    inM4_digest.cmp = inM4_agent.model_cmp;
                end
                if (outA_agent.model_cmp != null) begin
                    comparators.push_back(outA_agent.model_cmp);
                    outA_digest.cmp = outA_agent.model_cmp;
                end
                if (outB_agent.model_cmp != null) begin
                    comparators.push_back(outB_agent.model_cmp);
                    outB_digest.cmp = outB_agent.model_cmp;
                end
                if (outC_agent.model_cmp != null) begin
                    comparators.push_back(outC_agent.model_cmp);
                    outC_digest.cmp = outC_agent.model_cmp;
                end
                if (outN_agent.model_cmp != null) begin
                    comparators.push_back(outN_agent.model_cmp);
                    outN_digest.cmp = outN_agent.model_cmp;
                end
                if (outM1_agent.model_cmp != null) begin
                    comparators.push_back(outM1_agent.model_cmp);
                    outM1_digest.cmp = outM1_agent.model_cmp;
                end
                if (outM2_agent.model_cmp != null) begin
                    comparators.push_back(outM2_agent.model_cmp);
                    outM2_digest.cmp = outM2_agent.model_cmp;
                end
                if (outM4_agent.model_cmp != null) begin
                    comparators.push_back(outM4_agent.model_cmp);
                    outM4_digest.cmp = outM4_agent.model_cmp;
                end
                outA_agent.model_cmp.counted = 1;
                outB_agent.model_cmp.counted = 1;
                outC_agent.model_cmp.counted = 1;
                outN_agent.model_cmp.counted = 1;
                outM1_agent.model_cmp.counted = 1;
                outM2_agent.model_cmp.counted = 1;
                outM4_agent.model_cmp.counted = 1;
            end
        endfunction

        // The base test calls this in paired mode each time wait_for_outputs()
        // returns. A comparator with auto_stable cleared takes its stable
        // points from the user region instead.
        function void model_stable_point();
            foreach (comparators[i]) begin
                if (comparators[i].auto_stable) begin
                    comparators[i].stable_point();
                end
            end
        endfunction
    endclass : rdyVldRelay_env

// GENERATED_CODE_END

// user package items here

// GENERATED_CODE_BEGIN --template=uvmPkg --section=footer

endpackage : rdyVldRelay_uvm_pkg

// GENERATED_CODE_END
