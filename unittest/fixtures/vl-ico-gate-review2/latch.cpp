// Finding 2: en pulses high between two rising edges of clk; the flop must see the latched d.
#include <systemc.h>
#include <cstdio>
#include "Vlatch_hdl_sv_wrapper.h"

SC_MODULE(tb) {
    sc_signal<bool> clk{"clk"}, en{"en", false};
    sc_signal<sc_bv<8>> d{"d"}, q{"q"}, comb_out{"comb_out"};
    Vlatch_hdl_sv_wrapper *dut;
    void tick() { while (true) { wait(5, SC_NS); clk.write(!clk.read()); } }  // rises at 5, 15, 25 ns
    void stim() {
        wait(17, SC_NS);
        d.write(sc_bv<8>(0x5a));
        en.write(true);
        wait(1, SC_NS);
        en.write(false);  // the latch has captured d = 0x5a
        wait(10, SC_NS);  // t = 28 ns, past the rising edge at 25 ns
        std::printf("Q=%u\n", q.read().to_uint());
        sc_stop();
    }
    SC_CTOR(tb) {
        dut = new Vlatch_hdl_sv_wrapper("dut");
        dut->clk(clk); dut->en(en); dut->d(d); dut->q(q); dut->comb_out(comb_out);
        SC_THREAD(tick); SC_THREAD(stim);
    }
};
int sc_main(int, char **) { tb t("t"); sc_start(); return 0; }
