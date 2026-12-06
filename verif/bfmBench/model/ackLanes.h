#ifndef ACKLANES_H_
#define ACKLANES_H_

// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// One lane of a push_ack or notify_ack model sender, relay or receiver. A
// push_ack lane carries its port's payload; a notify_ack lane carries a bool
// that is always false, so its checks count events. The models run in zero
// time, and every timing pattern comes from the RTL. The relay forwards a request
// before it acks it, so its input ack follows its output ack, and a src BFM
// on its input sees the timing of the RTL behind the dst BFM on its output.
// Some plusargs change how a model uses a port that a BFM serves, and only
// such a port, so a model-to-model channel never changes:
//   +sc_poll      reads the poll lane, lane A, only while isActive() is true
//                 (G11)
//   +sc_ack_wait  waits two clocks before it acks lane B's transfer n/2, the
//                 window in which an R3 misuse control breaks the request
// Faults on lane B of a model sender, at transfer n/2: +bad_skip skips a
// payload and sends n-1, +bad_extra sends n+1 (G17).
// Include after bfmBenchShared.h.

namespace bfmBench {

template <class T>
void ackSend(push_ack_out<T> &out, const T &v)
{
    out->push(v);
}

inline void ackSend(notify_ack_out<> &out, const bool &)
{
    out->notify();
}

template <class T>
void ackTake(push_ack_in<T> &in, T &v)
{
    in->pushReceive(v);
}

inline void ackTake(notify_ack_in<> &in, bool &v)
{
    in->waitNotify();
    v = false;
}

template <class T>
T ackPayload(const config &cfg, unsigned stream, uint64_t k)
{
    if constexpr (std::is_same_v<T, bool>) {
        return false;
    } else {
        return payload<T>(cfg.seed, stream, 0, k);
    }
}

template <class T>
std::string ackPrt(const T &v)
{
    if constexpr (std::is_same_v<T, bool>) {
        return "event";
    } else {
        return v.prt();
    }
}

// True when the RTL relay and receiver ack registered (+ack_mode, as in
// rtl/ackLanes.sv): the ack rises the clock after the request, so a send
// into one returns no earlier than the clock after the first clock its
// request can be on the pins.
inline bool ackRegistered()
{
    const std::string mode = plusarg("ack_mode").value_or("");
    return mode.empty() || mode == "registered";
}

// The clocks on which the RTL relay that a model sender feeds acks: those its
// +relay_stall pattern allows and, against a registered ack, after the first
// clock the request can be on the pins, which the caller keeps in from.
// Empty under +rdy_mode=data.
inline std::function<bool(uint64_t)> ackRelayAccepts(const config &cfg, unsigned stream, const uint64_t &from)
{
    if (cfg.rdyMode == "data") {
        return {};
    }
    const bool registered = ackRegistered();
    return [&cfg, stream, &from, registered](uint64_t c) {
        return (!registered || c > from) && ready(cfg.relayStall, cfg.seed, stream, c);
    };
}

// The clocks on which the RTL receiver that a model relay feeds acks, as
// ackRelayAccepts() gives them with the +stall pattern.
inline std::function<bool(uint64_t)> ackRcvAccepts(const config &cfg, unsigned stream, const uint64_t &from)
{
    if (cfg.rdyMode == "data") {
        return {};
    }
    const bool registered = ackRegistered();
    return [&cfg, stream, &from, registered](uint64_t c) {
        return (!registered || c > from) && ready(cfg.stall, cfg.seed, stream, c);
    };
}

// The first clock a send's request can be on the pins, for the accepts
// functions above: the clock of the call, but no earlier than free, the clock
// after the one the previous send returned in, whose closing edge took that
// request. In the time step of a rising edge the label is the clock that edge
// closes, so a call there gets the earlier clock and the check stays loose.
struct ackFirstClock {
    const benchClock *clock_;
    uint64_t free_ = 0;

    uint64_t atCall() const { return clock_ != nullptr ? std::max(clock_->clockLabel(), free_) : 0; }
    void returned() { free_ = clock_ != nullptr ? clock_->clockLabel() + 1 : 0; }
};

template <class T, class IN>
struct ackReader {
    IN &in_;
    const sc_in<bool> *clk_;
    bool poll_ = false;
    bool ackWait_ = false;
    uint64_t waitAt_ = 0;
    sc_event offered_;
    uint64_t k_ = 0;

    ackReader(IN &in, bool pollLane, bool faults, const config &cfg)
        : in_(in), clk_(bfmClocks::of(in.get_interface())), waitAt_(cfg.faultAt)
    {
        if (clk_ != nullptr) {
            poll_ = pollLane && plusargSet("sc_poll");
            ackWait_ = faults && plusargSet("sc_ack_wait");
        }
        if (poll_) {
            in_->setExternalEvent(&offered_);
        }
    }

    void take(T &v)
    {
        while (poll_ && !in_->isActive()) {
            wait(offered_);
        }
        ackTake(in_, v);
        if (ackWait_ && k_ == waitAt_) {
            // The window for the R3 misuse controls on the RTL sender.
            wait(clk_->posedge_event());
            wait(clk_->posedge_event());
        }
        k_++;
    }

    void ack() { in_->ack(); }
};

// Sends the lane's requests in order. A send into a BFM must return at a
// point the BFM may return it, in a clock the RTL relay acks. Only the first
// bad return is reported. Returns true when every send passed. Under --delay
// the return is not checked: the channel's ack() waits out the delay after
// the dst BFM completes the push at the sample point.
template <class T, class OUT>
bool ackSendLane(logBlock &log, const config &cfg, OUT &out, unsigned stream, bool faults, const std::string &label)
{
    const bool skip = faults && plusargSet("bad_skip");
    const uint64_t sends = cfg.n + (faults && plusargSet("bad_extra") ? 1 : 0);
    const auto clock = benchClock::of(out.get_interface());
    ackFirstClock first{clock.get()};
    uint64_t from = 0;
    const auto accepts = ackRelayAccepts(cfg, stream, from);
    bool pass = true;
    for (uint64_t k = 0; k < sends; k++) {
        if (skip && k == cfg.faultAt) {
            continue;
        }
        const sc_time called = sc_time_stamp();
        from = first.atCall();
        ackSend(out, ackPayload<T>(cfg, stream, k));
        first.returned();
        if (pass && !cfg.delayed) {
            pass = checkReturn(log, cfg, clock.get(), called, label, accepts);
        }
    }
    return pass;
}

// Sends two lanes from one thread, the second in the time step the first
// returns, as a model that sends twice per input does (G18, and the R13
// control).
template <class T, class U, class OUT1, class OUT2>
void ackSendPair(const config &cfg, OUT1 &out1, unsigned stream1, OUT2 &out2, unsigned stream2)
{
    for (uint64_t k = 0; k < cfg.n; k++) {
        ackSend(out1, ackPayload<T>(cfg, stream1, k));
        ackSend(out2, ackPayload<U>(cfg, stream2, k));
    }
}

// Forwards the lane for ever: takes a request, sends it on, and acks it once
// the send returns. Each send is checked as ackSendLane() does, against the
// RTL receiver's pattern. pollLane marks the lane +sc_poll reads.
template <class T, class IN, class OUT>
void ackRelayLane(logBlock &log, const config &cfg, IN &in, OUT &out, unsigned stream, bool pollLane, bool faults,
                  const std::string &label)
{
    ackReader<T, IN> reader(in, pollLane, faults, cfg);
    const auto clock = benchClock::of(out.get_interface());
    ackFirstClock first{clock.get()};
    uint64_t from = 0;
    const auto accepts = ackRcvAccepts(cfg, stream, from);
    bool pass = true;
    T v;
    while (true) {
        reader.take(v);
        const sc_time called = sc_time_stamp();
        from = first.atCall();
        ackSend(out, v);
        first.returned();
        if (pass && !cfg.delayed) {
            pass = checkReturn(log, cfg, clock.get(), called, label, accepts);
        }
        reader.ack();
    }
}

// Forwards the two lanes in turn from one thread, as ackSendPair() sends
// them. It acks the first request before it takes the second, because a
// sender pair's second push waits for the first's ack.
template <class T, class U, class IN1, class OUT1, class IN2, class OUT2>
void ackRelayPair(const config &cfg, IN1 &in1, OUT1 &out1, IN2 &in2, OUT2 &out2)
{
    ackReader<T, IN1> reader1(in1, false, false, cfg);
    ackReader<U, IN2> reader2(in2, false, false, cfg);
    T v1;
    U v2;
    while (true) {
        reader1.take(v1);
        ackSend(out1, v1);
        reader1.ack();
        reader2.take(v2);
        ackSend(out2, v2);
        reader2.ack();
    }
}

// Takes the lane's n requests, acks each, checks each against the generator,
// and hands the result to finished. It then keeps taking, and any further
// request is an error. Only the first mismatch of a lane is reported.
// pollLane marks the lane +sc_poll reads.
template <class T, class IN>
void ackRcvLane(logBlock &log, const config &cfg, IN &in, unsigned stream, bool pollLane, const std::string &label,
                const std::function<void(bool)> &finished)
{
    ackReader<T, IN> reader(in, pollLane, false, cfg);
    bool pass = true;
    T v;
    for (uint64_t k = 0; k < cfg.n; k++) {
        reader.take(v);
        reader.ack();
        const T exp = ackPayload<T>(cfg, stream, k);
        log.logPrint([&]() { return std::format("XFER {} {} {}", label, k, ackPrt(v)); }, LOG_DEBUG);
        if (pass && !(v == exp)) {
            benchError(log, std::format("{} transfer {} is {}, expected {}", label, k, ackPrt(v), ackPrt(exp)));
            pass = false;
        }
    }
    finished(pass);
    for (uint64_t k = cfg.n;; k++) {
        reader.take(v);
        reader.ack();
        benchError(log, std::format("{} transfer {} beyond the {} expected: {}", label, k, cfg.n, ackPrt(v)));
    }
}

} // namespace bfmBench

#endif // ACKLANES_H_
