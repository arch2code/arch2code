// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=reqAckRelay
// GENERATED_CODE_BEGIN --template=uvmPkg --section=header

package reqAckRelay_uvm_pkg;
    import uvm_pkg::*;
    `include "uvm_macros.svh"
    import req_ack_uvm_pkg::*;
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=uvmPkg --section=items

    typedef req_ack_agent #(.data_t(pay1St), .rdata_t(pay1St)) inA_agent_t;
    typedef inA_agent_t::item_t inA_item_t;
    typedef inA_agent_t::config_t inA_config_t;
    typedef virtual a2c_req_ack_if #(.data_t(pay1St), .rdata_t(pay1St)) inA_vif_t;
    typedef req_ack_agent #(.data_t(pay37St), .rdata_t(pay37St)) inB_agent_t;
    typedef inB_agent_t::item_t inB_item_t;
    typedef inB_agent_t::config_t inB_config_t;
    typedef virtual a2c_req_ack_if #(.data_t(pay37St), .rdata_t(pay37St)) inB_vif_t;
    typedef req_ack_agent #(.data_t(pay130St), .rdata_t(pay130St)) inC_agent_t;
    typedef inC_agent_t::item_t inC_item_t;
    typedef inC_agent_t::config_t inC_config_t;
    typedef virtual a2c_req_ack_if #(.data_t(pay130St), .rdata_t(pay130St)) inC_vif_t;
    typedef req_ack_agent #(.data_t(pay1St), .rdata_t(pay1St)) outA_agent_t;
    typedef outA_agent_t::item_t outA_item_t;
    typedef outA_agent_t::config_t outA_config_t;
    typedef virtual a2c_req_ack_if #(.data_t(pay1St), .rdata_t(pay1St)) outA_vif_t;
    typedef req_ack_agent #(.data_t(pay37St), .rdata_t(pay37St)) outB_agent_t;
    typedef outB_agent_t::item_t outB_item_t;
    typedef outB_agent_t::config_t outB_config_t;
    typedef virtual a2c_req_ack_if #(.data_t(pay37St), .rdata_t(pay37St)) outB_vif_t;
    typedef req_ack_agent #(.data_t(pay130St), .rdata_t(pay130St)) outC_agent_t;
    typedef outC_agent_t::item_t outC_item_t;
    typedef outC_agent_t::config_t outC_config_t;
    typedef virtual a2c_req_ack_if #(.data_t(pay130St), .rdata_t(pay130St)) outC_vif_t;

    class reqAckRelay_env extends uvm_env;
        inA_agent_t inA_agent;
        inB_agent_t inB_agent;
        inC_agent_t inC_agent;
        outA_agent_t outA_agent;
        outB_agent_t outB_agent;
        outC_agent_t outC_agent;
        a2c_uvm_pkg::a2c_txn_counter #(outA_item_t) outA_counter;
        a2c_uvm_pkg::a2c_txn_counter #(outB_item_t) outB_counter;
        a2c_uvm_pkg::a2c_txn_counter #(outC_item_t) outC_counter;
        a2c_uvm_pkg::a2c_txn_digest #(inA_item_t) inA_digest;
        a2c_uvm_pkg::a2c_txn_digest #(inB_item_t) inB_digest;
        a2c_uvm_pkg::a2c_txn_digest #(inC_item_t) inC_digest;
        a2c_uvm_pkg::a2c_txn_digest #(outA_item_t) outA_digest;
        a2c_uvm_pkg::a2c_txn_digest #(outB_item_t) outB_digest;
        a2c_uvm_pkg::a2c_txn_digest #(outC_item_t) outC_digest;
        virtual a2c_clk_if clk_vif;
        // Paired mode, set from a2c_dual_dut: each agent also drives and
        // monitors the model DUT's <port>_model pins, and comparators lists the
        // agents' model_cmp comparators.
        bit dual_dut;
        a2c_uvm_pkg::a2c_comparator_base comparators[$];

        `uvm_component_utils(reqAckRelay_env)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void build_phase(uvm_phase phase);
            inA_config_t inA_cfg;
            inB_config_t inB_cfg;
            inC_config_t inC_cfg;
            outA_config_t outA_cfg;
            outB_config_t outB_cfg;
            outC_config_t outC_cfg;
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
                `uvm_fatal("A2C_CFG", "no virtual a2c_req_ack_if 'inA'")
            end
            if (dual_dut) begin
                if (!uvm_config_db#(inA_vif_t)::get(this, "", "inA_model", inA_cfg.model_vif)) begin
                    `uvm_fatal("A2C_CFG", "no virtual a2c_req_ack_if 'inA_model'")
                end
            end
            inA_cfg.clk_vif = clk_vif;
            inA_cfg.role = a2c_uvm_pkg::A2C_SRC;
            inA_cfg.port_name = "inA";
            uvm_config_db#(inA_config_t)::set(this, "inA_agent", "cfg", inA_cfg);
            inA_agent = inA_agent_t::type_id::create("inA_agent", this);
            inA_digest = a2c_uvm_pkg::a2c_txn_digest#(inA_item_t)::type_id::create("inA_digest", this);
            inA_digest.port_name = "inA";
            inA_digest.dual = dual_dut;

            inB_cfg = inB_config_t::type_id::create("inB_cfg");
            if (!inB_cfg.randomize()) `uvm_fatal("A2C_RAND", "inB_cfg: randomize() failed")
            if (!uvm_config_db#(inB_vif_t)::get(this, "", "inB", inB_cfg.vif)) begin
                `uvm_fatal("A2C_CFG", "no virtual a2c_req_ack_if 'inB'")
            end
            if (dual_dut) begin
                if (!uvm_config_db#(inB_vif_t)::get(this, "", "inB_model", inB_cfg.model_vif)) begin
                    `uvm_fatal("A2C_CFG", "no virtual a2c_req_ack_if 'inB_model'")
                end
            end
            inB_cfg.clk_vif = clk_vif;
            inB_cfg.role = a2c_uvm_pkg::A2C_SRC;
            inB_cfg.port_name = "inB";
            uvm_config_db#(inB_config_t)::set(this, "inB_agent", "cfg", inB_cfg);
            inB_agent = inB_agent_t::type_id::create("inB_agent", this);
            inB_digest = a2c_uvm_pkg::a2c_txn_digest#(inB_item_t)::type_id::create("inB_digest", this);
            inB_digest.port_name = "inB";
            inB_digest.dual = dual_dut;

            inC_cfg = inC_config_t::type_id::create("inC_cfg");
            if (!inC_cfg.randomize()) `uvm_fatal("A2C_RAND", "inC_cfg: randomize() failed")
            if (!uvm_config_db#(inC_vif_t)::get(this, "", "inC", inC_cfg.vif)) begin
                `uvm_fatal("A2C_CFG", "no virtual a2c_req_ack_if 'inC'")
            end
            if (dual_dut) begin
                if (!uvm_config_db#(inC_vif_t)::get(this, "", "inC_model", inC_cfg.model_vif)) begin
                    `uvm_fatal("A2C_CFG", "no virtual a2c_req_ack_if 'inC_model'")
                end
            end
            inC_cfg.clk_vif = clk_vif;
            inC_cfg.role = a2c_uvm_pkg::A2C_SRC;
            inC_cfg.port_name = "inC";
            uvm_config_db#(inC_config_t)::set(this, "inC_agent", "cfg", inC_cfg);
            inC_agent = inC_agent_t::type_id::create("inC_agent", this);
            inC_digest = a2c_uvm_pkg::a2c_txn_digest#(inC_item_t)::type_id::create("inC_digest", this);
            inC_digest.port_name = "inC";
            inC_digest.dual = dual_dut;

            outA_cfg = outA_config_t::type_id::create("outA_cfg");
            if (!outA_cfg.randomize()) `uvm_fatal("A2C_RAND", "outA_cfg: randomize() failed")
            if (!uvm_config_db#(outA_vif_t)::get(this, "", "outA", outA_cfg.vif)) begin
                `uvm_fatal("A2C_CFG", "no virtual a2c_req_ack_if 'outA'")
            end
            if (dual_dut) begin
                if (!uvm_config_db#(outA_vif_t)::get(this, "", "outA_model", outA_cfg.model_vif)) begin
                    `uvm_fatal("A2C_CFG", "no virtual a2c_req_ack_if 'outA_model'")
                end
            end
            outA_cfg.clk_vif = clk_vif;
            outA_cfg.role = a2c_uvm_pkg::A2C_DST;
            outA_cfg.port_name = "outA";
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
                `uvm_fatal("A2C_CFG", "no virtual a2c_req_ack_if 'outB'")
            end
            if (dual_dut) begin
                if (!uvm_config_db#(outB_vif_t)::get(this, "", "outB_model", outB_cfg.model_vif)) begin
                    `uvm_fatal("A2C_CFG", "no virtual a2c_req_ack_if 'outB_model'")
                end
            end
            outB_cfg.clk_vif = clk_vif;
            outB_cfg.role = a2c_uvm_pkg::A2C_DST;
            outB_cfg.port_name = "outB";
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
                `uvm_fatal("A2C_CFG", "no virtual a2c_req_ack_if 'outC'")
            end
            if (dual_dut) begin
                if (!uvm_config_db#(outC_vif_t)::get(this, "", "outC_model", outC_cfg.model_vif)) begin
                    `uvm_fatal("A2C_CFG", "no virtual a2c_req_ack_if 'outC_model'")
                end
            end
            outC_cfg.clk_vif = clk_vif;
            outC_cfg.role = a2c_uvm_pkg::A2C_DST;
            outC_cfg.port_name = "outC";
            uvm_config_db#(outC_config_t)::set(this, "outC_agent", "cfg", outC_cfg);
            outC_agent = outC_agent_t::type_id::create("outC_agent", this);
            outC_counter = a2c_uvm_pkg::a2c_txn_counter#(outC_item_t)::type_id::create("outC_counter", this);
            outC_counter.port_name = "outC";
            outC_counter.dual = dual_dut;
            outC_counter.clk_vif = clk_vif;
            outC_digest = a2c_uvm_pkg::a2c_txn_digest#(outC_item_t)::type_id::create("outC_digest", this);
            outC_digest.port_name = "outC";
            outC_digest.dual = dual_dut;
        endfunction

        virtual function void connect_phase(uvm_phase phase);
            outA_agent.mon.ap.connect(outA_counter.analysis_export);
            outB_agent.mon.ap.connect(outB_counter.analysis_export);
            outC_agent.mon.ap.connect(outC_counter.analysis_export);
            inA_digest.watch(inA_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);
            inB_digest.watch(inB_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);
            inC_digest.watch(inC_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);
            outA_digest.watch(outA_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);
            outB_digest.watch(outB_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);
            outC_digest.watch(outC_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);
            if (dual_dut) begin
                outA_agent.model_mon.ap.connect(outA_counter.model_export);
                outB_agent.model_mon.ap.connect(outB_counter.model_export);
                outC_agent.model_mon.ap.connect(outC_counter.model_export);
                inA_digest.watch(inA_agent.model_mon, a2c_uvm_pkg::A2C_MODEL_LANE);
                inB_digest.watch(inB_agent.model_mon, a2c_uvm_pkg::A2C_MODEL_LANE);
                inC_digest.watch(inC_agent.model_mon, a2c_uvm_pkg::A2C_MODEL_LANE);
                outA_digest.watch(outA_agent.model_mon, a2c_uvm_pkg::A2C_MODEL_LANE);
                outB_digest.watch(outB_agent.model_mon, a2c_uvm_pkg::A2C_MODEL_LANE);
                outC_digest.watch(outC_agent.model_mon, a2c_uvm_pkg::A2C_MODEL_LANE);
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
                outA_agent.model_cmp.counted = 1;
                outB_agent.model_cmp.counted = 1;
                outC_agent.model_cmp.counted = 1;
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
    endclass : reqAckRelay_env

// GENERATED_CODE_END

// user package items here

// GENERATED_CODE_BEGIN --template=uvmPkg --section=footer

endpackage : reqAckRelay_uvm_pkg

// GENERATED_CODE_END
