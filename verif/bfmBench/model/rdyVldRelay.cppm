//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldRelay --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "rdy_vld_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
#include "bfmBenchLanes.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_rdyVldRelay.block;
import bfmBench_rdyVldRelay.base;
import bfmBench_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBench_bfmBenchTypes_ns;
export SC_MODULE(rdyVldRelay), public blockBase, public rdyVldRelayBase
{
private:

public:

    rdyVldRelay(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~rdyVldRelay() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    // One thread per lane, so each lane moves a beat per clock against RTL.
    // +sc_pair forwards lanes B and C from one thread instead (G18, R13).
    void laneA(void) { bfmBenchGen::relayLane(log_, inA, outA, bfmBenchGen::LANE_A, label("A")); }
    void laneB(void) { bfmBenchGen::relayLane(log_, inB, outB, bfmBenchGen::LANE_B, label("B")); }
    void laneC(void) { bfmBenchGen::relayLane(log_, inC, outC, bfmBenchGen::LANE_C, label("C")); }
    void laneN(void) { bfmBenchGen::relayLane(log_, inN, outN, bfmBenchGen::LANE_N, label("N")); }
    void pairBC(void) { bfmBenchGen::relayPair(inB, outB, bfmBenchGen::LANE_B, inC, outC, bfmBenchGen::LANE_C); }
    std::string label(const char *lane) const { return std::format("{}.out{}", name(), lane); }

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(rdyVldRelay);

// === Block factory registration (rdyVldRelay) ===
void register_rdyVldRelay_variants() {
    instanceFactory::registerBlock("rdyVldRelay_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<rdyVldRelay>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _rdyVldRelay_registered = (register_rdyVldRelay_variants(), 0);
} // namespace
// === End block factory registration ===

rdyVldRelay::rdyVldRelay(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("rdyVldRelay", name(), bbMode)
        ,rdyVldRelayBase(name(), variant)
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
    SC_THREAD(laneA);
    if (bfmBenchGen::plusargSet("sc_pair")) {
        SC_THREAD(pairBC);
    } else {
        SC_THREAD(laneB);
        SC_THREAD(laneC);
    }
    SC_THREAD(laneN);
}
