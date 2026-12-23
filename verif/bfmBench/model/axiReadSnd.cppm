//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiReadSnd --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "axi_read_channel.h"
#include "push_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
#include "bfmBenchSys.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_axiReadSnd.block;
import bfmBench_axiReadSnd.base;
import bfmBench_axiTypes;
import bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
#include "bfmBenchShared.h"
#include "axiLanes.h"
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBench_axiTypes_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(axiReadSnd), public blockBase, public axiReadSndBase
{
private:

public:

    axiReadSnd(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~axiReadSnd() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    // The lanes move R beats one at a time. Their ports declare it before
    // the run starts, as the channel asserts.
    void end_of_elaboration() override
    {
        if (m_cfg.selected) {
            outA->setCycleTransaction(PORTTYPE_OUT);
            outB->setCycleTransaction(PORTTYPE_OUT);
        }
    }
    // One thread per lane. +sc_pair sends lanes B and A from one thread
    // instead (G18, R13).
    void laneA(void)
    {
        if (!m_cfg.selected || bfmBench::plusargSet("sc_pair")) {
            return;
        }
        m_done.finish(1, bfmBench::axiRdSendLane(log_, m_cfg, outA, AX_LANE_A, false, label("A")));
    }
    void laneB(void)
    {
        if (!m_cfg.selected || bfmBench::plusargSet("sc_pair")) {
            return;
        }
        m_done.finish(1, bfmBench::axiRdSendLane(log_, m_cfg, outB, AX_LANE_B, true, label("B")));
    }
    void pairBA(void)
    {
        if (!m_cfg.selected || !bfmBench::plusargSet("sc_pair")) {
            return;
        }
        m_done.finish(2, bfmBench::axiRdSendPair(log_, m_cfg, outB, AX_LANE_B, label("B"), outA, AX_LANE_A, label("A")));
    }
    void report(void) { m_done.send(done, m_cfg.selected, AX_LANES); }
    std::string label(const char *lane) const { return std::format("{}.out{}", name(), lane); }
    const bfmBench::config m_cfg = bfmBench::configOf("axi_read");
    bfmBench::doneReport m_done;

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(axiReadSnd);

// === Block factory registration (axiReadSnd) ===
void register_axiReadSnd_variants() {
    instanceFactory::registerBlock("axiReadSnd_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<axiReadSnd>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _axiReadSnd_registered = (register_axiReadSnd_variants(), 0);
} // namespace
// === End block factory registration ===

axiReadSnd::axiReadSnd(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("axiReadSnd", name(), bbMode)
        ,axiReadSndBase(name(), variant)
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
    // Every thread exists in every run and returns at once when the run does not
    // select it. Xcelium elaborates the snapshot without the run's plusargs and
    // stops a run whose SystemC processes differ from the snapshot's.
    SC_THREAD(pairBA);
    SC_THREAD(laneA);
    SC_THREAD(laneB);
    SC_THREAD(report);
};
