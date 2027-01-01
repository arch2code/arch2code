#ifndef INTERFACEBASE_H
#define INTERFACEBASE_H
// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#include "logging.h"
#include "tracker.h"
#include "synchLock.h"
#include <string>
#include "timedDelay.h"
#include "stringPingPong.h"
#include <cstdlib>

// Fast 1T behavioral channel notifications (immediate notify + zero-wait
// direct rendezvous when no BFMs are attached). Enabled by default; set
// A2C_FAST_1T=0 to restore strict delta-cycle channel stepping.
inline bool a2c_fast_1t_enabled() noexcept
{
    static const bool val = []() noexcept {
        const char* env = std::getenv("A2C_FAST_1T");
        return !(env && env[0] == '0');
    }();
    return val;
}

enum INTERFACE_AUTO_MODE { INTERFACE_AUTO_OFF, INTERFACE_AUTO_ALLOC, INTERFACE_AUTO_DEALLOC };
// Whether the consumer of a channel whose protocol lets a design turn the
// handshake off may stall the producer. BACKPRESSURE_NONE makes setTimed a no-op.
enum channelBackpressure { BACKPRESSURE_ALLOWED, BACKPRESSURE_NONE };
// Every channel states at construction whether setTimed applies to it. A BFM
// sets TIMED_DELAY_HDL_COMPLETES at elaboration on a side whose calls it makes
// only after the RTL has completed the transfer, where a delay would show the
// model the transfer later than the RTL made it.
enum timedDelayRule { TIMED_DELAY_APPLIES, TIMED_DELAY_FIXED_TIMING, TIMED_DELAY_NO_BACKPRESSURE, TIMED_DELAY_HDL_COMPLETES };

struct interfaceBase
{
public:
    logBlock log_;
    bool autoAlloc=false; // if true, add tag to tracker automatically
    bool autoDeAlloc=false; // if true, remove tag from tracker automatically
    std::shared_ptr<trackerBase> tracker_;  // can hold any tracker
    std::shared_ptr<synchLock<uint64_t>> synchLock_;
    const std::string module_;
    const std::string blockName_;
    bool locking_ = false;
    bool teeBusy_ = false;
    bool isDebugLog = false;
    std::shared_ptr<timedDelayBase> m_delay;
    std::shared_ptr<stringPingPong> m_logQueue = nullptr;

public:
    interfaceBase(const char * module, std::string block, INTERFACE_AUTO_MODE autoMode, timedDelayRule rule ) :
        log_(std::string(module), block),
        module_(module),
        blockName_(block),
        m_delay(std::make_shared<timedDelay> (module)),
        m_timedDelayRule(rule),
        m_noBackpressure(rule == TIMED_DELAY_NO_BACKPRESSURE)
    {
        switch (autoMode)
        {
        case INTERFACE_AUTO_OFF:
            autoAlloc = false;
            autoDeAlloc = false;
            break;
        case INTERFACE_AUTO_ALLOC:
            autoAlloc = true;
            autoDeAlloc = false;
            break;
        case INTERFACE_AUTO_DEALLOC:
            autoAlloc = false;
            autoDeAlloc = true;
            break;
        default:
            autoAlloc = false;
            autoDeAlloc = false;
            break;
        }
    };
    void setTracker(const char * type)
    {
        trackerCollection &trackers = trackerCollection::GetInstance();
        tracker_=trackers.getTracker(type);
    }
    virtual void setTracker( std::shared_ptr<trackerBase> pTracker)
    {
        tracker_ = pTracker;
    }
    void setLogging(verbosity_e verbosity) // allow interface level override of logging
    {
        log_.setVerbosity(verbosity);
        isDebugLog = log_.isMatch(LOG_DEBUG);
    }
    void setLogQueue(std::shared_ptr<stringPingPong> logQueue)
    {
        Q_ASSERT_CTX(tracker_ == nullptr, __func__, "Cannot set log queue when tracker is in use");
        m_logQueue = logQueue;
    }
    void interfaceLog(std::string const &s, uint64_t const tag)
    {
        if (tracker_ != nullptr)
        {
            if (!tracker_->is_valid(tag))
            {
                log_.logPrint(std::format("Invalid tracker tag:0x{:x} interface data:{}", tag, s), LOG_IMPORTANT);
                Q_ASSERT_CTX(false, std::format("{}.{}", blockName_, module_), "Invalid tracker interface data");
            }
            if (autoAlloc) {
                tracker_->autoAlloc(tag, s);
            }
            log_.logPrint(tracker_->prt( tag, s, log_.getLogPrefix() ), LOG_NORMAL);
            if (autoDeAlloc) {
                tracker_->autoDealloc(tag);
            }
        } else {
            if (m_logQueue != nullptr) {
                if (!m_logQueue->isEmpty()) {
                    log_.logPrint(m_logQueue->pop() + s, LOG_NORMAL);
                } else {
                    log_.logPrint(s, LOG_NORMAL);
                }
            } else {
                log_.logPrint(s, LOG_NORMAL);
            }
        }
    }
    inline bool isLocking(void)
    {
        return locking_;
    }
    // set multidriver when you have multiple threads using the same interface that require locking
    void setMultiDriver(std::string name, std::function<std::string(const uint64_t &value)> prt = nullptr)
    {
        cout << "setMultiDriver " << name << endl;
        synchLock_ = synchLockFactory<>::getInstance().newLock(name, "Mutex");
        if (prt != nullptr) {
            synchLock_->setPrt(prt);
        }
        locking_ = true;
    }
    void teeStatus(void)
    {
        if (teeBusy_)
        {
            log_.logPrint(std::format("Tee for {} has one side, waiting for other", module_  ) );
        }
    }
    // in tandem mode if either autoalloc or autodealloc- do both to neutralize the ref counting
    void setTandem(void)
    {
        if (autoAlloc || autoDeAlloc)
        {
            autoAlloc = true;
            autoDeAlloc = true;
        }
    }
    void setTimed(int nsec, timedDelayMode mode)
    {
        if (m_timedDelayRule != TIMED_DELAY_APPLIES) {
            logTimedIgnored(nsec);
            return;
        }
        m_timedNsec = nsec;
        m_delayActive = (nsec != 0) || m_sharedDelay;
        m_delay->setTimed(nsec, mode);
    }
    // True when the reader may not stall the writer. Set at construction from
    // BACKPRESSURE_NONE or by setNoBackpressure(), and kept when a later rule
    // such as setHdlCompletes() replaces the timed-delay rule.
    bool noBackpressure(void) const { return m_noBackpressure; }
    // True when a nonzero setTimed applies to this channel.
    bool timedDelayActive(void) const { return m_timedDelayRule == TIMED_DELAY_APPLIES && m_timedNsec != 0; }
    // For a channel whose reader may not stall once a BFM writes it, decided
    // at elaboration. A delay set before this is dropped, as one set after is.
    void setNoBackpressure(void) { m_noBackpressure = true; dropTimed(TIMED_DELAY_NO_BACKPRESSURE); }
    // As setNoBackpressure(), for TIMED_DELAY_HDL_COMPLETES.
    void setHdlCompletes(void) { dropTimed(TIMED_DELAY_HDL_COMPLETES); }

    inline void delay(bool waitOnZero=false)
    {
        if (!m_delayActive) {
            if (waitOnZero) {
                sc_core::wait(sc_core::SC_ZERO_TIME);
            }
            return;
        }
        m_delay->delay(waitOnZero);
    }
    inline bool hasActiveDelay() const { return m_delayActive; }
    void setTimedDelayPtr(std::shared_ptr<timedDelayBase> pDelay)
    {
        m_delay = pDelay;
        m_sharedDelay = true;
        m_delayActive = true;
    }

private:
    void dropTimed(timedDelayRule rule)
    {
        m_timedDelayRule = rule;
        logTimedIgnored(m_timedNsec);
        m_timedNsec = 0;
        m_delayActive = m_sharedDelay;
        m_delay->setTimed(0, TIMED_DELAY_FIXED_INIT);
    }
    // Both ends of a channel call setTimed, so only the first drop logs.
    void logTimedIgnored(int nsec)
    {
        if (nsec != 0 && !m_setTimedIgnoreLogged) {
            m_setTimedIgnoreLogged = true;
            const char * reason = m_timedDelayRule == TIMED_DELAY_FIXED_TIMING ? "fixed timing"
                                : m_timedDelayRule == TIMED_DELAY_NO_BACKPRESSURE ? "no backpressure"
                                : "the RTL completes before this call";
            log_.logPrint(std::format("setTimed({}ns) ignored: {}", nsec, reason), LOG_IMPORTANT);
        }
    }

    timedDelayRule m_timedDelayRule;
    bool m_noBackpressure;
    bool m_setTimedIgnoreLogged = false;
    bool m_delayActive = false;
    bool m_sharedDelay = false;
    int m_timedNsec = 0;
};

// A channel whose completion an HDL BFM drives: push_ack, pop_ack, notify_ack
// and req_ack. A port thunker's adapter is no channel and may convert the
// payload type, but it forwards getChannel() to the parent channel, so the
// BFM finds this base there whatever the payload types on the two sides.
class hdlAckerChannel {
public:
    virtual void setHdlAcker() = 0;
protected:
    ~hdlAckerChannel() = default;
};


#endif //(INTERFACEBASE_H)
