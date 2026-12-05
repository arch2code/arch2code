// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#include "a2cTimeoutInject.h"
#include "logging.h"
#include "q_assert.h"
#include <algorithm>
#include <format>
#include <optional>
#include <random>

namespace a2cTimeoutInject {

namespace {

struct injection
{
    a2cTimeout *obj = nullptr;
    int site = 0;
    when w = {when::NTH, 1};
    // Waits counted at the site (or at any site) before the first wait the
    // injection counts from.
    uint64_t base = 0;
    uint64_t taken = 0;
    bool random = false;
    double p = 0;
    // Set for a random injection only.
    std::optional<std::mt19937_64> rng;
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

bool decide(const a2cTimeout &obj, int site, uint64_t waitAtSite);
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

std::string selector(when w)
{
    switch (w.kind) {
        case when::NTH: return std::format("nth({})", w.n);
        case when::AT_WAIT: return std::format("atWait({})", w.n);
        case when::TIMES: return std::format("times({})", w.n);
        case when::STICKY: return "sticky()";
        case when::EVERY: return std::format("every({})", w.n);
    }
    return "";
}

std::string describe(const injection &inj)
{
    if (inj.random) {
        return std::format("{} {} random p={}, taken {}", inj.obj->name(), siteName(inj.site), inj.p, inj.taken);
    }
    return std::format("{} {} {} counted from wait {}, taken {}", inj.obj->name(), siteName(inj.site), selector(inj.w), inj.base + 1, inj.taken);
}

uint64_t waitsSoFar(const injection &inj)
{
    return inj.site == ANY_SITE ? inj.obj->waitsAnySite() : inj.obj->waits(inj.site);
}

bool runningAtSite(const injection &inj)
{
    return inj.obj->state() == a2cTimeout::RUNNING && (inj.site == ANY_SITE || inj.obj->site() == inj.site);
}

// Whether wait idx (at the injection's site, or at any site for ANY_SITE)
// takes a non-random injection when no older injection took the wait. NTH and
// AT_WAIT take the first such wait at or after their target, so one an older
// injection blocked moves to the next wait. Waits after base are consecutive,
// so TIMES needs only the count already taken.
bool takes(const injection &inj, uint64_t idx)
{
    switch (inj.w.kind) {
        case when::NTH: return idx >= inj.base + inj.w.n;
        case when::AT_WAIT: return idx >= inj.w.n;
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
        case when::AT_WAIT: return inj.taken >= 1;
        case when::TIMES: return inj.taken >= inj.w.n;
        default: return false;
    }
}

// sticky() and every() stay until clear(), so only a never-taken one is lost.
// A random injection asks for no particular wait, so it is never lost.
bool lost(const injection &inj)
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
    return static_cast<double>((*inj.rng)() >> 11) * 0x1.0p-53 < inj.p;
}

// 64-bit FNV-1a, so each object matched by one injectRandom() gets its own
// stream from the same seed.
uint64_t fnv1a(const char *s)
{
    uint64_t h = 0xcbf29ce484222325ULL;
    for (; *s; s++) {
        h = (h ^ static_cast<unsigned char>(*s)) * 0x100000001b3ULL;
    }
    return h;
}

// The name the registry holds, which a Tandem copy shares with a run
// without Tandem.
const std::string &registryName(const a2cTimeout *obj)
{
    for (auto &[name, o] : a2cTimeout::registry()) {
        if (o == obj) {
            return name;
        }
    }
    Q_ASSERT_CTX(false, "a2cTimeout", std::format("{} is not in the registry", obj->name()));
    static const std::string none;
    return none;
}

bool guarded(const a2cTimeout *obj, int site)
{
    for (const guard &g : state().guards) {
        if (g.obj == obj && (g.site == site || g.site == ANY_SITE)) {
            return true;
        }
    }
    return false;
}

void failIfGuarded(const a2cTimeout &obj, int site)
{
    Q_ASSERT_CTX(!guarded(&obj, site), "a2cTimeout", std::format("{} {} timed out under expectNone", obj.name(), siteName(site)));
}

// Decides a wait as it starts.
bool decide(const a2cTimeout &obj, int site, uint64_t waitAtSite)
{
    // Injections name registered objects only, and a replaying copy is not one.
    Q_ASSERT_CTX(!obj.replaying(), "a2cTimeout", std::format("{}: decider asked about a replaying copy", obj.name()));
    injectState &s = state();
    bool timedOut = false;
    for (injection &inj : s.injections) {
        if (inj.obj != &obj || (inj.site != ANY_SITE && inj.site != site)) {
            continue;
        }
        uint64_t idx = inj.site == ANY_SITE ? obj.waitsAnySite() : waitAtSite;
        // A random injection draws once per wait, taken or not.
        bool yes = inj.random ? draw(inj) : takes(inj, idx);
        if (yes && !timedOut) {
            timedOut = true;
            inj.taken++;
        }
    }
    std::erase_if(s.injections, finished);
    if (timedOut) {
        failIfGuarded(obj, site);
    }
    return timedOut;
}

// Lists only the injections that fail the run.
std::string report(void)
{
    std::string out;
    const injection *first = nullptr;
    uint64_t count = 0;
    for (const injection &inj : state().injections) {
        if (lost(inj)) {
            out += std::format("a2cTimeout injection left untaken: {}\n", describe(inj));
            count++;
            if (first == nullptr) {
                first = &inj;
            }
        }
    }
    // A run that has already failed keeps its first failure as the verdict.
    if (count != 0 && errorCode::getExitCode() <= 0) {
        Q_ASSERT_CTX(false, "a2cTimeout", std::format("{} injection(s) left untaken, first: {}", count, describe(*first)));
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
when atWait(uint64_t k) { return {when::AT_WAIT, k}; }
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
    Q_ASSERT_CTX(w.n != 0 || w.kind == when::STICKY, "a2cTimeout", std::format("inject on {}: {} never times out", pattern, selector(w)));
    for (a2cTimeout *obj : match(pattern)) {
        Q_ASSERT_CTX(site == ANY_SITE || !guarded(obj, site), "a2cTimeout",
                     std::format("inject on {} {} under expectNone", obj->name(), siteName(site)));
        injection inj;
        inj.obj = obj;
        inj.site = site;
        inj.w = w;
        bool running = runningAtSite(inj);
        uint64_t current = waitsSoFar(inj);
        inj.base = running ? current - 1 : current;
        Q_ASSERT_CTX(w.kind != when::AT_WAIT || w.n > inj.base, "a2cTimeout",
                     std::format("inject on {} {}: atWait({}) is already past, {} waits started{}", obj->name(), siteName(site), w.n,
                                 current, running ? "" : ", none running"));
        // The running wait has taken no injection, or it would have timed out.
        if (running && takes(inj, current)) {
            failIfGuarded(*obj, obj->site());
            obj->timeOutNow();
            inj.taken++;
        }
        if (!finished(inj)) {
            s.injections.push_back(inj);
        }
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
        inj.random = true;
        inj.p = p;
        inj.rng.emplace(seed ^ fnv1a(registryName(obj).c_str()));
        s.injections.push_back(inj);
    }
}

void expectNone(const std::string &pattern, int site)
{
    injectState &s = state();
    for (a2cTimeout *obj : match(pattern)) {
        for (const injection &inj : s.injections) {
            Q_ASSERT_CTX(!(inj.obj == obj && !inj.random && (inj.site == site || site == ANY_SITE)), "a2cTimeout",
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
