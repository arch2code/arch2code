#ifndef RDYVLDLANES_H_
#define RDYVLDLANES_H_

// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// One lane of a rdy_vld model sender, relay or receiver. The models run in
// zero time: every timing pattern comes from the RTL. Some plusargs change how
// a model uses a port that a BFM serves, and only such a port, so a
// model-to-model channel never changes:
//   +sc_paced  waits for the BFM clock after each read on lane A (G14)
//   +sc_poll   reads lane A only while isActive() is true (G11)
//   +sc_pause  stops reading lane N once, for 25 ns, at transfer 8 (RV9)
// Faults on lane B of a model sender, at transfer n/2: +bad_drop skips a
// payload and sends n-1, +bad_extra sends n+1 (G17). A multicycle lane
// moves one beat per readClocked() or writeClocked() call.
// Include after bfmBenchShared.h; the module imports bfmBench_rdyVld.

namespace bfmBench {

using namespace bfmBench_rdyVld_ns;

inline const char *laneName(unsigned stream)
{
    static const char *names[RV_LANES] = {"A", "B", "C", "N", "M1", "M2", "M4"};
    return names[stream];
}

// The clocks on which the RTL peer of a model sender, an RTL relay, accepts a
// beat: those its +relay_stall pattern allows. Empty under +rdy_mode=data,
// where the relay's ready follows the data.
inline std::function<bool(uint64_t)> relayAccepts(const config &cfg, unsigned stream)
{
    if (cfg.rdyMode == "data") {
        return {};
    }
    return [&cfg, stream](uint64_t c) { return stream == RV_LANE_N || ready(cfg.relayStall, cfg.seed, stream, c); };
}

// The clocks on which the RTL peer of a model relay, an RTL receiver,
// accepts a beat: those its +stall pattern allows, or every clock when its
// ready follows its own vld. Empty under +rdy_mode=data.
inline std::function<bool(uint64_t)> rcvAccepts(const config &cfg, unsigned stream)
{
    if (cfg.rdyMode == "data") {
        return {};
    }
    return [&cfg, stream](uint64_t c) {
        return stream == RV_LANE_N || cfg.rdyMode == "comb" || ready(cfg.stall, cfg.seed, stream, c);
    };
}

template <class T>
struct laneReader {
    rdy_vld_in<T> &in_;
    const sc_in<bool> *clk_;
    bool clocked_;
    bool paced_ = false;
    bool poll_ = false;
    bool pause_ = false;
    sc_event offered_;
    uint64_t k_ = 0;

    laneReader(rdy_vld_in<T> &in, unsigned stream, bool clocked)
        : in_(in), clk_(bfmClocks::of(in.get_interface())), clocked_(clocked)
    {
        if (clk_ != nullptr) {
            paced_ = stream == RV_LANE_A && plusargSet("sc_paced");
            poll_ = stream == RV_LANE_A && plusargSet("sc_poll");
            pause_ = stream == RV_LANE_N && plusargSet("sc_pause");
        }
        if (poll_) {
            in_->setExternalEvent(&offered_);
        }
    }

    void read(T &v)
    {
        if (pause_ && k_ == 8) {
            // Misuse control RV9: a reader that stalls a backpressure: false producer.
            wait(25, SC_NS);
        }
        while (poll_ && !in_->isActive()) {
            wait(offered_);
        }
        if (clocked_) {
            in_->readClocked(v);
        } else {
            in_->read(v);
        }
        if (paced_) {
            // Misuse control G14: a model that waits on the clock between reads.
            wait(clk_->posedge_event());
        }
        k_++;
    }
};

template <class T>
void writeBeat(rdy_vld_out<T> &out, const T &v, bool clocked)
{
    if (clocked) {
        out->writeClocked(v);
    } else {
        out->write(v);
    }
}

// Writes the lane's payloads in order. A send into a BFM must return at a
// point the BFM may return it, in a clock the RTL relay accepts; a multicycle
// lane's beats are not checked, since its channel completes a burst at once.
// Only the first bad return is reported. Returns true when every send passed.
template <class T>
bool sendLane(logBlock &log, const config &cfg, rdy_vld_out<T> &out, unsigned stream, const std::string &label, bool clocked)
{
    const bool laneB = stream == RV_LANE_B;
    const bool drop = laneB && plusargSet("bad_drop");
    const uint64_t sends = cfg.n + (laneB && plusargSet("bad_extra") ? 1 : 0);
    const auto clock = clocked ? nullptr : benchClock::of(out.get_interface());
    const auto accepts = relayAccepts(cfg, stream);
    bool pass = true;
    for (uint64_t k = 0; k < sends; k++) {
        if (drop && k == cfg.faultAt) {
            continue;
        }
        const sc_time called = sc_time_stamp();
        writeBeat(out, payload<T>(cfg.seed, stream, 0, k), clocked);
        if (pass) {
            pass = checkReturn(log, cfg, clock.get(), called, label, accepts);
        }
    }
    return pass;
}

// Sends two lanes from one thread, the second in the time step the first
// returns, as a model that sends twice per input does (G18, and the R13
// control).
template <class T, class U>
void sendPair(const config &cfg, rdy_vld_out<T> &out1, unsigned stream1, rdy_vld_out<U> &out2, unsigned stream2)
{
    for (uint64_t k = 0; k < cfg.n; k++) {
        out1->write(payload<T>(cfg.seed, stream1, 0, k));
        out2->write(payload<U>(cfg.seed, stream2, 0, k));
    }
}

// Forwards the lane for ever, checking each send as sendLane() does against
// the RTL receiver's pattern. Returns at once when the bench is not selected,
// so a relay can start its lane threads in every run.
template <class T>
void relayLane(logBlock &log, const config &cfg, rdy_vld_in<T> &in, rdy_vld_out<T> &out, unsigned stream,
               const std::string &label, bool clocked)
{
    if (!cfg.selected) {
        return;
    }
    laneReader<T> reader(in, stream, clocked);
    const auto clock = clocked ? nullptr : benchClock::of(out.get_interface());
    const auto accepts = rcvAccepts(cfg, stream);
    bool pass = true;
    T v;
    while (true) {
        reader.read(v);
        const sc_time called = sc_time_stamp();
        writeBeat(out, v, clocked);
        if (pass) {
            pass = checkReturn(log, cfg, clock.get(), called, label, accepts);
        }
    }
}

// Reads one beat from each lane, then writes both from one thread, as
// sendPair() does.
template <class T, class U>
void relayPair(rdy_vld_in<T> &in1, rdy_vld_out<T> &out1, unsigned stream1,
               rdy_vld_in<U> &in2, rdy_vld_out<U> &out2, unsigned stream2)
{
    laneReader<T> reader1(in1, stream1, false);
    laneReader<U> reader2(in2, stream2, false);
    T v1;
    U v2;
    while (true) {
        reader1.read(v1);
        reader2.read(v2);
        out1->write(v1);
        out2->write(v2);
    }
}

// Reads the lane's n payloads, checks each against the generator, and hands
// the result to finished. It then keeps reading, and any further beat is an
// error. Only the first mismatch of a lane is reported.
template <class T>
void rcvLane(logBlock &log, const config &cfg, rdy_vld_in<T> &in, unsigned stream, const std::string &label, bool clocked,
             const std::function<void(bool)> &finished)
{
    laneReader<T> reader(in, stream, clocked);
    bool pass = true;
    T v;
    for (uint64_t k = 0; k < cfg.n; k++) {
        reader.read(v);
        const T exp = payload<T>(cfg.seed, stream, 0, k);
        log.logPrint([&]() { return std::format("XFER {} {} {}", label, k, v.prt()); }, LOG_DEBUG);
        if (pass && !(v == exp)) {
            benchError(log, std::format("{} transfer {} is {}, expected {}", label, k, v.prt(), exp.prt()));
            pass = false;
        }
    }
    finished(pass);
    for (uint64_t k = cfg.n;; k++) {
        reader.read(v);
        benchError(log, std::format("{} transfer {} beyond the {} expected: {}", label, k, cfg.n, v.prt()));
    }
}

} // namespace bfmBench

#endif // RDYVLDLANES_H_
