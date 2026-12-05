#ifndef A2C_TIMEOUT_H
#define A2C_TIMEOUT_H
// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#include "systemc.h"
#include <cstdint>
#include <functional>
#include <map>
#include <string>

class a2cTimeout;

// Answers one isTimeOut() call. callAtSite counts calls at the site since the
// start of simulation, starting at 1.
using a2cTimeoutDecider = std::function<bool(const a2cTimeout &obj, int site, uint64_t callAtSite)>;

// A model asks "has this wait timed out?" where it would otherwise wait. The
// object holds no time: the testbench decides the answer through the decider.
class a2cTimeout : public sc_core::sc_object
{
public:
    explicit a2cTimeout(const char *name);

    // Design-facing interface. The site (magic number) names the calling
    // point when one object is asked from several places.
    bool isTimeOut(int magicNumber = 0);
    sc_core::sc_event &event();

    // Testbench-facing interface. With no decider set, every answer is no.
    static void setDecider(a2cTimeoutDecider d);
    uint64_t calls(int site) const;
    uint64_t callsAnySite() const { return m_calls; }
    // Every object by its hierarchical name.
    static const std::map<std::string, a2cTimeout *> &registry();

private:
    struct siteCount
    {
        uint64_t calls = 0;
        uint64_t timeouts = 0;
    };
    std::map<int, siteCount> m_sites;
    uint64_t m_calls = 0;
    sc_core::sc_event m_event;

    static a2cTimeoutDecider &decider();
    static std::map<std::string, a2cTimeout *> &registryMutable();
    std::string counts() const;
};

#endif // A2C_TIMEOUT_H
