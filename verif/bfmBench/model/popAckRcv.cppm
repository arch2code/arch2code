//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=popAckRcv --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "pop_ack_channel.h"
#include "push_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
#include "bfmBenchSys.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_popAckRcv.block;
import bfmBench_popAckRcv.base;
import bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
import bfmBench_popAck;
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
#include "bfmBenchShared.h"
#include "ackLanes.h"
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(popAckRcv), public blockBase, public popAckRcvBase
{
private:

public:

    popAckRcv(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~popAckRcv() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    // One thread per lane, so each lane moves a request per clock against RTL.
    void laneA(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::ackRcvLane<pay1St>(log_, m_cfg, inA, bfmBench_popAck_ns::PO_LANE_A, true, false, label("A"), finisher());
    }
    void laneB(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::ackRcvLane<pay37St>(log_, m_cfg, inB, bfmBench_popAck_ns::PO_LANE_B, false, true, label("B"), finisher());
    }
    void laneC(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::ackRcvLane<pay130St>(log_, m_cfg, inC, bfmBench_popAck_ns::PO_LANE_C, false, false, label("C"), finisher());
    }
    std::function<void(bool)> finisher(void) { return [this](bool pass) { m_done.finish(1, pass); }; }
    void report(void) { m_done.send(done, m_cfg.selected, bfmBench_popAck_ns::PO_LANES); }
    std::string label(const char *lane) const { return std::format("{}.in{}", name(), lane); }
    const bfmBench::config m_cfg = bfmBench::configOf("pop_ack");
    bfmBench::doneReport m_done;

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(popAckRcv);

// === Block factory registration (popAckRcv) ===
void register_popAckRcv_variants() {
    instanceFactory::registerBlock("popAckRcv_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<popAckRcv>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _popAckRcv_registered = (register_popAckRcv_variants(), 0);
} // namespace
// === End block factory registration ===

popAckRcv::popAckRcv(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("popAckRcv", name(), bbMode)
        ,popAckRcvBase(name(), variant)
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
    SC_THREAD(laneC);
    SC_THREAD(report);
};
