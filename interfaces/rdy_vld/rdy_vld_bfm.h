#ifndef RDY_VLD_BFM_H_
#define RDY_VLD_BFM_H_

// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE

#include "systemc.h"
#include "bfmClockEdge.h"
#include <optional>
#include "rdy_vld_channel.h"
#include "rdy_vld_src_driver.h"
#include "bfmContractCheck.h"

template<typename VL_DATA_T>
struct rdy_vld_hdl_if: public sc_interface {
    sc_signal<bool> vld;
    sc_signal<VL_DATA_T> data;
    sc_signal<bool> rdy;
};

template<typename DATA_T, typename VL_DATA_T>
class rdy_vld_src_bfm: public sc_module {

public:

    rdy_vld_out<DATA_T> if_p;
    sc_port<rdy_vld_hdl_if<VL_DATA_T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;

    SC_HAS_PROCESS (rdy_vld_src_bfm);

    rdy_vld_src_bfm(sc_module_name modulename) :
        m_lostBeats(name(), "HDL transferred a beat the BFM did not sample", "beats"),
        m_scStalls(name(), "SystemC stalled a backpressure: false producer", "clock edges", false, true),
        m_withdrawn(name(), "HDL lowered vld or changed the beat between an edge with rdy low and the next edge", "clock edges", false, true),
        m_paced(name()) {
        bfmClocks::add(if_p, clk, &m_clock, true);
        SC_THREAD(bfm_driver_thread);
        bfmEdgeHub::on(clk, true, [this] { transfer_monitor(); });
        bfmEdgeHub::onClockOnly(clk, false, [this] { clock_fall(); });
    }

    virtual void end_of_elaboration() {
        m_noBackpressure = bfmNoBackpressure(if_p.get_interface(), name());
        if_p->setCycleTransaction();
        m_chnl = dynamic_cast<rdy_vld_channel<DATA_T> *>(bfmChannel(if_p.get_interface()));
        Q_ASSERT_CTX(m_chnl != nullptr, name(), "BFM is bound to an interface that is not a rdy_vld_channel");
        m_paced.port_ = m_chnl->name();
        m_vldPtr = &hdl_if_p->vld.read();
        m_rdyPtr = &hdl_if_p->rdy.read();
        m_rstPtr = &rst_n.read();
        m_paced.timed_ = m_chnl;
        m_driver.emplace(*m_chnl, clk, rst_n, hdl_if_p->vld, hdl_if_p->rdy, m_clock, m_withdrawn,
                         [this](DATA_T &data) { bfmUnpackFromSig(hdl_if_p->data, data); });
    }

    virtual void end_of_simulation() {
        checkLostBeats(m_sampledBeats);
        m_lostBeats.report();
        m_scStalls.report();
        m_withdrawn.report();
    }

    void bfm_driver_thread() {
        bfmClockActive _clkAct(clk);
        wait(SC_ZERO_TIME);
        m_driver->waitLiveEdge();
        m_driver->run([this](DATA_T &data) {
            m_paced.transfer(sc_time_stamp(), m_chnl->readEnteredTime(), m_chnl->readEnteredDelta(),
                             m_chnl->readEnteredProcess());
            // A beat sampled in reset is still delivered, but the monitor
            // counts only transfers out of reset.
            if (rst_n) {
                m_sampledBeats++;
                m_lastSampleTime = sc_time_stamp();
            }
            if_p->writeClocked(data);
        }, nullptr);
    }

    // The driver wakes on the same edge in either order, so this checks the
    // beats sampled up to the previous edge before counting this edge.
    void transfer_monitor() {
        m_clock.rose();
        const sc_time &now = m_clock.rise();
        m_driver->sampleEdge();
        checkLostBeats(m_sampledBeats - (m_lastSampleTime == now ? 1 : 0));
        m_lastEdge = now;
        m_paced.edge(now);
        if (!(*m_vldPtr) || !(*m_rstPtr)) {
            return;
        }
        if (*m_rdyPtr) {
            m_hdlBeats++;
        } else if (m_noBackpressure) {
            m_scStalls.fail(now);
        }
    }

    void clock_fall() {
        m_clock.fell();
    }

private:

    void checkLostBeats(uint64_t sampledBeats) {
        while (m_hdlBeats > sampledBeats + m_lostBeats.count_) {
            m_lostBeats.fail(m_lastEdge);
        }
    }

    bfmSameClockAnswer m_clock;
    rdy_vld_channel<DATA_T> *m_chnl = nullptr;
    std::optional<rdyVldSrcDriver<DATA_T>> m_driver;
    const bool *m_vldPtr = nullptr;
    const bool *m_rdyPtr = nullptr;
    const bool *m_rstPtr = nullptr;
    bool m_noBackpressure = false;
    uint64_t m_hdlBeats = 0;
    uint64_t m_sampledBeats = 0;
    sc_time m_lastSampleTime;
    sc_time m_lastEdge;
    bfmContractCheck m_lostBeats;
    bfmContractCheck m_scStalls;
    bfmContractCheck m_withdrawn;
    bfmClockPaced m_paced;

};

template<typename DATA_T, typename VL_DATA_T>
class rdy_vld_dst_bfm: public sc_module {

public:

    rdy_vld_in<DATA_T> if_p;
    sc_port<rdy_vld_hdl_if<VL_DATA_T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;

    SC_HAS_PROCESS (rdy_vld_dst_bfm);

    rdy_vld_dst_bfm(sc_module_name modulename) :
        m_stalls(name(), "HDL stalled a backpressure: false interface", "clock edges"),
        m_lowered(name()),
        m_paced(name()) {
        bfmClocks::add(if_p, clk, &m_clock, true);
        SC_THREAD(bfm_driver_thread);
        bfmEdgeHub::on(clk, true, [this] { edge_monitor(); });
        bfmEdgeHub::onClockOnly(clk, false, [this] { clock_fall(); });
    }

    virtual void end_of_elaboration() {
        m_noBackpressure = bfmNoBackpressure(if_p.get_interface(), name());
        if_p->setCycleTransaction();
        m_chnl = dynamic_cast<rdy_vld_channel<DATA_T> *>(bfmChannel(if_p.get_interface()));
        Q_ASSERT_CTX(m_chnl != nullptr, name(), "BFM is bound to an interface that is not a rdy_vld_channel");
        m_paced.port_ = m_chnl->name();
        m_paced.timed_ = m_chnl;
        if_p->setExternalEvent(&m_offer);
        m_chnl->setBfmWatched();
    }

    virtual void end_of_simulation() {
        m_stalls.report();
        m_lowered.report();
    }

    // A value stays the writer's until the HDL is certain to take it. The
    // BFM shows the offered value on the pins from a point in the clock's high
    // phase and reads it at a sample point before the edge that transfers
    // it (bfmSameClockAnswer::waitTaken()), so the writer blocks as it would
    // on the RTL's output register and the BFM holds no value of its own. A
    // value whose rdy falls after that read is held on the pins until the HDL
    // takes it, as the writer's would have been. A reset takes the value off
    // the pins until the first edge out of it (bfmDrivenBeat). A multicycle
    // channel's burst is read when its first beat goes on the pins.
    void bfm_driver_thread() {
        bfmClockActive _clkAct(clk);
        DATA_T data;
        const VL_DATA_T zeroData(0);
        VL_DATA_T packData(0);
        bfmDrivenBeat beat(m_clock, clk, rst_n, [this, &zeroData] {
            hdl_if_p->vld = 0;
            hdl_if_p->data = zeroData;
        }, [this, &data, &packData] {
            hdl_if_p->vld = 1;
            bfmPackToSig(hdl_if_p->data, packData, data);
        });
        wait(SC_ZERO_TIME);
        do { wait(clk.posedge_event()); } while (!rst_n);
        m_clock.rose();
        while (true) {
            // The beat just taken leaves the pins one step after its edge,
            // where the next one goes on them.
            beat.lower();
            if (m_chnl->isMultiCycle()) {
                {
                    bfmClockIdle _idle(m_clock.shared());
                    if_p->readClocked(data);
                }
                beat.raise();
                do {
                    beat.heldEdge();
                    stallCheck();
                } while (!hdl_if_p->rdy);
                continue;
            }
            while (!m_chnl->offered(data)) {
                bfmClockIdle _idle(m_clock.shared());
                wait(m_offer);
            }
            beat.raise();
            const sc_time writeTime = m_chnl->writeEnteredTime();
            const sc_dt::uint64 writeDelta = m_chnl->writeEnteredDelta();
            const sc_object *writer = m_chnl->writeEnteredProcess();
            auto rdy = [this] { return hdl_if_p->rdy.read(); };
            sc_time sampled;
            const bool certain = m_noBackpressure
                ? m_clock.waitTaken(beat, rdy, [this] { stallCheck(); }, sampled)
                : m_clock.waitTakenIdle(beat, rdy, [this] { stallCheck(); }, [](uint64_t) {},
                                        hdl_if_p->rdy.value_changed_event(), sampled);
            if_p->read(data);
            if (certain && !m_clock.waitTakenEdge(beat, rdy, sampled, m_lowered, hdl_if_p->rdy.value_changed_event())) {
                do {
                    beat.heldEdge();
                } while (!hdl_if_p->rdy);
            }
            m_paced.transfer(sc_time_stamp(), writeTime, writeDelta, writer);
        }
    }

    void edge_monitor() {
        m_clock.rose();
        m_paced.edge(m_clock.rise());
    }

    void clock_fall() {
        m_clock.fell();
    }

private:

    void stallCheck() {
        if (m_noBackpressure && rst_n && !hdl_if_p->rdy) {
            m_stalls.fail(sc_time_stamp());
        }
    }

    rdy_vld_channel<DATA_T> *m_chnl = nullptr;
    sc_event m_offer;
    bool m_noBackpressure = false;
    bfmContractCheck m_stalls;
    bfmReadyLowered m_lowered;
    bfmClockPaced m_paced;
    bfmSameClockAnswer m_clock;

};

#endif /* RDY_VLD_BFM_H_ */
