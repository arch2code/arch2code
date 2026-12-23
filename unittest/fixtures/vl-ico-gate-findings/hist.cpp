#include <systemc.h>
#include "Vcnt.h"
#include <cstdio>
#include <cstring>
// d glitches to 0xAA while clk is low, then clk rises and d changes to i*16 in the SAME delta.
// RTL semantics (single eval, inputs sampled after both changes): q = i*16, q2 = previous q = (i-1)*16.
// Prints "q2 stale" if q2 ever holds 0xAA (a value that was never captured by a correct single evaluation).
int sc_main(int argc, char** argv) {
    sc_signal<bool> clk, rst_n, y; sc_signal<sc_bv<8>> d, q, q2; sc_signal<sc_bv<16>> n; sc_signal<bool> x[24];
    Vcnt dut("dut");
    dut.clk(clk); dut.rst_n(rst_n); dut.d(d); dut.q(q); dut.q2(q2); dut.n(n); dut.y(y);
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
    bool bad = false;
    sc_spawn([&] {
        clk.write(0); rst_n.write(0); d.write(0); wait(15, SC_NS); rst_n.write(1); wait(5, SC_NS);
        for (int i = 1; i <= 5; i++) {
            d.write(0xAA); wait(2, SC_NS);                       // glitch while clk low
            clk.write(1); d.write(i * 16); wait(3, SC_NS);        // same delta
            const unsigned eq = (i - 1) * 16;
            const unsigned gq = q.read().to_uint(), gq2 = q2.read().to_uint();
            std::printf("i=%d q=0x%02x q2=0x%02x (expect q=0x%02x q2=0x%02x)%s\n", i, gq, gq2, i * 16, eq, (gq2 != eq || gq != (unsigned)i * 16) ? "  <-- WRONG" : "");
            if (gq2 != eq) bad = true;
            clk.write(0); wait(5, SC_NS);
        }
        std::printf("RESULT %s\n", bad ? "FAIL q2 stale" : "PASS");
        sc_stop();
    });
    sc_start();
    return bad ? 1 : 0;
}
