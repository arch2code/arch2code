#ifndef NOTIFY_ACK_BFM_H_
#define NOTIFY_ACK_BFM_H_

// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE

#include "systemc.h"
#include "bfmClockEdge.h"
#include "notify_ack_channel.h"
#include "bfmContractCheck.h"

// note : use dummy template argument <class T = bool>, for consistency with other interfaces

template <class T = bool>
struct notify_ack_hdl_if: public sc_interface {
    sc_signal<bool> notify;
    sc_signal<bool> ack;
};

template <class T = bool>
class notify_ack_src_bfm: public sc_module {

public:

    notify_ack_out<T> if_p;
    sc_port<notify_ack_hdl_if<T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;

    SC_HAS_PROCESS (notify_ack_src_bfm);

    notify_ack_src_bfm(sc_module_name modulename) : m_held(name(), rst_n) {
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
    // destination whose ack follows notify combinationally does.
    void bfm_driver_thread() {
        do { wait(clk.posedge_event()); } while (!rst_n);
        while (true) {
            // ack falls one step after the edge that completed the request.
            m_clock.leaveRise(clk);
            hdl_if_p->ack = false;
            // No request is taken while reset is asserted.
            if (!m_clock.waitOfferPoint(clk) || !hdl_if_p->notify || !rst_n) {
                wait(clk.posedge_event());
                continue;
            }
            m_held.take(true);
            m_held.inCall_ = true;
            if_p->notify();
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
            // A reset before the edge abandons the request and withdraws the
            // answer at once, at the top of the loop.
            wait(clk.posedge_event() | rst_n.negedge_event());
            if (rst_n) {
                m_held.check(hdl_if_p->notify, true);
            }
        }
    }

    void request_monitor() {
        m_clock.rose();
        if (rst_n) {
            m_held.monitor(hdl_if_p->notify, true);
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

template <class T = bool>
class notify_ack_dst_bfm: public sc_module {

public:

    notify_ack_in<T> if_p;
    sc_port<notify_ack_hdl_if<T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;

    SC_HAS_PROCESS (notify_ack_dst_bfm);

    notify_ack_dst_bfm(sc_module_name modulename) :
        m_lowered(name()),
        m_complete([this] { if_p->ack(); }) {
        bfmClocks::add(if_p, clk, &m_clock);
        SC_THREAD(bfm_driver_thread);
        bfmEdgeHub::on(clk, true, [this] { edge_monitor(); });
        bfmEdgeHub::on(clk, false, [this] { clock_fall(); });
    }

    virtual void end_of_elaboration() {
        // getChannel() reaches the model's channel through a port thunker's adapter.
        auto *chnl = dynamic_cast<hdlAckerChannel *>(if_p->getChannel());
        Q_ASSERT_CTX(chnl != nullptr, name(), "BFM is bound to an interface that is not a notify_ack_channel");
        chnl->setHdlAcker();
    }

    virtual void end_of_simulation() {
        m_lowered.report();
    }

    // The model's notify() blocks until ack(), which the BFM calls at a
    // sample point of the clock whose closing edge takes the notification
    // (bfmSameClockAnswer::waitTaken()), so the BFM holds no notification of
    // its own. A reset takes the notification off the pins until the first
    // edge out of it (bfmDrivenBeat).
    void bfm_driver_thread() {
        do { wait(clk.posedge_event()); } while (!rst_n);
        m_clock.rose();
        bfmDrivenBeat beat(m_clock, clk, rst_n, [this] { hdl_if_p->notify = false; },
                           [this] { hdl_if_p->notify = true; });
        auto ready = [this] { return hdl_if_p->ack.read(); };
        while (true) {
            beat.lower();
            if_p->waitNotify();
            beat.raise();
            sc_time sampled;
            const bool certain = m_clock.waitTaken(beat, ready, [] {}, sampled);
            m_complete.start();
            if (certain && !m_clock.waitTakenEdge(beat, ready, sampled, m_lowered)) {
                do {
                    beat.heldEdge();
                } while (!ready());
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

    bfmSameClockAnswer m_clock;
    bfmReadyLowered m_lowered;
    bfmCompleter m_complete;

};

#endif /* NOTIFY_ACK_BFM_H_ */
