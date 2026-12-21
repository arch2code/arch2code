#ifndef ACKLANES_H_
#define ACKLANES_H_

// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// One lane of a push_ack, notify_ack, req_ack or pop_ack model sender, relay
// or receiver. A push_ack or req_ack lane carries its port's payload; a
// notify_ack lane carries a bool that is always false, so its checks count
// events; a pop_ack request carries nothing. A req_ack completer answers a
// request with its data inverted, and a pop_ack completer answers pop k with
// payload k, so a sender checks every answer. The models run in zero time, and
// every timing pattern comes from the RTL. The relay forwards a request before
// it acks it, so its input ack follows its output ack, a src BFM on its input
// sees the timing of the RTL behind the dst BFM on its output, and the answer
// it gives is the one it got.
// Some plusargs change how a model uses a port that a BFM serves, and only
// such a port, so a model-to-model channel never changes:
//   +sc_poll      reads the poll lane, lane A, only while isActive() is true
//                 (G11)
//   +sc_ack_wait  waits two clocks before it acks lane B's transfer n/2, the
//                 window in which an R3 misuse control breaks the request
//   +sc_empty     waits 0, 1 and 5 clocks in turn before it acks each
//                 request, as a pop_ack completer with an empty queue (PO2)
// Faults on lane B of a model sender, at transfer n/2: +bad_skip skips a
// payload and sends n-1, except on pop_ack, +bad_extra sends n+1 (G17).
// Include after bfmBenchShared.h.

namespace bfmBench {

enum ackKind { ACK_PUSH, ACK_NOTIFY, ACK_REQ, ACK_POP };

// The kind of a lane's port, either end.
template <class P>
struct ackKindOf;
template <class T>
struct ackKindOf<push_ack_out<T>> { static constexpr ackKind value = ACK_PUSH; };
template <class T>
struct ackKindOf<push_ack_in<T>> { static constexpr ackKind value = ACK_PUSH; };
template <>
struct ackKindOf<notify_ack_out<>> { static constexpr ackKind value = ACK_NOTIFY; };
template <>
struct ackKindOf<notify_ack_in<>> { static constexpr ackKind value = ACK_NOTIFY; };
template <class T, class U>
struct ackKindOf<req_ack_out<T, U>> { static constexpr ackKind value = ACK_REQ; };
template <class T, class U>
struct ackKindOf<req_ack_in<T, U>> { static constexpr ackKind value = ACK_REQ; };
template <class T>
struct ackKindOf<pop_ack_out<T>> { static constexpr ackKind value = ACK_POP; };
template <class T>
struct ackKindOf<pop_ack_in<T>> { static constexpr ackKind value = ACK_POP; };

// Sends a request and returns its answer; push_ack and notify_ack have none.
template <class T>
std::optional<T> ackSend(push_ack_out<T> &out, const T &v)
{
    out->push(v);
    return std::nullopt;
}

inline std::optional<bool> ackSend(notify_ack_out<> &out, const bool &)
{
    out->notify();
    return std::nullopt;
}

template <class T>
std::optional<T> ackSend(req_ack_out<T, T> &out, const T &v)
{
    T r;
    out->req(v, r);
    return r;
}

template <class T>
std::optional<T> ackSend(pop_ack_out<T> &out, const T &)
{
    T r;
    out->pop(r);
    return r;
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
void ackTake(req_ack_in<T, T> &in, T &v)
{
    in->reqReceive(v);
}

template <class T>
void ackTake(pop_ack_in<T> &in, T &)
{
    in->popReceive();
}

// Completes the request just taken; a has the answer for a type with one.
template <class T>
void ackAnswer(push_ack_in<T> &in, const T &)
{
    in->ack();
}

inline void ackAnswer(notify_ack_in<> &in, const bool &)
{
    in->ack();
}

template <class T>
void ackAnswer(req_ack_in<T, T> &in, const T &a)
{
    in->ack(a);
}

template <class T>
void ackAnswer(pop_ack_in<T> &in, const T &a)
{
    in->ack(a);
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

// The answer a completer gives request k with data v: v inverted on req_ack,
// payload k on pop_ack, and v itself, unused, on the other kinds.
template <ackKind KIND, class T>
T ackAnswerOf(const config &cfg, unsigned stream, uint64_t k, const T &v)
{
    if constexpr (KIND == ACK_REQ) {
        return invert(v);
    } else if constexpr (KIND == ACK_POP) {
        return ackPayload<T>(cfg, stream, k);
    } else {
        return v;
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
    bool empty_ = false;
    uint64_t waitAt_ = 0;
    sc_event offered_;
    uint64_t k_ = 0;

    ackReader(IN &in, bool pollLane, bool faults, const config &cfg)
        : in_(in), clk_(bfmClocks::of(in.get_interface())), waitAt_(cfg.faultAt)
    {
        if (clk_ != nullptr) {
            poll_ = pollLane && plusargSet("sc_poll");
            ackWait_ = faults && plusargSet("sc_ack_wait");
            empty_ = plusargSet("sc_empty");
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
        if (empty_) {
            static constexpr unsigned clocks[] = {0, 1, 5};
            for (unsigned i = 0; i < clocks[k_ % 3]; i++) {
                wait(clk_->posedge_event());
            }
        }
        k_++;
    }

    void ack(const T &a) { ackAnswer(in_, a); }
};

// Sends the lane's requests in order and checks each answer: a req_ack
// request's data inverted, the payload of the pop's index on pop_ack. A send
// into a BFM must return at a point the BFM may return it, in a clock the RTL
// relay acks. Only the first bad return and the first bad answer are
// reported. Returns true when every send passed. Under --delay the request
// waits out the delay before it reaches the pins, and the return is checked
// as in any delayed run: the dst BFM completes the call at a sample point,
// since the ack() it makes for the RTL takes no delay.
template <class T, class OUT>
bool ackSendLane(logBlock &log, const config &cfg, OUT &out, unsigned stream, bool faults, const std::string &label)
{
    // A pop carries no payload to skip; pop_ack's payload faults are in the
    // receiver.
    const bool skip = faults && ackKindOf<OUT>::value != ACK_POP && plusargSet("bad_skip");
    const uint64_t sends = cfg.n + (faults && plusargSet("bad_extra") ? 1 : 0);
    const auto clock = benchClock::of(out.get_interface());
    ackFirstClock first{clock.get()};
    uint64_t from = 0;
    const auto accepts = ackRelayAccepts(cfg, stream, from);
    bool pass = true;
    bool answersOk = true;
    uint64_t calls = 0;
    for (uint64_t k = 0; k < sends; k++) {
        if (skip && k == cfg.faultAt) {
            continue;
        }
        const sc_time called = sc_time_stamp();
        from = first.atCall();
        const T v = ackPayload<T>(cfg, stream, k);
        const std::optional<T> r = ackSend(out, v);
        first.returned();
        if (pass) {
            pass = checkReturn(log, cfg, clock.get(), called, label, accepts);
        }
        ackCheckAnswer<OUT>(log, cfg, stream, calls, v, r, label, answersOk);
        calls++;
    }
    return pass && answersOk;
}

// Checks the answer r to request k with data v, as ackSendLane() does. ok
// goes false at the first bad answer, and only that one is reported.
template <class OUT, class T>
void ackCheckAnswer(logBlock &log, const config &cfg, unsigned stream, uint64_t k, const T &v,
                    const std::optional<T> &r, const std::string &label, bool &ok)
{
    if (!r || !ok) {
        return;
    }
    const T exp = ackAnswerOf<ackKindOf<OUT>::value>(cfg, stream, k, v);
    if (!(*r == exp)) {
        benchError(log, std::format("{} transfer {} answer is {}, expected {}", label, k, ackPrt(*r), ackPrt(exp)));
        ok = false;
    }
}

// Sends two lanes from one thread, the second in the time step the first
// returns, as a model that sends twice per input does (G18, and the R13
// control). Checks each answer. Returns true when every answer passed.
template <class T, class U, class OUT1, class OUT2>
bool ackSendPair(logBlock &log, const config &cfg, OUT1 &out1, unsigned stream1, const std::string &label1,
                 OUT2 &out2, unsigned stream2, const std::string &label2)
{
    bool ok1 = true;
    bool ok2 = true;
    for (uint64_t k = 0; k < cfg.n; k++) {
        const T v1 = ackPayload<T>(cfg, stream1, k);
        ackCheckAnswer<OUT1>(log, cfg, stream1, k, v1, ackSend(out1, v1), label1, ok1);
        const U v2 = ackPayload<U>(cfg, stream2, k);
        ackCheckAnswer<OUT2>(log, cfg, stream2, k, v2, ackSend(out2, v2), label2, ok2);
    }
    return ok1 && ok2;
}

// Forwards the lane for ever: takes a request, sends it on, and acks it with
// the answer the send got once the send returns. Each send is checked as
// ackSendLane() checks its return, against the RTL receiver's pattern.
// pollLane marks the lane +sc_poll reads.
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
        const std::optional<T> r = ackSend(out, v);
        first.returned();
        if (pass) {
            pass = checkReturn(log, cfg, clock.get(), called, label, accepts);
        }
        reader.ack(r.value_or(v));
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
        reader1.ack(ackSend(out1, v1).value_or(v1));
        reader2.take(v2);
        reader2.ack(ackSend(out2, v2).value_or(v2));
    }
}

// Takes the lane's n requests, answers each, checks each against the
// generator, and hands the result to finished. A req_ack answer is the
// request's data inverted and a pop_ack answer is payload k; a pop carries
// nothing to check. It then keeps taking, and any further request is an
// error. Only the first mismatch of a lane is reported. pollLane marks the
// lane +sc_poll reads. On the faults lane, +bad_answer gives transfer n/2 a
// wrong answer: the request's data itself, or payload n/2+1.
template <class T, class IN>
void ackRcvLane(logBlock &log, const config &cfg, IN &in, unsigned stream, bool pollLane, bool faults,
                const std::string &label, const std::function<void(bool)> &finished)
{
    constexpr ackKind kind = ackKindOf<IN>::value;
    const bool badAnswer = faults && plusargSet("bad_answer");
    ackReader<T, IN> reader(in, pollLane, false, cfg);
    bool pass = true;
    T v{};
    for (uint64_t k = 0; k < cfg.n; k++) {
        reader.take(v);
        if (badAnswer && k == cfg.faultAt) {
            reader.ack(kind == ACK_REQ ? v : ackPayload<T>(cfg, stream, k + 1));
        } else {
            reader.ack(ackAnswerOf<kind>(cfg, stream, k, v));
        }
        if constexpr (kind == ACK_POP) {
            log.logPrint([&]() { return std::format("XFER {} {}", label, k); }, LOG_DEBUG);
            continue;
        }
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
        reader.ack(ackAnswerOf<kind>(cfg, stream, k, v));
        if constexpr (kind == ACK_POP) {
            benchError(log, std::format("{} transfer {} beyond the {} expected", label, k, cfg.n));
        } else {
            benchError(log, std::format("{} transfer {} beyond the {} expected: {}", label, k, cfg.n, ackPrt(v)));
        }
    }
}

} // namespace bfmBench

#endif // ACKLANES_H_
