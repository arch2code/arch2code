#ifndef AHB_BFM_H_
#define AHB_BFM_H_

// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE

#include "systemc.h"
#include "ahb_channel.h"
#include "bfmClockEdge.h"
#include "bfmContractCheck.h"

#include <algorithm>
#include <deque>
#include <optional>
#include <tuple>

template<typename VL_ADDR_T, typename VL_DATA_T>
struct ahb_hdl_if: public sc_interface {
    sc_signal<VL_ADDR_T> haddr;
    sc_signal<bool> hsel;
    sc_signal<sc_bv<AHB_TRANS_WIDTH>> htrans;
    sc_signal<bool> hwrite;
    sc_signal<sc_bv<AHB_SIZE_WIDTH>> hsize;
    sc_signal<sc_bv<AHB_BURST_WIDTH>> hburst;
    sc_signal<sc_bv<AHB_PROT_WIDTH>> hprot;
    sc_signal<bool> hmastlock;
    sc_signal<VL_DATA_T> hwdata;
    sc_signal<bool> hready;
    sc_signal<bool> hreadyout;
    sc_signal<VL_DATA_T> hrdata;
    sc_signal<bool> hresp;
};

// Bridge for an RTL manager. The BFM is the subordinate on the pins and the
// manager on the model channel. It takes a transfer at a clock edge where
// hready is high, hsel is high and htrans is NONSEQ or SEQ, and holds hreadyout
// low until the model responds. The manager returns hreadyout on hready, as on
// a point-to-point link. IDLE and BUSY get a zero-wait OKAY.
//
// HMASTLOCK becomes the model manager's calls. The BFM calls hmastLock() before
// it forwards a taken transfer with HMASTLOCK high, so locked IDLE cycles the
// RTL drives before its first locked transfer leave hmastLocked() low until
// that transfer. It calls hmastUnlock() at the rising edge that ends a cycle
// with HMASTLOCK low and hreadyout high, where AHB unlocks the bus, so the model
// subordinate sees the release at that edge and before the next transfer.
template<typename ADDR_T, typename DATA_T, typename VL_ADDR_T, typename VL_DATA_T>
class ahb_src_bfm: public sc_module {

public:

    ahb_out<ADDR_T, DATA_T> if_p;
    sc_port<ahb_hdl_if<VL_ADDR_T, VL_DATA_T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;
    bfmClockEdge m_edge{"clk_edge"};

    SC_HAS_PROCESS (ahb_src_bfm);

    ahb_src_bfm(sc_module_name modulename) :
        m_held(name(), rst_n),
        m_hready(name(), "HDL drove hready unlike hreadyout at a rising edge, so the manager and the BFM disagree "
                         "on whether the edge ends a cycle", "clock edges", false, true),
        m_complete([this] { complete(); }) {
        m_edge.clk(clk);
        bfmClocks::add(if_p, clk, &m_clock);
        SC_THREAD(bfm_driver_thread);
        SC_METHOD(request_monitor);
        sensitive << clk.pos();
        dont_initialize();
        SC_METHOD(clock_fall);
        sensitive << clk.neg();
        dont_initialize();
    }

    virtual void end_of_simulation() {
        m_held.check_.report();
        m_hready.report();
    }

    // A read goes to the model at the edge that takes its address. A write
    // goes at the last sample point of its first data-phase clock, once the
    // manager has hwdata on the pins, so a model that answers in zero time
    // still gives zero wait states. hreadyout falls one time-resolution step after the edge
    // unless the model has answered by then, and rises as the model answers
    // while the clock is high, or one step after the next rising edge.
    //
    // A reset abandons the transfer the BFM is serving. A model call in
    // progress completes, and the BFM gives the HDL no response for it. A
    // write whose HWDATA the reset reaches first never goes to the model. From
    // the timestep where reset asserts until it releases the BFM drives
    // HREADYOUT high and HRESP and HRDATA zero, the zero-wait OKAY an IDLE gets, since a
    // manager in reset drives IDLE, and it releases a lock the HDL held. Out
    // of reset IDLE and BUSY keep that zero-wait OKAY while the abandoned call
    // runs. The BFM takes the first transfer the HDL raises at its edge, and
    // wait states hold its data phase until the abandoned call returns. It
    // then goes to the model.
    void bfm_driver_thread() {
        const sc_time step = sc_get_time_resolution();
        hdl_if_p->hreadyout = true;
        hdl_if_p->hresp = false;
        hdl_if_p->hrdata = VL_DATA_T(0);
        do { wait(clk.posedge_event()); } while (!rst_n);
        m_clock.rose();
        // The edge that releases reset can already end an address phase, so
        // each pass samples the edge it starts on.
        while (true) {
            const _ahbTransT htrans = (_ahbTransT) hdl_if_p->htrans.read().to_uint();
            const bool taken = rst_n && hdl_if_p->hsel && hdl_if_p->hready &&
                               (htrans == AHBTRANS_NONSEQ || htrans == AHBTRANS_SEQ);
            const bool hmastlock = hdl_if_p->hmastlock;
            // hreadyout is high at every edge this loop starts on.
            if (m_locked && (!hmastlock || !rst_n)) {
                if_p->hmastUnlock();
                m_locked = false;
            }
            if (taken && hmastlock && !m_locked) {
                if_p->hmastLock();
                m_locked = true;
            }
            // The abandoned call of a reset still runs.
            const bool behind = taken && m_complete.busy_;
            if (taken) {
                // A reset from here on abandons this transfer, also one that
                // asserts and releases before serve() reads HWDATA.
                m_held.abandoned_ = false;
                m_addr.haddr.sc_unpack(hdl_if_p->haddr);
                m_addr.htrans = htrans;
                m_addr.hwrite = hdl_if_p->hwrite;
                m_addr.hsize = (_ahbSizeT) hdl_if_p->hsize.read().to_uint();
                m_addr.hburst = (_ahbBurstT) hdl_if_p->hburst.read().to_uint();
                m_addr.hprot = (_ahbProtT) hdl_if_p->hprot.read().to_uint();
                if (!m_addr.hwrite && !behind) {
                    m_complete.start();
                }
            }
            if (!taken) {
                // No transfer is held, so only a reset from here on counts,
                // and leaveAbandoned() releases a lock a locked IDLE holds.
                m_held.abandoned_ = false;
                if (!waitLive(step)) {
                    leaveAbandoned();
                    continue;
                }
                hdl_if_p->hresp = false;
                hdl_if_p->hrdata = VL_DATA_T(0);
                if (!waitLive(clk.posedge_event())) {
                    leaveAbandoned();
                    continue;
                }
                m_clock.rose();
                continue;
            }
            if (!waitLive(step)) {
                leaveAbandoned();
                continue;
            }
            hdl_if_p->hresp = false;
            hdl_if_p->hrdata = VL_DATA_T(0);
            if (behind && !waitAbandoned()) {
                continue;
            }
            serve();
        }
    }

    void request_monitor() {
        m_clock.rose();
        // The manager returns hreadyout on hready, so they agree at every
        // edge out of reset.
        if (rst_n && hdl_if_p->hready.read() != hdl_if_p->hreadyout.read()) {
            m_hready.fail(sc_time_stamp());
        }
        if (!rst_n) {
            m_held.reset();
        } else if (m_held.inCall_ && sc_time_stamp() > m_held.takeTime_) {
            pinsT now = pins();
            adopt(now);
            m_held.monitor(true, now);
        }
    }

    void clock_fall() {
        m_clock.fell();
    }

private:

    // The transfer is abandoned when a reset has asserted since the edge that
    // took it, also one that has released since, or reset is asserted now.
    bool abandoned() const { return m_held.abandoned_ || !rst_n; }

    // Every wait of the driver outside leaveAbandoned() goes through
    // waitLive(), also those between transfers, so none misses a reset: it returns when the event comes or
    // the time has passed, or when reset asserts, whichever is first. True
    // while the transfer is live; false once a reset has abandoned it, at
    // once if one already has. The bfmClockEdge waits inside one timestep or
    // step are the exception, and abandoned() is checked after them.
    bool waitLive(const sc_event &ev) {
        if (abandoned()) {
            return false;
        }
        wait(ev | rst_n.negedge_event());
        return !abandoned();
    }
    bool waitLive(const sc_time &t) {
        if (abandoned()) {
            return false;
        }
        wait(t, rst_n.negedge_event());
        return !abandoned();
    }

    // Returns at a rising edge with hreadyout high and reset released, where
    // the driver takes the next transfer afresh. In reset the idle outputs go
    // on the pins at once, so no edge in reset sees the abandoned response.
    // After a reset that has already released they go on the pins at the next
    // drive point, or at once if reset asserts again first. A model call may
    // still run there.
    void leaveAbandoned() {
        if (m_locked) {
            if_p->hmastUnlock();
            m_locked = false;
        }
        if (rst_n && !clk.read()) {
            wait(clk.posedge_event() | rst_n.negedge_event());
            if (rst_n) {
                wait(sc_get_time_resolution(), rst_n.negedge_event());
            }
        }
        m_clock.leaveRise(clk);
        m_clock.driving();
        hdl_if_p->hreadyout = true;
        hdl_if_p->hresp = false;
        hdl_if_p->hrdata = VL_DATA_T(0);
        do {
            wait(clk.posedge_event());
            m_clock.rose();
        } while (!rst_n);
    }

    // One time-resolution step after the edge that took m_addr, up to the edge
    // that ends its data phase.
    void serve() {
        if (m_addr.hwrite) {
            hdl_if_p->hreadyout = false;
            m_clock.driving();
            // hwdata is read at the last sample point of this clock, or here
            // until a high phase has been measured.
            const sc_time now = sc_time_stamp(), sample = m_clock.lastSamplePoint();
            if ((m_clock.measured() && clk.read() && now < sample && !waitLive(sample - now)) || abandoned()) {
                leaveAbandoned();
                return;
            }
            m_held.takeLater({false, VL_ADDR_T(0), 0, hdl_if_p->hwdata.read()});
            m_wdata.sc_unpack(hdl_if_p->hwdata);
            m_complete.start();
        } else {
            m_held.takeLater({false, VL_ADDR_T(0), 0, VL_DATA_T(0)});
            if (m_complete.busy_) {
                hdl_if_p->hreadyout = false;
                m_clock.driving();
            }
        }
        m_held.inCall_ = true;
        while (m_complete.busy_) {
            if (!waitLive(m_complete.done_)) {
                // A call still running runs on without the driver.
                m_held.inCall_ = false;
                leaveAbandoned();
                return;
            }
        }
        m_held.inCall_ = false;
        if (abandoned()) {
            leaveAbandoned();
            return;
        }
        // An answer while the clock is high goes on the pins at once, one step
        // after the edge in a rising edge's timestep. One made while it is low,
        // or in the timestep of a falling edge that is still to come, goes on
        // them one step after the next rising edge.
        if (!clk.read() || m_edge.waitChange()) {
            if (!waitEdge(false) || !waitLive(sc_get_time_resolution())) {
                leaveAbandoned();
                return;
            }
        } else {
            m_edge.leaveRise();
        }
        if (abandoned()) {
            leaveAbandoned();
            return;
        }
        if (!m_addr.hwrite) {
            hdl_if_p->hrdata = VL_DATA_T(m_resp.hrdata.sc_pack());
        }
        if (m_resp.hresp) {
            // ERROR takes two cycles, the first with hreadyout low.
            hdl_if_p->hresp = true;
            hdl_if_p->hreadyout = false;
            m_clock.driving();
            if (!waitEdge(false) || !waitLive(sc_get_time_resolution())) {
                leaveAbandoned();
                return;
            }
        }
        hdl_if_p->hreadyout = true;
        m_clock.driving();
        if (!waitEdge(m_resp.hresp)) {
            leaveAbandoned();
        }
    }

    // One step after the edge that took m_addr while the abandoned call of a
    // reset still runs: wait states hold the data phase until the call
    // returns, and a read then goes to the model. Returns false if a reset
    // asserts before the call returns, or asserted since the edge;
    // the transfer never reaches the model, and the driver returns at a rising
    // edge out of reset as leaveAbandoned() does.
    bool waitAbandoned() {
        hdl_if_p->hreadyout = false;
        m_clock.driving();
        while (m_complete.busy_) {
            if (!waitLive(m_complete.done_)) {
                leaveAbandoned();
                return false;
            }
        }
        if (abandoned()) {
            leaveAbandoned();
            return false;
        }
        if (!m_addr.hwrite) {
            m_complete.start();
        }
        return true;
    }

    // The channel's timed delay runs here twice, once in sendAddr() and once
    // in the model's sendResp(), and the driver keeps hreadyout low through
    // both, as wait states.
    void complete() {
        if_p->sendAddr(m_addr, m_wdata);
        if_p->receiveResp(m_resp);
    }

    // Returns true at the next rising edge, with the held request checked.
    // False, for the caller to leave the transfer, once a reset has abandoned
    // it: at once if it already has, when reset asserts first, or at the edge
    // if a reset asserted and released before it.
    bool waitEdge(bool errorEnd) {
        if (!waitLive(clk.posedge_event())) {
            return false;
        }
        m_clock.rose();
        pinsT now = pins();
        adopt(now);
        if (errorEnd) {
            // The manager may cancel the next transfer in the second ERROR
            // cycle, so only hwdata is held.
            now = {std::get<0>(m_held.taken_), std::get<1>(m_held.taken_), std::get<2>(m_held.taken_), std::get<3>(now)};
        }
        m_held.check(true, now);
        return true;
    }

    // hwdata of the write in its data phase, zero on a read, then the pending
    // address phase: whether it is a NONSEQ or SEQ, its address and its
    // control.
    using pinsT = std::tuple<bool, VL_ADDR_T, uint32_t, VL_DATA_T>;
    pinsT pins() const {
        const _ahbTransT htrans = (_ahbTransT) hdl_if_p->htrans.read().to_uint();
        const bool xfer = hdl_if_p->hsel && (htrans == AHBTRANS_NONSEQ || htrans == AHBTRANS_SEQ);
        const VL_DATA_T wdata = m_addr.hwrite ? hdl_if_p->hwdata.read() : VL_DATA_T(0);
        if (!xfer) {
            return {false, VL_ADDR_T(0), 0, wdata};
        }
        const uint32_t ctrl = (hdl_if_p->htrans.read().to_uint() << 16) | (hdl_if_p->hsize.read().to_uint() << 12) |
                              (hdl_if_p->hburst.read().to_uint() << 8) | (hdl_if_p->hprot.read().to_uint() << 2) |
                              (hdl_if_p->hwrite.read() << 1) | hdl_if_p->hmastlock.read();
        return {true, hdl_if_p->haddr.read(), ctrl, wdata};
    }
    // hwdata is held from the sample point the model got it. The address phase
    // is held from the first edge after it that sees a transfer there, because
    // a manager may raise one on an IDLE or BUSY address phase during a wait
    // state.
    void adopt(const pinsT &now) {
        if (!std::get<0>(m_held.taken_)) {
            const VL_DATA_T wdata = std::get<3>(m_held.taken_);
            m_held.taken_ = now;
            std::get<3>(m_held.taken_) = wdata;
        }
    }

    ahbAddrSt<ADDR_T> m_addr;
    DATA_T m_wdata;
    ahbRespSt<DATA_T> m_resp;
    bool m_locked = false; // between the BFM's hmastLock() and hmastUnlock()
    bfmSameClockAnswer m_clock;
    bfmHeldRequest<pinsT> m_held;
    bfmContractCheck m_hready;
    bfmCompleter m_complete;

};

// Bridge for an RTL subordinate. The BFM is the manager on the pins and the
// subordinate on the model channel. It drives the address phase of the next
// transfer during the data phase of the current one, holds the address phase
// and hwdata while hreadyout is low, and carries on after an ERROR response.
// The subordinate's hready input follows its hreadyout, as on a point-to-point
// link.
// When the model has no transfer ready it drives BUSY inside a burst that has
// beats left or is an open INCR, with the burst's control and the next beat's
// address, and IDLE with hsel low otherwise.
//
// A transfer's address phase carries the lock bit it was sent with. IDLE
// carries the level of hmastLocked(), which rises as the HDL takes a locked
// transfer and falls when the model's hmastUnlock() releases the lock. A release
// shows from the next address phase the BFM drives. The bus stays locked until a
// cycle with HMASTLOCK low and hreadyout high, so a locked transfer that starts a
// new sequence right after a locked cycle waits behind one IDLE with HMASTLOCK
// low. AHB-Lite keeps a SEQ's control identical to the beat before it, and
// HMASTLOCK has the timing of the control signals, so the lock is constant
// across a burst. BUSY carries the burst's lock bit, a SEQ whose lock differs
// from its burst's asserts, and a release ends an undefined-length burst with
// IDLE.
template<typename ADDR_T, typename DATA_T, typename VL_ADDR_T, typename VL_DATA_T>
class ahb_dst_bfm: public sc_module {

public:

    ahb_in<ADDR_T, DATA_T> if_p;
    sc_port<ahb_hdl_if<VL_ADDR_T, VL_DATA_T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;

    bfmClockEdge m_edge{"clk_edge"};

    SC_HAS_PROCESS (ahb_dst_bfm);

    ahb_dst_bfm(sc_module_name modulename) :
        m_lowered(name()),
        m_readChanged(name()),
        m_unwaited(name(), "SystemC was not waiting for a response when the HDL ended the data phase", "data phases",
                   false, true) {
        m_edge.clk(clk);
        bfmClocks::add(if_p, clk, &m_clock);
        SC_THREAD(bfm_driver_thread);
        SC_THREAD(bfm_resp_thread);
        SC_METHOD(edge_monitor);
        sensitive << clk.pos();
        dont_initialize();
        SC_METHOD(clock_fall);
        sensitive << clk.neg();
        dont_initialize();
    }

    virtual void end_of_elaboration() {
        m_chnl = dynamic_cast<ahb_channel<ADDR_T, DATA_T> *>(bfmChannel(if_p.get_interface()));
        Q_ASSERT_CTX(m_chnl != nullptr, name(), "BFM is bound to an interface that is not an ahb_channel");
        if_p->setExternalEvent(&m_offer);
        m_chnl->setRespHdlWriter();
        // hready follows hreadyout, one step later in a rising edge's timestep.
        sc_spawn_options opts;
        opts.spawn_method();
        opts.set_sensitivity(&hdl_if_p->hreadyout.value_changed_event());
        opts.set_sensitivity(&m_followHready);
        sc_spawn([this]() {
            if (m_edge.inRise()) {
                m_followHready.notify(sc_get_time_resolution());
            } else {
                hdl_if_p->hready = hdl_if_p->hreadyout.read();
            }
        }, "hready_follows_hreadyout", &opts);
    }

    virtual void end_of_simulation() {
        m_lowered.report();
        m_readChanged.report();
        m_unwaited.report();
    }

    // A transfer stays the model's until the HDL takes it. The BFM drives the
    // offered transfer's address phase and completes the model's sendAddr() at
    // the last sample point of the clock whose closing edge takes it, with
    // hreadyout high. That edge also ends the data phase of the transfer
    // before, whose response the BFM reads at the same sample point. --delay
    // on sendAddr() shows on the pins as IDLE or BUSY, the stalls AHB lets a
    // manager make.
    //
    // A rising edge in reset abandons the transfer in its data phase, and the
    // one in its address phase if the model's sendAddr() has completed or it
    // is a SEQ. The model gets an ERROR response for each, and, if the burst
    // has beats left, for every SEQ it sends after them, up to its next
    // NONSEQ. The BFM drives IDLE with hsel, HMASTLOCK and hwdata low from the
    // delta after rst_n falls (m_beat) until the first rising edge out of
    // reset, and drives the next NONSEQ one step after that edge.
    void bfm_driver_thread() {
        driveAddr();
        hdl_if_p->hwdata = VL_DATA_T(0);
        do { wait(clk.posedge_event()); } while (!rst_n);
        m_clock.rose();
        lockEdge();
        auto ready = [this] { return hdl_if_p->hreadyout.read(); };
        while (true) {
            // Every pass but a waitIdle() drive point starts at a rising edge.
            if (!rst_n) {
                resetAbandon();
                continue;
            }
            m_edge.leaveRise();
            if (!m_ap) {
                takeOffered();
            }
            driveAddr();
            hdl_if_p->hwdata = rst_n && m_dp && m_dp->addr.hwrite ? VL_DATA_T(m_dp->wdata.sc_pack()) : VL_DATA_T(0);
            m_clock.driving();
            if (!m_ap && !m_dp) {
                waitIdle();
                continue;
            }
            const readyAt at = waitReady();
            if (at == READY_IN_RESET) {
                resetAbandon();
                continue;
            }
            const bool certain = at == READY_SAMPLED;
            const bool ended = m_dp.has_value();
            if (ended) {
                pendingResp r;
                r.resp.hresp = hdl_if_p->hresp;
                if (!m_dp->addr.hwrite) {
                    r.resp.hrdata.sc_unpack(hdl_if_p->hrdata);
                }
                r.endedAt = sc_time_stamp();
                Q_ASSERT_CTX(std::none_of(m_resp.begin(), m_resp.end(), [](const pendingResp &p) { return !p.abandoned; }) ||
                                 m_unwaited.count_ != 0,
                             name(), "ahb_dst_bfm holds a second response with no unwaited-response break");
                m_resp.push_back(r);
                m_respAdded.notify();
                m_readChanged.sample(readPins());
            }
            if (certain && !m_ap) {
                takeOfferedInTimeStep();
            }
            if (m_ap) {
                ahbAddrSt<ADDR_T> addr;
                DATA_T wdata;
                if_p->receiveAddr(addr, wdata);
            }
            if (certain) {
                const bool taken = m_clock.waitTakenEdge(m_beat, ready, m_sampled, m_lowered);
                lockEdge();
                if (taken) {
                    if (ended && rst_n.read()) {
                        m_readChanged.check(&m_clock, readPins());
                    }
                } else {
                    while (rst_n && !ready()) {
                        m_beat.waitEdge();
                        m_clock.rose();
                        lockEdge();
                    }
                }
            }
            m_dp = m_ap;
            m_ap.reset();
            // An edge in reset did not take the address phase whose
            // sendAddr() completed at the sample point before it.
            if (!rst_n) {
                resetAbandon();
            }
        }
    }

    // A response the model is not waiting for stays here until it takes one,
    // so the run goes on to report every break. A correct model leaves at
    // most one here, and only while it has a sendAddr() outstanding: no
    // further data phase can end until the HDL takes that address.
    void bfm_resp_thread() {
        while (true) {
            while (m_resp.empty()) {
                wait(m_respAdded);
            }
            const uint64_t n = m_respSent;
            auto waiting = [this, n] { return m_chnl->respEntered() > n; };
            // The deadline is the end of the first time step, from the sample
            // point that ended the data phase, in which the model has no
            // sendAddr() outstanding: a single-thread pipelined manager under
            // --delay reaches receiveResp() only once the HDL takes its next
            // address, as an RTL manager holds the read data in a register
            // through the IDLE cycles before it. A response for a transfer a
            // reset abandoned has no deadline.
            if (!m_resp.front().abandoned) {
                while (!waiting() && m_chnl->addrEntered() != m_chnl->addrTaken() &&
                       m_chnl->addrTakenTime() != sc_time_stamp()) {
                    wait(m_chnl->addrTakenEvent() | m_chnl->respEnteredEvent());
                }
                if (!waitInTimeStep(m_chnl->respEnteredEvent(), waiting)) {
                    m_unwaited.fail(m_resp.front().endedAt);
                }
            }
            if_p->sendResp(m_resp.front().resp);
            m_resp.pop_front();
            m_respSent++;
        }
    }

    void edge_monitor() {
        m_clock.rose();
        lockEdge();
    }

    void clock_fall() {
        m_clock.fell();
    }

private:

    struct transfer {
        ahbAddrSt<ADDR_T> addr;
        DATA_T wdata;
        bool hmastlock = false;
    };
    struct pendingResp {
        ahbRespSt<DATA_T> resp;
        sc_time endedAt;
        bool abandoned = false;
    };
    enum readyAt { READY_SAMPLED, READY_AT_EDGE, READY_IN_RESET };

    // True once ready() holds in this time step, in any delta. A single-thread
    // pipelined manager without --delay is one delta late, inside the
    // sendAddr() that completed at the same sample point.
    template <typename READY>
    bool waitInTimeStep(const sc_event &entered, READY ready) {
        const sc_time end = sc_time_stamp() + sc_get_time_resolution();
        while (!ready()) {
            if (sc_time_stamp() >= end) {
                return false;
            }
            wait(end - sc_time_stamp(), entered);
        }
        return true;
    }

    // At a rising edge in reset. Abandons the transfer in its data phase, and
    // the one in its address phase if it is a SEQ; a NONSEQ stays offered and
    // goes on the pins after the reset. Drives IDLE to the first rising edge
    // out of reset, where it returns.
    void resetAbandon() {
        if (m_dp) {
            abandon();
            m_dp.reset();
        }
        if (m_ap && m_ap->addr.htrans == AHBTRANS_SEQ) {
            receiveAbandoned();
        }
        m_ap.reset();
        if (m_beats_left != 0) {
            m_abandonSeq = true;
        }
        m_beats_left = 0;
        m_edge.leaveRise();
        driveIdle();
        m_clock.driving();
        do {
            dropAbandoned();
            wait(clk.posedge_event());
            m_clock.rose();
            lockEdge();
        } while (!rst_n);
    }

    // IDLE with hsel, HMASTLOCK and hwdata low, as in reset.
    void driveIdle() {
        hdl_if_p->hsel = false;
        hdl_if_p->haddr = VL_ADDR_T(0);
        hdl_if_p->htrans = AHBTRANS_IDLE;
        hdl_if_p->hwrite = false;
        hdl_if_p->hsize = 0;
        hdl_if_p->hburst = 0;
        hdl_if_p->hprot = 0;
        hdl_if_p->hmastlock = false;
        hdl_if_p->hwdata = VL_DATA_T(0);
        m_drivenLock = false;
    }

    // An ERROR response for a transfer a reset abandoned, in order behind the
    // responses the HDL gave.
    void abandon() {
        pendingResp r;
        r.resp.hresp = true;
        r.endedAt = sc_time_stamp();
        r.abandoned = true;
        m_resp.push_back(r);
        m_respAdded.notify();
    }

    // Completes the model's sendAddr() of the offered transfer and abandons it.
    void receiveAbandoned() {
        ahbAddrSt<ADDR_T> addr;
        DATA_T wdata;
        if_p->receiveAddr(addr, wdata);
        abandon();
    }

    // The SEQ beats the model offers after an abandoned transfer belong to a
    // burst the reset ended, so each is abandoned in turn; a NONSEQ starts
    // afresh.
    void dropAbandoned() {
        transfer t;
        while (m_abandonSeq && m_chnl->offered(t.addr, t.wdata, t.hmastlock)) {
            if (t.addr.htrans != AHBTRANS_SEQ) {
                m_abandonSeq = false;
                return;
            }
            receiveAbandoned();
        }
    }

    std::pair<VL_DATA_T, bool> readPins() const {
        return {m_dp->addr.hwrite ? VL_DATA_T(0) : hdl_if_p->hrdata.read(), hdl_if_p->hresp.read()};
    }

    void takeOffered() {
        dropAbandoned();
        transfer t;
        if (m_chnl->offered(t.addr, t.wdata, t.hmastlock) && !unlockFirst(t)) {
            m_ap = t;
            startBeat(t);
        }
    }

    // A locked NONSEQ after a release, while the last cycle was still locked,
    // would join the previous sequence on the bus.
    bool unlockFirst(const transfer &t) const {
        return t.hmastlock && t.addr.htrans == AHBTRANS_NONSEQ && !m_chnl->hmastLocked() && m_lastCycleLocked;
    }

    // Records HMASTLOCK of the cycle a rising edge ends, if hreadyout ends it.
    // Called by edge_monitor and by the driver as each wakes at the edge, in its
    // first delta, where the pins still hold that cycle; later calls at the
    // same edge change nothing.
    void lockEdge() {
        const sc_time now = sc_time_stamp();
        if (m_lockEdgeSeen && m_lockEdge == now) {
            return;
        }
        m_lockEdgeSeen = true;
        m_lockEdge = now;
        if (hdl_if_p->hreadyout.read()) {
            m_lastCycleLocked = hdl_if_p->hmastlock.read();
        }
    }

    // With nothing in an address or data phase. Returns at the drive point for
    // a transfer to drive, at the rising edge after a release, so the IDLE
    // cycles from that edge on drop HMASTLOCK, or at the first rising edge
    // after reset asserts.
    void waitIdle() {
        while (true) {
            if (!rst_n) {
                m_beat.waitEdge();
                m_clock.rose();
                lockEdge();
                return;
            }
            transfer t;
            const bool has = m_chnl->offered(t.addr, t.wdata, t.hmastlock);
            if (has && !unlockFirst(t)) {
                // An offer in the timestep of a falling edge still to come
                // goes on the pins after the next rising edge. A reset before
                // that edge idles the pins (m_beat).
                m_edge.waitChange();
                if (!clk.read()) {
                    m_beat.waitEdge();
                    m_clock.rose();
                    lockEdge();
                    if (!rst_n) {
                        return;
                    }
                }
                m_clock.leaveRise(clk);
                return;
            }
            if (has || m_drivenLock != idleLock()) {
                m_beat.waitEdge();
                m_clock.rose();
                lockEdge();
                if (m_drivenLock != idleLock()) {
                    return;
                }
                continue;
            }
            wait(m_offer | m_chnl->hmastUnlockEvent() | rst_n.negedge_event());
        }
    }

    // At a sample point with hreadyout high: a transfer the model offers in a
    // later delta of it still goes on the IDLE or BUSY address phase, and the
    // closing edge takes it.
    void takeOfferedInTimeStep() {
        const sc_time end = sc_time_stamp() + sc_get_time_resolution();
        while (!m_ap && sc_time_stamp() < end) {
            wait(end - sc_time_stamp(), m_offer);
            if (sc_time_stamp() < end) {
                takeOffered();
            }
        }
        if (m_ap) {
            driveAddr();
            m_clock.driving();
        }
    }

    // From a point in a clock's high phase to the transfer of what the pins
    // carry: READY_SAMPLED at a sample point with hreadyout high,
    // READY_AT_EDGE at a rising edge with hreadyout high that no sample point
    // foresaw, READY_IN_RESET at a rising edge in reset. A transfer the model
    // offers by the sample point goes on an IDLE or BUSY address phase at once.
    readyAt waitReady() {
        while (true) {
            if (clk.read() && m_clock.measured()) {
                const sc_time at = m_clock.lastSamplePoint();
                while (!m_ap && sc_time_stamp() < at) {
                    wait(at - sc_time_stamp(), m_offer | rst_n.negedge_event());
                    takeOffered();
                    if (m_ap) {
                        driveAddr();
                        m_clock.driving();
                    } else if (!rst_n) {
                        driveIdle();
                    }
                }
            }
            const sc_time last = m_clock.lastSamplePoint();
            if (clk.read() && m_clock.measured() && sc_time_stamp() <= last) {
                m_beat.waitUntil(last);
                if (clk.read() && hdl_if_p->hreadyout && rst_n) {
                    m_sampled = sc_time_stamp();
                    return READY_SAMPLED;
                }
            }
            m_beat.waitEdge();
            m_clock.rose();
            lockEdge();
            if (!rst_n) {
                return READY_IN_RESET;
            }
            if (hdl_if_p->hreadyout) {
                return READY_AT_EDGE;
            }
            if (!m_ap) {
                takeOffered();
                if (m_ap) {
                    m_edge.leaveRise();
                    driveAddr();
                    m_clock.driving();
                }
            }
        }
    }

    static bool isWrap(_ahbBurstT burst) {
        return burst == AHBBURST_WRAP4 || burst == AHBBURST_WRAP8 || burst == AHBBURST_WRAP16;
    }

    // Address of the beat after addr, within addr's 1KB block. An incrementing
    // burst that reaches the end of the block wraps to its start here, and
    // startBeat ends that burst instead.
    static VL_ADDR_T beatAfter(VL_ADDR_T addr, _ahbSizeT size, _ahbBurstT burst) {
        const int bits = std::min(addr.length(), 10);
        const uint64_t bytes = uint64_t(1) << size;
        const uint64_t low = addr.range(bits - 1, 0).to_uint64();
        uint64_t next = low + bytes;
        if (isWrap(burst)) {
            const uint64_t span = bytes * (burst == AHBBURST_WRAP4 ? 4 : burst == AHBBURST_WRAP8 ? 8 : 16);
            next = (low & ~(span - 1)) | (next & (span - 1));
        }
        addr.range(bits - 1, 0) = next;
        return addr;
    }

    void startBeat(const transfer &t) {
        const ahbAddrSt<ADDR_T> &addr = t.addr;
        if (addr.htrans == AHBTRANS_NONSEQ) {
            switch (addr.hburst) {
                case AHBBURST_SINGLE: m_beats_left = 0; break;
                case AHBBURST_INCR: m_beats_left = -1; break;
                case AHBBURST_WRAP4: case AHBBURST_INCR4: m_beats_left = 3; break;
                case AHBBURST_WRAP8: case AHBBURST_INCR8: m_beats_left = 7; break;
                case AHBBURST_WRAP16: case AHBBURST_INCR16: m_beats_left = 15; break;
            }
        } else {
            Q_ASSERT(m_beats_left != 0, "ahb SEQ with no burst in progress");
            Q_ASSERT(t.hmastlock == m_burstLock && (!t.hmastlock || m_chnl->hmastLocked()),
                     "ahb hmastLock() or hmastUnlock() between the beats of a burst");
            if (m_beats_left > 0) {
                m_beats_left--;
            }
        }
        m_burst = addr;
        m_burstLock = t.hmastlock;
        m_next_addr = beatAfter(addr.haddr.sc_pack(), addr.hsize, addr.hburst);
        // A burst never crosses a 1KB boundary, so an incrementing burst whose
        // next beat would start a new 1KB block has no next beat.
        const int bits = std::min(m_next_addr.length(), 10);
        if (!isWrap(addr.hburst) && m_next_addr.range(bits - 1, 0).to_uint64() == 0) {
            m_beats_left = 0;
        }
    }

    // HMASTLOCK of a BUSY or IDLE cycle. A release ends an undefined-length
    // burst. A fixed-length one keeps its lock on BUSY, and a SEQ sent after
    // the release asserts.
    bool idleLock() const {
        return m_beats_left > 0 ? m_burstLock : m_chnl->hmastLocked();
    }

    void driveAddr() {
        if (!rst_n) {
            driveIdle();
            return;
        }
        if (!m_ap && m_beats_left < 0 && m_chnl->hmastLocked() != m_burstLock) {
            m_beats_left = 0;
        }
        if (m_ap) {
            hdl_if_p->hsel = true;
            hdl_if_p->haddr = m_ap->addr.haddr.sc_pack();
            hdl_if_p->htrans = m_ap->addr.htrans;
            hdl_if_p->hwrite = m_ap->addr.hwrite;
            hdl_if_p->hsize = m_ap->addr.hsize;
            hdl_if_p->hburst = m_ap->addr.hburst;
            hdl_if_p->hprot = m_ap->addr.hprot;
            m_drivenLock = m_ap->hmastlock;
        } else if (m_beats_left != 0) {
            hdl_if_p->hsel = true;
            hdl_if_p->haddr = m_next_addr;
            hdl_if_p->htrans = AHBTRANS_BUSY;
            hdl_if_p->hwrite = m_burst.hwrite;
            hdl_if_p->hsize = m_burst.hsize;
            hdl_if_p->hburst = m_burst.hburst;
            hdl_if_p->hprot = m_burst.hprot;
            m_drivenLock = idleLock();
        } else {
            hdl_if_p->hsel = false;
            hdl_if_p->haddr = VL_ADDR_T(0);
            hdl_if_p->htrans = AHBTRANS_IDLE;
            hdl_if_p->hwrite = false;
            hdl_if_p->hsize = 0;
            hdl_if_p->hburst = 0;
            hdl_if_p->hprot = 0;
            m_drivenLock = idleLock();
        }
        hdl_if_p->hmastlock = m_drivenLock;
    }

    ahb_channel<ADDR_T, DATA_T> *m_chnl = nullptr;
    sc_event m_offer;
    sc_event m_followHready;
    std::optional<transfer> m_ap; // offered, on the address-phase pins
    std::optional<transfer> m_dp; // taken, in its data phase
    std::deque<pendingResp> m_resp;
    sc_event m_respAdded;
    uint64_t m_respSent = 0;
    bool m_abandonSeq = false; // a reset ended a burst whose SEQ beats the model may still send

    // The burst of the last transfer driven.
    ahbAddrSt<ADDR_T> m_burst;   // its control signals
    bool m_burstLock = false;    // its lock bit
    int m_beats_left = 0;        // beats still to come, -1 for INCR
    VL_ADDR_T m_next_addr;       // address of its next beat

    bool m_drivenLock = false;      // HMASTLOCK as last driven
    bool m_lastCycleLocked = false; // HMASTLOCK of the last cycle hreadyout ended
    bool m_lockEdgeSeen = false;
    sc_time m_lockEdge;             // the edge lockEdge() last recorded

    bfmSameClockAnswer m_clock;
    // Drives IDLE from the delta after rst_n falls; resetAbandon() ends the
    // transfers at the first edge in reset.
    bfmDrivenBeat m_beat{m_clock, clk, rst_n, [this] { driveIdle(); }};
    sc_time m_sampled; // where waitReady() last found hreadyout high
    bfmReadyLowered m_lowered;
    bfmReadDataChanged<std::pair<VL_DATA_T, bool>> m_readChanged;
    bfmContractCheck m_unwaited;

};

#endif /* AHB_BFM_H_ */
