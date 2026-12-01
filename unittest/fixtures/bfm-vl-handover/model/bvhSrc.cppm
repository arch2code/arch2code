//

// GENERATED_CODE_PARAM --block=bvhSrc --mode=module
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
export module bfmVlHandover_bvhSrc.block;
import bfmVlHandover_bvhSrc.base;
import bfmVlHandover_bvh;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
import a2c.endOfTest;
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmVlHandover_bvh_ns;
export SC_MODULE(bvhSrc), public blockBase, public bvhSrcBase
{
private:

public:

    bvhSrc(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~bvhSrc() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    void send(void);
    endOfTest m_eot;

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(bvhSrc);

// === Block factory registration (bvhSrc) ===
void register_bvhSrc_variants() {
    instanceFactory::registerBlock("bvhSrc_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<bvhSrc>(blockName, variant, bbMode)); }, "", "bfmVlHandover");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _bvhSrc_registered = (register_bvhSrc_variants(), 0);
} // namespace
// === End block factory registration ===

bvhSrc::bvhSrc(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("bvhSrc", name(), bbMode)
        ,bvhSrcBase(name(), variant)
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
    SC_THREAD(send);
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

// BVH_MODE picks the run, see test_bfm_vl_handover.py. Every call and return is
// logged with its simulation time in picoseconds. A beat carries its index.
void bvhSrc::send(void)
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
    // The send is 3 ns after the rising edge at 100 ns (105 ns on a clock
    // that starts low), long after reset releases, so the BFM is already
    // waiting for a beat. BVH_ON_EDGE moves the send onto that edge.
    if (mode != "poweron") {
        waitEdgeAfter(name(), out.get_interface(), sc_time(97, SC_NS));
        if (!std::getenv("BVH_ON_EDGE")) {
            wait(sc_time(3, SC_NS));
        }
    }
    for (unsigned k = 0; k < beats; k++) {
        bvhBeat beat;
        beat.data = k;
        std::cout << "BVH src call " << k << " " << sc_time_stamp().value() << std::endl;
        out->write(beat);
        std::cout << "BVH src ret " << k << " " << sc_time_stamp().value() << std::endl;
    }
    m_eot.setEndOfTest(true);
}
