//

// GENERATED_CODE_PARAM --block=bvhSnk --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "rdy_vld_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
#include <cstdlib>
#include <iostream>
#include <string>
#include "q_assert.h"
#include "bfmContractCheck.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmVlHandover_bvhSnk.block;
import bfmVlHandover_bvhSnk.base;
import bfmVlHandover_bvh;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
import a2c.endOfTest;
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmVlHandover_bvh_ns;
export SC_MODULE(bvhSnk), public blockBase, public bvhSnkBase
{
private:

public:

    bvhSnk(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~bvhSnk() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    void receive(void);
    endOfTest m_eot;

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(bvhSnk);

// === Block factory registration (bvhSnk) ===
void register_bvhSnk_variants() {
    instanceFactory::registerBlock("bvhSnk_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<bvhSnk>(blockName, variant, bbMode)); }, "", "bfmVlHandover");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _bvhSnk_registered = (register_bvhSnk_variants(), 0);
} // namespace
// === End block factory registration ===

bvhSnk::bvhSnk(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("bvhSnk", name(), bbMode)
        ,bvhSnkBase(name(), variant)
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
    SC_THREAD(receive);
};

// Waits for the first rising edge after `near`, a time 3 ns before the edge
// meant, so the times hold on any clock phase. The Verilated wrapper's clock
// rises at k x 10 ns, and a 4-state wrapper's clock starts low and rises at
// 5 + k x 10 ns. near falls inside a clock phase on both. The port's channel
// is served by the BFM of the Verilated FIFO, whose clock this waits on.
inline void waitEdgeAfter(const char *who, sc_interface *chnl, const sc_time &near)
{
    wait(near - sc_time_stamp());
    const sc_in<bool> *clk = bfmClocks::of(chnl);
    Q_ASSERT_CTX_MSG(clk != nullptr, who, "no BFM serves the port; run with --vlInst", "");
    if (clk == nullptr) {
        return;
    }
    wait(clk->posedge_event());
}

// BVH_MODE picks the run, see test_bfm_vl_handover.py. hold starts reading 2 ns
// after the rising edge at 500 ns (505 ns on a clock that starts low), and
// pause stops for 52 ns before beat 8, which follows a receive on an edge. Both
// land 2 ns after a clock edge, so no read lands on one. BVH_ON_EDGE moves both
// 2 ns earlier, onto an edge.
void bvhSnk::receive(void)
{
    m_eot.registerVoter();
    const char * env = std::getenv("BVH_MODE");
    Q_ASSERT(env != nullptr, "BVH_MODE is not set");
    if (env == nullptr) {
        return;
    }
    const std::string mode = env;
    const bool known = mode == "single" || mode == "burst" || mode == "hold" || mode == "pause" || mode == "poweron";
    Q_ASSERT(known, "unknown BVH_MODE " + mode);
    if (!known) {
        return;
    }
    const unsigned beats = (mode == "single" || mode == "poweron") ? 1 : 16;
    const sc_time shift = std::getenv("BVH_ON_EDGE") ? sc_time(2, SC_NS) : SC_ZERO_TIME;
    if (mode == "hold") {
        waitEdgeAfter(name(), in.get_interface(), sc_time(497, SC_NS));
        if (!std::getenv("BVH_ON_EDGE")) {
            wait(sc_time(2, SC_NS));
        }
    }
    for (unsigned k = 0; k < beats; k++) {
        bvhBeat beat;
        if (mode == "pause" && k == 8) {
            wait(sc_time(52, SC_NS) - shift);
        }
        std::cout << "BVH snk call " << k << " " << sc_time_stamp().value() << std::endl;
        in->read(beat);
        std::cout << "BVH snk recv " << k << " " << (unsigned)beat.data << " " << sc_time_stamp().value() << std::endl;
    }
    // A few more edges, so the trace holds the last handshake.
    wait(sc_time(50, SC_NS));
    m_eot.setEndOfTest(true);
}
