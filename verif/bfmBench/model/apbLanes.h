#ifndef APBLANES_H_
#define APBLANES_H_

// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// One lane of the apb bench's model sender, relay and completer, as
// rtl/apbLanes.sv: transfer k of a lane is pair k/2, an even k writes payload
// k/2 to addressOf(k/2) and the odd k after it reads it back. An address with
// its top bit set is in the PSLVERR range, where the completer stores nothing
// and returns 0. The models run in zero time, and every timing pattern comes
// from the RTL.
// Some plusargs change how a model uses a port that a BFM serves, and only
// such a port, so a model-to-model channel never changes:
//   +sc_posted    the sender posts its writes with request(), so a write
//                 returns at once and only the next request waits (AP7)
//   +sc_slow      the completer, or the relay where a BFM serves its input,
//                 waits 0, 1 and 3 clocks in turn before it completes each
//                 transfer (AP6)
//   +sc_ack_wait  the completer, or the relay where a BFM serves its input,
//                 waits two clocks before it completes lane B's transfer n/2,
//                 the window in which the R3 misuse control breaks the
//                 transfer (AP10)
//   +sc_poll      the relay and completer read lane A only while isActive()
//                 is true (G11)
//   +sc_pair      the sender, or the relay where a BFM serves its output,
//                 runs lane B's and then lane A's next transfer from one
//                 thread (G18, R13)
// Faults on lane B: +bad_extra makes the model sender send n+1 transfers;
// +bad_answer makes the model completer flip bit 0 of read n/2+1 (G17).
// Include after bfmBenchShared.h.

namespace bfmBench {

// apbAddrOf() in rtl/apbLanes.sv.
template <class ADDR>
ADDR apbAddressOf(unsigned stream, uint64_t j)
{
    constexpr unsigned aw = ADDR::_bitWidth;
    uint64_t a = ((j * 5 + stream) % bfmBench_apb_ns::AP_WORDS) << 2;
    if (j % 8 == 5) {
        a |= 1ull << (aw - 1);
    }
    ADDR r;
    r.address = a;
    return r;
}

template <class ADDR>
bool apbIsErr(const ADDR &a)
{
    return (uint64_t(a.address) >> (ADDR::_bitWidth - 1)) & 1;
}

template <class DATA>
std::string apbPrt(const DATA &d)
{
    return std::format("{:x}", uint64_t(d.data));
}

// The read data of an answer that carries none: a write's or an error's.
template <class DATA>
DATA apbNoData()
{
    DATA d;
    d.data = 0;
    return d;
}

// Sends one lane's transfers in order and checks each response. A request a
// dst BFM completes must return at a point the BFM may return it; a posted
// write returns at once and is not checked. Only the first bad return and the
// first bad response are reported. send() makes transfer k; pass() is true
// when every transfer passed.
template <class ADDR, class DATA, class OUT>
struct apbSender {
    logBlock &log_;
    const config &cfg_;
    OUT &out_;
    const unsigned stream_;
    const std::string label_;
    const uint64_t sends_;
    const std::shared_ptr<benchClock> clock_;
    const bool posted_;
    bool returnsOk_ = true;
    bool ok_ = true;

    apbSender(logBlock &log, const config &cfg, OUT &out, unsigned stream, bool faults, const std::string &label)
        : log_(log), cfg_(cfg), out_(out), stream_(stream), label_(label),
          sends_(cfg.n + (faults && plusargSet("bad_extra") ? 1 : 0)), clock_(benchClock::of(out.get_interface())),
          posted_(clock_ != nullptr && plusargSet("sc_posted"))
    {
    }

    void send(uint64_t k)
    {
        const uint64_t j = k / 2;
        const bool isWrite = k % 2 == 0;
        const ADDR a = apbAddressOf<ADDR>(stream_, j);
        const DATA exp = payload<DATA>(cfg_.seed, stream_, 0, j);
        DATA d = isWrite ? exp : DATA{};
        const sc_time called = sc_time_stamp();
        if (posted_ && isWrite) {
            out_->request(true, a, d);
            return;
        }
        const bool slverr = out_->requestWithResponse(isWrite, a, d);
        if (returnsOk_ && !cfg_.delayed) {
            returnsOk_ = checkReturn(log_, cfg_, clock_.get(), called, label_, {});
        }
        if (!ok_) {
            return;
        }
        if (slverr != apbIsErr(a)) {
            benchError(log_, std::format("{} transfer {} PSLVERR is {}, expected {}", label_, k, slverr, apbIsErr(a)));
            ok_ = false;
        } else if (!isWrite && !slverr && !(d == exp)) {
            benchError(log_, std::format("{} transfer {} read {}, expected {}", label_, k, apbPrt(d), apbPrt(exp)));
            ok_ = false;
        }
    }

    bool pass() const { return returnsOk_ && ok_; }
};

template <class ADDR, class DATA, class OUT>
bool apbSendLane(logBlock &log, const config &cfg, OUT &out, unsigned stream, bool faults, const std::string &label)
{
    apbSender<ADDR, DATA, OUT> s(log, cfg, out, stream, faults, label);
    for (uint64_t k = 0; k < s.sends_; k++) {
        s.send(k);
    }
    return s.pass();
}

// +sc_pair: lane B's and then lane A's transfer k from one thread.
template <class ADDRB, class DATAB, class ADDRA, class DATAA, class OUTB, class OUTA>
bool apbSendPair(logBlock &log, const config &cfg, OUTB &outB, unsigned streamB, const std::string &labelB, OUTA &outA,
                 unsigned streamA, const std::string &labelA)
{
    apbSender<ADDRB, DATAB, OUTB> b(log, cfg, outB, streamB, true, labelB);
    apbSender<ADDRA, DATAA, OUTA> a(log, cfg, outA, streamA, false, labelA);
    for (uint64_t k = 0; k < std::max(b.sends_, a.sends_); k++) {
        if (k < b.sends_) {
            b.send(k);
        }
        if (k < a.sends_) {
            a.send(k);
        }
    }
    return b.pass() && a.pass();
}

// Forwards one lane: forward() takes a transfer, sends it on with
// requestWithResponse(), and completes it with the response the send got.
// pollLane marks the lane +sc_poll reads.
template <class ADDR, class DATA, class IN, class OUT>
struct apbRelayer {
    logBlock &log_;
    const config &cfg_;
    IN &in_;
    OUT &out_;
    const std::string label_;
    const std::shared_ptr<benchClock> clock_;
    const sc_in<bool> *clk_;
    const bool slow_;
    const bool ackWait_;
    benchPoll<IN> poll_;
    bool returnsOk_ = true;
    uint64_t k_ = 0;

    apbRelayer(logBlock &log, const config &cfg, IN &in, OUT &out, bool faults, bool pollLane, const std::string &label)
        : log_(log), cfg_(cfg), in_(in), out_(out), label_(label), clock_(benchClock::of(out.get_interface())),
          clk_(bfmClocks::of(in.get_interface())), slow_(clk_ != nullptr && plusargSet("sc_slow")),
          ackWait_(clk_ != nullptr && faults && plusargSet("sc_ack_wait")), poll_(in, pollLane)
    {
    }

    void forward()
    {
        bool isWrite;
        ADDR a;
        DATA d;
        poll_.wait();
        in_->reqReceive(isWrite, a, d);
        const sc_time called = sc_time_stamp();
        const bool slverr = out_->requestWithResponse(isWrite, a, d);
        if (returnsOk_ && !cfg_.delayed) {
            returnsOk_ = checkReturn(log_, cfg_, clock_.get(), called, label_, {});
        }
        if (slow_) {
            static constexpr unsigned clocks[] = {0, 1, 3};
            for (unsigned i = 0; i < clocks[k_ % 3]; i++) {
                wait(clk_->posedge_event());
            }
        }
        if (ackWait_ && k_ == cfg_.faultAt) {
            wait(clk_->posedge_event());
            wait(clk_->posedge_event());
        }
        in_->complete(d, slverr);
        k_++;
    }
};

// Forwards the lane for ever.
template <class ADDR, class DATA, class IN, class OUT>
void apbRelayLane(logBlock &log, const config &cfg, IN &in, OUT &out, bool faults, bool pollLane, const std::string &label)
{
    apbRelayer<ADDR, DATA, IN, OUT> r(log, cfg, in, out, faults, pollLane, label);
    while (true) {
        r.forward();
    }
}

// +sc_pair: forwards lane B's and then lane A's next transfer from one thread.
template <class ADDRB, class DATAB, class ADDRA, class DATAA, class INB, class OUTB, class INA, class OUTA>
void apbRelayPair(logBlock &log, const config &cfg, INB &inB, OUTB &outB, const std::string &labelB, INA &inA, OUTA &outA,
                  const std::string &labelA)
{
    apbRelayer<ADDRB, DATAB, INB, OUTB> b(log, cfg, inB, outB, true, false, labelB);
    apbRelayer<ADDRA, DATAA, INA, OUTA> a(log, cfg, inA, outA, false, false, labelA);
    while (true) {
        b.forward();
        a.forward();
    }
}

// Completes the lane's n transfers, checks each against the generator, keeps
// the written words, and hands the result to finished. It then keeps taking,
// and any further transfer is an error. Only the first mismatch is reported.
// pollLane marks the lane +sc_poll reads.
template <class ADDR, class DATA, class IN>
void apbRcvLane(logBlock &log, const config &cfg, IN &in, unsigned stream, bool faults, bool pollLane,
                const std::string &label, const std::function<void(bool)> &finished)
{
    benchPoll<IN> poll(in, pollLane);
    const sc_in<bool> *clk = bfmClocks::of(in.get_interface());
    const bool slow = clk != nullptr && plusargSet("sc_slow");
    const bool ackWait = clk != nullptr && faults && plusargSet("sc_ack_wait");
    const bool badAnswer = faults && plusargSet("bad_answer");
    std::array<DATA, bfmBench_apb_ns::AP_WORDS> mem;
    mem.fill(apbNoData<DATA>());
    bool pass = true;
    for (uint64_t k = 0;; k++) {
        bool isWrite;
        ADDR a;
        DATA d;
        poll.wait();
        in->reqReceive(isWrite, a, d);
        const unsigned word = (uint64_t(a.address) >> 2) % bfmBench_apb_ns::AP_WORDS;
        const bool err = apbIsErr(a);
        if (k >= cfg.n) {
            benchError(log, std::format("{} transfer {} beyond the {} expected", label, k, cfg.n));
        } else if (pass) {
            const uint64_t j = k / 2;
            const ADDR expA = apbAddressOf<ADDR>(stream, j);
            const DATA expD = payload<DATA>(cfg.seed, stream, 0, j);
            if (isWrite != (k % 2 == 0) || !(a == expA) || (isWrite && !(d == expD))) {
                benchError(log, std::format("{} transfer {} is {} {:x} {}, expected {} {:x} {}", label, k, isWrite ? "w" : "r",
                                            uint64_t(a.address), isWrite ? apbPrt(d) : "-", k % 2 == 0 ? "w" : "r",
                                            uint64_t(expA.address), k % 2 == 0 ? apbPrt(expD) : "-"));
                pass = false;
            }
        }
        log.logPrint([&]() { return std::format("XFER {} {} {} {:x}", label, k, isWrite ? "w" : "r", uint64_t(a.address)); },
                     LOG_DEBUG);
        if (isWrite && !err) {
            mem[word] = d;
        }
        DATA r = (!isWrite && !err) ? mem[word] : apbNoData<DATA>();
        if (badAnswer && k == cfg.faultAt + 1) {
            r.data = r.data ^ 1;
        }
        if (slow) {
            static constexpr unsigned clocks[] = {0, 1, 3};
            for (unsigned i = 0; i < clocks[k % 3]; i++) {
                wait(clk->posedge_event());
            }
        }
        if (ackWait && k == cfg.faultAt) {
            wait(clk->posedge_event());
            wait(clk->posedge_event());
        }
        in->complete(r, err);
        if (k + 1 == cfg.n) {
            finished(pass);
        }
    }
}

} // namespace bfmBench

#endif // APBLANES_H_
