//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=pushAckRelay --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "push_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
#include "bfmBenchSys.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_pushAckRelay.block;
import bfmBench_pushAckRelay.base;
import bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
import bfmBench_pushAck;
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
#include "bfmBenchShared.h"
#include "ackLanes.h"
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(pushAckRelay), public blockBase, public pushAckRelayBase
{
private:

public:

    pushAckRelay(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~pushAckRelay() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    // One thread per lane, so each lane moves a request per clock against RTL.
    // +sc_pair runs lanes B and C from one thread instead (G18, R13).
    void laneA(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::ackRelayLane<pay1St>(log_, m_cfg, inA, outA, bfmBench_pushAck_ns::PA_LANE_A, true, false, label("A"));
    }
    void laneB(void)
    {
        if (!m_cfg.selected || bfmBench::plusargSet("sc_pair")) {
            return;
        }
        bfmBench::ackRelayLane<pay37St>(log_, m_cfg, inB, outB, bfmBench_pushAck_ns::PA_LANE_B, false, true, label("B"));
    }
    void laneC(void)
    {
        if (!m_cfg.selected || bfmBench::plusargSet("sc_pair")) {
            return;
        }
        bfmBench::ackRelayLane<pay130St>(log_, m_cfg, inC, outC, bfmBench_pushAck_ns::PA_LANE_C, false, false, label("C"));
    }
    void pairBC(void)
    {
        if (!m_cfg.selected || !bfmBench::plusargSet("sc_pair")) {
            return;
        }
        bfmBench::ackRelayPair<pay37St, pay130St>(m_cfg, inB, outB, inC, outC);
    }
    std::string label(const char *lane) const { return std::format("{}.out{}", name(), lane); }
    const bfmBench::config m_cfg = bfmBench::configOf("push_ack");

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(pushAckRelay);

// === Block factory registration (pushAckRelay) ===
void register_pushAckRelay_variants() {
    instanceFactory::registerBlock("pushAckRelay_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<pushAckRelay>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _pushAckRelay_registered = (register_pushAckRelay_variants(), 0);
} // namespace
// === End block factory registration ===

pushAckRelay::pushAckRelay(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("pushAckRelay", name(), bbMode)
        ,pushAckRelayBase(name(), variant)
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
    // Every thread exists in every run and returns at once when the run does not
    // select it. Xcelium elaborates the snapshot without the run's plusargs and
    // stops a run whose SystemC processes differ from the snapshot's.
    SC_THREAD(laneA);
    SC_THREAD(pairBC);
    SC_THREAD(laneB);
    SC_THREAD(laneC);
};
