#ifndef MEMORYLANES_H_
#define MEMORYLANES_H_

// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// One lane of the memory bench's model sender and receiver. Both play the
// same seeded access sequence, memAccess(), which rtl/memoryLanes.sv also
// gives: the first ME_DEPTH accesses write every word, then reads and writes
// come at random, and an odd access sometimes reads the word the access
// before it named, so a read straight after a write to its word occurs
// (ME2). The sender checks each read's word against its own copy of the
// words; the receiver checks each access against the sequence and serves it.
// The models run in zero time, and every timing pattern comes from the RTL.
// Faults on lane A:
//   +bad_extra     the sender makes n+1 accesses
//   +sc_mem_wait   the receiver waits a clock before it completes the first
//                  read from access n/2 on, on a port a src BFM serves (ME6)
//   +sc_mem_late   as +sc_mem_wait, but it waits one time-resolution step,
//                  so the read data still reaches the pins before the
//                  falling edge (ME10)
//   +sc_mem_wwait  the receiver waits four falling edges before it takes
//                  the first of three writes in a row from access n/2 on, so
//                  the BFM does not take the third, on a port a src BFM
//                  serves (ME11)
// Include after bfmBenchShared.h.

namespace bfmBench {

struct memAccessSt {
    bool write;
    unsigned addr;
};

// Access k of a lane: whether it writes, and the word it names. A write's
// data is payload k.
inline memAccessSt memAccess(uint64_t seed, unsigned stream, uint64_t k)
{
    const uint64_t depth = bfmBench_memory_ns::ME_DEPTH;
    if (k < depth) {
        return {true, unsigned(k)};
    }
    auto rnd = [&](uint64_t j) { return mix(seed ^ 0x6d65'6d00ull ^ (uint64_t(stream) << 56) ^ j); };
    auto slot = [&](uint64_t j) { return j < depth ? unsigned(j) : unsigned((rnd(j) >> 4) % depth); };
    const uint64_t r = rnd(k);
    if ((k & 1) && (r & 1)) {
        return {false, slot(k - 1)};
    }
    return {bool((r >> 1) & 1), slot(k)};
}

template <class T>
std::string memPrt(const memAccessSt &a, const T &data)
{
    return a.write ? std::format("write {} {}", a.addr, data.prt()) : std::format("read {}", a.addr);
}

// Plays the lane's accesses and checks each read against the words written
// so far. Only the first bad read is reported. Returns true when every read
// passed.
template <class T, class OUT>
bool memSendLane(logBlock &log, const config &cfg, OUT &out, unsigned stream, bool faults, const std::string &label)
{
    const uint64_t accesses = cfg.n + (faults && plusargSet("bad_extra") ? 1 : 0);
    std::array<T, bfmBench_memory_ns::ME_DEPTH> words{};
    bool pass = true;
    for (uint64_t k = 0; k < accesses; k++) {
        const memAccessSt a = memAccess(cfg.seed, stream, k);
        bfmBench_memory_ns::meAddrSt addr;
        addr.a = a.addr;
        T data = payload<T>(cfg.seed, stream, 0, k);
        out->request(a.write, addr, data);
        if (a.write) {
            words[a.addr] = data;
        } else if (pass && !(data == words[a.addr])) {
            benchError(log, std::format("{} read {} of word {} is {}, expected {}", label, k, a.addr, data.prt(),
                                        words[a.addr].prt()));
            pass = false;
        }
    }
    return pass;
}

// Serves the lane's accesses from its own words and checks each against the
// sequence, then hands the result to finished. It keeps serving, and any
// further access is an error. Only the first mismatch is reported.
template <class T, class IN>
void memRcvLane(logBlock &log, const config &cfg, IN &in, unsigned stream, bool faults, const std::string &label,
                const std::function<void(bool)> &finished)
{
    const sc_in<bool> *clk = bfmClocks::of(in.get_interface());
    const bool memWait = faults && clk != nullptr && plusargSet("sc_mem_wait");
    const bool memLate = faults && clk != nullptr && plusargSet("sc_mem_late");
    const bool memWWait = faults && clk != nullptr && plusargSet("sc_mem_wwait");
    bool waited = false;
    std::array<T, bfmBench_memory_ns::ME_DEPTH> words{};
    bool pass = true;
    for (uint64_t k = 0;; k++) {
        bool write;
        bfmBench_memory_ns::meAddrSt addr;
        T data;
        // Under +sc_mem_wwait the receiver stays out of reqReceive() for four
        // falling edges before the first write from access n/2 on that two
        // more writes follow. The channel holds one posted write, so the
        // BFM's request for the write after it waits across the edge of the
        // third, whose access it does not take, and no read is late.
        if (memWWait && !waited && k >= cfg.faultAt && k + 2 < cfg.n && memAccess(cfg.seed, stream, k).write &&
            memAccess(cfg.seed, stream, k + 1).write && memAccess(cfg.seed, stream, k + 2).write) {
            waited = true;
            for (int i = 0; i < 4; i++) {
                wait(clk->negedge_event());
            }
        }
        in->reqReceive(write, addr, data);
        const memAccessSt got{write, unsigned(addr.a)};
        if (k >= cfg.n) {
            benchError(log, std::format("{} access {} beyond the {} expected: {}", label, k, cfg.n, memPrt(got, data)));
        } else {
            const memAccessSt exp = memAccess(cfg.seed, stream, k);
            const T expData = payload<T>(cfg.seed, stream, 0, k);
            log.logPrint([&]() { return std::format("XFER {} {} {}", label, k, memPrt(got, data)); }, LOG_DEBUG);
            if (pass && (got.write != exp.write || got.addr != exp.addr || (write && !(data == expData)))) {
                benchError(log, std::format("{} access {} is {}, expected {}", label, k, memPrt(got, data),
                                            memPrt(exp, expData)));
                pass = false;
            }
        }
        if (write) {
            words[got.addr % bfmBench_memory_ns::ME_DEPTH] = data;
        } else {
            if ((memWait || memLate) && !waited && k >= cfg.faultAt) {
                waited = true;
                if (memWait) {
                    wait(clk->posedge_event());
                } else {
                    wait(sc_get_time_resolution());
                }
            }
            in->complete(words[got.addr % bfmBench_memory_ns::ME_DEPTH]);
        }
        if (k + 1 == cfg.n) {
            finished(pass);
        }
    }
}

} // namespace bfmBench

#endif // MEMORYLANES_H_
