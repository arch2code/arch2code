// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#ifndef A2C_MT_SYNC_H
#define A2C_MT_SYNC_H

#include <atomic>
#include <cstdint>
#include <cstdlib>
#include <cstring>

// Lightweight runtime-gated synchronization helpers for multithreaded SystemC
// schedulers (e.g. pure-C++ MT / Blood scheduler when SC_MT_THREADS or
// SC_BLOOD_THREADS > 1).
//
// In standard single-threaded SystemC runs (threads unset or <= 1),
// a2c_mt::enabled() returns false via a single predicted-not-taken branch on a
// cached constant byte, executing ZERO atomic RMWs, fences, or locks.

namespace a2c_mt {

inline bool enabled() noexcept
{
    static const bool val = []() noexcept {
        const char* env = std::getenv("SC_MT_THREADS");
        if (!env || !env[0]) {
            env = std::getenv("SC_BLOOD_THREADS");
        }
        if (!env || !env[0]) {
            return false;
        }
        if (std::strcmp(env, "auto") == 0) {
            return true;
        }
        return std::strtol(env, nullptr, 10) > 1;
    }();
    return val;
}

// Fast 1T behavioral channel notifications (immediate notify + zero-wait
// direct rendezvous when no BFMs are attached). Enabled by default in 1T
// runs; set A2C_FAST_1T=0 to restore strict delta-cycle channel stepping.
inline bool fast_1t_enabled() noexcept
{
    static const bool val = []() noexcept {
        if (enabled()) {
            return false;
        }
        const char* env = std::getenv("A2C_FAST_1T");
        return !(env && env[0] == '0');
    }();
    return val;
}

class spinlock
{
public:
    void lock() noexcept
    {
        while (flag_.test_and_set(std::memory_order_acquire)) {
#if defined(__x86_64__) || defined(_M_X64)
            __builtin_ia32_pause();
#elif defined(__aarch64__)
            asm volatile("yield" ::: "memory");
#endif
        }
    }

    void unlock() noexcept
    {
        flag_.clear(std::memory_order_release);
    }

private:
    std::atomic_flag flag_ = ATOMIC_FLAG_INIT;
};

class guard
{
public:
    explicit guard(spinlock& lk) noexcept
        : lk_(nullptr)
    {
        if (__builtin_expect(enabled(), 0)) {
            lk.lock();
            lk_ = &lk;
        }
    }

    ~guard() noexcept
    {
        if (__builtin_expect(lk_ != nullptr, 0)) {
            lk_->unlock();
        }
    }

    void unlock() noexcept
    {
        if (__builtin_expect(lk_ != nullptr, 0)) {
            lk_->unlock();
            lk_ = nullptr;
        }
    }

    void relock(spinlock& lk) noexcept
    {
        if (__builtin_expect(enabled(), 0)) {
            lk.lock();
            lk_ = &lk;
        }
    }

    guard(const guard&) = delete;
    guard& operator=(const guard&) = delete;

private:
    spinlock* lk_;
};

inline spinlock& update_registry_lock() noexcept
{
    static spinlock lk;
    return lk;
}

inline uint64_t next_counter(uint64_t& counter) noexcept
{
    if (__builtin_expect(enabled(), 0)) {
        return __atomic_fetch_add(&counter, 1ULL, __ATOMIC_RELAXED);
    }
    return counter++;
}

} // namespace a2c_mt

#endif // A2C_MT_SYNC_H
