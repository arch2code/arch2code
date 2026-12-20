#ifndef UVMREUSECHAIN_UVM_SC_WRAPPER_H_
#define UVMREUSECHAIN_UVM_SC_WRAPPER_H_
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=uvmReuseChain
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
#include "apb_bfm.h"
#include "push_ack_bfm.h"
#include "rdy_vld_bfm.h"
import uvmReuse_uvmReuseChain.base;
import uvmReuse_uvmReuseChain.block;
import uvmReuseLeaf;
using namespace uvmReuseLeaf_ns;
import uvmReuse;
using namespace uvmReuse_ns;
import uvmReuse.uvmReuseChain.config;
import a2c.endOfTest;

// The testbench config creates the wrapper through the instanceFactory,
// which passes no DUT choice, and reads the outcome in final(), so both
// pass through here. A run holds one wrapper.
struct uvmReuseChain_uvm_run {
    static constexpr const char *notFinished = "UVM testbench did not finish: uvm_done never rose";
    static inline bool rtlDut = false;
    static inline bool modelDut = false;
    static inline bool completed = false;
};

template <typename TB_T, typename Config>
class uvmReuseChain_uvm_sc_wrapper : public sc_module, public blockBase {
    // The shell takes each pin width from the boundary pin list, and the
    // BFMs take theirs from the payload types.
    static_assert(std::is_same_v<decltype(TB_T::in_data), sc_out<sc_bv<17>>>,
                  "in_data in the testbench shell is not sc_out<sc_bv<17>>");
    static_assert(std::is_same_v<decltype(TB_T::out_data), sc_in<sc_bv<17>>>,
                  "out_data in the testbench shell is not sc_in<sc_bv<17>>");
    static_assert(std::is_same_v<decltype(TB_T::apbReg_paddr), sc_out<sc_bv<32>>>,
                  "apbReg_paddr in the testbench shell is not sc_out<sc_bv<32>>");
    static_assert(std::is_same_v<decltype(TB_T::apbReg_pwdata), sc_out<sc_bv<32>>>,
                  "apbReg_pwdata in the testbench shell is not sc_out<sc_bv<32>>");
    static_assert(std::is_same_v<decltype(TB_T::apbReg_prdata), sc_in<sc_bv<32>>>,
                  "apbReg_prdata in the testbench shell is not sc_in<sc_bv<32>>");
public:
    using self_t = uvmReuseChain_uvm_sc_wrapper<TB_T, Config>;
    SC_HAS_PROCESS(self_t);

    uvmReuseChain_uvm_sc_wrapper(sc_module_name modulename, const char *variant, blockBaseMode bbMode) :
        sc_module(modulename),
        blockBase("uvmReuseChain_uvm_sc_wrapper", name(), bbMode),
        tb_hdl("tb_hdl"),
        clk("clk"),
        clkAux("clkAux"),
        rst_n("rst_n", false),
        rstAux_n("rstAux_n", false),
        clk_half_(sc_time(1, SC_NS) / 2),
        clkAux_half_(sc_time(3, SC_NS) / 2),
        uvm_done("uvm_done"),
        uvm_errors("uvm_errors"),
        rtl_dut("rtl_dut"),
        model_dut("model_dut"),
        uvm_reset_req("uvm_reset_req"),
        m_eot(true)
    {
        tb_hdl.in_vld(in_hdl_inst.vld);
        tb_hdl.in_data(in_hdl_inst.data);
        tb_hdl.in_rdy(in_hdl_inst.rdy);
        tb_hdl.out_vld(out_hdl_inst.vld);
        tb_hdl.out_data(out_hdl_inst.data);
        tb_hdl.out_rdy(out_hdl_inst.rdy);
        tb_hdl.apbReg_paddr(apbReg_hdl_inst.paddr);
        tb_hdl.apbReg_psel(apbReg_hdl_inst.psel);
        tb_hdl.apbReg_penable(apbReg_hdl_inst.penable);
        tb_hdl.apbReg_pwrite(apbReg_hdl_inst.pwrite);
        tb_hdl.apbReg_pwdata(apbReg_hdl_inst.pwdata);
        tb_hdl.apbReg_pready(apbReg_hdl_inst.pready);
        tb_hdl.apbReg_prdata(apbReg_hdl_inst.prdata);
        tb_hdl.apbReg_pslverr(apbReg_hdl_inst.pslverr);
        tb_hdl.clk(clk);
        tb_hdl.clkAux(clkAux);
        tb_hdl.rst_n(rst_n);
        tb_hdl.rstAux_n(rstAux_n);
        tb_hdl.uvm_done(uvm_done);
        tb_hdl.uvm_errors(uvm_errors);
        tb_hdl.rtl_dut(rtl_dut);
        tb_hdl.model_dut(model_dut);
        tb_hdl.uvm_reset_req(uvm_reset_req);

        // The model and its BFMs exist when the run's DUT set holds the model;
        // with the RTL alone the pins toward SystemC stay bound to idle signals.
        if (uvmReuseChain_uvm_run::modelDut) {
            chnl = std::make_unique<uvmReuseChainChannels<Config>>("Chnl", "uvm");
            dut = std::dynamic_pointer_cast<uvmReuseChainBase<Config>>(
                instanceFactory::createInstance<uvmReuseChain<Config>>(name(), "uvmReuseChain", "uvmReuseChain", variant, "uvmReuse"));
            Q_ASSERT(dut != nullptr, "uvmReuseChain model instance was not created");
            dut->in(chnl->in);
            dut->out(chnl->out);
            dut->apbReg(chnl->apbReg);

            in_bfm_inst = std::make_unique<rdy_vld_src_bfm<uvmReuseBeatSt, sc_bv<17>>>("in_bfm_inst");
            in_bfm_inst->if_p(chnl->in);
            in_bfm_inst->hdl_if_p(in_hdl_inst);
            in_bfm_inst->clk(clk);
            in_bfm_inst->rst_n(rst_n);

            out_bfm_inst = std::make_unique<rdy_vld_dst_bfm<uvmReuseBeatSt, sc_bv<17>>>("out_bfm_inst");
            out_bfm_inst->if_p(chnl->out);
            out_bfm_inst->hdl_if_p(out_hdl_inst);
            out_bfm_inst->clk(clk);
            out_bfm_inst->rst_n(rst_n);

            apbReg_bfm_inst = std::make_unique<apb_src_bfm<uvmReuseAddrSt, uvmReuseDataSt, sc_bv<32>, sc_bv<32>>>("apbReg_bfm_inst");
            apbReg_bfm_inst->if_p(chnl->apbReg);
            apbReg_bfm_inst->hdl_if_p(apbReg_hdl_inst);
            apbReg_bfm_inst->clk(clk);
            apbReg_bfm_inst->rst_n(rst_n);
        }

        clk.write(false);
        clkAux.write(false);
        SC_METHOD(clock_gen_clk__m);
        SC_METHOD(clock_gen_clkAux__m);
        SC_THREAD(reset_driver_rst_n);
        SC_THREAD(reset_driver_rstAux_n);
        SC_THREAD(uvm_watch);
        SC_THREAD(eot_thread);
    }

    void setTimed(int nsec, timedDelayMode mode) override {}
    void setLogging(verbosity_e verbosity) override {}

private:
    TB_T tb_hdl;
    sc_signal<bool> clk;
    sc_signal<bool> clkAux;
    sc_signal<bool> rst_n;
    sc_signal<bool> rstAux_n;
    sc_time clk_half_;
    sc_time clkAux_half_;
    sc_signal<bool> uvm_done;
    sc_signal<sc_bv<32>> uvm_errors;
    sc_signal<bool> rtl_dut;
    sc_signal<bool> model_dut;
    sc_signal<bool> uvm_reset_req;

    rdy_vld_hdl_if<sc_bv<17>> in_hdl_inst;
    rdy_vld_hdl_if<sc_bv<17>> out_hdl_inst;
    apb_hdl_if<sc_bv<32>, sc_bv<32>> apbReg_hdl_inst;

    std::unique_ptr<uvmReuseChainChannels<Config>> chnl;
    std::shared_ptr<uvmReuseChainBase<Config>> dut;
    std::unique_ptr<rdy_vld_src_bfm<uvmReuseBeatSt, sc_bv<17>>> in_bfm_inst;
    std::unique_ptr<rdy_vld_dst_bfm<uvmReuseBeatSt, sc_bv<17>>> out_bfm_inst;
    std::unique_ptr<apb_src_bfm<uvmReuseAddrSt, uvmReuseDataSt, sc_bv<32>, sc_bv<32>>> apbReg_bfm_inst;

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
    void clock_gen_clkAux() { clock_gen(clkAux, clkAux_half_, clock_gen_clkAux_fall_); }
    bool clock_gen_clkAux_started_ = false;
    bfmDirectFall::rec *clock_gen_clkAux_fall_ = bfmDirectFall::add(&clkAux);
    void clock_gen_clkAux__m() { clock_step(clkAux, clkAux_half_, clock_gen_clkAux_started_, clock_gen_clkAux_fall_); }
    void reset_driver_rst_n() { reset_driver(rst_n, clk, 3); }
    void reset_driver_rstAux_n() { reset_driver(rstAux_n, clkAux, 3); }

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
        if (svRtl != uvmReuseChain_uvm_run::rtlDut || svModel != uvmReuseChain_uvm_run::modelDut) {
            const char *option = uvmReuseChain_uvm_run::rtlDut && uvmReuseChain_uvm_run::modelDut ? "both" : uvmReuseChain_uvm_run::rtlDut ? "rtl" : "model";
            failure = std::format(
                "--uvmDut {} does not match the snapshot: the run expects the {}, and the SV testbench holds the {}",
                option, dutSet(uvmReuseChain_uvm_run::rtlDut, uvmReuseChain_uvm_run::modelDut), dutSet(svRtl, svModel));
        } else if (errors != 0) {
            failure = std::format("UVM reported {} UVM_ERROR/UVM_FATAL", errors);
        }
        if (!failure.empty()) {
            log_.logPrint(failure, LOG_ALWAYS);
            errorCode::fail(failure);
        }
        uvmReuseChain_uvm_run::completed = true;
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

#endif // UVMREUSECHAIN_UVM_SC_WRAPPER_H_
