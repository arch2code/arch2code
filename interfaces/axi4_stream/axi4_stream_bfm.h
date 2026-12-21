#ifndef AXI4_STREAM_BFM_H_
#define AXI4_STREAM_BFM_H_

// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE

#include "systemc.h"
#include "bfmClockEdge.h"
#include <optional>
#include "axi4_stream_channel.h"
#include "rdy_vld_src_driver.h"
#include "bfmContractCheck.h"
#include "optionalPayload.h"

// bfmSameBeat() for a stream beat, which has no sc_pack(): the fields are
// compared as the pins carry them, so a payload needs no operator==.
template <typename TDATA, typename TID, typename TDEST, typename TUSER>
inline bool bfmSameBeat(const axi4StreamInfoSt<TDATA, TID, TDEST, TUSER> &a,
                        const axi4StreamInfoSt<TDATA, TID, TDEST, TUSER> &b) {
    if constexpr (hasOptionalPayload<TUSER>) {
        if (!(a.tuser.sc_pack() == b.tuser.sc_pack())) {
            return false;
        }
    }
    return a.tdata.sc_pack() == b.tdata.sc_pack() && a.tstrb.sc_pack() == b.tstrb.sc_pack() &&
           a.tkeep.sc_pack() == b.tkeep.sc_pack() && a.tid.sc_pack() == b.tid.sc_pack() &&
           a.tlast == b.tlast && a.tdest.sc_pack() == b.tdest.sc_pack();
}

// The TUSER sideband is optional, so both of its template arguments sit in the
// argument tail: the payload type TUSER_T and the Verilated bridge type
// VL_TUSER_T. TUSER is a real interface signal, so the HDL boundary keeps a
// tuser port whether or not a payload is bound. When none is, VL_TUSER_T
// defaults to the one-bit placeholder the SystemVerilog interface declares and
// nothing ever drives or samples it.
template<typename VL_TDATA_T, typename VL_TID_T, typename VL_TDEST_T, typename VL_TSTRB_T, typename VL_TKEEP_T,
typename VL_TUSER_T = bool>
struct axi4_stream_hdl_if: public sc_interface {
    sc_signal<bool> tvalid;
    sc_signal<bool> tready;
    sc_signal<VL_TDATA_T> tdata;
    sc_signal<VL_TSTRB_T> tstrb;
    sc_signal<VL_TKEEP_T> tkeep;
    sc_signal<bool> tlast;
    sc_signal<VL_TID_T> tid;
    sc_signal<VL_TDEST_T> tdest;
    sc_signal<VL_TUSER_T> tuser;
};

template<typename TDATA_T, typename TID_T, typename TDEST_T,
typename VL_TDATA_T, typename VL_TID_T, typename VL_TDEST_T, typename VL_TSTRB_T, typename VL_TKEEP_T,
typename VL_TUSER_T = bool, typename TUSER_T = std::monostate>
class axi4_stream_src_bfm: public sc_module {

public:

    axi4_stream_out<TDATA_T, TID_T, TDEST_T, TUSER_T> if_p;
    sc_port<axi4_stream_hdl_if<VL_TDATA_T, VL_TID_T, VL_TDEST_T, VL_TSTRB_T, VL_TKEEP_T, VL_TUSER_T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;

    SC_HAS_PROCESS (axi4_stream_src_bfm);

    axi4_stream_src_bfm(sc_module_name modulename) :
        m_lostBeats(name(), "HDL transferred a beat the BFM did not sample", "beats"),
        m_scStalls(name(), "SystemC stalled a backpressure: false producer", "clock edges", false, true),
        m_tlast(name(), "HDL drove TLAST off the end of a burst", "beats", false, true),
        m_withdrawn(name(), "HDL lowered TVALID or changed the beat between an edge with TREADY low and the next edge", "clock edges", false, true),
        m_paced(name()) {
        bfmClocks::add(if_p, clk, &m_clock);
        SC_THREAD(bfm_driver_thread);
        bfmEdgeHub::on(clk, true, [this] { transfer_monitor(); });
        bfmEdgeHub::on(clk, false, [this] { clock_fall(); });
        SC_METHOD(reset_assert);
        sensitive << rst_n.neg();
        dont_initialize();
    }

    virtual void end_of_elaboration() {
        m_chnl = dynamic_cast<axi4_stream_channel<TDATA_T, TID_T, TDEST_T, TUSER_T> *>(bfmChannel(if_p.get_interface()));
        Q_ASSERT_CTX(m_chnl != nullptr, name(), "BFM is bound to an interface that is not an axi4_stream_channel");
        m_noBackpressure = bfmNoBackpressure(m_chnl->m_tx_out.get_interface(), name());
        if_p->setCycleTransaction(PORTTYPE_OUT);
        m_tx = dynamic_cast<rdy_vld_channel<axi4StreamInfoSt<TDATA_T, TID_T, TDEST_T, TUSER_T>> *>(m_chnl->m_tx_in.get_interface());
        Q_ASSERT_CTX(m_tx != nullptr, name(), "axi4_stream channel does not carry its beats on a rdy_vld_channel");
        m_paced.port_ = m_chnl->name();
        m_paced.timed_ = m_tx;
        m_driver.emplace(*m_tx, clk, rst_n, hdl_if_p->tvalid, hdl_if_p->tready, m_clock, m_withdrawn, [this](infoT &tinfo) {
            tinfo.tdata.sc_unpack(hdl_if_p->tdata);
            tinfo.tstrb.sc_unpack(hdl_if_p->tstrb);
            tinfo.tkeep.sc_unpack(hdl_if_p->tkeep);
            tinfo.tlast = (bool) hdl_if_p->tlast.read();
            tinfo.tid.sc_unpack(hdl_if_p->tid);
            tinfo.tdest.sc_unpack(hdl_if_p->tdest);
            if constexpr (hasOptionalPayload<TUSER_T>) { tinfo.tuser.sc_unpack(hdl_if_p->tuser); }
        });
    }

    virtual void end_of_simulation() {
        checkLostBeats(m_sampledBeats);
        m_lostBeats.report();
        m_scStalls.report();
        m_tlast.report();
        m_withdrawn.report();
    }

    // On a multicycle channel each burst is one packet. On api_list_size
    // TLAST ends the burst; on fixed_size and api_list_tracker the HDL must
    // drive TLAST on the burst's last beat and on no other. On fixed_size the
    // BFM reports a TLAST out of place and passes the beat on with the TLAST
    // the burst position gives.
    void bfm_driver_thread() {
        wait(SC_ZERO_TIME);
        m_driver->waitLiveEdge();
        m_driver->run([this](infoT &tinfo) {
            m_paced.transfer(sc_time_stamp(), m_tx->readEnteredTime(), m_tx->readEnteredDelta(),
                             m_tx->readEnteredProcess());
            // A beat sampled in reset is still delivered, but the monitor
            // counts only transfers out of reset.
            if (rst_n) {
                m_sampledBeats++;
                m_lastSampleTime = sc_time_stamp();
            }
            if (!m_tx->isMultiCycle()) {
                if_p->sendInfo(tinfo);
                return;
            }
            if (m_chnl->burstEndsAtTlast()) {
                if_p->sendInfoCycle(tinfo);
                return;
            }
            const bool tlast = tinfo.tlast;
            const sc_time edge = sc_time_stamp();
            // On fixed_size the beat goes on with TLAST where the burst ends,
            // so a TLAST fault stops at the check below.
            const uint32_t fixed = m_chnl->fixedBurstBeats();
            if (fixed != 0) {
                tinfo.tlast = uint32_t(m_tx->getWriteCycle()) + 1 == fixed;
            }
            if_p->sendInfoCycle(tinfo);
            const bool burstEnd = m_tx->getWriteCycle() == 0;
            if (tlast != burstEnd) {
                m_tlast.fail(edge, std::format(", TLAST {} on {} beat", int(tlast), burstEnd ? "the last" : "a middle"));
            }
        }, nullptr);
    }

    // The driver wakes on the same edge in either order, so this checks the
    // beats sampled up to the previous edge before counting this edge.
    void transfer_monitor() {
        m_clock.rose();
        m_driver->sampleEdge();
        checkLostBeats(m_sampledBeats - (m_lastSampleTime == sc_time_stamp() ? 1 : 0));
        m_lastEdge = sc_time_stamp();
        m_paced.edge(m_lastEdge);
        if (!rst_n || !hdl_if_p->tvalid) {
            return;
        }
        if (hdl_if_p->tready) {
            m_hdlBeats++;
        } else if (m_noBackpressure) {
            m_scStalls.fail(sc_time_stamp());
        }
    }

    void clock_fall() {
        m_clock.fell();
    }

    // A reset ends the packet in progress; the next packet starts afresh.
    void reset_assert() {
        m_chnl->dropCycleBeats();
    }

private:

    void checkLostBeats(uint64_t sampledBeats) {
        while (m_hdlBeats > sampledBeats + m_lostBeats.count_) {
            m_lostBeats.fail(m_lastEdge);
        }
    }

    using infoT = axi4StreamInfoSt<TDATA_T, TID_T, TDEST_T, TUSER_T>;

    bfmSameClockAnswer m_clock;
    axi4_stream_channel<TDATA_T, TID_T, TDEST_T, TUSER_T> * m_chnl;
    rdy_vld_channel<infoT> * m_tx;
    std::optional<rdyVldSrcDriver<infoT>> m_driver;
    bool m_noBackpressure = false;
    uint64_t m_hdlBeats = 0;
    uint64_t m_sampledBeats = 0;
    sc_time m_lastSampleTime;
    sc_time m_lastEdge;
    bfmContractCheck m_lostBeats;
    bfmContractCheck m_scStalls;
    bfmContractCheck m_tlast;
    bfmContractCheck m_withdrawn;
    bfmClockPaced m_paced;

};

template<typename TDATA_T, typename TID_T, typename TDEST_T,
typename VL_TDATA_T, typename VL_TID_T, typename VL_TDEST_T, typename VL_TSTRB_T, typename VL_TKEEP_T,
typename VL_TUSER_T = bool, typename TUSER_T = std::monostate>
class axi4_stream_dst_bfm: public sc_module {

public:

    axi4_stream_in<TDATA_T, TID_T, TDEST_T, TUSER_T> if_p;
    sc_port<axi4_stream_hdl_if<VL_TDATA_T, VL_TID_T, VL_TDEST_T, VL_TSTRB_T, VL_TKEEP_T, VL_TUSER_T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;

    SC_HAS_PROCESS (axi4_stream_dst_bfm);

    axi4_stream_dst_bfm(sc_module_name modulename) :
        m_stalls(name(), "HDL stalled a backpressure: false interface", "clock edges"),
        m_lowered(name()),
        m_paced(name()) {
        bfmClocks::add(if_p, clk, &m_clock);
        SC_THREAD(bfm_driver_thread);
        bfmEdgeHub::on(clk, true, [this] { edge_monitor(); });
        bfmEdgeHub::on(clk, false, [this] { clock_fall(); });
    }

    virtual void end_of_elaboration() {
        m_chnl = dynamic_cast<axi4_stream_channel<TDATA_T, TID_T, TDEST_T, TUSER_T> *>(bfmChannel(if_p.get_interface()));
        Q_ASSERT_CTX(m_chnl != nullptr, name(), "BFM is bound to an interface that is not an axi4_stream_channel");
        m_noBackpressure = bfmNoBackpressure(m_chnl->m_tx_out.get_interface(), name());
        if_p->setCycleTransaction(PORTTYPE_IN);
        m_tx = dynamic_cast<rdy_vld_channel<axi4StreamInfoSt<TDATA_T, TID_T, TDEST_T, TUSER_T>> *>(m_chnl->m_tx_in.get_interface());
        Q_ASSERT_CTX(m_tx != nullptr, name(), "axi4_stream channel does not carry its beats on a rdy_vld_channel");
        if_p->setExternalEvent(&m_offer);
        m_tx->setBfmWatched();
        m_paced.port_ = m_chnl->name();
        m_paced.timed_ = m_tx;
    }

    virtual void end_of_simulation() {
        m_stalls.report();
        m_lowered.report();
    }

    // A beat stays the writer's until the HDL is certain to take it. The BFM
    // shows the offered beat on the pins from a point in the clock's high
    // phase and reads it at a sample point before the edge that transfers
    // it (bfmSameClockAnswer::waitTaken()), so the writer blocks as it would
    // on the RTL's output register and the BFM holds no beat of its own. A
    // beat whose tready falls after that read is held on the pins until the
    // HDL takes it, as the writer's would have been. A reset takes the beat
    // off the pins until the first edge out of it (bfmDrivenBeat). A
    // multicycle channel's burst is read when its first beat goes on the
    // pins, and TLAST marks the burst's last beat.
    void bfm_driver_thread() {
        axi4StreamInfoSt<TDATA_T, TID_T, TDEST_T, TUSER_T> tinfo;
        bfmDrivenBeat beat(m_clock, clk, rst_n, [this] {
            hdl_if_p->tvalid = 0;
            hdl_if_p->tdata = VL_TDATA_T(0);
            hdl_if_p->tstrb = VL_TDATA_T(0);
            hdl_if_p->tkeep = VL_TDATA_T(0);
            hdl_if_p->tlast = 0;
            hdl_if_p->tid = VL_TID_T(0);
            hdl_if_p->tdest = VL_TDEST_T(0);
            if constexpr (hasOptionalPayload<TUSER_T>) { hdl_if_p->tuser = VL_TUSER_T(0); }
        }, [this, &tinfo] {
            hdl_if_p->tvalid = 1;
            hdl_if_p->tdata = tinfo.tdata.sc_pack();
            hdl_if_p->tstrb = tinfo.tstrb.sc_pack();
            hdl_if_p->tkeep = tinfo.tkeep.sc_pack();
            hdl_if_p->tlast = tinfo.tlast;
            hdl_if_p->tid = tinfo.tid.sc_pack();
            hdl_if_p->tdest = tinfo.tdest.sc_pack();
            if constexpr (hasOptionalPayload<TUSER_T>) { hdl_if_p->tuser = tinfo.tuser.sc_pack(); }
        });
        wait(SC_ZERO_TIME);
        do { wait(clk.posedge_event()); } while (!rst_n);
        m_clock.rose();
        while (true) {
            // The beat just taken leaves the pins one step after its edge,
            // where the next one goes on them.
            beat.lower();
            const bool bursts = m_tx->isMultiCycle();
            if (bursts) {
                if_p->receiveInfoCycle(tinfo);
            } else {
                while (!m_tx->offered(tinfo)) {
                    wait(m_offer);
                }
            }
            beat.raise();
            if (bursts) {
                do {
                    beat.heldEdge();
                    if (m_noBackpressure && rst_n && !hdl_if_p->tready) {
                        m_stalls.fail(sc_time_stamp());
                    }
                } while (!hdl_if_p->tready);
                continue;
            }
            const sc_time writeTime = m_tx->writeEnteredTime();
            const sc_dt::uint64 writeDelta = m_tx->writeEnteredDelta();
            const sc_object *writer = m_tx->writeEnteredProcess();
            auto tready = [this] { return hdl_if_p->tready.read(); };
            sc_time sampled;
            const bool certain = m_clock.waitTaken(beat, tready, [this] {
                if (m_noBackpressure && rst_n && !hdl_if_p->tready) {
                    m_stalls.fail(sc_time_stamp());
                }
            }, sampled);
            if_p->receiveInfo(tinfo);
            if (certain && !m_clock.waitTakenEdge(beat, tready, sampled, m_lowered)) {
                do {
                    beat.heldEdge();
                } while (!hdl_if_p->tready);
            }
            m_paced.transfer(sc_time_stamp(), writeTime, writeDelta, writer);
        }
    }

    void edge_monitor() {
        m_clock.rose();
        m_paced.edge(sc_time_stamp());
    }

    void clock_fall() {
        m_clock.fell();
    }

private:

    axi4_stream_channel<TDATA_T, TID_T, TDEST_T, TUSER_T> * m_chnl;
    rdy_vld_channel<axi4StreamInfoSt<TDATA_T, TID_T, TDEST_T, TUSER_T>> * m_tx;
    sc_event m_offer;
    bool m_noBackpressure = false;
    bfmContractCheck m_stalls;
    bfmReadyLowered m_lowered;
    bfmClockPaced m_paced;
    bfmSameClockAnswer m_clock;

};
#endif /* AXI4_STREAM_BFM_H_ */
