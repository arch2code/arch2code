// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#include "a2cTimeout.h"
#include "logging.h"
#include "q_assert.h"
#include <format>

a2cTimeout::a2cTimeout(const char *name)
    : sc_core::sc_object(name)
{
    // The registry and the status and report callbacks keep a pointer to the
    // object, so it must outlive the run: a module member built at elaboration.
    Q_ASSERT_CTX(!sc_core::sc_is_running(), this->name(), "a2cTimeout built while the simulation runs");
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
    reg[this->name()] = this;
    logging::GetInstance().registerStatus(this->name(), [this] {
        static const char *stateName[] = { "idle", "running", "timed out" };
        logging::GetInstance().logDirect(std::format("a2cTimeout {}: {} at site {};{}", this->name(), stateName[m_state], m_site, counts()),
                                         LOG_IMPORTANT);
    });
}

void a2cTimeout::start(int magicNumber)
{
    siteCount &sc = m_sites[magicNumber];
    sc.waits++;
    m_waits++;
    m_site = magicNumber;
    m_state = RUNNING;
    m_event.cancel();
    m_startEvent.notify(SC_ZERO_TIME);
    a2cTimeoutDecider &d = decider();
    if (d && d(*this, magicNumber, sc.waits)) {
        timeOut();
    }
}

void a2cTimeout::stop()
{
    m_state = IDLE;
    m_event.cancel();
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
