#include <systemc.h>
#include "Vcnt.h"
#include "verilated_vcd_c.h"
#include <cstdio>
#include <cstring>
// usage: run <order>   order: cfirst | dfirst  (write order of clk fall and x0 toggle, same delta)
// env TRACE=1 enables the VCD trace of the Verilated top (adds the falling-edge eval); env A2C_VL_FALL_EVAL=1 does the same without trace.
int sc_main(int argc, char** argv) {
    const char* order = argc > 1 ? argv[1] : "cfirst";
    sc_signal<bool> clk, rst_n; sc_signal<sc_bv<8>> d; sc_signal<sc_bv<8>> q; sc_signal<sc_bv<16>> n; sc_signal<bool> x[24]; sc_signal<bool> y;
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
    Verilated::traceEverOn(true);
    VerilatedVcdC* tfp = nullptr;
    if (std::getenv("TRACE")) { sc_start(SC_ZERO_TIME); /* Verilator requires elaboration done before trace() */ tfp = new VerilatedVcdC; dut.trace(tfp, 99); tfp->open("fall.vcd"); }
    sc_spawn([&] {
        clk.write(1); rst_n.write(1); d.write(0);
        wait(7, SC_NS);
        for (int i = 1; i <= 4; i++) {
            // falling edge and an input change in the same delta
            if (!strcmp(order, "cfirst")) { clk.write(0); x[0].write(i & 1); }
            else { x[0].write(i & 1); clk.write(0); }
            wait(5, SC_NS);
            std::printf("order=%s i=%d t=%s y=%d\n", order, i, sc_time_stamp().to_string().c_str(), (int)y.read());
            clk.write(1);
            wait(5, SC_NS);
        }
        sc_stop();
    });
    sc_start();
    if (tfp) { tfp->close(); }
    return 0;
}
