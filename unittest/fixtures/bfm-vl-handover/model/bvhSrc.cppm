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

// Waits for the first rising edge after `near`, a time 3 ns before an edge one
// clock ahead of the one meant, so the times hold on any clock phase. The
// Verilated wrapper's clock rises at k x 10 ns, and a 4-state wrapper's clock
// starts low and rises at 5 + k x 10 ns. near falls inside a clock phase on
// both. The caller then waits a timed 10 ns plus its offset, which resumes in
// the first delta of the edge meant, before the clock changes, as a model
// call in an edge's timestep does. The port's channel is served by the BFM of
// the Verilated FIFO, whose clock this waits on and returns.
inline const sc_in<bool> *waitEdgeAfter(const char *who, sc_interface *chnl, const sc_time &near)
{
    wait(near - sc_time_stamp());
    const sc_in<bool> *clk = bfmClocks::of(chnl);
    Q_ASSERT_CTX_MSG(clk != nullptr, who, "no BFM serves the port; run with --vlInst", "");
    if (clk != nullptr) {
        wait(clk->posedge_event());
    }
    return clk;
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
        const sc_in<bool> *clk = waitEdgeAfter(name(), out.get_interface(), sc_time(87, SC_NS));
        const bool onEdge = std::getenv("BVH_ON_EDGE") != nullptr;
        wait(sc_time(onEdge ? 10 : 13, SC_NS));
        // On an edge the send runs before the clock rises, in the clock's
        // low phase; otherwise it runs in the high phase.
        Q_ASSERT(clk == nullptr || clk->read() != onEdge, "the send is not in the clock phase its mode means");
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
