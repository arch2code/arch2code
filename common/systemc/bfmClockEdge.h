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


#include "a2cEnv.h"
#include <functional>
#include <vector>
#include <map>

// a2c perf: the BFMs' clock-edge methods (an SC_METHOD sensitive to clk.pos()
// or clk.neg(), with dont_initialize()) run from one method per clock signal
// and edge instead of one process each. Each edge calls the registered
// functions in the reverse order of registration, the order in which the
// kernel ran the separate methods. on() is called during elaboration; at the
// end of elaboration, once every port is bound, each function is bound to its
// clock signal and the hub methods are made with static sensitivity, so an
// edge in the first update phase (a clock written during construction)
// reaches them as it reached the BFMs' own methods.
// A clock generator that writes its clock signal itself registers the signal
// here and calls run() right after each write that lowers it. The edge hub
// then runs the BFMs' falling-edge callbacks from that call instead of from a
// method the edge wakes, one process run less per clock. Those callbacks only
// take the time of the fall (bfmSameClockAnswer::fell()), which is the same
// in the generator's delta as in the edge's.
struct bfmDirectFall {
    struct rec {
        std::vector<std::function<void()>> fns;
    };
    static rec *add(const sc_core::sc_interface *sig) {
        rec *&r = regs()[sig];
        if (r == nullptr) {
            r = new rec;
        }
        return r;
    }
    static rec *find(const sc_core::sc_interface *sig) {
        auto it = regs().find(sig);
        return it == regs().end() ? nullptr : it->second;
    }
    static void run(const rec *r) {
        if (r != nullptr) {
            for (auto it = r->fns.rbegin(); it != r->fns.rend(); ++it) {
                (*it)();
            }
        }
    }
private:
    static std::map<const sc_core::sc_interface *, rec *> &regs() {
        static std::map<const sc_core::sc_interface *, rec *> m;
        return m;
    }
};

class bfmEdgeHub {
public:
    static void on(sc_in<bool> &clk, bool rise, std::function<void()> fn) {
        st &s = state();
        s.pending.push_back({&clk, rise, std::move(fn)});
        if (s.binder) {
            return;
        }
        s.binder = true;
        const sc_core::sc_status now = sc_core::sc_get_status();
        if (now == sc_core::SC_ELABORATION || now == sc_core::SC_BEFORE_END_OF_ELABORATION) {
            new binder(sc_core::sc_gen_unique_name("bfmEdgeHub"));
        } else {
            // A BFM built after elaboration: its edges are bound when the
            // simulation next runs.
            sc_core::sc_spawn([] { bfmEdgeHub::bind(); }, sc_core::sc_gen_unique_name("bfmEdgeHubBind"));
        }
    }

private:
    // Binds the pending functions at the end of elaboration.
    struct binder : sc_core::sc_module {
        explicit binder(sc_core::sc_module_name name) : sc_core::sc_module(name) {}
        void end_of_elaboration() override { bfmEdgeHub::bind(); }
    };
    struct entry {
        sc_in<bool> *clk;
        bool rise;
        std::function<void()> fn;
    };
    struct hub {
        std::vector<std::function<void()>> fns;
    };
    struct st {
        std::vector<entry> pending;
        std::map<std::pair<const sc_core::sc_event *, bool>, hub *> hubs;
        bool binder = false;
    };
    static st &state() {
        static st s;
        return s;
    }
    static void bind() {
        st &s = state();
        for (entry &e : s.pending) {
            if (!e.rise) {
                static const bool poll = a2cEnvOn("A2C_BFM_POLL");
                bfmDirectFall::rec *direct = poll ? nullptr
                    : bfmDirectFall::find(dynamic_cast<const sc_core::sc_interface *>(e.clk->get_interface()));
                if (direct != nullptr) {
                    direct->fns.push_back(std::move(e.fn));
                    continue;
                }
            }
            const sc_core::sc_event *ev = e.rise ? &(*e.clk)->posedge_event() : &(*e.clk)->negedge_event();
            hub *&h = s.hubs[{ev, e.rise}];
            if (h == nullptr) {
                h = new hub;
                sc_core::sc_spawn_options opts;
                opts.spawn_method();
                opts.set_sensitivity(ev);
                opts.dont_initialize();
                hub *hp = h;
                sc_core::sc_spawn([hp] {
                    for (auto it = hp->fns.rbegin(); it != hp->fns.rend(); ++it) {
                        (*it)();
                    }
                }, sc_core::sc_gen_unique_name(e.rise ? "bfmEdgeHubRise" : "bfmEdgeHubFall"), &opts);
            }
            h->fns.push_back(std::move(e.fn));
        }
        s.pending.clear();
        s.binder = false;
    }
};

#endif /* BFMCLOCKEDGE_H */
