#ifndef REQ_ACK_BFM_H_
#define REQ_ACK_BFM_H_

// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE

#include "systemc.h"
#include "bfmClockEdge.h"
#include "req_ack_channel.h"
#include "bfmContractCheck.h"

template<typename VL_DATA_T, typename VL_RDATA_T>
struct req_ack_hdl_if: public sc_interface {
    sc_signal<bool> req;
    sc_signal<VL_DATA_T> data;
    sc_signal<bool> ack;
    sc_signal<VL_RDATA_T> rdata;
};

template<typename DATA_T, typename RDATA_T, typename VL_DATA_T, typename VL_RDATA_T>
class req_ack_src_bfm: public sc_module {

public:

    req_ack_out<DATA_T, RDATA_T> if_p;
    sc_port<req_ack_hdl_if<VL_DATA_T, VL_RDATA_T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;

    SC_HAS_PROCESS (req_ack_src_bfm);

    req_ack_src_bfm(sc_module_name modulename) : m_held(name(), rst_n) {
        bfmClocks::add(if_p, clk, &m_clock, true);
        SC_THREAD(bfm_driver_thread);
        bfmEdgeHub::on(clk, true, [this] { request_monitor(); });
        bfmEdgeHub::onClockOnly(clk, false, [this] { clock_fall(); });
    }

    virtual void end_of_simulation() {
        m_held.check_.report();
    }

    // The BFM takes each request in its first clock on the pins, so a
    // model that answers in zero time completes it on the next edge, as a
    // destination whose ack follows req combinationally does.
    void bfm_driver_thread() {
        bfmClockActive _clkAct(clk);
        do { wait(clk.posedge_event()); } while (!rst_n);
        DATA_T data;
        RDATA_T rdata;
        while (true) {
            // ack falls one step after the edge that completed the request.
            m_clock.leaveRise(clk);
            hdl_if_p->ack = false;
            hdl_if_p->rdata = VL_RDATA_T(0);
            const int idle = m_clock.idleUntilRequest(clk, hdl_if_p->req, rst_n);
            if (idle == 2) {
                continue;
            }
            // No request is taken while reset is asserted.
            if (idle == 1 || !m_clock.waitOfferPoint(clk) || !hdl_if_p->req || !rst_n) {
                wait(clk.posedge_event());
                continue;
            }
            data.sc_unpack(hdl_if_p->data);
            m_held.take(hdl_if_p->data.read());
            m_held.inCall_ = true;
            if_p->req(data, rdata);
            // The request must stay up on an edge that passes while the BFM
            // waits for its drive point, so the check runs until then.
            m_clock.waitDrivePoint(clk);
            m_held.inCall_ = false;
            // A reset during the call abandoned the request, so the HDL gets
            // no ack for it, and the next request is taken afresh.
            if (m_held.abandoned_ || !rst_n) {
                continue;
            }
            m_clock.driving();
            hdl_if_p->ack = true;
            hdl_if_p->rdata = rdata.sc_pack();
            // A reset before the edge abandons the request and withdraws the
            // answer at once, at the top of the loop.
            wait(clk.posedge_event() | rst_n.negedge_event());
            if (rst_n) {
                m_held.check(hdl_if_p->req, hdl_if_p->data.read());
            }
        }
    }

    void request_monitor() {
        m_clock.rose();
        if (!m_held.inCall_) {
            return;
        }
        if (rst_n) {
            m_held.monitor(hdl_if_p->req, hdl_if_p->data.read());
        } else {
            m_held.reset();
        }
    }

    void clock_fall() {
        m_clock.fell();
    }

private:

    bfmSameClockAnswer m_clock;
    bfmHeldRequest<VL_DATA_T> m_held;

};

template<typename DATA_T, typename RDATA_T, typename VL_DATA_T, typename VL_RDATA_T>
class req_ack_dst_bfm: public sc_module {

public:

    req_ack_in<DATA_T, RDATA_T> if_p;
    sc_port<req_ack_hdl_if<VL_DATA_T, VL_RDATA_T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;

    SC_HAS_PROCESS (req_ack_dst_bfm);

    req_ack_dst_bfm(sc_module_name modulename) :
        m_lowered(name()),
        m_rdataChanged(name()),
        m_complete([this] { if_p->ack(m_rdata); }) {
        bfmClocks::add(if_p, clk, &m_clock, true);
        SC_THREAD(bfm_driver_thread);
        bfmEdgeHub::onClockOnly(clk, true, [this] { edge_monitor(); });
        bfmEdgeHub::onClockOnly(clk, false, [this] { clock_fall(); });
    }

    virtual void end_of_elaboration() {
        // getChannel() reaches the model's channel through a port thunker's adapter.
        auto *chnl = dynamic_cast<hdlAckerChannel *>(if_p->getChannel());
        Q_ASSERT_CTX(chnl != nullptr, name(), "BFM is bound to an interface that is not a req_ack_channel");
        chnl->setHdlAcker();
    }

    virtual void end_of_simulation() {
        m_lowered.report();
        m_rdataChanged.report();
    }

    // The model's req() blocks until ack(), which the BFM calls with rdata at
    // a sample point of the clock whose closing edge takes the request
    // (bfmSameClockAnswer::waitTaken()), so the BFM holds no request of its
    // own. A reset lowers req until the first edge out of it (bfmDrivenBeat).
    // data keeps its value while req is low.
    void bfm_driver_thread() {
        bfmClockActive _clkAct(clk);
        do { wait(clk.posedge_event()); } while (!rst_n);
        m_clock.rose();
        DATA_T data;
        bfmDrivenBeat beat(m_clock, clk, rst_n, [this] { hdl_if_p->req = false; }, [this, &data] {
            hdl_if_p->req = true;
            hdl_if_p->data = data.sc_pack();
        });
        auto ready = [this] { return hdl_if_p->ack.read(); };
        while (true) {
            {
                bfmClockIdle _idle(m_clock.shared());
                if_p->reqReceive(data);
            }
            beat.raise();
            sc_time sampled;
            const bool certain = m_clock.waitTakenIdle(beat, ready, [] {}, [](uint64_t) {},
                                                       hdl_if_p->ack.value_changed_event(), sampled);
            m_rdata.sc_unpack(hdl_if_p->rdata);
            m_rdataChanged.sample(hdl_if_p->rdata.read());
            m_complete.start();
            if (certain) {
                if (m_clock.waitTakenEdge(beat, ready, sampled, m_lowered, hdl_if_p->ack.value_changed_event())) {
                    if (rst_n.read()) {
                        m_rdataChanged.check(&m_clock, hdl_if_p->rdata.read());
                    }
                } else {
                    do {
                        beat.heldEdge();
                    } while (!ready());
                }
            }
            beat.lower();
            m_complete.waitDone();
        }
    }

    void edge_monitor() {
        m_clock.rose();
    }

    void clock_fall() {
        m_clock.fell();
    }

private:

    RDATA_T m_rdata;
    bfmSameClockAnswer m_clock;
    bfmReadyLowered m_lowered;
    bfmReadDataChanged<VL_RDATA_T> m_rdataChanged;
    bfmCompleter m_complete;

};

#endif /* REQ_ACK_BFM_H_ */
