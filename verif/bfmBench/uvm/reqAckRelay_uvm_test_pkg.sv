// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=reqAckRelay
// GENERATED_CODE_BEGIN --template=uvmTest --section=header

`ifndef REQACKRELAY_UVM_TEST_PKG_SV
`define REQACKRELAY_UVM_TEST_PKG_SV

`ifndef A2C_UVM_PKG
`define A2C_UVM_PKG A2C_UVM_PKG_is_not_defined__define_it_as_the_variant_uvm_package
`endif

package reqAckRelay_uvm_test_pkg;
    import uvm_pkg::*;
    `include "uvm_macros.svh"
    import a2c_uvm_pkg::*;
    import req_ack_uvm_pkg::*;
    // Generated Import package statement(s)
    import bfmBenchTypes_package::*;
    import `A2C_UVM_PKG::*;

// GENERATED_CODE_END

    // The UVM rows of interfaces/req_ack/req_ack_testplan.md ("UVM rows").
    // The DUT is reqAckRelay: three independent lanes, each a two-entry stage
    // from in<L> to out<L>. Every completer answers a request with its data
    // inverted: the out<L> agents' responder does, and the RTL relay answers
    // its input that way itself and checks the answers its output gets. The
    // model relay answers its input with the answer its output got. Each run
    // passes +bench=req_ack and +no_rate. Without +bench=req_ack the model
    // relay's lane threads return at once and the model DUT moves nothing.
    // +no_rate turns off the bench's exact-clock checks, which expect the
    // bench's own sender and receiver patterns, not the agents' timing.
    import reqAck_package::*;

    // Smoke requests per lane: zeros, ones and a walking one over the 130-bit
    // lane need 132.
    localparam int unsigned RAR_SMOKE_REQS = 136;
    localparam int unsigned RAR_RANDOM_REQS = 192;
    // A request that waits this many clocks for its ack met a stall that
    // reached the relay's input: the RTL relay acks a free request in 1 clock.
    localparam int unsigned RAR_STALL_WAIT = 4;

    `uvm_analysis_imp_decl(_rar_in)
    `uvm_analysis_imp_decl(_rar_out)

    // The out<L> agents' responder: each answer is the request's data
    // inverted. Its delay is drawn from delay_min to delay_max extra clocks,
    // except that every stall_every-th answer, when stall_every is above 0,
    // waits stall_len. The knobs come from the sequencer's config keys
    // rar_delay_min, rar_delay_max, rar_stall_every and rar_stall_len.
    // Negative controls: +rar_answer_fast answers every request at once, and
    // +rar_bad_answer=<k> answers request k (counted from 1) with its data
    // not inverted.
    class reqAckRelay_responder_seq #(type D = logic) extends req_ack_responder_seq #(D, D);
        int unsigned delay_min;
        int unsigned delay_max;
        int unsigned stall_every;
        int unsigned stall_len;
        int unsigned answered;
        bit          answer_fast;
        int unsigned bad_answer;

        `uvm_object_param_utils(reqAckRelay_responder_seq#(D))

        function new(string name = "reqAckRelay_responder_seq");
            super.new(name);
        endfunction

        virtual task body();
            void'(uvm_config_db#(int unsigned)::get(m_sequencer, "", "rar_delay_min", delay_min));
            void'(uvm_config_db#(int unsigned)::get(m_sequencer, "", "rar_delay_max", delay_max));
            void'(uvm_config_db#(int unsigned)::get(m_sequencer, "", "rar_stall_every", stall_every));
            void'(uvm_config_db#(int unsigned)::get(m_sequencer, "", "rar_stall_len", stall_len));
            answer_fast = $test$plusargs("rar_answer_fast");
            void'($value$plusargs("rar_bad_answer=%d", bad_answer));
            super.body();
        endtask

        virtual function void respond(req_ack_item#(D, D) request, req_ack_item#(D, D) rsp);
            bit [$bits(D)-1:0] v = request.data;
            int unsigned d;
            rsp.data  = request.data;
            rsp.rdata = D'(~v);
            answered++;
            if (answered == bad_answer) begin
                rsp.rdata = request.data;
            end
            if (answer_fast) begin
                d = 0;
            end else if (stall_every != 0 && answered % stall_every == 0) begin
                d = stall_len;
            end else if (!std::randomize(d) with { d inside {[delay_min:delay_max]}; }) begin
                `uvm_fatal("RAR_RAND", "answer delay: randomize failed")
            end
            rsp.delay = d;
        endfunction
    endclass : reqAckRelay_responder_seq

    // One lane's check. Each request out must be the oldest request in that
    // has not come out, and each answer in must be its request's data
    // inverted. No request may stay in at the end. The prediction comes from
    // the input monitor, never from the model. corrupt_at, above 0, inverts
    // the expectation of that request (counted from 1): the fault of
    // reqAckRelay_sb_fault_test.
    class reqAckRelay_lane_sb #(type D = logic) extends uvm_component;
        typedef req_ack_item#(D, D)      item_t;
        typedef reqAckRelay_lane_sb#(D)  this_t;

        uvm_analysis_imp_rar_in #(item_t, this_t)  in_export;
        uvm_analysis_imp_rar_out #(item_t, this_t) out_export;
        string        lane_name;
        int unsigned  corrupt_at;
        int unsigned  checked;
        protected D   ins[$];
        protected D   outs[$];

        `uvm_component_param_utils(reqAckRelay_lane_sb#(D))

        function new(string name, uvm_component parent);
            super.new(name, parent);
            in_export  = new("in_export", this);
            out_export = new("out_export", this);
        endfunction

        function void write_rar_in(item_t it);
            bit [$bits(D)-1:0] v = it.data;
            if (it.rdata !== D'(~v)) begin
                `uvm_error("RAR_SB", $sformatf("%s: the answer to %p is %p, expected its inverse", lane_name, it.data, it.rdata))
            end
            ins.push_back(it.data);
            match();
        endfunction

        function void write_rar_out(item_t it);
            outs.push_back(it.data);
            match();
        endfunction

        // The model relay forwards a request before it acks it, and the RTL
        // relay after, so the two queues pair in order whichever fills first.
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
                    `uvm_error("RAR_SB", $sformatf("%s: request %0d out is %p, expected %p%s", lane_name, checked, got, exp,
                                                   a2c_select_str(fault, " (injected fault)", "")))
                end
                checked++;
            end
        endfunction

        virtual function void check_phase(uvm_phase phase);
            super.check_phase(phase);
            if (ins.size() != 0 || outs.size() != 0) begin
                `uvm_error("RAR_SB", $sformatf("%s: %0d requests in and %0d out are unpaired", lane_name, ins.size(), outs.size()))
            end
            `uvm_info("RAR_SB", $sformatf("%s: %0d requests checked", lane_name, checked), UVM_LOW)
        endfunction
    endclass : reqAckRelay_lane_sb

    // n requests on one lane. Before each the driver idles gap clocks, drawn
    // from 0 to max_gap, or with long_pct percent odds from long_min to
    // long_max. With directed set, request k carries all zeros (k 0), all
    // ones (k 1), a one walking up from bit 0 (k 2 to width + 1), then the
    // random draw.
    class reqAckRelay_lane_seq #(type D = logic) extends uvm_sequence #(req_ack_item#(D, D));
        int unsigned n = 1;
        int unsigned max_gap;
        int unsigned long_pct;
        int unsigned long_min = 8;
        int unsigned long_max = 24;
        bit          directed;

        `uvm_object_param_utils(reqAckRelay_lane_seq#(D))

        function new(string name = "reqAckRelay_lane_seq");
            super.new(name);
        endfunction

        virtual task body();
            for (int unsigned k = 0; k < n; k++) begin
                req_ack_item#(D, D) it;
                bit long_now;
                bit [$bits(D)-1:0] v;
                it = req_ack_item#(D, D)::type_id::create("it");
                if (!std::randomize(long_now) with { long_now dist { 1'b1 := long_pct, 1'b0 := 100 - long_pct }; }) begin
                    `uvm_error("RAR_SEQ", "long_now: randomize failed")
                end
                start_item(it);
                if (!it.randomize() with { if (local::long_now) gap inside {[local::long_min:local::long_max]};
                                           else gap <= local::max_gap; }) begin
                    `uvm_error("RAR_SEQ", "randomize failed")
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
    endclass : reqAckRelay_lane_seq

    // One lane of the relay: its scoreboard, and a second scoreboard on the
    // model lane in paired mode. It also keeps the longest run of clocks a
    // request on in<L> waited for its ack, per lane of the pins. req_ack has
    // no real-time rule (SIMULATOR_INTEGRATION.md section 9.6).
    class reqAckRelay_lane #(type D = logic) extends uvm_component;
        typedef req_ack_item#(D, D)                           item_t;
        typedef req_ack_agent#(D, D)                          agent_t;
        typedef virtual a2c_req_ack_if#(.data_t(D), .rdata_t(D))  vif_t;

        string                    lane_name;
        agent_t                   in_agent;
        agent_t                   out_agent;
        a2c_txn_counter#(item_t)  counter;
        bit                       dual;
        int unsigned              corrupt_at;
        reqAckRelay_lane_sb#(D)   sb;
        reqAckRelay_lane_sb#(D)   model_sb;
        int unsigned              longest_wait[2];

        `uvm_component_param_utils(reqAckRelay_lane#(D))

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
            super.build_phase(phase);
            sb = reqAckRelay_lane_sb#(D)::type_id::create("sb", this);
            sb.lane_name  = lane_name;
            sb.corrupt_at = corrupt_at;
            if (dual) begin
                model_sb = reqAckRelay_lane_sb#(D)::type_id::create("model_sb", this);
                model_sb.lane_name  = {lane_name, " model lane"};
                model_sb.corrupt_at = corrupt_at;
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

        protected task automatic watch(a2c_lane_e l, vif_t vif);
            int unsigned waited = 0;
            in_agent.cfg.clk_vif.wait_reset_release();
            forever begin
                in_agent.cfg.clk_vif.sample_edge();
                if (in_agent.cfg.clk_vif.in_reset()) continue;
                waited = (vif.req === 1'b1 && vif.ack !== 1'b1) ? waited + 1 : 0;
                if (waited > longest_wait[l]) longest_wait[l] = waited;
            end
        endtask

        // Declares n requests on the output counter and sends them.
        task send(int unsigned n, bit directed, int unsigned max_gap, int unsigned long_pct);
            reqAckRelay_lane_seq#(D) seq = reqAckRelay_lane_seq#(D)::type_id::create({"seq", lane_name});
            seq.n        = n;
            seq.directed = directed;
            seq.max_gap  = max_gap;
            seq.long_pct = long_pct;
            counter.expect_count(n);
            seq.start(in_agent.sqr);
        endtask

        // Sets the knobs of the out<L> responder.
        function void answer_timing(int unsigned delay_min, int unsigned delay_max, int unsigned stall_every,
                                    int unsigned stall_len);
            uvm_config_db#(int unsigned)::set(out_agent.sqr, "", "rar_delay_min", delay_min);
            uvm_config_db#(int unsigned)::set(out_agent.sqr, "", "rar_delay_max", delay_max);
            uvm_config_db#(int unsigned)::set(out_agent.sqr, "", "rar_stall_every", stall_every);
            uvm_config_db#(int unsigned)::set(out_agent.sqr, "", "rar_stall_len", stall_len);
            `uvm_info("RAR_TEST", $sformatf("%s: answer delay %0d to %0d, every %0d-th %0d", out_agent.cfg.port_name,
                                            delay_min, delay_max, stall_every, stall_len), UVM_LOW)
        endfunction
    endclass : reqAckRelay_lane

    // +rar_corrupt_at=<k> (or the rar_corrupt_at config key) puts the
    // scoreboard fault on lane B's request k. max_gap and long_pct set each
    // lane's input gaps for send_all(), in lane order A, B, C. Every out<L>
    // agent answers through reqAckRelay_responder_seq.
    class reqAckRelay_tb_env extends reqAckRelay_env;
        reqAckRelay_lane#(pay1St)   laneA;
        reqAckRelay_lane#(pay37St)  laneB;
        reqAckRelay_lane#(pay130St) laneC;
        int unsigned corrupt_at;
        int unsigned max_gap[RA_LANES];
        int unsigned long_pct[RA_LANES];

        `uvm_component_utils(reqAckRelay_tb_env)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void build_phase(uvm_phase phase);
            uvm_config_db#(uvm_object_wrapper)::set(this, "outA_agent.sqr.run_phase", "default_sequence",
                                                    reqAckRelay_responder_seq#(pay1St)::type_id::get());
            uvm_config_db#(uvm_object_wrapper)::set(this, "outB_agent.sqr.run_phase", "default_sequence",
                                                    reqAckRelay_responder_seq#(pay37St)::type_id::get());
            uvm_config_db#(uvm_object_wrapper)::set(this, "outC_agent.sqr.run_phase", "default_sequence",
                                                    reqAckRelay_responder_seq#(pay130St)::type_id::get());
            super.build_phase(phase);
            if (!uvm_config_db#(int unsigned)::get(this, "", "rar_corrupt_at", corrupt_at)) corrupt_at = 0;
            void'($value$plusargs("rar_corrupt_at=%d", corrupt_at));
            laneA = reqAckRelay_lane#(pay1St)::type_id::create("laneA", this);
            laneB = reqAckRelay_lane#(pay37St)::type_id::create("laneB", this);
            laneC = reqAckRelay_lane#(pay130St)::type_id::create("laneC", this);
            laneA.setup("A", inA_agent, outA_agent, outA_counter, dual_dut);
            laneB.setup("B", inB_agent, outB_agent, outB_counter, dual_dut);
            laneC.setup("C", inC_agent, outC_agent, outC_counter, dual_dut);
            laneB.corrupt_at = corrupt_at;
        endfunction

        // n requests on every lane, each lane in parallel with its own gaps.
        task send_all(int unsigned n, bit directed = 0);
            if (n > BENCH_N_DEFAULT) begin
                `uvm_fatal("RAR_CFG", $sformatf("%0d requests per lane is more than the RTL relay's +n default, %0d", n, BENCH_N_DEFAULT))
            end
            `uvm_info("RAR_TEST", $sformatf("%0d requests per lane, directed %0d, max_gap %p, long_pct %p", n, directed,
                                            max_gap, long_pct), UVM_LOW)
            fork
                laneA.send(n, directed, max_gap[RA_LANE_A], long_pct[RA_LANE_A]);
                laneB.send(n, directed, max_gap[RA_LANE_B], long_pct[RA_LANE_B]);
                laneC.send(n, directed, max_gap[RA_LANE_C], long_pct[RA_LANE_C]);
            join
        endtask
    endclass : reqAckRelay_tb_env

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
    class reqAckRelay_base_test extends uvm_test implements a2c_run_work;
        reqAckRelay_tb_env env;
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

        `uvm_component_utils(reqAckRelay_base_test)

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
            env = reqAckRelay_tb_env::type_id::create("env", this);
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
    endclass : reqAckRelay_base_test

// GENERATED_CODE_END

    // RAR_SMOKE_REQS directed requests on every lane, back to back, with
    // every responder answering at once.
    class reqAckRelay_smoke_test extends reqAckRelay_base_test;
        `uvm_component_utils(reqAckRelay_smoke_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual task run_body();
            env.send_all(RAR_SMOKE_REQS, 1);
        endtask
    endclass : reqAckRelay_smoke_test

    // The smoke test with lane B's scoreboards expecting request 5 inverted
    // (+rar_corrupt_at=<k> moves it, and 0 removes the fault). It expects
    // exactly one injected-fault RAR_SB error per scoreboard of lane B: one,
    // or two in paired mode, where the model lane has its own scoreboard.
    class reqAckRelay_sb_fault_test extends reqAckRelay_smoke_test;
        a2c_expected_error sb_fault;

        `uvm_component_utils(reqAckRelay_sb_fault_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void build_phase(uvm_phase phase);
            uvm_config_db#(int unsigned)::set(this, "env", "rar_corrupt_at", 5);
            super.build_phase(phase);
            sb_fault      = a2c_expected_error::type_id::create("sb_fault", this);
            sb_fault.id   = "RAR_SB";
            sb_fault.text = "(injected fault)";
        endfunction

        virtual function void connect_phase(uvm_phase phase);
            super.connect_phase(phase);
            sb_fault.count = env.dual_dut ? 2 : 1;
        endfunction
    endclass : reqAckRelay_sb_fault_test

    // Seeded timing on every lane (G3 to G5 at the clock level). Each lane's
    // input idles 0 to max_gap clocks before a request, max_gap 0 to 2, and 8
    // to 24 clocks before long_pct percent of requests, long_pct 0 to 5. The
    // responders of lanes A and B answer after a delay drawn per answer from
    // a range drawn per lane, min 0 to 2 and max 6 to 16. Lane C's responder
    // answers at once except every fourth answer, which waits 12 clocks. A
    // lane on which no request waited RAR_STALL_WAIT clocks for its ack fails
    // the test, since no stall reached the relay's input.
    class reqAckRelay_random_test extends reqAckRelay_base_test;
        `uvm_component_utils(reqAckRelay_random_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void connect_phase(uvm_phase phase);
            int unsigned lo, hi;
            super.connect_phase(phase);
            if (!std::randomize(lo, hi) with { lo inside {[0:2]}; hi inside {[6:16]}; }) `uvm_fatal("RAR_RAND", "randomize failed")
            env.laneA.answer_timing(lo, hi, 0, 0);
            if (!std::randomize(lo, hi) with { lo inside {[0:2]}; hi inside {[6:16]}; }) `uvm_fatal("RAR_RAND", "randomize failed")
            env.laneB.answer_timing(lo, hi, 0, 0);
            env.laneC.answer_timing(0, 0, 4, 12);
            foreach (env.max_gap[i]) begin
                int unsigned g, l;
                if (!std::randomize(g, l) with { g inside {[0:2]}; l inside {[0:5]}; }) begin
                    `uvm_fatal("RAR_RAND", "gap knobs: randomize() failed")
                end
                env.max_gap[i]  = g;
                env.long_pct[i] = l;
            end
        endfunction

        virtual task run_body();
            env.send_all(RAR_RANDOM_REQS);
        endtask

        virtual function void check_phase(uvm_phase phase);
            super.check_phase(phase);
            check_stalled("A", env.laneA.longest_wait[A2C_DUT_LANE]);
            check_stalled("B", env.laneB.longest_wait[A2C_DUT_LANE]);
            check_stalled("C", env.laneC.longest_wait[A2C_DUT_LANE]);
        endfunction

        protected function void check_stalled(string lane, int unsigned longest);
            if (longest < RAR_STALL_WAIT) begin
                `uvm_error("RAR_RANDOM", $sformatf("lane %s: the longest wait for an input ack was %0d clocks; a stall must hold a request %0d",
                                                   lane, longest, RAR_STALL_WAIT))
            end else begin
                `uvm_info("RAR_RANDOM", $sformatf("lane %s: the longest wait for an input ack was %0d clocks", lane, longest), UVM_LOW)
            end
        endfunction
    endclass : reqAckRelay_random_test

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
    class reqAckRelay_fail_test extends reqAckRelay_smoke_test;
        a2c_error_demoter demoter;
        int unsigned missing_count = 1;

        `uvm_component_utils(reqAckRelay_fail_test)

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
                `uvm_error("A2C_FAIL_TEST", "reqAckRelay_smoke_test sent no stimulus, so the missing transactions would also be missing with a dead data path; send stimulus in its run_body()")
            end else if (demoter.demoted != want || others != 0 || shortfall != "") begin
                `uvm_error("A2C_FAIL_TEST", $sformatf("expected exactly %s and no other error; caught %0d A2C_TXN_COUNT, %0d other UVM_ERROR/UVM_FATAL%s",
                                                      expected, demoter.demoted, others, shortfall))
            end else begin
                `uvm_info("A2C_FAIL_TEST", "the transaction counter reported the missing transactions as intended", UVM_LOW)
            end
        endfunction
    endclass : reqAckRelay_fail_test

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
    class reqAckRelay_rt_fire_test extends reqAckRelay_smoke_test;
        a2c_error_demoter demoter;

        `uvm_component_utils(reqAckRelay_rt_fire_test)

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
                `uvm_error("A2C_RT_FIRE", "reqAckRelay_rt_fire_test found no a2c_rt_checker under env with its rules on; the test proves the wiring of the env's checkers")
            end else if (wrong != "" || demoter.demoted != want) begin
                `uvm_error("A2C_RT_FIRE", $sformatf("expected each checker to fail each unit it paired once, and %0d A2C_RT_DEADLINE errors; caught %0d%s",
                                                    want, demoter.demoted, wrong))
            end else begin
                `uvm_info("A2C_RT_FIRE", $sformatf("%0d checkers each failed every unit they paired, %0d A2C_RT_DEADLINE errors as intended",
                                                   rts.size(), demoter.demoted), UVM_LOW)
            end
        endfunction
    endclass : reqAckRelay_rt_fire_test

    // The smoke test with a mismatch injected at pair +a2c_model_mismatch_at
    // (default 1) of the first counted output's model comparator. It runs
    // only in paired mode. Only the injected A2C_MODEL_CMP is demoted, so any
    // other mismatch stays an error. It passes only if that one report
    // arrived, the comparator compared at least mismatch_at pairs, and
    // nothing else raised a UVM_ERROR or UVM_FATAL.
    class reqAckRelay_model_mismatch_test extends reqAckRelay_smoke_test;
        a2c_error_demoter demoter;
        int unsigned mismatch_at = 1;

        `uvm_component_utils(reqAckRelay_model_mismatch_test)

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
                `uvm_fatal("A2C_CFG", "reqAckRelay_model_mismatch_test compares the model DUT against the RTL and runs only on the both DUT")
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
    endclass : reqAckRelay_model_mismatch_test

endpackage : reqAckRelay_uvm_test_pkg

`endif // REQACKRELAY_UVM_TEST_PKG_SV

// GENERATED_CODE_END
