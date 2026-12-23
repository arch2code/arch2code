#ifndef RSTSYNC_HDL_SC_WRAPPER_H_
#define RSTSYNC_HDL_SC_WRAPPER_H_

#include "systemc.h"
#include "instanceFactory.h"

// GENERATED_CODE_PARAM --block=rstSync
// GENERATED_CODE_BEGIN --template=module_hdl_sc_wrapper --section=preamble
#include "systemc.h"
#include "blockBase.h"
import clkGen_rstSync.base;

// A non-templated wrapper names its RTL top concretely, so it includes the
// simulator's DUT header directly.
#if defined(VCS_DUT)
#include "rstSync_hdl_sv_wrapper.h"
#elif defined(XCELIUM_DUT)
#include "rstSync_hdl_sv_wrapper_xcelium.h"
#elif defined(QUESTA_DUT)
#include "rstSync_hdl_sv_wrapper_questa.h"
#else
#include "VrstSync_hdl_sv_wrapper.h"
#endif
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=module_hdl_sc_wrapper --section=hdl_sc_wrapper_class

#ifdef VERILATOR
#include "verilated_vcd_c.h"
#endif

#include "socketSync.h"
// clock_step() and toggle_clock() run the BFMs' falling-edge callbacks
// (bfmDirectFall), also in a wrapper with no BFM header.
#include "bfmClockEdge.h"
// Time-0 levels of the generated clocks and resets. The 4-state simulators
// start the clocks low with the resets asserted, so no flop sees a clock edge
// at time 0 while its reset is X; Verilator keeps a rising clock edge and a
// reset negedge at time 0, which its 2-state flops need to be reset then.
#if defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
#define A2C_HDL_CLOCK_START false
#define A2C_HDL_RESET_BORN false
#else
#define A2C_HDL_CLOCK_START true
#define A2C_HDL_RESET_BORN true
#endif
class rstSync_hdl_sc_wrapper: public sc_module, public blockBase, public rstSyncBase {

public:

#if defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
    rstSync_hdl_sv_wrapper *dut_hdl;
#else
    VrstSync_hdl_sv_wrapper *dut_hdl;
#endif

    a2c_clock_signal clk;

    

    SC_HAS_PROCESS (rstSync_hdl_sc_wrapper);

    rstSync_hdl_sc_wrapper(sc_module_name modulename, const char *variant, blockBaseMode bbMode) :
        sc_module(modulename),
        blockBase("rstSync_hdl_sc_wrapper", name(), bbMode),
        rstSyncBase(name(), variant),
        clk("clk"),
        rstIn_n("rstIn_n", A2C_HDL_RESET_BORN),
        rstOut_n("rstOut_n", A2C_HDL_RESET_BORN),
        clk_half_(sc_time(20, SC_NS) / 2)
    {
#if defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
        dut_hdl = new rstSync_hdl_sv_wrapper("dut_hdl");
#else
        dut_hdl = new VrstSync_hdl_sv_wrapper("dut_hdl");
#endif

        dut_hdl->clk(clk);
        dut_hdl->rstIn_n(rstIn_n);
        dut_hdl->rstOut_n(rstOut_n);

        

        clk.write(A2C_HDL_CLOCK_START);
        clock_gen_clk_fall_->gatable = clock_gen_gatable();
        clock_gen_clk_fall_->sharedTiming = !clock_gen_clk_fall_->gatable;
        if (clock_gen_gatable()) { SC_THREAD(clock_gen_clk); } else { SC_METHOD(clock_gen_clk__m); }
        SC_THREAD(reset_driver_rstIn_n);
        SC_METHOD(rstOut_n_release_track); sensitive << rstOut_n.value_changed_event(); dont_initialize();

        end_ctor_init();

    }

public:

#ifdef VERILATOR
    void vl_trace(VerilatedVcdC* tfp, int levels, int options = 0) override {
        clock_gen_clk_fall_->sleepBlocked = true;
        dut_hdl->trace(tfp, levels, options);
    }
#endif

    // An output clock with no edge or an output reset never released is
    // reported at end of run rather than left to a silent, activity-free run.
    void end_of_simulation() override {
        if (!rstOut_n_released_) { std::cerr << "warning: output reset 'rstOut_n' was never observed to release during the run" << std::endl; }
    }

private:

    

    sc_signal<bool> rstIn_n;
    sc_signal<bool> rstOut_n;
    sc_time clk_half_;
    bool rstOut_n_released_ = false;

    // Free-run: toggle every half period until gated lockstep begins. Gated
    // lockstep: the quantum thread broadcasts one edge request per
    // socketSyncClockHalfPeriod() of advanced time, and a clock toggles once
    // its own half period has accumulated, so a slower clock keeps its period
    // at quantum resolution and no clock can free-run during wait(ack). A half
    // period that is not a whole number of lockstep steps would be silently
    // moved onto the step grid, so it is fatal on entry to gated mode. Losing
    // the sync link ends gating for good and wakes the gated wait without an
    // edge, so the clock returns to free-running.
    // The free-running clock_gen() as a method, one timed trigger per half
    // period and no thread switch, for a run in which gating cannot start
    // (clock_gen_gatable()). The first call, at initialization, arms it, as
    // clock_gen() first waits, and records time 0 as the first rise of a clock
    // that starts high. A clock woken in a nominal high phase its pin skipped
    // ends that phase at the nominal fall with no pin change
    // (a2c_clock_signal::endVirtualHigh()).
    void clock_step(a2c_clock_signal &sig, const sc_time &half, bool &started, bfmDirectFall::rec *fall) {
        if (fall && fall->resuming) {
            fall->resuming = false;
            const sc_time now = sc_time_stamp();
            if (now < fall->nextEdgeAt) {
                next_trigger(fall->nextEdgeAt - now);
                return;
            }
        }
        if (started && fall && fall->fallPending) {
            sig.endVirtualHigh();
            fall->onFall();
            if (fall->trySleep()) {
                next_trigger(fall->wakeEvent);
            } else {
                next_trigger(half);
            }
            return;
        }
        if (!started && fall && A2C_HDL_CLOCK_START) {
            fall->onRise(half);
        }
        if (started) {
            const bool rising = !sig.pinValue();
            sig.write(rising);
            if (rising) {
                if (fall) {
                    fall->onRise(half);
                }
            } else {
                if (fall) {
                    fall->onFall();
                    if (fall->trySleep()) {
                        next_trigger(fall->wakeEvent);
                        return;
                    }
                }
            }
        }
        started = true;
        if (socketSyncTimeGated()) {
            Q_ASSERT(false, std::string("clock ") + sig.name() + " runs free while lockstep gating has started: "
                     "the sync socket was not connected when the design was built. Connect it before the "
                     "testbench builds the design.");
            return;
        }
        next_trigger(half);
    }
    // Gating can start only with lockstep on and the sync socket connected.
    static bool clock_gen_gatable() {
        return socketSyncLockstepEnabled() && socketSyncSocketConnected();
    }
    // Writes the clock's next level. A fall runs the falling-edge callbacks of
    // BFMs on this clock, fall (bfmDirectFall in bfmClockEdge.h).
    void toggle_clock(sc_signal<bool> &sig, const bfmDirectFall::rec *fall) {
        const bool rising = !sig.read();
        sig.write(rising);
        if (!rising) {
            bfmDirectFall::run(fall);
        }
    }
    void clock_gen(sc_signal<bool> &sig, const sc_time &half, const bfmDirectFall::rec *fall) {
        while (!socketSyncTimeGated()) {
            wait(half);
            toggle_clock(sig, fall);
        }
        const sc_time step = socketSyncClockHalfPeriod();
        Q_ASSERT(half.value() % step.value() == 0,
                 std::string("clock ") + sig.name() + " half period "
                 + half.to_string() + " is not a whole multiple of the lockstep step "
                 + step.to_string() + "; lockstep co-simulation cannot represent it. "
                 "Declare a period that is a whole multiple of " + (step + step).to_string()
                 + ", or set PYSOCKET_LOCKSTEP=0 to run free-running.");
        sc_time gated = SC_ZERO_TIME;
        while (true) {
            socketSyncWaitClockEdge();
            if (!socketSyncTimeGated()) {
                break;
            }
            gated += step;
            if (gated >= half) {
                gated -= half;
                toggle_clock(sig, fall);
            }
        }
        while (true) {
            wait(half);
            toggle_clock(sig, fall);
        }
    }

    // Lockstep with a connected partner: follow socketSyncRstN (boot release
    // and mid-sim MSG_RESET) and never wait on a clock, since gated time does
    // not advance before the first quantum. Otherwise assert, hold for the
    // declared releaseCycles edges of the reset's own clock, then release.
    // The clock parameter is named reset_driver_clk, not clk: a block whose
    // own default clock is literally named clk declares a same-named member,
    // which a parameter named clk would otherwise shadow (-Wshadow).
    void reset_driver(sc_signal<bool> &rst, sc_signal<bool> &reset_driver_clk, int cycles) {
        bfmClockActive _rstAct(reset_driver_clk);
        if (socketSyncLockstepActive()) {
            rst.write(socketSyncRstN());
            while (true) {
                wait(socketSyncRstNEvent());
                rst.write(socketSyncRstN());
            }
        } else {
            rst.write(false);
            for (int cycle = 0; cycle < cycles; cycle++) {
                wait(reset_driver_clk.posedge_event());
            }
            rst.write(true);
        }
    }

    void clock_gen_clk() { clock_gen(clk, clk_half_, clock_gen_clk_fall_); }
    bool clock_gen_clk_started_ = false;
    bfmDirectFall::rec *clock_gen_clk_fall_ = bfmDirectFall::add(&clk);
    void clock_gen_clk__m() { clock_step(clk, clk_half_, clock_gen_clk_started_, clock_gen_clk_fall_); }
    void reset_driver_rstIn_n() { reset_driver(rstIn_n, clk, 3); }
    void rstOut_n_release_track() { if (rstOut_n.read()) rstOut_n_released_ = true; }

// GENERATED_CODE_END

    // Callback executed at the end of module constructor
    void end_ctor_init() {
        // Register synchLock,...
    }

};

#endif // RSTSYNC_HDL_SC_WRAPPER_H_
