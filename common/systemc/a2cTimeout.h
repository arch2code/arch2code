#ifndef A2C_TIMEOUT_H
#define A2C_TIMEOUT_H
// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#include "systemc.h"
#include <cstdint>
#include <functional>
#include <map>
#include <string>

class a2cTimeout;

// Decides at start() whether a wait times out. waitAtSite numbers the waits at
// the site since the start of simulation, from 1.
using a2cTimeoutDecider = std::function<bool(const a2cTimeout &obj, int site, uint64_t waitAtSite)>;

// A wait in an untimed model that may time out. The model starts the wait
// where the hardware starts its timer and stops it where the hardware stops
// it. The object holds no time: the testbench decides which waits time out.
class a2cTimeout : public sc_core::sc_object
{
public:
    enum state_t { IDLE, RUNNING, TIMED_OUT };

    explicit a2cTimeout(const char *name);

    // Design-facing interface.
    // Begins a wait at the site (magic number). A start() in any state begins
    // a new wait, so a restart needs no stop().
    void start(int magicNumber = 0);
    // Ends the wait. Not needed after a timeout; no effect when idle.
    void stop();
    // True while the current wait has timed out. Asking changes nothing.
    bool isTimeOut() const { return m_state == TIMED_OUT; }
    // Notified once per timeout, in the next delta after the wait times out.
    // A start() or stop() before then withdraws the notification. A timeout
    // decided at start() is notified in the next delta too, so a process that
    // waits on event() right after start() wakes; one that blocks on anything
    // else between start() and that wait must check isTimeOut() first.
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
    // Notified on every start(), so a test can wait until a wait runs.
    sc_core::sc_event &startEvent() { return m_startEvent; }
    // Every object by its hierarchical name. Objects are built during
    // elaboration only and live for the whole run.
    static const std::map<std::string, a2cTimeout *> &registry();

private:
    struct siteCount
    {
        uint64_t waits = 0;
        uint64_t timeouts = 0;
    };
    std::map<int, siteCount> m_sites;
    uint64_t m_waits = 0;
    state_t m_state = IDLE;
    int m_site = 0;
    sc_core::sc_event m_event;
    sc_core::sc_event m_startEvent;

    static a2cTimeoutDecider &decider();
    static std::map<std::string, a2cTimeout *> &registryMutable();
    void timeOut();
    std::string counts() const;
};

#endif // A2C_TIMEOUT_H
