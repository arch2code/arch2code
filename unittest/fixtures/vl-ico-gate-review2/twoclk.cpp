// Finding 1: the wrapper's clock_step() (templates/systemc/module_hdl_wrapper.py) drives clka
// of the DUT. clkb belongs to the domain of a status BFM that drives en. usage: Vtwoclk_hdl_sv_wrapper  (env A2C_NO_CLK_SLEEP / A2C_VL_NO_FAST_EVAL pick the reference)
#include <systemc.h>
#include <cstdio>
#include <cstdlib>
#include <string>
#include "Vtwoclk_hdl_sv_wrapper.h"

void q_assert_body(bool, const char *, int, std::string, std::string, std::string) { std::abort(); }

// ClockA: the generated wrapper's clock code for clka (a2c_gen_clock.h, unittest/_hdl_clock_gen.py).
#include "a2c_gen_clock.h"

SC_MODULE(tb) {
    ClockA gen{"clka_gen"};
    bfmDirectFall::rec *clka() { return gen.clock_gen_clka_fall_; }
    sc_signal<bool> clkb{"clkb"}, rst_n{"rst_n", false}, en{"en", false};
    sc_signal<sc_bv<8>> din{"din"}, q{"q"}, comb_out{"comb_out"};
    Vtwoclk_hdl_sv_wrapper *dut;
    void clkb_gen() { wait(2, SC_NS); while (true) { wait(50, SC_NS); clkb.write(!clkb.read()); } }
    void stim() {
        wait(32, SC_NS);
        rst_n.write(true);
        wait(300, SC_NS);  // en low: the DUT reaches its fixed point
        std::printf("clka sleeping before en rises: %d\n", clka()->sleeping ? 1 : 0);
        if (std::getenv("TB_DEBUG")) {
            const auto *r = clka();
            std::printf("dbg may=%d shared=%d gatable=%d blocked=%d hasT=%d meas=%d active=%d elab=%u/%u duts=%zu quiescent=%d fallOn=%d fast=%d\n",
                        r->maySleep(), r->sharedTiming, r->gatable, r->sleepBlocked, r->hasTiming, r->measured, r->activeCount,
                        r->elabPosBinds, r->knownElabPosBinds, r->duts.size(), dut->a2cQuiescent, dut->a2cFallOn, dut->a2cFastActive);
        }
        wait(clkb.posedge_event());  // the status BFM drives en on clkb
        en.write(true);
        wait(SC_ZERO_TIME);  // the DUT sees en and wakes clka, which rebuilds its rise count
        wait(SC_ZERO_TIME);
        const uint64_t risesAtEn = clka()->rises;
        wait(200, SC_NS);  // 20 nominal clka periods
        std::printf("clka sleeping after en rises: %d\n", clka()->sleeping ? 1 : 0);
        std::printf("clka rises after en: nominal 20, observed %llu; q=%u\n", (unsigned long long)(clka()->rises - risesAtEn),
                    q.read().to_uint());
        sc_stop();
    }
    SC_CTOR(tb) {
        dut = new Vtwoclk_hdl_sv_wrapper("dut");
        dut->clka(gen.clka); dut->clkb(clkb); dut->rst_n(rst_n); dut->en(en);
        dut->din(din); dut->q(q); dut->comb_out(comb_out);
        SC_THREAD(clkb_gen); SC_THREAD(stim);
    }
};
int sc_main(int, char **) { tb t("t"); sc_start(); return 0; }
