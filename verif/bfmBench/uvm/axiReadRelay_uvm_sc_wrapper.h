#ifndef AXIREADRELAY_UVM_SC_WRAPPER_H_
#define AXIREADRELAY_UVM_SC_WRAPPER_H_
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiReadRelay
// GENERATED_CODE_BEGIN --template=module_uvm_sc_wrapper --section=class

#include <format>
#include <memory>
#include <string>
#include <type_traits>
#include "systemc.h"
#include "blockBase.h"
#include "instanceFactory.h"
#include "q_assert.h"
#include "bfmClockEdge.h"
#include "axi_read_bfm.h"
import bfmBench_axiReadRelay.base;
import bfmBench_axiTypes;
using namespace bfmBench_axiTypes_ns;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
import a2c.endOfTest;

// The testbench config creates the wrapper through the instanceFactory,
// which passes no DUT choice, and reads the outcome in final(), so both
// pass through here. A run holds one wrapper.
struct axiReadRelay_uvm_run {
    static constexpr const char *notFinished = "UVM testbench did not finish: uvm_done never rose";
    static inline bool rtlDut = false;
    static inline bool modelDut = false;
    static inline bool completed = false;
};

template <typename TB_T>
class axiReadRelay_uvm_sc_wrapper : public sc_module, public blockBase {
    // The shell takes each pin width from the boundary pin list, and the
    // BFMs take theirs from the payload types.
    static_assert(std::is_same_v<decltype(TB_T::inA_araddr), sc_out<sc_bv<32>>>,
                  "inA_araddr in the testbench shell is not sc_out<sc_bv<32>>");
    static_assert(std::is_same_v<decltype(TB_T::inA_rdata), sc_in<sc_bv<32>>>,
                  "inA_rdata in the testbench shell is not sc_in<sc_bv<32>>");
    static_assert(std::is_same_v<decltype(TB_T::inB_araddr), sc_out<sc_bv<40>>>,
                  "inB_araddr in the testbench shell is not sc_out<sc_bv<40>>");
    static_assert(std::is_same_v<decltype(TB_T::inB_arid), sc_out<sc_bv<2>>>,
                  "inB_arid in the testbench shell is not sc_out<sc_bv<2>>");
    static_assert(std::is_same_v<decltype(TB_T::inB_aruser), sc_out<sc_bv<5>>>,
                  "inB_aruser in the testbench shell is not sc_out<sc_bv<5>>");
    static_assert(std::is_same_v<decltype(TB_T::inB_rdata), sc_in<sc_bv<128>>>,
                  "inB_rdata in the testbench shell is not sc_in<sc_bv<128>>");
    static_assert(std::is_same_v<decltype(TB_T::inB_rid), sc_in<sc_bv<2>>>,
                  "inB_rid in the testbench shell is not sc_in<sc_bv<2>>");
    static_assert(std::is_same_v<decltype(TB_T::inB_ruser), sc_in<sc_bv<3>>>,
                  "inB_ruser in the testbench shell is not sc_in<sc_bv<3>>");
    static_assert(std::is_same_v<decltype(TB_T::outA_araddr), sc_in<sc_bv<32>>>,
                  "outA_araddr in the testbench shell is not sc_in<sc_bv<32>>");
    static_assert(std::is_same_v<decltype(TB_T::outA_rdata), sc_out<sc_bv<32>>>,
                  "outA_rdata in the testbench shell is not sc_out<sc_bv<32>>");
    static_assert(std::is_same_v<decltype(TB_T::outB_araddr), sc_in<sc_bv<40>>>,
                  "outB_araddr in the testbench shell is not sc_in<sc_bv<40>>");
    static_assert(std::is_same_v<decltype(TB_T::outB_arid), sc_in<sc_bv<2>>>,
                  "outB_arid in the testbench shell is not sc_in<sc_bv<2>>");
    static_assert(std::is_same_v<decltype(TB_T::outB_aruser), sc_in<sc_bv<5>>>,
                  "outB_aruser in the testbench shell is not sc_in<sc_bv<5>>");
    static_assert(std::is_same_v<decltype(TB_T::outB_rdata), sc_out<sc_bv<128>>>,
                  "outB_rdata in the testbench shell is not sc_out<sc_bv<128>>");
    static_assert(std::is_same_v<decltype(TB_T::outB_rid), sc_out<sc_bv<2>>>,
                  "outB_rid in the testbench shell is not sc_out<sc_bv<2>>");
    static_assert(std::is_same_v<decltype(TB_T::outB_ruser), sc_out<sc_bv<3>>>,
                  "outB_ruser in the testbench shell is not sc_out<sc_bv<3>>");
public:
    using self_t = axiReadRelay_uvm_sc_wrapper<TB_T>;
    SC_HAS_PROCESS(self_t);

    axiReadRelay_uvm_sc_wrapper(sc_module_name modulename, const char *variant, blockBaseMode bbMode) :
        sc_module(modulename),
        blockBase("axiReadRelay_uvm_sc_wrapper", name(), bbMode),
        tb_hdl("tb_hdl"),
        clk("clk"),
        rst_n("rst_n", false),
        clk_half_(sc_time(10, SC_NS) / 2),
        uvm_done("uvm_done"),
        uvm_errors("uvm_errors"),
        rtl_dut("rtl_dut"),
        model_dut("model_dut"),
        uvm_reset_req("uvm_reset_req"),
        m_eot(true)
    {
        tb_hdl.inA_araddr(inA_hdl_inst.araddr);
        tb_hdl.inA_arid(inA_hdl_inst.arid);
        tb_hdl.inA_arlen(inA_hdl_inst.arlen);
        tb_hdl.inA_arsize(inA_hdl_inst.arsize);
        tb_hdl.inA_arburst(inA_hdl_inst.arburst);
        tb_hdl.inA_aruser(inA_hdl_inst.aruser);
        tb_hdl.inA_arvalid(inA_hdl_inst.arvalid);
        tb_hdl.inA_arready(inA_hdl_inst.arready);
        tb_hdl.inA_rdata(inA_hdl_inst.rdata);
        tb_hdl.inA_rid(inA_hdl_inst.rid);
        tb_hdl.inA_rresp(inA_hdl_inst.rresp);
        tb_hdl.inA_rlast(inA_hdl_inst.rlast);
        tb_hdl.inA_ruser(inA_hdl_inst.ruser);
        tb_hdl.inA_rvalid(inA_hdl_inst.rvalid);
        tb_hdl.inA_rready(inA_hdl_inst.rready);
        tb_hdl.inB_araddr(inB_hdl_inst.araddr);
        tb_hdl.inB_arid(inB_hdl_inst.arid);
        tb_hdl.inB_arlen(inB_hdl_inst.arlen);
        tb_hdl.inB_arsize(inB_hdl_inst.arsize);
        tb_hdl.inB_arburst(inB_hdl_inst.arburst);
        tb_hdl.inB_aruser(inB_hdl_inst.aruser);
        tb_hdl.inB_arvalid(inB_hdl_inst.arvalid);
        tb_hdl.inB_arready(inB_hdl_inst.arready);
        tb_hdl.inB_rdata(inB_hdl_inst.rdata);
        tb_hdl.inB_rid(inB_hdl_inst.rid);
        tb_hdl.inB_rresp(inB_hdl_inst.rresp);
        tb_hdl.inB_rlast(inB_hdl_inst.rlast);
        tb_hdl.inB_ruser(inB_hdl_inst.ruser);
        tb_hdl.inB_rvalid(inB_hdl_inst.rvalid);
        tb_hdl.inB_rready(inB_hdl_inst.rready);
        tb_hdl.outA_araddr(outA_hdl_inst.araddr);
        tb_hdl.outA_arid(outA_hdl_inst.arid);
        tb_hdl.outA_arlen(outA_hdl_inst.arlen);
        tb_hdl.outA_arsize(outA_hdl_inst.arsize);
        tb_hdl.outA_arburst(outA_hdl_inst.arburst);
        tb_hdl.outA_aruser(outA_hdl_inst.aruser);
        tb_hdl.outA_arvalid(outA_hdl_inst.arvalid);
        tb_hdl.outA_arready(outA_hdl_inst.arready);
        tb_hdl.outA_rdata(outA_hdl_inst.rdata);
        tb_hdl.outA_rid(outA_hdl_inst.rid);
        tb_hdl.outA_rresp(outA_hdl_inst.rresp);
        tb_hdl.outA_rlast(outA_hdl_inst.rlast);
        tb_hdl.outA_ruser(outA_hdl_inst.ruser);
        tb_hdl.outA_rvalid(outA_hdl_inst.rvalid);
        tb_hdl.outA_rready(outA_hdl_inst.rready);
        tb_hdl.outB_araddr(outB_hdl_inst.araddr);
        tb_hdl.outB_arid(outB_hdl_inst.arid);
        tb_hdl.outB_arlen(outB_hdl_inst.arlen);
        tb_hdl.outB_arsize(outB_hdl_inst.arsize);
        tb_hdl.outB_arburst(outB_hdl_inst.arburst);
        tb_hdl.outB_aruser(outB_hdl_inst.aruser);
        tb_hdl.outB_arvalid(outB_hdl_inst.arvalid);
        tb_hdl.outB_arready(outB_hdl_inst.arready);
        tb_hdl.outB_rdata(outB_hdl_inst.rdata);
        tb_hdl.outB_rid(outB_hdl_inst.rid);
        tb_hdl.outB_rresp(outB_hdl_inst.rresp);
        tb_hdl.outB_rlast(outB_hdl_inst.rlast);
        tb_hdl.outB_ruser(outB_hdl_inst.ruser);
        tb_hdl.outB_rvalid(outB_hdl_inst.rvalid);
        tb_hdl.outB_rready(outB_hdl_inst.rready);
        tb_hdl.clk(clk);
        tb_hdl.rst_n(rst_n);
        tb_hdl.uvm_done(uvm_done);
        tb_hdl.uvm_errors(uvm_errors);
        tb_hdl.rtl_dut(rtl_dut);
        tb_hdl.model_dut(model_dut);
        tb_hdl.uvm_reset_req(uvm_reset_req);

        // The model and its BFMs exist when the run's DUT set holds the model;
        // with the RTL alone the pins toward SystemC stay bound to idle signals.
        if (axiReadRelay_uvm_run::modelDut) {
            chnl = std::make_unique<axiReadRelayChannels>("Chnl", "uvm");
            dut = std::dynamic_pointer_cast<axiReadRelayBase>(
                instanceFactory::createInstance(name(), "axiReadRelay", "axiReadRelay", variant, "bfmBench"));
            Q_ASSERT(dut != nullptr, "axiReadRelay model instance was not created");
            dut->inA(chnl->inA);
            dut->inB(chnl->inB);
            dut->outA(chnl->outA);
            dut->outB(chnl->outB);

            inA_bfm_inst = std::make_unique<axi_read_src_bfm<axiAddrASt, axiDataASt, sc_bv<32>, sc_bv<32>, bool, bool, sc_bv<4>>>("inA_bfm_inst");
            inA_bfm_inst->if_p(chnl->inA);
            inA_bfm_inst->hdl_if_p(inA_hdl_inst);
            inA_bfm_inst->clk(clk);
            inA_bfm_inst->rst_n(rst_n);

            inB_bfm_inst = std::make_unique<axi_read_src_bfm<axiAddrBSt, axiDataBSt, sc_bv<40>, sc_bv<128>, sc_bv<5>, sc_bv<3>, sc_bv<2>, axiUser5St, axiUser3St, axiIdB2T, 2>>("inB_bfm_inst");
            inB_bfm_inst->if_p(chnl->inB);
            inB_bfm_inst->hdl_if_p(inB_hdl_inst);
            inB_bfm_inst->clk(clk);
            inB_bfm_inst->rst_n(rst_n);

            outA_bfm_inst = std::make_unique<axi_read_dst_bfm<axiAddrASt, axiDataASt, sc_bv<32>, sc_bv<32>, bool, bool, sc_bv<4>>>("outA_bfm_inst");
            outA_bfm_inst->if_p(chnl->outA);
            outA_bfm_inst->hdl_if_p(outA_hdl_inst);
            outA_bfm_inst->clk(clk);
            outA_bfm_inst->rst_n(rst_n);

            outB_bfm_inst = std::make_unique<axi_read_dst_bfm<axiAddrBSt, axiDataBSt, sc_bv<40>, sc_bv<128>, sc_bv<5>, sc_bv<3>, sc_bv<2>, axiUser5St, axiUser3St, axiIdB2T, 2>>("outB_bfm_inst");
            outB_bfm_inst->if_p(chnl->outB);
            outB_bfm_inst->hdl_if_p(outB_hdl_inst);
            outB_bfm_inst->clk(clk);
            outB_bfm_inst->rst_n(rst_n);
        }

        clk.write(false);
        SC_METHOD(clock_gen_clk__m);
        SC_THREAD(reset_driver_rst_n);
        SC_THREAD(uvm_watch);
        SC_THREAD(eot_thread);
    }

    void setTimed(int nsec, timedDelayMode mode) override {}
    void setLogging(verbosity_e verbosity) override {}

private:
    TB_T tb_hdl;
    sc_signal<bool> clk;
    sc_signal<bool> rst_n;
    sc_time clk_half_;
    sc_signal<bool> uvm_done;
    sc_signal<sc_bv<32>> uvm_errors;
    sc_signal<bool> rtl_dut;
    sc_signal<bool> model_dut;
    sc_signal<bool> uvm_reset_req;

    axi_read_hdl_if<sc_bv<32>, sc_bv<32>> inA_hdl_inst;
    axi_read_hdl_if<sc_bv<40>, sc_bv<128>, sc_bv<5>, sc_bv<3>, sc_bv<2>> inB_hdl_inst;
    axi_read_hdl_if<sc_bv<32>, sc_bv<32>> outA_hdl_inst;
    axi_read_hdl_if<sc_bv<40>, sc_bv<128>, sc_bv<5>, sc_bv<3>, sc_bv<2>> outB_hdl_inst;

    std::unique_ptr<axiReadRelayChannels> chnl;
    std::shared_ptr<axiReadRelayBase> dut;
    std::unique_ptr<axi_read_src_bfm<axiAddrASt, axiDataASt, sc_bv<32>, sc_bv<32>, bool, bool, sc_bv<4>>> inA_bfm_inst;
    std::unique_ptr<axi_read_src_bfm<axiAddrBSt, axiDataBSt, sc_bv<40>, sc_bv<128>, sc_bv<5>, sc_bv<3>, sc_bv<2>, axiUser5St, axiUser3St, axiIdB2T, 2>> inB_bfm_inst;
    std::unique_ptr<axi_read_dst_bfm<axiAddrASt, axiDataASt, sc_bv<32>, sc_bv<32>, bool, bool, sc_bv<4>>> outA_bfm_inst;
    std::unique_ptr<axi_read_dst_bfm<axiAddrBSt, axiDataBSt, sc_bv<40>, sc_bv<128>, sc_bv<5>, sc_bv<3>, sc_bv<2>, axiUser5St, axiUser3St, axiIdB2T, 2>> outB_bfm_inst;

    endOfTest m_eot;

    // The clock as a method, one timed trigger per half period, from the
    // HDL wrapper's sec_clock_threads() and sec_clock_gens(). The first call,
    // at initialization, only arms it, as clock_gen() first waits. This
    // wrapper has no lockstep mode, so the clock_gen() thread is not used.
    void clock_step(sc_signal<bool> &sig, const sc_time &half, bool &started, const bfmDirectFall::rec *fall) {
        if (started) {
            toggle_clock(sig, fall);
        }
        started = true;
        next_trigger(half);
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
        while (true) {
            wait(half);
            toggle_clock(sig, fall);
        }
    }

    // Releases rst after cycles rising edges of its clock. While the test
    // raises uvm_reset_req it asserts rst again at the next rising edge,
    // and releases it cycles rising edges after the request drops. The
    // clock parameter is named reset_driver_clk, not clk, so it does not
    // shadow a member clock named clk.
    void reset_driver(sc_signal<bool> &rst, sc_signal<bool> &reset_driver_clk, int cycles) {
        while (true) {
            for (int cycle = 0; cycle < cycles; cycle++) {
                wait(reset_driver_clk.posedge_event());
            }
            rst.write(true);
            while (!uvm_reset_req.read()) {
                wait(uvm_reset_req.posedge_event());
            }
            wait(reset_driver_clk.posedge_event());
            rst.write(false);
            while (uvm_reset_req.read()) {
                wait(uvm_reset_req.negedge_event());
            }
        }
    }

    void clock_gen_clk() { clock_gen(clk, clk_half_, clock_gen_clk_fall_); }
    bool clock_gen_clk_started_ = false;
    bfmDirectFall::rec *clock_gen_clk_fall_ = bfmDirectFall::add(&clk);
    void clock_gen_clk__m() { clock_step(clk, clk_half_, clock_gen_clk_started_, clock_gen_clk_fall_); }
    void reset_driver_rst_n() { reset_driver(rst_n, clk, 3); }

    void uvm_watch(void) {
        while (!uvm_done.read()) {
            wait(uvm_done.value_changed_event());
        }
        auto dutSet = [](bool rtl, bool model) {
            return rtl && model ? "model and RTL DUTs" : rtl ? "RTL DUT" : "model DUT";
        };
        const bool svRtl = rtl_dut.read();
        const bool svModel = model_dut.read();
        const uint32_t errors = uvm_errors.read().to_uint();
        log_.logPrint(std::format("UVM finished with {} UVM_ERROR/UVM_FATAL; the SV testbench was built with the {}",
                                  errors, dutSet(svRtl, svModel)), LOG_ALWAYS);
        std::string failure;
        if (svRtl != axiReadRelay_uvm_run::rtlDut || svModel != axiReadRelay_uvm_run::modelDut) {
            const char *option = axiReadRelay_uvm_run::rtlDut && axiReadRelay_uvm_run::modelDut ? "both" : axiReadRelay_uvm_run::rtlDut ? "rtl" : "model";
            failure = std::format(
                "--uvmDut {} does not match the snapshot: the run expects the {}, and the SV testbench holds the {}",
                option, dutSet(axiReadRelay_uvm_run::rtlDut, axiReadRelay_uvm_run::modelDut), dutSet(svRtl, svModel));
        } else if (errors != 0) {
            failure = std::format("UVM reported {} UVM_ERROR/UVM_FATAL", errors);
        }
        if (!failure.empty()) {
            log_.logPrint(failure, LOG_ALWAYS);
            errorCode::fail(failure);
        }
        axiReadRelay_uvm_run::completed = true;
        m_eot.setEndOfTest(true);
    }

    // A SystemC testbench ends the simulation from its External, which this
    // testbench does not have.
    void eot_thread(void) {
        wait(endOfTestState::GetInstance().eotEvent);
        sc_stop();
    }
};

// GENERATED_CODE_END

#endif // AXIREADRELAY_UVM_SC_WRAPPER_H_
