#ifndef BFMCONTRACTCHECK_H
#define BFMCONTRACTCHECK_H
// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE

#include "systemc.h"
#include "logging.h"
#include "interfaceBase.h"
#include "q_assert.h"
#include "bfmClockEdge.h"
#include "thunkRelayAdapter.h"
#include "a2cEnv.h"
#include "bitTwiddling.h"
#include <algorithm>
#include <cstddef>
#include <format>
#include <functional>
#include <string>
#include <unordered_map>
#include <vector>

// Counts violations of the interface contract between a BFM and its HDL. The
// first is logged with its time and the total at end of simulation. A UVM run
// sets toUvm, which queues the first violation of every check not built
// warnOnly for the testbench module. It takes each with
// a2c_bfm_contract_break() and raises it as a UVM_ERROR, so a test can expect
// one with a report catcher. A violation the testbench never took fails the
// run at the end (failUntaken()). A check built failsRun marks a violation
// after which the model and the HDL disagree on a transfer. Outside UVM it
// fails the run at its first violation. In a UVM run, UVM owns the verdict:
// the UVM_ERROR fails the test unless the test expects the break, and an
// untaken break fails the run through failUntaken().
struct bfmContractCheck {
    static inline bool toUvm = false;
    // A function-local static for the same clang 18.1.8 crash as hdlWokeMap().
    static std::vector<std::string> &uvmBreaks() {
        static std::vector<std::string> breaks;
        return breaks;
    }
    static inline std::size_t uvmTaken = 0;
    logBlock log_;
    const std::string what_;
    const std::string unit_;
    const bool warnOnly_;
    const bool failsRun_;
    uint64_t count_ = 0;
    bfmContractCheck(std::string name, std::string what, std::string unit, bool warnOnly = false, bool failsRun = false)
        : log_(name), what_(what), unit_(unit), warnOnly_(warnOnly), failsRun_(failsRun) {}
    void fail(const sc_time &edge, const std::string &detail = "") {
        if (count_++ == 0) {
            const std::string msg = std::format("{} at {}{}", what_, edge.to_string(), detail);
            log_.logPrint(msg, LOG_IMPORTANT);
            if (toUvm && !warnOnly_) {
                uvmBreaks().push_back(log_.getLogPrefix() + msg);
            }
            if (failsRun_ && !toUvm) {
                errorCode::fail(log_.getLogPrefix() + msg);
            }
        }
    }
    void report(void) {
        if (count_ != 0) {
            log_.logPrint(std::format("{}, {} {} in total", what_, count_, unit_), LOG_IMPORTANT);
        }
    }
    static void failUntaken(void) {
        if (uvmTaken < uvmBreaks().size()) {
            errorCode::fail(std::format("{} BFM contract break(s) never reached UVM, the first: {}",
                                        uvmBreaks().size() - uvmTaken, uvmBreaks()[uvmTaken]));
        }
    }
};

struct bfmSameClockAnswer;
class bfmDrivenBeat;

// The clock of each BFM, found through the channel its port binds. A model
// part that stands for RTL storage clocked like one of the model's ports
// takes that port's BFM clock from here; a channel with no BFM has none.
// A BFM registered with its bfmSameClockAnswer is also named by
// droveSince() when it drove a pin from a given time up to now.
struct bfmClocks {
    struct entry {
        sc_port_base *port;
        const sc_in<bool> *clk;
        bfmSameClockAnswer *answer;
        bool sleepAware;
        bool observed;
    };
    // A function-local static for the same clang 18.1.8 crash as hdlWokeMap().
    static std::vector<entry> &all() {
        static std::vector<entry> entries;
        return entries;
    }
    static bool &hookPending() {
        static bool pending = false;
        return pending;
    }
    static void add(sc_port_base &port, const sc_in<bool> &clk, bfmSameClockAnswer *answer = nullptr,
                    bool sleepAware = false) {
        all().push_back({&port, &clk, answer, sleepAware, false});
        if (!hookPending()) {
            hookPending() = true;
            bfmEdgeHub::onBind([] {
                hookPending() = false;
                bfmClocks::bindShared();
            });
        }
    }
    static void bindShared();
    // Mark a BFM clock as externally observed (non-BFM consumer waiting on
    // posedge/negedge/value_changed): disables clock sleep.
    static void observe(const sc_in<bool> *clk) {
        if (clk == nullptr) {
            return;
        }
        if (const auto *sig = dynamic_cast<const sc_core::sc_interface *>(clk->get_interface())) {
            bfmDirectFall::blockExternalObserver(sig);
        }
    }
    static const sc_in<bool> *of(sc_interface *chnl) {
        for (entry &e : all()) {
            if (e.port->get_interface() == chnl) {
                e.observed = true;
                observe(e.clk);
                return e.clk;
            }
        }
        return nullptr;
    }
    // The BFM and the channel its port binds, which carries the model port's name.
    static std::string describe(const entry &e) {
        const auto *chnl = dynamic_cast<const sc_object *>(e.port->get_interface());
        return std::format("{} on {}", e.port->get_parent_object()->name(), chnl != nullptr ? chnl->name() : "an unbound port");
    }
    static std::string portOf(const bfmSameClockAnswer *answer);
    // a2c perf: the BFM that registered answer, or the current process's
    // parent when none did. A BFM's edge callbacks can run from the edge hub
    // or from the clock generator (bfmEdgeHub, bfmDirectFall), so the current
    // process need not be the BFM's own.
    static std::string ownerOf(const bfmSameClockAnswer *answer) {
        for (const entry &e : all()) {
            if (e.answer == answer) {
                return e.port->get_parent_object()->name();
            }
        }
        return sc_get_current_process_handle().get_parent_object()->name();
    }
    static std::vector<std::string> droveSince(const sc_time &from);
};

// The BFM ports that drove a pin from sampled to the rising edge, the
// candidates for a combinational path. The port's own BFM is one when another
// of its channels drove, as an AXI BFM's W channel can after its AW channel's
// read.
inline std::string bfmDroveSince(const sc_time &sampled) {
    const std::vector<std::string> drove = bfmClocks::droveSince(sampled);
    std::string ports;
    for (const std::string &p : drove) {
        ports += (ports.empty() ? "" : ", ") + p;
    }
    return drove.empty() ? std::string("no tracked BFM port drove a pin from then to the edge")
                         : "BFM ports that drove a pin from then to the edge: " + ports;
}

// The tail of a break of the sample-point precondition, found at the rising
// edge: the port, what was sampled when, and bfmDroveSince().
inline std::string bfmPreconditionBreak(const bfmSameClockAnswer *self, const std::string &sampledWhat, const sc_time &sampled) {
    return std::format(
        " ({}, {} at {}). The RTL breaks the precondition that on BFM ports an HDL ready, ack "
        "or read data does not depend combinationally on a pin another BFM drives; {}",
        bfmClocks::portOf(self), sampledWhat, sampled.to_string(), bfmDroveSince(sampled));
}

// The tail for a ready read high at or after the offer point and low at the
// last sample point. RTL whose outputs settle after the offer point gives
// this on Xcelium or VCS, as does a combinational path from another BFM's
// pin.
inline std::string bfmLateReadyBreak(const bfmSameClockAnswer *self, const sc_time &sampled, const sc_time &low) {
    return std::format(
        " ({}, ready sampled high at {}, low at the last sample point {}). Ready changed after the offer point. "
        "RTL outputs on BFM ports must settle by the offer point, halfway through the clock's high phase, and an "
        "HDL ready, ack or read data must not depend combinationally on a pin another BFM drives; {}",
        bfmClocks::portOf(self), sampled.to_string(), low.to_string(), bfmDroveSince(sampled));
}

// A dst BFM completes the model's call at a sample point where ready is
// high, so the HDL must keep ready high to the next rising edge. A ready
// that falls in between leaves the model with a transfer the HDL never made,
// so the check is built failsRun. BFM pins change up to the rising edge,
// so RTL whose ready, ack or read data follows a pin another BFM drives
// combinationally can drop it after the BFM read it; the message names the
// BFM ports that drove a pin from the read to the edge.
struct bfmReadyLowered : bfmContractCheck {
    bfmReadyLowered(std::string name)
        : bfmContractCheck(name, "HDL lowered ready after the sample point where the model's call completed", "clock edges",
                           false, true) {}
    void fail(const bfmSameClockAnswer *self, const sc_time &sampled) {
        bfmContractCheck::fail(sc_time_stamp(), bfmPreconditionBreak(self, "ready sampled high", sampled));
    }
    void failLate(const bfmSameClockAnswer *self, const sc_time &sampled, const sc_time &low) {
        bfmContractCheck::fail(sc_time_stamp(), bfmLateReadyBreak(self, sampled, low));
    }
};

// The read data a BFM hands the model, at a dst BFM's sample point or
// memory_dst_bfm's offer point, must still be on the pins at the next rising
// edge, where the HDL transfers it. Read data that changes in between gives
// the model a value the HDL never sent, so the check is built failsRun, as
// bfmReadyLowered is. A BFM whose response carries more than read data
// names it in what.
template <typename PINS_T>
struct bfmReadDataChanged : bfmContractCheck {
    PINS_T sampled_{};
    sc_time sampledAt_;
    bfmReadDataChanged(std::string name,
                       std::string what = "HDL changed read data after the sample point where the model received it")
        : bfmContractCheck(name, what, "clock edges", false, true) {}
    void sample(const PINS_T &pins) {
        sampled_ = pins;
        sampledAt_ = sc_time_stamp();
    }
    // At the rising edge after sample(), outside reset.
    void check(const bfmSameClockAnswer *self, const PINS_T &pins) {
        if (!(pins == sampled_)) {
            fail(sc_time_stamp(), bfmPreconditionBreak(self, "read data sampled", sampledAt_));
        }
    }
};

// Reports a port whose model waits on the clock between port calls, which a
// transactional model must not do. Such a model comes back to the port on the
// first edge after each transfer, too late to transfer on it, so the port
// moves one beat per two clocks. A return counts only if the model called the
// port in that edge's own delta or earlier, which is what a model waiting on
// the clock does. A model woken by another channel's delta notification runs
// later and is not counted. Nor is a call from a model thread that a memory
// BFM woke in that delta, whose channel notifies immediately: the HDL paces
// that model, not a wait of its own. Nor is one from a thread whose read took
// a beat that a timed delay held until that edge, or one from a thread whose
// delayed write returned in that timestep, unless the edge came after the
// return. The count is a heuristic: a call in the edge's delta looks the
// same whether a wait on the clock or something else brought the thread
// there. With a gated clock under --delay, a thread whose next call follows
// its delayed write in that delta, after a delta wait or an untimed channel
// handshake, is counted though it never waits on the clock; telling the two
// apart needs the kernel's record of which event woke the thread, which
// SystemC does not publish. So on a channel with an active delay the report
// says the model may be clock-paced and claims no rate. The report is logged
// once per port and never fails a run, UVM included: the model still runs,
// at the rate its own waits allow.
struct bfmClockPaced {
    static constexpr int threshold = 32;
    struct wake {
        sc_time time;
        sc_dt::uint64 delta;
        bool beforeEdge;
    };
    // A function-local static: an inline data member with a dynamic initializer in this header
    // crashes clang 18.1.8 when it compiles a generated Base module's PCM to an object.
    static std::unordered_map<const sc_object *, wake> &hdlWokeMap() {
        static std::unordered_map<const sc_object *, wake> woke;
        return woke;
    }
    logBlock log_;
    std::string port_;
    // The channel whose timed delay the report reads, set at elaboration.
    const interfaceBase *timed_ = nullptr;
    sc_time transfer_;
    sc_time prevEdge_;
    sc_time edgeAfter_;
    sc_dt::uint64 edgeAfterDelta_ = 0;
    bool started_ = false;
    bool edgeAfterKnown_ = false;
    int run_ = 0;
    bool told_ = false;
    bfmClockPaced(std::string name) : log_(name) {}
    // Called in a model thread that a channel call from a BFM has just woken
    // with an immediate notification, or that a rdy_vld channel's read()
    // returned to with a beat whose write's timed delay ended in this
    // timestep.
    static void hdlWokeModel(void) { markWoke(false); }
    // Called in a model thread that a rdy_vld channel's write() returned to in
    // the timestep where the write's own timed delay ended. With a clock that
    // changes a delta after the timed wake, that can be before the clock edge
    // of the timestep. A call the thread makes at or after an edge that came
    // after this return may follow a wait on that edge, so it is counted.
    static void delayedWriteReturned(void) { markWoke(true); }
    // Only a BFM's check reads the map, so a run with no BFM leaves it empty.
    static void markWoke(bool beforeEdge) {
        if (bfmClocks::all().empty()) {
            return;
        }
        hdlWokeMap()[sc_get_current_process_handle().get_process_object()] = {sc_time_stamp(), sc_delta_count(),
                                                                               beforeEdge};
    }
    // The method and the driver wake on the same edge in either order. The
    // driver records a transfer at its own edge, so the method's previous edge
    // equals it only on the first edge after the transfer.
    void edge(const sc_time &now) {
        if (started_ && prevEdge_ == transfer_) {
            edgeAfter_ = now;
            edgeAfterDelta_ = sc_delta_count();
            edgeAfterKnown_ = true;
        }
        prevEdge_ = now;
    }
    void transfer(const sc_time &now, const sc_time &callTime, sc_dt::uint64 callDelta, const sc_object *caller) {
        if (told_) {
            return;
        }
        const auto woke = hdlWokeMap().find(caller);
        const bool hdlWoke = woke != hdlWokeMap().end() && woke->second.time == callTime && callDelta >= woke->second.delta
                             && !(woke->second.beforeEdge && woke->second.delta < edgeAfterDelta_
                                  && callDelta >= edgeAfterDelta_);
        const bool paced = edgeAfterKnown_ && callTime == edgeAfter_ && callDelta <= edgeAfterDelta_ && !hdlWoke;
        run_ = paced ? run_ + 1 : 0;
        if (run_ == threshold) {
            told_ = true;
            const std::string msg =
                timed_ && timed_->timedDelayActive()
                    ? std::format("port {}: the model came back exactly one clock after each of {} transfers in a "
                                  "row, with each call in the clock edge's delta, so the model may wait on the clock "
                                  "between port calls. Under --delay this can also be a model whose next call follows "
                                  "its delayed write in the same delta, and the delay may set the port's rate. A "
                                  "transactional model must not wait on clock edges: check the model for one",
                                  port_, threshold)
                    : std::format("port {}: the model came back exactly one clock after each of {} transfers in a "
                                  "row, so it waits on the clock between port calls and the port moves one beat per "
                                  "two clocks. A transactional model must not wait on clock edges: remove the wait "
                                  "from the model", port_, threshold);
            log_.logPrint(msg, LOG_IMPORTANT);
        }
        transfer_ = now;
        started_ = true;
        edgeAfterKnown_ = false;
    }
};

// An HDL requester on a handshake where the BFM answers holds its request and
// its data from the edge the BFM takes them to the edge the BFM completes the
// transfer. The model has the transfer from the take on, so a request the HDL
// drops or changes in between is one the model took and the HDL did not
// complete, so the check is built failsRun. The driver checks each edge it
// waits on itself; the monitor checks the edges that pass while the driver is
// blocked in the model's call. A reset abandons the request taken before it,
// also a reset that asserts and releases between two edges: no edge after
// the reset checks it, and the driver lets the model's call finish but gives
// the HDL no answer for it.
template <typename PINS_T>
struct bfmHeldRequest {
    bfmContractCheck check_;
    PINS_T taken_{};
    sc_time takeTime_;
    bool inCall_ = false;
    bool abandoned_ = false;
    bfmHeldRequest(std::string name, sc_in<bool> &rst_n)
        : check_(name, "HDL dropped or changed a request between the edge the BFM took it and the edge it completed",
                 "clock edges", false, true) {
        sc_spawn_options opts;
        opts.spawn_method();
        opts.set_sensitivity(&rst_n.neg());
        opts.dont_initialize();
        sc_spawn([this] { reset(); }, sc_core::sc_gen_unique_name("held_reset", true), &opts);
    }
    void take(const PINS_T &pins) {
        takeLater(pins);
        abandoned_ = false;
    }
    // As take(), for a BFM that takes a request in two steps and cleared
    // abandoned_ at the edge of the first, so a reset since that edge still
    // abandons the request.
    void takeLater(const PINS_T &pins) {
        taken_ = pins;
        takeTime_ = sc_time_stamp();
    }
    // Called on each rising edge in reset, and when reset asserts.
    void reset() { abandoned_ = true; }
    void check(bool held, const PINS_T &pins) {
        if (!abandoned_ && (!held || !(pins == taken_))) {
            check_.fail(sc_time_stamp());
        }
    }
    // True while the model holds a request taken at an earlier edge, the
    // edges monitor() checks.
    bool holding() const { return inCall_ && sc_time_stamp() > takeTime_; }
    void monitor(bool held, const PINS_T &pins) {
        if (holding()) {
            check(held, pins);
        }
    }
};

// Lets a BFM answer the HDL in the clock the HDL asked, as RTL whose ready
// or ack follows its input combinationally does. A value read one step after
// the last pin change it depends on has settled. The offer point comes after
// the BFMs' own drives one step after the edge and a UVM driver's 100 ps
// after it, so a src BFM hands the model what the HDL drove there. The high
// phase is measured at every falling edge, so the BFM follows the clock it is
// given. rose() may be called by both a rising-edge method and a thread woken
// by that edge, in either order.
struct bfmSameClockAnswer {
private:
    sc_time rise_;
    sc_time high_;
    // Rising edges seen, once each however many callers report one, so an
    // idle wait can count the edges that passed while it slept.
    uint64_t rises_ = 0;
public:
    bfmDirectFall::rec *shared_ = nullptr;
    sc_time drove_;
    bool hasDriven_ = false;
    sc_event_or_list idleReqEv_;
    const sc_event *idleReqPinEv_ = nullptr;
    bfmDirectFall::rec *shared() const { return shared_; }
    const sc_time &rise() const { return shared_ ? shared_->rise : rise_; }
    const sc_time &high() const { return shared_ ? shared_->high : high_; }
    uint64_t rises() const { return shared_ ? shared_->rises : rises_; }
    bool isHigh(const sc_in<bool> &clk) const {
        return clk.read() || (shared_ && sc_time_stamp() < shared_->virtualHighUntil);
    }
    bool inRise(const sc_in<bool> &clk) const {
        return clk.posedge() || (clk.read() && sc_time_stamp() == rise());
    }
    void rose() {
        if (shared_) {
            shared_->noteRise();
            return;
        }
        const sc_time now = sc_time_stamp();
        if (rises_ == 0 || now != rise_) {
            ++rises_;
        }
        rise_ = now;
    }
    // Called from the BFM's falling-edge method. A clock that starts high, as
    // an sc_clock built with posedge_first false does, falls at time 0 before
    // any rising edge and measures zero; the next falling edge measures it.
    void fell() {
        if (shared_) {
            Q_ASSERT_CTX(shared_->high == SC_ZERO_TIME || shared_->measured, bfmClocks::ownerOf(this),
                         std::format("the clock's high phase of {} is shorter than four time-resolution steps, so the "
                                     "BFM has no offer point and sample point after the rising edge. Use a longer clock "
                                     "or a finer time resolution", shared_->high.to_string()));
            return;
        }
        high_ = sc_time_stamp() - rise_;
        Q_ASSERT_CTX(high_ == SC_ZERO_TIME || measured(), bfmClocks::ownerOf(this),
                     std::format("the clock's high phase of {} is shorter than four time-resolution steps, so the "
                                 "BFM has no offer point and sample point after the rising edge. Use a longer clock "
                                 "or a finer time resolution", high_.to_string()));
    }
    bool droveSince(const sc_time &from) const {
        return hasDriven_ && drove_ >= from && drove_ < sc_time_stamp();
    }
    // False until a high phase of at least four steps has been measured. The
    // resolution is fixed once a time has been made, so four steps are
    // computed once, at the first call.
    bool measured() const {
        if (shared_) {
            return shared_->measured;
        }
        static const sc_time fourSteps = 4 * sc_get_time_resolution();
        return high_ >= fourSteps;
    }
    sc_time offerPoint() const { return sc_time::from_value(rise().value() + (high().value() >> 1)); }
    sc_time lastSamplePoint() const {
        return sc_time::from_value(rise().value() + high().value() - sc_get_time_resolution().value());
    }
    // Called at a rising edge, after leaveRise(), so rise_ is this edge's.
    // False, with the request not to be taken in this clock, until a high
    // phase has been measured, or when this clock's offer point has passed.
    bool waitOfferPoint(const sc_in<bool> &clk) {
        return measured() && waitInClock(clk, offerPoint());
    }
    // An answer the model gives while the clock is high goes on the pins at
    // once, before the falling edge. A later one goes on them one step after
    // the next rising edge, so the pins never change between a falling edge
    // and the rising edge after it. One that comes in the timestep of a rising
    // edge, after the clock rose, also goes on them one step later
    // (bfmLeaveRise() in bfmClockEdge.h).
    void waitDrivePoint(const sc_in<bool> &clk) {
        if (!isHigh(clk)) {
            wait(clk.posedge_event());
            if (shared_) {
                shared_->waitLeaveRise();
            } else {
                wait(sc_get_time_resolution());
            }
        } else {
            leaveRise(clk);
        }
    }
    // Before a BFM clears or drops a pin: waits out the timestep of a rising
    // edge, so the pin changes one step after it, at the same point as the
    // next drive.
    void leaveRise(const sc_in<bool> &clk) const {
        if (inRise(clk)) {
            if (shared_) {
                shared_->waitLeaveRise();
            } else {
                sc_core::wait(sc_get_time_resolution());
            }
        }
    }
    // Called at any point in a clock. False when the clock is low or this
    // clock's offer point has passed.
    bool waitOfferPointInClock(const sc_in<bool> &clk) {
        return measured() && waitInClock(clk, offerPoint());
    }
    // Called at any point in a clock. False when the clock is low or this
    // clock's last sample point has passed.
    bool waitLastSamplePointInClock(const sc_in<bool> &clk) {
        return measured() && waitInClock(clk, lastSamplePoint());
    }
    // Called as a BFM drives a beat's pins. True, with sampled set, at the
    // first sample point where ready is high: one step after the drive or
    // the offer point, whichever is later, then the last sample point. The
    // HDL's transfer is certain there, so the model's next call reaches its
    // port before the edge. Ready is not read in the drive's own timestep,
    // because a ready that follows the send's pins settles some deltas later.
    // If ready is low at both, or the send was driven at the last sample
    // point, ready is read at the next rising edge: false if it is high there,
    // otherwise again at the next clock's sample points. edge() runs at each
    // rising edge waited on. A reset that drives the beat again restarts the
    // wait from that drive (bfmDrivenBeat).
    template <typename READY, typename EDGE>
    bool waitTaken(bfmDrivenBeat &beat, READY ready, EDGE edge, sc_time &sampled);
    // The rising edge after waitTaken() returned true. False when ready fell
    // before it, so the HDL did not take the beat; outside reset lowered
    // fails the run. Also false when a reset took the beat off the pins
    // before the edge and drove it again after the reset. Ready sampled
    // before the last sample point is read again there, only to name a
    // late-settling ready in the message. The thread then waits for the same
    // rising edge as before; a rising edge that comes before the last sample
    // point ends the wait early.
    template <typename READY>
    bool waitTakenEdge(bfmDrivenBeat &beat, READY ready, const sc_time &sampled, bfmReadyLowered &lowered);
    template <typename READY>
    bool waitTakenEdge(bfmDrivenBeat &beat, READY ready, const sc_time &sampled, bfmReadyLowered &lowered,
                       const sc_event &change);
    // Called as the BFM changes its pins, for bfmPreconditionBreak(). A BFM
    // drives its next beat one step after the rising edge, so at the edge,
    // where a break asks who drove since the read, the latest drive is still
    // the one before the edge.
    void driving() {
        drove_ = sc_time_stamp();
        hasDriven_ = true;
    }
    // a2c perf: waitTaken() for a ready() that reads one pin. While the pin
    // is low past both sample points, the thread waits for it to change, or
    // for reset, instead of polling each rising edge. edges(n) stands for n
    // calls of edge() on rising edges passed with the pin low. Needs rose()
    // on every rising edge, as from an edge method. A2C_BFM_POLL=1 keeps the
    // polling loop of waitTaken().
    template <typename READY, typename EDGE, typename EDGES>
    bool waitTakenIdle(bfmDrivenBeat &beat, READY ready, EDGE edge, EDGES edges, const sc_event &change,
                       sc_time &sampled);
    // a2c perf: idle wait for a BFM that samples a request pin, called after
    // leaveRise() at the top of its loop with its outputs already lowered.
    // With the request low out of reset, a clock of polling changes nothing,
    // so the thread waits for the request or reset to change instead.
    // Returns where the polling loop would be at the wake: 0 before this
    // clock's offer point, 1 at or past it (wait for the next rising edge), 2
    // in the timestep of a rising edge (start the loop again). A request that
    // rises at the offer point itself settles a delta after the polling
    // loop's read there, so it too waits for the next edge. A2C_BFM_POLL=1
    // keeps the polling loop, for comparison.
    template <typename PIN_T>
    int idleUntilRequest(const sc_in<bool> &clk, const PIN_T &req, const sc_in<bool> &rst_n) {
        static const bool poll = a2cEnvOn("A2C_BFM_POLL");
        if (poll || req.read() || !rst_n.read()) {
            return 0;
        }
        {
            bfmClockIdle _idle(shared_);
            const sc_event &reqEv = req.value_changed_event();
            if (idleReqPinEv_ != &reqEv) {
                idleReqEv_ = reqEv | rst_n.value_changed_event();
                idleReqPinEv_ = &reqEv;
            }
            wait(idleReqEv_);
        }
        if (inRise(clk)) {
            return 2;
        }
        if (isHigh(clk) && measured() && sc_time_stamp() < offerPoint()) {
            return 0;
        }
        return 1;
    }
private:
    bool waitInClock(const sc_in<bool> &clk, const sc_time &at) {
        const sc_time now = sc_time_stamp();
        if (!isHigh(clk) || now > at) {
            return false;
        }
        if (now < at) {
            if (shared_ && at == offerPoint()) {
                shared_->armOffer(at);
                sc_core::wait(shared_->offerEvent);
            } else {
                wait(at - now);
            }
        }
        return isHigh(clk);
    }
    // As waitInClock(), with the beat on the pins. Sets redrove, and returns
    // false, when a reset drove the beat again.
    bool waitInClock(bfmDrivenBeat &beat, const sc_time &at, bool &redrove);
};

// Called by a dst BFM at its drive point. A model call that reaches the BFM
// in reset goes on the pins one step after the first rising edge out of it,
// so no valid is high in reset and the call is not lost.
inline void bfmDriveOutOfReset(bfmSameClockAnswer &clock, const sc_in<bool> &clk, const sc_in<bool> &rst_n) {
    if (rst_n.read()) {
        return;
    }
    do {
        wait(clk.posedge_event());
        clock.rose();
    } while (!rst_n.read());
    clock.leaveRise(clk);
}

// A BFM waits through this class while its valid or request is on the pins.
// The protocols hold it low in reset, which AXI4 lets assert asynchronously,
// so the pins go idle in the delta after rst_n falls and no edge in reset
// sees the beat. With a drive function the beat goes back on the pins one
// step after the first rising edge out of reset, as a call made in reset
// does, and the model's call completes when the HDL takes it. Without one, as
// for AXI R and B and the AHB address phase, the BFM's own reset handling
// takes over at the next edge.
class bfmDrivenBeat {
public:
    bfmDrivenBeat(bfmSameClockAnswer &clock, const sc_in<bool> &clk, const sc_in<bool> &rst_n,
                  std::function<void()> idle, std::function<void()> drive = nullptr)
        : clock_(clock), clk_(clk), rst_n_(rst_n), idle_(std::move(idle)), drive_(std::move(drive)) {}
    const sc_in<bool> &clk() const { return clk_; }
    const sc_in<bool> &rst_n() const { return rst_n_; }
    // Number of resets that drove the beat again.
    unsigned redrives() const { return redrives_; }
    // Puts the beat on the pins now.
    void drive() {
        clock_.driving();
        drive_();
        up_ = true;
    }
    // Drives the idle pins now.
    void idle() {
        idle_();
        up_ = false;
    }
    // Puts the beat on the pins at the drive point, out of reset.
    void raise() {
        clock_.waitDrivePoint(clk_);
        bfmDriveOutOfReset(clock_, clk_, rst_n_);
        drive();
    }
    // Takes the beat off the pins one step after the edge that took it.
    void lower() {
        clock_.leaveRise(clk_);
        idle();
    }
    // Waits until end. True when a reset drove the beat again, which ends the
    // wait there.
    bool waitUntil(const sc_time &end) {
        if (reset()) {
            return true;
        }
        while (sc_time_stamp() < end) {
            if (clock_.shared() && end == clock_.offerPoint()) {
                clock_.shared()->armOffer(end);
                sc_core::wait(offerOrReset());
            } else {
                sc_core::wait(end - sc_time_stamp(), rst_n_.negedge_event());
            }
            if (reset()) {
                return true;
            }
        }
        return false;
    }
    // As waitUntil(), but a rising edge before end also ends the wait.
    bool waitUntilOrEdge(const sc_time &end) {
        if (reset()) {
            return true;
        }
        while (sc_time_stamp() < end) {
            sc_core::wait(end - sc_time_stamp(), edgeOrReset());
            if (reset()) {
                return true;
            }
            if (clk_.posedge()) {
                return false;
            }
        }
        return false;
    }
    // Waits for the next rising edge. True, with no edge, when a reset drove
    // the beat again.
    bool waitEdge() {
        if (reset()) {
            return true;
        }
        while (true) {
            sc_core::wait(edgeOrReset());
            if (reset()) {
                return true;
            }
            if (clk_.posedge()) {
                return false;
            }
        }
    }
    // Waits for the next rising edge or a change on ready (or reset).
    // Returns true if a reset redrove the beat; otherwise caller checks clk_.posedge().
    bool waitEdgeOrChange(const sc_event &change) {
        if (reset()) {
            return true;
        }
        sc_core::wait(edgeResetOrChange(change));
        if (reset()) {
            return true;
        }
        return false;
    }
    const sc_event_or_list &resetOrChange(const sc_event &change) {
        if (idleChangeEv_ != &change) {
            resetChange_ = rst_n_.negedge_event() | change;
            idleChangeEv_ = &change;
        }
        return resetChange_;
    }
    // Waits for the next rising edge with the beat on the pins.
    void heldEdge() {
        while (waitEdge()) {
        }
        clock_.rose();
    }
private:
    // The rising edge of clk or the falling edge of rst_n, built once, at the
    // first wait (the ports are bound by then), and waited on as one list.
    const sc_event_or_list &edgeOrReset() {
        if (!edgeOrResetBuilt_) {
            edgeOrReset_ |= clk_.posedge_event();
            edgeOrReset_ |= rst_n_.negedge_event();
            edgeOrResetBuilt_ = true;
        }
        return edgeOrReset_;
    }
    const sc_event_or_list &offerOrReset() {
        if (!offerOrResetBuilt_) {
            offerOrReset_ |= clock_.shared()->offerEvent;
            offerOrReset_ |= rst_n_.negedge_event();
            offerOrResetBuilt_ = true;
        }
        return offerOrReset_;
    }
    const sc_event_or_list &edgeResetOrChange(const sc_event &change) {
        if (changeEv_ != &change) {
            edgeResetChange_ = clk_.posedge_event() | rst_n_.negedge_event() | change;
            changeEv_ = &change;
        }
        return edgeResetChange_;
    }
    bool reset() {
        if (rst_n_.read()) {
            return false;
        }
        if (!drive_) {
            idle();
            return false;
        }
        if (!up_) {
            return false;
        }
        idle();
        bfmDriveOutOfReset(clock_, clk_, rst_n_);
        drive();
        redrives_++;
        return true;
    }
    bfmSameClockAnswer &clock_;
    const sc_in<bool> &clk_;
    const sc_in<bool> &rst_n_;
    std::function<void()> idle_;
    std::function<void()> drive_;
    bool up_ = false;
    unsigned redrives_ = 0;
    sc_event_or_list edgeOrReset_;
    bool edgeOrResetBuilt_ = false;
    sc_event_or_list offerOrReset_;
    bool offerOrResetBuilt_ = false;
    sc_event_or_list edgeResetChange_;
    const sc_event *changeEv_ = nullptr;
    sc_event_or_list resetChange_;
    const sc_event *idleChangeEv_ = nullptr;
};

inline bool bfmSameClockAnswer::waitInClock(bfmDrivenBeat &beat, const sc_time &at, bool &redrove) {
    if (!isHigh(beat.clk()) || sc_time_stamp() > at) {
        return false;
    }
    if (beat.waitUntil(at)) {
        redrove = true;
        return false;
    }
    return isHigh(beat.clk());
}

template <typename READY, typename EDGE>
bool bfmSameClockAnswer::waitTaken(bfmDrivenBeat &beat, READY ready, EDGE edge, sc_time &sampled) {
    sc_time drove = sc_time_stamp();
    while (true) {
        bool redrove = false;
        if (measured()) {
            const sc_time first = std::max(drove + sc_get_time_resolution(), offerPoint());
            const sc_time last = lastSamplePoint();
            if ((first <= last && waitInClock(beat, first, redrove) && ready()) ||
                (!redrove && sc_time_stamp() < last && waitInClock(beat, last, redrove) && ready())) {
                sampled = sc_time_stamp();
                return true;
            }
        }
        if (!redrove && !beat.waitEdge()) {
            rose();
            edge();
            if (ready()) {
                return false;
            }
        }
        drove = sc_time_stamp();
    }
}

template <typename READY, typename EDGE, typename EDGES>
bool bfmSameClockAnswer::waitTakenIdle(bfmDrivenBeat &beat, READY ready, EDGE edge, EDGES edges,
                                       const sc_event &change, sc_time &sampled) {
    static const bool poll = a2cEnvOn("A2C_BFM_POLL");
    sc_time drove = sc_time_stamp();
    // Sample points up to here are behind the thread: the polling loop read
    // ready there before a change in a later delta of that timestep.
    sc_time sampledTo = drove;
    while (true) {
        bool redrove = false;
        if (measured()) {
            const sc_time first = std::max(drove + sc_get_time_resolution(), offerPoint());
            const sc_time last = lastSamplePoint();
            if ((first > sampledTo && first <= last && waitInClock(beat, first, redrove) && ready()) ||
                (!redrove && sc_time_stamp() < last && waitInClock(beat, last, redrove) && ready())) {
                sampled = sc_time_stamp();
                return true;
            }
        }
        // Where waitTaken() would wait for the next rising edge with ready
        // low out of reset, wait for ready or reset to change instead.
        if (!redrove && !poll && !ready() && beat.rst_n().read()) {
            const uint64_t r0 = rises();
            {
                bfmClockIdle _idle(shared_);
                sc_core::wait(beat.resetOrChange(change));
            }
            const bool atEdge = beat.clk().posedge();
            uint64_t n = rises() - r0;
            // The edge of this delta is handled below, as waitTaken() would.
            if (atEdge && n > 0 && rise() == sc_time_stamp()) {
                --n;
            }
            if (n > 0) {
                edges(n);
            }
            if (beat.rst_n().read()) {
                if (atEdge) {
                    rose();
                    edge();
                    if (ready()) {
                        return false;
                    }
                    drove = sc_time_stamp();
                    sampledTo = drove;
                    continue;
                }
                if (n > 0) {
                    // waitTaken() saw ready low at the last edge and is in
                    // that edge's clock, looking for its sample points.
                    drove = rise();
                    sampledTo = sc_time_stamp();
                    continue;
                }
            }
            // Ready changed in the clock the wait started, or reset fell:
            // waitTaken()'s next step, which handles the reset at once.
        }
        if (!redrove && !beat.waitEdge()) {
            rose();
            edge();
            if (ready()) {
                return false;
            }
        }
        drove = sc_time_stamp();
        sampledTo = drove;
    }
}

template <typename READY>
bool bfmSameClockAnswer::waitTakenEdge(bfmDrivenBeat &beat, READY ready, const sc_time &sampled,
                                       bfmReadyLowered &lowered) {
    const sc_time last = lastSamplePoint();
    bool lowAtLast = false;
    bool edgeSeen = false;
    if (isHigh(beat.clk()) && sampled < last && sc_time_stamp() <= last) {
        if (beat.waitUntilOrEdge(last)) {
            return false;
        }
        edgeSeen = beat.clk().posedge();
        lowAtLast = !edgeSeen && !ready();
    }
    if (!edgeSeen && beat.waitEdge()) {
        return false;
    }
    rose();
    if (ready()) {
        return true;
    }
    if (beat.rst_n().read()) {
        if (lowAtLast) {
            lowered.failLate(this, sampled, last);
        } else {
            lowered.fail(this, sampled);
        }
    }
    return false;
}

template <typename READY>
bool bfmSameClockAnswer::waitTakenEdge(bfmDrivenBeat &beat, READY ready, const sc_time &sampled,
                                       bfmReadyLowered &lowered, const sc_event &change) {
    static const bool poll = a2cEnvOn("A2C_BFM_POLL");
    const sc_time last = lastSamplePoint();
    if (!poll && isHigh(beat.clk()) && sampled < last && sc_time_stamp() <= last) {
        if (beat.waitEdgeOrChange(change)) {
            return false;
        }
        if (beat.clk().posedge()) {
            rose();
            if (ready()) {
                return true;
            }
            if (beat.rst_n().read()) {
                lowered.fail(this, sampled);
            }
            return false;
        }
        // Ready pin or reset changed before posedge.
        if (sc_time_stamp() >= last) {
            // Ready was still high at the last sample point (delta 0 of last) and
            // changed only at or after it; wait for the closing edge without late-ready wording.
            if (beat.waitEdge()) {
                return false;
            }
            rose();
            if (ready()) {
                return true;
            }
            if (beat.rst_n().read()) {
                lowered.fail(this, sampled);
            }
            return false;
        }
        // Changed at or before last sample point; fall back to exact timed check.
    }
    return waitTakenEdge(beat, ready, sampled, lowered);
}

// Zero-allocation helpers for sc_bv<W> (W <= 64) BFM signals and snapshots.
template <typename T> struct bfmFastBv : std::false_type {};
template <int W> struct bfmFastBv<sc_dt::sc_bv<W>> : std::bool_constant<(W <= 64)> {};

template <typename ST>
concept bfmHasIntegralPacked = packsThroughPackedSt<ST> &&
    std::is_integral_v<typename ST::_packedSt> && sizeof(typename ST::_packedSt) <= sizeof(uint64_t);

template <typename ST, typename VL_T>
inline void bfmPackToSig(sc_signal<VL_T> &sig, VL_T &buf, const ST &val) {
    if constexpr (bfmFastBv<VL_T>::value && bfmHasIntegralPacked<ST>) {
        typename ST::_packedSt p{};
        val.pack(p);
        if constexpr (ST::_bitWidth < 64) {
            Q_ASSERT_CTX((static_cast<uint64_t>(p) & (~0ULL << ST::_bitWidth)) == 0,
                         "bfmPackToSig", "a field holds more bits than its type");
        }
        buf = p;
        sig.write(buf);
    } else {
        sig.write(VL_T(val.sc_pack()));
    }
}

template <typename ST, typename VL_T>
inline void bfmUnpackFromSig(const sc_signal<VL_T> &sig, ST &val) {
    if constexpr (bfmFastBv<VL_T>::value && bfmHasIntegralPacked<ST>) {
        typename ST::_packedSt p = static_cast<typename ST::_packedSt>(sig.read().to_uint64());
        val.unpack(p);
    } else {
        val.sc_unpack(sig.read());
    }
}

// True when two beats carry the same bits. A payload with sc_pack() is
// compared as the pins carry it, so it needs no operator==; a beat type
// without one uses its operator==, or an overload of this function that
// argument-dependent lookup finds next to the protocol's BFM.
template <typename ST>
inline bool bfmSameBeat(const ST &a, const ST &b) {
    if constexpr (requires { a.sc_pack(); }) {
        return a.sc_pack() == b.sc_pack();
    } else {
        return a == b;
    }
}

template <typename VL_T>
struct bfmPinSnap {
    static constexpr bool kFast = bfmFastBv<VL_T>::value;
    using type = std::conditional_t<kFast, uint64_t, VL_T>;
    static type read(const sc_signal<VL_T> &sig) {
        if constexpr (kFast) {
            return sig.read().to_uint64();
        } else {
            return sig.read();
        }
    }
    static type zero() {
        if constexpr (kFast) {
            return 0ULL;
        } else {
            return VL_T(0);
        }
    }
};

// Lets an ack-style, APB or LMMI dst BFM complete the model's call at the
// sample point while its own thread keeps the request pins up to the edge
// that takes them. The completion can wait out the channel's timed delay
// past that edge, so it runs in a thread of its own.
struct bfmCompleter {
    std::function<void()> complete_;
    sc_event start_;
    sc_event done_;
    bool busy_ = false;
    bfmCompleter(std::function<void()> complete) : complete_(std::move(complete)) {
        sc_core::sc_spawn([this]() { this->thread(); });
    }
    void start(bool inlineOk = false) {
        if (inlineOk) {
            complete_();
            return;
        }
        busy_ = true;
        start_.notify();
    }
    void waitDone() {
        while (busy_) {
            wait(done_);
        }
    }
private:
    void thread() {
        while (true) {
            wait(start_);
            complete_();
            busy_ = false;
            done_.notify();
        }
    }
};

inline void bfmClocks::bindShared() {
    static const bool poll = a2cEnvOn("A2C_BFM_POLL");
    for (entry &e : all()) {
        if (e.clk == nullptr) {
            continue;
        }
        const auto *sig = dynamic_cast<const sc_core::sc_interface *>(e.clk->get_interface());
        bfmDirectFall::rec *r = bfmDirectFall::find(sig);
        if (r == nullptr) {
            continue;
        }
        if (e.observed) {
            r->sleepBlocked = true;
        } else if (!e.sleepAware) {
            r->sleepBlocked = true;
        }
        if (!poll && r->sharedTiming && !r->gatable && e.answer != nullptr && e.answer->shared_ == nullptr) {
            e.answer->shared_ = r;
            r->hasAnswer = true;
        }
    }
}

inline std::string bfmClocks::portOf(const bfmSameClockAnswer *answer) {
    for (const entry &e : all()) {
        if (e.answer == answer) {
            return describe(e);
        }
    }
    return "unregistered";
}

inline std::vector<std::string> bfmClocks::droveSince(const sc_time &from) {
    std::vector<std::string> ports;
    for (const entry &e : all()) {
        if (e.answer != nullptr && e.answer->droveSince(from)) {
            ports.push_back(describe(e));
        }
    }
    return ports;
}

// The channel behind a BFM's port. Behind a port thunker the port reaches the
// thunker's adapter, which this switches to relay mode; the BFM gets the
// thunker's channel of the BFM's payload type.
inline sc_interface *bfmChannel(sc_interface *intf) {
    auto *thunk = dynamic_cast<thunkRelayAdapter *>(intf);
    return thunk != nullptr ? thunk->relayChannel() : intf;
}

// Only a channel built with BACKPRESSURE_NONE promises that the consumer never
// lowers rdy.
inline bool bfmNoBackpressure(sc_interface *intf, const std::string &bfm) {
    auto *chnl = dynamic_cast<interfaceBase *>(bfmChannel(intf));
    Q_ASSERT_CTX(chnl != nullptr, bfm, "BFM is bound to an interface that is not an interfaceBase channel");
    return chnl->noBackpressure();
}

#endif /* BFMCONTRACTCHECK_H */
