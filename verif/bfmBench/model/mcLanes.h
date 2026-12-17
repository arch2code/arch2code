#ifndef MCLANES_H_
#define MCLANES_H_

// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// One lane of the multicycle model sender, relay or receiver. A lane moves
// whole bursts with the transactional API. Beat k of a lane is the
// generator's payload for transfer k; on axi4_stream it is the word
// rtl/axi4StreamLanes.sv packs, with TLAST set on each burst's last beat.
// mcBursts() gives the burst lengths, as asBurstLast() does in that file.
//
// Who sets a burst's size or tag:
//   - A writer sets it with the call that sends the burst. A fixed_size lane
//     sends MC_AS_BEATS beats with no size.
//   - On rdy_vld api_list_size (lane RL) the reader also queues each size
//     with push_context() one burst ahead, from the same schedule, since the
//     pins carry no burst boundary. The channel ignores the queue when the
//     writer is a model. On axi4_stream api_list_size (lane SL) TLAST ends
//     each burst, so the reader queues nothing.
//   - On a tracker lane, a model that fills a tag allocates it from its own
//     range of 8 (mcTags). The last model to read the tag frees it: the
//     receiver, or a writer whose reader is a BFM, which frees burst b-1's
//     tag once burst b's send returns, since the BFM has then read every beat
//     of b-1. A reader whose writer is a BFM allocates and queues each tag
//     with push_context(). These two tracker cases are the only places a lane
//     asks whether a BFM faces it: the pins carry no tag, and a model writer
//     allocates its own.
//
// Faults on a model sender, at the burst that holds transfer n/2:
//   +bad_drop  lanes RL and SL leave that transfer out of its burst
//   +bad_size  lanes RL and SL end the first burst from there with fewer than
//              MC_AS_BEATS beats one beat late, taking it from the next burst
//   +bad_tag   lanes RK and SK send a spare tag that holds burst 0's data
//   +bad_sc_tlast  lane SF sets TLAST on that transfer, a middle beat
//   +bad_sc_tlast_end  lane SF clears TLAST on the last beat of that burst
// and on the AXI api_list_size lanes, at burst n/2:
//   +bad_rsize  the AL read completer gives a beat count one short
//   +bad_wsize  the WL write sender gives a beat count one short
// +<fault>=<instance> limits a fault to that instance, for example
// +bad_rsize=uRcv. An RTL sender's +bad_drop takes no instance and acts on
// any value. +no_sc_check turns off the AXI manager's and completer's
// burst checks, so a row can prove the channel's own check alone.
// Include after bfmBenchShared.h, axi4StreamLanes.h and axiLanes.h; the
// module imports bfmBench_multicycle and bfmBench_axi4Stream.

namespace bfmBench {

using namespace bfmBench_multicycle_ns;

enum class mcMode { fixed, list, tag };

// The burst lengths of a lane of n transfers: MC_AS_BEATS each under
// fixed_size, else the cycle 3, 1, 4, 2, the last burst cut at n.
inline std::vector<uint32_t> mcBursts(mcMode mode, uint64_t n)
{
    static const uint32_t cycle[] = {3, 1, 4, 2};
    std::vector<uint32_t> bursts;
    for (uint64_t k = 0, b = 0; k < n; b++) {
        const uint32_t len = mode == mcMode::fixed ? MC_AS_BEATS : cycle[b % 4];
        bursts.push_back(uint32_t(std::min<uint64_t>(len, n - k)));
        k += bursts.back();
    }
    return bursts;
}

using mcAsBeat = asInfo<pay64St, mcIdSt, mcDestSt, std::monostate>;
// A +bad_size burst has one beat more than the largest.
static_assert((MC_AS_BEATS + 1) * sizeof(mcAsBeat) <= MC_TAG_BYTES && MC_RV_BYTES + sizeof(pay64St) <= MC_TAG_BYTES);

// Whether a model fault is set for the port's instance: +name sets it
// everywhere, +name=<instance> on that instance only.
inline bool mcFault(const char *name, const std::string &port)
{
    const std::optional<std::string> v = plusarg(name);
    return v && (v->empty() || port.find("." + *v + ".") != std::string::npos);
}

// What a lane does with its port, for each beat type. A size context counts
// bytes on rdy_vld and beats on axi4_stream. listPush says whether an
// api_list_size reader queues sizes.
template <class B>
struct mcPort;

template <>
struct mcPort<pay64St> {
    using in_t = rdy_vld_in<pay64St>;
    using out_t = rdy_vld_out<pay64St>;
    static constexpr bool listPush = true;
    static pay64St beat(uint64_t seed, unsigned lane, uint64_t k, bool) { return payload<pay64St>(seed, lane, 0, k); }
    static uint32_t sizeContext(uint32_t beats) { return beats * sizeof(pay64St); }
    static uint8_t *writePtr(out_t &out) { return out->getWritePtr(); }
    static void send(out_t &out, const pay64St &v, int context) { out->write(v, context); }
    static void sendFixed(out_t &out, const pay64St &v) { out->write(v); }
    static void receive(in_t &in, pay64St &v) { in->read(v); }
    static uint8_t *readPtr(in_t &in) { return in->getReadPtr(); }
    // A size that ends in a part beat still delivers that beat.
    static uint32_t readBeats(in_t &in) { return (in->getReadBufferSize() + sizeof(pay64St) - 1) / sizeof(pay64St); }
    static void pushContext(in_t &in, uint32_t context) { in->push_context(context); }
    static uint32_t context(in_t &in) { return in->get_context(); }
};

template <>
struct mcPort<mcAsBeat> {
    using in_t = axi4_stream_in<pay64St, mcIdSt, mcDestSt>;
    using out_t = axi4_stream_out<pay64St, mcIdSt, mcDestSt>;
    static constexpr bool listPush = false;
    static mcAsBeat beat(uint64_t seed, unsigned lane, uint64_t k, bool last)
    {
        mcAsBeat b = bfmBench::beat<pay64St, mcIdSt, mcDestSt, std::monostate>(seed, lane, k);
        b.tlast = last;
        return b;
    }
    static uint32_t sizeContext(uint32_t beats) { return beats; }
    static uint8_t *writePtr(out_t &out) { return out->getWritePtr(); }
    static void send(out_t &out, const mcAsBeat &v, int context) { out->sendInfo(v, context); }
    static void sendFixed(out_t &out, const mcAsBeat &v) { out->sendInfo(v); }
    static void receive(in_t &in, mcAsBeat &v) { in->receiveInfo(v); }
    static uint8_t *readPtr(in_t &in) { return in->getReadPtr(); }
    static uint32_t readBeats(in_t &in) { return in->getReceiveBeatCount(); }
    static void pushContext(in_t &in, uint32_t context) { in->push_context(context); }
    static uint32_t context(in_t &in) { return in->get_context(); }
};

// The mcTag tags one model fills on a tracker lane: 8 per lane and instance.
// The range is 8 * (role * 4 + i): role 0 for a sender, 1 for a relay and 2
// for a receiver, and i the order of the model's tracker lanes, counted over
// every model of that role in the bench. Six senders, relays and receivers
// of two tracker lanes each (uSnd, uRelay, uRcv, uEndSnd, uRelay2, uEndRcv)
// take i = 0 to 3 of each role, so the ranges run from tag 0 to tag 95,
// inside MC_TAGS.
struct mcTags {
    std::shared_ptr<trackerBase> tracker_ = trackerCollection::GetInstance().getTracker("mcTag");
    int base_ = -1;

    mcTags(unsigned role, mcMode mode)
    {
        if (mode == mcMode::tag) {
            const unsigned i = next()[role]++;
            Q_ASSERT_CTX(i < 4, "mcTags", "more than 4 tracker lanes of one role");
            base_ = int(role * 4 + i) * 8;
        }
    }

    static std::array<unsigned, 3> &next()
    {
        static std::array<unsigned, 3> n{};
        return n;
    }
    // Tag t of the range, allocated and sized for beats of B.
    template <class B>
    int alloc(unsigned t, uint32_t beats)
    {
        const int tag = base_ + int(t % 8);
        tracker_->autoAlloc(tag, std::format("mc{}", tag));
        tracker_->setLen(tag, beats * sizeof(B));
        return tag;
    }
    void free(int tag) { tracker_->autoDealloc(tag); }
    template <class B>
    B *data(int tag) { return reinterpret_cast<B *>(tracker_->getBackdoorPtr(tag)); }
    template <class B>
    uint32_t beats(int tag) { return uint32_t(tracker_->getLen(tag) / sizeof(B)); }
};

// Reads bursts from a lane in order, queuing each burst's size (rdy_vld
// api_list_size) or tag (tracker, writer a BFM) one burst ahead, from the
// schedule.
template <class B>
struct mcReader {
    using P = mcPort<B>;
    typename P::in_t &in_;
    const mcMode mode_;
    const std::vector<uint32_t> bursts_;
    const bool fromBfm_;
    mcTags tags_;
    size_t b_ = 0;
    int tag_ = -1;

    mcReader(typename P::in_t &in, mcMode mode, uint64_t n, unsigned role)
        : in_(in), mode_(mode), bursts_(mcBursts(mode, n)), fromBfm_(bfmClocks::of(in.get_interface()) != nullptr),
          tags_(role, mode)
    {
        queue(0);
    }

    void queue(size_t b)
    {
        const bool push = mode_ == mcMode::list ? P::listPush : mode_ == mcMode::tag && fromBfm_;
        if (!push || b >= bursts_.size()) {
            return;
        }
        P::pushContext(in_, mode_ == mcMode::tag ? uint32_t(tags_.template alloc<B>(unsigned(b), bursts_[b]))
                                                 : P::sizeContext(bursts_[b]));
    }

    // Reads the next burst; returns its beats and sets beats to their count.
    // On a tracker lane the burst's tag is tag() until the next read.
    const B *read(uint32_t &beats)
    {
        B first;
        P::receive(in_, first);
        queue(++b_);
        if (mode_ == mcMode::tag) {
            tag_ = int(P::context(in_));
            beats = tags_.template beats<B>(tag_);
            return tags_.template data<B>(tag_);
        }
        beats = P::readBeats(in_);
        return reinterpret_cast<const B *>(P::readPtr(in_));
    }
    int tag() const { return tag_; }
};

// Writes bursts to a lane. On a tracker lane the caller gives the burst's
// tag; a writer whose reader is a BFM frees the previous one.
template <class B>
struct mcWriter {
    using P = mcPort<B>;
    typename P::out_t &out_;
    const mcMode mode_;
    const bool toBfm_;
    int sent_ = -1;

    mcWriter(typename P::out_t &out, mcMode mode)
        : out_(out), mode_(mode), toBfm_(bfmClocks::of(out.get_interface()) != nullptr) {}

    // The buffer to fill before send() on a fixed_size or api_list_size lane.
    B *buffer(void) { return reinterpret_cast<B *>(P::writePtr(out_)); }

    void send(const B &first, uint32_t beats, int tag, mcTags &tags)
    {
        if (mode_ == mcMode::fixed) {
            P::sendFixed(out_, first);
        } else if (mode_ == mcMode::list) {
            P::send(out_, first, int(P::sizeContext(beats)));
        } else {
            P::send(out_, first, tag);
            if (toBfm_ && sent_ >= 0) {
                tags.free(sent_);
            }
            sent_ = tag;
        }
    }
};

// Sends the lane's bursts, with the faults the header lists.
template <class B>
void mcSendLane(const config &cfg, typename mcPort<B>::out_t &out, unsigned lane, mcMode mode)
{
    using P = mcPort<B>;
    const bool sizeLane = lane == MC_LANE_RL || lane == MC_LANE_SL;
    const bool tagLane = lane == MC_LANE_RK || lane == MC_LANE_SK;
    const bool drop = sizeLane && mcFault("bad_drop", out.name());
    bool late = sizeLane && mcFault("bad_size", out.name());
    const bool badTag = tagLane && mcFault("bad_tag", out.name());
    const bool badTlast = lane == MC_LANE_SF && mcFault("bad_sc_tlast", out.name());
    const bool badTlastEnd = lane == MC_LANE_SF && mcFault("bad_sc_tlast_end", out.name());
    std::vector<uint32_t> bursts = mcBursts(mode, cfg.n);
    mcWriter<B> writer(out, mode);
    mcTags tags(0, mode);
    uint64_t k = 0;
    for (size_t b = 0; b < bursts.size(); b++) {
        if (late && k + bursts[b] > cfg.faultAt && bursts[b] < MC_AS_BEATS && b + 1 < bursts.size()) {
            bursts[b]++;
            bursts[b + 1]--;
            late = false;
        }
        const bool fault = k <= cfg.faultAt && cfg.faultAt < k + bursts[b];
        std::vector<uint64_t> transfers;
        for (uint64_t t = k; t < k + bursts[b]; t++) {
            if (!(drop && t == cfg.faultAt)) {
                transfers.push_back(t);
            }
        }
        k += bursts[b];
        const uint32_t n = uint32_t(transfers.size());
        if (n == 0) {
            continue;
        }
        int tag = -1;
        B *dst;
        if (mode == mcMode::tag) {
            tag = tags.template alloc<B>(unsigned(b % 7), n);
            dst = tags.template data<B>(tag);
        } else {
            dst = writer.buffer();
        }
        for (uint32_t i = 0; i < n; i++) {
            dst[i] = P::beat(cfg.seed, lane, transfers[i], (i + 1 == n && !(badTlastEnd && fault))
                                                           || (badTlast && transfers[i] == cfg.faultAt));
        }
        const B first = dst[0];
        if (badTag && fault) {
            // The spare tag 7 holds burst 0's beats, sized as this burst.
            tags.free(tag);
            tag = tags.template alloc<B>(7, n);
            B *stale = tags.template data<B>(tag);
            for (uint32_t i = 0; i < n; i++) {
                stale[i] = P::beat(cfg.seed, lane, i, i + 1 == n);
            }
        }
        writer.send(first, n, tag, tags);
    }
}

// Forwards the lane's bursts for ever, each with the size or tag it came
// with.
template <class B>
void mcRelayLane(const config &cfg, typename mcPort<B>::in_t &in, typename mcPort<B>::out_t &out, unsigned lane,
                 mcMode mode)
{
    mcReader<B> reader(in, mode, cfg.n, 1);
    mcWriter<B> writer(out, mode);
    while (true) {
        uint32_t beats;
        const B *src = reader.read(beats);
        if (mode != mcMode::tag) {
            std::copy(src, src + beats, writer.buffer());
        }
        writer.send(src[0], beats, reader.tag(), reader.tags_);
    }
}

// Reads the lane's bursts and checks each burst's beat count and each beat
// against the generator, then hands the result to finished. It then keeps
// reading, and any further burst is an error. Only the first mismatch of a
// lane is reported.
template <class B>
void mcRcvLane(logBlock &log, const config &cfg, typename mcPort<B>::in_t &in, unsigned lane, mcMode mode,
               const std::string &label, const std::function<void(bool)> &finished)
{
    using P = mcPort<B>;
    mcReader<B> reader(in, mode, cfg.n, 2);
    bool pass = true;
    uint64_t k = 0;
    for (size_t b = 0; b < reader.bursts_.size(); b++) {
        const uint32_t len = reader.bursts_[b];
        uint32_t beats;
        const B *got = reader.read(beats);
        log.logPrint([&]() { return std::format("BURST {} {} beats:{} from:{}", label, b, beats, k); }, LOG_DEBUG);
        if (pass && beats != len) {
            benchError(log, std::format("{} burst {} has {} beats, expected {}", label, b, beats, len));
            pass = false;
        }
        for (uint32_t i = 0; pass && i < std::min(beats, len); i++) {
            const B exp = P::beat(cfg.seed, lane, k + i, i + 1 == len);
            if (!(got[i] == exp)) {
                benchError(log, std::format("{} burst {} beat {} (transfer {}) is {}, expected {}", label, b, i, k + i,
                                            got[i].prt(), exp.prt()));
                pass = false;
            }
        }
        if (mode == mcMode::tag) {
            reader.tags_.free(reader.tag());
        }
        k += len;
    }
    finished(pass);
    for (size_t b = reader.bursts_.size();; b++) {
        uint32_t beats;
        reader.read(beats);
        benchError(log, std::format("{} burst {} beyond the {} expected, {} beats", label, b, reader.bursts_.size(), beats));
    }
}

// The AXI lanes. Burst k follows axiBurstOf(k) with ID and USER unbound:
// INCR of fixed beats on a fixed_size lane (fixed != 0), else the axi
// bench's 12 shapes. The completers answer in order. A writer gives each
// burst's beat count on an api_list_size lane. When the completer is a BFM,
// the channel queues each burst's count from its AR or AW, so no lane needs
// to know what faces it.
template <class A, class ARU, class ID, unsigned IDW>
axiReadAddressSt<A, ARU, ID, IDW> mcAr(const axiBurst &b)
{
    axiReadAddressSt<A, ARU, ID, IDW> a;
    a.arid = ID(b.id);
    a.araddr = axiField<A>(b.addr);
    a.arlen = uint8_t(b.len);
    a.arsize = _axiSizeT(b.size);
    a.arburst = _axiBurstT(b.burst);
    return a;
}

template <class A, class AWU, class ID, unsigned IDW>
axiWriteAddressSt<A, AWU, ID, IDW> mcAw(const axiBurst &b)
{
    axiWriteAddressSt<A, AWU, ID, IDW> a;
    a.awid = ID(b.id);
    a.awaddr = axiField<A>(b.addr);
    a.awlen = uint8_t(b.len);
    a.awsize = _axiSizeT(b.size);
    a.awburst = _axiBurstT(b.burst);
    return a;
}

inline std::string mcAddrError(const char *ch, uint64_t k, unsigned id, uint64_t addr, unsigned len, unsigned size,
                               unsigned burst, const axiBurst &b)
{
    return std::format("{} {} is id {} addr {:x} len {} size {} burst {}, expected id {} addr {:x} len {} size {} "
                       "burst {}", ch, k, id, addr, len, size, burst, b.id, b.addr, b.len, b.size, b.burst);
}

// Sends the lane's n read bursts, at most AXI_MAX_OUT outstanding, and checks
// each R burst: its beat count, then RDATA, RRESP and RLAST on the last beat
// only. Returns true when every burst passed; only the first bad burst is
// reported.
template <class A, class D, class ARU, class RU, class ID, unsigned IDW>
bool mcAxiRdSendLane(logBlock &log, const config &cfg, axi_read_out<A, D, ARU, RU, ID, IDW> &out, unsigned stream,
                     unsigned fixed, const std::string &label)
{
    constexpr unsigned aw = A::_bitWidth;
    constexpr unsigned dw = D::_bitWidth;
    using R = axiReadRespSt<D, RU, ID, IDW>;
    const bool check = !plusargSet("no_sc_check");
    uint64_t done = 0;
    bool pass = true;
    sc_event retired;
    sc_spawn([&]() {
        for (uint64_t k = 0; k < cfg.n; k++) {
            R first;
            out->receiveData(first);
            const R *r = reinterpret_cast<const R *>(out->getReadPtr());
            const axiBurst b = axiBurstOf(k, aw, dw, false, fixed);
            const unsigned beats = out->getReceiveBeatCount();
            if (check && pass && beats != b.len + 1) {
                benchError(log, std::format("{} burst {} has {} beats, expected {}", label, k, beats, b.len + 1));
                pass = false;
            }
            for (unsigned j = 0; check && pass && j <= b.len; j++) {
                const D exp = payload<D>(cfg.seed, stream, 0, axiBeatIdx(k, j));
                std::string bad;
                if (!(r[j].rdata == exp)) {
                    bad = std::format("burst {} beat {} RDATA {}, expected {}", k, j, r[j].rdata.prt(), exp.prt());
                } else if (unsigned(r[j].rresp) != b.resp) {
                    bad = std::format("burst {} beat {} RRESP {}, expected {}", k, j, unsigned(r[j].rresp), b.resp);
                } else if (r[j].rlast != (j == b.len)) {
                    bad = std::format("burst {} beat {} RLAST {}", k, j, r[j].rlast);
                }
                if (!bad.empty()) {
                    benchError(log, std::format("{} {}", label, bad));
                    pass = false;
                }
            }
            done++;
            retired.notify();
        }
    });
    for (uint64_t k = 0; k < cfg.n; k++) {
        while (k - done >= AXI_MAX_OUT) {
            wait(retired);
        }
        out->sendAddr(mcAr<A, ARU, ID, IDW>(axiBurstOf(k, aw, dw, false, fixed)));
    }
    while (done < cfg.n) {
        wait(retired);
    }
    return pass;
}

// Forwards ARs and R bursts for ever. A fixed lane sends each R burst with its
// AR's beat count, a list lane with the count it received.
template <class A, class D, class ARU, class RU, class ID, unsigned IDW>
void mcAxiRdRelayLane(axi_read_in<A, D, ARU, RU, ID, IDW> &in, axi_read_out<A, D, ARU, RU, ID, IDW> &out,
                      unsigned fixed)
{
    using R = axiReadRespSt<D, RU, ID, IDW>;
    auto lens = std::make_shared<std::deque<unsigned>>();
    sc_spawn([&in, &out, lens, fixed]() {
        while (true) {
            R first;
            out->receiveData(first);
            // A list lane forwards the count it received, so a short burst
            // reaches the manager.
            const unsigned beats = fixed != 0 ? lens->front() : out->getReceiveBeatCount();
            lens->pop_front();
            const R *src = reinterpret_cast<const R *>(out->getReadPtr());
            std::copy(src, src + beats, reinterpret_cast<R *>(in->getWritePtr()));
            if (fixed != 0) {
                in->sendData(src[0]);
            } else {
                in->sendData(src[0], int(beats));
            }
        }
    });
    while (true) {
        axiReadAddressSt<A, ARU, ID, IDW> a;
        in->receiveAddr(a);
        lens->push_back(unsigned(a.arlen) + 1);
        out->sendAddr(a);
    }
}

// Checks each AR and answers it with its R burst, in order. Hands the result
// to finished once n bursts are answered; an AR after the n-th is an error.
template <class A, class D, class ARU, class RU, class ID, unsigned IDW>
void mcAxiRdRcvLane(logBlock &log, const config &cfg, axi_read_in<A, D, ARU, RU, ID, IDW> &in, unsigned stream,
                    unsigned fixed, const std::string &label, const std::function<void(bool)> &finished)
{
    constexpr unsigned aw = A::_bitWidth;
    constexpr unsigned dw = D::_bitWidth;
    using R = axiReadRespSt<D, RU, ID, IDW>;
    const bool short_ = fixed == 0 && mcFault("bad_rsize", in.name());
    bool pass = true;
    for (uint64_t k = 0;; k++) {
        axiReadAddressSt<A, ARU, ID, IDW> a;
        in->receiveAddr(a);
        const axiBurst b = axiBurstOf(k, aw, dw, false, fixed);
        const bool ok = unsigned(a.arid) == b.id && uint64_t(a.araddr.addr) == b.addr && a.arlen == b.len
                        && unsigned(a.arsize) == b.size && unsigned(a.arburst) == b.burst;
        if (k >= cfg.n) {
            benchError(log, std::format("{} AR {} beyond the {} expected", label, k, cfg.n));
        } else if (pass && !ok) {
            benchError(log, std::format("{} {}", label, mcAddrError("AR", k, unsigned(a.arid), uint64_t(a.araddr.addr),
                                                                    unsigned(a.arlen), unsigned(a.arsize),
                                                                    unsigned(a.arburst), b)));
            pass = false;
        }
        R *r = reinterpret_cast<R *>(in->getWritePtr());
        for (unsigned j = 0; j <= b.len; j++) {
            r[j].rid = ID(b.id);
            r[j].rdata = payload<D>(cfg.seed, stream, 0, axiBeatIdx(k, j));
            r[j].rresp = _axiResponseT(b.resp);
            r[j].rlast = j == b.len;
        }
        if (fixed != 0) {
            in->sendData(r[0]);
        } else {
            in->sendData(r[0], int(b.len + 1) - (short_ && k == cfg.faultAt ? 1 : 0));
        }
        if (k + 1 == cfg.n) {
            finished(pass);
        }
    }
}

// Sends the lane's n write bursts, AWs and W bursts each from their own
// thread, at most AXI_MAX_OUT ahead of the B responses, and checks each B's
// BRESP. Each W burst follows its AW. The AWs run ahead of a stalled W burst,
// as an RTL manager's would. Returns true when every burst passed; only the
// first bad B is reported.
template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW>
bool mcAxiWrSendLane(logBlock &log, const config &cfg, axi_write_out<A, D, S, AWU, WU, BU, ID, IDW> &out,
                     unsigned stream, unsigned fixed, const std::string &label)
{
    constexpr unsigned aw = A::_bitWidth;
    constexpr unsigned dw = D::_bitWidth;
    using W = axiWriteDataSt<D, S, WU, ID, IDW>;
    const bool short_ = fixed == 0 && mcFault("bad_wsize", out.name());
    uint64_t done = 0;
    uint64_t awSent = 0;
    bool pass = true;
    sc_event retired;
    sc_event addressed;
    sc_spawn([&]() {
        for (uint64_t k = 0; k < cfg.n; k++) {
            while (k - done >= AXI_MAX_OUT) {
                wait(retired);
            }
            out->sendAddr(mcAw<A, AWU, ID, IDW>(axiBurstOf(k, aw, dw, false, fixed)));
            awSent = k + 1;
            addressed.notify();
        }
    });
    sc_spawn([&]() {
        for (uint64_t k = 0; k < cfg.n; k++) {
            axiWriteRespSt<BU, ID, IDW> r;
            out->receiveResp(r);
            const axiBurst b = axiBurstOf(k, aw, dw, false, fixed);
            if (pass && unsigned(r.bresp) != b.resp) {
                benchError(log, std::format("{} burst {} BRESP {}, expected {}", label, k, unsigned(r.bresp), b.resp));
                pass = false;
            }
            done++;
            retired.notify();
        }
    });
    for (uint64_t k = 0; k < cfg.n; k++) {
        while (k >= awSent) {
            wait(addressed);
        }
        const axiBurst b = axiBurstOf(k, aw, dw, false, fixed);
        W *w = reinterpret_cast<W *>(out->getSendDataPtr());
        for (unsigned j = 0; j <= b.len; j++) {
            w[j].wid = ID(b.id);
            w[j].wdata = payload<D>(cfg.seed, stream, 0, axiBeatIdx(k, j));
            w[j].wstrb = axiStrbOf<S>(cfg.seed, stream, k, j, b, dw);
            w[j].wlast = j == b.len;
        }
        if (fixed != 0) {
            out->sendData(w[0]);
        } else {
            out->sendData(w[0], int(b.len + 1) - (short_ && k == cfg.faultAt ? 1 : 0));
        }
    }
    while (done < cfg.n) {
        wait(retired);
    }
    return pass;
}

// Forwards AWs, W bursts and Bs for ever, each W burst with its beat count.
template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW>
void mcAxiWrRelayLane(axi_write_in<A, D, S, AWU, WU, BU, ID, IDW> &in,
                      axi_write_out<A, D, S, AWU, WU, BU, ID, IDW> &out, unsigned fixed)
{
    using W = axiWriteDataSt<D, S, WU, ID, IDW>;
    sc_spawn([&in, &out]() {
        while (true) {
            axiWriteRespSt<BU, ID, IDW> r;
            out->receiveResp(r);
            in->sendResp(r);
        }
    });
    sc_spawn([&in, &out, fixed]() {
        while (true) {
            W first;
            in->receiveData(first);
            const unsigned beats = in->getReceiveBeatCount();
            const W *src = reinterpret_cast<const W *>(in->getReceiveDataPtr());
            std::copy(src, src + beats, reinterpret_cast<W *>(out->getSendDataPtr()));
            if (fixed != 0) {
                out->sendData(src[0]);
            } else {
                out->sendData(src[0], int(beats));
            }
        }
    });
    while (true) {
        axiWriteAddressSt<A, AWU, ID, IDW> a;
        in->receiveAddr(a);
        out->sendAddr(a);
    }
}

// Checks each AW and its W burst, in order: the beat count, then WID, WDATA,
// WSTRB and WLAST on the last beat only; then answers with B. Hands the
// result to finished once n bursts are answered; an AW after the n-th is an
// error.
template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW>
void mcAxiWrRcvLane(logBlock &log, const config &cfg, axi_write_in<A, D, S, AWU, WU, BU, ID, IDW> &in,
                    unsigned stream, unsigned fixed, const std::string &label,
                    const std::function<void(bool)> &finished)
{
    constexpr unsigned aw = A::_bitWidth;
    constexpr unsigned dw = D::_bitWidth;
    using W = axiWriteDataSt<D, S, WU, ID, IDW>;
    const bool check = !plusargSet("no_sc_check");
    bool pass = true;
    for (uint64_t k = 0;; k++) {
        axiWriteAddressSt<A, AWU, ID, IDW> a;
        in->receiveAddr(a);
        const axiBurst b = axiBurstOf(k, aw, dw, false, fixed);
        const bool ok = unsigned(a.awid) == b.id && uint64_t(a.awaddr.addr) == b.addr && a.awlen == b.len
                        && unsigned(a.awsize) == b.size && unsigned(a.awburst) == b.burst;
        if (k >= cfg.n) {
            benchError(log, std::format("{} AW {} beyond the {} expected", label, k, cfg.n));
        } else if (pass && !ok) {
            benchError(log, std::format("{} {}", label, mcAddrError("AW", k, unsigned(a.awid), uint64_t(a.awaddr.addr),
                                                                    unsigned(a.awlen), unsigned(a.awsize),
                                                                    unsigned(a.awburst), b)));
            pass = false;
        }
        W first;
        in->receiveData(first);
        const unsigned beats = in->getReceiveBeatCount();
        const W *w = reinterpret_cast<const W *>(in->getReceiveDataPtr());
        if (check && pass && beats != b.len + 1) {
            benchError(log, std::format("{} burst {} has {} beats, expected {}", label, k, beats, b.len + 1));
            pass = false;
        }
        for (unsigned j = 0; check && pass && j < std::min(beats, b.len + 1); j++) {
            const D exp = payload<D>(cfg.seed, stream, 0, axiBeatIdx(k, j));
            const S expS = axiStrbOf<S>(cfg.seed, stream, k, j, b, dw);
            std::string bad;
            if (unsigned(w[j].wid) != b.id) {
                bad = std::format("burst {} beat {} WID {}, expected {}", k, j, unsigned(w[j].wid), b.id);
            } else if (!(w[j].wdata == exp)) {
                bad = std::format("burst {} beat {} WDATA {}, expected {}", k, j, w[j].wdata.prt(), exp.prt());
            } else if (!(w[j].wstrb == expS)) {
                bad = std::format("burst {} beat {} WSTRB {}, expected {}", k, j, w[j].wstrb.prt(), expS.prt());
            } else if (w[j].wlast != (j == b.len)) {
                bad = std::format("burst {} beat {} WLAST {}", k, j, w[j].wlast);
            }
            if (!bad.empty()) {
                benchError(log, std::format("{} {}", label, bad));
                pass = false;
            }
        }
        axiWriteRespSt<BU, ID, IDW> r;
        r.bid = ID(b.id);
        r.bresp = _axiResponseT(b.resp);
        in->sendResp(r);
        if (k + 1 == cfg.n) {
            finished(pass);
        }
    }
}

} // namespace bfmBench

#endif // MCLANES_H_
