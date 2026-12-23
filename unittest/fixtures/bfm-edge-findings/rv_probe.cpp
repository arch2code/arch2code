// rdy_vld_src_bfm (rdyVldSrcDriver) with a hand-written RTL producer: the reader enters read()
// just after the first rising edge, before the BFM has measured the clock.
#include "systemc.h"
#include "logging.h"
#include "q_assert.h"
#include "interfaceBase.h"
#include "apb_types.h"
#include "rdy_vld_bfm.h"
#include <cstdio>
#include <cstdlib>
#include <string>

using DataT = apbData32St;
using Hdl = rdy_vld_hdl_if<sc_bv<32>>;
static const sc_time HALF(5, SC_NS);

SC_MODULE(Top) {
    sc_signal<bool> clk{"clk"}, rst_n{"rst_n"};
    Hdl hdl;
    rdy_vld_channel<DataT> chan{"chan", "top", BACKPRESSURE_ALLOWED};
    rdy_vld_src_bfm<DataT, sc_bv<32>> bfm{"bfm"};
    int p1 = 1, p2 = 2000;       // reader entry / vld rise, ps after the first rise
    int firstRise = 0;           // first rise at 5 ns
    uint64_t edges = 0;
    int hs_edge = -1;
    double hs_ns = -1;

    SC_CTOR(Top) {
        bfm.if_p(chan);
        bfm.hdl_if_p(hdl);
        bfm.clk(clk);
        bfm.rst_n(rst_n);
        SC_THREAD(clock_thread);
        SC_THREAD(reset_thread);
        SC_THREAD(model_thread);
        SC_THREAD(hdl_thread);
    }
    void clock_thread() {
        clk = false;
        while (true) {
            wait(HALF); clk = true; ++edges;
            wait(HALF); clk = false;
        }
    }
    void reset_thread() { rst_n = true; }       // released from time 0: no earlier fall, no reset edge
    void model_thread() {
        wait(HALF + sc_time(p1, SC_PS));
        DataT d;
        chan.read(d);
        std::printf("RESULT read_ns=%.3f data=0x%08x hs_edge=%d hs_ns=%.3f\n", sc_time_stamp().to_seconds() * 1e9,
                    (unsigned)d.data, hs_edge, hs_ns);
        wait(30, SC_NS);
        sc_stop();
    }
    void hdl_thread() {
        hdl.vld.write(false);
        wait(HALF + sc_time(p2, SC_PS));
        DataT d; d.data = 0xA5A5;
        hdl.data.write(d.sc_pack());
        hdl.vld.write(true);
        while (true) {
            wait(clk.posedge_event());
            // the edge samples the values as they were before it
            if (hdl.vld.read() && hdl.rdy.read()) {
                hs_edge = (int)edges;
                hs_ns = sc_time_stamp().to_seconds() * 1e9;
                wait(1, SC_NS);
                hdl.vld.write(false);
                break;
            }
        }
        wait();
    }
};

int sc_main(int argc, char **argv) {
    logging::GetInstance().setDefaultVerbosity(VERBOSITY_HIGH);
    Top top("top");
    if (argc > 1) top.p1 = std::atoi(argv[1]);
    if (argc > 2) top.p2 = std::atoi(argv[2]);
    sc_start(500, SC_NS);
    if (sc_get_status() == SC_STOPPED) return 0;
    std::printf("TIMEOUT p1=%d p2=%d hs_edge=%d\n", top.p1, top.p2, top.hs_edge);
    return 3;
}
