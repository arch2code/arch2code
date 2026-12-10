//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=mcSnd --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "axi4_stream_channel.h"
#include "axi_read_channel.h"
#include "axi_write_channel.h"
#include "push_ack_channel.h"
#include "rdy_vld_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
#include "bfmBenchSys.h"
#include "tracker.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_mcSnd.block;
import bfmBench_mcSnd.base;
import bfmBenchCommon_bfmBenchTypes;
import bfmBench_multicycle;
import bfmBench_axiTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
import bfmBench_axi4Stream;
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
#include "bfmBenchShared.h"
#include "axi4StreamLanes.h"
#include "axiLanes.h"
#include "mcLanes.h"
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
using namespace bfmBench_multicycle_ns;
using namespace bfmBench_axiTypes_ns;
export SC_MODULE(mcSnd), public blockBase, public mcSndBase
{
private:

public:

    mcSnd(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~mcSnd() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    // One thread per lane.
    void laneRL(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::mcSendLane<pay64St>(m_cfg, outRL, MC_LANE_RL, bfmBench::mcMode::list);
        m_done.finish(1, true);
    }
    void laneRK(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::mcSendLane<pay64St>(m_cfg, outRK, MC_LANE_RK, bfmBench::mcMode::tag);
        m_done.finish(1, true);
    }
    void laneSF(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::mcSendLane<bfmBench::mcAsBeat>(m_cfg, outSF, MC_LANE_SF, bfmBench::mcMode::fixed);
        m_done.finish(1, true);
    }
    void laneSL(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::mcSendLane<bfmBench::mcAsBeat>(m_cfg, outSL, MC_LANE_SL, bfmBench::mcMode::list);
        m_done.finish(1, true);
    }
    void laneSK(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::mcSendLane<bfmBench::mcAsBeat>(m_cfg, outSK, MC_LANE_SK, bfmBench::mcMode::tag);
        m_done.finish(1, true);
    }
    void laneAF(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        m_done.finish(1, bfmBench::mcAxiRdSendLane(log_, m_cfg, outAF, MC_LANE_AF, MC_AX_BEATS, label("AF")));
    }
    void laneAL(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        m_done.finish(1, bfmBench::mcAxiRdSendLane(log_, m_cfg, outAL, MC_LANE_AL, 0, label("AL")));
    }
    void laneWF(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        m_done.finish(1, bfmBench::mcAxiWrSendLane(log_, m_cfg, outWF, MC_LANE_WF, MC_AX_BEATS, label("WF")));
    }
    void laneWL(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        m_done.finish(1, bfmBench::mcAxiWrSendLane(log_, m_cfg, outWL, MC_LANE_WL, 0, label("WL")));
    }
    void report(void) { m_done.send(done, m_cfg.selected, MC_LANES); }
    std::string label(const char *lane) const { return std::format("{}.out{}", name(), lane); }
    const bfmBench::config m_cfg = bfmBench::configOf("multicycle");
    bfmBench::doneReport m_done;

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(mcSnd);

// === Block factory registration (mcSnd) ===
void register_mcSnd_variants() {
    instanceFactory::registerBlock("mcSnd_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<mcSnd>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _mcSnd_registered = (register_mcSnd_variants(), 0);
} // namespace
// === End block factory registration ===

mcSnd::mcSnd(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("mcSnd", name(), bbMode)
        ,mcSndBase(name(), variant)
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
    // Every thread exists in every run and returns at once when the run does not
    // select it. Xcelium elaborates the snapshot without the run's plusargs and
    // stops a run whose SystemC processes differ from the snapshot's.
    SC_THREAD(laneRL);
    SC_THREAD(laneRK);
    SC_THREAD(laneSF);
    SC_THREAD(laneSL);
    SC_THREAD(laneSK);
    SC_THREAD(laneAF);
    SC_THREAD(laneAL);
    SC_THREAD(laneWF);
    SC_THREAD(laneWL);
    SC_THREAD(report);
};
