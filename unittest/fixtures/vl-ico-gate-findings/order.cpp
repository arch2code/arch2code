#include <systemc.h>
#include "Vcnt.h"
#include <cstdio>
#include <cstring>
// usage: run <mode>   mode: clkfirst | dfirst | dlate
// A rising clk edge and a data change are written by one thread. clkfirst/dfirst: same delta, both orders of
// the two writes. dlate: data one delta later (BFM-like control). The counter n must count every edge.
int sc_main(int argc, char** argv) {
    const char* mode = argc > 1 ? argv[1] : "clkfirst";
    sc_signal<bool> clk, rst_n; sc_signal<sc_bv<8>> d; sc_signal<sc_bv<8>> q; sc_signal<sc_bv<16>> n; sc_signal<bool> x[24]; sc_signal<bool> y;
    // pins-bv 2 => vectors are sc_bv
    Vcnt dut("dut");
    dut.clk(clk); dut.rst_n(rst_n); dut.d(d); dut.q(q); dut.n(n); dut.y(y);
    dut.x0(x[0]);
    dut.x1(x[1]);
    dut.x2(x[2]);
    dut.x3(x[3]);
    dut.x4(x[4]);
    dut.x5(x[5]);
    dut.x6(x[6]);
    dut.x7(x[7]);
    dut.x8(x[8]);
    dut.x9(x[9]);
    dut.x10(x[10]);
    dut.x11(x[11]);
    dut.x12(x[12]);
    dut.x13(x[13]);
    dut.x14(x[14]);
    dut.x15(x[15]);
    dut.x16(x[16]);
    dut.x17(x[17]);
    dut.x18(x[18]);
    dut.x19(x[19]);
    dut.x20(x[20]);
    dut.x21(x[21]);
    dut.x22(x[22]);
    dut.x23(x[23]);
    sc_spawn([&] {
        clk.write(0); rst_n.write(0); d.write(0);
        wait(15, SC_NS);
        rst_n.write(1);
        wait(5, SC_NS); // t=20, clk low
        for (int i = 1; i <= 6; i++) {
            // one 10 ns period per loop, rising at its start
            if (!strcmp(mode, "clkfirst")) { clk.write(1); d.write(i * 16); }
            else if (!strcmp(mode, "dfirst")) { d.write(i * 16); clk.write(1); }
            else { clk.write(1); wait(SC_ZERO_TIME); d.write(i * 16); }
            wait(5, SC_NS);
            std::printf("mode=%s i=%d t=%s q=%s n=%s\n", mode, i, sc_time_stamp().to_string().c_str(),
                        q.read().to_string(SC_HEX).c_str(), n.read().to_string(SC_DEC).c_str());
            clk.write(0);
            wait(5, SC_NS);
        }
        sc_stop();
    });
    sc_start();
    return 0;
}
