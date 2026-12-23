//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiWriteRelay --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "axi_write_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
#include "bfmBenchSys.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_axiWriteRelay.block;
import bfmBench_axiWriteRelay.base;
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
export SC_MODULE(axiWriteRelay), public blockBase, public axiWriteRelayBase
{
private:

public:

    axiWriteRelay(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~axiWriteRelay() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    // The lanes move W beats one at a time. Their ports declare it before
    // the run starts, as the channel asserts.
    void end_of_elaboration() override
    {
        if (m_cfg.selected) {
            inA->setCycleTransaction(PORTTYPE_IN);
            inB->setCycleTransaction(PORTTYPE_IN);
            outA->setCycleTransaction(PORTTYPE_OUT);
            outB->setCycleTransaction(PORTTYPE_OUT);
        }
    }
    // One thread per lane; lane A is the one +sc_poll reads.
    void laneA(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::axiWrRelayLane(inA, outA, true);
    }
    void laneB(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::axiWrRelayLane(inB, outB, false, &m_cfg);
    }
    const bfmBench::config m_cfg = bfmBench::configOf("axi_write");

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(axiWriteRelay);

// === Block factory registration (axiWriteRelay) ===
void register_axiWriteRelay_variants() {
    instanceFactory::registerBlock("axiWriteRelay_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<axiWriteRelay>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _axiWriteRelay_registered = (register_axiWriteRelay_variants(), 0);
} // namespace
// === End block factory registration ===

axiWriteRelay::axiWriteRelay(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("axiWriteRelay", name(), bbMode)
        ,axiWriteRelayBase(name(), variant)
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
    // Every thread exists in every run and returns at once when the run does not
    // select it. Xcelium elaborates the snapshot without the run's plusargs and
    // stops a run whose SystemC processes differ from the snapshot's.
    SC_THREAD(laneA);
    SC_THREAD(laneB);
};
