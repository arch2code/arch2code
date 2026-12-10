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
// A pattern is a glob (*, ?) matched against an object's name in
// a2cTimeout::registry(), or against a suffix of it that starts after a '.'. A pattern that matches no
// object fails the run at once. A pattern that matches several objects places
// an independent injection on each.
//
// Selectors count waits (a2cTimeout::start()) at the site. From now means
// that a wait running at the site when the injection is placed is the first;
// if that wait is the one selected, it times out at once. A later wait is
// decided when it starts.
//
// One wait takes at most one injection, the oldest placed that it matches. An
// nth() or atWait() injection that a wait cannot take because an older one
// took it moves to the next wait.
//
// An injection left untaken at the end of the run fails it unless clear()
// withdrew it: nth() and atWait() not taken, times(n) taken fewer than n
// times, sticky() or every() taken by no wait.
namespace a2cTimeoutInject {

// Site wildcard. An injection at ANY_SITE is judged against waits at any site
// of the object, and n-th wait counts waits at any site. An expectNone() at
// ANY_SITE guards every site of the object.
constexpr int ANY_SITE = INT_MIN;

struct when
{
    enum kind_t { NTH, AT_WAIT, TIMES, STICKY, EVERY };
    kind_t kind;
    uint64_t n;
};
// The n-th wait at the site from now. The default, nth(1), is the running
// wait, or the next wait if none runs.
when nth(uint64_t n);
// Wait k at the site since the start of simulation. Fails at once if wait k
// has already started and is not the running wait.
when atWait(uint64_t k);
// The next n waits.
when times(uint64_t n);
// Every wait until clear().
when sticky();
// Every n-th wait from now until clear().
when every(uint64_t n);

void inject(const std::string &pattern, int site = 0, when w = nth(1));
// Each wait started at any site times out with probability p. Each matched
// object draws from its own stream, seeded from the seed and the object's
// registry name, so the answers depend only on those and on the order of its
// waits, in Tandem or not. A wait already running is not decided.
void injectRandom(const std::string &pattern, double p, uint64_t seed);
// No wait at the site may time out. An injection placed there, or a timeout
// there from an ANY_SITE or random injection, fails the run.
void expectNone(const std::string &pattern, int site = 0);
// True while an injection placed at the site is still active: not yet taken,
// or sticky() / every() and not cleared. ANY_SITE finds ANY_SITE injections.
// injectRandom() settings are not counted.
bool pending(const std::string &pattern, int site = 0);
// Withdraws every test control on the matching objects: injections, random
// settings and expectNone() guards. Tests in one run share the objects, so a
// test clears what it placed.
void clear(const std::string &pattern);
// The objects the pattern matches, in name order.
std::vector<a2cTimeout *> match(const std::string &pattern);

} // namespace a2cTimeoutInject

#endif // A2C_TIMEOUT_INJECT_H
