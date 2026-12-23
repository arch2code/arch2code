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
// The ahb BFMs, external_reg_src_bfm and memory_src_bfm use bfmClockEdge.
// The other BFMs, the status, raw and external_reg dst BFMs included, drive
// only between a rising edge and the sample point (bfmSameClockAnswer in
// bfmContractCheck.h).
//
// bfmClockEdge records the times of the clock's last three changes and from
// them predicts the next one. waitChange() waits for a change due in this
// timestep that has not happened yet, so a thread that samples pins returns in
// the delta where the RTL samples them. inRise() is true in the timestep of a
// rising edge once the clock has risen, and leaveRise() then waits one
// time-resolution step, so a pin written next changes after the edge.
//
// The prediction assumes the clock keeps a steady period from its fourth
// change. sc_clock and the wrapper's free-running clock are always steady.
// The gated lockstep clock is steady only between gating changes. When gating
// starts after the clock has free-run, its first gated change comes one
// lockstep step early, and when the sync link is lost the clock free-runs
// from that moment. Within the first three changes after such a step,
// waitChange() mispredicts twice. It can miss a change due in this timestep,
// so the RTL sees a pin at that edge, or wait for a change that is not due,
// which holds the pin to the next change. Reset is released when gating
// starts, so the first calls out of reset can fall in this window. A model
// stays out of it by making its first pin-driving call no earlier than two
// full clocks after reset release. After link loss the partner is gone, so
// only the local run is affected.
//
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

    explicit bfmClockEdge(sc_module_name name) : sc_module(name) {}

    void end_of_elaboration() override;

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
    bool inRise() const;

    // Before a BFM clears or drops a pin at a rising edge.
    void leaveRise() const {
        if (inRise()) {
            sc_core::wait(sc_get_time_resolution());
        }
    }

private:

    // A change due in this timestep that has not happened yet.
    bool changeDue() const;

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
    struct bfmDirectFallRec *m_shared = nullptr;

};

#include "a2cEnv.h"
#include "q_assert.h"
#include <functional>
#include <string>
#include <vector>
#include <map>

// The timing of a wrapper-driven clock, shared by the BFMs on it in place of
// their own edge records, and the falling-edge callbacks of those BFMs (fns).
struct bfmDirectFallRec {
    std::string clockName;
    std::vector<std::function<void()>> fns;
    sc_core::sc_event leaveRiseEvent;
    sc_core::sc_event offerEvent;
    sc_core::sc_time firstRise;
    sc_core::sc_time half;
    sc_core::sc_time period;
    sc_core::sc_time rise;
    sc_core::sc_time high;
    sc_core::sc_time leaveRiseArmedAt;
    sc_core::sc_time offerArmedAt;
    uint64_t rises = 0;
    bool sharedTiming = false;
    bool hasTiming = false;
    bool measured = false;
    bool gatable = false;
    bool hasAnswer = false;
    bool leaveRiseArmed = false;
    bool offerArmed = false;

    void waitLeaveRise() {
        const sc_core::sc_time now = sc_core::sc_time_stamp();
        if (!leaveRiseArmed || leaveRiseArmedAt != now) {
            leaveRiseArmed = true;
            leaveRiseArmedAt = now;
            leaveRiseEvent.notify(sc_core::sc_get_time_resolution());
        }
        sc_core::wait(leaveRiseEvent);
    }

    void armOffer(const sc_core::sc_time &at) {
        if (!offerArmed || offerArmedAt != at) {
            offerArmed = true;
            offerArmedAt = at;
            offerEvent.notify(at - sc_core::sc_time_stamp());
        }
    }

    void onRise(const sc_core::sc_time &h) {
        if (!hasTiming && h > sc_core::SC_ZERO_TIME) {
            firstRise = sc_core::sc_time_stamp();
            half = h;
            period = h + h;
            hasTiming = true;
        }
        noteRise();
    }

    void noteRise() {
        const sc_core::sc_time now = sc_core::sc_time_stamp();
        if (rises == 0 || now != rise) {
            ++rises;
            rise = now;
        }
    }

    void onFall() {
        static const sc_core::sc_time fourSteps = 4 * sc_core::sc_get_time_resolution();
        high = (rises > 0) ? (sc_core::sc_time_stamp() - rise) : sc_core::SC_ZERO_TIME;
        measured = (high >= fourSteps);
        if (hasAnswer) {
            Q_ASSERT_CTX(high == sc_core::SC_ZERO_TIME || measured,
                         clockName.empty() ? "bfmDirectFall" : clockName,
                         "the clock's high phase of " + high.to_string() + " is shorter than four time-resolution steps, so the "
                         "BFM has no offer point and sample point after the rising edge. Use a longer clock "
                         "or a finer time resolution");
        }
        for (auto it = fns.rbegin(); it != fns.rend(); ++it) {
            (*it)();
        }
    }
};

struct bfmDirectFall {
    using rec = bfmDirectFallRec;
    static rec *add(const sc_core::sc_interface *sig) {
        rec *&r = regs()[sig];
        if (r == nullptr) {
            r = new rec;
            if (const auto *obj = dynamic_cast<const sc_core::sc_object *>(sig)) {
                r->clockName = obj->name();
            }
        }
        return r;
    }
    static rec *find(const sc_core::sc_interface *sig) {
        auto it = regs().find(sig);
        return it == regs().end() ? nullptr : it->second;
    }
    static void run(rec *r) {
        if (r != nullptr) {
            r->onFall();
        }
    }
    static void run(const rec *r) {
        if (r != nullptr) {
            const_cast<rec *>(r)->onFall();
        }
    }
private:
    static std::map<const sc_core::sc_interface *, rec *> &regs() {
        static std::map<const sc_core::sc_interface *, rec *> m;
        return m;
    }
};

inline void bfmClockEdge::end_of_elaboration() {
    static const bool poll = a2cEnvOn("A2C_BFM_POLL");
    bfmDirectFall::rec *rec = poll ? nullptr
        : bfmDirectFall::find(dynamic_cast<const sc_core::sc_interface *>(clk.get_interface()));
    if (rec != nullptr && rec->sharedTiming && !rec->gatable) {
        m_shared = rec;
        return;
    }
    sc_core::sc_spawn_options opts;
    opts.spawn_method();
    opts.set_sensitivity(&clk.value_changed_event());
    opts.dont_initialize();
    sc_core::sc_spawn([this] { record(); }, sc_core::sc_gen_unique_name("clk_edge_rec"), &opts);
}

inline bool bfmClockEdge::inRise() const {
    if (m_shared != nullptr && m_shared->hasTiming) {
        return clk.posedge() || (clk.read() && sc_core::sc_time_stamp() == m_shared->rise);
    }
    return bfmInRise(clk, m_rise);
}

inline bool bfmClockEdge::changeDue() const {
    if (m_shared != nullptr) {
        if (!m_shared->hasTiming) {
            return false;
        }
        const sc_core::sc_time now = sc_core::sc_time_stamp();
        if (now < m_shared->firstRise) {
            return false;
        }
        const sc_dt::uint64 pos = (now.value() - m_shared->firstRise.value()) % m_shared->period.value();
        if (pos == 0) {
            return !clk.read();
        }
        if (pos == m_shared->half.value()) {
            return clk.read();
        }
        return false;
    }
    if (m_seen < 3) {
        return false;
    }
    const sc_core::sc_time now = sc_core::sc_time_stamp();
    if (m_last[2] == now || clk.read() != m_value) {
        return false;
    }
    return m_last[1] + (m_last[2] - m_last[0]) == now;
}

class bfmEdgeHub {
public:
    static void on(sc_in<bool> &clk, bool rise, std::function<void()> fn, bool clockOnly = false) {
        st &s = state();
        s.pending.push_back({&clk, rise, clockOnly, std::move(fn)});
        ensureBinder();
    }
    static void onClockOnly(sc_in<bool> &clk, bool rise, std::function<void()> fn) {
        on(clk, rise, std::move(fn), true);
    }
    static void onBind(std::function<void()> fn) {
        st &s = state();
        s.bindHooks.push_back(std::move(fn));
        ensureBinder();
    }
    static void ensureBinder() {
        st &s = state();
        if (s.binder) {
            return;
        }
        s.binder = true;
        const sc_core::sc_status now = sc_core::sc_get_status();
        if (now == sc_core::SC_ELABORATION || now == sc_core::SC_BEFORE_END_OF_ELABORATION) {
            new binder(sc_core::sc_gen_unique_name("bfmEdgeHub"));
        } else {
            sc_core::sc_spawn([] { bfmEdgeHub::bind(); }, sc_core::sc_gen_unique_name("bfmEdgeHubBind"));
        }
    }

private:
    struct binder : sc_core::sc_module {
        explicit binder(sc_core::sc_module_name name) : sc_core::sc_module(name) {}
        void end_of_elaboration() override { bfmEdgeHub::bind(); }
    };
    struct entry {
        sc_in<bool> *clk;
        bool rise;
        bool clockOnly;
        std::function<void()> fn;
    };
    struct hub {
        bfmDirectFall::rec *shared = nullptr;
        std::vector<std::function<void()>> fns;
    };
    struct st {
        std::vector<entry> pending;
        std::vector<std::function<void()>> bindHooks;
        std::map<std::pair<const sc_core::sc_event *, bool>, hub *> hubs;
        bool binder = false;
    };
    static st &state() {
        static st s;
        return s;
    }
    static hub *ensureHub(const sc_core::sc_event *ev, bool rise, bfmDirectFall::rec *shared) {
        st &s = state();
        hub *&h = s.hubs[{ev, rise}];
        if (h == nullptr) {
            h = new hub;
            h->shared = shared;
            sc_core::sc_spawn_options opts;
            opts.spawn_method();
            opts.set_sensitivity(ev);
            opts.dont_initialize();
            hub *hp = h;
            if (rise) {
                sc_core::sc_spawn([hp] {
                    if (hp->shared != nullptr) {
                        hp->shared->noteRise();
                    }
                    for (auto it = hp->fns.rbegin(); it != hp->fns.rend(); ++it) {
                        (*it)();
                    }
                }, sc_core::sc_gen_unique_name("bfmEdgeHubRise"), &opts);
            } else {
                sc_core::sc_spawn([hp] {
                    for (auto it = hp->fns.rbegin(); it != hp->fns.rend(); ++it) {
                        (*it)();
                    }
                }, sc_core::sc_gen_unique_name("bfmEdgeHubFall"), &opts);
            }
        } else if (shared != nullptr && h->shared == nullptr) {
            h->shared = shared;
        }
        return h;
    }
    static void bind() {
        st &s = state();
        static const bool poll = a2cEnvOn("A2C_BFM_POLL");
        for (auto &hook : s.bindHooks) {
            hook();
        }
        s.bindHooks.clear();
        for (entry &e : s.pending) {
            const auto *sig = dynamic_cast<const sc_core::sc_interface *>(e.clk->get_interface());
            bfmDirectFall::rec *direct = poll ? nullptr : bfmDirectFall::find(sig);
            const bool sharedOk = (direct != nullptr && direct->sharedTiming && !direct->gatable);
            if (!e.rise) {
                if (sharedOk && e.clockOnly) {
                    continue;
                }
                if (direct != nullptr) {
                    direct->fns.push_back(std::move(e.fn));
                    continue;
                }
            }
            if (e.rise && sharedOk && e.clockOnly) {
                continue;
            }
            const sc_core::sc_event *ev = nullptr;
            if (e.rise) {
                ev = &(*e.clk)->posedge_event();
            } else {
                ev = &(*e.clk)->negedge_event();
            }
            hub *h = ensureHub(ev, e.rise, sharedOk ? direct : nullptr);
            h->fns.push_back(std::move(e.fn));
        }
        s.pending.clear();
        s.binder = false;
    }
};

#endif /* BFMCLOCKEDGE_H */
