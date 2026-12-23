// Finding 4: Verilated::assertOn(true) after the design went quiescent, with no input change.
#include <systemc.h>
#include <cstdio>
#include "Vassertctl_hdl_sv_wrapper.h"

SC_MODULE(tb) {
    sc_signal<bool> clk{"clk"}, err{"err", false}, q{"q"};
    sc_signal<sc_bv<8>> d{"d"}, comb_out{"comb_out"};
    Vassertctl_hdl_sv_wrapper *dut;
    void tick() { while (true) { wait(5, SC_NS); clk.write(!clk.read()); } }  // rises at 5, 15, ... ns
    void stim() {
        wait(7, SC_NS);
        err.write(true);   // never changes again
        wait(200, SC_NS);  // many edges with assertions off: the design settles
        Verilated::assertOn(true);
        std::printf("assertions on at %s\n", sc_time_stamp().to_string().c_str());
        wait(100, SC_NS);  // ten more edges
        sc_stop();
    }
    SC_CTOR(tb) {
        dut = new Vassertctl_hdl_sv_wrapper("dut");
        dut->clk(clk); dut->err(err); dut->d(d); dut->q(q); dut->comb_out(comb_out);
        SC_THREAD(tick); SC_THREAD(stim);
    }
};
int sc_main(int argc, char **argv) {
    Verilated::commandArgs(argc, argv);
    Verilated::assertOn(false);
    tb t("t");
    sc_start();
    return 0;
}
