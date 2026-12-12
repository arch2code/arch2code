//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axi4StreamRelay --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "axi4_stream_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
#include "bfmBenchSys.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_axi4StreamRelay.block;
import bfmBench_axi4StreamRelay.base;
import bfmBench_axi4Stream;
import bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
import bfmBench_axi4Stream;
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
#include "bfmBenchShared.h"
#include "axi4StreamLanes.h"
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBench_axi4Stream_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(axi4StreamRelay), public blockBase, public axi4StreamRelayBase
{
private:

public:

    axi4StreamRelay(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~axi4StreamRelay() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    // One thread per lane, so each lane moves a beat per clock against RTL.
    // +sc_pair runs lanes B and A from one thread instead (G18, R13).
    void laneA(void)
    {
        if (!m_cfg.selected || bfmBench::plusargSet("sc_pair")) {
            return;
        }
        bfmBench::asRelayLane(log_, m_cfg, inA, outA, bfmBench::AS_LANE_A, label("A"));
    }
    void laneB(void)
    {
        if (!m_cfg.selected || bfmBench::plusargSet("sc_pair")) {
            return;
        }
        bfmBench::asRelayLane(log_, m_cfg, inB, outB, bfmBench::AS_LANE_B, label("B"));
    }
    void laneN(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::asRelayLane(log_, m_cfg, inN, outN, bfmBench::AS_LANE_N, label("N"));
    }
    void pairBA(void)
    {
        if (!m_cfg.selected || !bfmBench::plusargSet("sc_pair")) {
            return;
        }
        bfmBench::asRelayPair(inB, outB, bfmBench::AS_LANE_B, inA, outA, bfmBench::AS_LANE_A);
    }
    std::string label(const char *lane) const { return std::format("{}.out{}", name(), lane); }
    const bfmBench::config m_cfg = bfmBench::configOf("axi4_stream");

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(axi4StreamRelay);

// === Block factory registration (axi4StreamRelay) ===
void register_axi4StreamRelay_variants() {
    instanceFactory::registerBlock("axi4StreamRelay_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<axi4StreamRelay>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _axi4StreamRelay_registered = (register_axi4StreamRelay_variants(), 0);
} // namespace
// === End block factory registration ===

axi4StreamRelay::axi4StreamRelay(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("axi4StreamRelay", name(), bbMode)
        ,axi4StreamRelayBase(name(), variant)
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
    // Every thread exists in every run and returns at once when the run does not
    // select it. Xcelium elaborates the snapshot without the run's plusargs and
    // stops a run whose SystemC processes differ from the snapshot's.
    SC_THREAD(laneN);
    SC_THREAD(pairBA);
    SC_THREAD(laneB);
    SC_THREAD(laneA);
};
