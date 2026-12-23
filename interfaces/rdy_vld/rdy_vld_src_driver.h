#ifndef RDY_VLD_SRC_DRIVER_H_
#define RDY_VLD_SRC_DRIVER_H_

// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE

#include <functional>
#include "systemc.h"
#include "rdy_vld_channel.h"
#include "bfmContractCheck.h"
#include "a2cEnv.h"

// One rdy/vld lane a src BFM receives from the RTL. Ready is high only while
// the model waits in read(), so the BFM never takes a beat the model has no
// room for. The driver sets ready one time-resolution step after a rising
// edge, once the model's zero-time work at that edge is done. A read() that
// starts later in the clock, up to the last sample point one step before the
// falling edge, raises ready then. A reader leaves read() only with a beat,
// so ready that is high on an edge with no transfer stays high without a new
// sample.
//
// A beat the RTL holds with ready low is offered at the offer point, halfway
// through the high phase, where every source has settled its pins, so a
// model that reads only an active port sees it and its read() raises ready
// in time for the next rising edge. A send that blocks across an edge offers
// the beat that edge left with the RTL as soon as it returns.
//
// The driver sets the channel's setDelayBeforeReady(), so under --delay the
// model's read() holds ready low for the delay and the take's send returns in
// the timestep of its handshake.
//
// An offer is withdrawn when the RTL lowers vld with no handshake, at the
// offer point or the next rising edge, and when reset asserts, also between
// edges.
//
// An RTL source on a lane with backpressure holds vld and the beat from an
// edge out of reset with ready low to the edge that transfers it. The model
// may already hold an offer of that beat, so an edge out of reset that shows
// vld low or another beat is a break that fails the run (withdrawn). On a
// backpressure: false lane the RTL ignores ready and may drop vld, and
// ready follows the model's read() through reset and up to the first rising
// edge, so a beat the RTL offers at the first edge out of reset reaches a
// waiting model. Once a rising edge has passed and reset is released,
// ready follows the drive deadlines above.
template <class T>
class rdyVldSrcDriver {

public:

    // ready defaults to the channel's get_rdy(). A BFM that passes its own
    // condition has ready driven on every edge, because the condition can
    // change with no read() starting. readyNeedsReader says the condition is
    // false while no read() waits on the channel, so the lane may still wait
    // idle until a read() starts.
    rdyVldSrcDriver(rdy_vld_channel<T> &ch, sc_in<bool> &clk, sc_in<bool> &rst_n, sc_signal<bool> &vld,
                    sc_signal<bool> &rdy, bfmSameClockAnswer &clock, bfmContractCheck &withdrawn,
                    std::function<void(T &)> unpack, std::function<bool()> ready = nullptr,
                    bool readyNeedsReader = false, const sc_event *readyFell = nullptr) :
        m_ch(ch), m_clk(clk), m_rst_n(rst_n), m_vld(vld), m_rdy(rdy), m_clock(clock), m_withdrawn(withdrawn),
        m_holdRule(!ch.noBackpressure()), m_unpack(unpack),
        m_ready(ready ? ready : std::function<bool()>([this] { return m_ch.get_rdy(); })),
        m_everyEdge(bool(ready)), m_readyNeedsReader(readyNeedsReader),
        m_readyFell(ready ? readyFell : &ch.readyFellEvent()),
        m_vldPtr(&vld.read()), m_rdyPtr(&rdy.read()), m_rstPtr(&rst_n.read()) {
        m_ch.setBfmWatched();
        m_ch.setDelayBeforeReady();
        sc_spawn_options opts;
        opts.spawn_method();
        opts.set_sensitivity(&m_driveRdy);
        opts.dont_initialize();
        sc_spawn([this] {
            m_rdy = m_rdyValue;
            m_rdyWritten = m_rdyValue;
            m_rdyPending = false;
        // Xcelium does not see sc_gen_unique_name's default argument in a
        // registrar unit that imports a module before this header.
        }, sc_core::sc_gen_unique_name("drive_rdy", true), &opts);
        sc_spawn_options resetOpts;
        resetOpts.spawn_method();
        resetOpts.set_sensitivity(&m_rst_n.negedge_event());
        resetOpts.dont_initialize();
        sc_spawn([this] { resetAsserted(); }, sc_core::sc_gen_unique_name("reset_held", true), &resetOpts);
    }

    // The BFM calls this from a method on the rising edge. An edge out of
    // reset with vld high and ready low leaves the beat with the RTL, and the
    // next edge out of reset must still show it. A reset that starts between
    // the two edges clears the beat, so the RTL may drop it. A second call in
    // the same delta finds the beat it has just sampled and changes nothing.
    void sampleEdge() {
        const bool live = *m_rstPtr;
        if (m_held && live && m_holdRule) {
            T now;
            m_unpack(now);
            if (!(*m_vldPtr) || !bfmSameBeat(now, m_heldBeat)) {
                m_withdrawn.fail(sc_time_stamp(), (*m_vldPtr) ? ", with another beat" : ", with valid low");
            }
        }
        m_held = live && (*m_vldPtr) && !(*m_rdyPtr);
        if (m_held) {
            m_unpack(m_heldBeat);
        }
    }

    // Lowers ready, one step after the edge in a rising edge's timestep.
    void lowerReady() {
        setRdy(false);
    }

    // Returns at the next rising edge out of reset. On a backpressure: false
    // lane the RTL ignores ready, so while reset is asserted, and before the
    // first rising edge, ready follows ready() and is already high at that
    // edge when the model waits in read(). Out of reset after a rising edge,
    // a read() that starts in the high phase, up to the last sample point or,
    // in the first high phase, up to its falling edge, raises ready then, as in
    // any clock; one that starts later leaves it low until that edge. On a lane with backpressure ready stays as it is until
    // that edge.
    void waitLiveEdge() {
        while (true) {
            if (m_holdRule) {
                wait(m_clk.posedge_event());
            } else {
                if (!m_rst_n.read() || !m_seenEdge) {
                    setRdy(m_ready());
                } else if (raiseInClock()) {
                    setRdy(true);
                }
                wait(m_clk.posedge_event() | m_ch.readEnteredEvent());
                if (!m_clk.posedge()) {
                    continue;
                }
            }
            m_seenEdge = true;
            if (m_rst_n.read()) {
                return;
            }
        }
    }

    // Lowers ready and returns at the first rising edge out of reset. On a
    // backpressure: false lane ready may rise again before that edge, as
    // waitLiveEdge() describes.
    void waitOutReset() {
        setRdy(false);
        waitLiveEdge();
    }

    // Starts at a rising edge out of reset, from waitLiveEdge(), and handles
    // that edge first. take() sends a beat the RTL handed over to the model.
    // inReset() runs on a rising edge in reset and returns at the first edge
    // out of reset, which the driver then handles; empty, the driver goes on
    // with the edge in reset, where only a handshake moves a beat.
    void run(std::function<void(T &)> take, std::function<void()> inReset) {
        T data;
        bool sample = true;
        bool taken = false;
        sc_event_or_list idleHighEv;
        if (m_readyFell != nullptr) {
            idleHighEv |= m_vld.value_changed_event();
            idleHighEv |= m_rst_n.value_changed_event();
            idleHighEv |= *m_readyFell;
        }
        const sc_event_or_list idleEv =
            m_vld.value_changed_event() | m_ch.readEnteredEvent() | m_rst_n.value_changed_event();
        bool atEdge = true;
        while (true) {
            // Set when an idle wait ends in the delta of a rising edge: the
            // edge is handled at once, as the polling loop would.
            // The first pass starts at the edge out of reset that
            // waitLiveEdge() returned at.
            bool edgeNow = atEdge;
            bool doStep = !atEdge && (sample || m_everyEdge);
            if (!atEdge && !taken && canIdleHigh()) {
                // Ready is high and vld low: a clock of polling changes
                // nothing until vld or reset changes or ready() falls. In a
                // rising edge's timestep the lane resumes where the polling
                // loop would be; elsewhere it waits for the next edge, where
                // the polling loop reads the wires.
                {
                    bfmClockIdle _idle(m_clock.shared());
                    wait(idleHighEv);
                }
                if (m_clk.posedge()) {
                    edgeNow = true;
                    doStep = false;
                } else if (!m_clock.inRise(m_clk)) {
                    doStep = false;
                }
            }
            if (doStep) {
                bool atStep = true;
                if (!taken && canIdle()) {
                    // Idle: nothing on this lane can change until vld rises,
                    // the model enters read() or reset changes. The lane
                    // waits for one of them instead of polling each clock,
                    // then resumes where the polling loop would be.
                    {
                        bfmClockIdle _idle(m_clock.shared());
                        wait(idleEv);
                    }
                    if (m_clk.posedge()) {
                        atStep = false;
                        edgeNow = true;
                    } else if (!m_clock.inRise(m_clk)) {
                        atStep = false;
                        // At the offer point the polling loop has already
                        // read the wires, in the timestep's first delta.
                        if (inSampleWindow() && raiseInClock(sc_time_stamp() == m_clock.offerPoint())) {
                            setRdy(true);
                        }
                    }
                }
                if (atStep) {
                    if (m_clock.shared()) {
                        m_clock.shared()->waitLeaveRise();
                    } else {
                        wait(sc_get_time_resolution());
                    }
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
            }
            atEdge = false;
            taken = false;
            if (!edgeNow) {
                wait(m_clk.posedge_event());
            }
            if (m_offered && (!m_rst_n.read() || !m_vld.read())) {
                withdraw();
            }
            if (!m_rst_n.read() && inReset) {
                inReset();
            }
            if (!(m_vld.read() && m_rdy.read())) {
                sample = !m_rdy.read();
                continue;
            }
            sample = true;
            // The take's write replaces an offer of this beat.
            m_offered = false;
            m_unpack(data);
            // A send that blocks across clock edges must not see the RTL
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

    // A reset abandons the beat the RTL held and the offer the model may
    // have seen, so neither peek() nor the hold check sees it afterwards.
    void resetAsserted() {
        m_held = false;
        if (m_offered) {
            withdraw();
        }
    }

    // A lane is idle when a clock of polling would change nothing: no beat
    // offered or held, ready low and staying low, vld low, out of reset.
    // A2C_BFM_POLL=1 keeps the polling loop, for comparison. Until the clock is
    // measured the lane polls: an idle wait that ends between edges raises
    // ready only through raiseInClock(), which needs the measurement.
    bool canIdle() const {
        static const bool poll = a2cEnvOn("A2C_BFM_POLL");
        return !poll && m_clock.measured() && (!m_everyEdge || m_readyNeedsReader) && !m_offered && !m_rdyValue && m_rst_n.read() && !m_vld.read() && !m_ch.get_rdy();
    }

    // Ready high and staying high until m_readyFell: ready() can fall only
    // through a transfer the event reports or a beat this lane takes.
    bool canIdleHigh() const {
        static const bool poll = a2cEnvOn("A2C_BFM_POLL");
        return !poll && m_readyFell != nullptr && !m_offered && m_rdyValue && !m_rdyPending && m_rdyWritten &&
               m_rdy.read() && m_rst_n.read() && !m_vld.read() && m_ready();
    }

    // True where the polling loop would be inside raiseInClock(): in the high
    // phase up to the last sample point.
    bool inSampleWindow() const {
        if (!m_clock.isHigh(m_clk) || !m_clock.measured()) {
            return false;
        }
        return sc_time_stamp() <= m_clock.lastSamplePoint();
    }

    // The pin has one writer, the drive_rdy method. In a rising edge's
    // timestep it writes one step later, else in this delta. A later value
    // replaces a pending one.
    void setRdy(bool value) {
        m_rdyValue = value;
        // Nothing pending and the pin already holds the value: a write would
        // change nothing, so the method is not woken.
        if (!m_rdyPending && value == m_rdyWritten) {
            return;
        }
        m_rdyPending = true;
        m_driveRdy.cancel();
        if (m_clock.inRise(m_clk)) {
            m_driveRdy.notify(sc_get_time_resolution());
        } else {
            m_driveRdy.notify();
        }
    }

    // True once ready() holds by this clock's last sample point. At the offer
    // point a beat the RTL holds is offered, or an offer it dropped is
    // withdrawn. offerChecked: an idle wait resumes here in the offer point's
    // timestep after the polling loop would have checked the offer, so the
    // first pass skips it. In the first high phase, before its falling edge
    // has measured it, the clock has no sample points, and ready() may hold up
    // to that edge.
    bool raiseInClock(bool offerChecked = false) {
        if (!m_clock.measured()) {
            while (m_clk.read() && !pastFirstFall()) {
                if (m_ready()) {
                    m_clock.driving();
                    return true;
                }
                waitFirstFall();
            }
            return false;
        }
        const sc_time offerAt = m_clock.offerPoint();
        const sc_time last = m_clock.lastSamplePoint();
        while (m_clock.isHigh(m_clk) && sc_time_stamp() <= last) {
            if (m_ready()) {
                m_clock.driving();
                return true;
            }
            const sc_time now = sc_time_stamp();
            if (now == offerAt && !offerChecked) {
                if (m_offered && !m_vld.read()) {
                    withdraw();
                } else if (!m_offered && m_rst_n.read() && m_vld.read()) {
                    T beat;
                    m_unpack(beat);
                    offer(beat);
                }
            }
            offerChecked = false;
            wait((now < offerAt ? offerAt : last + sc_get_time_resolution()) - now, m_ch.readEnteredEvent());
        }
        return false;
    }

    // On a clock with shared timing the time of the first falling edge is
    // known from its rising edge and half period, and the wait ends there by
    // time. A wait on the falling edge itself would mark the clock as watched
    // by a process outside the BFMs and keep it from sleeping for the rest of
    // the run. A clock without shared timing never sleeps.
    bool pastFirstFall() const {
        const bfmDirectFallRec *r = m_clock.shared();
        return r != nullptr && r->hasTiming && sc_time_stamp() >= m_clock.rise() + r->half;
    }
    void waitFirstFall() {
        const bfmDirectFallRec *r = m_clock.shared();
        if (r != nullptr && r->hasTiming) {
            wait(m_clock.rise() + r->half - sc_time_stamp(), m_ch.readEnteredEvent());
        } else {
            wait(m_clk.negedge_event() | m_ch.readEnteredEvent());
        }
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
    bfmContractCheck &m_withdrawn;
    const bool m_holdRule;
    std::function<void(T &)> m_unpack;
    std::function<bool()> m_ready;
    const bool m_everyEdge;
    const bool m_readyNeedsReader;
    const sc_event *m_readyFell;
    const bool *m_vldPtr = nullptr;
    const bool *m_rdyPtr = nullptr;
    const bool *m_rstPtr = nullptr;
    bool m_offered = false;
    bool m_held = false;
    bool m_seenEdge = false;
    T m_heldBeat;
    sc_event m_driveRdy;
    bool m_rdyValue = false;
    bool m_rdyWritten = false;
    bool m_rdyPending = false;

};

#endif /* RDY_VLD_SRC_DRIVER_H_ */
