#ifndef BFMBENCHGEN_H_
#define BFMBENCHGEN_H_

// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// The bench's seeded payload generator and its run options. rtl/bfmBenchGen.svh
// is the same generator in SystemVerilog; both give the same payload for a
// seed, lane and transfer index, so every endpoint, model or RTL, knows the
// sequence without a report crossing a --vlInst cut.

#include <cstdint>
#include <cstdlib>
#include <optional>
#include <string>
#include <type_traits>
#include "systemc.h"

namespace bfmBenchGen {

// splitmix64's finaliser.
inline uint64_t mix(uint64_t x)
{
    x += 0x9E3779B97F4A7C15ull;
    x = (x ^ (x >> 30)) * 0xBF58476D1CE4E5B9ull;
    x = (x ^ (x >> 27)) * 0x94D049BB133111EBull;
    return x ^ (x >> 31);
}

// Bits [64w+63:64w] of transfer k's payload on a lane. Transfer 0 is all
// zeros, transfer 1 all ones, transfers 2 to width+1 walk a one up from bit 0,
// and the rest are random.
inline uint64_t word(uint64_t seed, unsigned lane, unsigned width, uint64_t k, unsigned w)
{
    if (k == 0) {
        return 0;
    }
    if (k == 1) {
        return ~0ull;
    }
    if (k < 2 + uint64_t(width)) {
        const uint64_t bit = k - 2;
        return bit / 64 == w ? 1ull << (bit % 64) : 0;
    }
    return mix(seed ^ (uint64_t(lane) << 56) ^ ((k << 2) | w));
}

// Transfer k's payload as the lane's structure, cut to its width.
template <class T>
T payload(uint64_t seed, unsigned lane, uint64_t k)
{
    using P = typename T::_packedSt;
    constexpr unsigned width = T::_bitWidth;
    T v;
    if constexpr (std::is_array_v<P>) {
        constexpr unsigned words = std::extent_v<P>;
        P p;
        for (unsigned w = 0; w < words; w++) {
            p[w] = word(seed, lane, width, k, w);
        }
        if (width % 64 != 0) {
            p[words - 1] &= (1ull << (width % 64)) - 1;
        }
        v.unpack(p);
    } else {
        uint64_t x = word(seed, lane, width, k, 0);
        if (width < 64) {
            x &= (1ull << width) - 1;
        }
        v.unpack(P(x));
    }
    return v;
}

// The value of +name=value on the command line, or "" for a bare +name. The
// RTL reads the same plusargs with $value$plusargs.
inline std::optional<std::string> plusarg(const std::string &name)
{
    for (int i = 1; i < sc_argc(); i++) {
        const std::string arg = sc_argv()[i];
        if (arg == "+" + name) {
            return std::string();
        }
        if (arg.rfind("+" + name + "=", 0) == 0) {
            return arg.substr(name.size() + 2);
        }
    }
    return std::nullopt;
}

inline bool plusargSet(const std::string &name)
{
    return plusarg(name).has_value();
}

inline uint64_t plusargInt(const std::string &name, uint64_t dflt)
{
    const auto v = plusarg(name);
    return v && !v->empty() ? std::strtoull(v->c_str(), nullptr, 0) : dflt;
}

inline uint64_t seed() { return plusargInt("seed", 1); }
inline uint64_t transfers() { return plusargInt("n", 256); }

// Lane numbers, which salt the generator. Lane N has backpressure off.
enum lane : unsigned { LANE_A = 0, LANE_B = 1, LANE_C = 2, LANE_N = 3, LANES = 4 };
inline const char *laneName(unsigned lane)
{
    static const char *names[LANES] = {"A", "B", "C", "N"};
    return names[lane];
}

} // namespace bfmBenchGen

#endif // BFMBENCHGEN_H_
