#ifndef BFMBENCHSHARED_H_
#define BFMBENCHSHARED_H_

// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// The part of the bench every interface type shares: the seeded payload
// generator, the run options, the done report and the check that a model's
// send returns where its BFM may return it. rtl/bfmBenchShared.svh is the
// same generator and options in SystemVerilog; the plusargs are listed there.
// Include after the module's imports, with bfmBenchSys.h in the global
// fragment; the module imports bfmBenchCommon_bfmBenchTypes.

namespace bfmBench {

using namespace bfmBenchCommon_bfmBenchTypes_ns;

// splitmix64's finaliser.
inline uint64_t mix(uint64_t x)
{
    x += 0x9E3779B97F4A7C15ull;
    x = (x ^ (x >> 30)) * 0xBF58476D1CE4E5B9ull;
    x = (x ^ (x >> 27)) * 0x94D049BB133111EBull;
    return x ^ (x >> 31);
}

// Bits [64w+63:64w] of transfer k's payload on one stream and ID. Transfer 0
// is all zeros, transfer 1 all ones, transfers 2 to width+1 walk a one up from
// bit 0, and the rest are random.
inline uint64_t word(uint64_t seed, unsigned stream, unsigned id, unsigned width, uint64_t k, unsigned w)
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
    return mix(seed ^ (uint64_t(stream) << 56) ^ (uint64_t(id) << 40) ^ ((k << 2) | w));
}

// Transfer k's payload as the port's structure, cut to its width.
template <class T>
T payload(uint64_t seed, unsigned stream, unsigned id, uint64_t k)
{
    using P = typename T::_packedSt;
    constexpr unsigned width = T::_bitWidth;
    T v;
    if constexpr (std::is_array_v<P>) {
        constexpr unsigned words = std::extent_v<P>;
        P p;
        for (unsigned w = 0; w < words; w++) {
            p[w] = word(seed, stream, id, width, k, w);
        }
        if (width % 64 != 0) {
            p[words - 1] &= (1ull << (width % 64)) - 1;
        }
        v.unpack(p);
    } else {
        uint64_t x = word(seed, stream, id, width, k, 0);
        if (width < 64) {
            x &= (1ull << width) - 1;
        }
        v.unpack(P(x));
    }
    return v;
}

// v with every bit of its width inverted: what a req_ack completer answers.
template <class T>
T invert(const T &v)
{
    using P = typename T::_packedSt;
    constexpr unsigned width = T::_bitWidth;
    P p;
    v.pack(p);
    if constexpr (std::is_array_v<P>) {
        constexpr unsigned words = std::extent_v<P>;
        for (unsigned w = 0; w < words; w++) {
            p[w] = ~p[w];
        }
        if (width % 64 != 0) {
            p[words - 1] &= (1ull << (width % 64)) - 1;
        }
    } else {
        p = P(~uint64_t(p) & (width < 64 ? (1ull << width) - 1 : ~0ull));
    }
    T r;
    r.unpack(p);
    return r;
}

// The value of +name=value on the command line, or "" for a bare +name.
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

enum pattern : unsigned { MODE_NONE = 0, MODE_ALT = 1, MODE_LONG = 2, MODE_RAND = 3 };

inline unsigned modeOf(const std::string &s)
{
    if (s.empty() || s == "none") {
        return MODE_NONE;
    }
    if (s == "alt") {
        return MODE_ALT;
    }
    if (s == "long") {
        return MODE_LONG;
    }
    if (s == "rand") {
        return MODE_RAND;
    }
    SC_REPORT_FATAL("bfmBench", ("unknown pattern mode '" + s + "'").c_str());
    return MODE_NONE;
}

// benchReady() in rtl/bfmBenchShared.svh: an RTL ready pattern on clock c.
inline bool ready(unsigned mode, uint64_t seed, unsigned stream, uint64_t c)
{
    switch (mode) {
    case MODE_ALT:
        return c & 1;
    case MODE_LONG:
        return !(c >= BENCH_LONG_CLOCKS && c < 2 * BENCH_LONG_CLOCKS);
    case MODE_RAND:
        return mix(seed ^ 0x7374'6c00ull ^ (uint64_t(stream) << 56) ^ uint32_t(c)) & 1;
    default:
        return true;
    }
}

// benchGap() in rtl/bfmBenchShared.svh: the idle clocks an RTL sender leaves
// before transfer k.
inline uint64_t gap(unsigned mode, uint64_t seed, unsigned stream, uint64_t k, uint64_t n)
{
    switch (mode) {
    case MODE_ALT:
        return k == 0 ? 0 : 1;
    case MODE_LONG:
        return k == n / 2 ? BENCH_LONG_CLOCKS : 0;
    case MODE_RAND:
        return mix(seed ^ 0x6761'7000ull ^ (uint64_t(stream) << 56) ^ k) & 3;
    default:
        return 0;
    }
}

// The run options as the bench named bench sees them; benchConfig() in
// rtl/bfmBenchShared.svh. An unselected bench gets the defaults and sends
// nothing.
struct config {
    bool selected = false;
    uint64_t seed = 1;
    uint64_t n = BENCH_N_DEFAULT;
    uint64_t faultAt = BENCH_N_DEFAULT / 2;
    unsigned gap = MODE_NONE;
    unsigned relayStall = MODE_NONE;
    unsigned stall = MODE_NONE;
    std::string rdyMode;
    bool noRate = false;
    bool delayed = false;
};

inline config configOf(const std::string &bench)
{
    config c;
    c.selected = plusarg("bench") == bench;
    if (c.selected) {
        c.seed = plusargInt("seed", 1);
        c.n = plusargInt("n", BENCH_N_DEFAULT);
        c.gap = modeOf(plusarg("gap").value_or(""));
        c.relayStall = modeOf(plusarg("relay_stall").value_or(""));
        c.stall = modeOf(plusarg("stall").value_or(""));
        c.rdyMode = plusarg("rdy_mode").value_or("");
        c.noRate = plusargSet("no_rate");
        c.delayed = plusargSet("delayed");
    }
    c.faultAt = c.n / 2;
    return c;
}

// A failed bench check. The run continues so the other lanes still report;
// the rules file fails the run on the BENCH_ERROR line.
inline void benchError(logBlock &log, const std::string &msg)
{
    log.logPrint("BENCH_ERROR " + msg, LOG_ALWAYS);
    errorCode::fail("BENCH_ERROR " + msg);
}

// Collects an endpoint's lanes and sends its one done report.
struct doneReport {
    bool pass = true;
    unsigned lanes = 0;
    sc_event laneDone;

    void finish(unsigned count, bool lanePass)
    {
        pass = pass && lanePass;
        lanes += count;
        laneDone.notify();
    }

    void send(push_ack_out<doneSt> &done, bool ran, unsigned total)
    {
        while (ran && lanes < total) {
            wait(laneDone);
        }
        doneSt d;
        d.pass = pass;
        d.ran = ran;
        done->push(d);
    }
};

// The clock and reset of the BFM a model port binds, read from the BFM's
// own ports. clockLabel() is the RTL's clock count: the number of rising edges
// after reset release, before the edge that closes the current clock. An
// edge in the release's own time step does not count, in whichever delta
// order the two arrive.
class benchClock {
public:
    // Null when no BFM serves the channel, as in a model-to-model run.
    static std::shared_ptr<benchClock> of(sc_interface *chnl)
    {
        for (const bfmClocks::entry &e : bfmClocks::all()) {
            if (e.port->get_interface() != chnl) {
                continue;
            }
            // The BFM's ports are unnamed; its reset is its other sc_in<bool>.
            for (sc_object *o : e.port->get_parent_object()->get_child_objects()) {
                auto *rst = dynamic_cast<sc_in<bool> *>(o);
                if (rst != nullptr && rst != e.clk) {
                    bfmClocks::observe(e.clk);
                    auto c = std::make_shared<benchClock>(e.clk, rst);
                    sc_spawn([c]() { c->track(); });
                    return c;
                }
            }
        }
        return nullptr;
    }

    benchClock(const sc_in<bool> *clk, const sc_in<bool> *rst) : clk_(clk), rst_(rst) {}

    // True once a full high phase and period have been seen.
    bool measured() const { return rises_ >= 2 && high_ != SC_ZERO_TIME; }
    sc_time period() const { return period_; }
    sc_time high() const { return high_; }
    sc_time lastRise() const { return lastRise_; }

    // The label of the clock the current time falls in; at a rising edge,
    // the clock that edge closes.
    uint64_t clockLabel() const
    {
        const uint64_t live = released_ ? rises_ - releaseRises_ : 0;
        if (sc_time_stamp() == lastRise_ && live > 0) {
            return live - 1;
        }
        return live;
    }

private:
    const sc_in<bool> *clk_;
    const sc_in<bool> *rst_;
    sc_time lastRise_;
    sc_time period_;
    sc_time high_;
    uint64_t rises_ = 0;
    bool released_ = false;
    sc_time releaseAt_;
    uint64_t releaseRises_ = 0;

    void track()
    {
        sc_spawn([this]() {
            while (true) {
                wait(rst_->posedge_event());
                released_ = true;
                releaseAt_ = sc_time_stamp();
                releaseRises_ = rises_;
            }
        });
        while (true) {
            wait(clk_->value_changed_event());
            if (clk_->read()) {
                if (rises_ > 0) {
                    period_ = sc_time_stamp() - lastRise_;
                }
                lastRise_ = sc_time_stamp();
                rises_++;
                if (released_ && releaseAt_ == lastRise_) {
                    releaseRises_ = rises_;
                }
            } else if (rises_ > 0) {
                high_ = sc_time_stamp() - lastRise_;
            }
        }
    }
};

// +sc_poll on the poll lane where a BFM serves the port: the reader waits
// until isActive() is true before it reads, on AXI the address channel (G11).
template <class IN>
struct benchPoll {
    IN &in_;
    bool on_;
    sc_event offered_;
    benchPoll(IN &in, bool pollLane)
        : in_(in), on_(pollLane && bfmClocks::of(in.get_interface()) != nullptr && plusargSet("sc_poll"))
    {
        if (on_) {
            in_->setExternalEvent(&offered_);
        }
    }
    void wait()
    {
        while (on_ && !in_->isActive()) {
            sc_core::wait(offered_);
        }
    }
};

// G7 and S3: a send a dst BFM completes returns at one of the points the BFM
// may return it (specs/SIMULATOR_INTEGRATION.md section 9.11), in a clock
// the RTL peer accepts. The points: one time-resolution step after the BFM
// drove the send's pins, if that is past the offer point, halfway through
// the high phase; the offer point; the last sample point, one step before
// the falling edge; the rising edge that closes the clock. A send made in the
// high phase is driven at once; under --delay the drive time is not known
// here, so any point from the offer point to the last sample point passes.
// accepts is empty when the peer's ready cannot be predicted. False,
// reported, when the return breaks either rule.
inline bool checkReturn(logBlock &log, const config &cfg, const benchClock *clock, const sc_time &called,
                        const std::string &label, const std::function<bool(uint64_t)> &accepts)
{
    if (cfg.noRate || clock == nullptr || !clock->measured()) {
        return true;
    }
    const sc_time now = sc_time_stamp();
    const sc_time step = sc_get_time_resolution();
    const sc_time high = clock->high();
    const sc_time offer = sc_time::from_value(high.value() / 2);
    sc_time phase = now - clock->lastRise();
    bool atEdge = phase == SC_ZERO_TIME;
    uint64_t c = clock->clockLabel();
    if (phase == clock->period()) {
        // The edge has come but the tracker has not seen it yet.
        atEdge = true;
        phase = SC_ZERO_TIME;
    }
    const bool calledInHigh = called > clock->lastRise() && called - clock->lastRise() < high;
    const bool atPoint = atEdge || phase == offer || phase == high - step
                         || (phase > offer && phase < high
                             && (cfg.delayed || (calledInHigh && now == called + step)));
    if (!atPoint) {
        benchError(log, std::format("{} send returned at {}, {} into the clock, which is not a point where the BFM may return it",
                                    label, now.to_string(), phase.to_string()));
        return false;
    }
    if (accepts && !accepts(c)) {
        benchError(log, std::format("{} send returned at {} in clock {}, which the RTL peer does not accept",
                                    label, now.to_string(), c));
        return false;
    }
    return true;
}

} // namespace bfmBench

#endif // BFMBENCHSHARED_H_
