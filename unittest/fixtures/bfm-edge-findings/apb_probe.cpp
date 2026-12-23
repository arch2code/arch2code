// apb_dst_bfm with a hand-written RTL completer: a reset during an access phase (redrive),
// and PREADY rising at a chosen delta of an edge's timestep.
#include "systemc.h"
#include "logging.h"
#include "q_assert.h"
#include "interfaceBase.h"
#include "apb_types.h"
#include "apb_bfm.h"
#include <cstdio>
#include <cstdlib>
#include <string>

using AddrT = apbAddr8St;
using DataT = apbData32St;
using Hdl = apb_hdl_if<sc_bv<8>, sc_bv<32>>;

static const sc_time HALF(5, SC_NS);

SC_MODULE(Top) {
    sc_signal<bool> clk{"clk"}, rst_n{"rst_n"};
    Hdl hdl;
    apb_channel<AddrT, DataT> chan{"chan", "top"};
    apb_dst_bfm<AddrT, DataT, sc_bv<8>, sc_bv<32>> bfm{"bfm"};
    std::string test;
    int p1 = 0, p2 = 0, p3 = 0;
    uint64_t edges = 0;
    sc_time t_done;
    uint32_t rdata = 0xFFFFFFFF;
    int pready_rise_edge = 0;

    SC_CTOR(Top) {
        bfm.if_p(chan);
        bfm.hdl_if_p(hdl);
        bfm.clk(clk);
        bfm.rst_n(rst_n);
        bfm.observe_ifc = "obs";
        SC_THREAD(clock_thread);
        SC_THREAD(reset_thread);
        SC_THREAD(model_thread);
        SC_THREAD(slave_thread);
    }
    // rises at 5, 15, 25 ns ...
    void clock_thread() {
        clk = false;
        while (true) {
            wait(HALF); clk = true; ++edges;
            wait(HALF); clk = false;
        }
    }
    void reset_thread() {
        rst_n = false;
        wait(22, SC_NS);
        rst_n = true;                       // between the rises at 15 and 25
        if (test == "reset") {
            // wait for the first access phase, then reset in the middle of it
            wait(hdl.penable.posedge_event());
            wait(p1, SC_NS);                // p1: ns after penable rises
            rst_n = false;
            wait(p2, SC_NS);                // reset length
            rst_n = true;
        }
    }
    void model_thread() {
        wait(1, SC_NS);
        AddrT a; a.address = 0x10;
        DataT d;
        bool isWrite = false;
        chan.requestWithResponse(isWrite, a, d);
        rdata = d.data;
        t_done = sc_time_stamp();
        std::printf("RESULT test=%s done_ns=%.3f rdata=0x%08x\n", test.c_str(), t_done.to_seconds() * 1e9, rdata);
        wait(60, SC_NS);
        sc_stop();
    }
    void slave_thread() {
        hdl.pready.write(false);
        hdl.prdata.write(sc_bv<32>(0));
        if (test == "reset") {
            // 1st access phase: leave PREADY low. After the reset the BFM redrives.
            wait(hdl.penable.posedge_event());
            wait(hdl.penable.negedge_event());       // reset idled the pins
            wait(hdl.penable.posedge_event());       // redriven access phase
            uint64_t base = edges;
            while (edges < base + (uint64_t)p3) wait(clk.posedge_event());   // p3 rising edges with PREADY low
            wait(p1 > 0 ? 3 : 3, SC_NS);            // between two edges
            hdl.prdata.write(sc_bv<32>(0x1234));
            hdl.pready.write(true);
            wait(clk.posedge_event());
            wait(1, SC_NS);
            hdl.pready.write(false);
        } else if (test == "delta") {
            // sleep p1 access edges with PREADY low, then in the edge's timestep PREADY rises at
            // delta p2 and PRDATA settles at delta p2+1
            wait(hdl.penable.posedge_event());
            for (int i = 0; i < p1; ++i) wait(clk.posedge_event());
            for (int i = 0; i < p2; ++i) wait(SC_ZERO_TIME);
            hdl.pready.write(true);
            wait(SC_ZERO_TIME);
            hdl.prdata.write(sc_bv<32>(0xBEEF));
            wait(clk.posedge_event());
            wait(1, SC_NS);
            hdl.pready.write(false);
            hdl.prdata.write(sc_bv<32>(0));
        }
    }
};

int sc_main(int argc, char **argv) {
    if (argc < 5) { std::fprintf(stderr, "usage: %s TEST p1 p2 p3\n", argv[0]); return 2; }
    logging::GetInstance().setDefaultVerbosity(VERBOSITY_HIGH);
    Top top("top");
    top.test = argv[1];
    top.p1 = std::atoi(argv[2]);
    top.p2 = std::atoi(argv[3]);
    top.p3 = std::atoi(argv[4]);
    sc_start(2000, SC_NS);
    if (sc_get_status() == SC_STOPPED) return 0;
    std::printf("TIMEOUT test=%s\n", top.test.c_str());
    return 3;
}
