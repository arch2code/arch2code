// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=pushAckRelay
// GENERATED_CODE_BEGIN --template=uvmTest --section=header

`ifndef PUSHACKRELAY_UVM_TEST_PKG_SV
`define PUSHACKRELAY_UVM_TEST_PKG_SV

`ifndef A2C_UVM_PKG
`define A2C_UVM_PKG A2C_UVM_PKG_is_not_defined__define_it_as_the_variant_uvm_package
`endif

package pushAckRelay_uvm_test_pkg;
    import uvm_pkg::*;
    `include "uvm_macros.svh"
    import a2c_uvm_pkg::*;
    import push_ack_uvm_pkg::*;
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
    import `A2C_UVM_PKG::*;

// GENERATED_CODE_END

    // The UVM rows of interfaces/push_ack/push_ack_testplan.md ("UVM rows").
    // The DUT is pushAckRelay: three independent lanes, each a two-entry
    // stage from in<L> to out<L>. Each run passes +bench=push_ack and
    // +no_rate. Without +bench=push_ack the model relay's lane threads return
    // at once and the model DUT moves nothing. +no_rate turns off the bench's
    // exact-clock checks, which expect the bench's own sender and receiver
    // patterns, not the agents' timing. The RTL relay acks its input with a
    // registered ack, one transfer per two clocks.
    import pushAck_package::*;

    // Transfers per real-time unit.
    localparam int unsigned PAR_UNIT_BEATS = 8;
    // Smoke transfers per lane: zeros, ones and a walking one over the
    // 130-bit lane need 132, rounded up to whole units.
    localparam int unsigned PAR_SMOKE_BEATS = 136;
    localparam int unsigned PAR_RANDOM_BEATS = 192;
    // The RTL relay fails a lane that passes +n transfers, BENCH_N_DEFAULT
    // by default, so no test sends more on a lane.
    localparam int unsigned PAR_RT_BEATS = BENCH_N_DEFAULT;
    // A request that waits this many clocks for its ack met a stall that
    // reached the relay's input: the RTL relay acks a free request in 1 clock.
    localparam int unsigned PAR_STALL_WAIT = 4;

    `uvm_analysis_imp_decl(_par_in)
    `uvm_analysis_imp_decl(_par_out)

    // One lane's check: each transfer out must be the oldest transfer in that
    // has not come out, and no transfer may stay in at the end. The
    // prediction comes from the input monitor, never from the model.
    // corrupt_at, above 0, inverts the expectation of that transfer (counted
    // from 1): the fault of pushAckRelay_sb_fault_test.
    class pushAckRelay_lane_sb #(type D = logic) extends uvm_component;
        typedef push_ack_item#(D)        item_t;
        typedef pushAckRelay_lane_sb#(D) this_t;

        uvm_analysis_imp_par_in #(item_t, this_t)  in_export;
        uvm_analysis_imp_par_out #(item_t, this_t) out_export;
        string        lane_name;
        int unsigned  corrupt_at;
        int unsigned  checked;
        protected D   ins[$];
        protected D   outs[$];

        `uvm_component_param_utils(pushAckRelay_lane_sb#(D))

        function new(string name, uvm_component parent);
            super.new(name, parent);
            in_export  = new("in_export", this);
            out_export = new("out_export", this);
        endfunction

        function void attach(push_ack_monitor#(D) in_mon, push_ack_monitor#(D) out_mon);
            in_mon.ap.connect(in_export);
            out_mon.ap.connect(out_export);
        endfunction

        function void write_par_in(item_t it);
            ins.push_back(it.data);
            match();
        endfunction

        function void write_par_out(item_t it);
            outs.push_back(it.data);
            match();
        endfunction

        // The model relay forwards a transfer before it acks it, so its
        // output can complete in the clock its input does, and a monitor may
        // write either side first. The RTL relay forwards a clock later. The
        // two queues pair in order whichever fills first.
        protected function void match();
            while (ins.size() != 0 && outs.size() != 0) begin
                D    exp = ins.pop_front();
                D    got = outs.pop_front();
                bit  fault = checked + 1 == corrupt_at;
                bit [$bits(D)-1:0] v;
                if (fault) begin
                    v   = exp;
                    exp = D'(~v);
                end
                if (got !== exp) begin
                    `uvm_error("PAR_SB", $sformatf("%s: transfer %0d is %p, expected %p%s", lane_name, checked, got, exp,
                                                   a2c_select_str(fault, " (injected fault)", "")))
                end
                checked++;
            end
        endfunction

        virtual function void check_phase(uvm_phase phase);
            super.check_phase(phase);
            if (ins.size() != 0 || outs.size() != 0) begin
                `uvm_error("PAR_SB", $sformatf("%s: %0d transfers in and %0d out are unpaired", lane_name, ins.size(), outs.size()))
            end
            `uvm_info("PAR_SB", $sformatf("%s: %0d transfers checked", lane_name, checked), UVM_LOW)
        endfunction
    endclass : pushAckRelay_lane_sb

    // n transfers on one lane. Before each the driver idles gap clocks,
    // drawn from 0 to max_gap, or with long_pct percent odds from long_min to
    // long_max. With directed set, transfer k carries all zeros (k 0), all
    // ones (k 1), a one walking up from bit 0 (k 2 to width + 1), then the
    // random draw: the payloads of the bench's G1 row.
    class pushAckRelay_lane_seq #(type D = logic) extends uvm_sequence #(push_ack_item#(D));
        int unsigned n = PAR_UNIT_BEATS;
        int unsigned max_gap;
        int unsigned long_pct;
        int unsigned long_min = 8;
        int unsigned long_max = 24;
        bit          directed;

        `uvm_object_param_utils(pushAckRelay_lane_seq#(D))

        function new(string name = "pushAckRelay_lane_seq");
            super.new(name);
        endfunction

        virtual task body();
            for (int unsigned k = 0; k < n; k++) begin
                push_ack_item#(D) it;
                bit long_now;
                bit [$bits(D)-1:0] v;
                it = push_ack_item#(D)::type_id::create("it");
                if (!std::randomize(long_now) with { long_now dist { 1'b1 := long_pct, 1'b0 := 100 - long_pct }; }) begin
                    `uvm_error("PAR_SEQ", "long_now: randomize failed")
                end
                start_item(it);
                if (!it.randomize() with { if (local::long_now) gap inside {[local::long_min:local::long_max]};
                                           else gap <= local::max_gap; }) begin
                    `uvm_error("PAR_SEQ", "randomize failed")
                end
                if (directed && k < $bits(D) + 2) begin
                    v = '0;
                    if (k == 1) v = '1;
                    else if (k >= 2) v[k - 2] = 1'b1;
                    it.data = D'(v);
                end
                finish_item(it);
            end
        endtask
    endclass : pushAckRelay_lane_seq

    // One lane of the relay: its scoreboard, a second scoreboard on the model
    // lane in paired mode, and an a2c_rt_checker from in to out with units of
    // PAR_UNIT_BEATS transfers. The rt_* knobs of the test set the checker's
    // rules; left at -1 they are off and the checker only measures. It also
    // keeps the longest run of clocks a request on in<L> waited for its ack,
    // per lane of the pins.
    class pushAckRelay_lane #(type D = logic) extends uvm_component;
        typedef push_ack_item#(D)                item_t;
        typedef push_ack_agent#(D)               agent_t;
        typedef virtual a2c_push_ack_if#(.data_t(D)) vif_t;
        typedef a2c_rt_checker#(item_t, item_t)  rt_t;

        string                    lane_name;
        agent_t                   in_agent;
        agent_t                   out_agent;
        a2c_txn_counter#(item_t)  counter;
        bit                       dual;
        int unsigned              corrupt_at;
        pushAckRelay_lane_sb#(D)  sb;
        pushAckRelay_lane_sb#(D)  model_sb;
        rt_t                      rt;
        int unsigned              longest_wait[2];

        `uvm_component_param_utils(pushAckRelay_lane#(D))

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        function void setup(string lane_name, agent_t in_agent, agent_t out_agent, a2c_txn_counter#(item_t) counter,
                            bit dual);
            this.lane_name = lane_name;
            this.in_agent  = in_agent;
            this.out_agent = out_agent;
            this.counter   = counter;
            this.dual      = dual;
        endfunction

        virtual function void build_phase(uvm_phase phase);
            a2c_beat_count_rule#(item_t) in_rule;
            a2c_beat_count_rule#(item_t) out_rule;
            super.build_phase(phase);
            sb = pushAckRelay_lane_sb#(D)::type_id::create("sb", this);
            sb.lane_name  = lane_name;
            sb.corrupt_at = corrupt_at;
            if (dual) begin
                model_sb = pushAckRelay_lane_sb#(D)::type_id::create("model_sb", this);
                model_sb.lane_name  = {lane_name, " model lane"};
                model_sb.corrupt_at = corrupt_at;
            end
            rt = rt_t::type_id::create("rt", this);
            in_rule  = a2c_beat_count_rule#(item_t)::type_id::create("in_rule");
            out_rule = a2c_beat_count_rule#(item_t)::type_id::create("out_rule");
            in_rule.beats_per_unit  = PAR_UNIT_BEATS;
            out_rule.beats_per_unit = PAR_UNIT_BEATS;
            rt.in_rule  = in_rule;
            rt.out_rule = out_rule;
        endfunction

        virtual function void connect_phase(uvm_phase phase);
            super.connect_phase(phase);
            sb.attach(in_agent.mon, out_agent.mon);
            if (dual) model_sb.attach(in_agent.model_mon, out_agent.model_mon);
            rt.connect_in(in_agent.mon);
            rt.connect_out(out_agent.mon, counter, out_agent.model_cmp);
        endfunction

        virtual task run_phase(uvm_phase phase);
            fork
                watch(A2C_DUT_LANE, in_agent.cfg.vif);
                if (dual) watch(A2C_MODEL_LANE, in_agent.cfg.model_vif);
            join_none
        endtask

        protected task automatic watch(a2c_lane_e l, vif_t vif);
            int unsigned waited = 0;
            in_agent.cfg.clk_vif.wait_reset_release();
            forever begin
                in_agent.cfg.clk_vif.sample_edge();
                if (in_agent.cfg.clk_vif.in_reset()) continue;
                waited = (vif.push === 1'b1 && vif.ack !== 1'b1) ? waited + 1 : 0;
                if (waited > longest_wait[l]) longest_wait[l] = waited;
            end
        endtask

        // Declares n transfers on the output counter and sends them.
        task send(int unsigned n, bit directed, int unsigned max_gap, int unsigned long_pct);
            pushAckRelay_lane_seq#(D) seq = pushAckRelay_lane_seq#(D)::type_id::create({"seq", lane_name});
            seq.n        = n;
            seq.directed = directed;
            seq.max_gap  = max_gap;
            seq.long_pct = long_pct;
            counter.expect_count(n);
            seq.start(in_agent.sqr);
        endtask
    endclass : pushAckRelay_lane

    // +par_corrupt_at=<k> (or the par_corrupt_at config key) puts the
    // scoreboard fault on lane B's transfer k. max_gap and long_pct set each
    // lane's input gaps for send_all(), in lane order A, B, C.
    class pushAckRelay_tb_env extends pushAckRelay_env;
        pushAckRelay_lane#(pay1St)   laneA;
        pushAckRelay_lane#(pay37St)  laneB;
        pushAckRelay_lane#(pay130St) laneC;
        int unsigned corrupt_at;
        int unsigned max_gap[PA_LANES];
        int unsigned long_pct[PA_LANES];

        `uvm_component_utils(pushAckRelay_tb_env)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void build_phase(uvm_phase phase);
            super.build_phase(phase);
            if (!uvm_config_db#(int unsigned)::get(this, "", "par_corrupt_at", corrupt_at)) corrupt_at = 0;
            void'($value$plusargs("par_corrupt_at=%d", corrupt_at));
            laneA = pushAckRelay_lane#(pay1St)::type_id::create("laneA", this);
            laneB = pushAckRelay_lane#(pay37St)::type_id::create("laneB", this);
            laneC = pushAckRelay_lane#(pay130St)::type_id::create("laneC", this);
            laneA.setup("A", inA_agent, outA_agent, outA_counter, dual_dut);
            laneB.setup("B", inB_agent, outB_agent, outB_counter, dual_dut);
            laneC.setup("C", inC_agent, outC_agent, outC_counter, dual_dut);
            laneB.corrupt_at = corrupt_at;
        endfunction

        // n transfers on every lane, each lane in parallel with its own gaps.
        task send_all(int unsigned n, bit directed = 0);
            if (n > BENCH_N_DEFAULT) begin
                `uvm_fatal("PAR_CFG", $sformatf("%0d transfers per lane is more than the RTL relay's +n default, %0d", n, BENCH_N_DEFAULT))
            end
            `uvm_info("PAR_TEST", $sformatf("%0d transfers per lane, directed %0d, max_gap %p, long_pct %p", n, directed,
                                            max_gap, long_pct), UVM_LOW)
            fork
                laneA.send(n, directed, max_gap[PA_LANE_A], long_pct[PA_LANE_A]);
                laneB.send(n, directed, max_gap[PA_LANE_B], long_pct[PA_LANE_B]);
                laneC.send(n, directed, max_gap[PA_LANE_C], long_pct[PA_LANE_C]);
            join
        endtask

        // The checkers of the three lanes, in lane order.
        function void lane_checkers(output a2c_rt_checker_base rts[$]);
            rts.push_back(laneA.rt);
            rts.push_back(laneB.rt);
            rts.push_back(laneC.rt);
        endfunction
    endclass : pushAckRelay_tb_env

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
    class pushAckRelay_base_test extends uvm_test implements a2c_run_work;
        pushAckRelay_tb_env env;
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

        `uvm_component_utils(pushAckRelay_base_test)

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
            env = pushAckRelay_tb_env::type_id::create("env", this);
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
                env.outC_counter.wait_for_count(env.clk_vif, output_deadline_cycles, quiet_cycles);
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
            if (env.outC_counter.declared() != 0) return;
            `uvm_warning("A2C_NO_STIMULUS", $sformatf("%s sent no transaction on any input and declared no transaction on any output. Send stimulus in run_body(), through the input agents' sequencers or a status input's cfg.value, and declare each output's transactions with expect_count() on its counter, or set no_stimulus_expected (+a2c_no_stimulus_expected=1) in a test meant to send nothing",
                                                      get_type_name()))
        endfunction

        // The items the input ports' agents have sent, through their
        // sequencers or, for a status input, their drivers.
        virtual function int unsigned stimulus_sent();
            int unsigned n = 0;
            n += a2c_items_sent#(inA_item_t)::of(env.inA_agent);
            n += a2c_items_sent#(inB_item_t)::of(env.inB_agent);
            n += a2c_items_sent#(inC_item_t)::of(env.inC_agent);
            return n;
        endfunction

        // The items the input ports' agents have sent, as stimulus_sent()
        // counts them before a test adds its own.
        virtual function int unsigned data_stimulus_sent();
            int unsigned n = 0;
            n += a2c_items_sent#(inA_item_t)::of(env.inA_agent);
            n += a2c_items_sent#(inB_item_t)::of(env.inB_agent);
            n += a2c_items_sent#(inC_item_t)::of(env.inC_agent);
            return n;
        endfunction

        // The transactions the output counters expect.
        virtual function int unsigned outputs_declared();
            int unsigned n = 0;
            n += env.outA_counter.declared();
            n += env.outB_counter.declared();
            n += env.outC_counter.declared();
            return n;
        endfunction
    endclass : pushAckRelay_base_test

// GENERATED_CODE_END

    // PAR_SMOKE_BEATS directed transfers on every lane, back to back, with
    // every sink acking with the agent's default timing.
    class pushAckRelay_smoke_test extends pushAckRelay_base_test;
        `uvm_component_utils(pushAckRelay_smoke_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual task run_body();
            env.send_all(PAR_SMOKE_BEATS, 1);
        endtask
    endclass : pushAckRelay_smoke_test

    // The smoke test with lane B's scoreboards expecting transfer 5 inverted
    // (+par_corrupt_at=<k> moves it, and 0 removes the fault). It expects
    // exactly one injected-fault PAR_SB error per scoreboard of lane B: one,
    // or two in paired mode, where the model lane has its own scoreboard.
    class pushAckRelay_sb_fault_test extends pushAckRelay_smoke_test;
        a2c_expected_error sb_fault;

        `uvm_component_utils(pushAckRelay_sb_fault_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void build_phase(uvm_phase phase);
            uvm_config_db#(int unsigned)::set(this, "env", "par_corrupt_at", 5);
            super.build_phase(phase);
            sb_fault      = a2c_expected_error::type_id::create("sb_fault", this);
            sb_fault.id   = "PAR_SB";
            sb_fault.text = "(injected fault)";
        endfunction

        virtual function void connect_phase(uvm_phase phase);
            super.connect_phase(phase);
            sb_fault.count = env.dual_dut ? 2 : 1;
        endfunction
    endclass : pushAckRelay_sb_fault_test

    // Draws one sink's ack delay for pushAckRelay_random_test: the driver
    // waits ack_delay_min to ack_delay_max extra clocks per transfer, min 0
    // to 2 and max 6 to 16. A delay of 6 or more fills the two-entry relay
    // while its input requests every 3 clocks or faster. The config's soft
    // defaults (c_default) are off for the draw, or both stay 0.
    class pushAckRelay_sink_knobs #(type D = logic);
        static function void draw(push_ack_config#(D) cfg);
            cfg.c_default.constraint_mode(0);
            if (!cfg.randomize() with { ack_delay_min inside {[0:2]}; ack_delay_max inside {[6:16]}; }) begin
                `uvm_fatal("PAR_RAND", $sformatf("%s: randomize() failed", cfg.port_name))
            end
            `uvm_info("PAR_TEST", $sformatf("%s: ack_delay %0d to %0d", cfg.port_name, cfg.ack_delay_min, cfg.ack_delay_max), UVM_LOW)
        endfunction
    endclass : pushAckRelay_sink_knobs

    // Seeded timing on every lane (G3 to G5 at the clock level). Each lane's
    // input idles 0 to max_gap clocks before a request, max_gap 0 to 2, and
    // 8 to 24 clocks before long_pct percent of requests, long_pct 0 to 5.
    // The sinks of lanes A and B draw their ack delays with
    // pushAckRelay_sink_knobs; lane C's steps through a fixed
    // a2c_pattern_ready_policy pattern that holds every fourth ack 12 clocks.
    // A lane on which no request waited PAR_STALL_WAIT clocks for its ack
    // fails the test, since no stall reached the relay's input.
    class pushAckRelay_random_test extends pushAckRelay_base_test;
        `uvm_component_utils(pushAckRelay_random_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void build_phase(uvm_phase phase);
            a2c_ready_policy::type_id::set_inst_override(a2c_pattern_ready_policy::get_type(), "env.outC_agent.drv.policy", this);
            super.build_phase(phase);
        endfunction

        virtual function void connect_phase(uvm_phase phase);
            a2c_pattern_ready_policy p;
            super.connect_phase(phase);
            if (!$cast(p, env.outC_agent.drv.policy)) `uvm_fatal("PAR_CFG", "outC's ready policy is not the pattern")
            p.delay_pattern = '{0, 0, 0, 12};
            pushAckRelay_sink_knobs#(pay1St)::draw(env.outA_agent.cfg);
            pushAckRelay_sink_knobs#(pay37St)::draw(env.outB_agent.cfg);
            foreach (env.max_gap[i]) begin
                int unsigned g, l;
                if (!std::randomize(g, l) with { g inside {[0:2]}; l inside {[0:5]}; }) begin
                    `uvm_fatal("PAR_RAND", "gap knobs: randomize() failed")
                end
                env.max_gap[i]  = g;
                env.long_pct[i] = l;
            end
        endfunction

        virtual task run_body();
            env.send_all(PAR_RANDOM_BEATS);
        endtask

        virtual function void check_phase(uvm_phase phase);
            super.check_phase(phase);
            check_stalled("A", env.laneA.longest_wait[A2C_DUT_LANE]);
            check_stalled("B", env.laneB.longest_wait[A2C_DUT_LANE]);
            check_stalled("C", env.laneC.longest_wait[A2C_DUT_LANE]);
        endfunction

        protected function void check_stalled(string lane, int unsigned longest);
            if (longest < PAR_STALL_WAIT) begin
                `uvm_error("PAR_RANDOM", $sformatf("lane %s: the longest wait for an input ack was %0d clocks; a stall must hold a request %0d",
                                                   lane, longest, PAR_STALL_WAIT))
            end else begin
                `uvm_info("PAR_RANDOM", $sformatf("lane %s: the longest wait for an input ack was %0d clocks", lane, longest), UVM_LOW)
            end
        endfunction
    endclass : pushAckRelay_random_test

    // Full rate: PAR_RT_BEATS requests per lane back to back, every sink
    // acking in the request's own clock, and each lane's a2c_rt_checker
    // judging units of PAR_UNIT_BEATS transfers. A rule fails once its count
    // reaches its bound. The RTL relay registers its ack, so it refuses each
    // offered request for one clock and moves one transfer per 2 clocks: a
    // unit's input is refused PAR_UNIT_BEATS clocks (refusal bound
    // PAR_UNIT_BEATS + 1), and its output idles one clock between transfers
    // (gap bound 2). The lag bound is the relay's latency of 1 plus 1
    // (SIMULATOR_INTEGRATION.md section 9.6, "The class of DUT"). The RTL
    // measured lag 1, gap 1 and refusal 8 on every lane, and the model 0.
    class pushAckRelay_rt_test extends pushAckRelay_base_test;
        `uvm_component_utils(pushAckRelay_rt_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
            rt_gap_cycles     = 2;
            rt_refusal_cycles = PAR_UNIT_BEATS + 1;
            rt_latency_cycles = 1;
            rt_lag_cycles     = 2;
        endfunction

        virtual function void build_phase(uvm_phase phase);
            a2c_ready_policy::type_id::set_type_override(a2c_always_ready_policy::get_type());
            super.build_phase(phase);
        endfunction

        virtual task run_body();
            env.send_all(PAR_RT_BEATS);
        endtask

        virtual function void report_phase(uvm_phase phase);
            a2c_rt_checker_base rts[$];
            super.report_phase(phase);
            env.lane_checkers(rts);
            foreach (rts[k]) begin
                string what = $sformatf("%s: %0d units checked, worst lag %0d, worst gap %0d, worst refusal %0d",
                                        rts[k].get_full_name(), rts[k].units_checked(), rts[k].worst_lag(),
                                        rts[k].worst_gap(), rts[k].worst_refusal());
                if (rts[k].units_checked() != PAR_RT_BEATS / PAR_UNIT_BEATS || !rts[k].judges()) begin
                    `uvm_error("PAR_RT", $sformatf("%s; expected %0d units judged, and judging %0d", what,
                                                   PAR_RT_BEATS / PAR_UNIT_BEATS, rts[k].judges()))
                end else begin
                    `uvm_info("PAR_RT", what, UVM_LOW)
                end
            end
        endfunction
    endclass : pushAckRelay_rt_test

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
    class pushAckRelay_fail_test extends pushAckRelay_smoke_test;
        a2c_error_demoter demoter;
        int unsigned missing_count = 1;

        `uvm_component_utils(pushAckRelay_fail_test)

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
                `uvm_error("A2C_FAIL_TEST", "pushAckRelay_smoke_test sent no stimulus, so the missing transactions would also be missing with a dead data path; send stimulus in its run_body()")
            end else if (demoter.demoted != want || others != 0 || shortfall != "") begin
                `uvm_error("A2C_FAIL_TEST", $sformatf("expected exactly %s and no other error; caught %0d A2C_TXN_COUNT, %0d other UVM_ERROR/UVM_FATAL%s",
                                                      expected, demoter.demoted, others, shortfall))
            end else begin
                `uvm_info("A2C_FAIL_TEST", "the transaction counter reported the missing transactions as intended", UVM_LOW)
            end
        endfunction
    endclass : pushAckRelay_fail_test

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
    class pushAckRelay_rt_fire_test extends pushAckRelay_smoke_test;
        a2c_error_demoter demoter;

        `uvm_component_utils(pushAckRelay_rt_fire_test)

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
                `uvm_error("A2C_RT_FIRE", "pushAckRelay_rt_fire_test found no a2c_rt_checker under env with its rules on; the test proves the wiring of the env's checkers")
            end else if (wrong != "" || demoter.demoted != want) begin
                `uvm_error("A2C_RT_FIRE", $sformatf("expected each checker to fail each unit it paired once, and %0d A2C_RT_DEADLINE errors; caught %0d%s",
                                                    want, demoter.demoted, wrong))
            end else begin
                `uvm_info("A2C_RT_FIRE", $sformatf("%0d checkers each failed every unit they paired, %0d A2C_RT_DEADLINE errors as intended",
                                                   rts.size(), demoter.demoted), UVM_LOW)
            end
        endfunction
    endclass : pushAckRelay_rt_fire_test

    // The smoke test with a mismatch injected at pair +a2c_model_mismatch_at
    // (default 1) of the first counted output's model comparator. It runs
    // only in paired mode. Only the injected A2C_MODEL_CMP is demoted, so any
    // other mismatch stays an error. It passes only if that one report
    // arrived, the comparator compared at least mismatch_at pairs, and
    // nothing else raised a UVM_ERROR or UVM_FATAL.
    class pushAckRelay_model_mismatch_test extends pushAckRelay_smoke_test;
        a2c_error_demoter demoter;
        int unsigned mismatch_at = 1;

        `uvm_component_utils(pushAckRelay_model_mismatch_test)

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
                `uvm_fatal("A2C_CFG", "pushAckRelay_model_mismatch_test compares the model DUT against the RTL and runs only on the both DUT")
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
    endclass : pushAckRelay_model_mismatch_test

endpackage : pushAckRelay_uvm_test_pkg

`endif // PUSHACKRELAY_UVM_TEST_PKG_SV

// GENERATED_CODE_END
