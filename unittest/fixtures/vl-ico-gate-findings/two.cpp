#include <systemc.h>
#include "Vcnt.h"
#include "verilated_vcd_c.h"
#include <cstdio>
// Two Verilated tops of the same type, both traced (as --vlTrace of two --vlInst tops would do).
struct H { sc_signal<bool> clk, rst_n, y; sc_signal<sc_bv<8>> d, q; sc_signal<sc_bv<16>> n; sc_signal<bool> x[24]; };
static void bind(Vcnt& dut, H& h) {
    dut.clk(h.clk); dut.rst_n(h.rst_n); dut.d(h.d); dut.q(h.q); dut.n(h.n); dut.y(h.y);
    dut.x0(h.x[0]);
    dut.x1(h.x[1]);
    dut.x2(h.x[2]);
    dut.x3(h.x[3]);
    dut.x4(h.x[4]);
    dut.x5(h.x[5]);
    dut.x6(h.x[6]);
    dut.x7(h.x[7]);
    dut.x8(h.x[8]);
    dut.x9(h.x[9]);
    dut.x10(h.x[10]);
    dut.x11(h.x[11]);
    dut.x12(h.x[12]);
    dut.x13(h.x[13]);
    dut.x14(h.x[14]);
    dut.x15(h.x[15]);
    dut.x16(h.x[16]);
    dut.x17(h.x[17]);
    dut.x18(h.x[18]);
    dut.x19(h.x[19]);
    dut.x20(h.x[20]);
    dut.x21(h.x[21]);
    dut.x22(h.x[22]);
    dut.x23(h.x[23]);
}
int sc_main(int, char**) {
    H h1, h2; Vcnt a("a"), b("b"); bind(a, h1); bind(b, h2);
    Verilated::traceEverOn(true);
    sc_start(SC_ZERO_TIME);
    VerilatedVcdC* t = new VerilatedVcdC; a.trace(t, 99); b.trace(t, 99); t->open("two.vcd");
    sc_start(20, SC_NS);
    std::printf("done t=%s\n", sc_time_stamp().to_string().c_str());
    t->close();
    return 0;
}
