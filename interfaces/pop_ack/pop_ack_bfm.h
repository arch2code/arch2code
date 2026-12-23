#ifndef POP_ACK_BFM_H_
#define POP_ACK_BFM_H_

// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE

#include "systemc.h"
#include "bfmClockEdge.h"
#include "pop_ack_channel.h"
#include "bfmContractCheck.h"

template<typename VL_RDATA_T>
struct pop_ack_hdl_if: public sc_interface {
    sc_signal<bool> pop;
    sc_signal<bool> ack;
    sc_signal<VL_RDATA_T> rdata;
};

template<typename RDATA_T, typename VL_RDATA_T>
class pop_ack_src_bfm: public sc_module {

public:

    pop_ack_out<RDATA_T> if_p;
    sc_port<pop_ack_hdl_if<VL_RDATA_T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;

    SC_HAS_PROCESS (pop_ack_src_bfm);

    pop_ack_src_bfm(sc_module_name modulename) : m_held(name(), rst_n) {
        bfmClocks::add(if_p, clk, &m_clock);
        SC_THREAD(bfm_driver_thread);
        bfmEdgeHub::on(clk, true, [this] { request_monitor(); });
        bfmEdgeHub::on(clk, false, [this] { clock_fall(); });
    }

    virtual void end_of_simulation() {
        m_held.check_.report();
    }

    // The BFM takes each request in its first clock on the pins, so a
    // model that answers in zero time completes it on the next edge, as a
    // destination whose ack follows pop combinationally does.
    void bfm_driver_thread() {
        do { wait(clk.posedge_event()); } while (!rst_n);
        RDATA_T rdata;
        while (true) {
            // ack falls one step after the edge that completed the request.
            m_clock.leaveRise(clk);
            hdl_if_p->ack = false;
            hdl_if_p->rdata = VL_RDATA_T(0);
            // No request is taken while reset is asserted.
            if (!m_clock.waitOfferPoint(clk) || !hdl_if_p->pop || !rst_n) {
                wait(clk.posedge_event());
                continue;
            }
            m_held.take(true);
            m_held.inCall_ = true;
            if_p->pop(rdata);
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
                m_held.check(hdl_if_p->pop, true);
            }
        }
    }

    void request_monitor() {
        m_clock.rose();
        if (rst_n) {
            m_held.monitor(hdl_if_p->pop, true);
        } else {
            m_held.reset();
        }
    }

    void clock_fall() {
        m_clock.fell();
    }

private:

    bfmSameClockAnswer m_clock;
    bfmHeldRequest<bool> m_held;

};

template<typename RDATA_T, typename VL_RDATA_T>
class pop_ack_dst_bfm: public sc_module {

public:

    pop_ack_in<RDATA_T> if_p;
    sc_port<pop_ack_hdl_if<VL_RDATA_T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;

    SC_HAS_PROCESS (pop_ack_dst_bfm);

    pop_ack_dst_bfm(sc_module_name modulename) :
        m_lowered(name()),
        m_rdataChanged(name()),
        m_complete([this] { if_p->ack(m_rdata); }) {
        bfmClocks::add(if_p, clk, &m_clock);
        SC_THREAD(bfm_driver_thread);
        bfmEdgeHub::on(clk, true, [this] { edge_monitor(); });
        bfmEdgeHub::on(clk, false, [this] { clock_fall(); });
    }

    virtual void end_of_elaboration() {
        // getChannel() reaches the model's channel through a port thunker's adapter.
        auto *chnl = dynamic_cast<hdlAckerChannel *>(if_p->getChannel());
        Q_ASSERT_CTX(chnl != nullptr, name(), "BFM is bound to an interface that is not a pop_ack_channel");
        chnl->setHdlAcker();
    }

    virtual void end_of_simulation() {
        m_lowered.report();
        m_rdataChanged.report();
    }

    // The model's pop() blocks until ack(), which the BFM calls with rdata at
    // a sample point of the clock whose closing edge takes the request
    // (bfmSameClockAnswer::waitTaken()), so the BFM holds no request of its
    // own. A reset takes the pop off the pins until the first edge out of it
    // (bfmDrivenBeat).
    void bfm_driver_thread() {
        do { wait(clk.posedge_event()); } while (!rst_n);
        m_clock.rose();
        bfmDrivenBeat beat(m_clock, clk, rst_n, [this] { hdl_if_p->pop = false; },
                           [this] { hdl_if_p->pop = true; });
        auto ready = [this] { return hdl_if_p->ack.read(); };
        while (true) {
            if_p->popReceive();
            beat.raise();
            sc_time sampled;
            const bool certain = m_clock.waitTaken(beat, ready, [] {}, sampled);
            m_rdata.sc_unpack(hdl_if_p->rdata);
            m_rdataChanged.sample(hdl_if_p->rdata.read());
            m_complete.start();
            if (certain) {
                if (m_clock.waitTakenEdge(beat, ready, sampled, m_lowered)) {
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

#endif /* POP_ACK_BFM_H_ */
