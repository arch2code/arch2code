// A clock written high during construction (as the HDL wrapper does under Verilator) and a BFM-like
// module that registers a rising-edge callback with bfmEdgeHub in its constructor.
#include <systemc.h>
#include "bfmClockEdge.h"
#include <cstdio>
struct B : sc_module {
    sc_in<bool> clk; int calls = 0;
    SC_HAS_PROCESS(B);
    B(sc_module_name n) : sc_module(n) { bfmEdgeHub::on(clk, true, [this] { calls++; }); }
};
int sc_main(int, char**) {
    sc_signal<bool> clk;
    B b("b"); b.clk(clk);
    clk.write(true);
    sc_start(1, SC_NS);
    std::printf("CALLS_AT_START=%d\n", b.calls);
    clk.write(false); sc_start(1, SC_NS); clk.write(true); sc_start(1, SC_NS);
    std::printf("CALLS_AFTER_RISE=%d\n", b.calls);
    return 0;
}
