#ifndef AXIWRITERELAY_UVM_SC_WRAPPER_H_
#define AXIWRITERELAY_UVM_SC_WRAPPER_H_
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiWriteRelay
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
#include "axi_write_bfm.h"
import bfmBench_axiWriteRelay.base;
import bfmBench_axiTypes;
using namespace bfmBench_axiTypes_ns;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
import a2c.endOfTest;

// The testbench config creates the wrapper through the instanceFactory,
// which passes no DUT choice, and reads the outcome in final(), so both
// pass through here. A run holds one wrapper.
struct axiWriteRelay_uvm_run {
    static constexpr const char *notFinished = "UVM testbench did not finish: uvm_done never rose";
    static inline bool rtlDut = false;
    static inline bool modelDut = false;
    static inline bool completed = false;
};

template <typename TB_T>
class axiWriteRelay_uvm_sc_wrapper : public sc_module, public blockBase {
    // The shell takes each pin width from the boundary pin list, and the
    // BFMs take theirs from the payload types.
    static_assert(std::is_same_v<decltype(TB_T::inA_awaddr), sc_out<sc_bv<32>>>,
                  "inA_awaddr in the testbench shell is not sc_out<sc_bv<32>>");
    static_assert(std::is_same_v<decltype(TB_T::inA_wdata), sc_out<sc_bv<32>>>,
                  "inA_wdata in the testbench shell is not sc_out<sc_bv<32>>");
    static_assert(std::is_same_v<decltype(TB_T::inA_wstrb), sc_out<sc_bv<4>>>,
                  "inA_wstrb in the testbench shell is not sc_out<sc_bv<4>>");
    static_assert(std::is_same_v<decltype(TB_T::inB_awaddr), sc_out<sc_bv<40>>>,
                  "inB_awaddr in the testbench shell is not sc_out<sc_bv<40>>");
    static_assert(std::is_same_v<decltype(TB_T::inB_awid), sc_out<sc_bv<2>>>,
                  "inB_awid in the testbench shell is not sc_out<sc_bv<2>>");
    static_assert(std::is_same_v<decltype(TB_T::inB_awuser), sc_out<sc_bv<5>>>,
                  "inB_awuser in the testbench shell is not sc_out<sc_bv<5>>");
    static_assert(std::is_same_v<decltype(TB_T::inB_wdata), sc_out<sc_bv<128>>>,
                  "inB_wdata in the testbench shell is not sc_out<sc_bv<128>>");
    static_assert(std::is_same_v<decltype(TB_T::inB_wid), sc_out<sc_bv<2>>>,
                  "inB_wid in the testbench shell is not sc_out<sc_bv<2>>");
    static_assert(std::is_same_v<decltype(TB_T::inB_wstrb), sc_out<sc_bv<16>>>,
                  "inB_wstrb in the testbench shell is not sc_out<sc_bv<16>>");
    static_assert(std::is_same_v<decltype(TB_T::inB_wuser), sc_out<sc_bv<3>>>,
                  "inB_wuser in the testbench shell is not sc_out<sc_bv<3>>");
    static_assert(std::is_same_v<decltype(TB_T::inB_bid), sc_in<sc_bv<2>>>,
                  "inB_bid in the testbench shell is not sc_in<sc_bv<2>>");
    static_assert(std::is_same_v<decltype(TB_T::inB_buser), sc_in<sc_bv<3>>>,
                  "inB_buser in the testbench shell is not sc_in<sc_bv<3>>");
    static_assert(std::is_same_v<decltype(TB_T::outA_awaddr), sc_in<sc_bv<32>>>,
                  "outA_awaddr in the testbench shell is not sc_in<sc_bv<32>>");
    static_assert(std::is_same_v<decltype(TB_T::outA_wdata), sc_in<sc_bv<32>>>,
                  "outA_wdata in the testbench shell is not sc_in<sc_bv<32>>");
    static_assert(std::is_same_v<decltype(TB_T::outA_wstrb), sc_in<sc_bv<4>>>,
                  "outA_wstrb in the testbench shell is not sc_in<sc_bv<4>>");
    static_assert(std::is_same_v<decltype(TB_T::outB_awaddr), sc_in<sc_bv<40>>>,
                  "outB_awaddr in the testbench shell is not sc_in<sc_bv<40>>");
    static_assert(std::is_same_v<decltype(TB_T::outB_awid), sc_in<sc_bv<2>>>,
                  "outB_awid in the testbench shell is not sc_in<sc_bv<2>>");
    static_assert(std::is_same_v<decltype(TB_T::outB_awuser), sc_in<sc_bv<5>>>,
                  "outB_awuser in the testbench shell is not sc_in<sc_bv<5>>");
    static_assert(std::is_same_v<decltype(TB_T::outB_wdata), sc_in<sc_bv<128>>>,
                  "outB_wdata in the testbench shell is not sc_in<sc_bv<128>>");
    static_assert(std::is_same_v<decltype(TB_T::outB_wid), sc_in<sc_bv<2>>>,
                  "outB_wid in the testbench shell is not sc_in<sc_bv<2>>");
    static_assert(std::is_same_v<decltype(TB_T::outB_wstrb), sc_in<sc_bv<16>>>,
                  "outB_wstrb in the testbench shell is not sc_in<sc_bv<16>>");
    static_assert(std::is_same_v<decltype(TB_T::outB_wuser), sc_in<sc_bv<3>>>,
                  "outB_wuser in the testbench shell is not sc_in<sc_bv<3>>");
    static_assert(std::is_same_v<decltype(TB_T::outB_bid), sc_out<sc_bv<2>>>,
                  "outB_bid in the testbench shell is not sc_out<sc_bv<2>>");
    static_assert(std::is_same_v<decltype(TB_T::outB_buser), sc_out<sc_bv<3>>>,
                  "outB_buser in the testbench shell is not sc_out<sc_bv<3>>");
public:
    using self_t = axiWriteRelay_uvm_sc_wrapper<TB_T>;
    SC_HAS_PROCESS(self_t);

    axiWriteRelay_uvm_sc_wrapper(sc_module_name modulename, const char *variant, blockBaseMode bbMode) :
        sc_module(modulename),
        blockBase("axiWriteRelay_uvm_sc_wrapper", name(), bbMode),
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
        tb_hdl.inA_awaddr(inA_hdl_inst.awaddr);
        tb_hdl.inA_awid(inA_hdl_inst.awid);
        tb_hdl.inA_awlen(inA_hdl_inst.awlen);
        tb_hdl.inA_awsize(inA_hdl_inst.awsize);
        tb_hdl.inA_awburst(inA_hdl_inst.awburst);
        tb_hdl.inA_awuser(inA_hdl_inst.awuser);
        tb_hdl.inA_awvalid(inA_hdl_inst.awvalid);
        tb_hdl.inA_awready(inA_hdl_inst.awready);
        tb_hdl.inA_wdata(inA_hdl_inst.wdata);
        tb_hdl.inA_wid(inA_hdl_inst.wid);
        tb_hdl.inA_wstrb(inA_hdl_inst.wstrb);
        tb_hdl.inA_wlast(inA_hdl_inst.wlast);
        tb_hdl.inA_wuser(inA_hdl_inst.wuser);
        tb_hdl.inA_wvalid(inA_hdl_inst.wvalid);
        tb_hdl.inA_wready(inA_hdl_inst.wready);
        tb_hdl.inA_bresp(inA_hdl_inst.bresp);
        tb_hdl.inA_bid(inA_hdl_inst.bid);
        tb_hdl.inA_buser(inA_hdl_inst.buser);
        tb_hdl.inA_bvalid(inA_hdl_inst.bvalid);
        tb_hdl.inA_bready(inA_hdl_inst.bready);
        tb_hdl.inB_awaddr(inB_hdl_inst.awaddr);
        tb_hdl.inB_awid(inB_hdl_inst.awid);
        tb_hdl.inB_awlen(inB_hdl_inst.awlen);
        tb_hdl.inB_awsize(inB_hdl_inst.awsize);
        tb_hdl.inB_awburst(inB_hdl_inst.awburst);
        tb_hdl.inB_awuser(inB_hdl_inst.awuser);
        tb_hdl.inB_awvalid(inB_hdl_inst.awvalid);
        tb_hdl.inB_awready(inB_hdl_inst.awready);
        tb_hdl.inB_wdata(inB_hdl_inst.wdata);
        tb_hdl.inB_wid(inB_hdl_inst.wid);
        tb_hdl.inB_wstrb(inB_hdl_inst.wstrb);
        tb_hdl.inB_wlast(inB_hdl_inst.wlast);
        tb_hdl.inB_wuser(inB_hdl_inst.wuser);
        tb_hdl.inB_wvalid(inB_hdl_inst.wvalid);
        tb_hdl.inB_wready(inB_hdl_inst.wready);
        tb_hdl.inB_bresp(inB_hdl_inst.bresp);
        tb_hdl.inB_bid(inB_hdl_inst.bid);
        tb_hdl.inB_buser(inB_hdl_inst.buser);
        tb_hdl.inB_bvalid(inB_hdl_inst.bvalid);
        tb_hdl.inB_bready(inB_hdl_inst.bready);
        tb_hdl.outA_awaddr(outA_hdl_inst.awaddr);
        tb_hdl.outA_awid(outA_hdl_inst.awid);
        tb_hdl.outA_awlen(outA_hdl_inst.awlen);
        tb_hdl.outA_awsize(outA_hdl_inst.awsize);
        tb_hdl.outA_awburst(outA_hdl_inst.awburst);
        tb_hdl.outA_awuser(outA_hdl_inst.awuser);
        tb_hdl.outA_awvalid(outA_hdl_inst.awvalid);
        tb_hdl.outA_awready(outA_hdl_inst.awready);
        tb_hdl.outA_wdata(outA_hdl_inst.wdata);
        tb_hdl.outA_wid(outA_hdl_inst.wid);
        tb_hdl.outA_wstrb(outA_hdl_inst.wstrb);
        tb_hdl.outA_wlast(outA_hdl_inst.wlast);
        tb_hdl.outA_wuser(outA_hdl_inst.wuser);
        tb_hdl.outA_wvalid(outA_hdl_inst.wvalid);
        tb_hdl.outA_wready(outA_hdl_inst.wready);
        tb_hdl.outA_bresp(outA_hdl_inst.bresp);
        tb_hdl.outA_bid(outA_hdl_inst.bid);
        tb_hdl.outA_buser(outA_hdl_inst.buser);
        tb_hdl.outA_bvalid(outA_hdl_inst.bvalid);
        tb_hdl.outA_bready(outA_hdl_inst.bready);
        tb_hdl.outB_awaddr(outB_hdl_inst.awaddr);
        tb_hdl.outB_awid(outB_hdl_inst.awid);
        tb_hdl.outB_awlen(outB_hdl_inst.awlen);
        tb_hdl.outB_awsize(outB_hdl_inst.awsize);
        tb_hdl.outB_awburst(outB_hdl_inst.awburst);
        tb_hdl.outB_awuser(outB_hdl_inst.awuser);
        tb_hdl.outB_awvalid(outB_hdl_inst.awvalid);
        tb_hdl.outB_awready(outB_hdl_inst.awready);
        tb_hdl.outB_wdata(outB_hdl_inst.wdata);
        tb_hdl.outB_wid(outB_hdl_inst.wid);
        tb_hdl.outB_wstrb(outB_hdl_inst.wstrb);
        tb_hdl.outB_wlast(outB_hdl_inst.wlast);
        tb_hdl.outB_wuser(outB_hdl_inst.wuser);
        tb_hdl.outB_wvalid(outB_hdl_inst.wvalid);
        tb_hdl.outB_wready(outB_hdl_inst.wready);
        tb_hdl.outB_bresp(outB_hdl_inst.bresp);
        tb_hdl.outB_bid(outB_hdl_inst.bid);
        tb_hdl.outB_buser(outB_hdl_inst.buser);
        tb_hdl.outB_bvalid(outB_hdl_inst.bvalid);
        tb_hdl.outB_bready(outB_hdl_inst.bready);
        tb_hdl.clk(clk);
        tb_hdl.rst_n(rst_n);
        tb_hdl.uvm_done(uvm_done);
        tb_hdl.uvm_errors(uvm_errors);
        tb_hdl.rtl_dut(rtl_dut);
        tb_hdl.model_dut(model_dut);
        tb_hdl.uvm_reset_req(uvm_reset_req);

        // The model and its BFMs exist when the run's DUT set holds the model;
        // with the RTL alone the pins toward SystemC stay bound to idle signals.
        if (axiWriteRelay_uvm_run::modelDut) {
            chnl = std::make_unique<axiWriteRelayChannels>("Chnl", "uvm");
            dut = std::dynamic_pointer_cast<axiWriteRelayBase>(
                instanceFactory::createInstance(name(), "axiWriteRelay", "axiWriteRelay", variant, "bfmBench"));
            Q_ASSERT(dut != nullptr, "axiWriteRelay model instance was not created");
            dut->inA(chnl->inA);
            dut->inB(chnl->inB);
            dut->outA(chnl->outA);
            dut->outB(chnl->outB);

            inA_bfm_inst = std::make_unique<axi_write_src_bfm<axiAddrASt, axiDataASt, axiStrbASt, sc_bv<32>, sc_bv<32>, sc_bv<4>, bool, bool, bool, sc_bv<4>>>("inA_bfm_inst");
            inA_bfm_inst->if_p(chnl->inA);
            inA_bfm_inst->hdl_if_p(inA_hdl_inst);
            inA_bfm_inst->clk(clk);
            inA_bfm_inst->rst_n(rst_n);

            inB_bfm_inst = std::make_unique<axi_write_src_bfm<axiAddrBSt, axiDataBSt, axiStrbBSt, sc_bv<40>, sc_bv<128>, sc_bv<16>, sc_bv<5>, sc_bv<3>, sc_bv<3>, sc_bv<2>, axiUser5St, axiUser3St, axiUser3St, axiIdB2T, 2>>("inB_bfm_inst");
            inB_bfm_inst->if_p(chnl->inB);
            inB_bfm_inst->hdl_if_p(inB_hdl_inst);
            inB_bfm_inst->clk(clk);
            inB_bfm_inst->rst_n(rst_n);

            outA_bfm_inst = std::make_unique<axi_write_dst_bfm<axiAddrASt, axiDataASt, axiStrbASt, sc_bv<32>, sc_bv<32>, sc_bv<4>, bool, bool, bool, sc_bv<4>>>("outA_bfm_inst");
            outA_bfm_inst->if_p(chnl->outA);
            outA_bfm_inst->hdl_if_p(outA_hdl_inst);
            outA_bfm_inst->clk(clk);
            outA_bfm_inst->rst_n(rst_n);

            outB_bfm_inst = std::make_unique<axi_write_dst_bfm<axiAddrBSt, axiDataBSt, axiStrbBSt, sc_bv<40>, sc_bv<128>, sc_bv<16>, sc_bv<5>, sc_bv<3>, sc_bv<3>, sc_bv<2>, axiUser5St, axiUser3St, axiUser3St, axiIdB2T, 2>>("outB_bfm_inst");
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

    axi_write_hdl_if<sc_bv<32>, sc_bv<32>, sc_bv<4>> inA_hdl_inst;
    axi_write_hdl_if<sc_bv<40>, sc_bv<128>, sc_bv<16>, sc_bv<5>, sc_bv<3>, sc_bv<3>, sc_bv<2>> inB_hdl_inst;
    axi_write_hdl_if<sc_bv<32>, sc_bv<32>, sc_bv<4>> outA_hdl_inst;
    axi_write_hdl_if<sc_bv<40>, sc_bv<128>, sc_bv<16>, sc_bv<5>, sc_bv<3>, sc_bv<3>, sc_bv<2>> outB_hdl_inst;

    std::unique_ptr<axiWriteRelayChannels> chnl;
    std::shared_ptr<axiWriteRelayBase> dut;
    std::unique_ptr<axi_write_src_bfm<axiAddrASt, axiDataASt, axiStrbASt, sc_bv<32>, sc_bv<32>, sc_bv<4>, bool, bool, bool, sc_bv<4>>> inA_bfm_inst;
    std::unique_ptr<axi_write_src_bfm<axiAddrBSt, axiDataBSt, axiStrbBSt, sc_bv<40>, sc_bv<128>, sc_bv<16>, sc_bv<5>, sc_bv<3>, sc_bv<3>, sc_bv<2>, axiUser5St, axiUser3St, axiUser3St, axiIdB2T, 2>> inB_bfm_inst;
    std::unique_ptr<axi_write_dst_bfm<axiAddrASt, axiDataASt, axiStrbASt, sc_bv<32>, sc_bv<32>, sc_bv<4>, bool, bool, bool, sc_bv<4>>> outA_bfm_inst;
    std::unique_ptr<axi_write_dst_bfm<axiAddrBSt, axiDataBSt, axiStrbBSt, sc_bv<40>, sc_bv<128>, sc_bv<16>, sc_bv<5>, sc_bv<3>, sc_bv<3>, sc_bv<2>, axiUser5St, axiUser3St, axiUser3St, axiIdB2T, 2>> outB_bfm_inst;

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
        if (svRtl != axiWriteRelay_uvm_run::rtlDut || svModel != axiWriteRelay_uvm_run::modelDut) {
            const char *option = axiWriteRelay_uvm_run::rtlDut && axiWriteRelay_uvm_run::modelDut ? "both" : axiWriteRelay_uvm_run::rtlDut ? "rtl" : "model";
            failure = std::format(
                "--uvmDut {} does not match the snapshot: the run expects the {}, and the SV testbench holds the {}",
                option, dutSet(axiWriteRelay_uvm_run::rtlDut, axiWriteRelay_uvm_run::modelDut), dutSet(svRtl, svModel));
        } else if (errors != 0) {
            failure = std::format("UVM reported {} UVM_ERROR/UVM_FATAL", errors);
        }
        if (!failure.empty()) {
            log_.logPrint(failure, LOG_ALWAYS);
            errorCode::fail(failure);
        }
        axiWriteRelay_uvm_run::completed = true;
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

#endif // AXIWRITERELAY_UVM_SC_WRAPPER_H_
