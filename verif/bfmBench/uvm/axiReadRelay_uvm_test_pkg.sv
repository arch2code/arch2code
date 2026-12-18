// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiReadRelay
// GENERATED_CODE_BEGIN --template=uvmTest --section=header

`ifndef AXIREADRELAY_UVM_TEST_PKG_SV
`define AXIREADRELAY_UVM_TEST_PKG_SV

`ifndef A2C_UVM_PKG
`define A2C_UVM_PKG A2C_UVM_PKG_is_not_defined__define_it_as_the_variant_uvm_package
`endif

package axiReadRelay_uvm_test_pkg;
    import uvm_pkg::*;
    `include "uvm_macros.svh"
    import a2c_uvm_pkg::*;
    import axi_read_uvm_pkg::*;
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
    import axiTypes_package::*;
    import `A2C_UVM_PKG::*;

// GENERATED_CODE_END

    // The UVM rows of interfaces/axi_read/axi_read_testplan.md ("UVM rows").
    // The DUT is axiReadRelay: two independent lanes, each a register slice
    // from in<L> to out<L> on AR and R. The out<L> agents are slaves that
    // serve each lane from their own memory, in AR order. Each run passes
    // +bench=axi_read and +no_rate. Without +bench=axi_read the model relay's
    // lane threads return at once and the model DUT moves nothing. +no_rate
    // turns off the bench's exact-clock checks, which expect the bench's own
    // sender and completer patterns, not the agents' timing.
    import axiTypes_package::*;

    localparam int unsigned AXR_SMOKE_BURSTS = 48;
    localparam int unsigned AXR_RANDOM_BURSTS = 96;
    localparam longint unsigned AXR_PAGE = 4096;
    // How close to a 4 KB boundary a burst near one starts.
    localparam longint unsigned AXR_NEAR = 64;

    `uvm_analysis_imp_decl(_axr_in)
    `uvm_analysis_imp_decl(_axr_out)

    // One lane's check. Each burst in<L> completes must equal the oldest
    // burst out<L> completed that has not been paired: its AR fields and
    // every beat's data, response and user bits. The slice keeps AR and R
    // order, and a burst on out<L> completes before it does on in<L>. No
    // burst may stay unpaired at the end. The prediction comes from the
    // monitors, never from the model. corrupt_at, above 0, flips address bit 0
    // of the expectation of that burst (counted from 1): the fault of
    // axiReadRelay_sb_fault_test. With corrupt_data set it flips bit 0 of the
    // burst's last data beat instead.
    class axiReadRelay_lane_sb #(type ITEM_T = uvm_sequence_item) extends uvm_component;
        typedef axiReadRelay_lane_sb#(ITEM_T) this_t;

        uvm_analysis_imp_axr_in #(ITEM_T, this_t)  in_export;
        uvm_analysis_imp_axr_out #(ITEM_T, this_t) out_export;
        string        lane_name;
        int unsigned  corrupt_at;
        bit           corrupt_data;
        int unsigned  checked;
        protected ITEM_T ins[$];
        protected ITEM_T outs[$];

        `uvm_component_param_utils(axiReadRelay_lane_sb#(ITEM_T))

        function new(string name, uvm_component parent);
            super.new(name, parent);
            in_export  = new("in_export", this);
            out_export = new("out_export", this);
        endfunction

        function void write_axr_in(ITEM_T it);
            ins.push_back(it);
            match();
        endfunction

        function void write_axr_out(ITEM_T it);
            outs.push_back(it);
            match();
        endfunction

        protected function void match();
            while (ins.size() != 0 && outs.size() != 0) begin
                ITEM_T got = ins.pop_front();
                ITEM_T exp = outs.pop_front();
                bit    fault = checked + 1 == corrupt_at;
                if (fault) begin
                    ITEM_T c;
                    $cast(c, exp.clone());
                    if (corrupt_data) c.data[c.data.size() - 1] = c.data[c.data.size() - 1] ^ 1'b1;
                    else c.addr[0] = ~c.addr[0];
                    exp = c;
                end
                if (!got.compare(exp)) begin
                    `uvm_error("AXR_SB", $sformatf("%s: burst %0d in is %s, out was %s%s", lane_name, checked,
                                                   got.convert2string(), exp.convert2string(),
                                                   a2c_select_str(fault, " (injected fault)", "")))
                end
                checked++;
            end
        endfunction

        virtual function void check_phase(uvm_phase phase);
            super.check_phase(phase);
            if (ins.size() != 0 || outs.size() != 0) begin
                `uvm_error("AXR_SB", $sformatf("%s: %0d bursts in and %0d out are unpaired", lane_name, ins.size(), outs.size()))
            end
            `uvm_info("AXR_SB", $sformatf("%s: %0d bursts checked", lane_name, checked), UVM_LOW)
        endfunction
    endclass : axiReadRelay_lane_sb

    // n bursts on one lane. Burst k is FIXED, INCR or WRAP in turn, of any
    // legal size and length. With near_pct percent odds it starts within
    // AXR_NEAR bytes of a 4 KB boundary, on either side, and one INCR burst
    // in three of those ends exactly at the boundary. The item's own
    // constraints keep every burst legal (R12): an INCR burst never crosses
    // a 4 KB boundary, and a WRAP burst is 2, 4, 8 or 16 beats from an
    // address aligned to its size. Before each AR the master idles 0 to
    // max_gap clocks. On a lane whose port binds no USER type the USER bits
    // are 0, since the port does not carry them.
    class axiReadRelay_lane_seq #(type addr_t = logic [31:0], type data_t = logic [31:0], type aruser_t = logic,
                                  type ruser_t = logic, type id_t = logic [3:0])
        extends axi_read_base_seq #(addr_t, data_t, aruser_t, ruser_t, id_t);
        int unsigned n = 1;
        int unsigned near_pct = 100;
        int unsigned max_gap;
        bit          has_user = 1;

        `uvm_object_param_utils(axiReadRelay_lane_seq#(addr_t, data_t, aruser_t, ruser_t, id_t))

        function new(string name = "axiReadRelay_lane_seq");
            super.new(name);
        endfunction

        virtual task body();
            for (int unsigned k = 0; k < n; k++) begin
                item_t it = new_item($sformatf("burst%0d", k));
                axi_burst_e b = axi_burst_e'(k % 3);
                bit near, at_end;
                if (!std::randomize(near) with { near dist { 1'b1 := near_pct, 1'b0 := 100 - near_pct }; }) begin
                    `uvm_fatal("AXR_SEQ", "near: randomize failed")
                end
                at_end = near && b == AXI_INCR && (k / 3) % 3 == 0;
                if (!it.randomize() with {
                        burst == b;
                        !has_user -> aruser == '0;
                        gap <= max_gap;
                        near -> ((addr % AXR_PAGE) >= AXR_PAGE - AXR_NEAR || (addr % AXR_PAGE) < AXR_NEAR);
                        at_end -> ((addr % AXR_PAGE) & ~((64'd1 << size) - 1)) + ((64'(len) + 1) << size) == AXR_PAGE;
                    }) begin
                    `uvm_fatal("AXR_SEQ", $sformatf("burst %0d: randomize failed", k))
                end
                send(it);
            end
            wait_for_reads();
        endtask
    endclass : axiReadRelay_lane_seq

    // One lane of the relay: its scoreboard, and a second scoreboard on the
    // model lane in paired mode. It also counts the clocks an AR on in<L>
    // was offered and refused, per lane of the pins. axi_read has no
    // real-time rule (SIMULATOR_INTEGRATION.md section 9.6).
    class axiReadRelay_lane #(type AGENT_T = uvm_component, type SEQ_T = uvm_sequence_base,
                              type VIF_T = int) extends uvm_component;
        typedef AGENT_T::item_t item_t;

        string                       lane_name;
        AGENT_T                      in_agent;
        AGENT_T                      out_agent;
        a2c_txn_counter#(item_t)     counter;
        bit                          dual;
        int unsigned                 corrupt_at;
        bit                          corrupt_data;
        axiReadRelay_lane_sb#(item_t) sb;
        axiReadRelay_lane_sb#(item_t) model_sb;
        longint unsigned             refused[2];

        `uvm_component_param_utils(axiReadRelay_lane#(AGENT_T, SEQ_T, VIF_T))

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        function void setup(string lane_name, AGENT_T in_agent, AGENT_T out_agent, a2c_txn_counter#(item_t) counter,
                            bit dual);
            this.lane_name = lane_name;
            this.in_agent  = in_agent;
            this.out_agent = out_agent;
            this.counter   = counter;
            this.dual      = dual;
        endfunction

        virtual function void build_phase(uvm_phase phase);
            super.build_phase(phase);
            sb = axiReadRelay_lane_sb#(item_t)::type_id::create("sb", this);
            sb.lane_name  = lane_name;
            sb.corrupt_at   = corrupt_at;
            sb.corrupt_data = corrupt_data;
            if (dual) begin
                model_sb = axiReadRelay_lane_sb#(item_t)::type_id::create("model_sb", this);
                model_sb.lane_name  = {lane_name, " model lane"};
                model_sb.corrupt_at   = corrupt_at;
                model_sb.corrupt_data = corrupt_data;
            end
        endfunction

        virtual function void connect_phase(uvm_phase phase);
            super.connect_phase(phase);
            in_agent.mon.ap.connect(sb.in_export);
            out_agent.mon.ap.connect(sb.out_export);
            if (dual) begin
                in_agent.model_mon.ap.connect(model_sb.in_export);
                out_agent.model_mon.ap.connect(model_sb.out_export);
            end
        endfunction

        virtual task run_phase(uvm_phase phase);
            fork
                watch(A2C_DUT_LANE, in_agent.cfg.vif);
                if (dual) watch(A2C_MODEL_LANE, in_agent.cfg.model_vif);
            join_none
        endtask

        protected task automatic watch(a2c_lane_e l, VIF_T vif);
            in_agent.cfg.clk_vif.wait_reset_release();
            forever begin
                in_agent.cfg.clk_vif.sample_edge();
                if (in_agent.cfg.clk_vif.in_reset()) continue;
                if (vif.arvalid === 1'b1 && vif.arready !== 1'b1) refused[l]++;
            end
        endtask

        // Declares n bursts on the output counter and sends them.
        task send(int unsigned n, int unsigned near_pct, int unsigned max_gap, bit has_user);
            SEQ_T seq = SEQ_T::type_id::create({"seq", lane_name});
            seq.n        = n;
            seq.near_pct = near_pct;
            seq.max_gap  = max_gap;
            seq.has_user = has_user;
            counter.expect_count(n);
            seq.start(in_agent.sqr);
        endtask
    endclass : axiReadRelay_lane

    typedef axiReadRelay_lane_seq#(axiAddrASt, axiDataASt) axiReadRelay_seqA_t;
    typedef axiReadRelay_lane_seq#(axiAddrBSt, axiDataBSt, axiUser5St, axiUser3St, axiIdB2T) axiReadRelay_seqB_t;

    // +axr_corrupt_at=<k> (or the axr_corrupt_at config key) puts the
    // scoreboard fault on lane B's burst k; +axr_corrupt_data makes it a data
    // fault. The slaves' memories return a hash of each unwritten byte's
    // address (A2C_MEM_FILL_RANDOM), so every beat carries data that differs
    // by address and the scoreboards check real read data. The agent's
    // default fill is zero. In paired mode both lanes read the one memory.
    class axiReadRelay_tb_env extends axiReadRelay_env;
        axiReadRelay_lane#(inA_agent_t, axiReadRelay_seqA_t, inA_vif_t) laneA;
        axiReadRelay_lane#(inB_agent_t, axiReadRelay_seqB_t, inB_vif_t) laneB;
        int unsigned corrupt_at;
        bit          corrupt_data;
        int unsigned max_gap[AX_LANES];

        `uvm_component_utils(axiReadRelay_tb_env)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void build_phase(uvm_phase phase);
            super.build_phase(phase);
            if (!uvm_config_db#(int unsigned)::get(this, "", "axr_corrupt_at", corrupt_at)) corrupt_at = 0;
            void'($value$plusargs("axr_corrupt_at=%d", corrupt_at));
            corrupt_data = $test$plusargs("axr_corrupt_data");
            laneA = axiReadRelay_lane#(inA_agent_t, axiReadRelay_seqA_t, inA_vif_t)::type_id::create("laneA", this);
            laneB = axiReadRelay_lane#(inB_agent_t, axiReadRelay_seqB_t, inB_vif_t)::type_id::create("laneB", this);
            laneA.setup("A", inA_agent, outA_agent, outA_counter, dual_dut);
            laneB.setup("B", inB_agent, outB_agent, outB_counter, dual_dut);
            laneB.corrupt_at   = corrupt_at;
            laneB.corrupt_data = corrupt_data;
        endfunction

        virtual function void connect_phase(uvm_phase phase);
            super.connect_phase(phase);
            outA_agent.cfg.mem.fill = A2C_MEM_FILL_RANDOM;
            outB_agent.cfg.mem.fill = A2C_MEM_FILL_RANDOM;
        endfunction

        // n bursts on every lane, each lane in parallel.
        task send_all(int unsigned n, int unsigned near_pct);
            `uvm_info("AXR_TEST", $sformatf("%0d bursts per lane, %0d%% near a 4 KB boundary, max_gap %p", n, near_pct,
                                            max_gap), UVM_LOW)
            fork
                laneA.send(n, near_pct, max_gap[AX_LANE_A], 0);
                laneB.send(n, near_pct, max_gap[AX_LANE_B], 1);
            join
        endtask
    endclass : axiReadRelay_tb_env

// GENERATED_CODE_BEGIN --template=uvmTest --section=tests

    // Waits for reset, runs run_body(), then waits for every output's
    // expected transactions. A test sets its own default deadline, quiet
    // window and clock stop in its constructor; +a2c_output_deadline_cycles,
    // +a2c_quiet_cycles and +a2c_clock_stop_cycles override them. A clock
    // with no edge for clock_stop_cycles of its periods has stopped. In
    // paired mode the drain at the end of the run phase has its own window,
    // deadline and catch-up after a cut, which a test may set in its
    // constructor too, and +a2c_drain_quiet_cycles,
    // +a2c_drain_deadline_cycles and +a2c_drain_catchup_cycles override.
    // Left at -1, the window and deadline take quiet_cycles and
    // output_deadline_cycles, and the catch-up takes each replay log's
    // deadline. +a2c_drain_cut_expected=1 reports the drain's cuts as
    // UVM_INFO. A master in paired mode declares a lane dead when it trails
    // the other by lane_skew_cycles clocks, and the other lane dead too
    // when, left alone, it makes no progress for lone_lane_cycles
    // clocks. In either mode a master that holds an item while no port
    // makes a handshake for joint_stall_cycles clocks raises one
    // A2C_JOINT_STALL. In paired mode the masters then declare every live
    // lane dead, and in single mode the run ends there, as at the run
    // timeout. Left at -1 each keeps the master's own
    // 200000, +a2c_lane_skew_cycles, +a2c_lone_lane_cycles and
    // +a2c_joint_stall_cycles override them, and 0 turns a rule off. A
    // paired-mode master that holds its next item back for the model lane,
    // with the DUT lane ready for it, for model_throttle_cycles clocks in a
    // row raises A2C_MODEL_THROTTLE; left at -1 it keeps the master's
    // own bound, +a2c_model_throttle_cycles overrides it, and 0 turns the
    // rule off. A run that sends nothing on an input, the register bus
    // aside on a block with another input, and expects no output
    // transaction warns at check_phase, unless no_stimulus_expected
    // (+a2c_no_stimulus_expected=1) is set, which also lets every
    // comparator compare no pair. A run phase still running at
    // its run timeout, counted in clocks of clk, ends with one
    // A2C_RUN_TIMEOUT error naming the ports that wait and the objections
    // raised, and check_phase still runs. Left at -1, the timeout is
    // run_timeout_floor_cycles plus run_timeout_factor times the work the
    // test has declared, each knob left at -1 taking a2c_run_timeout's
    // default, and a progress rule counting at that point may report
    // first; run_timeout_cycles above 0 fixes it and 0 turns it off, as
    // does run_timeout.fix(), from any phase.
    // +a2c_run_timeout_cycles, +a2c_run_timeout_floor_cycles and
    // +a2c_run_timeout_factor override them. rt_gap_cycles,
    // rt_latency_cycles, rt_lag_cycles, rt_refusal_cycles and
    // rt_on_model set the real-time rules of every a2c_rt_checker the
    // env holds; left at -1 each keeps the checker's own, and
    // +a2c_rt_gap_cycles, +a2c_rt_latency_cycles, +a2c_rt_lag_cycles,
    // +a2c_rt_refusal_cycles and +a2c_rt_on_model override them. With
    // expect_from_model (+a2c_expect_from_model=1) set, an output needs no
    // expect_count() in paired mode: the model lane's count is the DUT lane's
    // expectation, and wait_for_outputs() returns once the outputs have
    // been quiet for quiet_cycles. A run with one DUT has no model lane,
    // so build_phase clears expect_from_model there and the test declares
    // its counts. reset_dut() pulses the resets mid-run.
    class axiReadRelay_base_test extends uvm_test implements a2c_run_work;
        axiReadRelay_tb_env env;
        int unsigned output_deadline_cycles = 200000;
        int unsigned quiet_cycles = 1000;
        int unsigned clock_stop_cycles = 1000;
        int          drain_quiet_cycles = -1;
        int          drain_deadline_cycles = -1;
        int          drain_catchup_cycles = -1;
        bit          drain_cut_expected;
        int          lane_skew_cycles = -1;
        int          lone_lane_cycles = -1;
        int          joint_stall_cycles = -1;
        int          model_throttle_cycles = -1;
        bit          no_stimulus_expected;
        bit          expect_from_model;
        int          run_timeout_cycles = -1;
        int          run_timeout_floor_cycles = -1;
        int          run_timeout_factor = -1;
        int          rt_gap_cycles = -1;
        int          rt_latency_cycles = -1;
        int          rt_lag_cycles = -1;
        int          rt_refusal_cycles = -1;
        int          rt_on_model = -1;
        a2c_run_timeout run_timeout;

        `uvm_component_utils(axiReadRelay_base_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void build_phase(uvm_phase phase);
            bit dual;
            super.build_phase(phase);
            void'($value$plusargs("a2c_output_deadline_cycles=%d", output_deadline_cycles));
            void'($value$plusargs("a2c_quiet_cycles=%d", quiet_cycles));
            void'($value$plusargs("a2c_clock_stop_cycles=%d", clock_stop_cycles));
            if (drain_quiet_cycles < 0) drain_quiet_cycles = quiet_cycles;
            if (drain_deadline_cycles < 0) drain_deadline_cycles = output_deadline_cycles;
            void'($value$plusargs("a2c_drain_quiet_cycles=%d", drain_quiet_cycles));
            void'($value$plusargs("a2c_drain_deadline_cycles=%d", drain_deadline_cycles));
            void'($value$plusargs("a2c_drain_catchup_cycles=%d", drain_catchup_cycles));
            void'($value$plusargs("a2c_drain_cut_expected=%d", drain_cut_expected));
            void'($value$plusargs("a2c_lane_skew_cycles=%d", lane_skew_cycles));
            void'($value$plusargs("a2c_lone_lane_cycles=%d", lone_lane_cycles));
            void'($value$plusargs("a2c_joint_stall_cycles=%d", joint_stall_cycles));
            void'($value$plusargs("a2c_model_throttle_cycles=%d", model_throttle_cycles));
            void'($value$plusargs("a2c_no_stimulus_expected=%d", no_stimulus_expected));
            void'($value$plusargs("a2c_expect_from_model=%d", expect_from_model));
            void'($value$plusargs("a2c_run_timeout_cycles=%d", run_timeout_cycles));
            void'($value$plusargs("a2c_run_timeout_floor_cycles=%d", run_timeout_floor_cycles));
            void'($value$plusargs("a2c_run_timeout_factor=%d", run_timeout_factor));
            void'($value$plusargs("a2c_rt_gap_cycles=%d", rt_gap_cycles));
            void'($value$plusargs("a2c_rt_latency_cycles=%d", rt_latency_cycles));
            void'($value$plusargs("a2c_rt_lag_cycles=%d", rt_lag_cycles));
            void'($value$plusargs("a2c_rt_refusal_cycles=%d", rt_refusal_cycles));
            void'($value$plusargs("a2c_rt_on_model=%d", rt_on_model));
            uvm_config_db#(int unsigned)::set(this, "env*", "a2c_clock_stop_cycles", clock_stop_cycles);
            uvm_config_db#(int unsigned)::set(this, "env*", "a2c_drain_quiet_cycles", drain_quiet_cycles);
            uvm_config_db#(int unsigned)::set(this, "env*", "a2c_drain_deadline_cycles", drain_deadline_cycles);
            if (drain_catchup_cycles >= 0) begin
                uvm_config_db#(int unsigned)::set(this, "env*", "a2c_drain_catchup_cycles", drain_catchup_cycles);
            end
            uvm_config_db#(bit)::set(this, "env*", "a2c_drain_cut_expected", drain_cut_expected);
            if (!uvm_config_db#(bit)::get(this, "env", "a2c_dual_dut", dual)) dual = 0;
            expect_from_model &= dual;
            uvm_config_db#(bit)::set(this, "env*", "a2c_expect_from_model", expect_from_model);
            if (no_stimulus_expected) uvm_config_db#(bit)::set(this, "env*", "a2c_allow_no_pairs", 1'b1);
            if (lane_skew_cycles >= 0) begin
                uvm_config_db#(int unsigned)::set(this, "env*", "a2c_lane_skew_cycles", lane_skew_cycles);
            end
            if (lone_lane_cycles >= 0) begin
                uvm_config_db#(int unsigned)::set(this, "env*", "a2c_lone_lane_cycles", lone_lane_cycles);
            end
            if (joint_stall_cycles >= 0) begin
                uvm_config_db#(int unsigned)::set(this, "env*", "a2c_joint_stall_cycles", joint_stall_cycles);
            end
            if (model_throttle_cycles >= 0) begin
                uvm_config_db#(int unsigned)::set(this, "env*", "a2c_model_throttle_cycles", model_throttle_cycles);
            end
            if (run_timeout_cycles >= 0) begin
                uvm_config_db#(int unsigned)::set(this, "run_timeout", "a2c_run_timeout_cycles", run_timeout_cycles);
            end
            if (run_timeout_floor_cycles >= 0) begin
                uvm_config_db#(int unsigned)::set(this, "run_timeout", "a2c_run_timeout_floor_cycles", run_timeout_floor_cycles);
            end
            if (run_timeout_factor >= 0) begin
                uvm_config_db#(int unsigned)::set(this, "run_timeout", "a2c_run_timeout_factor", run_timeout_factor);
            end
            if (rt_gap_cycles >= 0) begin
                uvm_config_db#(int unsigned)::set(this, "env*", "a2c_rt_gap_cycles", rt_gap_cycles);
            end
            if (rt_latency_cycles >= 0) begin
                uvm_config_db#(int unsigned)::set(this, "env*", "a2c_rt_latency_cycles", rt_latency_cycles);
            end
            if (rt_lag_cycles >= 0) begin
                uvm_config_db#(int unsigned)::set(this, "env*", "a2c_rt_lag_cycles", rt_lag_cycles);
            end
            if (rt_refusal_cycles >= 0) begin
                uvm_config_db#(int unsigned)::set(this, "env*", "a2c_rt_refusal_cycles", rt_refusal_cycles);
            end
            if (rt_on_model >= 0) begin
                uvm_config_db#(bit)::set(this, "env*", "a2c_rt_on_model", rt_on_model != 0);
            end
            env = axiReadRelay_tb_env::type_id::create("env", this);
            run_timeout = a2c_run_timeout::type_id::create("run_timeout", this);
        endfunction

        virtual function void connect_phase(uvm_phase phase);
            super.connect_phase(phase);
            run_timeout.clk_vif = env.clk_vif;
            run_timeout.clock   = "clk";
            run_timeout.work    = this;
        endfunction

        virtual function void start_of_simulation_phase(uvm_phase phase);
            super.start_of_simulation_phase(phase);
            a2c_rerun::start();
        endfunction

        virtual task run_phase(uvm_phase phase);
            phase.raise_objection(this);
            env.clk_vif.wait_reset_release();
            run_body();
            wait_for_outputs();
            phase.drop_objection(this);
        endtask

        virtual task run_body();
        endtask

        // Each output waits on its own clock. A test may call this between
        // frames too. In paired mode its return is a stable point for the
        // model comparators.
        task wait_for_outputs();
            fork
                env.outA_counter.wait_for_count(env.clk_vif, output_deadline_cycles, quiet_cycles);
                env.outB_counter.wait_for_count(env.clk_vif, output_deadline_cycles, quiet_cycles);
            join
            if (env.dual_dut) begin
                env.model_stable_point();
            end
        endtask

        // Pulses every reset of the block and returns once each clock samples
        // its reset released. The RTL and the agents abandon what is in
        // flight, and the counters and comparators start again from the
        // release. The model has no mid-run reset, so a run that holds it
        // gets an A2C_RESET error instead.
        task reset_dut();
            bit model;
            void'(uvm_config_db#(bit)::get(this, "env", "a2c_model_dut", model));
            if (model || env.dual_dut) begin
                `uvm_error("A2C_RESET", "reset_dut(): the run holds the SystemC model, which cannot be reset mid-run; reset only with --uvmDut rtl")
                return;
            end
            fork
                env.clk_vif.request_reset();
            join
        endtask

        // Warns about a run that sent nothing on any input and declared no
        // transaction on any output, as the scaffolded smoke test does until
        // its run_body() sends stimulus. A paired-mode comparator or a check
        // of the test's own may still have run, so the warning claims no more.
        virtual function void check_phase(uvm_phase phase);
            super.check_phase(phase);
            if (no_stimulus_expected || data_stimulus_sent() != 0) return;
            if (env.outA_counter.declared() != 0) return;
            if (env.outB_counter.declared() != 0) return;
            `uvm_warning("A2C_NO_STIMULUS", $sformatf("%s sent no transaction on any input and declared no transaction on any output. Send stimulus in run_body(), through the input agents' sequencers or a status input's cfg.value, and declare each output's transactions with expect_count() on its counter, or set no_stimulus_expected (+a2c_no_stimulus_expected=1) in a test meant to send nothing",
                                                      get_type_name()))
        endfunction

        // The items the input ports' agents have sent, through their
        // sequencers or, for a status input, their drivers.
        virtual function int unsigned stimulus_sent();
            int unsigned n = 0;
            n += a2c_items_sent#(inA_item_t)::of(env.inA_agent);
            n += a2c_items_sent#(inB_item_t)::of(env.inB_agent);
            return n;
        endfunction

        // The items the input ports' agents have sent, as stimulus_sent()
        // counts them before a test adds its own.
        virtual function int unsigned data_stimulus_sent();
            int unsigned n = 0;
            n += a2c_items_sent#(inA_item_t)::of(env.inA_agent);
            n += a2c_items_sent#(inB_item_t)::of(env.inB_agent);
            return n;
        endfunction

        // The transactions the output counters expect.
        virtual function int unsigned outputs_declared();
            int unsigned n = 0;
            n += env.outA_counter.declared();
            n += env.outB_counter.declared();
            return n;
        endfunction
    endclass : axiReadRelay_base_test

// GENERATED_CODE_END

    // AXR_SMOKE_BURSTS bursts on every lane, every one within AXR_NEAR bytes
    // of a 4 KB boundary, back to back, one outstanding, with every slave
    // always ready and answering at once.
    class axiReadRelay_smoke_test extends axiReadRelay_base_test;
        `uvm_component_utils(axiReadRelay_smoke_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual task run_body();
            env.send_all(AXR_SMOKE_BURSTS, 100);
        endtask
    endclass : axiReadRelay_smoke_test

    // The smoke test with lane B's scoreboards expecting burst 5's address
    // changed (+axr_corrupt_at=<k> moves it, and 0 removes the fault). It
    // expects exactly one injected-fault AXR_SB error per scoreboard of lane
    // B: one, or two in paired mode, where the model lane has its own
    // scoreboard.
    class axiReadRelay_sb_fault_test extends axiReadRelay_smoke_test;
        a2c_expected_error sb_fault;

        `uvm_component_utils(axiReadRelay_sb_fault_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void build_phase(uvm_phase phase);
            uvm_config_db#(int unsigned)::set(this, "env", "axr_corrupt_at", 5);
            super.build_phase(phase);
            sb_fault      = a2c_expected_error::type_id::create("sb_fault", this);
            sb_fault.id   = "AXR_SB";
            sb_fault.text = "(injected fault)";
        endfunction

        virtual function void connect_phase(uvm_phase phase);
            super.connect_phase(phase);
            sb_fault.count = env.dual_dut ? 2 : 1;
        endfunction
    endclass : axiReadRelay_sb_fault_test

    // Draws one lane's timing for axiReadRelay_random_test, with the
    // configs' soft defaults (c_default) off, or every knob keeps its
    // default. The master keeps 4 to 8 bursts outstanding and holds RREADY
    // high on 30 to 75 percent of clocks. The slave holds ARREADY high on 10
    // to 40 percent of clocks and delays each burst's first beat 0 to
    // resp_delay_max clocks, resp_delay_max 2 to 8. +axr_always_ready, a
    // negative control, keeps ARREADY high on every clock.
    class axiReadRelay_knobs #(type CFG_T = uvm_object);
        static function void draw(CFG_T master, CFG_T slave);
            bit always_ready = $test$plusargs("axr_always_ready");
            master.c_default.constraint_mode(0);
            if (!master.randomize() with { max_outstanding inside {[4:8]}; rready_pct inside {[30:75]}; }) begin
                `uvm_fatal("AXR_RAND", $sformatf("%s: randomize() failed", master.port_name))
            end
            slave.c_default.constraint_mode(0);
            if (!slave.randomize() with { always_ready -> arready_pct == 100; !always_ready -> arready_pct inside {[10:40]};
                                          resp_delay_min == 0; resp_delay_max inside {[2:8]}; reorder == 0; }) begin
                `uvm_fatal("AXR_RAND", $sformatf("%s: randomize() failed", slave.port_name))
            end
            `uvm_info("AXR_TEST", $sformatf("%s: max_outstanding %0d, rready_pct %0d; %s: arready_pct %0d, resp_delay 0 to %0d",
                                            master.port_name, master.max_outstanding, master.rready_pct, slave.port_name,
                                            slave.arready_pct, slave.resp_delay_max), UVM_LOW)
        endfunction
    endclass : axiReadRelay_knobs

    // Seeded timing on every lane (G3 to G5 at the clock level), drawn by
    // axiReadRelay_knobs, and AXR_RANDOM_BURSTS bursts per lane, a quarter of
    // them near a 4 KB boundary. Each lane's master idles 0 to max_gap clocks
    // before an AR, max_gap 0 to 2. A lane on which the relay never refused
    // an offered AR fails the test, since no stall reached its input.
    class axiReadRelay_random_test extends axiReadRelay_base_test;
        `uvm_component_utils(axiReadRelay_random_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void connect_phase(uvm_phase phase);
            super.connect_phase(phase);
            axiReadRelay_knobs#(inA_config_t)::draw(env.inA_agent.cfg, env.outA_agent.cfg);
            axiReadRelay_knobs#(inB_config_t)::draw(env.inB_agent.cfg, env.outB_agent.cfg);
            foreach (env.max_gap[i]) begin
                int unsigned g;
                if (!std::randomize(g) with { g inside {[0:2]}; }) `uvm_fatal("AXR_RAND", "gap: randomize() failed")
                env.max_gap[i] = g;
            end
        endfunction

        virtual task run_body();
            env.send_all(AXR_RANDOM_BURSTS, 25);
        endtask

        virtual function void check_phase(uvm_phase phase);
            super.check_phase(phase);
            check_refused("A", env.laneA.refused[A2C_DUT_LANE]);
            check_refused("B", env.laneB.refused[A2C_DUT_LANE]);
        endfunction

        protected function void check_refused(string lane, longint unsigned refused);
            if (refused == 0) begin
                `uvm_error("AXR_RANDOM", $sformatf("lane %s: the relay refused no AR clock; a stall must reach its input", lane))
            end else begin
                `uvm_info("AXR_RANDOM", $sformatf("lane %s: the relay refused %0d AR clocks", lane, refused), UVM_LOW)
            end
        endfunction
    endclass : axiReadRelay_random_test

// GENERATED_CODE_BEGIN --template=uvmTest --section=footer

    // The smoke test with more transactions expected on the first output than
    // the DUT delivers (+a2c_fail_missing_count, default 1). It passes only if
    // the counter reported exactly one A2C_TXN_COUNT, one per lane in paired
    // mode, each lane ends missing exactly missing_count transactions, and
    // nothing else raised a UVM_ERROR or UVM_FATAL, so a counter that stops
    // reporting or reports the wrong shortfall fails it. The missing
    // transaction never closes its unit, so the real-time rules are off. It
    // clears expect_from_model, whose model lane would absorb the missing
    // count, so the smoke test declares its counts as in a run with one DUT.
    // It also fails when the smoke test sent no stimulus, since the shortfall
    // alone would then pass with a dead data path.
    class axiReadRelay_fail_test extends axiReadRelay_smoke_test;
        a2c_error_demoter demoter;
        int unsigned missing_count = 1;

        `uvm_component_utils(axiReadRelay_fail_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void build_phase(uvm_phase phase);
            super.build_phase(phase);
            void'($value$plusargs("a2c_fail_missing_count=%d", missing_count));
            demoter = a2c_error_demoter::type_id::create("demoter");
            demoter.demote_id = "A2C_TXN_COUNT";
            uvm_report_cb::add(null, demoter);
            // Wins over the rt_* knobs, plusargs and set_limits().
            uvm_config_db#(bit)::set(this, "env*", "a2c_rt_off", 1'b1);
            expect_from_model = 0;
            uvm_config_db#(bit)::set(this, "env*", "a2c_expect_from_model", 1'b0);
        endfunction

        virtual task run_body();
            super.run_body();
            env.outA_counter.expect_count(missing_count);
        endtask

        virtual function void report_phase(uvm_phase phase);
            uvm_report_server srv = uvm_report_server::get_server();
            int unsigned others = srv.get_severity_count(UVM_ERROR) + srv.get_severity_count(UVM_FATAL);
            int unsigned want = 1;
            string       expected = "one A2C_TXN_COUNT error";
            string       shortfall = "";
            super.report_phase(phase);
            if (env.dual_dut) begin
                want     = 2;
                expected = "one A2C_TXN_COUNT error per lane";
            end
            for (int lane = 0; lane < want; lane++) begin
                int unsigned pending = env.outA_counter.lane_pending(a2c_lane_e'(lane));
                if (pending != missing_count) begin
                    shortfall = {shortfall, $sformatf("; the %s lane misses %0d, expected %0d", a2c_lane_name(a2c_lane_e'(lane)),
                                                      pending, missing_count)};
                end
            end
            if (data_stimulus_sent() == 0) begin
                `uvm_error("A2C_FAIL_TEST", "axiReadRelay_smoke_test sent no stimulus, so the missing transactions would also be missing with a dead data path; send stimulus in its run_body()")
            end else if (demoter.demoted != want || others != 0 || shortfall != "") begin
                `uvm_error("A2C_FAIL_TEST", $sformatf("expected exactly %s and no other error; caught %0d A2C_TXN_COUNT, %0d other UVM_ERROR/UVM_FATAL%s",
                                                      expected, demoter.demoted, others, shortfall))
            end else begin
                `uvm_info("A2C_FAIL_TEST", "the transaction counter reported the missing transactions as intended", UVM_LOW)
            end
        endfunction
    endclass : axiReadRelay_fail_test

    // The smoke test with the lag bound of every a2c_rt_checker under env at
    // 1 clock (rt_lag_cycles), below the lag of any DUT that registers its
    // output, which proves each checker's wiring: every output unit it pairs
    // with an input unit misses its deadline once. Each A2C_RT_DEADLINE is
    // demoted and counted. It passes only if env holds a checker that is not
    // off, each such checker paired at least one unit and failed each one
    // once, and the demoted errors are the failures of the checkers that
    // judge, which on the model DUT is none unless rt_on_model is set. A
    // checker under env that is off, by a2c_rt_off or turn_off(), is left
    // out.
    class axiReadRelay_rt_fire_test extends axiReadRelay_smoke_test;
        a2c_error_demoter demoter;

        `uvm_component_utils(axiReadRelay_rt_fire_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
            rt_lag_cycles = 1;
        endfunction

        virtual function void build_phase(uvm_phase phase);
            super.build_phase(phase);
            demoter = a2c_error_demoter::type_id::create("demoter");
            demoter.demote_id = "A2C_RT_DEADLINE";
            uvm_report_cb::add(null, demoter);
        endfunction

        // The checkers under env that are on.
        function void env_checkers(output a2c_rt_checker_base found[$]);
            a2c_rt_checker_base all[$];
            a2c_rt_checker_base::get_checkers(all);
            foreach (all[k]) begin
                uvm_component p = all[k].get_parent();
                while (p != null && p != env) p = p.get_parent();
                if (p != null && !all[k].off) found.push_back(all[k]);
            end
        endfunction

        // Every failure prints, so the demoter counts each one.
        virtual function void start_of_simulation_phase(uvm_phase phase);
            a2c_rt_checker_base rts[$];
            super.start_of_simulation_phase(phase);
            env_checkers(rts);
            foreach (rts[k]) rts[k].max_reported = '1;
        endfunction

        virtual function void report_phase(uvm_phase phase);
            a2c_rt_checker_base rts[$];
            int unsigned want = 0;
            string       wrong = "";
            super.report_phase(phase);
            env_checkers(rts);
            foreach (rts[k]) begin
                if (rts[k].units_checked() == 0 || rts[k].failures_seen() != rts[k].units_checked()) begin
                    wrong = {wrong, $sformatf("; %s paired %0d units and failed %0d", rts[k].get_full_name(),
                                              rts[k].units_checked(), rts[k].failures_seen())};
                end
                if (rts[k].judges()) want += rts[k].units_checked();
            end
            if (rts.size() == 0) begin
                `uvm_error("A2C_RT_FIRE", "axiReadRelay_rt_fire_test found no a2c_rt_checker under env with its rules on; the test proves the wiring of the env's checkers")
            end else if (wrong != "" || demoter.demoted != want) begin
                `uvm_error("A2C_RT_FIRE", $sformatf("expected each checker to fail each unit it paired once, and %0d A2C_RT_DEADLINE errors; caught %0d%s",
                                                    want, demoter.demoted, wrong))
            end else begin
                `uvm_info("A2C_RT_FIRE", $sformatf("%0d checkers each failed every unit they paired, %0d A2C_RT_DEADLINE errors as intended",
                                                   rts.size(), demoter.demoted), UVM_LOW)
            end
        endfunction
    endclass : axiReadRelay_rt_fire_test

    // The smoke test with a mismatch injected at pair +a2c_model_mismatch_at
    // (default 1) of the first counted output's model comparator. It runs
    // only in paired mode. Only the injected A2C_MODEL_CMP is demoted, so any
    // other mismatch stays an error. It passes only if that one report
    // arrived, the comparator compared at least mismatch_at pairs, and
    // nothing else raised a UVM_ERROR or UVM_FATAL.
    class axiReadRelay_model_mismatch_test extends axiReadRelay_smoke_test;
        a2c_error_demoter demoter;
        int unsigned mismatch_at = 1;

        `uvm_component_utils(axiReadRelay_model_mismatch_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void build_phase(uvm_phase phase);
            super.build_phase(phase);
            void'($value$plusargs("a2c_model_mismatch_at=%d", mismatch_at));
            demoter = a2c_error_demoter::type_id::create("demoter");
            demoter.demote_id = "A2C_MODEL_CMP";
            demoter.demote_text = "(injected mismatch)";
            uvm_report_cb::add(null, demoter);
        endfunction

        virtual function void connect_phase(uvm_phase phase);
            super.connect_phase(phase);
            if (!env.dual_dut) begin
                `uvm_fatal("A2C_CFG", "axiReadRelay_model_mismatch_test compares the model DUT against the RTL and runs only on the both DUT")
            end
            env.outA_agent.model_cmp.inject_mismatch(mismatch_at);
        endfunction

        virtual function void report_phase(uvm_phase phase);
            uvm_report_server srv = uvm_report_server::get_server();
            int unsigned others = srv.get_severity_count(UVM_ERROR) + srv.get_severity_count(UVM_FATAL);
            int unsigned pairs = env.outA_agent.model_cmp.get_pairs();
            super.report_phase(phase);
            if (demoter.demoted != 1 || others != 0 || pairs < mismatch_at) begin
                `uvm_error("A2C_MISMATCH_TEST", $sformatf("expected exactly one injected A2C_MODEL_CMP at pair %0d and no other error; caught %0d injected, %0d other UVM_ERROR/UVM_FATAL, %0d pairs compared",
                                                          mismatch_at, demoter.demoted, others, pairs))
            end else begin
                `uvm_info("A2C_MISMATCH_TEST", "the model comparator reported the injected mismatch as intended", UVM_LOW)
            end
        endfunction
    endclass : axiReadRelay_model_mismatch_test

endpackage : axiReadRelay_uvm_test_pkg

`endif // AXIREADRELAY_UVM_TEST_PKG_SV

// GENERATED_CODE_END
