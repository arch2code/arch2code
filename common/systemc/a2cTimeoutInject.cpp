// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#include "a2cTimeoutInject.h"
#include "logging.h"
#include "q_assert.h"
#include <algorithm>
#include <format>
#include <random>

namespace a2cTimeoutInject {

namespace {

struct injection
{
    a2cTimeout *obj = nullptr;
    int site = 0;
    when w = {when::NTH, 1};
    // Calls counted at the site (or at any site) when the injection was placed.
    uint64_t base = 0;
    uint64_t taken = 0;
    bool random = false;
    double p = 0;
    std::mt19937_64 rng;
    // A random injection draws the answer for the next call ahead of it, so
    // event() can announce a timeout before the call that takes it.
    bool nextYes = false;
};

struct guard
{
    a2cTimeout *obj;
    int site;
};

struct injectState
{
    std::vector<injection> injections;
    std::vector<guard> guards;
};

bool decide(const a2cTimeout &obj, int site, uint64_t callAtSite);
std::string report(void);
void status(void);

injectState &state(void)
{
    static injectState s;
    static bool installed = [] {
        a2cTimeout::setDecider(decide);
        logging::GetInstance().registerReport("a2cTimeoutInject", report);
        logging::GetInstance().registerStatus("a2cTimeoutInject", status);
        return true;
    }();
    (void)installed;
    return s;
}

std::string siteName(int site)
{
    return site == ANY_SITE ? std::string("ANY_SITE") : std::format("site {}", site);
}

std::string describe(const injection &inj)
{
    std::string how;
    if (inj.random) {
        how = std::format("random p={}", inj.p);
    } else {
        switch (inj.w.kind) {
            case when::NTH: how = std::format("nth({})", inj.w.n); break;
            case when::AT_CALL: how = std::format("atCall({})", inj.w.n); break;
            case when::TIMES: how = std::format("times({})", inj.w.n); break;
            case when::STICKY: how = "sticky()"; break;
            case when::EVERY: how = std::format("every({})", inj.w.n); break;
        }
    }
    return std::format("{} {} {} placed after call {}, taken {}", inj.obj->name(), siteName(inj.site), how, inj.base, inj.taken);
}

uint64_t callsSoFar(const injection &inj)
{
    return inj.site == ANY_SITE ? inj.obj->callsAnySite() : inj.obj->calls(inj.site);
}

// Whether the call with index idx (at the injection's site, or at any site
// for ANY_SITE) takes the injection. Calls after base are consecutive, so
// TIMES needs only the count already taken.
bool takes(const injection &inj, uint64_t idx)
{
    if (inj.random) {
        return inj.nextYes;
    }
    switch (inj.w.kind) {
        case when::NTH: return idx == inj.base + inj.w.n;
        case when::AT_CALL: return idx == inj.w.n;
        case when::TIMES: return inj.taken < inj.w.n;
        case when::STICKY: return true;
        case when::EVERY: return (idx - inj.base) % inj.w.n == 0;
    }
    return false;
}

bool finished(const injection &inj)
{
    if (inj.random) {
        return false;
    }
    switch (inj.w.kind) {
        case when::NTH:
        case when::AT_CALL: return inj.taken >= 1;
        case when::TIMES: return inj.taken >= inj.w.n;
        default: return false;
    }
}

// sticky() and every() stay until clear(), so only a never-taken one is lost.
// A random injection asks for no particular call, so it is never lost.
bool neverTaken(const injection &inj)
{
    if (inj.random) {
        return false;
    }
    if (inj.w.kind == when::STICKY || inj.w.kind == when::EVERY) {
        return inj.taken == 0;
    }
    return true;
}

bool draw(injection &inj)
{
    // The top 53 bits as a double in [0, 1); mt19937_64's output is fixed by
    // the C++ standard, so the answers are the same on every platform.
    return static_cast<double>(inj.rng() >> 11) * 0x1.0p-53 < inj.p;
}

void notifyIfReady(a2cTimeout *obj)
{
    for (const injection &inj : state().injections) {
        if (inj.obj == obj && takes(inj, callsSoFar(inj) + 1)) {
            obj->event().notify(SC_ZERO_TIME);
            return;
        }
    }
}

bool guarded(const a2cTimeout *obj, int site)
{
    for (const guard &g : state().guards) {
        if (g.obj == obj && g.site == site) {
            return true;
        }
    }
    return false;
}

bool decide(const a2cTimeout &obj, int site, uint64_t callAtSite)
{
    injectState &s = state();
    bool timedOut = false;
    for (injection &inj : s.injections) {
        if (inj.obj != &obj || (inj.site != ANY_SITE && inj.site != site)) {
            continue;
        }
        uint64_t idx = inj.site == ANY_SITE ? obj.callsAnySite() : callAtSite;
        if (takes(inj, idx)) {
            timedOut = true;
            inj.taken++;
        }
        if (inj.random) {
            inj.nextYes = draw(inj);
        }
    }
    std::erase_if(s.injections, finished);
    if (timedOut && guarded(&obj, site)) {
        Q_ASSERT_CTX(false, "a2cTimeout", std::format("{} {} timed out under expectNone", obj.name(), siteName(site)));
    }
    notifyIfReady(a2cTimeout::registry().at(obj.name()));
    return timedOut;
}

std::string report(void)
{
    injectState &s = state();
    if (s.injections.empty()) {
        return "";
    }
    std::string out = "a2cTimeout injections left at end of run:\n";
    const injection *firstLost = nullptr;
    uint64_t lost = 0;
    for (const injection &inj : s.injections) {
        bool isLost = neverTaken(inj);
        out += std::format("  {}{}\n", describe(inj), isLost ? " NEVER TAKEN" : "");
        if (isLost) {
            lost++;
            if (firstLost == nullptr) {
                firstLost = &inj;
            }
        }
    }
    // A run that has already failed keeps its first failure as the verdict.
    if (lost != 0 && errorCode::getExitCode() <= 0) {
        Q_ASSERT_CTX(false, "a2cTimeout", std::format("{} injection(s) never taken, first: {}", lost, describe(*firstLost)));
    }
    return out;
}

void status(void)
{
    logging &lg = logging::GetInstance();
    for (const injection &inj : state().injections) {
        lg.logDirect(std::format("a2cTimeout pending: {}", describe(inj)), LOG_IMPORTANT);
    }
    for (const guard &g : state().guards) {
        lg.logDirect(std::format("a2cTimeout expectNone: {} {}", g.obj->name(), siteName(g.site)), LOG_IMPORTANT);
    }
}

// Glob with * and ?, over the whole of s.
bool glob(const char *p, const char *s)
{
    const char *star = nullptr;
    const char *resume = nullptr;
    while (*s) {
        if (*p == '?' || (*p != '*' && *p == *s)) {
            p++;
            s++;
        } else if (*p == '*') {
            star = p++;
            resume = s;
        } else if (star) {
            p = star + 1;
            s = ++resume;
        } else {
            return false;
        }
    }
    while (*p == '*') {
        p++;
    }
    return *p == '\0';
}

} // namespace

when nth(uint64_t n) { return {when::NTH, n}; }
when atCall(uint64_t k) { return {when::AT_CALL, k}; }
when times(uint64_t n) { return {when::TIMES, n}; }
when sticky() { return {when::STICKY, 0}; }
when every(uint64_t n) { return {when::EVERY, n}; }

std::vector<a2cTimeout *> match(const std::string &pattern)
{
    std::vector<a2cTimeout *> out;
    for (auto &[name, obj] : a2cTimeout::registry()) {
        for (size_t i = 0; i < name.size(); i++) {
            if ((i == 0 || name[i - 1] == '.') && glob(pattern.c_str(), name.c_str() + i)) {
                out.push_back(obj);
                break;
            }
        }
    }
    Q_ASSERT_CTX(!out.empty(), "a2cTimeout", std::format("no a2cTimeout object matches {}", pattern));
    return out;
}

void inject(const std::string &pattern, int site, when w)
{
    injectState &s = state();
    Q_ASSERT_CTX(w.n != 0 || w.kind == when::STICKY, "a2cTimeout", std::format("inject on {}: a count of 0 never times out", pattern));
    for (a2cTimeout *obj : match(pattern)) {
        Q_ASSERT_CTX(!guarded(obj, site), "a2cTimeout", std::format("inject on {} {} under expectNone", obj->name(), siteName(site)));
        injection inj;
        inj.obj = obj;
        inj.site = site;
        inj.w = w;
        inj.base = callsSoFar(inj);
        Q_ASSERT_CTX(w.kind != when::AT_CALL || w.n > inj.base, "a2cTimeout",
                     std::format("inject on {} {}: atCall({}) is already past, {} calls made", obj->name(), siteName(site), w.n, inj.base));
        s.injections.push_back(inj);
        notifyIfReady(obj);
    }
}

void injectRandom(const std::string &pattern, double p, uint64_t seed)
{
    injectState &s = state();
    Q_ASSERT_CTX(p >= 0.0 && p <= 1.0, "a2cTimeout", std::format("injectRandom on {}: p={} is not a probability", pattern, p));
    for (a2cTimeout *obj : match(pattern)) {
        injection inj;
        inj.obj = obj;
        inj.site = ANY_SITE;
        inj.base = callsSoFar(inj);
        inj.random = true;
        inj.p = p;
        inj.rng.seed(seed);
        inj.nextYes = draw(inj);
        s.injections.push_back(inj);
        notifyIfReady(obj);
    }
}

void expectNone(const std::string &pattern, int site)
{
    injectState &s = state();
    for (a2cTimeout *obj : match(pattern)) {
        for (const injection &inj : s.injections) {
            Q_ASSERT_CTX(!(inj.obj == obj && !inj.random && inj.site == site), "a2cTimeout",
                         std::format("expectNone on {} {} with an injection pending there", obj->name(), siteName(site)));
        }
        s.guards.push_back({obj, site});
    }
}

bool pending(const std::string &pattern, int site)
{
    injectState &s = state();
    for (a2cTimeout *obj : match(pattern)) {
        for (const injection &inj : s.injections) {
            if (inj.obj == obj && !inj.random && inj.site == site) {
                return true;
            }
        }
    }
    return false;
}

void clear(const std::string &pattern)
{
    injectState &s = state();
    for (a2cTimeout *obj : match(pattern)) {
        std::erase_if(s.injections, [obj](const injection &inj) { return inj.obj == obj; });
        std::erase_if(s.guards, [obj](const guard &g) { return g.obj == obj; });
    }
}

} // namespace a2cTimeoutInject
