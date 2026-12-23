#ifndef RDYVLDENDS_HDL_SC_WRAPPER_H_
#define RDYVLDENDS_HDL_SC_WRAPPER_H_

// GENERATED_CODE_PARAM --block=rdyVldEnds
// GENERATED_CODE_BEGIN --template=module_hdl_sc_wrapper --section=preamble
#include "systemc.h"
#include "blockBase.h"
import bfmBench_rdyVldEnds.base;

// A non-templated wrapper names its RTL top concretely, so it includes the
// simulator's DUT header directly.
#if defined(VCS_DUT)
#include "rdyVldEnds_hdl_sv_wrapper.h"
#elif defined(XCELIUM_DUT)
#include "rdyVldEnds_hdl_sv_wrapper_xcelium.h"
#elif defined(QUESTA_DUT)
#include "rdyVldEnds_hdl_sv_wrapper_questa.h"
#else
#include "VrdyVldEnds_hdl_sv_wrapper.h"
#endif
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=module_hdl_sc_wrapper --section=hdl_sc_wrapper_class

#ifdef VERILATOR
#include "verilated_vcd_c.h"
#endif
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
#include "push_ack_bfm.h"
#include "rdy_vld_bfm.h"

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
class rdyVldEnds_hdl_sc_wrapper: public sc_module, public blockBase, public rdyVldEndsBase {

public:

#if defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
    rdyVldEnds_hdl_sv_wrapper *dut_hdl;
#else
    VrdyVldEnds_hdl_sv_wrapper *dut_hdl;
#endif

    a2c_clock_signal clk;

    rdy_vld_src_bfm<pay1St, bool> outA_bfm_inst;
    rdy_vld_src_bfm<pay37St, sc_bv<37>> outB_bfm_inst;
    rdy_vld_src_bfm<pay130St, sc_bv<130>> outC_bfm_inst;
    rdy_vld_src_bfm<pay37St, sc_bv<37>> outN_bfm_inst;
    rdy_vld_src_bfm<pay64St, sc_bv<64>> outM1_bfm_inst;
    rdy_vld_src_bfm<pay64St, sc_bv<64>> outM2_bfm_inst;
    rdy_vld_src_bfm<pay64St, sc_bv<64>> outM4_bfm_inst;
    rdy_vld_dst_bfm<pay1St, bool> inA_bfm_inst;
    rdy_vld_dst_bfm<pay37St, sc_bv<37>> inB_bfm_inst;
    rdy_vld_dst_bfm<pay130St, sc_bv<130>> inC_bfm_inst;
    rdy_vld_dst_bfm<pay37St, sc_bv<37>> inN_bfm_inst;
    rdy_vld_dst_bfm<pay64St, sc_bv<64>> inM1_bfm_inst;
    rdy_vld_dst_bfm<pay64St, sc_bv<64>> inM2_bfm_inst;
    rdy_vld_dst_bfm<pay64St, sc_bv<64>> inM4_bfm_inst;
    push_ack_src_bfm<doneSt, sc_bv<2>> sndDone_bfm_inst;
    push_ack_src_bfm<doneSt, sc_bv<2>> rcvDone_bfm_inst;

    SC_HAS_PROCESS (rdyVldEnds_hdl_sc_wrapper);

    rdyVldEnds_hdl_sc_wrapper(sc_module_name modulename, const char *variant, blockBaseMode bbMode) :
        sc_module(modulename),
        blockBase("rdyVldEnds_hdl_sc_wrapper", name(), bbMode),
        rdyVldEndsBase(name(), variant),
        clk("clk"),
        outA_bfm_inst("outA_bfm_inst"),
        outB_bfm_inst("outB_bfm_inst"),
        outC_bfm_inst("outC_bfm_inst"),
        outN_bfm_inst("outN_bfm_inst"),
        outM1_bfm_inst("outM1_bfm_inst"),
        outM2_bfm_inst("outM2_bfm_inst"),
        outM4_bfm_inst("outM4_bfm_inst"),
        inA_bfm_inst("inA_bfm_inst"),
        inB_bfm_inst("inB_bfm_inst"),
        inC_bfm_inst("inC_bfm_inst"),
        inN_bfm_inst("inN_bfm_inst"),
        inM1_bfm_inst("inM1_bfm_inst"),
        inM2_bfm_inst("inM2_bfm_inst"),
        inM4_bfm_inst("inM4_bfm_inst"),
        sndDone_bfm_inst("sndDone_bfm_inst"),
        rcvDone_bfm_inst("rcvDone_bfm_inst"),
        rst_n("rst_n", A2C_HDL_RESET_BORN),
        clk_half_(sc_time(10, SC_NS) / 2)
    {
#if defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
        dut_hdl = new rdyVldEnds_hdl_sv_wrapper("dut_hdl");
#else
        dut_hdl = new VrdyVldEnds_hdl_sv_wrapper("dut_hdl");
#endif

        dut_hdl->outA_vld(outA_hdl_inst.vld);
        dut_hdl->outA_data(outA_hdl_inst.data);
        dut_hdl->outA_rdy(outA_hdl_inst.rdy);
        dut_hdl->outB_vld(outB_hdl_inst.vld);
        dut_hdl->outB_data(outB_hdl_inst.data);
        dut_hdl->outB_rdy(outB_hdl_inst.rdy);
        dut_hdl->outC_vld(outC_hdl_inst.vld);
        dut_hdl->outC_data(outC_hdl_inst.data);
        dut_hdl->outC_rdy(outC_hdl_inst.rdy);
        dut_hdl->outN_vld(outN_hdl_inst.vld);
        dut_hdl->outN_data(outN_hdl_inst.data);
        dut_hdl->outN_rdy(outN_hdl_inst.rdy);
        dut_hdl->outM1_vld(outM1_hdl_inst.vld);
        dut_hdl->outM1_data(outM1_hdl_inst.data);
        dut_hdl->outM1_rdy(outM1_hdl_inst.rdy);
        dut_hdl->outM2_vld(outM2_hdl_inst.vld);
        dut_hdl->outM2_data(outM2_hdl_inst.data);
        dut_hdl->outM2_rdy(outM2_hdl_inst.rdy);
        dut_hdl->outM4_vld(outM4_hdl_inst.vld);
        dut_hdl->outM4_data(outM4_hdl_inst.data);
        dut_hdl->outM4_rdy(outM4_hdl_inst.rdy);
        dut_hdl->inA_vld(inA_hdl_inst.vld);
        dut_hdl->inA_data(inA_hdl_inst.data);
        dut_hdl->inA_rdy(inA_hdl_inst.rdy);
        dut_hdl->inB_vld(inB_hdl_inst.vld);
        dut_hdl->inB_data(inB_hdl_inst.data);
        dut_hdl->inB_rdy(inB_hdl_inst.rdy);
        dut_hdl->inC_vld(inC_hdl_inst.vld);
        dut_hdl->inC_data(inC_hdl_inst.data);
        dut_hdl->inC_rdy(inC_hdl_inst.rdy);
        dut_hdl->inN_vld(inN_hdl_inst.vld);
        dut_hdl->inN_data(inN_hdl_inst.data);
        dut_hdl->inN_rdy(inN_hdl_inst.rdy);
        dut_hdl->inM1_vld(inM1_hdl_inst.vld);
        dut_hdl->inM1_data(inM1_hdl_inst.data);
        dut_hdl->inM1_rdy(inM1_hdl_inst.rdy);
        dut_hdl->inM2_vld(inM2_hdl_inst.vld);
        dut_hdl->inM2_data(inM2_hdl_inst.data);
        dut_hdl->inM2_rdy(inM2_hdl_inst.rdy);
        dut_hdl->inM4_vld(inM4_hdl_inst.vld);
        dut_hdl->inM4_data(inM4_hdl_inst.data);
        dut_hdl->inM4_rdy(inM4_hdl_inst.rdy);
        dut_hdl->sndDone_push(sndDone_hdl_inst.push);
        dut_hdl->sndDone_data(sndDone_hdl_inst.data);
        dut_hdl->sndDone_ack(sndDone_hdl_inst.ack);
        dut_hdl->rcvDone_push(rcvDone_hdl_inst.push);
        dut_hdl->rcvDone_data(rcvDone_hdl_inst.data);
        dut_hdl->rcvDone_ack(rcvDone_hdl_inst.ack);
        dut_hdl->clk(clk);
        dut_hdl->rst_n(rst_n);

        outA_bfm_inst.if_p(this->outA);
        outA_bfm_inst.hdl_if_p(outA_hdl_inst);
        outA_bfm_inst.clk(clk);
        outA_bfm_inst.rst_n(rst_n);

        outB_bfm_inst.if_p(this->outB);
        outB_bfm_inst.hdl_if_p(outB_hdl_inst);
        outB_bfm_inst.clk(clk);
        outB_bfm_inst.rst_n(rst_n);

        outC_bfm_inst.if_p(this->outC);
        outC_bfm_inst.hdl_if_p(outC_hdl_inst);
        outC_bfm_inst.clk(clk);
        outC_bfm_inst.rst_n(rst_n);

        outN_bfm_inst.if_p(this->outN);
        outN_bfm_inst.hdl_if_p(outN_hdl_inst);
        outN_bfm_inst.clk(clk);
        outN_bfm_inst.rst_n(rst_n);

        outM1_bfm_inst.if_p(this->outM1);
        outM1_bfm_inst.hdl_if_p(outM1_hdl_inst);
        outM1_bfm_inst.clk(clk);
        outM1_bfm_inst.rst_n(rst_n);

        outM2_bfm_inst.if_p(this->outM2);
        outM2_bfm_inst.hdl_if_p(outM2_hdl_inst);
        outM2_bfm_inst.clk(clk);
        outM2_bfm_inst.rst_n(rst_n);

        outM4_bfm_inst.if_p(this->outM4);
        outM4_bfm_inst.hdl_if_p(outM4_hdl_inst);
        outM4_bfm_inst.clk(clk);
        outM4_bfm_inst.rst_n(rst_n);

        inA_bfm_inst.if_p(this->inA);
        inA_bfm_inst.hdl_if_p(inA_hdl_inst);
        inA_bfm_inst.clk(clk);
        inA_bfm_inst.rst_n(rst_n);

        inB_bfm_inst.if_p(this->inB);
        inB_bfm_inst.hdl_if_p(inB_hdl_inst);
        inB_bfm_inst.clk(clk);
        inB_bfm_inst.rst_n(rst_n);

        inC_bfm_inst.if_p(this->inC);
        inC_bfm_inst.hdl_if_p(inC_hdl_inst);
        inC_bfm_inst.clk(clk);
        inC_bfm_inst.rst_n(rst_n);

        inN_bfm_inst.if_p(this->inN);
        inN_bfm_inst.hdl_if_p(inN_hdl_inst);
        inN_bfm_inst.clk(clk);
        inN_bfm_inst.rst_n(rst_n);

        inM1_bfm_inst.if_p(this->inM1);
        inM1_bfm_inst.hdl_if_p(inM1_hdl_inst);
        inM1_bfm_inst.clk(clk);
        inM1_bfm_inst.rst_n(rst_n);

        inM2_bfm_inst.if_p(this->inM2);
        inM2_bfm_inst.hdl_if_p(inM2_hdl_inst);
        inM2_bfm_inst.clk(clk);
        inM2_bfm_inst.rst_n(rst_n);

        inM4_bfm_inst.if_p(this->inM4);
        inM4_bfm_inst.hdl_if_p(inM4_hdl_inst);
        inM4_bfm_inst.clk(clk);
        inM4_bfm_inst.rst_n(rst_n);

        sndDone_bfm_inst.if_p(this->sndDone);
        sndDone_bfm_inst.hdl_if_p(sndDone_hdl_inst);
        sndDone_bfm_inst.clk(clk);
        sndDone_bfm_inst.rst_n(rst_n);

        rcvDone_bfm_inst.if_p(this->rcvDone);
        rcvDone_bfm_inst.hdl_if_p(rcvDone_hdl_inst);
        rcvDone_bfm_inst.clk(clk);
        rcvDone_bfm_inst.rst_n(rst_n);

        clk.write(A2C_HDL_CLOCK_START);
        clock_gen_clk_fall_->gatable = clock_gen_gatable();
        clock_gen_clk_fall_->sharedTiming = !clock_gen_clk_fall_->gatable;
        if (clock_gen_gatable()) { SC_THREAD(clock_gen_clk); } else { SC_METHOD(clock_gen_clk__m); }
        SC_THREAD(reset_driver_rst_n);

        end_ctor_init();

    }

public:

#ifdef VERILATOR
    void vl_trace(VerilatedVcdC* tfp, int levels, int options = 0) override {
        clock_gen_clk_fall_->sleepBlocked = true;
        dut_hdl->trace(tfp, levels, options);
    }
#endif

private:

    rdy_vld_hdl_if<bool> outA_hdl_inst;
    rdy_vld_hdl_if<sc_bv<37>> outB_hdl_inst;
    rdy_vld_hdl_if<sc_bv<130>> outC_hdl_inst;
    rdy_vld_hdl_if<sc_bv<37>> outN_hdl_inst;
    rdy_vld_hdl_if<sc_bv<64>> outM1_hdl_inst;
    rdy_vld_hdl_if<sc_bv<64>> outM2_hdl_inst;
    rdy_vld_hdl_if<sc_bv<64>> outM4_hdl_inst;
    rdy_vld_hdl_if<bool> inA_hdl_inst;
    rdy_vld_hdl_if<sc_bv<37>> inB_hdl_inst;
    rdy_vld_hdl_if<sc_bv<130>> inC_hdl_inst;
    rdy_vld_hdl_if<sc_bv<37>> inN_hdl_inst;
    rdy_vld_hdl_if<sc_bv<64>> inM1_hdl_inst;
    rdy_vld_hdl_if<sc_bv<64>> inM2_hdl_inst;
    rdy_vld_hdl_if<sc_bv<64>> inM4_hdl_inst;
    push_ack_hdl_if<sc_bv<2>> sndDone_hdl_inst;
    push_ack_hdl_if<sc_bv<2>> rcvDone_hdl_inst;

    sc_signal<bool> rst_n;
    sc_time clk_half_;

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
    void reset_driver_rst_n() { reset_driver(rst_n, clk, 3); }

// GENERATED_CODE_END

    // Callback executed at the end of module constructor
    void end_ctor_init() {
        // Register synchLock,...
    }

};

#endif // RDYVLDENDS_HDL_SC_WRAPPER_H_
