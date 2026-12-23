#ifndef A2C_CLOCK_GATE_H
#define A2C_CLOCK_GATE_H
// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#include "systemc.h"
#include "q_assert.h"
#include <cstdint>
#include <string>
#include <utility>
#include <vector>

// Which edges of a gated clock pass (spec-clock-reset-requirements.md R27).
// The model has no clock (R26), so the record holds no time: edge k is the
// k-th rising edge, counted from 0, of the free-running clock the gate passes,
// on a grid the gate's supplier and the clock's consumers agree on. The
// supplier's model owns the record of each of its gated: true output clocks
// and records each change of the gate's enable as "from edge k on the clock
// runs, or is stopped", in order of k. A latch-based ICG passes edge k when the
// enable its latch holds in the low phase before edge k is 1, so the supplier
// records the first edge its latched enable reaches. With no change recorded
// the clock runs from edge 0.
class a2cClockGate
{
public:
    // Supplier only. k never falls below the last recorded change; a second
    // change at the same k replaces the first from that edge on.
    void change(uint64_t k, bool on)
    {
        Q_ASSERT_CTX(changes_.empty() || k >= changes_.back().first, "a2cClockGate",
                     "change at edge " + std::to_string(k) + " is before the last recorded change at edge " +
                         std::to_string(changes_.back().first));
        changes_.emplace_back(k, on);
        if (sc_core::sc_is_running()) changed_.notify();
    }
    bool runsAt(uint64_t k) const
    {
        bool r = true;
        for (const auto &c : changes_)
        {
            if (c.first > k) break;
            r = c.second;
        }
        return r;
    }
    // The number of edges in [a, b] at which the clock runs, 0 when b < a.
    uint64_t runsIn(uint64_t a, uint64_t b) const
    {
        if (b < a) return 0;
        uint64_t n = 0, from = a;
        bool r = runsAt(a);
        for (const auto &c : changes_)
        {
            if (c.first <= a) continue;
            if (c.first > b) break;
            if (r) n += c.first - from;
            from = c.first;
            r = c.second;
        }
        if (r) n += b - from + 1;
        return n;
    }
    // The first edge after k at which a recorded change takes effect,
    // UINT64_MAX when none is recorded yet.
    uint64_t nextChange(uint64_t k) const
    {
        for (const auto &c : changes_)
            if (c.first > k) return c.first;
        return UINT64_MAX;
    }
    uint64_t changeCount() const { return changes_.size(); }
    // Notified immediately at each change recorded while the simulation runs.
    const sc_core::sc_event &changedEvent() const { return changed_; }

private:
    std::vector<std::pair<uint64_t, bool>> changes_;
    sc_core::sc_event changed_;
};

// A block clock's model side, for a clock that can reach a gate record through
// the clock maps. The generated Base class holds one per such clock, and the
// generated container constructors bind each to the clock that drives its net.
// A gated output owns its record, unless a wrapper binds it to the record of
// the model it wraps.
class a2cClock
{
public:
    explicit a2cClock(bool owner) : owner_(owner) {}
    a2cClock(const a2cClock &) = delete;
    a2cClock &operator=(const a2cClock &) = delete;
    // Generated container and wrapper code only, once per clock.
    void bind(const a2cClock &driver)
    {
        Q_ASSERT_CTX(src_ == nullptr, "a2cClock", "a clock is bound twice");
        src_ = &driver;
    }
    // The record of the gated output this clock is bound to, nullptr for a
    // clock that reaches none, which always runs.
    const a2cClockGate *gate() const
    {
        if (src_) return src_->gate();
        return owner_ ? &record_ : nullptr;
    }
    // The supplier's own record of its gated output.
    a2cClockGate &record()
    {
        Q_ASSERT_CTX(owner_ && src_ == nullptr, "a2cClock", "record() of a clock that is not a gated output, or of a wrapper's");
        return record_;
    }

private:
    bool owner_;
    const a2cClock *src_ = nullptr;
    a2cClockGate record_;
};

#endif // A2C_CLOCK_GATE_H
