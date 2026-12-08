//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=ahbRelay --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "ahb_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
#include "bfmBenchSys.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_ahbRelay.block;
import bfmBench_ahbRelay.base;
import bfmBench_ahb;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
import bfmBenchCommon_bfmBenchTypes;
#include "bfmBenchShared.h"
#include "ahbLanes.h"
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBench_ahb_ns;
export SC_MODULE(ahbRelay), public blockBase, public ahbRelayBase
{
private:

public:

    ahbRelay(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~ahbRelay() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    void laneA(void)
    {
        auto locked = bfmBench::ahbLockMirror(inA, outA);
        if (m_cfg.selected) {
            bfmBench::ahbRelayLane<ahbLaneAAddrSt, ahbLaneADataSt>(m_cfg, inA, outA, false, true, locked);
        }
    }
    void laneB(void)
    {
        auto locked = bfmBench::ahbLockMirror(inB, outB);
        if (m_cfg.selected) {
            bfmBench::ahbRelayLane<ahbLaneBAddrSt, ahbLaneBDataSt>(m_cfg, inB, outB, true, false, locked);
        }
    }
    const bfmBench::config m_cfg = bfmBench::configOf("ahb");

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(ahbRelay);

// === Block factory registration (ahbRelay) ===
void register_ahbRelay_variants() {
    instanceFactory::registerBlock("ahbRelay_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<ahbRelay>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _ahbRelay_registered = (register_ahbRelay_variants(), 0);
} // namespace
// === End block factory registration ===

ahbRelay::ahbRelay(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("ahbRelay", name(), bbMode)
        ,ahbRelayBase(name(), variant)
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
