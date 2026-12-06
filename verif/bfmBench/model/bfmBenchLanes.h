#ifndef BFMBENCHLANES_H_
#define BFMBENCHLANES_H_

// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// One lane of a rdy_vld model sender, relay or receiver. The models run in
// zero time: every timing pattern comes from the RTL. Some plusargs change
// how a model uses a port that a BFM serves, and only such a port, so a
// model-to-model channel never changes:
//   +sc_paced  waits for the BFM clock after each read on lane A (G14)
//   +sc_poll   reads lane A only while isActive() is true (G11)
//   +sc_pause  stops reading lane N once, for 25 ns, at transfer 8 (RV9)
// Unless +no_rate is set, a write to a port a BFM serves must return at the
// sample point, one time-resolution step before the falling edge (G7).

#include <cstdint>
#include <format>
#include <string>
#include "systemc.h"
#include "logging.h"
#include "rdy_vld_channel.h"
#include "bfmContractCheck.h"
#include "bfmBenchGen.h"

namespace bfmBenchGen {

// The project clock's period (prj/project.yaml); the Verilated wrapper's
// clock rises at whole periods from time 0.
constexpr unsigned CLOCK_NS = 10;

// A failed bench check. The run continues so the other lanes still report;
// the rules file fails the run on the BENCH_ERROR line.
inline void benchError(logBlock &log, const std::string &msg)
{
    log.logPrint("BENCH_ERROR " + msg, LOG_ALWAYS);
    errorCode::fail("BENCH_ERROR " + msg);
}

// G7: a write a dst BFM completes returns at the sample point of the clock
// whose closing edge takes the beat. False, reported, when it does not.
inline bool checkReturn(logBlock &log, sc_interface *chnl, const std::string &label)
{
    if (plusargSet("no_rate") || bfmClocks::of(chnl) == nullptr) {
        return true;
    }
    const uint64_t period = sc_time(CLOCK_NS, SC_NS).value();
    const uint64_t at = sc_time_stamp().value() + sc_get_time_resolution().value();
    if (at % period != period / 2) {
        benchError(log, std::format("{} write returned at {}, not at a sample point", label, sc_time_stamp().to_string()));
        return false;
    }
    return true;
}

template <class T>
struct laneReader {
    rdy_vld_in<T> &in_;
    const sc_in<bool> *clk_;
    bool paced_ = false;
    bool poll_ = false;
    bool pause_ = false;
    sc_event offered_;
    uint64_t k_ = 0;

    laneReader(rdy_vld_in<T> &in, unsigned lane) : in_(in), clk_(bfmClocks::of(in.get_interface()))
    {
        if (clk_ != nullptr) {
            paced_ = lane == LANE_A && plusargSet("sc_paced");
            poll_ = lane == LANE_A && plusargSet("sc_poll");
            pause_ = lane == LANE_N && plusargSet("sc_pause");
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
        in_->read(v);
        if (paced_) {
            // Misuse control G14: a model that waits on the clock between reads.
            wait(clk_->posedge_event());
        }
        k_++;
    }
};

// Writes the lane's n payloads in order. Only the first late return of a lane
// is reported. Returns true when every write returned on time.
template <class T>
bool sendLane(logBlock &log, rdy_vld_out<T> &out, unsigned lane, const std::string &label)
{
    const uint64_t n = transfers();
    bool pass = true;
    for (uint64_t k = 0; k < n; k++) {
        out->write(payload<T>(seed(), lane, k));
        if (pass) {
            pass = checkReturn(log, out.get_interface(), label);
        }
    }
    return pass;
}

// Sends two lanes from one thread, the second in the time step the first
// returns, as a model that sends twice per input does (G18, and the R13
// control). The second write starts at the first one's sample point.
template <class T, class U>
void sendPair(rdy_vld_out<T> &out1, unsigned lane1, rdy_vld_out<U> &out2, unsigned lane2)
{
    const uint64_t n = transfers();
    for (uint64_t k = 0; k < n; k++) {
        out1->write(payload<T>(seed(), lane1, k));
        out2->write(payload<U>(seed(), lane2, k));
    }
}

// Forwards the lane for ever. Only the first late return is reported.
template <class T>
void relayLane(logBlock &log, rdy_vld_in<T> &in, rdy_vld_out<T> &out, unsigned lane, const std::string &label)
{
    laneReader<T> reader(in, lane);
    bool onTime = true;
    T v;
    while (true) {
        reader.read(v);
        out->write(v);
        if (onTime) {
            onTime = checkReturn(log, out.get_interface(), label);
        }
    }
}

// Reads one beat from each lane, then writes both from one thread, as
// sendPair() does.
template <class T, class U>
void relayPair(rdy_vld_in<T> &in1, rdy_vld_out<T> &out1, unsigned lane1,
               rdy_vld_in<U> &in2, rdy_vld_out<U> &out2, unsigned lane2)
{
    laneReader<T> reader1(in1, lane1);
    laneReader<U> reader2(in2, lane2);
    T v1;
    U v2;
    while (true) {
        reader1.read(v1);
        reader2.read(v2);
        out1->write(v1);
        out2->write(v2);
    }
}

// Reads the lane's n payloads and checks each against the generator. Only the
// first mismatch of a lane is reported. Returns true when every beat matched.
template <class T>
bool rcvLane(logBlock &log, rdy_vld_in<T> &in, unsigned lane, const std::string &label)
{
    const uint64_t n = transfers();
    laneReader<T> reader(in, lane);
    bool pass = true;
    T v;
    for (uint64_t k = 0; k < n; k++) {
        reader.read(v);
        const T exp = payload<T>(seed(), lane, k);
        log.logPrint([&]() { return std::format("XFER {} {} {}", label, k, v.prt()); }, LOG_DEBUG);
        if (pass && !(v == exp)) {
            benchError(log, std::format("{} transfer {} is {}, expected {}", label, k, v.prt(), exp.prt()));
            pass = false;
        }
    }
    return pass;
}

} // namespace bfmBenchGen

#endif // BFMBENCHLANES_H_
