//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=apbRelay --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "apb_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
#include "bfmBenchSys.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_apbRelay.block;
import bfmBench_apbRelay.base;
import bfmBench_apb;
import bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
#include "bfmBenchShared.h"
#include "apbLanes.h"
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBench_apb_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(apbRelay), public blockBase, public apbRelayBase
{
private:

public:

    apbRelay(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~apbRelay() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    // One thread per lane; lane A is the one +sc_poll reads. +sc_pair
    // forwards lanes B and A from one thread instead (G18).
    void laneA(void)
    {
        if (!m_cfg.selected || bfmBench::plusargSet("sc_pair")) {
            return;
        }
        bfmBench::apbRelayLane<apbAddr8St, apbData32St>(log_, m_cfg, inA, outA, false, true, label("A"));
    }
    void laneB(void)
    {
        if (!m_cfg.selected || bfmBench::plusargSet("sc_pair")) {
            return;
        }
        bfmBench::apbRelayLane<apbAddr12St, apbData37St>(log_, m_cfg, inB, outB, true, false, label("B"));
    }
    void pairBA(void)
    {
        if (!m_cfg.selected || !bfmBench::plusargSet("sc_pair")) {
            return;
        }
        bfmBench::apbRelayPair<apbAddr12St, apbData37St, apbAddr8St, apbData32St>(log_, m_cfg, inB, outB, label("B"), inA,
                                                                                outA, label("A"));
    }
    std::string label(const char *lane) const { return std::format("{}.out{}", name(), lane); }
    const bfmBench::config m_cfg = bfmBench::configOf("apb");

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(apbRelay);

// === Block factory registration (apbRelay) ===
void register_apbRelay_variants() {
    instanceFactory::registerBlock("apbRelay_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<apbRelay>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _apbRelay_registered = (register_apbRelay_variants(), 0);
} // namespace
// === End block factory registration ===

apbRelay::apbRelay(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("apbRelay", name(), bbMode)
        ,apbRelayBase(name(), variant)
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
};
