`include "a2c_if_names.svh"
`ifndef AHB_UVM_PKG_SV
`define AHB_UVM_PKG_SV

`timescale 1ns/1ps

// UVM agent for a2c_ahb_if, AMBA AHB-Lite: a master driver for the A2C_SRC role,
// a slave driver for the A2C_DST role, a monitor and a comparator. AMBA 5
// calls the two sides Manager and Subordinate. The type parameters and their
// defaults are the interface's. Pin timing follows a2c_clk_if: drive at
// drive_edge(), sample at sample_edge().
//
// One item is one transfer: its address phase, HWDATA on a write, and the
// response, HRDATA on a read and HRESP. A burst is a NONSEQ item followed by
// its SEQ items; ahb_base_seq::next_beat() builds the next one. The master
// pipelines the phases: an item's address phase goes on the pins at the
// drive point after the edge that took the one before, during that one's
// data phase, so back-to-back transfers move one per clock. It calls
// item_done() when the address phase is taken and returns the response with
// put_response() when the data phase ends, so a sequence extends
// ahb_base_seq to receive the responses. HWDATA is driven from the drive
// point that starts a write's data phase and held until HREADY ends it. An
// item's gap is the clocks of IDLE or BUSY before its address phase. Between
// transfers the master drives BUSY, with the next beat's address and the
// burst's control, inside a fixed-length burst with beats left and inside an
// undefined-length INCR burst while it holds an item, and IDLE with hsel low
// otherwise, which ends an INCR burst.
//
// HMASTLOCK is set per item. A locked item holds the lock through the BUSY and
// IDLE cycles after it until the next unlocked item, unless it sets
// unlock_after: the cycles after it are then unlocked, and the next locked item
// starts a new locked sequence. The bus stays locked until a cycle with
// HMASTLOCK low and HREADY high, so if no such cycle came between, the master
// puts one unlocked IDLE before that item. BUSY carries its burst's lock, and
// a release ends an INCR burst with IDLE. ahb_dst_bfm drives a model's
// hmastLock() and hmastUnlock() the same way. A burst's beats share one lock,
// so the master refuses, with an A2C_CFG error, a SEQ whose hmastlock differs
// from its burst's, a SEQ after a beat that set unlock_after, and
// unlock_after on a locked beat with beats of its burst left. It drives no
// part of a refused item and returns it with hresp ERROR.
//
// The slave serves cfg.mem, an a2c_mem_model of bytes at byte addresses,
// with 0 to cfg.max_wait wait states per transfer. A narrow transfer uses
// the byte lanes its address selects, little-endian, on a bus that is a
// power-of-two number of bytes; on any other bus every transfer is full
// width. A transfer in cfg.error_ranges gets the two-cycle ERROR response,
// leaves cfg.mem untouched and reads 0. IDLE and BUSY get a zero-wait OKAY.
// The slave takes HWDATA at the sample point of the data phase's last
// clock.
//
// Departures from common AHB UVM practice, each with its reason:
//   - The item is one transfer, not one burst. The SystemC channel, its BFMs
//     and the tandem tee carry one transfer per call, so the item matches
//     what the model sends and receives, and paired mode compares the two
//     lanes transfer by transfer.
//   - hsel and the subordinate's hready input are pins of the manager side,
//     driven by the master and checked by the monitor. a2c_ahb_if is a
//     point-to-point link with no decoder or response mux, so the master
//     drives hready = hreadyout, and the monitor reports an hready that
//     differs from hreadyout.
//   - The master never cancels the rest of a burst after an ERROR response,
//     which AHB-Lite allows but does not require. ahb_dst_bfm never cancels
//     either, and the agent drives what the model's BFM drives, so the two
//     lanes of paired mode see the same transfers. The monitor accepts a
//     cancel from a design.
//   - The slave answers ERROR only for cfg.error_ranges and has no RETRY or
//     SPLIT, which AHB-Lite does not have.
//   - unlock_after, the item's mark for the last transfer of a locked
//     sequence, has no pin of its own. The monitor cannot tell it from the
//     pins at the transfer, since the release shows only in the cycles after
//     it, so the monitor leaves it 0 and do_compare() ignores it. A SystemC
//     model marks the same point with hmastUnlock().
//   - ahb is a register bus in a2c, but the agent has no ahb_reg_adapter,
//     so hasUvm cannot drive a register model over it.
//
// Paired mode. With cfg.model_vif set the agent drives the model DUT's pin
// set beside the DUT's and monitors it with model_mon, and model_cmp
// compares the transfers the two lanes report, in order: the address phase,
// HWDATA on a write, HRESP, and HRDATA on a read answered OKAY. The master
// puts each item's address phase on both lanes at one drive point. Each
// lane's phases advance on its own HREADY, and a lane that has taken the
// address phase drives BUSY or IDLE until the other lane has taken it too;
// then the next item goes out on both. A transfer's response returns once
// both lanes have ended its data phase, with the DUT lane's HRDATA and
// HRESP. A lane that trails the other by lane_skew_cycles clocks, or stalls,
// is declared dead as for the AXI masters (a2c_lane_watchdog), and the
// other lane serves the sequence alone. A dead lane ends the transfers it
// holds and then drives IDLE, though the other lane's burst goes on. The
// slave serves both lanes from the one cfg.mem. The DUT lane applies each
// transfer and records its response and wait states, and the model lane's
// transfer n gets that response after the same wait states and writes
// nothing; a model lane that reaches transfer n first holds HREADY low
// until the DUT lane has taken it. The replay log holds the end of the run phase while the model lane
// catches up (a2c_replay_drain). What the DUT produces that is not compared:
//   DUT ahb dst port, A2C_SRC master: wait states and their timing
//   DUT ahb src port, A2C_DST slave: IDLE and BUSY cycles and their timing
package ahb_uvm_pkg;

    import uvm_pkg::*;
    `include "uvm_macros.svh"
    import a2c_uvm_pkg::*;

    // The HTRANS, HBURST and HRESP encodings of AMBA AHB-Lite.
    typedef enum bit [1:0] {AHB_IDLE = 2'b00, AHB_BUSY = 2'b01, AHB_NONSEQ = 2'b10, AHB_SEQ = 2'b11} ahb_trans_e;
    typedef enum bit [2:0] {AHB_SINGLE = 3'd0, AHB_INCR = 3'd1, AHB_WRAP4 = 3'd2, AHB_INCR4 = 3'd3, AHB_WRAP8 = 3'd4,
                            AHB_INCR8 = 3'd5, AHB_WRAP16 = 3'd6, AHB_INCR16 = 3'd7} ahb_burst_e;
    typedef enum bit {AHB_OKAY = 1'b0, AHB_ERROR = 1'b1} ahb_resp_e;

    // The beats of a burst type; 0 for INCR, whose length is undefined.
    function automatic int unsigned ahb_burst_beats(ahb_burst_e burst);
        case (burst)
            AHB_SINGLE: return 1;
            AHB_INCR: return 0;
            AHB_WRAP4, AHB_INCR4: return 4;
            AHB_WRAP8, AHB_INCR8: return 8;
            default: return 16;
        endcase
    endfunction

    function automatic bit ahb_is_wrap(ahb_burst_e burst);
        return burst inside {AHB_WRAP4, AHB_WRAP8, AHB_WRAP16};
    endfunction

    // The address of the beat after addr: a wrapping burst stays within its
    // window of beats << size bytes, any other burst increments.
    function automatic bit [63:0] ahb_next_addr(bit [63:0] addr, bit [2:0] size, ahb_burst_e burst);
        bit [63:0] next = addr + (64'd1 << size);
        bit [63:0] span;
        if (!ahb_is_wrap(burst)) return next;
        span = 64'(ahb_burst_beats(burst)) << size;
        return (addr & ~(span - 1)) | (next & (span - 1));
    endfunction

    // An inclusive range of byte addresses.
    typedef struct {
        bit [63:0] lo;
        bit [63:0] hi;
    } ahb_addr_range_t;

    // The slave's memory: one byte per byte address.
    typedef a2c_mem_model #(bit [7:0]) ahb_mem_t;

    class ahb_item #(type addr_t = logic [31:0], type data_t = logic [31:0]) extends uvm_sequence_item;
        localparam int unsigned ADDR_W     = $bits(addr_t);
        localparam int unsigned DATA_W     = $bits(data_t);
        localparam int unsigned DATA_BYTES = (DATA_W + 7) / 8;
        // hsize of a full-width transfer.
        localparam int unsigned FULL_SIZE  = $clog2(DATA_BYTES);
        // Narrow transfers need a bus of a power-of-two number of whole bytes.
        localparam bit          BYTE_LANES = (DATA_W % 8 == 0) && (DATA_BYTES == (1 << FULL_SIZE));

        // The address phase.
        rand bit [ADDR_W-1:0] haddr;
        rand ahb_trans_e      htrans;
        rand bit              hwrite;
        rand bit [2:0]        hsize;
        rand ahb_burst_e      hburst;
        rand bit [3:0]        hprot;
        rand bit              hmastlock;
        // src role, with hmastlock: this transfer ends its locked sequence,
        // so the cycles after it are unlocked.
        rand bit              unlock_after;
        constraint c_unlock_after { soft unlock_after == 0; }
        // A write's data.
        rand logic [DATA_W-1:0] hwdata;
        // The response, filled by the driver and the monitor: a read's data
        // and HRESP.
        logic [DATA_W-1:0]    hrdata;
        ahb_resp_e            hresp;
        // src role: clocks of IDLE or BUSY the master drives before this
        // address phase.
        rand int unsigned     gap;
        constraint c_gap { soft gap == 0; }

        // A transfer the master can put on the bus. A burst's SEQ beats come
        // from ahb_base_seq::next_beat(), so a randomized item is a NONSEQ
        // SINGLE unless a constraint says otherwise. No burst crosses a 1KB
        // boundary.
        constraint c_ahb {
            solve hburst before haddr;
            solve hsize before haddr;
            htrans inside {AHB_NONSEQ, AHB_SEQ};
            soft htrans == AHB_NONSEQ;
            soft hburst == AHB_SINGLE;
            hsize <= FULL_SIZE;
            !BYTE_LANES -> hsize == FULL_SIZE;
            (64'(haddr) & ((64'd1 << hsize) - 1)) == 0;
            hburst == AHB_INCR4 -> (64'(haddr) % 1024) + (64'd4 << hsize) <= 1024;
            hburst == AHB_INCR8 -> (64'(haddr) % 1024) + (64'd8 << hsize) <= 1024;
            hburst == AHB_INCR16 -> (64'(haddr) % 1024) + (64'd16 << hsize) <= 1024;
            hburst == AHB_WRAP4 -> (64'd4 << hsize) <= 1024;
            hburst == AHB_WRAP8 -> (64'd8 << hsize) <= 1024;
            hburst == AHB_WRAP16 -> (64'd16 << hsize) <= 1024;
        }

        `uvm_object_param_utils(ahb_item#(addr_t, data_t))

        function new(string name = "ahb_item");
            super.new(name);
            hresp = AHB_OKAY;
        endfunction

        virtual function void do_copy(uvm_object rhs);
            ahb_item#(addr_t, data_t) rhs_;
            super.do_copy(rhs);
            $cast(rhs_, rhs);
            haddr     = rhs_.haddr;
            htrans    = rhs_.htrans;
            hwrite    = rhs_.hwrite;
            hsize     = rhs_.hsize;
            hburst    = rhs_.hburst;
            hprot     = rhs_.hprot;
            hmastlock = rhs_.hmastlock;
            unlock_after = rhs_.unlock_after;
            hwdata    = rhs_.hwdata;
            hrdata    = rhs_.hrdata;
            hresp     = rhs_.hresp;
            gap       = rhs_.gap;
        endfunction

        // gap is stimulus timing, not payload, and the monitor cannot rebuild
        // unlock_after from the pins. hwdata counts on a write only, and
        // hrdata on a read answered OKAY only, as a read's data is undefined
        // on ERROR.
        virtual function bit do_compare(uvm_object rhs, uvm_comparer comparer);
            ahb_item#(addr_t, data_t) rhs_;
            bit same = 1;
            if (!$cast(rhs_, rhs)) return 0;
            // Every field that differs is passed to comparer, whose
            // miscompares string then names it.
            if (haddr !== rhs_.haddr) same = a2c_field_differs(comparer, "haddr", haddr, rhs_.haddr, ADDR_W);
            if (htrans !== rhs_.htrans) same = a2c_field_differs(comparer, "htrans", htrans, rhs_.htrans, 2);
            if (hwrite !== rhs_.hwrite) same = a2c_field_differs(comparer, "hwrite", hwrite, rhs_.hwrite, 1);
            if (hsize !== rhs_.hsize) same = a2c_field_differs(comparer, "hsize", hsize, rhs_.hsize, 3);
            if (hburst !== rhs_.hburst) same = a2c_field_differs(comparer, "hburst", hburst, rhs_.hburst, 3);
            if (hprot !== rhs_.hprot) same = a2c_field_differs(comparer, "hprot", hprot, rhs_.hprot, 4);
            if (hmastlock !== rhs_.hmastlock) same = a2c_field_differs(comparer, "hmastlock", hmastlock, rhs_.hmastlock, 1);
            if (hresp !== rhs_.hresp) same = a2c_field_differs(comparer, "hresp", hresp, rhs_.hresp, 1);
            if (hwrite && rhs_.hwrite && hwdata !== rhs_.hwdata) same = a2c_field_differs(comparer, "hwdata", hwdata, rhs_.hwdata, DATA_W);
            if (!hwrite && !rhs_.hwrite && hresp == AHB_OKAY && rhs_.hresp == AHB_OKAY && hrdata !== rhs_.hrdata) begin
                same = a2c_field_differs(comparer, "hrdata", hrdata, rhs_.hrdata, DATA_W);
            end
            return super.do_compare(rhs, comparer) && same;
        endfunction

        virtual function string convert2string();
            return $sformatf("%s %s haddr=0x%0h hsize=%0d hburst=%s hprot=0x%0h hmastlock=%0d %s=0x%0h hresp=%s",
                             htrans.name(), a2c_access_name(hwrite), haddr, hsize, hburst.name(), hprot, hmastlock,
                             a2c_select_str(hwrite, "hwdata", "hrdata"), hwrite ? hwdata : hrdata, hresp.name());
        endfunction
    endclass : ahb_item

    class ahb_config #(type addr_t = logic [31:0], type data_t = logic [31:0])
        extends a2c_agent_config #(virtual `A2C_IF(ahb) #(.addr_t(addr_t), .data_t(data_t)));
        // A2C_DST role. Byte k of a transfer is the byte at haddr + k in mem,
        // which the agent creates when the test leaves it null. Each transfer
        // gets 0 to max_wait wait states, drawn per transfer. A transfer whose
        // haddr falls in an error range gets ERROR and leaves mem untouched.
        ahb_mem_t         mem;
        rand int unsigned max_wait = 0;
        ahb_addr_range_t  error_ranges[$];

        constraint c_default { soft max_wait == 0; }

        `uvm_object_param_utils(ahb_config#(addr_t, data_t))

        function new(string name = "ahb_config");
            super.new(name);
        endfunction
    endclass : ahb_config

    // The sequence an A2C_SRC test extends. Each transfer's response arrives
    // when its data phase ends, after item_done(), as a response the driver
    // routes back through the sequencer; use_response_handler keeps those
    // responses out of the sequence's response queue, which would otherwise
    // overflow. send() counts the transfers, transfer_done() sees each
    // response, and wait_for_transfers() holds body() until every transfer
    // has returned, since a response to a sequence that has ended is
    // dropped.
    class ahb_base_seq #(type addr_t = logic [31:0], type data_t = logic [31:0])
        extends uvm_sequence #(ahb_item#(addr_t, data_t));
        typedef ahb_item#(addr_t, data_t) item_t;

        protected int unsigned sent;
        protected int unsigned returned;

        `uvm_object_param_utils(ahb_base_seq#(addr_t, data_t))

        function new(string name = "ahb_base_seq");
            super.new(name);
            use_response_handler(1);
        endfunction

        task send(item_t it);
            start_item(it);
            finish_item(it);
            sent++;
        endtask

        task wait_for_transfers();
            wait (returned >= sent);
        endtask

        // Called once per transfer, with the request's fields and the
        // response.
        virtual function void transfer_done(item_t rsp);
        endfunction

        virtual function void response_handler(uvm_sequence_item response);
            item_t rsp;
            $cast(rsp, response);
            returned++;
            transfer_done(rsp);
        endfunction

        // The SEQ beat after prev in prev's burst, with the same control and
        // random hwdata. An incrementing burst cannot cross a 1KB boundary,
        // so a beat that would start a new 1KB block is a NONSEQ, starting a
        // new burst there.
        function item_t next_beat(item_t prev, string name = "beat");
            item_t     it   = item_t::type_id::create(name);
            bit [63:0] addr = ahb_next_addr(64'(prev.haddr), prev.hsize, prev.hburst);
            it.htrans    = (!ahb_is_wrap(prev.hburst) && addr[9:0] == 10'd0) ? AHB_NONSEQ : AHB_SEQ;
            it.haddr     = addr;
            it.hwrite    = prev.hwrite;
            it.hsize     = prev.hsize;
            it.hburst    = prev.hburst;
            it.hprot     = prev.hprot;
            it.hmastlock = prev.hmastlock;
            // Xcelium's scope randomize takes only a simple identifier.
            begin
                logic [item_t::DATA_W-1:0] wdata;
                void'(std::randomize(wdata));
                it.hwdata = wdata;
            end
            it.gap       = 0;
            return it;
        endfunction
    endclass : ahb_base_seq

    typedef class ahb_monitor;

    // One transfer the master took from the sequence: the response it
    // returns, and per lane whether the lane still owes the data phase and
    // what its data phase returned.
    class ahb_open #(type addr_t = logic [31:0], type data_t = logic [31:0]);
        ahb_item#(addr_t, data_t) rsp;
        bit                       owed[2];
        bit                       ended[2];
        logic [$bits(data_t)-1:0] hrdata[2];
        bit                       hresp[2];
    endclass : ahb_open

    // Each lane's done counts a transfer at the sample point that ends its
    // data phase.
    class ahb_master_driver #(type addr_t = logic [31:0], type data_t = logic [31:0])
        extends a2c_lane_driver #(ahb_item#(addr_t, data_t), virtual `A2C_IF(ahb) #(.addr_t(addr_t), .data_t(data_t)),
                                  ahb_config#(addr_t, data_t));
        typedef ahb_item#(addr_t, data_t) item_t;
        localparam int unsigned ADDR_W = $bits(addr_t);

        typedef ahb_open#(addr_t, data_t) open_t;

        // The transfers taken from the sequence and not yet returned, in
        // order.
        protected open_t     opens[$];
        // The held item's transfer, from the drive point it is taken to the
        // one that puts it on the pins, and whether it is on them.
        protected open_t     cur;
        protected bit        driven;
        protected int unsigned gap_left;
        // Per lane: the transfer whose address phase is on the pins, not yet
        // taken, and the transfer in its data phase.
        protected open_t     ap[2];
        protected open_t     dp[2];
        // The burst of the last transfer driven: its control, the beats it
        // has left (-1 for an INCR burst, which can always go on), and the
        // address of its next beat.
        protected item_t     burst;
        protected int        beats_left;
        protected bit [63:0] next_addr;
        // HMASTLOCK of the IDLE cycles, and per lane HMASTLOCK as driven in
        // this clock and in the last clock HREADY ended.
        protected bit        lock_idle;
        protected bit        lock_drv[2];
        protected bit        last_locked[2];

        `uvm_component_param_utils(ahb_master_driver#(addr_t, data_t))

        function new(string name, uvm_component parent);
            super.new(name, parent);
            unit      = "transfer";
            none_left = "every open and later transfer completes at once with OKAY, a read with hrdata 0";
        endfunction

        virtual function void build_phase(uvm_phase phase);
            super.build_phase(phase);
            burst = item_t::type_id::create("burst");
        endfunction

        // A transfer in flight at a mid-run reset returns with ERROR, so a
        // sequence that waits for its response goes on and sees it failed.
        virtual function void on_reset();
            super.on_reset();
            foreach (opens[i]) begin
                opens[i].rsp.hresp = AHB_ERROR;
                seq_item_port.put_response(opens[i].rsp);
            end
            opens.delete();
            ap         = '{null, null};
            dp         = '{null, null};
            cur        = null;
            driven     = 0;
            beats_left = 0;
            // The pins start the next run unlocked.
            burst.hmastlock = 0;
            lock_idle   = 0;
            last_locked = '{0, 0};
        endfunction

        protected function void idle_pins(int l);
            lane[l].hsel      <= 1'b0;
            lane[l].haddr     <= '0;
            lane[l].htrans    <= AHB_IDLE;
            lane[l].hwrite    <= 1'b0;
            lane[l].hsize     <= '0;
            lane[l].hburst    <= '0;
            lane[l].hprot     <= '0;
            lane[l].hmastlock <= lock_idle;
            lock_drv[l]       = lock_idle;
        endfunction

        // BUSY inside a burst that goes on, IDLE otherwise. An INCR burst
        // goes on while the driver holds an item, which may be its next beat,
        // and an IDLE ends it. beats_left follows the live lanes' burst, so a
        // dead lane, which gets no new transfer, always idles.
        protected function void fill(int l);
            if (beats_left < 0 && lock_idle != burst.hmastlock) beats_left = 0;
            if (!wd.dead[l] && (beats_left > 0 || (beats_left < 0 && holding))) begin
                lane[l].hsel      <= 1'b1;
                lane[l].haddr     <= addr_t'(next_addr[ADDR_W-1:0]);
                lane[l].htrans    <= AHB_BUSY;
                lane[l].hwrite    <= burst.hwrite;
                lane[l].hsize     <= burst.hsize;
                lane[l].hburst    <= burst.hburst;
                lane[l].hprot     <= burst.hprot;
                lane[l].hmastlock <= burst.hmastlock;
                lock_drv[l]       = burst.hmastlock;
            end else begin
                idle_pins(l);
                if (!holding) beats_left = 0;
            end
        endfunction

        protected function void drive_transfer(int l, item_t it);
            lane[l].hsel      <= 1'b1;
            lane[l].haddr     <= addr_t'(it.haddr);
            lane[l].htrans    <= it.htrans;
            lane[l].hwrite    <= it.hwrite;
            lane[l].hsize     <= it.hsize;
            lane[l].hburst    <= it.hburst;
            lane[l].hprot     <= it.hprot;
            lane[l].hmastlock <= it.hmastlock;
            lock_drv[l]       = it.hmastlock;
        endfunction

        // A locked item that starts a new sequence while a live lane's last
        // clock was locked would join the sequence before it.
        protected function bit unlock_first(item_t it);
            if (it.htrans != AHB_NONSEQ || !it.hmastlock || lock_idle) return 0;
            for (int l = 0; l < lanes; l++) begin
                if (!wd.dead[l] && last_locked[l]) return 1;
            end
            return 0;
        endfunction

        // The beats its burst has left once it is driven, as note_burst()
        // keeps them.
        protected function int beats_after(item_t it);
            int        n    = beats_left;
            bit [63:0] next = ahb_next_addr(64'(it.haddr), it.hsize, it.hburst);
            if (it.htrans == AHB_NONSEQ) n = (it.hburst == AHB_INCR) ? -1 : int'(ahb_burst_beats(it.hburst)) - 1;
            else if (n > 0) n--;
            // An incrementing burst never crosses a 1KB boundary.
            if (!ahb_is_wrap(it.hburst) && next[9:0] == 10'd0) n = 0;
            return n;
        endfunction

        // Keeps the burst state of the transfer just driven, as the monitor
        // and ahb_dst_bfm track it.
        protected function void note_burst(item_t it);
            beats_left = beats_after(it);
            burst.copy(it);
            next_addr = ahb_next_addr(64'(it.haddr), it.hsize, it.hburst);
        endfunction

        // AHB-Lite keeps a SEQ's control identical to the beat before it, and
        // HMASTLOCK has control timing, so a burst's beats share one lock and
        // a locked sequence can end only after a burst's last beat. Returns
        // why the item breaks that, or "".
        protected function string lock_refusal(item_t it);
            if (it.htrans == AHB_SEQ && it.hmastlock != burst.hmastlock) return "changes hmastlock inside its burst";
            if (it.htrans == AHB_SEQ && lock_idle != burst.hmastlock) return "follows a beat that set unlock_after";
            if (it.hmastlock && it.unlock_after && beats_after(it) > 0) begin
                return "sets unlock_after on a beat that is not the last of its burst";
            end
            return "";
        endfunction

        protected function open_t new_open(item_t it);
            open_t o = new();
            o.rsp = item_t::type_id::create("rsp");
            o.rsp.copy(it);
            o.rsp.set_id_info(it);
            o.rsp.hrdata = '0;
            o.rsp.hresp  = AHB_OKAY;
            return o;
        endfunction

        // Returns the transfers no live lane still owes, in order, with the
        // DUT lane's response, or the model lane's once the DUT lane is dead.
        protected function void return_settled();
            while (opens.size() > 0 && opens[0] != cur && !opens[0].owed[A2C_DUT_LANE] && !opens[0].owed[A2C_MODEL_LANE]) begin
                open_t o = opens.pop_front();
                int    l = o.ended[A2C_DUT_LANE] ? A2C_DUT_LANE : A2C_MODEL_LANE;
                if (o.ended[l]) begin
                    if (!o.rsp.hwrite) o.rsp.hrdata = o.hrdata[l];
                    o.rsp.hresp = ahb_resp_e'(o.hresp[l]);
                end
                seq_item_port.put_response(o.rsp);
            end
        endfunction

        // A dead lane owes nothing more.
        protected function void release_lanes();
            for (int l = 0; l < lanes; l++) begin
                if (!wd.dead[l]) continue;
                foreach (opens[i]) opens[i].owed[l] = 0;
            end
        endfunction

        // Each loop iteration starts at a drive point. A dead lane keeps an
        // address phase it had raised until HREADY takes it, ends its data
        // phase, and then drives IDLE.
        protected virtual task run_src();
            bit took[2];
            bit pending[2];
            bit outstanding;
            for (int l = 0; l < lanes; l++) begin
                idle_pins(l);
                lane[l].hwdata <= '0;
                // The point-to-point link returns hreadyout on hready.
                fork
                    automatic int k = l;
                    forever begin
                        lane[k].hready = lane[k].hreadyout;
                        @(lane[k].hreadyout);
                    end
                join_none
            end
            cfg.clk_vif.wait_reset_release();
            cfg.clk_vif.drive_edge();
            forever begin
                if (!holding) begin
                    try_item();
                    if (req != null) begin
                        string why = lock_refusal(req);
                        cur      = new_open(req);
                        driven   = 0;
                        gap_left = req.gap;
                        opens.push_back(cur);
                        if (why != "") begin
                            `uvm_error("A2C_CFG", $sformatf("%s: %s %s, so it is not driven", cfg.port_name,
                                                            req.convert2string(), why))
                            cur.rsp.hresp = AHB_ERROR;
                            cur = null;
                            item_finished();
                            return_settled();
                        end
                    end
                end
                if (holding && !driven && wd.all_dead()) begin
                    // No lane is left, so the transfer completes as sent.
                    cur = null;
                    item_finished();
                    return_settled();
                end else if (holding && !driven && gap_left == 0 && !unlock_first(req)) begin
                    driven = 1;
                    wd.begin_item();
                    for (int l = 0; l < lanes; l++) begin
                        if (wd.dead[l]) continue;
                        drive_transfer(l, req);
                        ap[l] = cur;
                        cur.owed[l] = 1;
                    end
                    note_burst(req);
                    lock_idle = req.hmastlock && !req.unlock_after;
                end else if (holding && !driven && gap_left > 0) begin
                    gap_left--;
                end
                for (int l = 0; l < lanes; l++) begin
                    if (ap[l] == null) fill(l);
                    if (dp[l] != null && dp[l].rsp.hwrite) lane[l].hwdata <= data_t'(dp[l].rsp.hwdata);
                    else lane[l].hwdata <= '0;
                end
                cfg.clk_vif.sample_edge();
                outstanding = 0;
                for (int l = 0; l < lanes; l++) begin
                    took[l] = 0;
                    outstanding |= (ap[l] != null || dp[l] != null) && !wd.dead[l];
                    if (lane[l].hreadyout !== 1'b1) continue;
                    last_locked[l] = lock_drv[l];
                    if (dp[l] != null) begin
                        dp[l].ended[l]  = 1;
                        dp[l].owed[l]   = 0;
                        dp[l].hrdata[l] = lane[l].hrdata;
                        dp[l].hresp[l]  = lane[l].hresp;
                        done[l]++;
                        took[l] = 1;
                    end
                    dp[l] = ap[l];
                    if (ap[l] != null) took[l] = 1;
                    ap[l] = null;
                end
                if (outstanding) begin
                    for (int l = 0; l < lanes; l++) pending[l] = (ap[l] != null || dp[l] != null) && !wd.dead[l];
                    wd.step(took, pending);
                    release_lanes();
                end
                // The item is done once every live lane has taken its
                // address phase.
                if (holding && driven) begin
                    bit taken = 1;
                    for (int l = 0; l < lanes; l++) taken &= wd.dead[l] || ap[l] != cur;
                    if (taken) begin
                        cur = null;
                        item_finished();
                    end
                end
                return_settled();
                cfg.clk_vif.drive_edge();
            end
        endtask

        virtual function string waiting_for(a2c_lane_e l);
            foreach (opens[i]) begin
                if (opens[i].owed[l]) return {"the transfer of ", opens[i].rsp.convert2string()};
            end
            return "nothing";
        endfunction
    endclass : ahb_master_driver

    // Serves each transfer from cfg.mem. In paired mode the DUT lane always
    // applies and the model lane follows: a model lane waiting on transfer n
    // replays it on the clock the DUT lane takes it. Each lane's done counts
    // a transfer at the sample point that ends its data phase.
    class ahb_slave_driver #(type addr_t = logic [31:0], type data_t = logic [31:0])
        extends a2c_lane_driver #(ahb_item#(addr_t, data_t), virtual `A2C_IF(ahb) #(.addr_t(addr_t), .data_t(data_t)),
                                  ahb_config#(addr_t, data_t), logic [$bits(data_t):0]);
        localparam int unsigned DATA_W     = $bits(data_t);
        localparam int unsigned DATA_BYTES = DATA_W / 8;
        localparam int unsigned FULL_SIZE  = $clog2(DATA_BYTES);
        localparam bit          BYTE_LANES = (DATA_BYTES == (1 << FULL_SIZE));

        // A transfer's response, which the replay log hands the model lane.
        typedef struct packed {
            logic [DATA_W-1:0] hrdata;
            bit                hresp;
        } rsp_t;

        // A lane's data phase. S_REQUESTED: a model lane waiting for the DUT
        // lane's record of the transfer. S_WAIT: wait states left. S_ERROR:
        // the first cycle of ERROR is on the pins. S_LAST: the cycle that
        // ends the data phase is on the pins.
        typedef enum {S_IDLE, S_REQUESTED, S_WAIT, S_ERROR, S_LAST} state_e;

        protected state_e      state[2];
        protected rsp_t        rsp[2];
        protected int unsigned wait_left[2];
        // The DUT lane's write in its data phase.
        protected bit          write;
        protected bit [63:0]   addr;
        protected bit [2:0]    size;

        `uvm_component_param_utils(ahb_slave_driver#(addr_t, data_t))

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        function bit in_error_range(bit [63:0] a);
            foreach (cfg.error_ranges[i]) begin
                if (a >= cfg.error_ranges[i].lo && a <= cfg.error_ranges[i].hi) return 1;
            end
            return 0;
        endfunction

        // The bus byte lane of byte 0 of a transfer at a, and its bytes.
        protected function void lanes_of(bit [63:0] a, bit [2:0] s, output int unsigned first, output int unsigned bytes);
            first = BYTE_LANES ? int'(a % DATA_BYTES) : 0;
            bytes = BYTE_LANES ? (1 << s) : DATA_BYTES;
        endfunction

        // The DUT lane's response to the transfer whose address phase is on
        // its pins, and the wait states before it.
        protected function void respond_dut(output rsp_t r, output int unsigned delay);
            int unsigned first;
            int unsigned bytes;
            write    = lane[A2C_DUT_LANE].hwrite;
            addr     = 64'(lane[A2C_DUT_LANE].haddr);
            size     = lane[A2C_DUT_LANE].hsize;
            r.hresp  = in_error_range(addr);
            r.hrdata = '0;
            delay    = policy.next_delay("hreadyout", 0, cfg.max_wait);
            if (write || r.hresp) return;
            lanes_of(addr, size, first, bytes);
            for (int unsigned b = 0; b < bytes; b++) r.hrdata[8 * (first + b) +: 8] = cfg.mem.read(addr + b);
        endfunction

        // At the sample point of the last clock of the DUT lane's write data
        // phase.
        protected function void apply_write();
            int unsigned first;
            int unsigned bytes;
            logic [DATA_W-1:0] wdata = lane[A2C_DUT_LANE].hwdata;
            lanes_of(addr, size, first, bytes);
            for (int unsigned b = 0; b < bytes; b++) cfg.mem.write(addr + b, wdata[8 * (first + b) +: 8]);
        endfunction

        virtual function void on_reset();
            super.on_reset();
            state = '{S_IDLE, S_IDLE};
        endfunction

        // One process serves every lane, sampling the DUT lane first, so a
        // model lane waiting on transfer n replays it on the clock the DUT
        // lane takes it. A data phase that ends at an edge is handled before
        // the address phase that edge takes, so a read right after a write
        // of the same bytes reads the written data.
        protected virtual task run_dst();
            for (int l = 0; l < lanes; l++) begin
                state[l] = S_IDLE;
                lane[l].hreadyout <= 1'b1;
                lane[l].hresp  <= 1'b0;
                lane[l].hrdata <= '0;
            end
            cfg.clk_vif.wait_reset_release();
            forever begin
                cfg.clk_vif.sample_edge();
                for (int l = 0; l < lanes; l++) begin
                    if (lane[l].hready !== 1'b1) continue;
                    if (state[l] == S_LAST) begin
                        if (l == A2C_DUT_LANE && write && !rsp[l].hresp) apply_write();
                        state[l] = S_IDLE;
                        done[l]++;
                    end
                    if (lane[l].hsel !== 1'b1 || !(lane[l].htrans inside {AHB_NONSEQ, AHB_SEQ})) continue;
                    starts[l]++;
                    if (l == A2C_DUT_LANE) begin
                        respond_dut(rsp[l], wait_left[l]);
                        if (replay != null) replay.record(rsp[l], wait_left[l]);
                        state[l] = S_WAIT;
                    end else begin
                        state[l] = S_REQUESTED;
                    end
                end
                if (lanes == 2 && state[A2C_MODEL_LANE] == S_REQUESTED && replay.can_replay()) begin
                    logic [DATA_W:0] r;
                    replay.replay(r, wait_left[A2C_MODEL_LANE]);
                    rsp[A2C_MODEL_LANE] = r;
                    state[A2C_MODEL_LANE] = S_WAIT;
                end
                cfg.clk_vif.drive_edge();
                for (int l = 0; l < lanes; l++) begin
                    case (state[l])
                        S_IDLE: begin
                            lane[l].hreadyout <= 1'b1;
                            lane[l].hresp  <= 1'b0;
                            lane[l].hrdata <= '0;
                        end
                        S_REQUESTED: begin
                            lane[l].hreadyout <= 1'b0;
                            lane[l].hresp  <= 1'b0;
                        end
                        S_WAIT: begin
                            if (wait_left[l] > 0) begin
                                wait_left[l]--;
                                lane[l].hreadyout <= 1'b0;
                                lane[l].hresp  <= 1'b0;
                            end else if (rsp[l].hresp) begin
                                // ERROR takes two cycles, the first with
                                // hreadyout low.
                                lane[l].hreadyout <= 1'b0;
                                lane[l].hresp  <= 1'b1;
                                lane[l].hrdata <= '0;
                                state[l] = S_ERROR;
                            end else begin
                                lane[l].hreadyout <= 1'b1;
                                lane[l].hresp  <= 1'b0;
                                lane[l].hrdata <= data_t'(rsp[l].hrdata);
                                state[l] = S_LAST;
                            end
                        end
                        S_ERROR: begin
                            lane[l].hreadyout <= 1'b1;
                            lane[l].hresp  <= 1'b1;
                            state[l] = S_LAST;
                        end
                        default: ;
                    endcase
                end
            end
        endtask

        virtual function bit lane_busy(a2c_lane_e l);
            return state[l] != S_IDLE;
        endfunction
    endclass : ahb_slave_driver

    class ahb_monitor #(type addr_t = logic [31:0], type data_t = logic [31:0]) extends a2c_monitor
        implements a2c_lane_watch;
        typedef ahb_item#(addr_t, data_t) item_t;
        localparam int unsigned ADDR_W    = $bits(addr_t);
        localparam int unsigned DATA_W    = $bits(data_t);
        localparam int unsigned FULL_SIZE = $clog2((DATA_W + 7) / 8);

        ahb_config#(addr_t, data_t) cfg;
        // The lane this monitor samples, cfg.vif or cfg.model_vif.
        virtual `A2C_IF(ahb) #(.addr_t(addr_t), .data_t(data_t)) vif;
        // One item per transfer, in transfer order, written at the clock
        // that ends its data phase.
        uvm_analysis_port #(item_t) ap;
        // The replay log of the paired-mode A2C_DST agent on this monitor's
        // pin set, or null. A run the drain cut can end with a data phase
        // open on purpose.
        a2c_replay_log_base         replay;
        // When the paired-mode master declared this monitor's lane dead, or 0,
        // and the ID of the error that declared it. A dead lane stops in the
        // middle of a burst and can end the run with a data phase open on
        // purpose.
        realtime                    died_at;
        string                      died_by;

        // The transfer in its data phase.
        protected item_t     dp;
        // The burst of the last transfer: its NONSEQ, the beats it has left
        // (-1 for INCR), the address of its next beat, and whether a
        // transfer of it got ERROR, after which a manager may end it early.
        protected item_t     burst;
        protected int        beats_left;
        protected bit [63:0] next_addr;
        protected bit        burst_error;
        // The previous clock's pins.
        protected logic      prev_ready;
        protected bit        prev_xfer;
        protected bit        prev_error1;
        protected logic [ADDR_W+14:0] prev_ctrl;
        protected logic [DATA_W-1:0]  prev_hwdata;

        `uvm_component_param_utils(ahb_monitor#(addr_t, data_t))

        function new(string name, uvm_component parent);
            super.new(name, parent);
            ap = new("ap", this);
        endfunction

        virtual function a2c_clk_vif_t monitor_clock();
            return cfg.clk_vif;
        endfunction

        // A reset ends the open data phase and burst unreported.
        virtual function void on_reset();
            dp          = null;
            beats_left  = 0;
            prev_ready  = 1'b1;
            prev_xfer   = 0;
            prev_error1 = 0;
        endfunction

        protected function void publish(item_t item);
            `uvm_info("A2C_TXN", a2c_txn({get_full_name(), ".", cfg.port_name}, cfg.role, item.convert2string(),
                                         $sformatf("%0h %0h %0h %0h", item.hwrite, item.haddr,
                                                   item.hwrite ? item.hwdata : item.hrdata, item.hresp)), UVM_MEDIUM)
            ap.write(item);
        endfunction

        protected function void proto(string what);
            `uvm_error("A2C_PROTO", $sformatf("%s: %s", cfg.port_name, what))
        endfunction

        // The address phase, its control and hsel, for the hold rule.
        protected function logic [ADDR_W+14:0] ctrl();
            return {vif.haddr, vif.htrans, vif.hwrite, vif.hsize, vif.hburst, vif.hprot, vif.hmastlock, vif.hsel};
        endfunction

        // A burst that ends with beats left breaks AHB-Lite, unless one of
        // its transfers got ERROR or this lane was declared dead.
        protected function void end_burst(string how);
            if (beats_left > 0 && !burst_error && died_at == 0) begin
                proto($sformatf("%s ended the %s burst of 0x%0h with %0d beats left", how, burst.hburst.name(), burst.haddr,
                                beats_left));
            end
            beats_left = 0;
        endfunction

        // A NONSEQ or SEQ address phase that HREADY takes.
        protected function void take_transfer();
            item_t      item = item_t::type_id::create("item");
            bit [63:0]  a;
            item.haddr     = ADDR_W'(vif.haddr);
            item.htrans    = ahb_trans_e'(vif.htrans);
            item.hwrite    = vif.hwrite;
            item.hsize     = vif.hsize;
            item.hburst    = ahb_burst_e'(vif.hburst);
            item.hprot     = vif.hprot;
            item.hmastlock = vif.hmastlock;
            a = 64'(item.haddr);
            if (item.hsize > FULL_SIZE) proto($sformatf("hsize %0d at haddr 0x%0h is wider than the %0d-bit bus", item.hsize, a, DATA_W));
            if ((a & ((64'd1 << item.hsize) - 1)) != 0) proto($sformatf("haddr 0x%0h is not aligned to hsize %0d", a, item.hsize));
            if (item.htrans == AHB_NONSEQ) begin
                end_burst("a NONSEQ");
                burst_error = 0;
                burst       = item;
                beats_left  = (item.hburst == AHB_INCR) ? -1 : int'(ahb_burst_beats(item.hburst)) - 1;
                if (ahb_burst_beats(item.hburst) > 1) begin
                    bit [63:0] span = 64'(ahb_burst_beats(item.hburst)) << item.hsize;
                    if (ahb_is_wrap(item.hburst) ? span > 1024 : (a % 1024) + span > 1024) begin
                        proto($sformatf("the %s burst of 0x%0h with hsize %0d crosses a 1KB boundary", item.hburst.name(), a, item.hsize));
                    end
                end
            end else if (beats_left == 0) begin
                proto($sformatf("SEQ at haddr 0x%0h with no burst in progress", a));
            end else begin
                if (a != next_addr) proto($sformatf("SEQ at haddr 0x%0h, the %s burst's next beat is at 0x%0h", a, burst.hburst.name(), next_addr));
                if (item.hwrite != burst.hwrite || item.hsize != burst.hsize || item.hburst != burst.hburst || item.hprot != burst.hprot) begin
                    proto($sformatf("SEQ at haddr 0x%0h changes hwrite, hsize, hburst or hprot from its burst's NONSEQ", a));
                end
                if (beats_left > 0) beats_left--;
            end
            next_addr = ahb_next_addr(a, item.hsize, item.hburst);
            // An INCR burst whose next beat would start a new 1KB block has
            // no next beat.
            if (beats_left < 0 && next_addr[9:0] == 10'd0) beats_left = 0;
            dp = item;
        endfunction

        // Each clock: the response rules on the data phase, the hold rules
        // on what a wait state kept, then the data phase that HREADY ends
        // and the address phase it takes. An address phase held by a wait
        // state gives one A2C_HOLD on each clock that changes it, except to
        // IDLE or hsel low in the second cycle of ERROR, which cancels the
        // transfer. A write's hwdata gives one on each clock that changes it
        // during a wait state.
        virtual task run_from_reset();
            logic ready;
            logic resp;
            bit   xfer;
            bit   error1;
            bit   cancel;
            on_reset();
            cfg.clk_vif.wait_reset_release();
            forever begin
                cfg.clk_vif.sample_edge();
                if (cfg.clk_vif.in_reset()) continue;
                ready  = vif.hreadyout;
                resp   = vif.hresp;
                if (vif.hready !== ready) proto("hready differs from hreadyout, which a point-to-point manager returns on it");
                xfer   = vif.hsel === 1'b1 && vif.htrans[1] === 1'b1;
                error1 = resp === 1'b1 && ready !== 1'b1;
                cancel = vif.hsel !== 1'b1 || vif.htrans === AHB_IDLE;
                if (dp == null) begin
                    if (ready !== 1'b1) proto("hreadyout is low with no transfer in its data phase, where IDLE and BUSY get a zero-wait OKAY");
                    if (resp === 1'b1) proto("hresp is ERROR with no transfer in its data phase");
                end else if (prev_error1 && !(resp === 1'b1 && ready === 1'b1)) begin
                    proto($sformatf("the ERROR response to haddr 0x%0h did not take a second cycle with hresp and hreadyout high", dp.haddr));
                end else if (!prev_error1 && resp === 1'b1 && ready === 1'b1) begin
                    proto($sformatf("the ERROR response to haddr 0x%0h took one cycle; its first cycle has hreadyout low", dp.haddr));
                end
                if (prev_ready !== 1'b1 && prev_xfer && !(prev_error1 && cancel) && ctrl() !== prev_ctrl) begin
                    `uvm_error("A2C_HOLD", $sformatf("%s: the address phase of haddr 0x%0h changed while hreadyout was low",
                                                     cfg.port_name, prev_ctrl[ADDR_W+14:15]))
                end
                if (prev_ready !== 1'b1 && dp != null && dp.hwrite && vif.hwdata !== prev_hwdata) begin
                    `uvm_error("A2C_HOLD", $sformatf("%s: hwdata of the write to haddr 0x%0h changed while hreadyout was low",
                                                     cfg.port_name, dp.haddr))
                end
                prev_ready  = ready;
                prev_xfer   = xfer;
                prev_error1 = error1;
                prev_ctrl   = ctrl();
                prev_hwdata = vif.hwdata;
                if (ready !== 1'b1) continue;
                if (dp != null) begin
                    if (dp.hwrite) dp.hwdata = vif.hwdata;
                    else dp.hrdata = vif.hrdata;
                    dp.hresp = ahb_resp_e'(resp === 1'b1);
                    if (dp.hresp == AHB_ERROR) burst_error = 1;
                    // Each data phase and each address phase taken counts
                    // for the joint stall rule (a2c_joint_watch).
                    if (cfg.joint_watch) a2c_joint_watch::handshake();
                    publish(dp);
                    dp = null;
                end
                if (xfer) begin
                    if (cfg.joint_watch) a2c_joint_watch::handshake();
                    take_transfer();
                end else if (vif.hsel === 1'b1 && vif.htrans === AHB_BUSY) begin
                    if (beats_left == 0) proto($sformatf("BUSY at haddr 0x%0h with no burst in progress", vif.haddr));
                end else begin
                    end_burst("an IDLE");
                end
            end
        endtask

        virtual function void check_phase(uvm_phase phase);
            string what;
            super.check_phase(phase);
            if (dp == null) return;
            what = $sformatf("%s: the run ended with the transfer to haddr 0x%0h in its data phase", cfg.port_name, dp.haddr);
            if (died_at != 0) `uvm_info("A2C_PROTO", $sformatf("%s, on a lane the master declared dead at %0t (%s)", what, died_at, died_by), UVM_LOW)
            else if (replay != null && replay.get_cut() != 0) `uvm_info("A2C_PROTO", {what, ", after the drain cut it"}, UVM_LOW)
            else `uvm_error("A2C_PROTO", what)
        endfunction

        // The master calls it when it declares this monitor's lane dead.
        virtual function void lane_dead(string id);
            if (died_at != 0) return;
            died_at = $realtime;
            died_by = id;
        endfunction
    endclass : ahb_monitor

    // The ahb agent's model_cmp.
    class ahb_comparator #(type addr_t = logic [31:0], type data_t = logic [31:0])
        extends a2c_in_order_comparator #(ahb_item#(addr_t, data_t));
        `uvm_component_param_utils(ahb_comparator#(addr_t, data_t))

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction
    endclass : ahb_comparator

    // Coverage of the transfers on the DUT lane: direction, burst type,
    // transfer type, size and response, and direction crossed with burst
    // type and with response.
    class ahb_coverage #(type addr_t = logic [31:0], type data_t = logic [31:0]) extends uvm_subscriber #(ahb_item#(addr_t, data_t));
        covergroup cg_transfer with function sample(bit is_write, ahb_burst_e burst, ahb_trans_e trans, bit [2:0] size,
                                                    ahb_resp_e resp);
            option.per_instance = 1;
            dir: coverpoint is_write {
                bins read = {0}; bins write = {1};
            }
            burst_type: coverpoint burst;
            trans_type: coverpoint trans {
                bins nonseq = {AHB_NONSEQ}; bins seq = {AHB_SEQ};
            }
            hsize: coverpoint size {
                bins sizes[] = {[0:$clog2(($bits(data_t) + 7) / 8)]};
            }
            response: coverpoint resp;
            dir_x_burst: cross dir, burst_type;
            dir_x_resp: cross dir, response;
        endgroup

        `uvm_component_param_utils(ahb_coverage#(addr_t, data_t))

        function new(string name, uvm_component parent);
            super.new(name, parent);
            cg_transfer = new();
            cg_transfer.set_inst_name({get_full_name(), ".cg_transfer"});
        endfunction

        virtual function void write(ahb_item#(addr_t, data_t) t);
            cg_transfer.sample(t.hwrite, t.hburst, t.htrans, t.hsize, t.hresp);
        endfunction
    endclass : ahb_coverage

    class ahb_agent #(type addr_t = logic [31:0], type data_t = logic [31:0])
        extends a2c_lane_agent #(virtual `A2C_IF(ahb) #(.addr_t(addr_t), .data_t(data_t)));
        typedef ahb_item#(addr_t, data_t)     item_t;
        typedef ahb_config#(addr_t, data_t)   config_t;
        typedef ahb_coverage#(addr_t, data_t) cov_t;

        config_t                      cfg;
        // ahb_master_driver for A2C_SRC, ahb_slave_driver for A2C_DST.
        uvm_driver #(item_t)          drv;
        // A2C_SRC only.
        uvm_sequencer #(item_t)       sqr;
        ahb_monitor#(addr_t, data_t)  mon;
        // Paired mode only.
        ahb_monitor#(addr_t, data_t)  model_mon;
        ahb_comparator#(addr_t, data_t) model_cmp;

        // has_coverage only.
        cov_t cov;

        `uvm_component_param_utils(ahb_agent#(addr_t, data_t))

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void build_phase(uvm_phase phase);
            super.build_phase(phase);
            if (!uvm_config_db#(config_t)::get(this, "", "cfg", cfg)) begin
                `uvm_fatal("A2C_CFG", "ahb_agent has no cfg")
            end
            mon = ahb_monitor#(addr_t, data_t)::type_id::create("mon", this);
            mon.cfg = cfg;
            mon.vif = cfg.vif;
            if (coverage_on()) cov = a2c_coverage#(cov_t)::create("cov", this);
            if (cfg.model_vif != null) begin
                model_mon = ahb_monitor#(addr_t, data_t)::type_id::create("model_mon", this);
                model_mon.cfg = cfg;
                model_mon.vif = cfg.model_vif;
                model_cmp = ahb_comparator#(addr_t, data_t)::type_id::create("model_cmp", this);
            end
            if (cfg.is_active != UVM_ACTIVE) return;
            if (cfg.role == A2C_SRC) begin
                ahb_master_driver#(addr_t, data_t) master;
                master = ahb_master_driver#(addr_t, data_t)::type_id::create("drv", this);
                master.cfg = cfg;
                drv = master;
                sqr = uvm_sequencer#(item_t)::type_id::create("sqr", this);
            end else begin
                ahb_slave_driver#(addr_t, data_t) slave;
                if ($bits(data_t) % 8 != 0) begin
                    `uvm_fatal("A2C_CFG", $sformatf("%s: the ahb slave serves whole bytes, and data_t is %0d bits",
                                                    cfg.port_name, $bits(data_t)))
                end
                if (cfg.mem == null) cfg.mem = ahb_mem_t::type_id::create({get_full_name(), ".mem"});
                slave = ahb_slave_driver#(addr_t, data_t)::type_id::create("drv", this);
                slave.cfg = cfg;
                drv = slave;
            end
        endfunction

        // An active paired-mode slave's monitors read the cut from its own
        // replay log.
        virtual function void connect_phase(uvm_phase phase);
            a2c_lane_joiner j = lane_joiner();
            super.connect_phase(phase);
            if (cov != null) mon.ap.connect(cov.analysis_export);
            if (sqr != null) drv.seq_item_port.connect(sqr.seq_item_export);
            if (model_cmp != null) begin
                mon.ap.connect(model_cmp.dut_export);
                model_mon.ap.connect(model_cmp.model_export);
            end
            if (j == null || j.lane_replay() == null) return;
            mon.replay       = j.lane_replay();
            model_mon.replay = j.lane_replay();
        endfunction

        // A passive agent's monitors read the cut from the replay log of the
        // active A2C_DST agent on their pin sets, which has registered by
        // now.
        virtual function void end_of_elaboration_phase(uvm_phase phase);
            a2c_pin_watchers w;
            super.end_of_elaboration_phase(phase);
            if (drv != null) return;
            w = registry_t::of(cfg.vif);
            if (w.log != null) mon.replay = w.log;
            if (model_mon == null) return;
            w = registry_t::of(cfg.model_vif);
            if (w.log != null) model_mon.replay = w.log;
        endfunction

        virtual function lane_cfg_t lane_cfg();
            return cfg;
        endfunction

        // The master and the slave are both lane drivers; drv holds either.
        virtual function a2c_lane_joiner lane_joiner();
            a2c_lane_joiner j;
            void'($cast(j, drv));
            return j;
        endfunction

        virtual function uvm_monitor lane_monitor(a2c_lane_e l);
            return (l == A2C_DUT_LANE) ? mon : model_mon;
        endfunction

        virtual function a2c_comparator_base lane_cmp();
            return model_cmp;
        endfunction
    endclass : ahb_agent

endpackage : ahb_uvm_pkg

`endif // AHB_UVM_PKG_SV
