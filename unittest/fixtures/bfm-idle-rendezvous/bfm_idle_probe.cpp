// The BFM idle paths against the generated wrapper's clock (a2c_gen_clock.h, built from
// templates/systemc/module_hdl_wrapper.py by unittest/_hdl_clock_gen.py), and the
// rdy_vld_channel direct rendezvous. Each scenario prints what a model sees; the test compares
// a run against one under A2C_BFM_POLL=1.
// usage: bfm_idle_probe rv|apb go_ps start_ps  |  bfm_idle_probe order rdy|vld|peek 0|1
#include "systemc.h"
#include "logging.h"
#include "q_assert.h"
#include "interfaceBase.h"
#include "apb_types.h"
#include "rdy_vld_bfm.h"
#include "apb_bfm.h"
#include "a2c_gen_clock.h"
#include <cstdio>
#include <cstdlib>
#include <string>

using AddrT = apbAddr8St;
using DataT = apbData32St;

static double ns() { return sc_time_stamp().to_seconds() * 1e9; }

// The generated 10 ns clock and a DUT stand-in on it that drives its ready output from go.
struct Bench : sc_module {
    a2cGenClock gen{"gen"};
    sc_signal<bool> rst_n{"rst_n", true}, go{"go", false};
    explicit Bench(sc_module_name n) : sc_module(n) {}
    void raiseGoAt(const sc_time &t) {
        sc_spawn([this, t] {
            wait(t - sc_time_stamp());
            go.write(true);
        });
    }
    void stopAt(const sc_time &t) {
        sc_spawn([this, t] {
            wait(t - sc_time_stamp());
            sc_stop();
        });
    }
};

// rdy_vld: the model writes while the DUT holds rdy low, so the BFM waits idle; go raises rdy
// at go_ps.
struct RvTop : Bench {
    rdy_vld_hdl_if<sc_bv<32>> hdl;
    rdy_vld_channel<DataT> chan{"chan", "top", BACKPRESSURE_ALLOWED};
    rdy_vld_dst_bfm<DataT, sc_bv<32>> bfm{"bfm"};
    SC_HAS_PROCESS(RvTop);
    RvTop(sc_module_name n, int goPs, int startPs) : Bench(n) {
        bfm.if_p(chan);
        bfm.hdl_if_p(hdl);
        bfm.clk(gen.clk);
        bfm.rst_n(rst_n);
        SC_METHOD(dut);
        sensitive << go;
        dont_initialize();
        sc_spawn([this, startPs] {
            wait(sc_time(startPs, SC_PS));
            for (unsigned v : {0x11u, 0x22u, 0x33u}) {
                DataT d; d.data = v;
                chan.write(d);
                std::printf("WRITE 0x%02x returned=%.3f\n", v, ns());
            }
        });
        raiseGoAt(sc_time(goPs, SC_PS));
        stopAt(sc_time(203, SC_NS));
    }
    void dut() {
        hdl.rdy.write(go.read());
    }
};

// apb: a read the DUT holds with PREADY low until go.
struct ApbTop : Bench {
    apb_hdl_if<sc_bv<8>, sc_bv<32>> hdl;
    apb_channel<AddrT, DataT> chan{"chan", "top"};
    apb_dst_bfm<AddrT, DataT, sc_bv<8>, sc_bv<32>> bfm{"bfm"};
    SC_HAS_PROCESS(ApbTop);
    ApbTop(sc_module_name n, int goPs, int startPs) : Bench(n) {
        bfm.if_p(chan);
        bfm.hdl_if_p(hdl);
        bfm.clk(gen.clk);
        bfm.rst_n(rst_n);
        bfm.observe_ifc = "obs";
        hdl.prdata.write(sc_bv<32>(0xBEEF));
        SC_METHOD(dut);
        sensitive << go;
        dont_initialize();
        sc_spawn([this, startPs] {
            wait(sc_time(startPs, SC_PS));
            AddrT a; a.address = 0x10;
            DataT d;
            bool isWrite = false;
            chan.requestWithResponse(isWrite, a, d);
            std::printf("APB done=%.3f rdata=0x%x\n", ns(), (unsigned)d.data);
        });
        raiseGoAt(sc_time(goPs, SC_PS));
        stopAt(sc_time(203, SC_NS));
    }
    void dut() {
        hdl.pready.write(go.read());
    }
};

// A reader blocked in read() (rdy, peek) or a writer blocked in write() (vld), and a
// second process on the channel woken by the same event as the other side. observerFirst
// picks which of the two the kernel runs first.
static int runOrder(const std::string &kind, bool observerFirst) {
    static rdy_vld_channel<DataT> chan("chan", "top", BACKPRESSURE_ALLOWED);
    static sc_event ev("ev");
    auto observer = [&] {
        wait(ev);
        if (kind == "rdy") {
            const bool r0 = chan.get_rdy();
            wait(SC_ZERO_TIME);
            std::printf("ORDER rdy same_delta=%d next_delta=%d\n", r0 ? 1 : 0, chan.get_rdy() ? 1 : 0);
        } else if (kind == "vld") {
            const bool v0 = chan.isActive();
            wait(SC_ZERO_TIME);
            std::printf("ORDER vld same_delta=%d next_delta=%d\n", v0 ? 1 : 0, chan.isActive() ? 1 : 0);
        } else {
            DataT p;
            chan.peek(p);
            std::printf("ORDER peek at=%.3f value=0x%x\n", ns(), (unsigned)p.data);
        }
    };
    auto side = [&] {
        wait(ev);
        DataT d;
        if (kind == "vld") {
            chan.read(d);
        } else {
            d.data = 0x55;
            chan.write(d);
        }
    };
    if (observerFirst) {
        sc_spawn(observer, "observer");
        sc_spawn(side, "side");
    } else {
        sc_spawn(side, "side");
        sc_spawn(observer, "observer");
    }
    sc_spawn([&] {
        DataT d;
        if (kind == "vld") {
            d.data = 0x55;
            chan.write(d);
        } else {
            chan.read(d);
            std::printf("ORDER read value=0x%x\n", (unsigned)d.data);
        }
    }, "blocked");
    sc_spawn([&] { wait(1, SC_NS); ev.notify(); }, "trigger");
    sc_start(10, SC_NS);
    return 0;
}

int sc_main(int argc, char **argv) {
    if (argc < 2) {
        std::fprintf(stderr, "usage: %s rv|apb go_ps start_ps | order rdy|vld|peek 0|1\n", argv[0]);
        return 2;
    }
    logging::GetInstance().setDefaultVerbosity(VERBOSITY_HIGH);
    const std::string s = argv[1];
    if (s == "order") {
        return runOrder(argv[2], std::atoi(argv[3]) != 0);
    }
    const int goPs = argc > 2 ? std::atoi(argv[2]) : 0;
    const int startPs = argc > 3 ? std::atoi(argv[3]) : 1000;
    sc_module *top = nullptr;
    if (s == "rv") top = new RvTop("top", goPs, startPs);
    else if (s == "apb") top = new ApbTop("top", goPs, startPs);
    else return 2;
    sc_start(1000, SC_NS);
    (void)top;
    return sc_get_status() == SC_STOPPED ? 0 : 3;
}
