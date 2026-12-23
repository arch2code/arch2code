#ifndef BLOCKF_HDL_SC_WRAPPER_H_
#define BLOCKF_HDL_SC_WRAPPER_H_

// GENERATED_CODE_PARAM --block=blockF
// GENERATED_CODE_BEGIN --template=module_hdl_sc_wrapper --section=preamble
#include "systemc.h"
#include "blockBase.h"
import mixed_blockF.base;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=module_hdl_sc_wrapper --section=hdl_sc_wrapper_class

#ifdef VERILATOR
#include "verilated_vcd_c.h"
#endif
import mixed_mixedBlockC;
using namespace mixed_mixedBlockC_ns;
import mixed;
using namespace mixed_ns;
import mixed.blockF.config;
#include "external_reg_bfm.h"
#include "rdy_vld_bfm.h"
#include "status_bfm.h"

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
template <typename DUT_T, typename Config>
class blockF_hdl_sc_wrapper: public sc_module, public blockBase, public blockFBase<Config> {

public:

    DUT_T *dut_hdl;

    a2c_clock_signal clk;

    rdy_vld_src_bfm<seeSt, sc_bv<5>> cStuffIf_bfm_inst;
    rdy_vld_dst_bfm<dSt, sc_bv<7>> dStuffIf_bfm_inst;
    rdy_vld_dst_bfm<dSt, sc_bv<7>> dSin_bfm_inst;
    rdy_vld_src_bfm<dSt, sc_bv<7>> dSout_bfm_inst;
    status_dst_bfm<dRegSt, sc_bv<7>> rwD_bfm_inst;
    sc_vector< status_dst_bfm<dRegSt, sc_bv<7>> > rwArr_bfm_inst;
    external_reg_dst_bfm<dRegSt, sc_bv<7>> extFArr_bfm_inst;
    status_src_bfm<dRegSt, sc_bv<7>> roFArr_bfm_inst;

    // SC_HAS_PROCESS expects a single macro argument; the Config-templated
    // self type carries a comma in its argument list and must be aliased.
    using blockF_hdl_sc_wrapper_self_t = blockF_hdl_sc_wrapper<DUT_T, Config>;
    SC_HAS_PROCESS (blockF_hdl_sc_wrapper_self_t);

    blockF_hdl_sc_wrapper(sc_module_name modulename, const char *variant, blockBaseMode bbMode) :
        sc_module(modulename),
        blockBase("blockF_hdl_sc_wrapper", name(), bbMode),
        blockFBase<Config>(name(), variant),
        clk("clk"),
        cStuffIf_bfm_inst("cStuffIf_bfm_inst"),
        dStuffIf_bfm_inst("dStuffIf_bfm_inst"),
        dSin_bfm_inst("dSin_bfm_inst"),
        dSout_bfm_inst("dSout_bfm_inst"),
        rwD_bfm_inst("rwD_bfm_inst"),
        rwArr_bfm_inst("rwArr_bfm_inst", REGARR_N),
        extFArr_bfm_inst("extFArr_bfm_inst"),
        roFArr_bfm_inst("roFArr_bfm_inst"),
        rst_n("rst_n", A2C_HDL_RESET_BORN),
        clk_half_(sc_time(1, SC_NS) / 2)
    {
        dut_hdl = new DUT_T("dut_hdl");

        dut_hdl->cStuffIf_vld(cStuffIf_hdl_inst.vld);
        dut_hdl->cStuffIf_data(cStuffIf_hdl_inst.data);
        dut_hdl->cStuffIf_rdy(cStuffIf_hdl_inst.rdy);
        dut_hdl->dStuffIf_vld(dStuffIf_hdl_inst.vld);
        dut_hdl->dStuffIf_data(dStuffIf_hdl_inst.data);
        dut_hdl->dStuffIf_rdy(dStuffIf_hdl_inst.rdy);
        dut_hdl->dSin_vld(dSin_hdl_inst.vld);
        dut_hdl->dSin_data(dSin_hdl_inst.data);
        dut_hdl->dSin_rdy(dSin_hdl_inst.rdy);
        dut_hdl->dSout_vld(dSout_hdl_inst.vld);
        dut_hdl->dSout_data(dSout_hdl_inst.data);
        dut_hdl->dSout_rdy(dSout_hdl_inst.rdy);
        dut_hdl->rwD_data(rwD_hdl_inst.data);
        dut_hdl->rwArr_0_data(rwArr_hdl_inst[0].data);
        dut_hdl->rwArr_1_data(rwArr_hdl_inst[1].data);
        dut_hdl->rwArr_2_data(rwArr_hdl_inst[2].data);
        dut_hdl->rwArr_3_data(rwArr_hdl_inst[3].data);
        dut_hdl->extFArr_wdata(extFArr_hdl_inst.wdata);
        dut_hdl->extFArr_rdata(extFArr_hdl_inst.rdata);
        dut_hdl->extFArr_write(extFArr_hdl_inst.write);
        dut_hdl->roFArr_data(roFArr_hdl_inst.data);
        dut_hdl->clk(clk);
        dut_hdl->rst_n(rst_n);

        cStuffIf_bfm_inst.if_p(this->cStuffIf);
        cStuffIf_bfm_inst.hdl_if_p(cStuffIf_hdl_inst);
        cStuffIf_bfm_inst.clk(clk);
        cStuffIf_bfm_inst.rst_n(rst_n);

        dStuffIf_bfm_inst.if_p(this->dStuffIf);
        dStuffIf_bfm_inst.hdl_if_p(dStuffIf_hdl_inst);
        dStuffIf_bfm_inst.clk(clk);
        dStuffIf_bfm_inst.rst_n(rst_n);

        dSin_bfm_inst.if_p(this->dSin);
        dSin_bfm_inst.hdl_if_p(dSin_hdl_inst);
        dSin_bfm_inst.clk(clk);
        dSin_bfm_inst.rst_n(rst_n);

        dSout_bfm_inst.if_p(this->dSout);
        dSout_bfm_inst.hdl_if_p(dSout_hdl_inst);
        dSout_bfm_inst.clk(clk);
        dSout_bfm_inst.rst_n(rst_n);

        rwD_bfm_inst.if_p(this->rwD);
        rwD_bfm_inst.hdl_if_p(rwD_hdl_inst);
        rwD_bfm_inst.clk(clk);
        rwD_bfm_inst.rst_n(rst_n);

        for (size_t i = 0; i < REGARR_N; i++) {
            rwArr_bfm_inst[i].if_p(this->rwArr[i]);
            rwArr_bfm_inst[i].hdl_if_p(rwArr_hdl_inst[i]);
            rwArr_bfm_inst[i].clk(clk);
            rwArr_bfm_inst[i].rst_n(rst_n);
        }

        extFArr_bfm_inst.if_p(this->extFArr);
        extFArr_bfm_inst.hdl_if_p(extFArr_hdl_inst);
        extFArr_bfm_inst.clk(clk);
        extFArr_bfm_inst.rst_n(rst_n);

        roFArr_bfm_inst.if_p(this->roFArr);
        roFArr_bfm_inst.hdl_if_p(roFArr_hdl_inst);
        roFArr_bfm_inst.clk(clk);
        roFArr_bfm_inst.rst_n(rst_n);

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

    rdy_vld_hdl_if<sc_bv<5>> cStuffIf_hdl_inst;
    rdy_vld_hdl_if<sc_bv<7>> dStuffIf_hdl_inst;
    rdy_vld_hdl_if<sc_bv<7>> dSin_hdl_inst;
    rdy_vld_hdl_if<sc_bv<7>> dSout_hdl_inst;
    status_hdl_if<sc_bv<7>> rwD_hdl_inst;
    std::array<status_hdl_if<sc_bv<7>>, REGARR_N> rwArr_hdl_inst;
    external_reg_hdl_if<sc_bv<7>> extFArr_hdl_inst;
    status_hdl_if<sc_bv<7>> roFArr_hdl_inst;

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

#endif // BLOCKF_HDL_SC_WRAPPER_H_
