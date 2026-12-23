#ifndef AXILANES_H_
#define AXILANES_H_

// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// One lane of the axi_read and axi_write benches' model sender, relay and
// completer, as rtl/axiLanes.sv: burst k follows axiBurstOf(k), beat j of
// burst k carries payload (k << 9) | j, a write beat's strobes are random
// within the burst's size, and the two top address bits give the response.
// Lane B binds USER: AxUSER and BUSER are k, RUSER and WUSER are k + j, each
// cut to its width. IDs alternate 0 and 1, and each ID's bursts complete in
// order. The models run in zero time, and every timing pattern comes from the
// RTL. Every port runs in cycle mode, one beat per call, as the BFMs set
// their channels, so a model-to-model channel carries the same calls.
// At most AXI_MAX_OUT bursts of a sender are outstanding, and the read
// completer queues four, as the RTL does. With +reorder the read completer
// answers the newest queued burst whose ID has no older burst queued (AR2).
// Fault on lane B: +bad_extra makes the model sender send n+1 bursts.
// Where a BFM serves the port:
//   +sc_poll   the relay and completer read lane A's address channel only
//              while isActive() is true (G11)
//   +sc_pair   the read sender sends lane B's and lane A's ARs from one
//              thread, B first; the write sender sends each burst's AW and
//              then its W beats from one thread; the relays forward the same
//              way (G18, R13)
//   +sc_aw_stall  the write relay does not read lane B's AW n/2 until the
//              BFM offers it, so the BFM refuses that AW at an edge (R3
//              misuse)
// Include after bfmBenchShared.h.

namespace bfmBench {

constexpr uint64_t AXI_MAX_OUT = 16;

struct axiBurst {
    unsigned id;
    unsigned len;
    unsigned size;
    unsigned burst;
    uint64_t addr;
    unsigned resp;
};

// axiBurstOf() in rtl/axiLanes.sv.
inline axiBurst axiBurstOf(uint64_t k, unsigned aw, unsigned dw, bool single, unsigned fixed = 0)
{
    const unsigned full = std::countr_zero(dw / 8);
    const uint64_t tbl = k % 12;
    const uint64_t r7 = k % 7;
    axiBurst b{unsigned(k % 2), 0, full, AXIBURST_INCR, (k & 0xffffffffull) << 12, 0};
    unsigned beats = 1;
    if (fixed != 0) {
        beats = fixed;
    } else if (!single) {
        switch (tbl) {
        case 1: beats = 2; break;
        case 2: beats = 16; break;
        case 3: beats = 1; b.burst = AXIBURST_FIXED; break;
        case 4: beats = 4; b.burst = AXIBURST_FIXED; break;
        case 5: beats = 16; b.burst = AXIBURST_FIXED; break;
        case 6: beats = 2; b.burst = AXIBURST_WRAP; break;
        case 7: beats = 4; b.burst = AXIBURST_WRAP; break;
        case 8: beats = 8; b.burst = AXIBURST_WRAP; break;
        case 9: beats = 16; b.burst = AXIBURST_WRAP; break;
        case 10: beats = 4; b.size = full - 1; break;
        case 11: beats = 256; break;
        default: break;
        }
    }
    b.len = beats - 1;
    if (b.burst == AXIBURST_WRAP) {
        b.addr += 1ull << full;
    } else if (fixed == 0 && !single && tbl == 10) {
        b.addr += 1;
    }
    b.resp = r7 == 3 ? AXIRESP_SLVERR : r7 == 5 ? AXIRESP_DECERR : AXIRESP_OKAY;
    b.addr = (b.addr & ~(3ull << (aw - 2))) | (uint64_t(b.resp) << (aw - 2));
    if (aw < 64) {
        b.addr &= (1ull << aw) - 1;
    }
    return b;
}

inline uint64_t axiBeatIdx(uint64_t k, unsigned j)
{
    return (k << 9) | j;
}

// A structure whose packed form is one word, set from v cut to its width.
template <class T>
T axiField(uint64_t v)
{
    if (T::_bitWidth < 64) {
        v &= (1ull << T::_bitWidth) - 1;
    }
    T r;
    r.unpack(typename T::_packedSt(v));
    return r;
}

// Beat j of burst k's write strobes: random within the burst's size.
template <class S>
S axiStrbOf(uint64_t seed, unsigned stream, uint64_t k, unsigned j, const axiBurst &b, unsigned dw)
{
    uint64_t r = mix(seed ^ 0x0000007374726200ull ^ (uint64_t(stream) << 56) ^ axiBeatIdx(k, j));
    if (b.size != unsigned(std::countr_zero(dw / 8))) {
        r &= (1ull << (1u << b.size)) - 1;
    }
    return axiField<S>(r);
}

// Sends one lane's read bursts, at most AXI_MAX_OUT outstanding, and checks
// every R beat against the oldest outstanding burst of its RID. Only the first
// bad return and the first bad beat are reported. send() issues burst k's AR;
// finish() waits for every burst and returns true when each passed.
template <class A, class D, class ARU, class RU, class ID, unsigned IDW>
struct axiRdSender {
    static constexpr unsigned aw = A::_bitWidth;
    static constexpr unsigned dw = D::_bitWidth;
    struct state {
        uint64_t done = 0;
        sc_event retired;
        bool pass = true;
    };
    logBlock &log_;
    const config &cfg_;
    axi_read_out<A, D, ARU, RU, ID, IDW> &out_;
    const std::string label_;
    uint64_t sends_;
    bool single_;
    std::shared_ptr<benchClock> clock_;
    std::shared_ptr<state> st_ = std::make_shared<state>();
    bool returnsOk_ = true;

    // The model declares its port per beat in end_of_elaboration(). Call
    // start() before the first send().
    axiRdSender(logBlock &log, const config &cfg, axi_read_out<A, D, ARU, RU, ID, IDW> &out, bool faults,
                const std::string &label)
        : log_(log), cfg_(cfg), out_(out), label_(label),
          sends_(cfg.n + (faults && plusargSet("bad_extra") ? 1 : 0)), single_(plusargSet("axi_single"))
    {
    }

    void start(unsigned stream)
    {
        clock_ = benchClock::of(out_.get_interface());
        receive(stream);
    }

    uint64_t sends() const { return sends_; }

    void send(uint64_t k)
    {
        while (k - st_->done >= AXI_MAX_OUT) {
            wait(st_->retired);
        }
        const axiBurst b = axiBurstOf(k, aw, dw, single_);
        axiReadAddressSt<A, ARU, ID, IDW> a;
        a.arid = ID(b.id);
        a.araddr = axiField<A>(b.addr);
        a.arlen = uint8_t(b.len);
        a.arsize = _axiSizeT(b.size);
        a.arburst = _axiBurstT(b.burst);
        if constexpr (hasOptionalPayload<ARU>) {
            a.user = axiField<ARU>(k);
        }
        const sc_time called = sc_time_stamp();
        out_->sendAddr(a);
        if (returnsOk_ && !cfg_.delayed) {
            returnsOk_ = checkReturn(log_, cfg_, clock_.get(), called, label_ + " AR", {});
        }
    }

    bool finish()
    {
        while (st_->done < sends_) {
            wait(st_->retired);
        }
        return returnsOk_ && st_->pass;
    }

    void receive(unsigned stream)
    {
        auto st = st_;
        sc_spawn([&log = log_, &cfg = cfg_, &out = out_, st, stream, sends = sends_, single = single_, label = label_]() {
        uint64_t nextK[2] = {0, 1};
        unsigned beat[2] = {0, 0};
        while (true) {
            axiReadRespSt<D, RU, ID, IDW> r;
            out->receiveDataCycle(r);
            const unsigned id = unsigned(r.rid) & 1;
            const uint64_t k = nextK[id];
            const unsigned j = beat[id];
            const axiBurst b = axiBurstOf(k, aw, dw, single);
            if (st->pass) {
                const D exp = payload<D>(cfg.seed, stream, 0, axiBeatIdx(k, j));
                std::string bad;
                if (k >= sends) {
                    bad = std::format("burst {} beyond the {} sent", k, sends);
                } else if (!(r.rdata == exp)) {
                    bad = std::format("burst {} beat {} RDATA {}, expected {}", k, j, r.rdata.prt(), exp.prt());
                } else if (unsigned(r.rresp) != b.resp) {
                    bad = std::format("burst {} beat {} RRESP {}, expected {}", k, j, unsigned(r.rresp), b.resp);
                } else if (r.rlast != (j == b.len)) {
                    bad = std::format("burst {} beat {} RLAST {}", k, j, r.rlast);
                } else if constexpr (hasOptionalPayload<RU>) {
                    if (!(r.user == axiField<RU>(k + j))) {
                        bad = std::format("burst {} beat {} RUSER {}, expected {}", k, j, r.user.prt(),
                                          axiField<RU>(k + j).prt());
                    }
                }
                if (!bad.empty()) {
                    benchError(log, std::format("{} {}", label, bad));
                    st->pass = false;
                }
            }
            if (r.rlast) {
                nextK[id] = k + 2;
                beat[id] = 0;
                st->done++;
                st->retired.notify();
            } else {
                beat[id] = j + 1;
            }
        }
        });
    }
};

template <class A, class D, class ARU, class RU, class ID, unsigned IDW>
bool axiRdSendLane(logBlock &log, const config &cfg, axi_read_out<A, D, ARU, RU, ID, IDW> &out, unsigned stream,
                   bool faults, const std::string &label)
{
    axiRdSender<A, D, ARU, RU, ID, IDW> s(log, cfg, out, faults, label);
    s.start(stream);
    wait(SC_ZERO_TIME);
    for (uint64_t k = 0; k < s.sends(); k++) {
        s.send(k);
    }
    return s.finish();
}

// +sc_pair: lane B's and lane A's ARs from one thread, B first. Each lane
// keeps its own R thread and checks.
template <class AB, class DB, class ARUB, class RUB, class IDB, unsigned IDWB, class AA, class DA, class ARUA, class RUA,
          class IDA, unsigned IDWA>
bool axiRdSendPair(logBlock &log, const config &cfg, axi_read_out<AB, DB, ARUB, RUB, IDB, IDWB> &outB, unsigned streamB,
                   const std::string &labelB, axi_read_out<AA, DA, ARUA, RUA, IDA, IDWA> &outA, unsigned streamA,
                   const std::string &labelA)
{
    axiRdSender<AB, DB, ARUB, RUB, IDB, IDWB> b(log, cfg, outB, true, labelB);
    axiRdSender<AA, DA, ARUA, RUA, IDA, IDWA> a(log, cfg, outA, false, labelA);
    b.start(streamB);
    a.start(streamA);
    wait(SC_ZERO_TIME);
    for (uint64_t k = 0; k < std::max(b.sends(), a.sends()); k++) {
        if (k < b.sends()) {
            b.send(k);
        }
        if (k < a.sends()) {
            a.send(k);
        }
    }
    const bool passB = b.finish();
    return a.finish() && passB;
}

// Forwards a lane's R beats for ever, in a thread of its own. The model
// declares both ports per beat in end_of_elaboration().
template <class A, class D, class ARU, class RU, class ID, unsigned IDW>
void axiRdForwardR(axi_read_in<A, D, ARU, RU, ID, IDW> &in, axi_read_out<A, D, ARU, RU, ID, IDW> &out)
{
    sc_spawn([&in, &out]() {
        while (true) {
            axiReadRespSt<D, RU, ID, IDW> r;
            out->receiveDataCycle(r);
            in->sendDataCycle(r);
        }
    });
}

// Forwards the lane for ever, one thread per channel. pollLane marks the lane
// +sc_poll reads.
template <class A, class D, class ARU, class RU, class ID, unsigned IDW>
void axiRdRelayLane(axi_read_in<A, D, ARU, RU, ID, IDW> &in, axi_read_out<A, D, ARU, RU, ID, IDW> &out, bool pollLane)
{
    axiRdForwardR(in, out);
    benchPoll poll(in, pollLane);
    while (true) {
        axiReadAddressSt<A, ARU, ID, IDW> a;
        poll.wait();
        in->receiveAddr(a);
        out->sendAddr(a);
    }
}

// +sc_pair: forwards lane B's and then lane A's next AR from one thread. Each
// lane keeps its own R thread.
template <class AB, class DB, class ARUB, class RUB, class IDB, unsigned IDWB, class AA, class DA, class ARUA, class RUA,
          class IDA, unsigned IDWA>
void axiRdRelayPair(axi_read_in<AB, DB, ARUB, RUB, IDB, IDWB> &inB, axi_read_out<AB, DB, ARUB, RUB, IDB, IDWB> &outB,
                    axi_read_in<AA, DA, ARUA, RUA, IDA, IDWA> &inA, axi_read_out<AA, DA, ARUA, RUA, IDA, IDWA> &outA)
{
    axiRdForwardR(inB, outB);
    axiRdForwardR(inA, outA);
    while (true) {
        axiReadAddressSt<AB, ARUB, IDB, IDWB> b;
        inB->receiveAddr(b);
        outB->sendAddr(b);
        axiReadAddressSt<AA, ARUA, IDA, IDWA> a;
        inA->receiveAddr(a);
        outA->sendAddr(a);
    }
}

// Completes the lane's read bursts: checks each AR against axiBurstOf, n of
// them and none after, queues up to four, and answers each with its beats.
// Hands the result to finished once the n-th burst's last beat is sent.
// pollLane marks the lane +sc_poll reads.
template <class A, class D, class ARU, class RU, class ID, unsigned IDW>
void axiRdRcvLane(logBlock &log, const config &cfg, axi_read_in<A, D, ARU, RU, ID, IDW> &in, unsigned stream,
                  bool pollLane, const std::string &label, const std::function<void(bool)> &finished)
{
    constexpr unsigned aw = A::_bitWidth;
    constexpr unsigned dw = D::_bitWidth;
    const bool single = plusargSet("axi_single");
    const bool reorder = plusargSet("reorder");
    struct state {
        std::deque<uint64_t> q;
        sc_event changed;
        bool pass = true;
    };
    auto st = std::make_shared<state>();
    sc_spawn([&cfg, &in, st, stream, single, reorder, finished]() {
        uint64_t sent = 0;
        while (true) {
            while (st->q.empty()) {
                wait(st->changed);
            }
            // choose() in rtl/axiLanes.sv.
            size_t pick = 0;
            if (reorder) {
                for (size_t i = 0; i < st->q.size(); i++) {
                    bool clash = false;
                    for (size_t m = 0; m < i; m++) {
                        clash = clash || st->q[m] % 2 == st->q[i] % 2;
                    }
                    if (!clash) {
                        pick = i;
                    }
                }
            }
            const uint64_t k = st->q[pick];
            st->q.erase(st->q.begin() + pick);
            st->changed.notify();
            const axiBurst b = axiBurstOf(k, aw, dw, single);
            for (unsigned j = 0; j <= b.len; j++) {
                axiReadRespSt<D, RU, ID, IDW> r;
                r.rid = ID(b.id);
                r.rdata = payload<D>(cfg.seed, stream, 0, axiBeatIdx(k, j));
                r.rresp = _axiResponseT(b.resp);
                r.rlast = j == b.len;
                if constexpr (hasOptionalPayload<RU>) {
                    r.user = axiField<RU>(k + j);
                }
                in->sendDataCycle(r);
            }
            if (++sent == cfg.n) {
                finished(st->pass);
            }
        }
    });
    benchPoll poll(in, pollLane);
    for (uint64_t k = 0;; k++) {
        while (st->q.size() >= 4) {
            wait(st->changed);
        }
        axiReadAddressSt<A, ARU, ID, IDW> a;
        poll.wait();
        in->receiveAddr(a);
        const axiBurst b = axiBurstOf(k, aw, dw, single);
        bool ok = unsigned(a.arid) == b.id && uint64_t(a.araddr.addr) == b.addr && a.arlen == b.len
                  && unsigned(a.arsize) == b.size && unsigned(a.arburst) == b.burst;
        if constexpr (hasOptionalPayload<ARU>) {
            ok = ok && a.user == axiField<ARU>(k);
        }
        if (k >= cfg.n) {
            benchError(log, std::format("{} AR {} beyond the {} expected", label, k, cfg.n));
        } else if (st->pass && !ok) {
            benchError(log, std::format("{} AR {} is id {} addr {:x} len {} size {} burst {}, expected id {} addr {:x} "
                                        "len {} size {} burst {}", label, k, unsigned(a.arid), uint64_t(a.araddr.addr),
                                        unsigned(a.arlen), unsigned(a.arsize), unsigned(a.arburst), b.id, b.addr, b.len,
                                        b.size, b.burst));
            st->pass = false;
        }
        st->q.push_back(k);
        st->changed.notify();
    }
}

// Sends the lane's write bursts, AW and W each in their own thread, or under
// +sc_pair each burst's AW and then its W beats from one thread, at most
// AXI_MAX_OUT bursts ahead of the B responses, and checks every B
// against the oldest outstanding burst of its BID, which must have had its AW
// and last W calls return (AW3). Returns true when every burst passed.
template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW>
bool axiWrSendLane(logBlock &log, const config &cfg, axi_write_out<A, D, S, AWU, WU, BU, ID, IDW> &out, unsigned stream,
                   bool faults, const std::string &label)
{
    constexpr unsigned aw = A::_bitWidth;
    constexpr unsigned dw = D::_bitWidth;
    // The model declared its port per beat in end_of_elaboration(); the first
    // burst goes a delta after time 0, as every model's does.
    wait(SC_ZERO_TIME);
    const uint64_t sends = cfg.n + (faults && plusargSet("bad_extra") ? 1 : 0);
    const bool single = plusargSet("axi_single");
    const auto clock = benchClock::of(out.get_interface());
    struct state {
        uint64_t done = 0;
        uint64_t awSent = 0;
        uint64_t wSent = 0;
        sc_event retired;
        bool pass = true;
    };
    auto st = std::make_shared<state>();
    auto sendW = [&cfg, &out, st, stream, single](uint64_t k) {
        const axiBurst b = axiBurstOf(k, aw, dw, single);
        for (unsigned j = 0; j <= b.len; j++) {
            axiWriteDataSt<D, S, WU, ID, IDW> w;
            w.wid = ID(b.id);
            w.wdata = payload<D>(cfg.seed, stream, 0, axiBeatIdx(k, j));
            w.wstrb = axiStrbOf<S>(cfg.seed, stream, k, j, b, dw);
            w.wlast = j == b.len;
            if constexpr (hasOptionalPayload<WU>) {
                w.user = axiField<WU>(k + j);
            }
            out->sendDataCycle(w);
        }
        st->wSent = k + 1;
    };
    const bool pair = plusargSet("sc_pair");
    if (!pair) {
        sc_spawn([st, sends, sendW]() {
            for (uint64_t k = 0; k < sends; k++) {
                while (k - st->done >= AXI_MAX_OUT) {
                    wait(st->retired);
                }
                sendW(k);
            }
        });
    }
    sc_spawn([&log, &out, st, sends, single, label]() {
        uint64_t nextK[2] = {0, 1};
        while (true) {
            axiWriteRespSt<BU, ID, IDW> r;
            out->receiveRespCycle(r);
            const unsigned id = unsigned(r.bid) & 1;
            const uint64_t k = nextK[id];
            const axiBurst b = axiBurstOf(k, aw, dw, single);
            if (st->pass) {
                std::string bad;
                if (k >= sends) {
                    bad = std::format("B of burst {} beyond the {} sent", k, sends);
                } else if (k >= st->awSent || k >= st->wSent) {
                    bad = std::format("B of burst {} before its AW or its last W", k);
                } else if (unsigned(r.bresp) != b.resp) {
                    bad = std::format("burst {} BRESP {}, expected {}", k, unsigned(r.bresp), b.resp);
                } else if constexpr (hasOptionalPayload<BU>) {
                    if (!(r.user == axiField<BU>(k))) {
                        bad = std::format("burst {} BUSER {}, expected {}", k, r.user.prt(), axiField<BU>(k).prt());
                    }
                }
                if (!bad.empty()) {
                    benchError(log, std::format("{} {}", label, bad));
                    st->pass = false;
                }
            }
            nextK[id] = k + 2;
            st->done++;
            st->retired.notify();
        }
    });
    bool returnsOk = true;
    for (uint64_t k = 0; k < sends; k++) {
        while (k - st->done >= AXI_MAX_OUT) {
            wait(st->retired);
        }
        const axiBurst b = axiBurstOf(k, aw, dw, single);
        axiWriteAddressSt<A, AWU, ID, IDW> a;
        a.awid = ID(b.id);
        a.awaddr = axiField<A>(b.addr);
        a.awlen = uint8_t(b.len);
        a.awsize = _axiSizeT(b.size);
        a.awburst = _axiBurstT(b.burst);
        if constexpr (hasOptionalPayload<AWU>) {
            a.user = axiField<AWU>(k);
        }
        const sc_time called = sc_time_stamp();
        out->sendAddr(a);
        st->awSent = k + 1;
        if (returnsOk && !cfg.delayed) {
            returnsOk = checkReturn(log, cfg, clock.get(), called, label + " AW", {});
        }
        if (pair) {
            sendW(k);
        }
    }
    while (st->done < sends) {
        wait(st->retired);
    }
    return returnsOk && st->pass;
}

// Forwards the lane for ever: B in a thread of its own, and W in another, or
// under +sc_pair each burst's AW and then its W beats from one thread.
// pollLane marks the lane +sc_poll reads; stallCfg, the lane +sc_aw_stall
// stalls.
template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW>
void axiWrRelayLane(axi_write_in<A, D, S, AWU, WU, BU, ID, IDW> &in, axi_write_out<A, D, S, AWU, WU, BU, ID, IDW> &out,
                    bool pollLane, const config *stallCfg = nullptr)
{
    // The clock is looked up only for a +sc_aw_stall run: bfmClocks::of()
    // marks the clock as watched outside the BFMs, which keeps it from
    // sleeping.
    const bool awStallRun = stallCfg != nullptr && plusargSet("sc_aw_stall");
    const sc_in<bool> *clk = awStallRun ? bfmClocks::of(in.get_interface()) : nullptr;
    const bool awStall = awStallRun && clk != nullptr;
    const bool pair = plusargSet("sc_pair");
    auto forwardW = [&in, &out]() {
        axiWriteDataSt<D, S, WU, ID, IDW> w;
        in->receiveDataCycle(w);
        out->sendDataCycle(w);
        return w.wlast;
    };
    if (!pair) {
        sc_spawn([forwardW]() {
            while (true) {
                forwardW();
            }
        });
    }
    sc_spawn([&in, &out]() {
        while (true) {
            axiWriteRespSt<BU, ID, IDW> r;
            out->receiveRespCycle(r);
            in->sendRespCycle(r);
        }
    });
    benchPoll poll(in, pollLane);
    for (uint64_t k = 0;; k++) {
        axiWriteAddressSt<A, AWU, ID, IDW> a;
        poll.wait();
        // The relay stays out of receiveAddr() until the BFM offers AW k,
        // which it does only after an edge refused it.
        if (awStall && k == stallCfg->faultAt) {
            while (!in->isActive()) {
                wait(clk->posedge_event());
            }
        }
        in->receiveAddr(a);
        out->sendAddr(a);
        while (pair && !forwardW()) {
        }
    }
}

// Completes the lane's write bursts: checks each AW against axiBurstOf, n of
// them and none after, and each W beat's fields, strobes and WLAST, and sends
// burst k's B once both its AW and its last W have come. Hands the result to
// finished once the n-th B is sent. pollLane marks the lane +sc_poll reads.
template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW>
void axiWrRcvLane(logBlock &log, const config &cfg, axi_write_in<A, D, S, AWU, WU, BU, ID, IDW> &in, unsigned stream,
                  bool pollLane, const std::string &label, const std::function<void(bool)> &finished)
{
    constexpr unsigned aw = A::_bitWidth;
    constexpr unsigned dw = D::_bitWidth;
    const bool single = plusargSet("axi_single");
    struct state {
        uint64_t aws = 0;
        uint64_t ws = 0;
        sc_event changed;
        bool pass = true;
    };
    auto st = std::make_shared<state>();
    sc_spawn([&log, &cfg, &in, st, single, label, pollLane]() {
        benchPoll poll(in, pollLane);
        for (uint64_t k = 0;; k++) {
            axiWriteAddressSt<A, AWU, ID, IDW> a;
            poll.wait();
            in->receiveAddr(a);
            const axiBurst b = axiBurstOf(k, aw, dw, single);
            bool ok = unsigned(a.awid) == b.id && uint64_t(a.awaddr.addr) == b.addr && a.awlen == b.len
                      && unsigned(a.awsize) == b.size && unsigned(a.awburst) == b.burst;
            if constexpr (hasOptionalPayload<AWU>) {
                ok = ok && a.user == axiField<AWU>(k);
            }
            if (k >= cfg.n) {
                benchError(log, std::format("{} AW {} beyond the {} expected", label, k, cfg.n));
            } else if (st->pass && !ok) {
                benchError(log, std::format("{} AW {} is id {} addr {:x} len {} size {} burst {}, expected id {} "
                                            "addr {:x} len {} size {} burst {}", label, k, unsigned(a.awid),
                                            uint64_t(a.awaddr.addr), unsigned(a.awlen), unsigned(a.awsize),
                                            unsigned(a.awburst), b.id, b.addr, b.len, b.size, b.burst));
                st->pass = false;
            }
            st->aws++;
            st->changed.notify();
        }
    });
    sc_spawn([&log, &cfg, &in, st, stream, single, label]() {
        uint64_t k = 0;
        unsigned j = 0;
        while (true) {
            axiWriteDataSt<D, S, WU, ID, IDW> w;
            in->receiveDataCycle(w);
            const axiBurst b = axiBurstOf(k, aw, dw, single);
            if (st->pass && k < cfg.n) {
                const D exp = payload<D>(cfg.seed, stream, 0, axiBeatIdx(k, j));
                const S expS = axiStrbOf<S>(cfg.seed, stream, k, j, b, dw);
                std::string bad;
                if (unsigned(w.wid) != b.id) {
                    bad = std::format("burst {} beat {} WID {}, expected {}", k, j, unsigned(w.wid), b.id);
                } else if (!(w.wdata == exp)) {
                    bad = std::format("burst {} beat {} WDATA {}, expected {}", k, j, w.wdata.prt(), exp.prt());
                } else if (!(w.wstrb == expS)) {
                    bad = std::format("burst {} beat {} WSTRB {}, expected {}", k, j, w.wstrb.prt(), expS.prt());
                } else if (w.wlast != (j == b.len)) {
                    bad = std::format("burst {} beat {} WLAST {}", k, j, w.wlast);
                } else if constexpr (hasOptionalPayload<WU>) {
                    if (!(w.user == axiField<WU>(k + j))) {
                        bad = std::format("burst {} beat {} WUSER {}, expected {}", k, j, w.user.prt(),
                                          axiField<WU>(k + j).prt());
                    }
                }
                if (!bad.empty()) {
                    benchError(log, std::format("{} {}", label, bad));
                    st->pass = false;
                }
            }
            if (w.wlast) {
                k++;
                j = 0;
                st->ws++;
                st->changed.notify();
            } else {
                j++;
            }
        }
    });
    for (uint64_t k = 0;; k++) {
        while (st->aws <= k || st->ws <= k) {
            wait(st->changed);
        }
        const axiBurst b = axiBurstOf(k, aw, dw, single);
        axiWriteRespSt<BU, ID, IDW> r;
        r.bid = ID(b.id);
        r.bresp = _axiResponseT(b.resp);
        if constexpr (hasOptionalPayload<BU>) {
            r.user = axiField<BU>(k);
        }
        in->sendRespCycle(r);
        if (k + 1 == cfg.n) {
            finished(st->pass);
        }
    }
}

} // namespace bfmBench

#endif // AXILANES_H_
