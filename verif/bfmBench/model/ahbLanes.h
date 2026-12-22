#ifndef AHBLANES_H_
#define AHBLANES_H_

// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// One lane of the ahb bench's model manager, relay and subordinate, as
// rtl/ahbLanes.sv. Burst b of a lane belongs to pair p = b/2: an even b writes
// the pair's burst and the odd b after it reads it back. The pair's shape
// cycles on p % 10 through SINGLE, INCR of 3, INCR4, INCR8, INCR16, WRAP4,
// WRAP8, WRAP16, an INCR of 4 that starts two beats below 1 KB and so splits
// into two INCR bursts there, and a SINGLE in the ERROR range, the addresses
// with their top bit set. Pairs with p % 10 of 2 and 3 are locked, each burst
// a lock sequence of its own. Every transfer is full width. The subordinate
// keeps AH_WORDS words, stores nothing in the ERROR range and answers there
// with ERROR. The models run in zero time, and every timing pattern comes from
// the RTL.
// Plusargs that change how a model uses a port that a BFM serves, and only
// such a port, so a model-to-model channel never changes:
//   +sc_slow   the subordinate, or the relay where a BFM serves its input,
//              waits 0, 1 and 3 clocks in turn before each response (H6)
//   +sc_poll   on lane A, the relay or subordinate waits until isActive()
//              is true before it receives (G11)
// Faults on lane B, at burst n/2: +bad_extra makes the model manager send n+1
// bursts; +bad_answer makes the model subordinate flip bit 0 of the first
// read beat of burst n/2+1 (G17); +bad_hsize sends that burst's first beat
// one size wider, and +bad_align sends it with address bit 0 set, each of
// which the RTL input check reports. Misuse controls: +bad_seq sends that
// burst's first beat as SEQ, and +bad_lock calls hmastLock() between its
// first and second beats, each of which the dst BFM asserts on. +bad_late
// makes the relay, where a dst BFM serves its output, call receiveResp() for
// its transfer n/2, a transfer index and not a burst, six clocks late, which
// is past the wait states the RTL inserts at that transfer (H7).
// Include after bfmBenchShared.h.

namespace bfmBench {

// One beat of the lane's script.
struct ahbBeat {
    uint64_t addr;
    _ahbTransT trans;
    _ahbBurstT burst;
    bool write;
    bool lock;
    bool err;
    _ahbProtT prot;
    uint64_t dataIdx;
};

inline unsigned ahbShape(uint64_t p) { return unsigned(p % 10); }

inline unsigned ahbBeats(uint64_t p)
{
    static constexpr unsigned beats[] = {1, 3, 4, 8, 16, 4, 8, 16, 4, 1};
    return beats[ahbShape(p)];
}

inline bool ahbLocked(uint64_t p) { return ahbShape(p) == 2 || ahbShape(p) == 3; }

// ahbBeatOf() in rtl/ahbLanes.sv. bytes is the transfer size, aw the address
// width.
inline ahbBeat ahbBeatOf(unsigned stream, uint64_t b, unsigned i, unsigned bytes, unsigned aw)
{
    static constexpr _ahbBurstT bursts[] = {AHBBURST_SINGLE, AHBBURST_INCR,  AHBBURST_INCR4,  AHBBURST_INCR8,
                                            AHBBURST_INCR16, AHBBURST_WRAP4, AHBBURST_WRAP8,  AHBBURST_WRAP16,
                                            AHBBURST_INCR,   AHBBURST_SINGLE};
    const uint64_t p = b / 2;
    const unsigned s = ahbShape(p);
    const uint64_t len = ahbBeats(p);
    const uint64_t win = (((p * 7 + stream) % 8) << 7) | ((p % 2) << 10);
    const bool wrap = s >= 5 && s <= 7;
    uint64_t start = win;
    if (s == 8) {
        start = 0x400 - 2 * bytes;
    } else if (wrap) {
        start = win + 2 * bytes;
    } else if (s == 9) {
        start = win | (1ull << (aw - 1));
    }
    ahbBeat r;
    if (wrap) {
        const uint64_t span = len * bytes;
        const uint64_t base = start & ~(span - 1);
        r.addr = base + ((start - base + i * bytes) % span);
    } else {
        r.addr = start + uint64_t(i) * bytes;
    }
    r.trans = (i == 0 || (s == 8 && i == 2)) ? AHBTRANS_NONSEQ : AHBTRANS_SEQ;
    r.burst = bursts[s];
    r.write = b % 2 == 0;
    r.lock = ahbLocked(p);
    r.err = s == 9;
    r.prot = _ahbProtT(p & 0xF);
    r.dataIdx = p * 16 + i;
    return r;
}

// Beats in the first `bursts` bursts.
inline uint64_t ahbBeatsTo(uint64_t bursts)
{
    uint64_t t = 0;
    for (uint64_t b = 0; b < bursts; b++) {
        t += ahbBeats(b / 2);
    }
    return t;
}

template <class DATA>
std::string ahbPrt(const DATA &d)
{
    return std::format("{:x}", uint64_t(d.data));
}

// The read data of an answer that carries none: a write's or an error's.
template <class DATA>
DATA ahbNoData()
{
    DATA d;
    d.data = 0;
    return d;
}

// Waits 0, 1 and 3 clocks in turn under +sc_slow.
inline void ahbSlowWait(const sc_in<bool> *clk, bool slow, uint64_t k)
{
    if (slow) {
        static constexpr unsigned clocks[] = {0, 1, 3};
        for (unsigned i = 0; i < clocks[k % 3]; i++) {
            wait(clk->posedge_event());
        }
    }
}

// A manager lane: sendLoop() sends the bursts, with each locked burst a lock
// sequence of its own, and respLoop() takes and checks every response. Two
// threads, so the address of beat k+1 overlaps the data phase of beat k.
template <class ADDR, class DATA, class OUT>
struct ahbSender {
    logBlock &log_;
    const config &cfg_;
    OUT &out_;
    const unsigned stream_;
    const std::string label_;
    const bool faults_;
    const uint64_t bursts_;
    static constexpr unsigned bytes_ = DATA::_byteWidth;

    ahbSender(logBlock &log, const config &cfg, OUT &out, unsigned stream, bool faults, const std::string &label)
        : log_(log), cfg_(cfg), out_(out), stream_(stream), label_(label), faults_(faults),
          bursts_(cfg.n + (faults && plusargSet("bad_extra") ? 1 : 0))
    {
    }

    ahbBeat beat(uint64_t b, unsigned i) const { return ahbBeatOf(stream_, b, i, bytes_, ADDR::_bitWidth); }

    void sendLoop()
    {
        const bool badSeq = faults_ && plusargSet("bad_seq");
        const bool badLock = faults_ && plusargSet("bad_lock");
        const bool badHsize = faults_ && plusargSet("bad_hsize");
        const bool badAlign = faults_ && plusargSet("bad_align");
        for (uint64_t b = 0; b < bursts_; b++) {
            const unsigned len = ahbBeats(b / 2);
            const bool locked = ahbLocked(b / 2);
            if (locked) {
                out_->hmastLock();
            }
            for (unsigned i = 0; i < len; i++) {
                const ahbBeat t = beat(b, i);
                ahbAddrSt<ADDR> a;
                a.haddr.address = t.addr;
                a.htrans = (badSeq && b == cfg_.faultAt && i == 0) ? AHBTRANS_SEQ : t.trans;
                a.hwrite = t.write;
                const bool first = b == cfg_.faultAt && i == 0;
                a.hsize = _ahbSizeT(std::countr_zero(bytes_) + (badHsize && first ? 1 : 0));
                if (badAlign && first) {
                    a.haddr.address = t.addr | 1;
                }
                a.hburst = t.burst;
                a.hprot = t.prot;
                const DATA d = t.write ? payload<DATA>(cfg_.seed, stream_, 0, t.dataIdx) : DATA{};
                if (badLock && b == cfg_.faultAt && i == 1) {
                    out_->hmastLock();
                }
                out_->sendAddr(a, d);
            }
            if (locked) {
                out_->hmastUnlock();
            }
        }
    }

    bool respLoop()
    {
        bool ok = true;
        for (uint64_t b = 0; b < bursts_; b++) {
            for (unsigned i = 0; i < ahbBeats(b / 2); i++) {
                ahbRespSt<DATA> r;
                out_->receiveResp(r);
                if (!ok) {
                    continue;
                }
                const ahbBeat t = beat(b, i);
                const DATA exp = payload<DATA>(cfg_.seed, stream_, 0, t.dataIdx);
                if (r.hresp != t.err) {
                    benchError(log_, std::format("{} burst {} beat {} HRESP is {}, expected {}", label_, b, i, r.hresp, t.err));
                    ok = false;
                } else if (!t.write && !t.err && !(r.hrdata == exp)) {
                    benchError(log_, std::format("{} burst {} beat {} read {}, expected {}", label_, b, i, ahbPrt(r.hrdata),
                                                 ahbPrt(exp)));
                    ok = false;
                }
            }
        }
        return ok;
    }
};

// Whether the relay's output holds a lock. Each lock release on the input
// releases the output at once, in the release's delta, behind the transfers
// the relay has already sent, as AHB unlocks the bus there. The relay spawns
// it in every run, selected or not, so every run has the same processes.
template <class IN, class OUT>
std::shared_ptr<bool> ahbLockMirror(IN &in, OUT &out)
{
    auto locked = std::make_shared<bool>(false);
    sc_spawn_options opts;
    opts.spawn_method();
    opts.set_sensitivity(&in->hmastUnlockEvent());
    opts.dont_initialize();
    sc_spawn(
        [locked, &out]() {
            if (*locked) {
                out->hmastUnlock();
                *locked = false;
            }
        },
        sc_gen_unique_name("ahbRelease", false), &opts);
    return locked;
}

// Forwards one lane a transfer at a time: it takes a transfer, sends it on,
// waits for its response and returns it. A locked transfer locks the output.
// pollLane marks the lane +sc_poll reads.
template <class ADDR, class DATA, class IN, class OUT>
void ahbRelayLane(const config &cfg, IN &in, OUT &out, bool faults, bool pollLane, const std::shared_ptr<bool> &locked)
{
    benchPoll<IN> poll(in, pollLane);
    const sc_in<bool> *clk = bfmClocks::of(in.get_interface());
    const bool slow = clk != nullptr && plusargSet("sc_slow");
    const sc_in<bool> *outClk = bfmClocks::of(out.get_interface());
    const bool late = faults && outClk != nullptr && plusargSet("bad_late");
    for (uint64_t k = 0;; k++) {
        ahbAddrSt<ADDR> a;
        DATA d;
        bool lock;
        poll.wait();
        in->receiveAddr(a, d, lock);
        if (lock && !*locked) {
            out->hmastLock();
            *locked = true;
        }
        out->sendAddr(a, d);
        if (late && k == cfg.faultAt) {
            for (int e = 0; e < 6; e++) {
                wait(outClk->posedge_event());
            }
        }
        ahbRespSt<DATA> r;
        out->receiveResp(r);
        ahbSlowWait(clk, slow, k);
        in->sendResp(r);
    }
}

// Serves the lane's transfers, checks each against the script, keeps the
// written words, and hands the result to finished after the last beat of
// burst n-1. It then keeps serving, and any further transfer is an error.
// Only the first mismatch is reported. pollLane marks the lane +sc_poll reads.
template <class ADDR, class DATA, class IN>
void ahbRcvLane(logBlock &log, const config &cfg, IN &in, unsigned stream, bool faults, bool pollLane,
                const std::string &label, const std::function<void(bool)> &finished)
{
    benchPoll<IN> poll(in, pollLane);
    constexpr unsigned bytes = DATA::_byteWidth;
    const sc_in<bool> *clk = bfmClocks::of(in.get_interface());
    const bool slow = clk != nullptr && plusargSet("sc_slow");
    const bool badAnswer = faults && plusargSet("bad_answer");
    const uint64_t total = ahbBeatsTo(cfg.n);
    std::array<DATA, bfmBench_ahb_ns::AH_WORDS> mem;
    mem.fill(ahbNoData<DATA>());
    bool pass = true;
    uint64_t b = 0;
    unsigned i = 0;
    for (uint64_t k = 0;; k++) {
        ahbAddrSt<ADDR> a;
        DATA d;
        bool lock;
        poll.wait();
        in->receiveAddr(a, d, lock);
        const ahbBeat t = ahbBeatOf(stream, b, i, bytes, ADDR::_bitWidth);
        if (k >= total) {
            benchError(log, std::format("{} transfer {} beyond the {} expected", label, k, total));
        } else if (pass) {
            const DATA expD = payload<DATA>(cfg.seed, stream, 0, t.dataIdx);
            if (a.hwrite != t.write || uint64_t(a.haddr.address) != t.addr || a.htrans != t.trans || a.hburst != t.burst ||
                a.hsize != std::countr_zero(bytes) || a.hprot != t.prot || lock != t.lock || (t.write && !(d == expD))) {
                benchError(log, std::format("{} burst {} beat {} is {} {:x} {} {} size {} lock {} {}, expected {} {:x} {} {} "
                                            "size {} lock {} {}",
                                            label, b, i, a.hwrite ? "w" : "r", uint64_t(a.haddr.address),
                                            _ahbTransT_prt(a.htrans), _ahbBurstT_prt(a.hburst), unsigned(a.hsize), lock,
                                            a.hwrite ? ahbPrt(d) : "-", t.write ? "w" : "r", t.addr, _ahbTransT_prt(t.trans),
                                            _ahbBurstT_prt(t.burst), std::countr_zero(bytes), t.lock,
                                            t.write ? ahbPrt(expD) : "-"));
                pass = false;
            }
        }
        log.logPrint([&]() { return std::format("XFER {} {} {} {:x}", label, k, a.hwrite ? "w" : "r", uint64_t(a.haddr.address)); },
                     LOG_DEBUG);
        const bool err = (uint64_t(a.haddr.address) >> (ADDR::_bitWidth - 1)) & 1;
        const unsigned word = (uint64_t(a.haddr.address) / bytes) % bfmBench_ahb_ns::AH_WORDS;
        if (a.hwrite && !err) {
            mem[word] = d;
        }
        ahbRespSt<DATA> r;
        r.hresp = err;
        r.hrdata = (!a.hwrite && !err) ? mem[word] : ahbNoData<DATA>();
        if (badAnswer && b == cfg.faultAt + 1 && i == 0) {
            r.hrdata.data = r.hrdata.data ^ 1;
        }
        ahbSlowWait(clk, slow, k);
        in->sendResp(r);
        if (k < total && ++i == ahbBeats(b / 2)) {
            i = 0;
            b++;
        }
        if (k + 1 == total) {
            finished(pass);
        }
    }
}

} // namespace bfmBench

#endif // AHBLANES_H_
