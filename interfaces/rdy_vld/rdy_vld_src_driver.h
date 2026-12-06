#ifndef RDY_VLD_SRC_DRIVER_H_
#define RDY_VLD_SRC_DRIVER_H_

// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE

#include <functional>
#include "systemc.h"
#include "rdy_vld_channel.h"
#include "bfmContractCheck.h"

// One rdy/vld lane a src BFM receives from the RTL. Ready is high only while
// the model waits in read(), so the BFM never takes a beat the model has no
// room for. The driver sets ready one time-resolution step after a rising
// edge, once the model's zero-time work at that edge is done. A read() that
// starts later in the clock, up to the sample point one step before the
// falling edge, raises ready then. A reader leaves read() only with a beat,
// so ready that is high on an edge with no transfer stays high without a new
// sample.
//
// A beat the RTL holds with ready low is offered at the offer point, two
// steps before the falling edge, where every source has settled its pins, so
// a model that reads only an active port sees it and its read() raises ready
// in time for the next rising edge. A send the model makes there reaches its
// dst BFM before the sample point. A send that blocks across an edge, as
// under --delay, offers the beat that edge left with the RTL as soon as it
// returns. An offer is withdrawn when the RTL lowers vld with no handshake,
// at the offer point or the next rising edge, and on a rising edge in reset.
template <class T>
class rdyVldSrcDriver {

public:

    // ready defaults to the channel's get_rdy(). A BFM that passes its own
    // condition has ready driven on every edge, because the condition can
    // change with no read() starting.
    rdyVldSrcDriver(rdy_vld_channel<T> &ch, sc_in<bool> &clk, sc_in<bool> &rst_n, sc_signal<bool> &vld,
                    sc_signal<bool> &rdy, bfmSameClockAnswer &clock, std::function<void(T &)> unpack,
                    std::function<bool()> ready = nullptr) :
        m_ch(ch), m_clk(clk), m_rst_n(rst_n), m_vld(vld), m_rdy(rdy), m_clock(clock), m_unpack(unpack),
        m_ready(ready ? ready : std::function<bool()>([this] { return m_ch.get_rdy(); })),
        m_everyEdge(bool(ready)) {
        sc_spawn_options opts;
        opts.spawn_method();
        opts.set_sensitivity(&m_driveRdy);
        opts.dont_initialize();
        sc_spawn([this] { m_rdy = m_rdyValue; }, sc_gen_unique_name("drive_rdy"), &opts);
    }

    // The BFM calls this from a method on the rising edge. An edge out of
    // reset with vld high and ready low leaves the beat with the RTL. It only
    // reads the wires, so a second call in the same delta changes nothing.
    void sampleEdge() {
        m_held = m_rst_n.read() && m_vld.read() && !m_rdy.read();
        if (m_held) {
            m_unpack(m_heldBeat);
        }
    }

    // Lowers ready, one step after the edge in a rising edge's timestep.
    void lowerReady() {
        setRdy(false);
    }

    void waitOutReset() {
        setRdy(false);
        while (!m_rst_n.read()) {
            wait(m_clk.posedge_event());
        }
    }

    // Starts out of reset. take() sends a beat the RTL handed over to the
    // model. inReset() runs on a rising edge in reset; empty, the driver goes
    // on with the edge, where only a handshake moves a beat.
    void run(std::function<void(T &)> take, std::function<void()> inReset) {
        T data;
        bool sample = true;
        bool taken = false;
        while (true) {
            if (sample || m_everyEdge) {
                wait(sc_get_time_resolution());
                setRdy(m_ready());
                if (!m_ready() && taken && m_held && !m_offered && m_rst_n.read()) {
                    offer(m_heldBeat);
                    wait(sc_get_time_resolution(), m_ch.readEnteredEvent());
                    setRdy(m_ready());
                }
                if (!m_ready() && raiseInClock()) {
                    setRdy(true);
                }
            }
            taken = false;
            wait(m_clk.posedge_event());
            const bool live = m_rst_n.read();
            if (m_offered && (!live || !m_vld.read())) {
                withdraw();
            }
            if (!live && inReset) {
                inReset();
                sample = true;
                continue;
            }
            if (!(m_vld.read() && m_rdy.read())) {
                sample = !m_rdy.read();
                continue;
            }
            sample = true;
            // The take's write replaces an offer of this beat.
            m_offered = false;
            m_unpack(data);
            // A delayed send blocks across clock edges, and the RTL must not
            // transfer on them, so ready falls one step after this edge. A
            // send that returns in this edge's timestep sets ready again at
            // that point, so the pin does not change.
            setRdy(false);
            take(data);
            taken = true;
            // A send that returns in an edge's delta may run before the
            // method samples that edge. The wires still show the values the
            // edge sampled, so sample it here.
            if (m_clk.posedge()) {
                sampleEdge();
            }
        }
    }

private:

    // The pin has one writer, the drive_rdy method. In a rising edge's
    // timestep it writes one step later, else in this delta. A later value
    // replaces a pending one.
    void setRdy(bool value) {
        m_rdyValue = value;
        m_driveRdy.cancel();
        if (bfmInRise(m_clk, m_clock.rise_)) {
            m_driveRdy.notify(sc_get_time_resolution());
        } else {
            m_driveRdy.notify();
        }
    }

    // True once ready() holds by this clock's sample point. At the offer
    // point, one step earlier, a beat the RTL holds is offered, or an offer
    // it dropped is withdrawn.
    bool raiseInClock() {
        if (!m_clock.measured()) {
            return false;
        }
        const sc_time offerAt = m_clock.offerPoint();
        const sc_time last = m_clock.samplePoint();
        while (m_clk.read() && sc_time_stamp() <= last) {
            if (m_ready()) {
                m_clock.driving();
                return true;
            }
            const sc_time now = sc_time_stamp();
            if (now == offerAt) {
                if (m_offered && !m_vld.read()) {
                    withdraw();
                } else if (!m_offered && m_rst_n.read() && m_vld.read()) {
                    T beat;
                    m_unpack(beat);
                    offer(beat);
                }
            }
            wait((now < offerAt ? offerAt : last + sc_get_time_resolution()) - now, m_ch.readEnteredEvent());
        }
        return false;
    }

    void offer(const T &beat) {
        m_ch.offer(beat);
        m_offered = true;
    }

    void withdraw() {
        m_ch.withdraw();
        m_offered = false;
    }

    rdy_vld_channel<T> &m_ch;
    sc_in<bool> &m_clk;
    sc_in<bool> &m_rst_n;
    sc_signal<bool> &m_vld;
    sc_signal<bool> &m_rdy;
    bfmSameClockAnswer &m_clock;
    std::function<void(T &)> m_unpack;
    std::function<bool()> m_ready;
    const bool m_everyEdge;
    bool m_offered = false;
    bool m_held = false;
    T m_heldBeat;
    sc_event m_driveRdy;
    bool m_rdyValue = false;

};

#endif /* RDY_VLD_SRC_DRIVER_H_ */
