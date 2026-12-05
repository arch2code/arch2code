// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#include "a2cTimeout.h"
#include "logging.h"
#include <format>

a2cTimeout::a2cTimeout(const char *name)
    : sc_core::sc_object(name)
{
    std::map<std::string, a2cTimeout *> &reg = registryMutable();
    // The first object registers the end-of-run coverage report for all.
    if (reg.empty()) {
        logging::GetInstance().registerReport("a2cTimeout", [] {
            std::string out = "a2cTimeout calls per site (timeouts):\n";
            for (auto &[objName, obj] : registry()) {
                out += std::format("  {}:{}\n", objName, obj->counts());
            }
            return out;
        });
    }
    reg[this->name()] = this;
    logging::GetInstance().registerStatus(this->name(), [this] {
        logging::GetInstance().logDirect(std::format("a2cTimeout {}:{}", this->name(), counts()), LOG_IMPORTANT);
    });
}

bool a2cTimeout::isTimeOut(int magicNumber)
{
    siteCount &sc = m_sites[magicNumber];
    sc.calls++;
    m_calls++;
    a2cTimeoutDecider &d = decider();
    bool timedOut = d ? d(*this, magicNumber, sc.calls) : false;
    if (timedOut) {
        sc.timeouts++;
        logging::GetInstance().logDirect(std::format("{} a2cTimeout {} site {} call {}: timed out",
                                                     sc_core::sc_time_stamp().to_string(), name(), magicNumber, sc.calls),
                                         LOG_IMPORTANT);
    }
    return timedOut;
}

sc_core::sc_event &a2cTimeout::event()
{
    return m_event;
}

void a2cTimeout::setDecider(a2cTimeoutDecider d)
{
    decider() = std::move(d);
}

uint64_t a2cTimeout::calls(int site) const
{
    auto it = m_sites.find(site);
    return it == m_sites.end() ? 0 : it->second.calls;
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
        return " never called";
    }
    std::string out;
    for (auto &[site, sc] : m_sites) {
        out += std::format(" site {} {} ({})", site, sc.calls, sc.timeouts);
    }
    return out;
}
