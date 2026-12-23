#ifndef LEVELLANES_H_
#define LEVELLANES_H_

// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// One lane of the status and raw benches' model sender and receiver;
// rtl/levelLanes.sv is the RTL pair. Value k is payload k+1 and is held for
// 1 + levelGap(k+1) clocks, or 10 ns units when no BFM serves the port. The
// receivers wake on, or take, words rather than clocks, so they check the
// sequence with repeats collapsed: a value equal to the one before it shows no
// change. Options and faults on lane A:
//   +bad_extra     the sender writes n+1 values
//   +sc_double     the sender writes each value inverted and then the value
//                  in the same delta, on a port a BFM serves (ST3, status
//                  only, since a raw write is a word of its own)
//   +sc_mid        the sender writes 7 ns after the edge, on a port a BFM
//                  serves (ST5, RW5)
//   +sc_late       the raw receiver waits 20 clocks before its first read,
//                  on a port a BFM serves (RW2)
//   +sc_raw_sleep  the raw receiver sleeps across one edge after every tenth
//                  of its first RAW_SLEEP_READS reads, on a port a BFM serves
//                  (RW4). Each sleep loses one edge, so the BFM's total is a
//                  tenth of RAW_SLEEP_READS. RW4's row runs the default
//                  +n=256 with +gap=alt, so each value is held two clocks and
//                  the last value comes near read 470. The sleeps end at read
//                  200, so the total does not hang on the order of the last
//                  read and the last value.
// Include after bfmBenchShared.h.

namespace bfmBench {

constexpr uint64_t RAW_SLEEP_READS = 200;

template <class T>
T levelValue(const config &cfg, unsigned stream, uint64_t k)
{
    return payload<T>(cfg.seed, stream, 0, k + 1);
}

// Idle clocks before value k: the +gap pattern, and +long_hold before value
// n/2.
inline uint64_t levelGap(const config &cfg, unsigned stream, uint64_t k)
{
    return gap(cfg.gap, cfg.seed, stream, k, cfg.n) + (k == cfg.faultAt ? plusargInt("long_hold", 0) : 0);
}

// Writes the lane's values. On a port a BFM serves, value 0 goes out at the
// edge of clock BENCH_FIRST_CLOCK plus levelGap(0), as the RTL sender loads
// it, so the RTL receiver sees each value on the clock it expects. After the
// last value the lane holds it for one more hold before it returns, so the
// receiver has seen it before the done report.
template <class T, class OUT>
void levelSendLane(const config &cfg, OUT &out, unsigned stream, bool faults)
{
    const uint64_t values = cfg.n + (faults && plusargSet("bad_extra") ? 1 : 0);
    const sc_in<bool> *clk = bfmClocks::of(out.get_interface());
    const auto clock = clk != nullptr ? benchClock::of(out.get_interface()) : nullptr;
    const bool twice = faults && clk != nullptr && plusargSet("sc_double");
    const bool mid = faults && clk != nullptr && plusargSet("sc_mid");
    uint64_t at = 0;
    auto waitFor = [&](uint64_t target) {
        if (clock == nullptr) {
            wait(sc_time(10.0 * double(target - at), SC_NS));
            at = target;
            return;
        }
        do {
            wait(clk->posedge_event());
        } while (clock->clockLabel() < target);
    };
    uint64_t target = BENCH_FIRST_CLOCK + levelGap(cfg, stream, 0);
    for (uint64_t k = 0; k < values; k++) {
        waitFor(target);
        if (mid) {
            wait(7, SC_NS);
        }
        const T v = levelValue<T>(cfg, stream, k);
        if (twice) {
            out->write(invert(v));
        }
        out->write(v);
        target += 1 + levelGap(cfg, stream, k + 1);
    }
    waitFor(target);
}

// Checks the values the lane wakes on (status) or takes (raw) against the
// sequence with repeats collapsed, and hands the result to finished once the
// last value has come. It keeps reading, and any later change is an error. A
// status reader may wake once with the 0 the channel holds before the first
// write; any other wake with no change is an error (ST6). A raw reader takes
// every word, so it skips repeats. Only the first failure is reported.
template <class T, class IN>
void levelRcvLane(logBlock &log, const config &cfg, IN &in, unsigned stream, bool faults, bool wakesOnChange,
                  const std::string &label, const std::function<void(bool)> &finished)
{
    const sc_in<bool> *clk = bfmClocks::of(in.get_interface());
    const bool late = !wakesOnChange && faults && clk != nullptr && plusargSet("sc_late");
    const bool sleep = !wakesOnChange && faults && clk != nullptr && plusargSet("sc_raw_sleep");
    T last = payload<T>(cfg.seed, stream, 0, 0);
    uint64_t j = 0;
    auto skipRepeats = [&]() {
        while (j < cfg.n && levelValue<T>(cfg, stream, j) == last) {
            j++;
        }
    };
    skipRepeats();
    bool pass = true;
    bool done = false;
    if (late) {
        for (int i = 0; i < 20; i++) {
            wait(clk->posedge_event());
        }
    }
    for (uint64_t reads = 1;; reads++) {
        T v;
        in->read(v);
        if (sleep && reads <= RAW_SLEEP_READS && reads % 10 == 0) {
            wait(clk->posedge_event());
            wait(clk->posedge_event());
        }
        if (v == last) {
            if (wakesOnChange && reads > 1 && pass) {
                benchError(log, std::format("{} woke with its value unchanged: {}", label, v.prt()));
                pass = false;
            }
            continue;
        }
        if (j == cfg.n) {
            if (pass) {
                benchError(log, std::format("{} value changed to {} after the last of {} values", label, v.prt(), cfg.n));
                pass = false;
            }
        } else {
            const T exp = levelValue<T>(cfg, stream, j);
            log.logPrint([&]() { return std::format("XFER {} {} {}", label, j, v.prt()); }, LOG_DEBUG);
            if (pass && !(v == exp)) {
                benchError(log, std::format("{} value {} is {}, expected {}", label, j, v.prt(), exp.prt()));
                pass = false;
            }
            j++;
        }
        last = v;
        skipRepeats();
        if (j == cfg.n && !done) {
            done = true;
            finished(pass);
        }
    }
}

} // namespace bfmBench

#endif // LEVELLANES_H_
