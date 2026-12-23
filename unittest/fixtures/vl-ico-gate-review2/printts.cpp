// Finding 11: $printtimescale runs on every rising edge in the unpatched model. The design is
// reset, then held idle, so its state is constant from the third edge on.
#include <systemc.h>
#include <cstdio>
#include "Vprintts_hdl_sv_wrapper.h"

SC_MODULE(tb) {
    sc_signal<bool> clk{"clk"}, rst_n{"rst_n", false}, en{"en", false};
    sc_signal<sc_bv<8>> din{"din"}, q{"q"}, comb_out{"comb_out"};
    Vprintts_hdl_sv_wrapper *dut;
    void tick() { while (true) { wait(5, SC_NS); clk.write(!clk.read()); } }  // rises at 5, 15, ... 95 ns
    void stim() { wait(12, SC_NS); rst_n.write(true); wait(86, SC_NS); sc_stop(); }
    SC_CTOR(tb) {
        dut = new Vprintts_hdl_sv_wrapper("dut");
        dut->clk(clk); dut->rst_n(rst_n); dut->en(en); dut->din(din); dut->q(q); dut->comb_out(comb_out);
        SC_THREAD(tick); SC_THREAD(stim);
    }
};
int sc_main(int, char **) { tb t("t"); sc_start(); return 0; }
