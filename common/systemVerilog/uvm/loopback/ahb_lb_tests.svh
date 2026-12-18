// ahb agent loopback tests, included in a2c_uvm_loopback_pkg after the
// scoreboard and the base test.

`include "a2c_if_names.svh"
    typedef logic [31:0] lb_ahb_word_t;
    typedef ahb_agent #(.addr_t(lb_ahb_word_t), .data_t(lb_ahb_word_t)) ahb_agent_t;
    typedef ahb_agent_t::item_t ahb_item_t;
    typedef ahb_agent_t::config_t ahb_config_t;
    typedef virtual `A2C_IF(ahb) #(.addr_t(lb_ahb_word_t), .data_t(lb_ahb_word_t)) ahb_vif_t;
    typedef ahb_base_seq #(lb_ahb_word_t, lb_ahb_word_t) lb_ahb_seq_t;

    function automatic ahb_config_t lb_ahb_cfg(string name, ahb_vif_t vif, virtual a2c_clk_if clk_vif, a2c_role_e role,
                                               string port);
        ahb_config_t cfg = ahb_config_t::type_id::create(name);
        cfg.vif       = vif;
        cfg.clk_vif   = clk_vif;
        cfg.role      = role;
        cfg.port_name = port;
        return cfg;
    endfunction

    // The slave's answers predicted from a memory with the same fill: each
    // transfer applied once, in bus order, with the slave's byte lanes and
    // error ranges.
    class lb_ahb_ref;
        ahb_mem_t        mem;
        ahb_addr_range_t error_ranges[$];

        function new(ahb_mem_t like);
            mem      = ahb_mem_t::type_id::create("ref_mem");
            mem.fill = like.fill;
            mem.seed = like.seed;
        endfunction

        function bit in_error_range(bit [31:0] a);
            foreach (error_ranges[i]) begin
                if (a >= error_ranges[i].lo && a <= error_ranges[i].hi) return 1;
            end
            return 0;
        endfunction

        // A copy of it with the slave's response, after applying it.
        function ahb_item_t apply(ahb_item_t it);
            ahb_item_t   r;
            int unsigned first = it.haddr % 4;
            $cast(r, it.clone());
            r.hrdata = '0;
            r.hresp  = in_error_range(it.haddr) ? AHB_ERROR : AHB_OKAY;
            if (r.hresp == AHB_ERROR) return r;
            for (int unsigned b = 0; b < (1 << it.hsize); b++) begin
                if (it.hwrite) mem.write(it.haddr + b, it.hwdata[8 * (first + b) +: 8]);
                else r.hrdata[8 * (first + b) +: 8] = mem.read(it.haddr + b);
            end
            return r;
        endfunction
    endclass : lb_ahb_ref

    // At least n transfers below limit, in bursts of random direction, size,
    // hprot and hmastlock: SINGLE, INCR4, WRAP4, INCR8, and INCR of 2 to 5
    // beats. A burst starts after 0 to 2 idle clocks, and one SEQ beat in
    // four has a BUSY clock before it.
    function automatic void lb_ahb_stream(int unsigned n, bit [31:0] limit, ref ahb_item_t items[$]);
        lb_ahb_seq_t beats   = lb_ahb_seq_t::type_id::create("beats");
        ahb_burst_e  kinds[] = '{AHB_SINGLE, AHB_INCR, AHB_WRAP4, AHB_INCR4, AHB_INCR8};
        while (items.size() < n) begin
            ahb_item_t   it         = ahb_item_t::type_id::create("it");
            ahb_burst_e  burst_kind = kinds[$urandom_range(kinds.size() - 1, 0)];
            int unsigned len;
            if (!it.randomize() with { htrans == AHB_NONSEQ; hburst == burst_kind; haddr < limit - 64; }) begin
                `uvm_fatal("LB_RAND", "ahb item randomize failed")
            end
            it.gap = $urandom_range(2, 0);
            len = (burst_kind == AHB_INCR) ? $urandom_range(5, 2) : ahb_burst_beats(burst_kind);
            items.push_back(it);
            for (int unsigned b = 1; b < len; b++) begin
                it     = beats.next_beat(it);
                it.gap = ($urandom_range(3, 0) == 0);
                items.push_back(it);
            end
        end
    endfunction

    // Sends items and keeps each response in got. With want set, each
    // response must match want's item of the same index. With follow set,
    // item hold_at waits until follow has reported that many transfers and
    // one more, then for hold_clocks clocks.
    class lb_ahb_check_seq extends lb_ahb_seq_t;
        ahb_item_t               items[$];
        ahb_item_t               want[$];
        ahb_item_t               got[$];
        virtual a2c_clk_if       clk_vif;
        lb_arrivals#(ahb_item_t) follow;
        int                      hold_at = -1;
        int unsigned             hold_clocks;
        int unsigned             reads;
        int unsigned             writes;
        int unsigned             errors;

        `uvm_object_utils(lb_ahb_check_seq)

        function new(string name = "lb_ahb_check_seq");
            super.new(name);
        endfunction

        virtual task body();
            foreach (items[i]) begin
                if (i == hold_at) begin
                    while (follow.items.size() <= i) clk_vif.sample_edge();
                    repeat (hold_clocks) clk_vif.drive_edge();
                end
                send(items[i]);
            end
            wait_for_transfers();
        endtask

        virtual function void transfer_done(ahb_item_t rsp);
            int unsigned i = got.size();
            got.push_back(rsp);
            if (rsp.hresp == AHB_ERROR) errors++;
            else if (rsp.hwrite) writes++;
            else reads++;
            if (i < want.size() && !rsp.compare(want[i])) begin
                `uvm_error("LB_AHB", $sformatf("transfer %0d: the response is %s, expected %s", i, rsp.convert2string(),
                                               want[i].convert2string()))
            end
        endfunction
    endclass : lb_ahb_check_seq

    // A master agent drives a slave agent on one bus. The slave's memory has
    // the random fill, and a reference with the same fill predicts every
    // response: the master must return it to the sequence, and the slave's
    // monitor must report every transfer with it. The last burst is an INCR
    // across the 1KB boundary at 'h400. With the default max_wait
    // of 0 the test expects no wait state, the address phase of one
    // transfer taken on the clock that ends the data phase of the one
    // before, and BUSY clocks inside bursts.
    class ahb_random_test extends lb_base_test;
        ahb_agent_t                master;
        ahb_agent_t                slave;
        ahb_config_t               slave_cfg;
        ahb_vif_t                  vif;
        lb_scoreboard#(ahb_item_t) sb;
        lb_ahb_check_seq           seq;
        int unsigned               wait_clocks;
        int unsigned               max_run;
        int unsigned               overlaps;
        int unsigned               busy_clocks;

        `uvm_component_utils(ahb_random_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void configure_slave(ahb_config_t cfg);
        endfunction

        virtual function void build_phase(uvm_phase phase);
            lb_ahb_ref ref_model;
            super.build_phase(phase);
            if (!uvm_config_db#(ahb_vif_t)::get(this, "", "ahb", vif)) `uvm_fatal("LB_CFG", "no virtual a2c_ahb_if 'ahb'")
            slave_cfg          = lb_ahb_cfg("slave_cfg", vif, clk_vif, A2C_DST, "ahb");
            slave_cfg.mem      = ahb_mem_t::type_id::create("slave_mem");
            slave_cfg.mem.fill = A2C_MEM_FILL_RANDOM;
            configure_slave(slave_cfg);
            uvm_config_db#(ahb_config_t)::set(this, "master", "cfg", lb_ahb_cfg("master_cfg", vif, clk_vif, A2C_SRC, "ahb"));
            uvm_config_db#(ahb_config_t)::set(this, "slave", "cfg", slave_cfg);
            master = ahb_agent_t::type_id::create("master", this);
            slave  = ahb_agent_t::type_id::create("slave", this);
            sb     = lb_scoreboard#(ahb_item_t)::type_id::create("sb", this);
            seq    = lb_ahb_check_seq::type_id::create("seq");
            ref_model = new(slave_cfg.mem);
            ref_model.error_ranges = slave_cfg.error_ranges;
            lb_ahb_stream(n_items, 32'h200, seq.items);
            add_boundary_burst();
            foreach (seq.items[i]) begin
                seq.want.push_back(ref_model.apply(seq.items[i]));
                sb.expected.push_back(seq.want[i]);
            end
        endfunction

        // Four beats of an INCR burst from 'h3f8, built with next_beat(),
        // which must start a new burst with a NONSEQ at 'h400, as an
        // incrementing burst cannot cross a 1KB boundary.
        protected function void add_boundary_burst();
            ahb_item_t it = ahb_item_t::type_id::create("it");
            if (!it.randomize() with { htrans == AHB_NONSEQ; hburst == AHB_INCR; hsize == 2; haddr == 32'h3f8; }) begin
                `uvm_fatal("LB_RAND", "ahb item randomize failed")
            end
            seq.items.push_back(it);
            for (int unsigned b = 1; b < 4; b++) begin
                it = seq.next_beat(it);
                seq.items.push_back(it);
                if (it.htrans != ((it.haddr == 32'h400) ? AHB_NONSEQ : AHB_SEQ)) begin
                    `uvm_error("LB_AHB", $sformatf("next_beat() gave %s at haddr 0x%0h", it.htrans.name(), it.haddr))
                end
            end
        endfunction

        virtual function void connect_phase(uvm_phase phase);
            slave.mon.ap.connect(sb.imp);
        endfunction

        virtual task run_phase(uvm_phase phase);
            phase.raise_objection(this);
            clk_vif.wait_reset_release();
            fork
                watch();
            join_none
            seq.start(master.sqr);
            repeat (2) clk_vif.sample_edge();
            disable fork;
            phase.drop_objection(this);
        endtask

        // Counts the wait states, in all and per transfer, the address
        // phases taken as a data phase ends, and the BUSY clocks.
        protected task watch();
            bit          in_data;
            int unsigned run;
            forever begin
                clk_vif.sample_edge();
                if (vif.hsel === 1'b1 && vif.htrans === 2'b01) busy_clocks++;
                if (vif.hreadyout !== 1'b1) begin
                    // The first cycle of ERROR is not a wait state.
                    if (vif.hresp !== 1'b1) begin
                        wait_clocks++;
                        run++;
                        if (run > max_run) max_run = run;
                    end
                    continue;
                end
                run = 0;
                if (in_data && vif.hsel === 1'b1 && vif.htrans[1] === 1'b1) overlaps++;
                in_data = vif.hsel === 1'b1 && vif.htrans[1] === 1'b1;
            end
        endtask

        virtual function void check_phase(uvm_phase phase);
            super.check_phase(phase);
            `uvm_info("LB_STATS", $sformatf("%0d transfers: %0d reads, %0d writes, %0d errors; %0d reported; %0d wait states, at most %0d in a row; %0d pipelined; %0d BUSY clocks",
                                            seq.items.size(), seq.reads, seq.writes, seq.errors, sb.matched, wait_clocks, max_run,
                                            overlaps, busy_clocks), UVM_NONE)
            if (seq.got.size() != seq.items.size()) begin
                `uvm_error("LB_AHB", $sformatf("%0d responses to %0d transfers", seq.got.size(), seq.items.size()))
            end
            if (sb.matched != seq.items.size()) `uvm_error("LB_AHB", $sformatf("reported %0d of %0d transfers", sb.matched, seq.items.size()))
            if (overlaps == 0) `uvm_error("LB_AHB", "no address phase was taken as a data phase ended, so pipelining went untested")
            if (busy_clocks == 0) `uvm_error("LB_AHB", "no BUSY clock, so BUSY went untested")
            if (seq.reads == 0 || seq.writes == 0) `uvm_error("LB_AHB", "the sequence did not both read and write")
            check_counts();
        endfunction

        virtual function void check_counts();
            if (wait_clocks != 0) `uvm_error("LB_AHB", $sformatf("max_wait 0 but hready held back %0d clocks", wait_clocks))
            if (seq.errors != 0) `uvm_error("LB_AHB", $sformatf("%0d ERROR responses with no error range", seq.errors))
        endfunction
    endclass : ahb_random_test

    // As ahb_random_test, with up to three wait states per transfer and an
    // error range over 'h100 to 'h13f.
    class ahb_wait_error_test extends ahb_random_test;
        `uvm_component_utils(ahb_wait_error_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void configure_slave(ahb_config_t cfg);
            cfg.max_wait = 3;
            cfg.error_ranges.push_back('{lo: 64'h100, hi: 64'h13f});
        endfunction

        virtual function void check_counts();
            if (wait_clocks == 0) `uvm_error("LB_AHB", "max_wait 3 but hready never held a transfer back")
            if (max_run > 3) `uvm_error("LB_AHB", $sformatf("max_wait 3 but hready held one transfer back %0d clocks", max_run))
            if (seq.errors == 0) `uvm_error("LB_AHB", "no transfer fell in the error range")
        endfunction
    endclass : ahb_wait_error_test

    // HMASTLOCK on the pins for a script of locked sequences, with no wait
    // states. A locked write and a locked read two IDLE clocks apart form one
    // sequence, so the IDLEs stay locked. The read sets unlock_after, and a
    // locked INCR4 with a BUSY clock follows at once, so the master puts one
    // unlocked IDLE first. The INCR4's last beat sets unlock_after and a
    // locked SINGLE follows at once, which needs another. That SINGLE's lock
    // holds through one IDLE until an unlocked read releases it. Last, a
    // locked INCR whose last beat sets unlock_after is followed two clocks
    // later by an unlocked read, so the release ends the INCR with IDLE rather
    // than BUSY. Each clock is its htrans letter and HMASTLOCK, with "w" after
    // a clock hready held, from the first transfer to the last.
    class ahb_lock_test extends lb_base_test;
        ahb_agent_t                master;
        ahb_agent_t                slave;
        ahb_vif_t                  vif;
        lb_scoreboard#(ahb_item_t) sb;
        lb_ahb_check_seq           seq;
        a2c_error_demoter          demoter;
        // Per item of seq: whether the master must refuse it.
        bit                        refuse[$];
        int unsigned               refused;
        string                     want;
        string                     trace;
        int unsigned               locked_before;

        `uvm_component_utils(ahb_lock_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        function void add(ahb_trans_e trans, bit write, bit [31:0] addr, ahb_burst_e burst, bit lock, int unsigned gap,
                          bit unlock_after = 0, bit refused_item = 0);
            ahb_item_t it = ahb_item_t::type_id::create("it");
            if (!it.randomize() with { htrans == trans; hwrite == write; haddr == addr; hsize == 2; hburst == burst;
                                       hprot == 4'h3; hmastlock == lock; }) begin
                `uvm_fatal("LB_RAND", "ahb item randomize failed")
            end
            it.gap          = gap;
            it.unlock_after = unlock_after;
            seq.items.push_back(it);
            refuse.push_back(refused_item);
            refused += refused_item;
        endfunction

        virtual function void script();
            add(AHB_NONSEQ, 1, 32'h10, AHB_SINGLE, 1, 0);
            add(AHB_NONSEQ, 0, 32'h10, AHB_SINGLE, 1, 2, 1);
            add(AHB_NONSEQ, 1, 32'h20, AHB_INCR4, 1, 0);
            add(AHB_SEQ, 1, 32'h24, AHB_INCR4, 1, 0);
            add(AHB_SEQ, 1, 32'h28, AHB_INCR4, 1, 1);
            add(AHB_SEQ, 1, 32'h2c, AHB_INCR4, 1, 0, 1);
            add(AHB_NONSEQ, 0, 32'h24, AHB_SINGLE, 1, 0);
            add(AHB_NONSEQ, 0, 32'h28, AHB_SINGLE, 0, 1);
            add(AHB_NONSEQ, 1, 32'h30, AHB_SINGLE, 0, 0);
            add(AHB_NONSEQ, 1, 32'h40, AHB_INCR, 1, 0);
            add(AHB_SEQ, 1, 32'h44, AHB_INCR, 1, 0, 1);
            add(AHB_NONSEQ, 0, 32'h40, AHB_SINGLE, 0, 2);
            want = "N1,I1,I1,N1,I0,N1,S1,B1,S1,S1,I0,N1,I1,N0,N0,N1,S1,I0,I0,N0";
        endfunction

        virtual function void build_phase(uvm_phase phase);
            ahb_config_t slave_cfg;
            lb_ahb_ref   ref_model;
            super.build_phase(phase);
            if (!uvm_config_db#(ahb_vif_t)::get(this, "", "ahb", vif)) `uvm_fatal("LB_CFG", "no virtual a2c_ahb_if 'ahb'")
            slave_cfg          = lb_ahb_cfg("slave_cfg", vif, clk_vif, A2C_DST, "ahb");
            slave_cfg.mem      = ahb_mem_t::type_id::create("slave_mem");
            slave_cfg.mem.fill = A2C_MEM_FILL_RANDOM;
            uvm_config_db#(ahb_config_t)::set(this, "master", "cfg", lb_ahb_cfg("master_cfg", vif, clk_vif, A2C_SRC, "ahb"));
            uvm_config_db#(ahb_config_t)::set(this, "slave", "cfg", slave_cfg);
            master = ahb_agent_t::type_id::create("master", this);
            slave  = ahb_agent_t::type_id::create("slave", this);
            sb     = lb_scoreboard#(ahb_item_t)::type_id::create("sb", this);
            seq    = lb_ahb_check_seq::type_id::create("seq");
            script();
            ref_model = new(slave_cfg.mem);
            foreach (seq.items[i]) begin
                ahb_item_t w;
                if (refuse[i]) begin
                    $cast(w, seq.items[i].clone());
                    w.hrdata = '0;
                    w.hresp  = AHB_ERROR;
                    seq.want.push_back(w);
                    continue;
                end
                w = ref_model.apply(seq.items[i]);
                seq.want.push_back(w);
                sb.expected.push_back(w);
            end
            demoter = a2c_error_demoter::type_id::create("demoter");
            demoter.demote_id = "A2C_CFG";
            uvm_report_cb::add(null, demoter);
        endfunction

        virtual function void connect_phase(uvm_phase phase);
            slave.mon.ap.connect(sb.imp);
        endfunction

        virtual task run_phase(uvm_phase phase);
            phase.raise_objection(this);
            clk_vif.wait_reset_release();
            fork
                watch();
            join_none
            seq.start(master.sqr);
            repeat (2) clk_vif.sample_edge();
            disable fork;
            phase.drop_objection(this);
        endtask

        protected task watch();
            string letters = "IBNS";
            forever begin
                clk_vif.sample_edge();
                if (trace.len() == 0 && (vif.hreadyout !== 1'b1 || vif.htrans === 2'b00)) begin
                    if (vif.hmastlock !== 1'b0) locked_before++;
                    continue;
                end
                trace = {trace, a2c_select_str(trace.len() > 0, ",", ""), string'(letters[vif.htrans]),
                         a2c_select_str(vif.hmastlock === 1'b1, "1", "0"), a2c_select_str(vif.hreadyout !== 1'b1, "w", "")};
            end
        endtask

        virtual function void check_phase(uvm_phase phase);
            string got = trace;
            super.check_phase(phase);
            // The clocks after the last transfer are unlocked IDLEs.
            while (got.len() >= 3 && got.substr(got.len() - 3, got.len() - 1) == ",I0") got = got.substr(0, got.len() - 4);
            `uvm_info("LB_STATS", $sformatf("%0d items, %0d refused, %0d reported; trace %s", seq.items.size(),
                                            demoter.demoted, sb.matched, trace), UVM_NONE)
            if (got != want) `uvm_error("LB_AHB", $sformatf("HMASTLOCK trace %s, expected %s", trace, want))
            if (locked_before != 0) `uvm_error("LB_AHB", $sformatf("%0d locked IDLE clocks before the first transfer", locked_before))
            if (demoter.demoted != refused) begin
                `uvm_error("LB_AHB", $sformatf("expected %0d A2C_CFG refusals, caught %0d", refused, demoter.demoted))
            end
            if (seq.got.size() != seq.items.size()) begin
                `uvm_error("LB_AHB", $sformatf("%0d responses to %0d items", seq.got.size(), seq.items.size()))
            end
            if (sb.matched != seq.items.size() - refused) begin
                `uvm_error("LB_AHB", $sformatf("reported %0d of %0d transfers", sb.matched, seq.items.size() - refused))
            end
        endfunction
    endclass : ahb_lock_test

    // As ahb_lock_test, for two locked writes back to back, the first with
    // unlock_after and two wait states. The unlocked IDLE between the
    // sequences must last until a clock with hready high, so the wait states
    // cannot merge the sequences.
    class ahb_lock_wait_test extends ahb_lock_test;
        `uvm_component_utils(ahb_lock_wait_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void script();
            add(AHB_NONSEQ, 1, 32'h10, AHB_SINGLE, 1, 0, 1);
            add(AHB_NONSEQ, 1, 32'h14, AHB_SINGLE, 1, 0, 1);
            want = "N1,I0w,I0w,I0,N1";
        endfunction

        virtual function void build_phase(uvm_phase phase);
            a2c_ready_policy::type_id::set_inst_override(a2c_pattern_ready_policy::get_type(), "slave.drv.policy", this);
            super.build_phase(phase);
        endfunction

        virtual function void connect_phase(uvm_phase phase);
            ahb_slave_driver#(lb_ahb_word_t, lb_ahb_word_t) d;
            a2c_pattern_ready_policy                       p;
            super.connect_phase(phase);
            if (!$cast(d, slave.drv) || !$cast(p, d.policy)) `uvm_fatal("LB_POLICY", "the slave driver has no pattern policy")
            p.delay_pattern = '{2, 0};
        endfunction
    endclass : ahb_lock_wait_test

    // Items the master must refuse with A2C_CFG and return with ERROR, never
    // driving them: inside a locked INCR4, an unlocked SEQ and a SEQ with
    // unlock_after and beats left; after a locked INCR whose NONSEQ set
    // unlock_after, a locked SEQ. Between them the INCR4 goes on with BUSY,
    // ends on its last beat's unlock_after, and the release ends the INCR
    // with IDLE.
    class ahb_lock_refusal_test extends ahb_lock_test;
        `uvm_component_utils(ahb_lock_refusal_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void script();
            add(AHB_NONSEQ, 1, 32'h40, AHB_INCR4, 1, 0);
            add(AHB_SEQ, 1, 32'h44, AHB_INCR4, 0, 0, 0, 1);
            add(AHB_SEQ, 1, 32'h44, AHB_INCR4, 1, 0, 1, 1);
            add(AHB_SEQ, 1, 32'h44, AHB_INCR4, 1, 0);
            add(AHB_SEQ, 1, 32'h48, AHB_INCR4, 1, 0);
            add(AHB_SEQ, 1, 32'h4c, AHB_INCR4, 1, 0, 1);
            add(AHB_NONSEQ, 1, 32'h80, AHB_INCR, 1, 0, 1);
            add(AHB_SEQ, 1, 32'h84, AHB_INCR, 1, 0, 0, 1);
            add(AHB_NONSEQ, 0, 32'h90, AHB_SINGLE, 0, 0);
            want = "N1,B1,B1,S1,S1,S1,I0,N1,I0,N0";
        endfunction
    endclass : ahb_lock_refusal_test

    // A passive monitor watches pins the test drives by hand, both manager
    // and subordinate: a clean write, two reads back to back, an address
    // phase that changes during a wait state, a write's hwdata that changes
    // during one, an address phase that hsel withdraws during one, an ERROR
    // of one cycle, an ERROR of two cycles whose next
    // transfer the manager cancels, BUSY and SEQ with no burst, an INCR4 that
    // an IDLE ends after two beats, an INCR whose SEQ skips an address,
    // hreadyout low with no data phase, an unaligned address, an INCR4
    // write with a BUSY clock, and an hready that differs from hreadyout.
    // Expects exactly eight A2C_PROTO and three A2C_HOLD reports, demoted to
    // info, and the 19 transfers reported.
    class ahb_monitor_checks_test extends lb_base_test;
        ahb_agent_t                obs;
        lb_scoreboard#(ahb_item_t) sb;
        ahb_vif_t                  vif;

        `uvm_component_utils(ahb_monitor_checks_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void build_phase(uvm_phase phase);
            ahb_config_t cfg;
            super.build_phase(phase);
            if (!uvm_config_db#(ahb_vif_t)::get(this, "", "ahb", vif)) `uvm_fatal("LB_CFG", "no virtual a2c_ahb_if 'ahb'")
            cfg = lb_ahb_cfg("cfg", vif, clk_vif, A2C_DST, "ahb");
            cfg.is_active = UVM_PASSIVE;
            uvm_config_db#(ahb_config_t)::set(this, "obs", "cfg", cfg);
            obs = ahb_agent_t::type_id::create("obs", this);
            sb  = lb_scoreboard#(ahb_item_t)::type_id::create("sb", this);
        endfunction

        virtual function void connect_phase(uvm_phase phase);
            obs.mon.ap.connect(sb.imp);
            obs.mon.set_report_severity_id_override(UVM_ERROR, "A2C_PROTO", UVM_INFO);
            obs.mon.set_report_severity_id_override(UVM_ERROR, "A2C_HOLD", UVM_INFO);
        endfunction

        // One clock per call: the pins as the next rising edge sees them,
        // with hsize 2, hprot 0 and hmastlock 0. ready is hreadyout, and
        // hready follows it unless untied.
        task drive(bit sel, ahb_trans_e trans, bit write, bit [31:0] addr, ahb_burst_e burst, bit [31:0] wdata, bit ready,
                   bit resp = 0, bit [31:0] rdata = 0, bit untied = 0);
            vif.hsel      <= sel;
            vif.htrans    <= trans;
            vif.hwrite    <= write;
            vif.haddr     <= addr;
            vif.hsize     <= 3'd2;
            vif.hburst    <= burst;
            vif.hprot     <= 4'd0;
            vif.hmastlock <= 1'b0;
            vif.hwdata    <= wdata;
            vif.hready    <= ready ^ untied;
            vif.hreadyout <= ready;
            vif.hresp     <= resp;
            vif.hrdata    <= rdata;
            clk_vif.drive_edge();
        endtask

        function void expect_transfer(ahb_trans_e trans, bit write, bit [31:0] addr, ahb_burst_e burst, bit [31:0] data,
                                      ahb_resp_e resp = AHB_OKAY);
            ahb_item_t it = ahb_item_t::type_id::create("it");
            it.htrans    = trans;
            it.hwrite    = write;
            it.haddr     = addr;
            it.hsize     = 2;
            it.hburst    = burst;
            it.hprot     = 0;
            it.hmastlock = 0;
            it.hwdata    = data;
            it.hrdata    = data;
            it.hresp     = resp;
            sb.expected.push_back(it);
        endfunction

        virtual task run_phase(uvm_phase phase);
            phase.raise_objection(this);
            drive(0, AHB_IDLE, 0, 0, AHB_SINGLE, 0, 1);
            clk_vif.wait_reset_release();
            clk_vif.drive_edge();
            expect_transfer(AHB_NONSEQ, 1, 32'h40, AHB_SINGLE, 32'hA5A5_5A5A);
            expect_transfer(AHB_NONSEQ, 0, 32'h40, AHB_SINGLE, 32'hA5A5_5A5A);
            expect_transfer(AHB_NONSEQ, 0, 32'h44, AHB_SINGLE, 32'h1234);
            expect_transfer(AHB_NONSEQ, 1, 32'h50, AHB_SINGLE, 32'h1);
            expect_transfer(AHB_NONSEQ, 1, 32'h58, AHB_SINGLE, 32'h2);
            expect_transfer(AHB_NONSEQ, 1, 32'h60, AHB_SINGLE, 32'h4);
            expect_transfer(AHB_NONSEQ, 0, 32'h68, AHB_SINGLE, 32'h5);
            expect_transfer(AHB_NONSEQ, 0, 32'h70, AHB_SINGLE, 32'h0, AHB_ERROR);
            expect_transfer(AHB_NONSEQ, 0, 32'h80, AHB_SINGLE, 32'h0, AHB_ERROR);
            expect_transfer(AHB_SEQ, 0, 32'h94, AHB_SINGLE, 32'h0);
            expect_transfer(AHB_NONSEQ, 0, 32'hA0, AHB_INCR4, 32'h0);
            expect_transfer(AHB_SEQ, 0, 32'hA4, AHB_INCR4, 32'h0);
            expect_transfer(AHB_NONSEQ, 0, 32'hB0, AHB_INCR, 32'h0);
            expect_transfer(AHB_SEQ, 0, 32'hB8, AHB_INCR, 32'h0);
            expect_transfer(AHB_NONSEQ, 0, 32'hB2, AHB_SINGLE, 32'h0);
            expect_transfer(AHB_NONSEQ, 1, 32'hC0, AHB_INCR4, 32'h10);
            expect_transfer(AHB_SEQ, 1, 32'hC4, AHB_INCR4, 32'h11);
            expect_transfer(AHB_SEQ, 1, 32'hC8, AHB_INCR4, 32'h12);
            expect_transfer(AHB_SEQ, 1, 32'hCC, AHB_INCR4, 32'h13);
            // A clean write, then two reads back to back.
            drive(1, AHB_NONSEQ, 1, 32'h40, AHB_SINGLE, 32'h0, 1);
            drive(0, AHB_IDLE, 0, 32'h0, AHB_SINGLE, 32'hA5A5_5A5A, 1);
            drive(1, AHB_NONSEQ, 0, 32'h40, AHB_SINGLE, 32'h0, 1);
            drive(1, AHB_NONSEQ, 0, 32'h44, AHB_SINGLE, 32'h0, 1, 0, 32'hA5A5_5A5A);
            drive(0, AHB_IDLE, 0, 32'h0, AHB_SINGLE, 32'h0, 1, 0, 32'h1234);
            // haddr changes during a wait state: A2C_HOLD.
            drive(1, AHB_NONSEQ, 1, 32'h50, AHB_SINGLE, 32'h0, 1);
            drive(1, AHB_NONSEQ, 1, 32'h54, AHB_SINGLE, 32'h1, 0);
            drive(1, AHB_NONSEQ, 1, 32'h58, AHB_SINGLE, 32'h1, 1);
            drive(0, AHB_IDLE, 0, 32'h0, AHB_SINGLE, 32'h2, 1);
            // hwdata changes during a wait state: A2C_HOLD.
            drive(1, AHB_NONSEQ, 1, 32'h60, AHB_SINGLE, 32'h0, 1);
            drive(0, AHB_IDLE, 0, 32'h0, AHB_SINGLE, 32'h3, 0);
            drive(0, AHB_IDLE, 0, 32'h0, AHB_SINGLE, 32'h4, 1);
            // hsel falls during a wait state, withdrawing a pending address
            // phase: A2C_HOLD.
            drive(1, AHB_NONSEQ, 0, 32'h68, AHB_SINGLE, 32'h0, 1);
            drive(1, AHB_NONSEQ, 0, 32'h6C, AHB_SINGLE, 32'h0, 0);
            drive(0, AHB_NONSEQ, 0, 32'h6C, AHB_SINGLE, 32'h0, 1, 0, 32'h5);
            drive(0, AHB_IDLE, 0, 32'h0, AHB_SINGLE, 32'h0, 1);
            // An ERROR of one cycle: A2C_PROTO.
            drive(1, AHB_NONSEQ, 0, 32'h70, AHB_SINGLE, 32'h0, 1);
            drive(0, AHB_IDLE, 0, 32'h0, AHB_SINGLE, 32'h0, 1, 1);
            // An ERROR of two cycles, and the manager cancels the next
            // transfer in its second cycle: not a report.
            drive(1, AHB_NONSEQ, 0, 32'h80, AHB_SINGLE, 32'h0, 1);
            drive(1, AHB_NONSEQ, 0, 32'h84, AHB_SINGLE, 32'h0, 0, 1);
            drive(0, AHB_IDLE, 0, 32'h0, AHB_SINGLE, 32'h0, 1, 1);
            drive(0, AHB_IDLE, 0, 32'h0, AHB_SINGLE, 32'h0, 1);
            // BUSY with no burst: A2C_PROTO.
            drive(1, AHB_BUSY, 0, 32'h90, AHB_SINGLE, 32'h0, 1);
            // SEQ with no burst: A2C_PROTO.
            drive(1, AHB_SEQ, 0, 32'h94, AHB_SINGLE, 32'h0, 1);
            drive(0, AHB_IDLE, 0, 32'h0, AHB_SINGLE, 32'h0, 1);
            // An IDLE ends an INCR4 after two beats: A2C_PROTO.
            drive(1, AHB_NONSEQ, 0, 32'hA0, AHB_INCR4, 32'h0, 1);
            drive(1, AHB_SEQ, 0, 32'hA4, AHB_INCR4, 32'h0, 1);
            drive(0, AHB_IDLE, 0, 32'h0, AHB_SINGLE, 32'h0, 1);
            // An INCR whose SEQ skips an address: A2C_PROTO.
            drive(1, AHB_NONSEQ, 0, 32'hB0, AHB_INCR, 32'h0, 1);
            drive(1, AHB_SEQ, 0, 32'hB8, AHB_INCR, 32'h0, 1);
            drive(0, AHB_IDLE, 0, 32'h0, AHB_SINGLE, 32'h0, 1);
            // hreadyout low with no data phase: A2C_PROTO.
            drive(0, AHB_IDLE, 0, 32'h0, AHB_SINGLE, 32'h0, 0);
            drive(0, AHB_IDLE, 0, 32'h0, AHB_SINGLE, 32'h0, 1);
            // An address not aligned to hsize: A2C_PROTO.
            drive(1, AHB_NONSEQ, 0, 32'hB2, AHB_SINGLE, 32'h0, 1);
            drive(0, AHB_IDLE, 0, 32'h0, AHB_SINGLE, 32'h0, 1);
            // An INCR4 write with a BUSY clock: not a report.
            drive(1, AHB_NONSEQ, 1, 32'hC0, AHB_INCR4, 32'h0, 1);
            drive(1, AHB_SEQ, 1, 32'hC4, AHB_INCR4, 32'h10, 1);
            drive(1, AHB_BUSY, 1, 32'hC8, AHB_INCR4, 32'h11, 1);
            drive(1, AHB_SEQ, 1, 32'hC8, AHB_INCR4, 32'h0, 1);
            drive(1, AHB_SEQ, 1, 32'hCC, AHB_INCR4, 32'h12, 1);
            drive(0, AHB_IDLE, 0, 32'h0, AHB_SINGLE, 32'h13, 1);
            // hready low while hreadyout is high: A2C_PROTO.
            drive(0, AHB_IDLE, 0, 32'h0, AHB_SINGLE, 32'h0, 1, 0, 0, 1);
            repeat (2) drive(0, AHB_IDLE, 0, 32'h0, AHB_SINGLE, 32'h0, 1);
            phase.drop_objection(this);
        endtask

        virtual function void check_phase(uvm_phase phase);
            uvm_report_server srv = uvm_report_server::get_server();
            int unsigned proto = srv.get_id_count("A2C_PROTO");
            int unsigned hold  = srv.get_id_count("A2C_HOLD");
            super.check_phase(phase);
            `uvm_info("LB_STATS", $sformatf("%0d A2C_PROTO, %0d A2C_HOLD, %0d transfers reported", proto, hold, sb.matched),
                      UVM_NONE)
            if (proto != 8) `uvm_error("LB_CHECKS", $sformatf("expected 8 A2C_PROTO reports, got %0d", proto))
            if (hold != 3) `uvm_error("LB_CHECKS", $sformatf("expected 3 A2C_HOLD reports, got %0d", hold))
            if (sb.matched != 19) `uvm_error("LB_CHECKS", $sformatf("expected 19 transfers reported, got %0d", sb.matched))
        endfunction
    endclass : ahb_monitor_checks_test

    // Paired mode with the agent as master: ahb is its DUT lane and
    // ahb_model its model lane, each served by a slave peer. The peers'
    // memories have the same random fill and the same error range over
    // 'h100 to 'h13f. The DUT lane's peer adds up to one wait state per
    // transfer and the model lane's up to three, so the lanes fall out of
    // step. Each response must be the DUT lane's, as the reference predicts
    // it, and model_cmp must pair every transfer with no mismatch.
    class ahb_paired_test extends lb_paired_base;
        ahb_agent_t                agent;
        ahb_agent_t                peer;
        ahb_agent_t                model_peer;
        ahb_config_t               peer_cfg;
        ahb_config_t               model_peer_cfg;
        ahb_vif_t                  vif;
        ahb_vif_t                  model_vif;
        lb_scoreboard#(ahb_item_t) sb;
        lb_ahb_check_seq           seq;
        int unsigned               want_pairs;
        int unsigned               skew;

        `uvm_component_utils(ahb_paired_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void build_phase(uvm_phase phase);
            ahb_config_t agent_cfg;
            lb_ahb_ref   ref_model;
            super.build_phase(phase);
            if (!uvm_config_db#(ahb_vif_t)::get(this, "", "ahb", vif)) `uvm_fatal("LB_CFG", "no virtual a2c_ahb_if 'ahb'")
            if (!uvm_config_db#(ahb_vif_t)::get(this, "", "ahb_model", model_vif)) `uvm_fatal("LB_CFG", "no virtual a2c_ahb_if 'ahb_model'")
            agent_cfg = lb_ahb_cfg("agent_cfg", vif, clk_vif, A2C_SRC, "ahb");
            agent_cfg.model_vif = model_vif;
            peer_cfg       = lb_ahb_cfg("peer_cfg", vif, clk_vif, A2C_DST, "ahb");
            model_peer_cfg = lb_ahb_cfg("model_peer_cfg", model_vif, clk_vif, A2C_DST, "ahb_model");
            peer_cfg.mem       = ahb_mem_t::type_id::create("peer_mem");
            model_peer_cfg.mem = ahb_mem_t::type_id::create("model_peer_mem");
            peer_cfg.mem.fill       = A2C_MEM_FILL_RANDOM;
            model_peer_cfg.mem.fill = A2C_MEM_FILL_RANDOM;
            model_peer_cfg.mem.seed = peer_cfg.mem.seed;
            peer_cfg.max_wait       = 1;
            model_peer_cfg.max_wait = 3;
            peer_cfg.error_ranges.push_back('{lo: 64'h100, hi: 64'h13f});
            model_peer_cfg.error_ranges = peer_cfg.error_ranges;
            uvm_config_db#(ahb_config_t)::set(this, "agent", "cfg", agent_cfg);
            uvm_config_db#(ahb_config_t)::set(this, "peer", "cfg", peer_cfg);
            uvm_config_db#(ahb_config_t)::set(this, "model_peer", "cfg", model_peer_cfg);
            agent      = ahb_agent_t::type_id::create("agent", this);
            peer       = ahb_agent_t::type_id::create("peer", this);
            model_peer = ahb_agent_t::type_id::create("model_peer", this);
            sb         = lb_scoreboard#(ahb_item_t)::type_id::create("sb", this);
            seq        = lb_ahb_check_seq::type_id::create("seq");
            ref_model  = new(peer_cfg.mem);
            ref_model.error_ranges = peer_cfg.error_ranges;
            lb_ahb_stream(n_items, 32'h200, seq.items);
            foreach (seq.items[i]) begin
                seq.want.push_back(ref_model.apply(seq.items[i]));
                sb.expected.push_back(seq.want[i]);
            end
            want_pairs = seq.items.size();
        endfunction

        virtual function void connect_phase(uvm_phase phase);
            peer.mon.ap.connect(sb.imp);
        endfunction

        // Transfers after the checked sequence.
        virtual task finish();
        endtask

        virtual task run_phase(uvm_phase phase);
            phase.raise_objection(this);
            clk_vif.wait_reset_release();
            fork
                forever begin
                    clk_vif.sample_edge();
                    if (vif.hreadyout !== model_vif.hreadyout || vif.htrans !== model_vif.htrans) skew++;
                end
            join_none
            seq.start(agent.sqr);
            finish();
            repeat (2) clk_vif.sample_edge();
            disable fork;
            phase.drop_objection(this);
        endtask

        virtual function void check_phase(uvm_phase phase);
            super.check_phase(phase);
            `uvm_info("LB_STATS", $sformatf("%0d transfers checked against the DUT lane, %0d pairs; the lanes were out of step on %0d clocks",
                                            seq.got.size(), agent.model_cmp.get_pairs(), skew), UVM_NONE)
            if (seq.got.size() != seq.items.size()) begin
                `uvm_error("LB_AHB", $sformatf("%0d responses to %0d transfers", seq.got.size(), seq.items.size()))
            end
            if (seq.reads == 0 || seq.writes == 0 || seq.errors == 0) `uvm_error("LB_AHB", "the sequence missed a read, a write or an error")
            if (agent.model_cmp.get_pairs() != want_pairs) begin
                `uvm_error("LB_PAIRED", $sformatf("model_cmp paired %0d transfers, expected %0d", agent.model_cmp.get_pairs(), want_pairs))
            end
            if (skew == 0) `uvm_error("LB_PAIRED", "the lanes never fell out of step, so per-lane completion went untested")
        endfunction
    endclass : ahb_paired_test

    // The model lane's peer alone has an error range over 'h300, which one
    // more read fetches: one A2C_MODEL_CMP, and the response is the DUT
    // lane's word with OKAY.
    class ahb_paired_mismatch_test extends ahb_paired_test;
        bit [31:0] word;

        `uvm_component_utils(ahb_paired_mismatch_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void build_phase(uvm_phase phase);
            super.build_phase(phase);
            word = $urandom();
            for (int unsigned b = 0; b < 4; b++) peer_cfg.mem.write(32'h300 + b, word[8 * b +: 8]);
            model_peer_cfg.error_ranges.push_back('{lo: 64'h300, hi: 64'h303});
            want_pairs++;
            want_errors = 1;
            want_text.push_back($sformatf("uvm_test_top.agent.model_cmp: pair %0d: DUT ", want_pairs));
        endfunction

        virtual task finish();
            lb_ahb_check_seq read = lb_ahb_check_seq::type_id::create("read");
            ahb_item_t       it   = ahb_item_t::type_id::create("it");
            ahb_item_t       w;
            it.htrans    = AHB_NONSEQ;
            it.hwrite    = 0;
            it.haddr     = 32'h300;
            it.hsize     = 2;
            it.hburst    = AHB_SINGLE;
            it.hprot     = 0;
            it.hmastlock = 0;
            it.hwdata    = 0;
            it.gap       = 0;
            $cast(w, it.clone());
            w.hrdata = word;
            w.hresp  = AHB_OKAY;
            read.items.push_back(it);
            read.want.push_back(w);
            sb.expected.push_back(w);
            read.start(agent.sqr);
            if (read.got.size() != 1) `uvm_error("LB_AHB", "no response to the read of 'h300")
        endtask
    endclass : ahb_paired_mismatch_test

    // Paired mode with the agent as slave: ahb is its DUT lane and ahb_model
    // its model lane, each driven by a master peer. The peers send the same
    // transfers below 'h40, one word of it in an error range, each lane with
    // its own idle clocks before each burst, so either lane may reach a
    // transfer first. The agent serves both lanes from one memory with up
    // to two wait states. A reference applies the transfers once, in order,
    // to a memory with the same fill. The DUT lane must report every
    // transfer as the reference answers it, the model lane the same
    // responses, and the agent's memory must end as the reference does.
    // model_cmp must pair every transfer with no mismatch, and each lane
    // must reach the address phase of some transfers first. The DUT lane
    // applies every transfer, so the model lane must never complete one
    // before it.
    class ahb_paired_slave_test extends lb_paired_base;
        ahb_agent_t              agent;
        ahb_agent_t              peer;
        ahb_agent_t              model_peer;
        ahb_config_t             agent_cfg;
        ahb_vif_t                vif;
        ahb_vif_t                model_vif;
        lb_ahb_ref               ref_model;
        lb_arrivals#(ahb_item_t) arrivals;
        lb_arrivals#(ahb_item_t) model_arrivals;
        lb_ahb_check_seq         seq;
        lb_ahb_check_seq         model_seq;
        ahb_slave_driver#(lb_ahb_word_t, lb_ahb_word_t) slave;
        // The slave's drain settings, applied once its replay log exists.
        int unsigned             drain_quiet = 1000;
        int unsigned             drain_deadline = 2000;
        // Each transfer with the reference's response.
        ahb_item_t               want[$];
        // The sample point that took each address phase on each lane, and
        // the lane that reached it first.
        realtime                 taken_at[2][$];
        int unsigned             led[2];
        bit                      done[2];
        int unsigned             idle;

        `uvm_component_utils(ahb_paired_slave_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        // Edits model_seq and the expectations.
        virtual function void build_streams();
        endfunction

        virtual function void build_phase(uvm_phase phase);
            int unsigned bursts = 0;
            super.build_phase(phase);
            if (!uvm_config_db#(ahb_vif_t)::get(this, "", "ahb", vif)) `uvm_fatal("LB_CFG", "no virtual a2c_ahb_if 'ahb'")
            if (!uvm_config_db#(ahb_vif_t)::get(this, "", "ahb_model", model_vif)) `uvm_fatal("LB_CFG", "no virtual a2c_ahb_if 'ahb_model'")
            agent_cfg = lb_ahb_cfg("agent_cfg", vif, clk_vif, A2C_DST, "ahb");
            agent_cfg.model_vif = model_vif;
            agent_cfg.mem       = ahb_mem_t::type_id::create("slave_mem");
            agent_cfg.mem.fill  = A2C_MEM_FILL_RANDOM;
            agent_cfg.max_wait  = 2;
            agent_cfg.error_ranges.push_back('{lo: 64'h30, hi: 64'h33});
            ref_model = new(agent_cfg.mem);
            ref_model.error_ranges = agent_cfg.error_ranges;
            uvm_config_db#(ahb_config_t)::set(this, "agent", "cfg", agent_cfg);
            uvm_config_db#(ahb_config_t)::set(this, "peer", "cfg", lb_ahb_cfg("peer_cfg", vif, clk_vif, A2C_SRC, "ahb"));
            uvm_config_db#(ahb_config_t)::set(this, "model_peer", "cfg",
                                              lb_ahb_cfg("model_peer_cfg", model_vif, clk_vif, A2C_SRC, "ahb_model"));
            agent          = ahb_agent_t::type_id::create("agent", this);
            peer           = ahb_agent_t::type_id::create("peer", this);
            model_peer     = ahb_agent_t::type_id::create("model_peer", this);
            arrivals       = lb_arrivals#(ahb_item_t)::type_id::create("arrivals", this);
            model_arrivals = lb_arrivals#(ahb_item_t)::type_id::create("model_arrivals", this);
            seq       = lb_ahb_check_seq::type_id::create("seq");
            model_seq = lb_ahb_check_seq::type_id::create("model_seq");
            seq.clk_vif       = clk_vif;
            model_seq.clk_vif = clk_vif;
            model_seq.follow  = arrivals;
            lb_ahb_stream(n_items, 32'h80, seq.items);
            foreach (seq.items[i]) begin
                ahb_item_t m;
                $cast(m, seq.items[i].clone());
                // The model lane's idle clocks run shorter than the DUT
                // lane's for ten bursts and longer for the next ten, so each
                // lane leads in turn.
                if (m.htrans == AHB_NONSEQ) begin
                    seq.items[i].gap = $urandom_range(3, 0);
                    m.gap = ((bursts / 10) % 2 == 0) ? 0 : $urandom_range(5, 4);
                    bursts++;
                end
                model_seq.items.push_back(m);
                want.push_back(ref_model.apply(seq.items[i]));
            end
            build_streams();
        endfunction

        virtual function void connect_phase(uvm_phase phase);
            agent.mon.ap.connect(arrivals.analysis_export);
            agent.model_mon.ap.connect(model_arrivals.analysis_export);
            if (!$cast(slave, agent.drv)) `uvm_fatal("LB_CFG", "the agent's driver is not an ahb_slave_driver")
            slave.replay.drain_quiet_cycles    = drain_quiet;
            slave.replay.drain_deadline_cycles = drain_deadline;
            tracker.logs.push_back(slave.replay);
        endfunction

        protected task record_taken();
            forever begin
                clk_vif.sample_edge();
                if (vif.hready === 1'b1 && vif.hsel === 1'b1 && vif.htrans[1] === 1'b1) taken_at[A2C_DUT_LANE].push_back($realtime);
                if (model_vif.hready === 1'b1 && model_vif.hsel === 1'b1 && model_vif.htrans[1] === 1'b1) begin
                    taken_at[A2C_MODEL_LANE].push_back($realtime);
                end
            end
        endtask

        virtual task run_phase(uvm_phase phase);
            phase.raise_objection(this);
            clk_vif.wait_reset_release();
            fork
                record_taken();
                begin
                    seq.start(peer.sqr);
                    done[A2C_DUT_LANE] = 1;
                end
                begin
                    model_seq.start(model_peer.sqr);
                    done[A2C_MODEL_LANE] = 1;
                end
            join_none
            // A model lane transfer the DUT lane never makes never ends, so
            // after the DUT lane's last transfer the test waits only while
            // the model lane completes a transfer at least once every 50
            // clocks.
            wait (done[A2C_DUT_LANE]);
            while (!done[A2C_MODEL_LANE] && idle < 50) begin
                int unsigned last = model_arrivals.items.size();
                clk_vif.sample_edge();
                idle = (model_arrivals.items.size() == last) ? idle + 1 : 0;
            end
            repeat (2) clk_vif.sample_edge();
            disable fork;
            phase.drop_objection(this);
        endtask

        virtual function void check_phase(uvm_phase phase);
            int unsigned bad_bytes = 0;
            super.check_phase(phase);
            if (arrivals.items.size() != seq.items.size()) begin
                `uvm_error("LB_REPLAY", $sformatf("the DUT lane reported %0d transfers, expected %0d", arrivals.items.size(), seq.items.size()))
            end
            for (int unsigned i = 0; i < arrivals.items.size() && i < want.size(); i++) begin
                if (!arrivals.items[i].compare(want[i])) begin
                    `uvm_error("LB_REPLAY", $sformatf("DUT lane transfer %0d: reported %s, the reference gives %s", i,
                                                      arrivals.items[i].convert2string(), want[i].convert2string()))
                end
            end
            for (int unsigned i = 0; i < model_arrivals.items.size() && i < want.size(); i++) begin
                ahb_item_t got = model_arrivals.items[i];
                if (got.hresp !== want[i].hresp || (!got.hwrite && got.hresp == AHB_OKAY && got.hrdata !== want[i].hrdata)) begin
                    `uvm_error("LB_REPLAY", $sformatf("model lane transfer %0d: reported %s, the reference gives %s", i, got.convert2string(),
                                                      want[i].convert2string()))
                end
            end
            for (int unsigned a = 0; a < 32'h80; a++) begin
                if (ref_model.mem.exists(a) != agent_cfg.mem.exists(a)
                        || (ref_model.mem.exists(a) && ref_model.mem.read(a) !== agent_cfg.mem.read(a))) begin
                    bad_bytes++;
                end
            end
            if (bad_bytes != 0) `uvm_error("LB_REPLAY", $sformatf("the agent's memory differs from the reference in %0d bytes", bad_bytes))
            for (int unsigned i = 0; i < taken_at[A2C_DUT_LANE].size() && i < taken_at[A2C_MODEL_LANE].size(); i++) begin
                if (taken_at[A2C_MODEL_LANE][i] < taken_at[A2C_DUT_LANE][i]) led[A2C_MODEL_LANE]++;
                else if (taken_at[A2C_DUT_LANE][i] < taken_at[A2C_MODEL_LANE][i]) led[A2C_DUT_LANE]++;
            end
            for (int unsigned i = 0; i < arrivals.at.size() && i < model_arrivals.at.size(); i++) begin
                if (model_arrivals.at[i] < arrivals.at[i]) begin
                    `uvm_error("LB_REPLAY", $sformatf("the model lane completed transfer %0d before the DUT lane", i))
                end
            end
            `uvm_info("LB_STATS", $sformatf("%0d pairs; the DUT lane led %0d transfers and the model lane %0d", agent.model_cmp.get_pairs(),
                                            led[A2C_DUT_LANE], led[A2C_MODEL_LANE]), UVM_NONE)
            if (agent.model_cmp.get_pairs() != want_pairs()) begin
                `uvm_error("LB_PAIRED", $sformatf("model_cmp paired %0d transfers, expected %0d", agent.model_cmp.get_pairs(), want_pairs()))
            end
            check_led();
        endfunction

        virtual function int unsigned want_pairs();
            return seq.items.size();
        endfunction

        virtual function void check_led();
            if (led[A2C_DUT_LANE] == 0 || led[A2C_MODEL_LANE] == 0) `uvm_error("LB_PAIRED", "one lane never led, so replay went untested")
        endfunction
    endclass : ahb_paired_slave_test

    // The model lane's peer writes different data in one NONSEQ write of the
    // second half, which it starts only after the DUT lane has completed
    // it: one A2C_MODEL_CMP, and the memory and every read still match the
    // reference.
    class ahb_paired_slave_mismatch_test extends ahb_paired_slave_test;
        `uvm_component_utils(ahb_paired_slave_mismatch_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void build_streams();
            int k = -1;
            for (int unsigned i = seq.items.size() / 2; i < seq.items.size() && k < 0; i++) begin
                if (seq.items[i].htrans == AHB_NONSEQ && seq.items[i].hwrite && want[i].hresp == AHB_OKAY) k = i;
            end
            if (k < 0) `uvm_fatal("LB_RAND", "no NONSEQ write in the second half of the transfers")
            model_seq.items[k].hwdata = ~model_seq.items[k].hwdata;
            model_seq.hold_at = k;
            want_errors = 1;
            want_text.push_back($sformatf("uvm_test_top.agent.model_cmp: pair %0d: DUT ", k + 1));
        endfunction
    endclass : ahb_paired_slave_mismatch_test

    // The model lane's peer sends one read more than the DUT lane's. The DUT
    // lane never records it, so the model lane waits for it until the
    // slave's end-of-test drain gives up: one A2C_REPLAY. The model lane's
    // monitors end the run with the read in its data phase.
    class ahb_paired_slave_extra_test extends ahb_paired_slave_test;
        `uvm_component_utils(ahb_paired_slave_extra_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
            demote_id = "A2C_REPLAY";
        endfunction

        virtual function void build_streams();
            ahb_item_t it = ahb_item_t::type_id::create("it");
            if (!it.randomize() with { htrans == AHB_NONSEQ; hburst == AHB_SINGLE; hwrite == 0; haddr < 32'h30; }) begin
                `uvm_fatal("LB_RAND", "ahb item randomize failed")
            end
            model_seq.items.push_back(it);
            want_errors = 1;
            want_text.push_back($sformatf("uvm_test_top.agent.drv.replay: the model lane waited for transaction %0d, which the DUT lane never recorded",
                                          seq.items.size() + 1));
        endfunction

        virtual function void connect_phase(uvm_phase phase);
            super.connect_phase(phase);
            model_peer.mon.set_report_severity_id_override(UVM_ERROR, "A2C_PROTO", UVM_INFO);
            agent.model_mon.set_report_severity_id_override(UVM_ERROR, "A2C_PROTO", UVM_INFO);
        endfunction
    endclass : ahb_paired_slave_extra_test

    // The test ends as a generated paired-mode test does once its outputs are
    // done: it drops its objection when the DUT lane has completed every
    // transfer, and the drain of the slave's replay log holds the run phase.
    // The model lane's peer starts the last burst 50 clocks after the DUT
    // lane has completed its first transfer, after a quiet window of 20
    // clocks: the model lane must still replay the burst and model_cmp must
    // pair it, with no A2C_REPLAY.
    class ahb_paired_slave_drain_test extends ahb_paired_slave_test;
        int unsigned clocks;
        int unsigned dropped_at;
        int unsigned pending_at_drop;

        `uvm_component_utils(ahb_paired_slave_drain_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void build_streams();
            drain_quiet    = 20;
            drain_deadline = 400;
            for (int i = seq.items.size() - 1; i >= 0; i--) begin
                if (seq.items[i].htrans != AHB_NONSEQ) continue;
                model_seq.hold_at = i;
                break;
            end
            model_seq.hold_clocks = 50;
        endfunction

        // The clock counter runs until the run phase ends.
        virtual task run_phase(uvm_phase phase);
            phase.raise_objection(this);
            clk_vif.wait_reset_release();
            fork
                forever begin
                    clk_vif.sample_edge();
                    clocks++;
                end
                record_taken();
                seq.start(peer.sqr);
                model_seq.start(model_peer.sqr);
            join_none
            while (arrivals.items.size() < seq.items.size()) clk_vif.sample_edge();
            pending_at_drop = slave.replay.pending();
            dropped_at      = clocks;
            phase.drop_objection(this);
        endtask

        virtual function void check_led();
            `uvm_info("LB_STATS", $sformatf("%0d responses unreplayed at the drop; the drain took %0d clocks", pending_at_drop,
                                            clocks - dropped_at), UVM_NONE)
            if (pending_at_drop == 0) begin
                `uvm_error("LB_PAIRED", "the model lane had replayed every response at the drop, so the drain went untested")
            end
            if (model_arrivals.items.size() != seq.items.size()) begin
                `uvm_error("LB_PAIRED", $sformatf("the model lane completed %0d transfers, expected %0d", model_arrivals.items.size(),
                                                  seq.items.size()))
            end
        endfunction
    endclass : ahb_paired_slave_drain_test

    // As ahb_paired_slave_test, with a passive paired-mode agent watching
    // the port: it must build no driver, and its model_cmp must pair what
    // the agent's pairs.
    class ahb_paired_slave_passive_test extends ahb_paired_slave_test;
        ahb_agent_t watcher;

        `uvm_component_utils(ahb_paired_slave_passive_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void build_phase(uvm_phase phase);
            ahb_config_t cfg;
            super.build_phase(phase);
            cfg = lb_ahb_cfg("watcher_cfg", vif, clk_vif, A2C_DST, "ahb");
            cfg.model_vif = model_vif;
            cfg.is_active = UVM_PASSIVE;
            uvm_config_db#(ahb_config_t)::set(this, "watcher", "cfg", cfg);
            watcher = ahb_agent_t::type_id::create("watcher", this);
        endfunction

        virtual function void check_phase(uvm_phase phase);
            super.check_phase(phase);
            if (watcher.drv != null) `uvm_error("LB_PAIRED", "the passive agent built a driver")
            if (agent.model_cmp.get_pairs() == 0 || watcher.model_cmp.get_pairs() != agent.model_cmp.get_pairs()) begin
                `uvm_error("LB_PAIRED", $sformatf("the passive agent's model_cmp paired %0d transfers, the agent's %0d", watcher.model_cmp.get_pairs(),
                                                  agent.model_cmp.get_pairs()))
            end
        endfunction
    endclass : ahb_paired_slave_passive_test

    // What ahb_paired_late_test varies, the lanes' scripts answering
    // transfer late_at late_by clocks late:
    //   - AHB_LB_LATE: the model lane, past the skew bound, so the master
    //     declares it dead;
    //   - AHB_LB_DUT_LATE: the DUT lane, past the skew bound, so the master
    //     declares it dead and the model lane serves the rest;
    //   - AHB_LB_JOINT: both lanes, so neither trails and both die in one
    //     A2C_JOINT_STALL;
    //   - AHB_LB_BOTH_DEAD: the DUT lane, which dies as in AHB_LB_DUT_LATE,
    //     and then the model lane, alone, never answers transfer late_alone
    //     and dies under the lone lane bound. The run ends with its data
    //     phase open;
    //   - AHB_LB_THROTTLE: the model lane, 10 clocks against a model
    //     throttle bound of 5, so one A2C_MODEL_THROTTLE;
    //   - AHB_LB_ON_TIME: no lane, against the default bound, so no report.
    typedef enum {AHB_LB_LATE, AHB_LB_DUT_LATE, AHB_LB_JOINT, AHB_LB_BOTH_DEAD, AHB_LB_THROTTLE, AHB_LB_ON_TIME} ahb_lb_late_e;

    // Paired mode with the agent as master, each lane served by a script
    // that answers every transfer with no wait state, OKAY and read data
    // derived from the transfer's index, except as the variant says. The
    // transfers are INCR4 bursts, writes and reads in turn, with no idle
    // clock. Each response must be the DUT lane's, or the model lane's once
    // the DUT lane is dead, and once both are dead an OKAY with hrdata 0.
    // A dead lane completes the transfer it was late on and the one whose
    // address phase it held, and from then on must drive IDLE with hsel low
    // on every clock, though the live lane's burst goes on.
    class ahb_paired_late_test extends lb_paired_base;
        ahb_lb_late_e      variant = AHB_LB_LATE;
        ahb_agent_t        agent;
        ahb_vif_t          vif[2];
        int unsigned       n_sent = 40;
        int unsigned       late_at = 5;
        int unsigned       late_alone = 13;
        // Just past the skew bound, so a lane that dies of it ends its
        // transfers while the live lane's bursts go on.
        int unsigned       late_by = 70;
        int unsigned       lane_skew = 60;
        int unsigned       joint = 30;
        int unsigned       lone = 30;
        a2c_expected_error throttle_err;
        int unsigned       served[2];
        // Per lane, the clocks seen after its last transfer, and those of
        // them that were not IDLE with hsel low.
        int unsigned       after_last[2];
        int unsigned       not_idle[2];
        lb_ahb_check_seq   seq;

        `uvm_component_utils(ahb_paired_late_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        protected function lb_ahb_word_t answer(int unsigned k);
            return 32'(k * 37 + 11);
        endfunction

        protected function bit dies(a2c_lane_e l);
            case (variant)
                AHB_LB_LATE:     return l == A2C_MODEL_LANE;
                AHB_LB_DUT_LATE: return l == A2C_DUT_LANE;
                AHB_LB_JOINT, AHB_LB_BOTH_DEAD: return 1;
            endcase
            return 0;
        endfunction

        // Whether lane l completes its last transfer and then idles: a dead
        // lane, except the AHB_LB_BOTH_DEAD model lane, which holds the next
        // address phase while its last data phase never ends.
        protected function bit idles_at_end(a2c_lane_e l);
            return dies(l) && !(variant == AHB_LB_BOTH_DEAD && l == A2C_MODEL_LANE);
        endfunction

        // The first transfer that completes at once because both lanes are
        // dead, or n_sent.
        protected function int unsigned none_left_at();
            case (variant)
                AHB_LB_JOINT:     return late_at;
                AHB_LB_BOTH_DEAD: return late_alone;
            endcase
            return n_sent;
        endfunction

        virtual function void build_phase(uvm_phase phase);
            ahb_config_t cfg;
            demote_id = a2c_select_str(variant == AHB_LB_JOINT, "A2C_JOINT_STALL", "A2C_SKEW");
            super.build_phase(phase);
            if (!uvm_config_db#(ahb_vif_t)::get(this, "", "ahb", vif[A2C_DUT_LANE])) `uvm_fatal("LB_CFG", "no virtual a2c_ahb_if 'ahb'")
            if (!uvm_config_db#(ahb_vif_t)::get(this, "", "ahb_model", vif[A2C_MODEL_LANE])) begin
                `uvm_fatal("LB_CFG", "no virtual a2c_ahb_if 'ahb_model'")
            end
            cfg = lb_ahb_cfg("agent_cfg", vif[A2C_DUT_LANE], clk_vif, A2C_SRC, "ahb");
            cfg.model_vif = vif[A2C_MODEL_LANE];
            uvm_config_db#(ahb_config_t)::set(this, "agent", "cfg", cfg);
            agent = ahb_agent_t::type_id::create("agent", this);
            uvm_config_db#(int unsigned)::set(this, "agent.drv", "a2c_lane_skew_cycles", lane_skew);
            if (variant == AHB_LB_JOINT) uvm_config_db#(int unsigned)::set(this, "agent.drv", "a2c_joint_stall_cycles", joint);
            if (variant == AHB_LB_BOTH_DEAD) uvm_config_db#(int unsigned)::set(this, "agent.drv", "a2c_lone_lane_cycles", lone);
            if (variant inside {AHB_LB_THROTTLE, AHB_LB_ON_TIME}) begin
                if (variant == AHB_LB_THROTTLE) late_by = 10;
                uvm_config_db#(int unsigned)::set(this, "agent.drv", "a2c_model_throttle_cycles",
                                                  (variant == AHB_LB_THROTTLE) ? 5 : A2C_MODEL_THROTTLE_CYCLES);
                throttle_err       = a2c_expected_error::type_id::create("throttle_err", this);
                throttle_err.id    = "A2C_MODEL_THROTTLE";
                throttle_err.count = (variant == AHB_LB_THROTTLE);
                throttle_err.text  = "ahb: the master has held its next transfer back for the model lane for 5 clocks";
            end
            seq = lb_ahb_check_seq::type_id::create("seq");
            for (int unsigned i = 0; i < n_sent; i++) begin
                ahb_item_t it = ahb_item_t::type_id::create("it");
                ahb_item_t w;
                it.htrans    = (i % 4 == 0) ? AHB_NONSEQ : AHB_SEQ;
                it.hwrite    = ((i / 4) % 2 == 0);
                it.haddr     = 4 * i;
                it.hsize     = 2;
                it.hburst    = AHB_INCR4;
                it.hprot     = 0;
                it.hmastlock = 0;
                it.hwdata    = 3 * i;
                it.gap       = 0;
                $cast(w, it.clone());
                w.hrdata = (it.hwrite || i >= none_left_at()) ? '0 : answer(i);
                w.hresp  = AHB_OKAY;
                seq.items.push_back(it);
                seq.want.push_back(w);
            end
            case (variant)
                AHB_LB_LATE: begin
                    want_errors = 1;
                    want_text.push_back("ahb: the model lane has not completed the transfer of ");
                end
                AHB_LB_DUT_LATE: begin
                    want_errors = 1;
                    want_text.push_back("ahb: the DUT lane has not completed the transfer of ");
                    want_text.push_back("The model lane serves every transfer from now on.");
                end
                AHB_LB_JOINT: begin
                    want_errors = 1;
                    want_text.push_back($sformatf("ahb: no port has made a handshake on any lane for %0d of this port's clocks", joint));
                end
                AHB_LB_BOTH_DEAD: begin
                    want_errors = 2;
                    want_text.push_back("ahb: the DUT lane has not completed the transfer of ");
                    want_text.push_back($sformatf("ahb: the model lane, alone since the DUT lane died, has completed nothing for %0d clocks", lone));
                    want_text.push_back("No lane is left, so every open and later transfer completes at once with OKAY, a read with hrdata 0.");
                end
                default: ;
            endcase
        endfunction

        protected function int unsigned delay(a2c_lane_e l, int unsigned k);
            case (variant)
                AHB_LB_LATE, AHB_LB_THROTTLE: return (l == A2C_MODEL_LANE && k == late_at) ? late_by : 0;
                AHB_LB_DUT_LATE:              return (l == A2C_DUT_LANE && k == late_at) ? late_by : 0;
                AHB_LB_JOINT:                 return (k == late_at) ? late_by : 0;
                AHB_LB_BOTH_DEAD: begin
                    if (l == A2C_DUT_LANE && k == late_at) return late_by;
                    if (l == A2C_MODEL_LANE && k == late_alone) return 32'hffff_ffff;
                end
            endcase
            return 0;
        endfunction

        // Lane l's subordinate: the transfer whose address phase the last
        // clock took, on the master's hready, gets its wait states, then OKAY
        // with its read data.
        protected task serve(a2c_lane_e l);
            bit          in_data;
            int unsigned k;
            int unsigned waited;
            vif[l].hreadyout <= 1'b1;
            vif[l].hresp  <= 1'b0;
            vif[l].hrdata <= '0;
            clk_vif.wait_reset_release();
            forever begin
                clk_vif.sample_edge();
                if (vif[l].hready === 1'b1) begin
                    if (in_data) served[l]++;
                    in_data = vif[l].hsel === 1'b1 && vif[l].htrans[1] === 1'b1;
                    k       = served[l];
                    waited  = 0;
                end
                if (served[l] >= want_served(l) && idles_at_end(l)) begin
                    after_last[l]++;
                    if (vif[l].hsel !== 1'b0 || vif[l].htrans !== AHB_IDLE) not_idle[l]++;
                end
                clk_vif.drive_edge();
                if (in_data && waited < delay(l, k)) begin
                    vif[l].hreadyout <= 1'b0;
                    waited++;
                end else begin
                    vif[l].hreadyout <= 1'b1;
                    vif[l].hrdata <= in_data ? answer(k) : '0;
                end
            end
        endtask

        protected function int unsigned want_served(a2c_lane_e l);
            case (variant)
                AHB_LB_LATE:      return (l == A2C_MODEL_LANE) ? late_at + 2 : n_sent;
                AHB_LB_DUT_LATE:  return (l == A2C_DUT_LANE) ? late_at + 2 : n_sent;
                AHB_LB_JOINT:     return late_at + 2;
                AHB_LB_BOTH_DEAD: return (l == A2C_DUT_LANE) ? late_at + 2 : late_alone;
            endcase
            return n_sent;
        endfunction

        virtual task run_phase(uvm_phase phase);
            int unsigned clocks;
            phase.raise_objection(this);
            fork
                serve(A2C_DUT_LANE);
                serve(A2C_MODEL_LANE);
            join_none
            clk_vif.wait_reset_release();
            seq.start(agent.sqr);
            while ((served[A2C_DUT_LANE] < want_served(A2C_DUT_LANE) || served[A2C_MODEL_LANE] < want_served(A2C_MODEL_LANE))
                   && clocks < 1000) begin
                clk_vif.sample_edge();
                clocks++;
            end
            repeat (10) clk_vif.sample_edge();
            phase.drop_objection(this);
        endtask

        virtual function void check_phase(uvm_phase phase);
            ahb_master_driver#(lb_ahb_word_t, lb_ahb_word_t) master;
            super.check_phase(phase);
            if (!$cast(master, agent.drv)) `uvm_fatal("LB_CFG", "the agent's driver is not an ahb_master_driver")
            `uvm_info("LB_STATS", $sformatf("the lanes made %0d and %0d transfers; the master held the next transfer for the model lane on %0d clocks, at most %0d in a row",
                                            served[A2C_DUT_LANE], served[A2C_MODEL_LANE], master.wd.throttled, master.wd.throttled_max),
                      UVM_NONE)
            for (int l = 0; l < 2; l++) begin
                a2c_lane_e lane = a2c_lane_e'(l);
                if (served[l] != want_served(lane)) begin
                    `uvm_error("LB_PAIRED", $sformatf("the %s lane made %0d transfers, expected %0d", a2c_lane_name(lane), served[l],
                                                      want_served(lane)))
                end
                if (master.wd.dead[l] != dies(lane)) begin
                    `uvm_error("LB_PAIRED", $sformatf("the %s lane is %s", a2c_lane_name(lane), a2c_select_str(master.wd.dead[l], "dead", "live")))
                end
                if (idles_at_end(lane) && after_last[l] == 0) begin
                    `uvm_error("LB_PAIRED", $sformatf("no clock after the dead %s lane's last transfer, so its pins went unchecked", a2c_lane_name(lane)))
                end
                if (not_idle[l] != 0) begin
                    `uvm_error("LB_PAIRED", $sformatf("the dead %s lane drove other than IDLE with hsel low on %0d of the %0d clocks after its last transfer",
                                                      a2c_lane_name(lane), not_idle[l], after_last[l]))
                end
            end
            if (seq.got.size() != n_sent) `uvm_error("LB_AHB", $sformatf("%0d responses to %0d transfers", seq.got.size(), n_sent))
            // From the clock that ends the DUT lane's data phase of the
            // transfer after the late one to the clock the model lane takes
            // its address phase.
            if (variant == AHB_LB_THROTTLE && (master.wd.throttled != late_by || master.wd.throttled_max != late_by)) begin
                `uvm_error("LB_PAIRED", $sformatf("the master held the next transfer for the model lane on %0d clocks, at most %0d in a row, expected %0d",
                                                  master.wd.throttled, master.wd.throttled_max, late_by))
            end
            if (variant == AHB_LB_ON_TIME && master.wd.throttled != 0) begin
                `uvm_error("LB_PAIRED", $sformatf("the master held the next transfer for the model lane on %0d clocks", master.wd.throttled))
            end
        endfunction
    endclass : ahb_paired_late_test

    class ahb_paired_dut_late_test extends ahb_paired_late_test;
        `uvm_component_utils(ahb_paired_dut_late_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
            variant = AHB_LB_DUT_LATE;
        endfunction
    endclass : ahb_paired_dut_late_test

    class ahb_paired_joint_test extends ahb_paired_late_test;
        `uvm_component_utils(ahb_paired_joint_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
            variant = AHB_LB_JOINT;
        endfunction
    endclass : ahb_paired_joint_test

    class ahb_paired_both_dead_test extends ahb_paired_late_test;
        `uvm_component_utils(ahb_paired_both_dead_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
            variant = AHB_LB_BOTH_DEAD;
        endfunction
    endclass : ahb_paired_both_dead_test

    class ahb_paired_throttle_test extends ahb_paired_late_test;
        `uvm_component_utils(ahb_paired_throttle_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
            variant = AHB_LB_THROTTLE;
        endfunction
    endclass : ahb_paired_throttle_test

    class ahb_paired_on_time_test extends ahb_paired_late_test;
        `uvm_component_utils(ahb_paired_on_time_test)

        function new(string name, uvm_component parent);
            super.new(name, parent);
            variant = AHB_LB_ON_TIME;
        endfunction
    endclass : ahb_paired_on_time_test
