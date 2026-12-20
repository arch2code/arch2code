#ifndef REQACKRELAY_UVM_SC_WRAPPER_H_
#define REQACKRELAY_UVM_SC_WRAPPER_H_
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=reqAckRelay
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
#include "req_ack_bfm.h"
import bfmBench_reqAckRelay.base;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
import a2c.endOfTest;

// The testbench config creates the wrapper through the instanceFactory,
// which passes no DUT choice, and reads the outcome in final(), so both
// pass through here. A run holds one wrapper.
struct reqAckRelay_uvm_run {
    static constexpr const char *notFinished = "UVM testbench did not finish: uvm_done never rose";
    static inline bool rtlDut = false;
    static inline bool modelDut = false;
    static inline bool completed = false;
};

template <typename TB_T>
class reqAckRelay_uvm_sc_wrapper : public sc_module, public blockBase {
    // The shell takes each pin width from the boundary pin list, and the
    // BFMs take theirs from the payload types.
    static_assert(std::is_same_v<decltype(TB_T::inA_data), sc_out<bool>>,
                  "inA_data in the testbench shell is not sc_out<bool>");
    static_assert(std::is_same_v<decltype(TB_T::inA_rdata), sc_in<bool>>,
                  "inA_rdata in the testbench shell is not sc_in<bool>");
    static_assert(std::is_same_v<decltype(TB_T::inB_data), sc_out<sc_bv<37>>>,
                  "inB_data in the testbench shell is not sc_out<sc_bv<37>>");
    static_assert(std::is_same_v<decltype(TB_T::inB_rdata), sc_in<sc_bv<37>>>,
                  "inB_rdata in the testbench shell is not sc_in<sc_bv<37>>");
    static_assert(std::is_same_v<decltype(TB_T::inC_data), sc_out<sc_bv<130>>>,
                  "inC_data in the testbench shell is not sc_out<sc_bv<130>>");
    static_assert(std::is_same_v<decltype(TB_T::inC_rdata), sc_in<sc_bv<130>>>,
                  "inC_rdata in the testbench shell is not sc_in<sc_bv<130>>");
    static_assert(std::is_same_v<decltype(TB_T::outA_data), sc_in<bool>>,
                  "outA_data in the testbench shell is not sc_in<bool>");
    static_assert(std::is_same_v<decltype(TB_T::outA_rdata), sc_out<bool>>,
                  "outA_rdata in the testbench shell is not sc_out<bool>");
    static_assert(std::is_same_v<decltype(TB_T::outB_data), sc_in<sc_bv<37>>>,
                  "outB_data in the testbench shell is not sc_in<sc_bv<37>>");
    static_assert(std::is_same_v<decltype(TB_T::outB_rdata), sc_out<sc_bv<37>>>,
                  "outB_rdata in the testbench shell is not sc_out<sc_bv<37>>");
    static_assert(std::is_same_v<decltype(TB_T::outC_data), sc_in<sc_bv<130>>>,
                  "outC_data in the testbench shell is not sc_in<sc_bv<130>>");
    static_assert(std::is_same_v<decltype(TB_T::outC_rdata), sc_out<sc_bv<130>>>,
                  "outC_rdata in the testbench shell is not sc_out<sc_bv<130>>");
public:
    using self_t = reqAckRelay_uvm_sc_wrapper<TB_T>;
    SC_HAS_PROCESS(self_t);

    reqAckRelay_uvm_sc_wrapper(sc_module_name modulename, const char *variant, blockBaseMode bbMode) :
        sc_module(modulename),
        blockBase("reqAckRelay_uvm_sc_wrapper", name(), bbMode),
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
        tb_hdl.inA_req(inA_hdl_inst.req);
        tb_hdl.inA_data(inA_hdl_inst.data);
        tb_hdl.inA_ack(inA_hdl_inst.ack);
        tb_hdl.inA_rdata(inA_hdl_inst.rdata);
        tb_hdl.inB_req(inB_hdl_inst.req);
        tb_hdl.inB_data(inB_hdl_inst.data);
        tb_hdl.inB_ack(inB_hdl_inst.ack);
        tb_hdl.inB_rdata(inB_hdl_inst.rdata);
        tb_hdl.inC_req(inC_hdl_inst.req);
        tb_hdl.inC_data(inC_hdl_inst.data);
        tb_hdl.inC_ack(inC_hdl_inst.ack);
        tb_hdl.inC_rdata(inC_hdl_inst.rdata);
        tb_hdl.outA_req(outA_hdl_inst.req);
        tb_hdl.outA_data(outA_hdl_inst.data);
        tb_hdl.outA_ack(outA_hdl_inst.ack);
        tb_hdl.outA_rdata(outA_hdl_inst.rdata);
        tb_hdl.outB_req(outB_hdl_inst.req);
        tb_hdl.outB_data(outB_hdl_inst.data);
        tb_hdl.outB_ack(outB_hdl_inst.ack);
        tb_hdl.outB_rdata(outB_hdl_inst.rdata);
        tb_hdl.outC_req(outC_hdl_inst.req);
        tb_hdl.outC_data(outC_hdl_inst.data);
        tb_hdl.outC_ack(outC_hdl_inst.ack);
        tb_hdl.outC_rdata(outC_hdl_inst.rdata);
        tb_hdl.clk(clk);
        tb_hdl.rst_n(rst_n);
        tb_hdl.uvm_done(uvm_done);
        tb_hdl.uvm_errors(uvm_errors);
        tb_hdl.rtl_dut(rtl_dut);
        tb_hdl.model_dut(model_dut);
        tb_hdl.uvm_reset_req(uvm_reset_req);

        // The model and its BFMs exist when the run's DUT set holds the model;
        // with the RTL alone the pins toward SystemC stay bound to idle signals.
        if (reqAckRelay_uvm_run::modelDut) {
            chnl = std::make_unique<reqAckRelayChannels>("Chnl", "uvm");
            dut = std::dynamic_pointer_cast<reqAckRelayBase>(
                instanceFactory::createInstance(name(), "reqAckRelay", "reqAckRelay", variant, "bfmBench"));
            Q_ASSERT(dut != nullptr, "reqAckRelay model instance was not created");
            dut->inA(chnl->inA);
            dut->inB(chnl->inB);
            dut->inC(chnl->inC);
            dut->outA(chnl->outA);
            dut->outB(chnl->outB);
            dut->outC(chnl->outC);

            inA_bfm_inst = std::make_unique<req_ack_src_bfm<pay1St, pay1St, bool, bool>>("inA_bfm_inst");
            inA_bfm_inst->if_p(chnl->inA);
            inA_bfm_inst->hdl_if_p(inA_hdl_inst);
            inA_bfm_inst->clk(clk);
            inA_bfm_inst->rst_n(rst_n);

            inB_bfm_inst = std::make_unique<req_ack_src_bfm<pay37St, pay37St, sc_bv<37>, sc_bv<37>>>("inB_bfm_inst");
            inB_bfm_inst->if_p(chnl->inB);
            inB_bfm_inst->hdl_if_p(inB_hdl_inst);
            inB_bfm_inst->clk(clk);
            inB_bfm_inst->rst_n(rst_n);

            inC_bfm_inst = std::make_unique<req_ack_src_bfm<pay130St, pay130St, sc_bv<130>, sc_bv<130>>>("inC_bfm_inst");
            inC_bfm_inst->if_p(chnl->inC);
            inC_bfm_inst->hdl_if_p(inC_hdl_inst);
            inC_bfm_inst->clk(clk);
            inC_bfm_inst->rst_n(rst_n);

            outA_bfm_inst = std::make_unique<req_ack_dst_bfm<pay1St, pay1St, bool, bool>>("outA_bfm_inst");
            outA_bfm_inst->if_p(chnl->outA);
            outA_bfm_inst->hdl_if_p(outA_hdl_inst);
            outA_bfm_inst->clk(clk);
            outA_bfm_inst->rst_n(rst_n);

            outB_bfm_inst = std::make_unique<req_ack_dst_bfm<pay37St, pay37St, sc_bv<37>, sc_bv<37>>>("outB_bfm_inst");
            outB_bfm_inst->if_p(chnl->outB);
            outB_bfm_inst->hdl_if_p(outB_hdl_inst);
            outB_bfm_inst->clk(clk);
            outB_bfm_inst->rst_n(rst_n);

            outC_bfm_inst = std::make_unique<req_ack_dst_bfm<pay130St, pay130St, sc_bv<130>, sc_bv<130>>>("outC_bfm_inst");
            outC_bfm_inst->if_p(chnl->outC);
            outC_bfm_inst->hdl_if_p(outC_hdl_inst);
            outC_bfm_inst->clk(clk);
            outC_bfm_inst->rst_n(rst_n);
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

    req_ack_hdl_if<bool, bool> inA_hdl_inst;
    req_ack_hdl_if<sc_bv<37>, sc_bv<37>> inB_hdl_inst;
    req_ack_hdl_if<sc_bv<130>, sc_bv<130>> inC_hdl_inst;
    req_ack_hdl_if<bool, bool> outA_hdl_inst;
    req_ack_hdl_if<sc_bv<37>, sc_bv<37>> outB_hdl_inst;
    req_ack_hdl_if<sc_bv<130>, sc_bv<130>> outC_hdl_inst;

    std::unique_ptr<reqAckRelayChannels> chnl;
    std::shared_ptr<reqAckRelayBase> dut;
    std::unique_ptr<req_ack_src_bfm<pay1St, pay1St, bool, bool>> inA_bfm_inst;
    std::unique_ptr<req_ack_src_bfm<pay37St, pay37St, sc_bv<37>, sc_bv<37>>> inB_bfm_inst;
    std::unique_ptr<req_ack_src_bfm<pay130St, pay130St, sc_bv<130>, sc_bv<130>>> inC_bfm_inst;
    std::unique_ptr<req_ack_dst_bfm<pay1St, pay1St, bool, bool>> outA_bfm_inst;
    std::unique_ptr<req_ack_dst_bfm<pay37St, pay37St, sc_bv<37>, sc_bv<37>>> outB_bfm_inst;
    std::unique_ptr<req_ack_dst_bfm<pay130St, pay130St, sc_bv<130>, sc_bv<130>>> outC_bfm_inst;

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
        if (svRtl != reqAckRelay_uvm_run::rtlDut || svModel != reqAckRelay_uvm_run::modelDut) {
            const char *option = reqAckRelay_uvm_run::rtlDut && reqAckRelay_uvm_run::modelDut ? "both" : reqAckRelay_uvm_run::rtlDut ? "rtl" : "model";
            failure = std::format(
                "--uvmDut {} does not match the snapshot: the run expects the {}, and the SV testbench holds the {}",
                option, dutSet(reqAckRelay_uvm_run::rtlDut, reqAckRelay_uvm_run::modelDut), dutSet(svRtl, svModel));
        } else if (errors != 0) {
            failure = std::format("UVM reported {} UVM_ERROR/UVM_FATAL", errors);
        }
        if (!failure.empty()) {
            log_.logPrint(failure, LOG_ALWAYS);
            errorCode::fail(failure);
        }
        reqAckRelay_uvm_run::completed = true;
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

#endif // REQACKRELAY_UVM_SC_WRAPPER_H_
