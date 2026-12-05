#ifndef A2C_TIMEOUT_INJECT_H
#define A2C_TIMEOUT_INJECT_H
// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#include "a2cTimeout.h"
#include <climits>
#include <cstdint>
#include <string>
#include <vector>

// Testbench helpers that decide a2cTimeout answers. The first call installs
// their decider with a2cTimeout::setDecider().
//
// A pattern is a glob (*, ?) matched against an object's hierarchical name, or
// against a suffix of it that starts after a '.'. A pattern that matches no
// object fails the run at once. A pattern that matches several objects places
// an independent injection on each.
//
// An injection still pending at the end of the run fails it unless clear()
// withdrew it. A sticky() or every() injection fails it only if no call took it.
namespace a2cTimeoutInject {

// Site wildcard: the injection is judged against calls at any site of the
// object, and n-th call counts calls at any site.
constexpr int ANY_SITE = INT_MIN;

struct when
{
    enum kind_t { NTH, AT_CALL, TIMES, STICKY, EVERY };
    kind_t kind;
    uint64_t n;
};
// The n-th call at the site from now. The default is nth(1), the next call.
when nth(uint64_t n);
// Call k at the site since the start of simulation.
when atCall(uint64_t k);
// The next n calls.
when times(uint64_t n);
// Every call until clear().
when sticky();
// Every n-th call from now until clear().
when every(uint64_t n);

void inject(const std::string &pattern, int site = 0, when w = nth(1));
// Each call at any site times out with probability p. The answers depend only
// on the seed and the order of the calls.
void injectRandom(const std::string &pattern, double p, uint64_t seed);
// No call at the site may time out. An injection there fails the run.
void expectNone(const std::string &pattern, int site = 0);
// True while an injection placed at the site is still active: not yet taken,
// or sticky() / every() and not cleared. ANY_SITE finds ANY_SITE injections.
// injectRandom() settings are not counted.
bool pending(const std::string &pattern, int site = 0);
// Withdraws every injection, random setting and expectNone() on the objects.
void clear(const std::string &pattern);
// The objects the pattern matches, in name order.
std::vector<a2cTimeout *> match(const std::string &pattern);

} // namespace a2cTimeoutInject

#endif // A2C_TIMEOUT_INJECT_H
