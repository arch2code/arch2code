#ifndef AXI4STREAMRELAY_UVM_SC_WRAPPER_H_
#define AXI4STREAMRELAY_UVM_SC_WRAPPER_H_
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axi4StreamRelay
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
#include "axi4_stream_bfm.h"
import bfmBench_axi4StreamRelay.base;
import bfmBench_axi4Stream;
using namespace bfmBench_axi4Stream_ns;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
import a2c.endOfTest;

// The testbench config creates the wrapper through the instanceFactory,
// which passes no DUT choice, and reads the outcome in final(), so both
// pass through here. A run holds one wrapper.
struct axi4StreamRelay_uvm_run {
    static constexpr const char *notFinished = "UVM testbench did not finish: uvm_done never rose";
    static inline bool rtlDut = false;
    static inline bool modelDut = false;
    static inline bool completed = false;
};

template <typename TB_T>
class axi4StreamRelay_uvm_sc_wrapper : public sc_module, public blockBase {
    // The shell takes each pin width from the boundary pin list, and the
    // BFMs take theirs from the payload types.
    static_assert(std::is_same_v<decltype(TB_T::inA_tdata), sc_out<sc_bv<40>>>,
                  "inA_tdata in the testbench shell is not sc_out<sc_bv<40>>");
    static_assert(std::is_same_v<decltype(TB_T::inA_tid), sc_out<sc_bv<4>>>,
                  "inA_tid in the testbench shell is not sc_out<sc_bv<4>>");
    static_assert(std::is_same_v<decltype(TB_T::inA_tdest), sc_out<sc_bv<4>>>,
                  "inA_tdest in the testbench shell is not sc_out<sc_bv<4>>");
    static_assert(std::is_same_v<decltype(TB_T::inB_tdata), sc_out<sc_bv<64>>>,
                  "inB_tdata in the testbench shell is not sc_out<sc_bv<64>>");
    static_assert(std::is_same_v<decltype(TB_T::inB_tid), sc_out<sc_bv<4>>>,
                  "inB_tid in the testbench shell is not sc_out<sc_bv<4>>");
    static_assert(std::is_same_v<decltype(TB_T::inB_tdest), sc_out<sc_bv<4>>>,
                  "inB_tdest in the testbench shell is not sc_out<sc_bv<4>>");
    static_assert(std::is_same_v<decltype(TB_T::inB_tuser), sc_out<sc_bv<8>>>,
                  "inB_tuser in the testbench shell is not sc_out<sc_bv<8>>");
    static_assert(std::is_same_v<decltype(TB_T::inN_tdata), sc_out<sc_bv<64>>>,
                  "inN_tdata in the testbench shell is not sc_out<sc_bv<64>>");
    static_assert(std::is_same_v<decltype(TB_T::inN_tid), sc_out<sc_bv<4>>>,
                  "inN_tid in the testbench shell is not sc_out<sc_bv<4>>");
    static_assert(std::is_same_v<decltype(TB_T::inN_tdest), sc_out<sc_bv<4>>>,
                  "inN_tdest in the testbench shell is not sc_out<sc_bv<4>>");
    static_assert(std::is_same_v<decltype(TB_T::outA_tdata), sc_in<sc_bv<40>>>,
                  "outA_tdata in the testbench shell is not sc_in<sc_bv<40>>");
    static_assert(std::is_same_v<decltype(TB_T::outA_tid), sc_in<sc_bv<4>>>,
                  "outA_tid in the testbench shell is not sc_in<sc_bv<4>>");
    static_assert(std::is_same_v<decltype(TB_T::outA_tdest), sc_in<sc_bv<4>>>,
                  "outA_tdest in the testbench shell is not sc_in<sc_bv<4>>");
    static_assert(std::is_same_v<decltype(TB_T::outB_tdata), sc_in<sc_bv<64>>>,
                  "outB_tdata in the testbench shell is not sc_in<sc_bv<64>>");
    static_assert(std::is_same_v<decltype(TB_T::outB_tid), sc_in<sc_bv<4>>>,
                  "outB_tid in the testbench shell is not sc_in<sc_bv<4>>");
    static_assert(std::is_same_v<decltype(TB_T::outB_tdest), sc_in<sc_bv<4>>>,
                  "outB_tdest in the testbench shell is not sc_in<sc_bv<4>>");
    static_assert(std::is_same_v<decltype(TB_T::outB_tuser), sc_in<sc_bv<8>>>,
                  "outB_tuser in the testbench shell is not sc_in<sc_bv<8>>");
    static_assert(std::is_same_v<decltype(TB_T::outN_tdata), sc_in<sc_bv<64>>>,
                  "outN_tdata in the testbench shell is not sc_in<sc_bv<64>>");
    static_assert(std::is_same_v<decltype(TB_T::outN_tid), sc_in<sc_bv<4>>>,
                  "outN_tid in the testbench shell is not sc_in<sc_bv<4>>");
    static_assert(std::is_same_v<decltype(TB_T::outN_tdest), sc_in<sc_bv<4>>>,
                  "outN_tdest in the testbench shell is not sc_in<sc_bv<4>>");
public:
    using self_t = axi4StreamRelay_uvm_sc_wrapper<TB_T>;
    SC_HAS_PROCESS(self_t);

    axi4StreamRelay_uvm_sc_wrapper(sc_module_name modulename, const char *variant, blockBaseMode bbMode) :
        sc_module(modulename),
        blockBase("axi4StreamRelay_uvm_sc_wrapper", name(), bbMode),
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
        tb_hdl.inA_tvalid(inA_hdl_inst.tvalid);
        tb_hdl.inA_tready(inA_hdl_inst.tready);
        tb_hdl.inA_tdata(inA_hdl_inst.tdata);
        tb_hdl.inA_tstrb(inA_hdl_inst.tstrb);
        tb_hdl.inA_tkeep(inA_hdl_inst.tkeep);
        tb_hdl.inA_tlast(inA_hdl_inst.tlast);
        tb_hdl.inA_tid(inA_hdl_inst.tid);
        tb_hdl.inA_tdest(inA_hdl_inst.tdest);
        tb_hdl.inA_tuser(inA_hdl_inst.tuser);
        tb_hdl.inB_tvalid(inB_hdl_inst.tvalid);
        tb_hdl.inB_tready(inB_hdl_inst.tready);
        tb_hdl.inB_tdata(inB_hdl_inst.tdata);
        tb_hdl.inB_tstrb(inB_hdl_inst.tstrb);
        tb_hdl.inB_tkeep(inB_hdl_inst.tkeep);
        tb_hdl.inB_tlast(inB_hdl_inst.tlast);
        tb_hdl.inB_tid(inB_hdl_inst.tid);
        tb_hdl.inB_tdest(inB_hdl_inst.tdest);
        tb_hdl.inB_tuser(inB_hdl_inst.tuser);
        tb_hdl.inN_tvalid(inN_hdl_inst.tvalid);
        tb_hdl.inN_tready(inN_hdl_inst.tready);
        tb_hdl.inN_tdata(inN_hdl_inst.tdata);
        tb_hdl.inN_tstrb(inN_hdl_inst.tstrb);
        tb_hdl.inN_tkeep(inN_hdl_inst.tkeep);
        tb_hdl.inN_tlast(inN_hdl_inst.tlast);
        tb_hdl.inN_tid(inN_hdl_inst.tid);
        tb_hdl.inN_tdest(inN_hdl_inst.tdest);
        tb_hdl.inN_tuser(inN_hdl_inst.tuser);
        tb_hdl.outA_tvalid(outA_hdl_inst.tvalid);
        tb_hdl.outA_tready(outA_hdl_inst.tready);
        tb_hdl.outA_tdata(outA_hdl_inst.tdata);
        tb_hdl.outA_tstrb(outA_hdl_inst.tstrb);
        tb_hdl.outA_tkeep(outA_hdl_inst.tkeep);
        tb_hdl.outA_tlast(outA_hdl_inst.tlast);
        tb_hdl.outA_tid(outA_hdl_inst.tid);
        tb_hdl.outA_tdest(outA_hdl_inst.tdest);
        tb_hdl.outA_tuser(outA_hdl_inst.tuser);
        tb_hdl.outB_tvalid(outB_hdl_inst.tvalid);
        tb_hdl.outB_tready(outB_hdl_inst.tready);
        tb_hdl.outB_tdata(outB_hdl_inst.tdata);
        tb_hdl.outB_tstrb(outB_hdl_inst.tstrb);
        tb_hdl.outB_tkeep(outB_hdl_inst.tkeep);
        tb_hdl.outB_tlast(outB_hdl_inst.tlast);
        tb_hdl.outB_tid(outB_hdl_inst.tid);
        tb_hdl.outB_tdest(outB_hdl_inst.tdest);
        tb_hdl.outB_tuser(outB_hdl_inst.tuser);
        tb_hdl.outN_tvalid(outN_hdl_inst.tvalid);
        tb_hdl.outN_tready(outN_hdl_inst.tready);
        tb_hdl.outN_tdata(outN_hdl_inst.tdata);
        tb_hdl.outN_tstrb(outN_hdl_inst.tstrb);
        tb_hdl.outN_tkeep(outN_hdl_inst.tkeep);
        tb_hdl.outN_tlast(outN_hdl_inst.tlast);
        tb_hdl.outN_tid(outN_hdl_inst.tid);
        tb_hdl.outN_tdest(outN_hdl_inst.tdest);
        tb_hdl.outN_tuser(outN_hdl_inst.tuser);
        tb_hdl.clk(clk);
        tb_hdl.rst_n(rst_n);
        tb_hdl.uvm_done(uvm_done);
        tb_hdl.uvm_errors(uvm_errors);
        tb_hdl.rtl_dut(rtl_dut);
        tb_hdl.model_dut(model_dut);
        tb_hdl.uvm_reset_req(uvm_reset_req);

        // The model and its BFMs exist when the run's DUT set holds the model;
        // with the RTL alone the pins toward SystemC stay bound to idle signals.
        if (axi4StreamRelay_uvm_run::modelDut) {
            chnl = std::make_unique<axi4StreamRelayChannels>("Chnl", "uvm");
            dut = std::dynamic_pointer_cast<axi4StreamRelayBase>(
                instanceFactory::createInstance(name(), "axi4StreamRelay", "axi4StreamRelay", variant, "bfmBench"));
            Q_ASSERT(dut != nullptr, "axi4StreamRelay model instance was not created");
            dut->inA(chnl->inA);
            dut->inB(chnl->inB);
            dut->inN(chnl->inN);
            dut->outA(chnl->outA);
            dut->outB(chnl->outB);
            dut->outN(chnl->outN);

            inA_bfm_inst = std::make_unique<axi4_stream_src_bfm<asData40St, asIdSt, asDestSt, sc_bv<40>, sc_bv<4>, sc_bv<4>, sc_bv<5>, sc_bv<5>, bool>>("inA_bfm_inst");
            inA_bfm_inst->if_p(chnl->inA);
            inA_bfm_inst->hdl_if_p(inA_hdl_inst);
            inA_bfm_inst->clk(clk);
            inA_bfm_inst->rst_n(rst_n);

            inB_bfm_inst = std::make_unique<axi4_stream_src_bfm<pay64St, asIdSt, asDestSt, sc_bv<64>, sc_bv<4>, sc_bv<4>, sc_bv<8>, sc_bv<8>, sc_bv<8>, asUserSt>>("inB_bfm_inst");
            inB_bfm_inst->if_p(chnl->inB);
            inB_bfm_inst->hdl_if_p(inB_hdl_inst);
            inB_bfm_inst->clk(clk);
            inB_bfm_inst->rst_n(rst_n);

            inN_bfm_inst = std::make_unique<axi4_stream_src_bfm<pay64St, asIdSt, asDestSt, sc_bv<64>, sc_bv<4>, sc_bv<4>, sc_bv<8>, sc_bv<8>, bool>>("inN_bfm_inst");
            inN_bfm_inst->if_p(chnl->inN);
            inN_bfm_inst->hdl_if_p(inN_hdl_inst);
            inN_bfm_inst->clk(clk);
            inN_bfm_inst->rst_n(rst_n);

            outA_bfm_inst = std::make_unique<axi4_stream_dst_bfm<asData40St, asIdSt, asDestSt, sc_bv<40>, sc_bv<4>, sc_bv<4>, sc_bv<5>, sc_bv<5>, bool>>("outA_bfm_inst");
            outA_bfm_inst->if_p(chnl->outA);
            outA_bfm_inst->hdl_if_p(outA_hdl_inst);
            outA_bfm_inst->clk(clk);
            outA_bfm_inst->rst_n(rst_n);

            outB_bfm_inst = std::make_unique<axi4_stream_dst_bfm<pay64St, asIdSt, asDestSt, sc_bv<64>, sc_bv<4>, sc_bv<4>, sc_bv<8>, sc_bv<8>, sc_bv<8>, asUserSt>>("outB_bfm_inst");
            outB_bfm_inst->if_p(chnl->outB);
            outB_bfm_inst->hdl_if_p(outB_hdl_inst);
            outB_bfm_inst->clk(clk);
            outB_bfm_inst->rst_n(rst_n);

            outN_bfm_inst = std::make_unique<axi4_stream_dst_bfm<pay64St, asIdSt, asDestSt, sc_bv<64>, sc_bv<4>, sc_bv<4>, sc_bv<8>, sc_bv<8>, bool>>("outN_bfm_inst");
            outN_bfm_inst->if_p(chnl->outN);
            outN_bfm_inst->hdl_if_p(outN_hdl_inst);
            outN_bfm_inst->clk(clk);
            outN_bfm_inst->rst_n(rst_n);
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

    axi4_stream_hdl_if<sc_bv<40>, sc_bv<4>, sc_bv<4>, sc_bv<5>, sc_bv<5>> inA_hdl_inst;
    axi4_stream_hdl_if<sc_bv<64>, sc_bv<4>, sc_bv<4>, sc_bv<8>, sc_bv<8>, sc_bv<8>> inB_hdl_inst;
    axi4_stream_hdl_if<sc_bv<64>, sc_bv<4>, sc_bv<4>, sc_bv<8>, sc_bv<8>> inN_hdl_inst;
    axi4_stream_hdl_if<sc_bv<40>, sc_bv<4>, sc_bv<4>, sc_bv<5>, sc_bv<5>> outA_hdl_inst;
    axi4_stream_hdl_if<sc_bv<64>, sc_bv<4>, sc_bv<4>, sc_bv<8>, sc_bv<8>, sc_bv<8>> outB_hdl_inst;
    axi4_stream_hdl_if<sc_bv<64>, sc_bv<4>, sc_bv<4>, sc_bv<8>, sc_bv<8>> outN_hdl_inst;

    std::unique_ptr<axi4StreamRelayChannels> chnl;
    std::shared_ptr<axi4StreamRelayBase> dut;
    std::unique_ptr<axi4_stream_src_bfm<asData40St, asIdSt, asDestSt, sc_bv<40>, sc_bv<4>, sc_bv<4>, sc_bv<5>, sc_bv<5>, bool>> inA_bfm_inst;
    std::unique_ptr<axi4_stream_src_bfm<pay64St, asIdSt, asDestSt, sc_bv<64>, sc_bv<4>, sc_bv<4>, sc_bv<8>, sc_bv<8>, sc_bv<8>, asUserSt>> inB_bfm_inst;
    std::unique_ptr<axi4_stream_src_bfm<pay64St, asIdSt, asDestSt, sc_bv<64>, sc_bv<4>, sc_bv<4>, sc_bv<8>, sc_bv<8>, bool>> inN_bfm_inst;
    std::unique_ptr<axi4_stream_dst_bfm<asData40St, asIdSt, asDestSt, sc_bv<40>, sc_bv<4>, sc_bv<4>, sc_bv<5>, sc_bv<5>, bool>> outA_bfm_inst;
    std::unique_ptr<axi4_stream_dst_bfm<pay64St, asIdSt, asDestSt, sc_bv<64>, sc_bv<4>, sc_bv<4>, sc_bv<8>, sc_bv<8>, sc_bv<8>, asUserSt>> outB_bfm_inst;
    std::unique_ptr<axi4_stream_dst_bfm<pay64St, asIdSt, asDestSt, sc_bv<64>, sc_bv<4>, sc_bv<4>, sc_bv<8>, sc_bv<8>, bool>> outN_bfm_inst;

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
        if (svRtl != axi4StreamRelay_uvm_run::rtlDut || svModel != axi4StreamRelay_uvm_run::modelDut) {
            const char *option = axi4StreamRelay_uvm_run::rtlDut && axi4StreamRelay_uvm_run::modelDut ? "both" : axi4StreamRelay_uvm_run::rtlDut ? "rtl" : "model";
            failure = std::format(
                "--uvmDut {} does not match the snapshot: the run expects the {}, and the SV testbench holds the {}",
                option, dutSet(axi4StreamRelay_uvm_run::rtlDut, axi4StreamRelay_uvm_run::modelDut), dutSet(svRtl, svModel));
        } else if (errors != 0) {
            failure = std::format("UVM reported {} UVM_ERROR/UVM_FATAL", errors);
        }
        if (!failure.empty()) {
            log_.logPrint(failure, LOG_ALWAYS);
            errorCode::fail(failure);
        }
        axi4StreamRelay_uvm_run::completed = true;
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

#endif // AXI4STREAMRELAY_UVM_SC_WRAPPER_H_
