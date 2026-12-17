#ifndef A2C_TIMEOUT_H
#define A2C_TIMEOUT_H
// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#include "systemc.h"
#include "synchLock.h"
#include <cstdint>
#include <functional>
#include <map>
#include <memory>
#include <string>

class a2cTimeout;

// Decides at start() whether a wait times out. waitAtSite numbers the waits at
// the site since the start of simulation, from 1.
using a2cTimeoutDecider = std::function<bool(const a2cTimeout &obj, int site, uint64_t waitAtSite)>;

// The two locks every a2cTimeout of one block shares, and the block's site
// table. The generated model class of a block with timeouts: builds one, once,
// with the block and its getAltName(), and passes it to each of its timeouts. A second one in the same block, or one
// that another object, a child module say, builds with the block's altName,
// would pair with the first as if the two were Tandem copies, so either fails
// the run.
//   toOrder   lock(site) / unlock(): which check goes next.
//   toOutcome arb(outcome): what that check decided, 0 response, 1 timeout.
// Outside Tandem the first is a mutex and the second returns its argument.
// At the end of the run every paired lock must hold no decision: one left
// over is a check one side made and the other did not, and fails the run.
struct a2cTimeoutLocks
{
    // The lock names, which the RTL publishes on.
    static constexpr const char *ORDER = "toOrder";
    static constexpr const char *OUTCOME = "toOutcome";
    // owner is the block itself; altName_ its getAltName().
    a2cTimeoutLocks(sc_core::sc_object &owner, const std::string &altName_);
    // Registers both locks for the block's RTL, before the model builds them,
    // so in RTL/model Tandem the RTL decides and the model replays. The
    // generated Verilator wrapper of a block with timeouts: calls it.
    static void registerRtl(const std::string &altName);
    // The block's hierarchical name without the Tandem level.
    std::string altName;
    std::shared_ptr<synchLock<>> order;
    std::shared_ptr<synchLock<>> outcome;
    // Each site, and the timeout that started it: a site belongs to one
    // timeout of the block. Shared by the copies each timeout holds.
    std::shared_ptr<std::map<int, const a2cTimeout *>> sites;
};

// A wait in an untimed model that may time out. The model starts the wait
// where the hardware starts its timer and stops it where the hardware stops
// it. The object holds no time: the testbench decides which waits time out.
//
// When to use one: a hardware timeout suits a medium-length wait, too short
// for firmware to supervise and still needed, such as the wait for a device's
// response. A long timeout belongs in firmware. A very short one usually
// points to a design problem: fix the handshake instead. Use them sparingly.
//
// Rules for model writers:
// - Each isTimeOut() call, and each waitFor() call, is one check: a decision
//   the RTL makes and publishes, whichever way it goes. In Tandem the
//   replaying copy takes the checks in the order the producer took them and
//   gets the producer's outcome for each.
// - Use waitFor(), the process form: the RTL decides when its counter
//   expires or the response arrives. The decision-point form, isTimeOut() at
//   a later message without waitFor(), is rare: use it only where the RTL
//   counts real time between start() and the check, so the check can go
//   either way. A check straight after start() decides nothing in the RTL.
// - No polling: call it once per decision, never in a loop to see whether a
//   timeout has arrived.
// - Make no check the RTL does not make.
// - Declare the block's timeouts in its timeouts: YAML. The generated model
//   class holds the one a2cTimeoutLocks and the timeouts. Each site belongs to
//   one timeout of the block, and no two timeouts of a block share a name
//   without the Tandem level. Each rule is asserted.
// - The order of checks is design behavior. Checks of one block, from any of
//   its threads, are ordered on the block's toOrder lock, keyed by the site of
//   the wait, so a replaying copy pairs each outcome with its own check
//   whatever order its threads reach them in.
// - The RTL publishes each decision from one always_ff, in this order:
//     synch_lock_arb($sformatf("%m"), "toOrder", longint'(SITE));
//     synch_lock_arb($sformatf("%m"), "toOutcome", longint'(timedOut));
//   Decisions in one cycle publish in the order they are written; write that
//   order down beside the site keys. The order matters when one model thread
//   makes both checks, or when the threads that make them share state (a
//   count both update, say): the model then sees them in the published
//   order, so it must be the order the RTL applies them in. For checks in
//   independent threads any fixed order replays. The generated Verilator
//   wrapper registers both locks through registerRtl(), so in RTL/model
//   Tandem the RTL decides and the model replays.
//
// In Tandem the copy that built the locks second replays: it does not ask the
// decider, its own event() is never notified, and the testbench calls
// (registry(), the a2cTimeoutInject patterns, the end-of-run report) see only
// the producer.
class a2cTimeout : public sc_core::sc_object
{
public:
    enum state_t { IDLE, RUNNING, TIMED_OUT };

    a2cTimeout(const char *name, const a2cTimeoutLocks &locks);

    // Design-facing interface.
    // Begins a wait at the site (magic number). A start() in any state begins
    // a new wait, so a restart needs no stop().
    void start(int magicNumber = 0);
    // Ends the wait. Not needed after a timeout; no effect when idle.
    void stop();
    // The check, decision-point form: true when the current wait has timed
    // out. One call is one ordered decision (see the rules above); a test
    // reads the state with state(). On a replaying copy it blocks until the
    // producer has made the decision.
    bool isTimeOut();
    // The check, process form: waits for the response or the timeout of the
    // running wait, then decides. ev is notified when the response may have
    // arrived and ready() says whether it is there. A response that is ready
    // wins over a timeout: the outcome is then false, though the wait timed
    // out. Returns true on a timeout. A replaying copy goes straight to the
    // check and takes the producer's outcome; after false the caller's
    // blocking read waits for its own response, after true a later response
    // is stale.
    bool waitFor(sc_core::sc_event &ev, const std::function<bool()> &ready);
    // Notified once per timeout, in the next delta after the wait times out.
    // A start() or stop() before then withdraws the notification. A timeout
    // decided at start() is notified in the next delta too, so a process that
    // waits on event() right after start() wakes; one that blocks on anything
    // else between start() and that wait must read state() first. Never
    // notified on a replaying copy, so a model waits with waitFor().
    sc_core::sc_event &event() { return m_event; }

    // Testbench only. A model never calls these.
    // With no decider set, no wait times out at start().
    static void setDecider(a2cTimeoutDecider d);
    // Times out the running wait now; false when no wait runs.
    bool timeOutNow();
    state_t state() const { return m_state; }
    // The site of the current or last wait.
    int site() const { return m_site; }
    uint64_t waits(int site) const;
    uint64_t waitsAnySite() const { return m_waits; }
    // True on the Tandem copy that replays the producer's checks.
    bool replaying() const { return m_replaying; }
    // Notified on every start(), so a test can wait until a wait runs.
    sc_core::sc_event &startEvent() { return m_startEvent; }
    // sc_delta_count() at the latest check, 0 before the first, so a test can
    // see that two checks fell in one delta cycle.
    uint64_t checkDelta() const { return m_checkDelta; }
    // Every object but replaying copies, by its hierarchical name without the
    // Tandem level. Objects are built during elaboration only and live for the
    // whole run.
    static const std::map<std::string, a2cTimeout *> &registry();

private:
    struct siteCount
    {
        uint64_t waits = 0;
        uint64_t timeouts = 0;
    };
    a2cTimeoutLocks m_locks;
    bool m_replaying;
    std::map<int, siteCount> m_sites;
    uint64_t m_waits = 0;
    state_t m_state = IDLE;
    int m_site = 0;
    uint64_t m_checkDelta = 0;
    sc_core::sc_event m_event;
    sc_core::sc_event m_startEvent;

    static a2cTimeoutDecider &decider();
    static std::map<std::string, a2cTimeout *> &registryMutable();
    bool check(bool timedOut);
    void timeOut();
    std::string counts() const;
};

#endif // A2C_TIMEOUT_H
