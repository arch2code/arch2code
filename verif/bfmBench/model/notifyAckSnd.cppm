//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=notifyAckSnd --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "notify_ack_channel.h"
#include "push_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
#include "bfmBenchSys.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_notifyAckSnd.block;
import bfmBench_notifyAckSnd.base;
import bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
import bfmBench_notifyAck;
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
#include "bfmBenchShared.h"
#include "ackLanes.h"
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(notifyAckSnd), public blockBase, public notifyAckSndBase
{
private:

public:

    notifyAckSnd(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~notifyAckSnd() override = default;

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
        m_done.finish(1, bfmBench::ackSendLane<bool>(log_, m_cfg, outA, bfmBench_notifyAck_ns::NA_LANE_A, false, label("A")));
    }
    void laneB(void)
    {
        if (!m_cfg.selected || bfmBench::plusargSet("sc_pair")) {
            return;
        }
        m_done.finish(1, bfmBench::ackSendLane<bool>(log_, m_cfg, outB, bfmBench_notifyAck_ns::NA_LANE_B, true, label("B")));
    }
    void laneC(void)
    {
        if (!m_cfg.selected || bfmBench::plusargSet("sc_pair")) {
            return;
        }
        m_done.finish(1, bfmBench::ackSendLane<bool>(log_, m_cfg, outC, bfmBench_notifyAck_ns::NA_LANE_C, false, label("C")));
    }
    void pairBC(void)
    {
        if (!m_cfg.selected || !bfmBench::plusargSet("sc_pair")) {
            return;
        }
        m_done.finish(2, bfmBench::ackSendPair<bool, bool>(log_, m_cfg, outB, bfmBench_notifyAck_ns::NA_LANE_B, label("B"), outC,
                                                             bfmBench_notifyAck_ns::NA_LANE_C, label("C")));
    }
    void report(void) { m_done.send(done, m_cfg.selected, bfmBench_notifyAck_ns::NA_LANES); }
    std::string label(const char *lane) const { return std::format("{}.out{}", name(), lane); }
    const bfmBench::config m_cfg = bfmBench::configOf("notify_ack");
    bfmBench::doneReport m_done;

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(notifyAckSnd);

// === Block factory registration (notifyAckSnd) ===
void register_notifyAckSnd_variants() {
    instanceFactory::registerBlock("notifyAckSnd_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<notifyAckSnd>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _notifyAckSnd_registered = (register_notifyAckSnd_variants(), 0);
} // namespace
// === End block factory registration ===

notifyAckSnd::notifyAckSnd(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("notifyAckSnd", name(), bbMode)
        ,notifyAckSndBase(name(), variant)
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
    SC_THREAD(report);
};
