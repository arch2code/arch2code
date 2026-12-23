// Finding 1: the wrapper's clock_step() (templates/systemc/module_hdl_wrapper.py), reproduced
// with the real bfmDirectFall record, drives clka of the DUT. clkb belongs to the domain of a
// status BFM that drives en. usage: Vtwoclk_hdl_sv_wrapper  (env A2C_NO_CLK_SLEEP / A2C_VL_NO_FAST_EVAL pick the reference)
#include <systemc.h>
#include <cstdio>
#include <cstdlib>
#include <string>
#include "Vtwoclk_hdl_sv_wrapper.h"

void q_assert_body(bool, const char *, int, std::string, std::string, std::string) { std::abort(); }

// clock_step() of the generated wrapper, minus the lockstep-socket branch.
struct ClockStep : sc_module {
    SC_HAS_PROCESS(ClockStep);
    a2c_clock_signal sig;
    bfmDirectFall::rec *fall;
    sc_time half{5, SC_NS};
    bool started = false;
    int rises = 0;
    void step() {
        if (fall && fall->resuming) {
            fall->resuming = false;
            const sc_time now = sc_time_stamp();
            if (now < fall->nextEdgeAt) {
                next_trigger(fall->nextEdgeAt - now);
                return;
            }
        }
        if (started) {
            const bool rising = !sig.read();
            sig.write(rising);
            if (rising) {
                ++rises;
                fall->onRise(half);
            } else {
                fall->onFall();
                if (fall->trySleep()) {
                    next_trigger(fall->wakeEvent);
                    return;
                }
            }
        }
        started = true;
        next_trigger(half);
    }
    explicit ClockStep(sc_module_name nm) : sc_module(nm), sig("clka") {
        fall = bfmDirectFall::add(&sig);
        fall->sharedTiming = true;
        SC_METHOD(step);
    }
};

SC_MODULE(tb) {
    ClockStep clka{"clka_gen"};
    sc_signal<bool> clkb{"clkb"}, rst_n{"rst_n", false}, en{"en", false};
    sc_signal<sc_bv<8>> din{"din"}, q{"q"}, comb_out{"comb_out"};
    Vtwoclk_hdl_sv_wrapper *dut;
    void clkb_gen() { wait(2, SC_NS); while (true) { wait(50, SC_NS); clkb.write(!clkb.read()); } }
    void stim() {
        wait(32, SC_NS);
        rst_n.write(true);
        wait(300, SC_NS);  // en low: the DUT reaches its fixed point
        std::printf("clka sleeping before en rises: %d\n", clka.fall->sleeping ? 1 : 0);
        if (std::getenv("TB_DEBUG")) {
            const auto *r = clka.fall;
            std::printf("dbg may=%d shared=%d gatable=%d blocked=%d hasT=%d meas=%d active=%d elab=%u/%u duts=%zu quiescent=%d fallOn=%d fast=%d\n",
                        r->maySleep(), r->sharedTiming, r->gatable, r->sleepBlocked, r->hasTiming, r->measured, r->activeCount,
                        r->elabPosBinds, r->knownElabPosBinds, r->duts.size(), dut->a2cQuiescent, dut->a2cFallOn, dut->a2cFastActive);
        }
        wait(clkb.posedge_event());  // the status BFM drives en on clkb
        en.write(true);
        const int risesAtEn = clka.rises;
        wait(200, SC_NS);  // 20 nominal clka periods
        std::printf("clka sleeping after en rises: %d\n", clka.fall->sleeping ? 1 : 0);
        std::printf("clka rises after en: nominal 20, observed %d; q=%u\n", clka.rises - risesAtEn,
                    q.read().to_uint());
        sc_stop();
    }
    SC_CTOR(tb) {
        dut = new Vtwoclk_hdl_sv_wrapper("dut");
        dut->clka(clka.sig); dut->clkb(clkb); dut->rst_n(rst_n); dut->en(en);
        dut->din(din); dut->q(q); dut->comb_out(comb_out);
        SC_THREAD(clkb_gen); SC_THREAD(stim);
    }
};
int sc_main(int, char **) { tb t("t"); sc_start(); return 0; }
