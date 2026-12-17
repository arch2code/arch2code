#ifndef AXI4STREAMLANES_H_
#define AXI4STREAMLANES_H_

// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// One lane of an axi4_stream model sender, relay or receiver. Beat k of a
// lane is the generator's payload for transfer k, cut into TDATA, TSTRB,
// TKEEP, TLAST, TID, TDEST and, when the lane binds it, TUSER, from bit 0 up:
// the word rtl/axi4StreamLanes.sv packs. The models run in zero time: every
// timing pattern comes from the RTL. Some plusargs change how a model uses a
// port that a BFM serves, and only such a port, so a model-to-model channel
// never changes:
//   +sc_paced  waits for the BFM clock after each read on lane A (G14)
//   +sc_poll   reads lane A only while isActive() is true (G11)
//   +sc_pause  stops reading lane N once, for 25 ns, at transfer 8 (RV9)
// Faults on lane B of a model sender, at transfer n/2: +bad_drop skips a
// payload and sends n-1, +bad_extra sends n+1 (G17).
// Include after bfmBenchShared.h; the module imports bfmBench_axi4Stream.

namespace bfmBench {

using namespace bfmBench_axi4Stream_ns;

template <class TD, class TI, class TDE, class TU>
using asInfo = axi4StreamInfoSt<TD, TI, TDE, TU>;

// Bits [lo + width - 1 : lo] of a beat, width up to 64.
inline uint64_t beatBits(const uint64_t (&w)[3], unsigned lo, unsigned width)
{
    uint64_t x = w[lo / 64] >> (lo % 64);
    if (lo % 64 + width > 64) {
        x |= w[lo / 64 + 1] << (64 - lo % 64);
    }
    return width < 64 ? x & ((1ull << width) - 1) : x;
}

template <class T>
T beatField(const uint64_t (&w)[3], unsigned lo)
{
    T v;
    v.unpack(typename T::_packedSt(beatBits(w, lo, T::_bitWidth)));
    return v;
}

// The width of a lane's beat word.
template <class TD, class TI, class TDE, class TU>
constexpr unsigned beatWidth()
{
    return TD::_bitWidth + 2 * (TD::_bitWidth / 8) + 1 + TI::_bitWidth + TDE::_bitWidth + optionalPayloadBitWidth<TU>();
}

template <class TD, class TI, class TDE, class TU>
asInfo<TD, TI, TDE, TU> beat(uint64_t seed, unsigned stream, uint64_t k)
{
    constexpr unsigned width = beatWidth<TD, TI, TDE, TU>();
    constexpr unsigned bytes = TD::_bitWidth / 8;
    uint64_t w[3];
    for (unsigned i = 0; i < 3; i++) {
        w[i] = word(seed, stream, 0, width, k, i);
    }
    asInfo<TD, TI, TDE, TU> b;
    unsigned lo = 0;
    b.tdata = beatField<TD>(w, lo);
    lo += TD::_bitWidth;
    sc_bv<bytes> q;
    q = beatBits(w, lo, bytes);
    b.tstrb.sc_unpack(q);
    lo += bytes;
    q = beatBits(w, lo, bytes);
    b.tkeep.sc_unpack(q);
    lo += bytes;
    b.tlast = beatBits(w, lo, 1);
    lo += 1;
    b.tid = beatField<TI>(w, lo);
    lo += TI::_bitWidth;
    b.tdest = beatField<TDE>(w, lo);
    lo += TDE::_bitWidth;
    if constexpr (hasOptionalPayload<TU>) {
        b.tuser = beatField<TU>(w, lo);
    }
    return b;
}

// The clocks on which the RTL peer of a model sender, an RTL relay, accepts a
// beat: those its +relay_stall pattern allows. Empty under +rdy_mode=data.
inline std::function<bool(uint64_t)> asRelayAccepts(const config &cfg, unsigned stream)
{
    if (cfg.rdyMode == "data") {
        return {};
    }
    return [&cfg, stream](uint64_t c) { return stream == AS_LANE_N || ready(cfg.relayStall, cfg.seed, stream, c); };
}

// The clocks on which the RTL peer of a model relay, an RTL receiver, accepts
// a beat: those its +stall pattern allows, or every clock when its TREADY
// follows its own TVALID. Empty under +rdy_mode=data.
inline std::function<bool(uint64_t)> asRcvAccepts(const config &cfg, unsigned stream)
{
    if (cfg.rdyMode == "data") {
        return {};
    }
    return [&cfg, stream](uint64_t c) {
        return stream == AS_LANE_N || cfg.rdyMode == "comb" || ready(cfg.stall, cfg.seed, stream, c);
    };
}

template <class TD, class TI, class TDE, class TU>
struct asReader {
    axi4_stream_in<TD, TI, TDE, TU> &in_;
    const sc_in<bool> *clk_;
    bool paced_ = false;
    bool poll_ = false;
    bool pause_ = false;
    sc_event offered_;
    uint64_t k_ = 0;

    asReader(axi4_stream_in<TD, TI, TDE, TU> &in, unsigned stream) : in_(in), clk_(bfmClocks::of(in.get_interface()))
    {
        if (clk_ != nullptr) {
            paced_ = stream == AS_LANE_A && plusargSet("sc_paced");
            poll_ = stream == AS_LANE_A && plusargSet("sc_poll");
            pause_ = stream == AS_LANE_N && plusargSet("sc_pause");
        }
        if (poll_) {
            in_->setExternalEvent(&offered_);
        }
    }

    void read(asInfo<TD, TI, TDE, TU> &v)
    {
        if (pause_ && k_ == 8) {
            // Misuse control RV9: a reader that stalls a backpressure: false producer.
            wait(25, SC_NS);
        }
        while (poll_ && !in_->isActive()) {
            wait(offered_);
        }
        in_->receiveInfo(v);
        if (paced_) {
            // Misuse control G14: a model that waits on the clock between reads.
            wait(clk_->posedge_event());
        }
        k_++;
    }
};

// Sends the lane's beats in order. A send into a BFM must return at a point
// the BFM may return it, in a clock the RTL relay accepts. Only the first bad
// return is reported. Returns true when every send passed.
template <class TD, class TI, class TDE, class TU>
bool asSendLane(logBlock &log, const config &cfg, axi4_stream_out<TD, TI, TDE, TU> &out, unsigned stream,
                const std::string &label)
{
    const bool laneB = stream == AS_LANE_B;
    const bool drop = laneB && plusargSet("bad_drop");
    const uint64_t sends = cfg.n + (laneB && plusargSet("bad_extra") ? 1 : 0);
    const auto clock = benchClock::of(out.get_interface());
    const auto accepts = asRelayAccepts(cfg, stream);
    bool pass = true;
    for (uint64_t k = 0; k < sends; k++) {
        if (drop && k == cfg.faultAt) {
            continue;
        }
        const sc_time called = sc_time_stamp();
        out->sendInfo(beat<TD, TI, TDE, TU>(cfg.seed, stream, k));
        if (pass) {
            pass = checkReturn(log, cfg, clock.get(), called, label, accepts);
        }
    }
    return pass;
}

// Sends two lanes from one thread, the second in the time step the first
// returns, as a model that sends twice per input does (G18, and the R13
// control).
template <class TD, class TI, class TDE, class TU, class UD, class UI, class UDE, class UU>
void asSendPair(const config &cfg, axi4_stream_out<TD, TI, TDE, TU> &out1, unsigned stream1,
                axi4_stream_out<UD, UI, UDE, UU> &out2, unsigned stream2)
{
    for (uint64_t k = 0; k < cfg.n; k++) {
        out1->sendInfo(beat<TD, TI, TDE, TU>(cfg.seed, stream1, k));
        out2->sendInfo(beat<UD, UI, UDE, UU>(cfg.seed, stream2, k));
    }
}

// Forwards the lane for ever, checking each send as asSendLane() does against
// the RTL receiver's pattern.
template <class TD, class TI, class TDE, class TU>
void asRelayLane(logBlock &log, const config &cfg, axi4_stream_in<TD, TI, TDE, TU> &in,
                 axi4_stream_out<TD, TI, TDE, TU> &out, unsigned stream, const std::string &label)
{
    asReader<TD, TI, TDE, TU> reader(in, stream);
    const auto clock = benchClock::of(out.get_interface());
    const auto accepts = asRcvAccepts(cfg, stream);
    bool pass = true;
    asInfo<TD, TI, TDE, TU> v;
    while (true) {
        reader.read(v);
        const sc_time called = sc_time_stamp();
        out->sendInfo(v);
        if (pass) {
            pass = checkReturn(log, cfg, clock.get(), called, label, accepts);
        }
    }
}

// Reads one beat from each lane, then writes both from one thread, as
// asSendPair() does.
template <class TD, class TI, class TDE, class TU, class UD, class UI, class UDE, class UU>
void asRelayPair(axi4_stream_in<TD, TI, TDE, TU> &in1, axi4_stream_out<TD, TI, TDE, TU> &out1, unsigned stream1,
                 axi4_stream_in<UD, UI, UDE, UU> &in2, axi4_stream_out<UD, UI, UDE, UU> &out2, unsigned stream2)
{
    asReader<TD, TI, TDE, TU> reader1(in1, stream1);
    asReader<UD, UI, UDE, UU> reader2(in2, stream2);
    asInfo<TD, TI, TDE, TU> v1;
    asInfo<UD, UI, UDE, UU> v2;
    while (true) {
        reader1.read(v1);
        reader2.read(v2);
        out1->sendInfo(v1);
        out2->sendInfo(v2);
    }
}

// Reads the lane's n beats, checks each against the generator, and hands the
// result to finished. It then keeps reading, and any further beat is an
// error. Only the first mismatch of a lane is reported.
template <class TD, class TI, class TDE, class TU>
void asRcvLane(logBlock &log, const config &cfg, axi4_stream_in<TD, TI, TDE, TU> &in, unsigned stream,
               const std::string &label, const std::function<void(bool)> &finished)
{
    asReader<TD, TI, TDE, TU> reader(in, stream);
    bool pass = true;
    asInfo<TD, TI, TDE, TU> v;
    for (uint64_t k = 0; k < cfg.n; k++) {
        reader.read(v);
        const auto exp = beat<TD, TI, TDE, TU>(cfg.seed, stream, k);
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

#endif // AXI4STREAMLANES_H_
