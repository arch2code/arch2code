#ifndef AXIWRITEENDS_HDL_SC_WRAPPER_H_
#define AXIWRITEENDS_HDL_SC_WRAPPER_H_

// GENERATED_CODE_PARAM --block=axiWriteEnds
// GENERATED_CODE_BEGIN --template=module_hdl_sc_wrapper --section=preamble
#include "systemc.h"
#include "blockBase.h"
import bfmBench_axiWriteEnds.base;

// A non-templated wrapper names its RTL top concretely, so it includes the
// simulator's DUT header directly.
#if defined(VCS_DUT)
#include "axiWriteEnds_hdl_sv_wrapper.h"
#elif defined(XCELIUM_DUT)
#include "axiWriteEnds_hdl_sv_wrapper_xcelium.h"
#elif defined(QUESTA_DUT)
#include "axiWriteEnds_hdl_sv_wrapper_questa.h"
#else
#include "VaxiWriteEnds_hdl_sv_wrapper.h"
#endif
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=module_hdl_sc_wrapper --section=hdl_sc_wrapper_class

#ifdef VERILATOR
#include "verilated_vcd_c.h"
#endif
import bfmBench_axiTypes;
using namespace bfmBench_axiTypes_ns;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
#include "axi_write_bfm.h"
#include "push_ack_bfm.h"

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
class axiWriteEnds_hdl_sc_wrapper: public sc_module, public blockBase, public axiWriteEndsBase {

public:

#if defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
    axiWriteEnds_hdl_sv_wrapper *dut_hdl;
#else
    VaxiWriteEnds_hdl_sv_wrapper *dut_hdl;
#endif

    a2c_clock_signal clk;

    axi_write_src_bfm<axiAddrASt, axiDataASt, axiStrbASt, sc_bv<32>, sc_bv<32>, sc_bv<4>, bool, bool, bool, sc_bv<4>> outA_bfm_inst;
    axi_write_src_bfm<axiAddrBSt, axiDataBSt, axiStrbBSt, sc_bv<40>, sc_bv<128>, sc_bv<16>, sc_bv<5>, sc_bv<3>, sc_bv<3>, sc_bv<2>, axiUser5St, axiUser3St, axiUser3St, axiIdB2T, 2> outB_bfm_inst;
    axi_write_dst_bfm<axiAddrASt, axiDataASt, axiStrbASt, sc_bv<32>, sc_bv<32>, sc_bv<4>, bool, bool, bool, sc_bv<4>> inA_bfm_inst;
    axi_write_dst_bfm<axiAddrBSt, axiDataBSt, axiStrbBSt, sc_bv<40>, sc_bv<128>, sc_bv<16>, sc_bv<5>, sc_bv<3>, sc_bv<3>, sc_bv<2>, axiUser5St, axiUser3St, axiUser3St, axiIdB2T, 2> inB_bfm_inst;
    push_ack_src_bfm<doneSt, sc_bv<2>> sndDone_bfm_inst;
    push_ack_src_bfm<doneSt, sc_bv<2>> rcvDone_bfm_inst;

    SC_HAS_PROCESS (axiWriteEnds_hdl_sc_wrapper);

    axiWriteEnds_hdl_sc_wrapper(sc_module_name modulename, const char *variant, blockBaseMode bbMode) :
        sc_module(modulename),
        blockBase("axiWriteEnds_hdl_sc_wrapper", name(), bbMode),
        axiWriteEndsBase(name(), variant),
        clk("clk"),
        outA_bfm_inst("outA_bfm_inst"),
        outB_bfm_inst("outB_bfm_inst"),
        inA_bfm_inst("inA_bfm_inst"),
        inB_bfm_inst("inB_bfm_inst"),
        sndDone_bfm_inst("sndDone_bfm_inst"),
        rcvDone_bfm_inst("rcvDone_bfm_inst"),
        rst_n("rst_n", A2C_HDL_RESET_BORN),
        clk_half_(sc_time(10, SC_NS) / 2)
    {
#if defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
        dut_hdl = new axiWriteEnds_hdl_sv_wrapper("dut_hdl");
#else
        dut_hdl = new VaxiWriteEnds_hdl_sv_wrapper("dut_hdl");
#endif

        dut_hdl->outA_awaddr(outA_hdl_inst.awaddr);
        dut_hdl->outA_awid(outA_hdl_inst.awid);
        dut_hdl->outA_awlen(outA_hdl_inst.awlen);
        dut_hdl->outA_awsize(outA_hdl_inst.awsize);
        dut_hdl->outA_awburst(outA_hdl_inst.awburst);
        dut_hdl->outA_awuser(outA_hdl_inst.awuser);
        dut_hdl->outA_awvalid(outA_hdl_inst.awvalid);
        dut_hdl->outA_awready(outA_hdl_inst.awready);
        dut_hdl->outA_wdata(outA_hdl_inst.wdata);
        dut_hdl->outA_wid(outA_hdl_inst.wid);
        dut_hdl->outA_wstrb(outA_hdl_inst.wstrb);
        dut_hdl->outA_wlast(outA_hdl_inst.wlast);
        dut_hdl->outA_wuser(outA_hdl_inst.wuser);
        dut_hdl->outA_wvalid(outA_hdl_inst.wvalid);
        dut_hdl->outA_wready(outA_hdl_inst.wready);
        dut_hdl->outA_bresp(outA_hdl_inst.bresp);
        dut_hdl->outA_bid(outA_hdl_inst.bid);
        dut_hdl->outA_buser(outA_hdl_inst.buser);
        dut_hdl->outA_bvalid(outA_hdl_inst.bvalid);
        dut_hdl->outA_bready(outA_hdl_inst.bready);
        dut_hdl->outB_awaddr(outB_hdl_inst.awaddr);
        dut_hdl->outB_awid(outB_hdl_inst.awid);
        dut_hdl->outB_awlen(outB_hdl_inst.awlen);
        dut_hdl->outB_awsize(outB_hdl_inst.awsize);
        dut_hdl->outB_awburst(outB_hdl_inst.awburst);
        dut_hdl->outB_awuser(outB_hdl_inst.awuser);
        dut_hdl->outB_awvalid(outB_hdl_inst.awvalid);
        dut_hdl->outB_awready(outB_hdl_inst.awready);
        dut_hdl->outB_wdata(outB_hdl_inst.wdata);
        dut_hdl->outB_wid(outB_hdl_inst.wid);
        dut_hdl->outB_wstrb(outB_hdl_inst.wstrb);
        dut_hdl->outB_wlast(outB_hdl_inst.wlast);
        dut_hdl->outB_wuser(outB_hdl_inst.wuser);
        dut_hdl->outB_wvalid(outB_hdl_inst.wvalid);
        dut_hdl->outB_wready(outB_hdl_inst.wready);
        dut_hdl->outB_bresp(outB_hdl_inst.bresp);
        dut_hdl->outB_bid(outB_hdl_inst.bid);
        dut_hdl->outB_buser(outB_hdl_inst.buser);
        dut_hdl->outB_bvalid(outB_hdl_inst.bvalid);
        dut_hdl->outB_bready(outB_hdl_inst.bready);
        dut_hdl->inA_awaddr(inA_hdl_inst.awaddr);
        dut_hdl->inA_awid(inA_hdl_inst.awid);
        dut_hdl->inA_awlen(inA_hdl_inst.awlen);
        dut_hdl->inA_awsize(inA_hdl_inst.awsize);
        dut_hdl->inA_awburst(inA_hdl_inst.awburst);
        dut_hdl->inA_awuser(inA_hdl_inst.awuser);
        dut_hdl->inA_awvalid(inA_hdl_inst.awvalid);
        dut_hdl->inA_awready(inA_hdl_inst.awready);
        dut_hdl->inA_wdata(inA_hdl_inst.wdata);
        dut_hdl->inA_wid(inA_hdl_inst.wid);
        dut_hdl->inA_wstrb(inA_hdl_inst.wstrb);
        dut_hdl->inA_wlast(inA_hdl_inst.wlast);
        dut_hdl->inA_wuser(inA_hdl_inst.wuser);
        dut_hdl->inA_wvalid(inA_hdl_inst.wvalid);
        dut_hdl->inA_wready(inA_hdl_inst.wready);
        dut_hdl->inA_bresp(inA_hdl_inst.bresp);
        dut_hdl->inA_bid(inA_hdl_inst.bid);
        dut_hdl->inA_buser(inA_hdl_inst.buser);
        dut_hdl->inA_bvalid(inA_hdl_inst.bvalid);
        dut_hdl->inA_bready(inA_hdl_inst.bready);
        dut_hdl->inB_awaddr(inB_hdl_inst.awaddr);
        dut_hdl->inB_awid(inB_hdl_inst.awid);
        dut_hdl->inB_awlen(inB_hdl_inst.awlen);
        dut_hdl->inB_awsize(inB_hdl_inst.awsize);
        dut_hdl->inB_awburst(inB_hdl_inst.awburst);
        dut_hdl->inB_awuser(inB_hdl_inst.awuser);
        dut_hdl->inB_awvalid(inB_hdl_inst.awvalid);
        dut_hdl->inB_awready(inB_hdl_inst.awready);
        dut_hdl->inB_wdata(inB_hdl_inst.wdata);
        dut_hdl->inB_wid(inB_hdl_inst.wid);
        dut_hdl->inB_wstrb(inB_hdl_inst.wstrb);
        dut_hdl->inB_wlast(inB_hdl_inst.wlast);
        dut_hdl->inB_wuser(inB_hdl_inst.wuser);
        dut_hdl->inB_wvalid(inB_hdl_inst.wvalid);
        dut_hdl->inB_wready(inB_hdl_inst.wready);
        dut_hdl->inB_bresp(inB_hdl_inst.bresp);
        dut_hdl->inB_bid(inB_hdl_inst.bid);
        dut_hdl->inB_buser(inB_hdl_inst.buser);
        dut_hdl->inB_bvalid(inB_hdl_inst.bvalid);
        dut_hdl->inB_bready(inB_hdl_inst.bready);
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

        inA_bfm_inst.if_p(this->inA);
        inA_bfm_inst.hdl_if_p(inA_hdl_inst);
        inA_bfm_inst.clk(clk);
        inA_bfm_inst.rst_n(rst_n);

        inB_bfm_inst.if_p(this->inB);
        inB_bfm_inst.hdl_if_p(inB_hdl_inst);
        inB_bfm_inst.clk(clk);
        inB_bfm_inst.rst_n(rst_n);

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

    axi_write_hdl_if<sc_bv<32>, sc_bv<32>, sc_bv<4>> outA_hdl_inst;
    axi_write_hdl_if<sc_bv<40>, sc_bv<128>, sc_bv<16>, sc_bv<5>, sc_bv<3>, sc_bv<3>, sc_bv<2>> outB_hdl_inst;
    axi_write_hdl_if<sc_bv<32>, sc_bv<32>, sc_bv<4>> inA_hdl_inst;
    axi_write_hdl_if<sc_bv<40>, sc_bv<128>, sc_bv<16>, sc_bv<5>, sc_bv<3>, sc_bv<3>, sc_bv<2>> inB_hdl_inst;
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

#endif // AXIWRITEENDS_HDL_SC_WRAPPER_H_
