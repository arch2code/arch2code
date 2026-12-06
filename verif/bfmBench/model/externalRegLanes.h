#ifndef EXTERNALREGLANES_H_
#define EXTERNALREGLANES_H_

// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// One lane of the external_reg bench's model sender, which plays the
// register handler, and model owner. Write k carries payload k, and the owner
// shows the written value inverted. One clock after the last write the owner
// shows a marker, payload n of ID 1, with no write (ER6); a model owner does
// so only on a port a src BFM serves, since a model sender has no clock to
// order the marker after its last read-back. The models run in zero time,
// and every timing pattern comes from the RTL. Faults on lane A:
//   +bad_extra    the sender makes n+1 writes
//   +sc_reg_wait  the owner waits a clock inside write n/2, on a port a src
//                 BFM serves (ER8)
// Include after bfmBenchShared.h.

namespace bfmBench {

template <class T>
T erMarker(const config &cfg, unsigned stream)
{
    return payload<T>(cfg.seed, stream, 1, cfg.n);
}

// Makes the lane's writes and checks the value read back after each. On a
// port a dst BFM serves it then waits for the marker the RTL owner shows, and
// sets waiting to what it waits for until the marker comes, for the block's
// end-of-simulation report. Only the first bad read-back is reported.
// Returns true when every read-back passed.
template <class T, class OUT>
bool erSendLane(logBlock &log, const config &cfg, OUT &out, unsigned stream, bool faults, const std::string &label,
                std::string &waiting)
{
    const uint64_t writes = cfg.n + (faults && plusargSet("bad_extra") ? 1 : 0);
    bool pass = true;
    for (uint64_t k = 0; k < writes; k++) {
        const T v = payload<T>(cfg.seed, stream, 0, k);
        out->reg_write_cmd(v);
        const T got = out->readNonBlocking();
        if (pass && !(got == invert(v))) {
            benchError(log, std::format("{} write {} reads back {}, expected {}", label, k, got.prt(), invert(v).prt()));
            pass = false;
        }
    }
    if (bfmClocks::of(out.get_interface()) != nullptr) {
        const T marker = erMarker<T>(cfg, stream);
        while (!(out->readNonBlocking() == marker)) {
            waiting = std::format("{} still waits for the marker {}; rdata shows {}", label, marker.prt(),
                                  out->readNonBlocking().prt());
            out->wait_mirror();
        }
        waiting.clear();
    }
    return pass;
}

// Owns the lane's register: takes each write, checks it against the
// sequence, publishes its value inverted, and hands the result to finished
// after the n-th. It keeps taking, and any further write is an error. Only the
// first mismatch is reported.
template <class T, class IN>
void erRcvLane(logBlock &log, const config &cfg, IN &in, unsigned stream, bool faults, const std::string &label,
               const std::function<void(bool)> &finished)
{
    const sc_in<bool> *clk = bfmClocks::of(in.get_interface());
    const bool regWait = faults && clk != nullptr && plusargSet("sc_reg_wait");
    bool pass = true;
    uint64_t taken = 0;
    for (uint64_t k = 0;; k++) {
        T v;
        in->read(v);
        if (k >= cfg.n) {
            benchError(log, std::format("{} write {} beyond the {} expected: {}", label, k, cfg.n, v.prt()));
        } else {
            const T exp = payload<T>(cfg.seed, stream, 0, k);
            log.logPrint([&]() { return std::format("XFER {} {} {}", label, k, v.prt()); }, LOG_DEBUG);
            if (pass && !(v == exp)) {
                benchError(log, std::format("{} write {} is {}, expected {}", label, k, v.prt(), exp.prt()));
                pass = false;
            }
        }
        if (regWait && k == cfg.faultAt) {
            wait(clk->posedge_event());
        }
        in->update_mirror(invert(v));
        taken = k + 1;
        if (k + 1 == cfg.n) {
            finished(pass);
            if (clk != nullptr) {
                // The marker, one clock after the last write. A write past the
                // n-th on that edge keeps its own value, whichever of the two
                // threads the edge wakes first.
                sc_spawn([&in, clk, &taken, n = cfg.n, marker = erMarker<T>(cfg, stream)]() {
                    wait(clk->posedge_event());
                    if (taken == n) {
                        in->update_mirror(marker);
                    }
                });
            }
        }
    }
}

} // namespace bfmBench

#endif // EXTERNALREGLANES_H_
