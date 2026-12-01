#ifndef AHB_BFM_H_
#define AHB_BFM_H_

// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE

#include "systemc.h"
#include "ahb_channel.h"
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
    sc_signal<VL_DATA_T> hrdata;
    sc_signal<bool> hresp;
};

// Bridge for an RTL manager. The BFM is the subordinate on the pins and the
// manager on the model channel. It takes a transfer at a clock edge where
// hready is high, hsel is high and htrans is NONSEQ or SEQ, and holds hready low
// until the model responds. IDLE and BUSY get a zero-wait OKAY.
template<typename ADDR_T, typename DATA_T, typename VL_ADDR_T, typename VL_DATA_T>
class ahb_src_bfm: public sc_module {

public:

    ahb_out<ADDR_T, DATA_T> if_p;
    sc_port<ahb_hdl_if<VL_ADDR_T, VL_DATA_T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;

    SC_HAS_PROCESS (ahb_src_bfm);

    ahb_src_bfm(sc_module_name modulename) :
        m_held(name()),
        m_complete([this] { complete(); }) {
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
    }

    // A read goes to the model at the edge that takes its address. A write
    // goes at the sample point of its first data-phase clock, once the manager
    // has hwdata on the pins, so a model that answers in zero time still gives
    // zero wait states. hready falls one time-resolution step after the edge
    // unless the model has answered by then, and rises as the model answers
    // while the clock is high, or one step after the next rising edge.
    void bfm_driver_thread() {
        const sc_time step = sc_get_time_resolution();
        hdl_if_p->hready = true;
        hdl_if_p->hresp = false;
        hdl_if_p->hrdata = VL_DATA_T(0);
        do { wait(clk.posedge_event()); } while (!rst_n);
        m_clock.rose();
        // The edge that releases reset can already end an address phase, so
        // each pass samples the edge it starts on.
        while (true) {
            const _ahbTransT htrans = (_ahbTransT) hdl_if_p->htrans.read().to_uint();
            const bool taken = rst_n && hdl_if_p->hsel && (htrans == AHBTRANS_NONSEQ || htrans == AHBTRANS_SEQ);
            if (taken) {
                m_addr.haddr.sc_unpack(hdl_if_p->haddr);
                m_addr.htrans = htrans;
                m_addr.hwrite = hdl_if_p->hwrite;
                m_addr.hsize = (_ahbSizeT) hdl_if_p->hsize.read().to_uint();
                m_addr.hburst = (_ahbBurstT) hdl_if_p->hburst.read().to_uint();
                m_addr.hprot = (_ahbProtT) hdl_if_p->hprot.read().to_uint();
                m_addr.hmastlock = hdl_if_p->hmastlock;
                if (!m_addr.hwrite) {
                    m_complete.start();
                }
            }
            wait(step);
            hdl_if_p->hresp = false;
            hdl_if_p->hrdata = VL_DATA_T(0);
            if (taken) {
                serve();
            } else {
                wait(clk.posedge_event());
                m_clock.rose();
            }
        }
    }

    void request_monitor() {
        m_clock.rose();
        if (rst_n && m_held.inCall_ && sc_time_stamp() > m_held.takeTime_) {
            pinsT now = pins();
            adopt(now);
            m_held.monitor(true, now);
        }
    }

    void clock_fall() {
        m_clock.fell();
    }

private:

    // One time-resolution step after the edge that took m_addr, up to the edge
    // that ends its data phase.
    void serve() {
        if (m_addr.hwrite) {
            hdl_if_p->hready = false;
            m_clock.driving();
            // Until a high phase has been measured there is no sample point,
            // and hwdata is read here.
            m_clock.waitSamplePointInClock(clk);
            m_held.take({false, VL_ADDR_T(0), 0, hdl_if_p->hwdata.read()});
            m_wdata.sc_unpack(hdl_if_p->hwdata);
            m_complete.start();
        } else {
            m_held.take({false, VL_ADDR_T(0), 0, VL_DATA_T(0)});
            if (m_complete.busy_) {
                hdl_if_p->hready = false;
                m_clock.driving();
            }
        }
        m_held.inCall_ = true;
        m_complete.waitDone();
        m_held.inCall_ = false;
        if (!clk.read()) {
            waitEdge(false);
            wait(sc_get_time_resolution());
        }
        if (!m_addr.hwrite) {
            hdl_if_p->hrdata = VL_DATA_T(m_resp.hrdata.sc_pack());
        }
        if (m_resp.hresp) {
            // ERROR takes two cycles, the first with hready low.
            hdl_if_p->hresp = true;
            hdl_if_p->hready = false;
            m_clock.driving();
            waitEdge(false);
            wait(sc_get_time_resolution());
        }
        hdl_if_p->hready = true;
        m_clock.driving();
        waitEdge(m_resp.hresp);
    }

    // The channel's timed delay runs here, so the driver keeps hready low
    // through it.
    void complete() {
        if_p->sendAddr(m_addr, m_wdata);
        if_p->receiveResp(m_resp);
    }

    void waitEdge(bool errorEnd) {
        wait(clk.posedge_event());
        m_clock.rose();
        if (rst_n) {
            pinsT now = pins();
            adopt(now);
            if (errorEnd) {
                // The manager may cancel the next transfer in the second ERROR
                // cycle, so only hwdata is held.
                now = {std::get<0>(m_held.taken_), std::get<1>(m_held.taken_), std::get<2>(m_held.taken_), std::get<3>(now)};
            }
            m_held.check(true, now);
        }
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
    bfmSameClockAnswer m_clock;
    bfmHeldRequest<pinsT> m_held;
    bfmCompleter m_complete;

};

// Bridge for an RTL subordinate. The BFM is the manager on the pins and the
// subordinate on the model channel. It drives the address phase of the next
// transfer during the data phase of the current one, holds the address phase
// and hwdata while hready is low, and carries on after an ERROR response.
// When the model has no transfer ready it drives BUSY inside a burst that has
// beats left or is an open INCR, with the burst's control and the next beat's
// address, and IDLE with hsel low otherwise. hmastlock keeps the value of the
// last transfer, so a locked sequence stays locked across those cycles.
template<typename ADDR_T, typename DATA_T, typename VL_ADDR_T, typename VL_DATA_T>
class ahb_dst_bfm: public sc_module {

public:

    ahb_in<ADDR_T, DATA_T> if_p;
    sc_port<ahb_hdl_if<VL_ADDR_T, VL_DATA_T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;

    SC_HAS_PROCESS (ahb_dst_bfm);

    ahb_dst_bfm(sc_module_name modulename) :
        m_lowered(name()),
        m_readChanged(name()),
        m_unwaited(name(), "SystemC was not waiting for a response when the HDL ended the data phase", "data phases",
                   false, true) {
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
        m_chnl = dynamic_cast<ahb_channel<ADDR_T, DATA_T> *>(if_p.get_interface());
        Q_ASSERT_CTX(m_chnl != nullptr, name(), "BFM is bound to an interface that is not an ahb_channel");
        if_p->setExternalEvent(&m_offer);
        m_chnl->setRespHdlWriter();
    }

    virtual void end_of_simulation() {
        m_lowered.report();
        m_readChanged.report();
        m_unwaited.report();
    }

    // A transfer stays the model's until the HDL takes it. The BFM drives the
    // offered transfer's address phase and completes the model's sendAddr() at
    // the sample point of the clock whose closing edge takes it, with hready
    // high (as bfmSameClockAnswer::waitTaken() does). That edge also ends the
    // data phase of the transfer before, whose response the BFM reads at the
    // same sample point. --delay on sendAddr() shows on the pins as IDLE or
    // BUSY, the stalls AHB lets a manager make.
    void bfm_driver_thread() {
        m_burst.hmastlock = false;
        driveAddr();
        hdl_if_p->hwdata = VL_DATA_T(0);
        do { wait(clk.posedge_event()); } while (!rst_n);
        m_clock.rose();
        auto ready = [this] { return hdl_if_p->hready.read(); };
        while (true) {
            if (!m_ap) {
                takeOffered();
            }
            driveAddr();
            hdl_if_p->hwdata = m_dp && m_dp->addr.hwrite ? VL_DATA_T(m_dp->wdata.sc_pack()) : VL_DATA_T(0);
            m_clock.driving();
            if (!m_ap && !m_dp) {
                ahbAddrSt<ADDR_T> addr;
                DATA_T wdata;
                while (!m_chnl->offered(addr, wdata)) {
                    wait(m_offer);
                }
                m_clock.waitDrivePoint(clk);
                continue;
            }
            const bool certain = waitReady();
            resetCheck();
            const bool ended = m_dp.has_value();
            if (ended) {
                pendingResp r;
                r.resp.hresp = hdl_if_p->hresp;
                if (!m_dp->addr.hwrite) {
                    r.resp.hrdata.sc_unpack(hdl_if_p->hrdata);
                }
                r.endedAt = sc_time_stamp();
                Q_ASSERT_CTX(m_resp.empty() || m_unwaited.count_ != 0, name(),
                             "ahb_dst_bfm holds a second response with no unwaited-response break");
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
                if (m_clock.waitTakenEdge(clk, rst_n, ready, m_lowered)) {
                    if (ended && rst_n.read()) {
                        m_readChanged.check(&m_clock, readPins());
                    }
                } else {
                    do {
                        wait(clk.posedge_event());
                        m_clock.rose();
                    } while (!ready());
                }
                resetCheck();
            }
            m_dp = m_ap;
            m_ap.reset();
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
            // through the IDLE cycles before it.
            while (!waiting() && m_chnl->addrEntered() != m_chnl->addrTaken() &&
                   m_chnl->addrTakenTime() != sc_time_stamp()) {
                wait(m_chnl->addrTakenEvent() | m_chnl->respEnteredEvent());
            }
            if (!waitInTimeStep(m_chnl->respEnteredEvent(), waiting)) {
                m_unwaited.fail(m_resp.front().endedAt);
            }
            if_p->sendResp(m_resp.front().resp);
            m_resp.pop_front();
            m_respSent++;
        }
    }

    void edge_monitor() {
        m_clock.rose();
    }

    void clock_fall() {
        m_clock.fell();
    }

private:

    struct transfer {
        ahbAddrSt<ADDR_T> addr;
        DATA_T wdata;
    };
    struct pendingResp {
        ahbRespSt<DATA_T> resp;
        sc_time endedAt;
    };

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

    void resetCheck() {
        Q_ASSERT(rst_n || (!m_ap && !m_dp), "ahb reset during a transfer is not supported");
    }

    std::pair<VL_DATA_T, bool> readPins() const {
        return {m_dp->addr.hwrite ? VL_DATA_T(0) : hdl_if_p->hrdata.read(), hdl_if_p->hresp.read()};
    }

    void takeOffered() {
        transfer t;
        if (m_chnl->offered(t.addr, t.wdata)) {
            m_ap = t;
            startBeat(t.addr);
        }
    }

    // At a sample point with hready high: a transfer the model offers in a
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
    // carry: true at a sample point with hready high, false at a rising edge
    // with hready high that no sample point foresaw. A transfer the model
    // offers by the sample point goes on an IDLE or BUSY address phase at once.
    bool waitReady() {
        const sc_time step = sc_get_time_resolution();
        while (true) {
            if (clk.read() && m_clock.high_ > step) {
                const sc_time at = m_clock.rise_ + m_clock.high_ - step;
                while (!m_ap && sc_time_stamp() < at) {
                    wait(at - sc_time_stamp(), m_offer);
                    takeOffered();
                    if (m_ap) {
                        driveAddr();
                        m_clock.driving();
                    }
                }
            }
            if (m_clock.waitSamplePointInClock(clk) && hdl_if_p->hready) {
                m_clock.sampled_ = sc_time_stamp();
                return true;
            }
            wait(clk.posedge_event());
            m_clock.rose();
            resetCheck();
            if (hdl_if_p->hready) {
                return false;
            }
            if (!m_ap) {
                takeOffered();
                if (m_ap) {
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

    void startBeat(const ahbAddrSt<ADDR_T> &addr) {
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
            if (m_beats_left > 0) {
                m_beats_left--;
            }
        }
        m_burst = addr;
        m_next_addr = beatAfter(addr.haddr.sc_pack(), addr.hsize, addr.hburst);
        // A burst never crosses a 1KB boundary, so an incrementing burst whose
        // next beat would start a new 1KB block has no next beat.
        const int bits = std::min(m_next_addr.length(), 10);
        if (!isWrap(addr.hburst) && m_next_addr.range(bits - 1, 0).to_uint64() == 0) {
            m_beats_left = 0;
        }
    }

    void driveAddr() {
        if (m_ap) {
            hdl_if_p->hsel = true;
            hdl_if_p->haddr = m_ap->addr.haddr.sc_pack();
            hdl_if_p->htrans = m_ap->addr.htrans;
            hdl_if_p->hwrite = m_ap->addr.hwrite;
            hdl_if_p->hsize = m_ap->addr.hsize;
            hdl_if_p->hburst = m_ap->addr.hburst;
            hdl_if_p->hprot = m_ap->addr.hprot;
            hdl_if_p->hmastlock = m_ap->addr.hmastlock;
        } else if (m_beats_left != 0) {
            hdl_if_p->hsel = true;
            hdl_if_p->haddr = m_next_addr;
            hdl_if_p->htrans = AHBTRANS_BUSY;
            hdl_if_p->hwrite = m_burst.hwrite;
            hdl_if_p->hsize = m_burst.hsize;
            hdl_if_p->hburst = m_burst.hburst;
            hdl_if_p->hprot = m_burst.hprot;
            hdl_if_p->hmastlock = m_burst.hmastlock;
        } else {
            hdl_if_p->hsel = false;
            hdl_if_p->haddr = VL_ADDR_T(0);
            hdl_if_p->htrans = AHBTRANS_IDLE;
            hdl_if_p->hwrite = false;
            hdl_if_p->hsize = 0;
            hdl_if_p->hburst = 0;
            hdl_if_p->hprot = 0;
            hdl_if_p->hmastlock = m_burst.hmastlock;
        }
    }

    ahb_channel<ADDR_T, DATA_T> *m_chnl = nullptr;
    sc_event m_offer;
    std::optional<transfer> m_ap; // offered, on the address-phase pins
    std::optional<transfer> m_dp; // taken, in its data phase
    std::deque<pendingResp> m_resp;
    sc_event m_respAdded;
    uint64_t m_respSent = 0;

    // The burst of the last transfer driven.
    ahbAddrSt<ADDR_T> m_burst;   // its control signals
    int m_beats_left = 0;        // beats still to come, -1 for INCR
    VL_ADDR_T m_next_addr;       // address of its next beat

    bfmSameClockAnswer m_clock;
    bfmReadyLowered m_lowered;
    bfmReadDataChanged<std::pair<VL_DATA_T, bool>> m_readChanged;
    bfmContractCheck m_unwaited;

};

#endif /* AHB_BFM_H_ */
