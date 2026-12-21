#ifndef PUSH_ACK_BFM_H_
#define PUSH_ACK_BFM_H_

// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE

#include "systemc.h"
#include "bfmClockEdge.h"
#include "push_ack_channel.h"
#include "bfmContractCheck.h"

template<typename VL_DATA_T>
struct push_ack_hdl_if: public sc_interface {
    sc_signal<bool> push;
    sc_signal<VL_DATA_T> data;
    sc_signal<bool> ack;
};

template<typename DATA_T, typename VL_DATA_T>
class push_ack_src_bfm: public sc_module {

public:

    push_ack_out<DATA_T> if_p;
    sc_port<push_ack_hdl_if<VL_DATA_T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;

    SC_HAS_PROCESS (push_ack_src_bfm);

    push_ack_src_bfm(sc_module_name modulename) : m_held(name(), rst_n) {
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
    // destination whose ack follows push combinationally does.
    void bfm_driver_thread() {
        bfmClockActive _clkAct(clk);
        // rst_n is asserted a delta after construction, so sample it at clock
        // edges rather than at time zero.
        do { wait(clk.posedge_event()); } while (!rst_n);
        DATA_T data;
        while (true) {
            // ack falls one step after the edge that completed the request.
            m_clock.leaveRise(clk);
            hdl_if_p->ack = false;
            const int idle = m_clock.idleUntilRequest(clk, hdl_if_p->push, rst_n);
            if (idle == 2) {
                continue;
            }
            // No request is taken while reset is asserted.
            if (idle == 1 || !m_clock.waitOfferPoint(clk) || !hdl_if_p->push || !rst_n) {
                wait(clk.posedge_event());
                continue;
            }
            bfmUnpackFromSig(hdl_if_p->data, data);
            m_held.take(hdl_if_p->data.read());
            m_held.inCall_ = true;
            if_p->push(data);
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
                m_held.check(hdl_if_p->push, hdl_if_p->data.read());
            }
        }
    }

    void request_monitor() {
        m_clock.rose();
        if (!m_held.inCall_) {
            return;
        }
        if (rst_n) {
            m_held.monitor(hdl_if_p->push, hdl_if_p->data.read());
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

template<typename DATA_T, typename VL_DATA_T>
class push_ack_dst_bfm: public sc_module {

public:

    push_ack_in<DATA_T> if_p;
    sc_port<push_ack_hdl_if<VL_DATA_T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;

    SC_HAS_PROCESS (push_ack_dst_bfm);

    push_ack_dst_bfm(sc_module_name modulename) :
        m_lowered(name()),
        m_complete([this] { if_p->ack(); }) {
        bfmClocks::add(if_p, clk, &m_clock, true);
        SC_THREAD(bfm_driver_thread);
        bfmEdgeHub::onClockOnly(clk, true, [this] { edge_monitor(); });
        bfmEdgeHub::onClockOnly(clk, false, [this] { clock_fall(); });
    }

    virtual void end_of_elaboration() {
        // getChannel() reaches the model's channel through a port thunker's adapter.
        auto *chnl = dynamic_cast<hdlAckerChannel *>(if_p->getChannel());
        Q_ASSERT_CTX(chnl != nullptr, name(), "BFM is bound to an interface that is not a push_ack_channel");
        chnl->setHdlAcker();
    }

    virtual void end_of_simulation() {
        m_lowered.report();
    }

    // pushReceive() copies the value, but the model's push() blocks until
    // ack(). The BFM calls it at a sample point of the clock whose closing
    // edge takes the push (bfmSameClockAnswer::waitTaken()), so the push
    // stays the model's outstanding write and the BFM holds no value of its
    // own. A push whose ack falls after that point stays on the pins until
    // the HDL takes it. A reset takes the push off the pins until the first
    // edge out of it (bfmDrivenBeat).
    void bfm_driver_thread() {
        bfmClockActive _clkAct(clk);
        do { wait(clk.posedge_event()); } while (!rst_n);
        m_clock.rose();
        DATA_T data;
        bfmDrivenBeat beat(m_clock, clk, rst_n, [this] {
            hdl_if_p->push = false;
            hdl_if_p->data = m_zeroData;
        }, [this, &data] {
            hdl_if_p->push = true;
            bfmPackToSig(hdl_if_p->data, m_packData, data);
        });
        auto ready = [this] { return hdl_if_p->ack.read(); };
        while (true) {
            beat.lower();
            {
                bfmClockIdle _idle(m_clock.shared());
                if_p->pushReceive(data);
            }
            beat.raise();
            sc_time sampled;
            const bool certain = m_clock.waitTakenIdle(beat, ready, [] {}, [](uint64_t) {},
                                                       hdl_if_p->ack.value_changed_event(), sampled);
            m_complete.start();
            if (certain && !m_clock.waitTakenEdge(beat, ready, sampled, m_lowered, hdl_if_p->ack.value_changed_event())) {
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
    VL_DATA_T m_zeroData = VL_DATA_T(0);
    VL_DATA_T m_packData = VL_DATA_T(0);

};

#endif /* PUSH_ACK_BFM_H_ */
