// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#include "a2cTimeout.h"
#include "blockBase.h"
#include "logging.h"
#include "q_assert.h"
#include <format>
#include <set>
#include <vector>

namespace {

// Each block's locks, for the end-of-run check.
std::vector<a2cTimeoutLocks> &allLocks()
{
    static std::vector<a2cTimeoutLocks> all;
    return all;
}

// A paired lock that still holds a decision at the end of the run: one side
// made a check the other did not.
std::string drainReport()
{
    std::string out;
    std::string first;
    for (const a2cTimeoutLocks &l : allLocks()) {
        for (auto [lockName, lock] : { std::pair{ a2cTimeoutLocks::ORDER, l.order }, std::pair{ a2cTimeoutLocks::OUTCOME, l.outcome } }) {
            if (lock->isPaired() && !lock->isQueueEmpty()) {
                std::string what = std::format("{} {}", l.altName, lockName);
                out += std::format("a2cTimeout decision left unreplayed: {}\n", what);
                if (first.empty()) {
                    first = what;
                }
            }
        }
    }
    // A run that has already failed keeps its first failure as the verdict.
    if (!first.empty() && errorCode::getExitCode() <= 0) {
        Q_ASSERT_CTX(false, "a2cTimeout", std::format("a paired lock holds a decision at the end of the run, first: {}", first));
    }
    return out;
}

// Asserts that the block named altName builds the set itself, once per copy,
// and passes altName on. The set is keyed by altName: only the Tandem copies
// of one block share it, at most two. Any other object passing the block's
// altName, a child module say, would pair with the block's set as if it were
// a Tandem copy.
const std::string &oneLocksPerBlock(sc_core::sc_object &owner, const std::string &altName)
{
    blockBase *block = dynamic_cast<blockBase *>(&owner);
    Q_ASSERT_CTX(block != nullptr && block->getAltName() == altName, owner.name(),
                 std::format("a2cTimeoutLocks for {} built by another object; the block itself builds it", altName));
    static std::map<std::string, std::set<std::string>> owners;
    std::set<std::string> &copies = owners[altName];
    Q_ASSERT_CTX(copies.insert(owner.name()).second && copies.size() <= 2, owner.name(),
                 "a second a2cTimeoutLocks in one block; build one and pass it to each timeout of the block");
    return altName;
}

} // namespace

a2cTimeoutLocks::a2cTimeoutLocks(sc_core::sc_object &owner, const std::string &altName_)
    : altName(oneLocksPerBlock(owner, altName_))
    , order(synchLockFactory<>::getInstance().newLock(altName_, ORDER))
    , outcome(synchLockFactory<>::getInstance().newLock(altName_, OUTCOME))
    , sites(std::make_shared<std::map<int, const a2cTimeout *>>())
{
    if (allLocks().empty()) {
        logging::GetInstance().registerReport("a2cTimeoutLocks", drainReport);
    }
    allLocks().push_back(*this);
}

void a2cTimeoutLocks::registerRtl(const std::string &altName)
{
    synchLockFactory<>::getInstance().registerLock(altName, ORDER);
    synchLockFactory<>::getInstance().registerLock(altName, OUTCOME);
}

a2cTimeout::a2cTimeout(const char *name, const a2cTimeoutLocks &locks)
    : sc_core::sc_object(name)
    , m_locks(locks)
    , m_replaying(locks.order->isPaired() && !locks.order->isProducer())
{
    // The registry and the status and report callbacks keep a pointer to the
    // object, so it must outlive the run: a module member built at elaboration.
    Q_ASSERT_CTX(!sc_core::sc_is_running(), this->name(), "a2cTimeout built while the simulation runs");
    logging::GetInstance().registerStatus(this->name(), [this] {
        static const char *stateName[] = { "idle", "running", "timed out" };
        logging::GetInstance().logDirect(std::format("a2cTimeout {}: {} at site {};{}", this->name(), stateName[m_state], m_site, counts()),
                                         LOG_IMPORTANT);
    });
    if (m_replaying) {
        return;
    }
    std::map<std::string, a2cTimeout *> &reg = registryMutable();
    // The first object registers the end-of-run coverage report for all.
    if (reg.empty()) {
        logging::GetInstance().registerReport("a2cTimeout", [] {
            std::string out = "a2cTimeout waits per site (timeouts):\n";
            for (auto &[objName, obj] : registry()) {
                out += std::format("  {}:{}\n", objName, obj->counts());
            }
            return out;
        });
    }
    std::string key = m_locks.altName + "." + basename();
    Q_ASSERT_CTX(reg.find(key) == reg.end(), this->name(),
                 std::format("registry name {} is already taken by {}; give the timeouts of a block distinct names", key, reg.at(key)->name()));
    reg[key] = this;
}

void a2cTimeout::start(int magicNumber)
{
    const a2cTimeout *owner = m_locks.sites->try_emplace(magicNumber, this).first->second;
    Q_ASSERT_CTX(owner == this, name(),
                 std::format("site {} is already the site of {}; a site belongs to one timeout of the block", magicNumber, owner->name()));
    siteCount &sc = m_sites[magicNumber];
    sc.waits++;
    m_waits++;
    m_site = magicNumber;
    m_state = RUNNING;
    m_event.cancel();
    m_startEvent.notify(SC_ZERO_TIME);
    a2cTimeoutDecider &d = decider();
    if (!m_replaying && d && d(*this, magicNumber, sc.waits)) {
        timeOut();
    }
}

void a2cTimeout::stop()
{
    m_state = IDLE;
    m_event.cancel();
}

bool a2cTimeout::isTimeOut()
{
    return check(m_state == TIMED_OUT);
}

bool a2cTimeout::waitFor(sc_core::sc_event &ev, const std::function<bool()> &ready)
{
    Q_ASSERT_CTX(m_state != IDLE, name(), "waitFor() with no wait started");
    if (!m_replaying) {
        while (m_state == RUNNING && !ready()) {
            sc_core::wait(ev | m_event);
        }
    }
    return check(m_state == TIMED_OUT && !ready());
}

// One ordered decision: the order lock is held across the outcome, so a
// replaying copy pairs each outcome with the check that made it.
bool a2cTimeout::check(bool timedOut)
{
    m_locks.order->lock(static_cast<uint64_t>(m_site));
    bool t = m_locks.outcome->arb(timedOut ? 1 : 0) != 0;
    m_locks.order->unlock();
    m_checkDelta = sc_core::sc_delta_count();
    if (m_replaying && t && m_state == RUNNING) {
        m_sites[m_site].timeouts++;
        m_state = TIMED_OUT;
    }
    return t;
}

void a2cTimeout::setDecider(a2cTimeoutDecider d)
{
    decider() = std::move(d);
}

bool a2cTimeout::timeOutNow()
{
    if (m_state != RUNNING) {
        return false;
    }
    timeOut();
    return true;
}

void a2cTimeout::timeOut()
{
    siteCount &sc = m_sites[m_site];
    sc.timeouts++;
    m_state = TIMED_OUT;
    m_event.notify(SC_ZERO_TIME);
    logging::GetInstance().logDirect(std::format("{} a2cTimeout {} site {} wait {}: timed out",
                                                 sc_core::sc_time_stamp().to_string(), name(), m_site, sc.waits),
                                     LOG_IMPORTANT);
}

uint64_t a2cTimeout::waits(int site) const
{
    auto it = m_sites.find(site);
    return it == m_sites.end() ? 0 : it->second.waits;
}

const std::map<std::string, a2cTimeout *> &a2cTimeout::registry()
{
    return registryMutable();
}

a2cTimeoutDecider &a2cTimeout::decider()
{
    static a2cTimeoutDecider d;
    return d;
}

std::map<std::string, a2cTimeout *> &a2cTimeout::registryMutable()
{
    static std::map<std::string, a2cTimeout *> reg;
    return reg;
}

std::string a2cTimeout::counts() const
{
    if (m_sites.empty()) {
        return " never started";
    }
    std::string out;
    for (auto &[site, sc] : m_sites) {
        out += std::format(" site {} {} ({})", site, sc.waits, sc.timeouts);
    }
    return out;
}
