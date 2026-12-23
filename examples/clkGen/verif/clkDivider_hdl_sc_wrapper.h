#ifndef CLKDIVIDER_HDL_SC_WRAPPER_H_
#define CLKDIVIDER_HDL_SC_WRAPPER_H_

#include "systemc.h"
#include "instanceFactory.h"

// GENERATED_CODE_PARAM --block=clkDivider
// GENERATED_CODE_BEGIN --template=module_hdl_sc_wrapper --section=preamble
#include "systemc.h"
#include "blockBase.h"
import clkGen_clkDivider.base;

// A non-templated wrapper names its RTL top concretely, so it includes the
// simulator's DUT header directly.
#if defined(VCS_DUT)
#include "clkDivider_hdl_sv_wrapper.h"
#elif defined(XCELIUM_DUT)
#include "clkDivider_hdl_sv_wrapper_xcelium.h"
#elif defined(QUESTA_DUT)
#include "clkDivider_hdl_sv_wrapper_questa.h"
#else
#include "VclkDivider_hdl_sv_wrapper.h"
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
class clkDivider_hdl_sc_wrapper: public sc_module, public blockBase, public clkDividerBase {

public:

#if defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
    clkDivider_hdl_sv_wrapper *dut_hdl;
#else
    VclkDivider_hdl_sv_wrapper *dut_hdl;
#endif

    a2c_clock_signal clkRef;
    a2c_clock_signal clkDiv;
    a2c_clock_signal clkDivBy2;

    

    SC_HAS_PROCESS (clkDivider_hdl_sc_wrapper);

    clkDivider_hdl_sc_wrapper(sc_module_name modulename, const char *variant, blockBaseMode bbMode) :
        sc_module(modulename),
        blockBase("clkDivider_hdl_sc_wrapper", name(), bbMode),
        clkDividerBase(name(), variant),
        clkRef("clkRef"),
        clkDiv("clkDiv"),
        clkDivBy2("clkDivBy2"),
        rstRef_n("rstRef_n", A2C_HDL_RESET_BORN),
        rstDivRaw_n("rstDivRaw_n", A2C_HDL_RESET_BORN),
        clkRef_half_(sc_time(10, SC_NS) / 2)
    {
#if defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
        dut_hdl = new clkDivider_hdl_sv_wrapper("dut_hdl");
#else
        dut_hdl = new VclkDivider_hdl_sv_wrapper("dut_hdl");
#endif

        dut_hdl->clkRef(clkRef);
        dut_hdl->clkDiv(clkDiv);
        dut_hdl->clkDivBy2(clkDivBy2);
        dut_hdl->rstRef_n(rstRef_n);
        dut_hdl->rstDivRaw_n(rstDivRaw_n);

        

        clkRef.write(A2C_HDL_CLOCK_START);
        clock_gen_clkRef_fall_->gatable = clock_gen_gatable();
        clock_gen_clkRef_fall_->sharedTiming = !clock_gen_clkRef_fall_->gatable;
        if (clock_gen_gatable()) { SC_THREAD(clock_gen_clkRef); } else { SC_METHOD(clock_gen_clkRef__m); }
        SC_THREAD(reset_driver_rstRef_n);
        SC_METHOD(clkDiv_edge_count); sensitive << clkDiv.value_changed_event(); dont_initialize();
        SC_METHOD(clkDivBy2_edge_count); sensitive << clkDivBy2.value_changed_event(); dont_initialize();
        SC_METHOD(rstDivRaw_n_release_track); sensitive << rstDivRaw_n.value_changed_event(); dont_initialize();

        end_ctor_init();

    }

public:

#ifdef VERILATOR
    void vl_trace(VerilatedVcdC* tfp, int levels, int options = 0) override {
        clock_gen_clkRef_fall_->sleepBlocked = true;
        dut_hdl->trace(tfp, levels, options);
    }
#endif

    // An output clock with no edge or an output reset never released is
    // reported at end of run rather than left to a silent, activity-free run.
    void end_of_simulation() override {
        if (!clkDiv_edges_) { std::cerr << "warning: clock 'clkDiv' produced no edge by end of run" << std::endl; }
        if (!clkDivBy2_edges_) { std::cerr << "warning: clock 'clkDivBy2' produced no edge by end of run" << std::endl; }
        if (!rstDivRaw_n_released_) { std::cerr << "warning: output reset 'rstDivRaw_n' was never observed to release during the run" << std::endl; }
    }

private:

    

    sc_signal<bool> rstRef_n;
    sc_signal<bool> rstDivRaw_n;
    sc_time clkRef_half_;
    int clkDiv_edges_ = 0;
    int clkDivBy2_edges_ = 0;
    bool rstDivRaw_n_released_ = false;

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

    void clock_gen_clkRef() { clock_gen(clkRef, clkRef_half_, clock_gen_clkRef_fall_); }
    bool clock_gen_clkRef_started_ = false;
    bfmDirectFall::rec *clock_gen_clkRef_fall_ = bfmDirectFall::add(&clkRef);
    void clock_gen_clkRef__m() { clock_step(clkRef, clkRef_half_, clock_gen_clkRef_started_, clock_gen_clkRef_fall_); }
    void reset_driver_rstRef_n() { reset_driver(rstRef_n, clkRef, 3); }
    void clkDiv_edge_count() { clkDiv_edges_++; }
    void clkDivBy2_edge_count() { clkDivBy2_edges_++; }
    void rstDivRaw_n_release_track() { if (rstDivRaw_n.read()) rstDivRaw_n_released_ = true; }

// GENERATED_CODE_END

    // Callback executed at the end of module constructor
    void end_ctor_init() {
        // Register synchLock,...
    }

};

#endif // CLKDIVIDER_HDL_SC_WRAPPER_H_
