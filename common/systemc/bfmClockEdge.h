#ifndef BFMCLOCKEDGE_H
#define BFMCLOCKEDGE_H
// copyright the arch2code project contributors, see
// https://bitbucket.org/arch2code/arch2code/src/main/LICENSE

#include "systemc.h"

// A BFM drives a pin when a model call returns. If the call returns in the
// timestep of a clock edge, the pin must change after the clock, so that the
// RTL does not see it at that edge on any simulator. Counting deltas does not
// do this, because a clock can change in any delta of its timestep: sc_clock
// changes in the first, and the lockstep clock_gen a delta or more later.
//
// The ahb, status, raw and external_reg BFMs, and memory_src_bfm's read
// data, use it. The other handshake BFMs drive only between a rising edge and
// the sample point (bfmSameClockAnswer in bfmContractCheck.h).
//
// bfmClockEdge records the times of the clock's last three changes and from
// them predicts the next one. settle() waits for a change due in this
// timestep that has not happened yet. Then, if the timestep is a rising
// edge's, it waits one time-resolution step, so a pin written next changes
// after the edge. It returns at once otherwise, and returns true if it waited.
//
// This assumes the clock keeps a steady period from its fourth change.
// sc_clock and the wrapper's free-running clock are always steady.
// The gated lockstep clock is steady only between gating changes. When gating
// starts after the clock has free-run, its first gated change comes one
// lockstep step early, and when the sync link is lost the clock free-runs
// from that moment. Within the first three changes after such a step,
// settle() mispredicts twice. It can miss a change due in this timestep, so
// the RTL sees a pin at that edge, or wait for a change that is not due, which
// holds the pin to the next change. Reset is released when gating starts, so
// the first calls out of reset can fall in this window. A model stays out of
// it by making its first pin-driving call no earlier than two full clocks
// after reset release. After link loss the partner is gone, so only the local
// run is affected.
// No BFM writes a pin in the timestep of a rising edge: an HDL simulator may
// run the RTL's edge processes before or after the SystemC write in that
// timestep, so a raise could be sampled a clock early and a drop at the
// handshake edge could lose or repeat a transfer. A write that would fall
// there goes one time-resolution step after the edge, which costs no clock.
// bfmInRise() is true in the timestep of a rising edge once the clock has
// risen: posedge() covers the delta where it rose, and lastRise, which the
// BFM's edge method records, the deltas after it.
inline bool bfmInRise(const sc_in<bool> &clk, const sc_time &lastRise) {
    return clk.posedge() || (clk.read() && sc_time_stamp() == lastRise);
}
inline void bfmLeaveRise(const sc_in<bool> &clk, const sc_time &lastRise) {
    if (bfmInRise(clk, lastRise)) {
        sc_core::wait(sc_get_time_resolution());
    }
}

class bfmClockEdge : public sc_module {

public:

    sc_in<bool> clk;

    SC_HAS_PROCESS(bfmClockEdge);

    explicit bfmClockEdge(sc_module_name name) : sc_module(name) {
        SC_METHOD(record);
        sensitive << clk;
        dont_initialize();
    }

    // Waits out a clock change due in this timestep that has not happened
    // yet, and then the timestep of a rising edge, so a pin written next
    // changes one step after the edge. Returns true if it waited.
    bool settle() {
        bool waited = waitChange();
        if (inRise()) {
            sc_core::wait(sc_get_time_resolution());
            waited = true;
        }
        return waited;
    }

    // Waits for a clock change due in this timestep that has not happened
    // yet, and returns in the delta where the RTL samples it. Returns true if
    // it waited. For a thread that samples pins at that edge and writes its
    // own pins later.
    bool waitChange() {
        if (!changeDue()) {
            return false;
        }
        sc_core::wait(clk.value_changed_event());
        return true;
    }

    // True in the timestep of a rising edge once the clock has risen. A pin
    // written now must wait one step.
    bool inRise() const {
        return bfmInRise(clk, m_rise);
    }

    // Before a BFM clears or drops a pin at a rising edge.
    void leaveRise() const {
        bfmLeaveRise(clk, m_rise);
    }

private:

    // A change due in this timestep that has not happened yet.
    bool changeDue() const {
        if (m_seen < 3) {
            return false;
        }
        const sc_time now = sc_time_stamp();
        // record() runs in the delta after a change, so a change it has not
        // recorded yet shows as a new clock value.
        if (m_last[2] == now || clk.read() != m_value) {
            return false;
        }
        // The change before last went the same way as the next one.
        return m_last[1] + (m_last[2] - m_last[0]) == now;
    }

    void record() {
        m_last[0] = m_last[1];
        m_last[1] = m_last[2];
        m_last[2] = sc_time_stamp();
        m_value = clk.read();
        if (m_value) {
            m_rise = m_last[2];
        }
        if (m_seen < 3) {
            m_seen++;
        }
    }

    sc_time m_last[3];
    sc_time m_rise;
    bool m_value = false;
    int m_seen = 0;

};

#endif /* BFMCLOCKEDGE_H */
