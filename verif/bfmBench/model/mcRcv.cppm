//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=mcRcv --mode=module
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
export module bfmBench_mcRcv.block;
import bfmBench_mcRcv.base;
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
export SC_MODULE(mcRcv), public blockBase, public mcRcvBase
{
private:

public:

    mcRcv(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~mcRcv() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    // One thread per lane.
    void laneRL(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::mcRcvLane<pay64St>(log_, m_cfg, inRL, MC_LANE_RL, bfmBench::mcMode::list, label("RL"), finisher());
    }
    void laneRK(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::mcRcvLane<pay64St>(log_, m_cfg, inRK, MC_LANE_RK, bfmBench::mcMode::tag, label("RK"), finisher());
    }
    void laneSF(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::mcRcvLane<bfmBench::mcAsBeat>(log_, m_cfg, inSF, MC_LANE_SF, bfmBench::mcMode::fixed, label("SF"), finisher());
    }
    void laneSL(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::mcRcvLane<bfmBench::mcAsBeat>(log_, m_cfg, inSL, MC_LANE_SL, bfmBench::mcMode::list, label("SL"), finisher());
    }
    void laneSK(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::mcRcvLane<bfmBench::mcAsBeat>(log_, m_cfg, inSK, MC_LANE_SK, bfmBench::mcMode::tag, label("SK"), finisher());
    }
    std::function<void(bool)> finisher(void) { return [this](bool pass) { m_done.finish(1, pass); }; }
    void laneAF(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::mcAxiRdRcvLane(log_, m_cfg, inAF, MC_LANE_AF, MC_AX_BEATS, label("AF"), finisher());
    }
    void laneAL(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::mcAxiRdRcvLane(log_, m_cfg, inAL, MC_LANE_AL, 0, label("AL"), finisher());
    }
    void laneWF(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::mcAxiWrRcvLane(log_, m_cfg, inWF, MC_LANE_WF, MC_AX_BEATS, label("WF"), finisher());
    }
    void laneWL(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::mcAxiWrRcvLane(log_, m_cfg, inWL, MC_LANE_WL, 0, label("WL"), finisher());
    }
    void report(void) { m_done.send(done, m_cfg.selected, MC_LANES); }
    std::string label(const char *lane) const { return std::format("{}.in{}", name(), lane); }
    const bfmBench::config m_cfg = bfmBench::configOf("multicycle");
    bfmBench::doneReport m_done;

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(mcRcv);

// === Block factory registration (mcRcv) ===
void register_mcRcv_variants() {
    instanceFactory::registerBlock("mcRcv_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<mcRcv>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _mcRcv_registered = (register_mcRcv_variants(), 0);
} // namespace
// === End block factory registration ===

mcRcv::mcRcv(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("mcRcv", name(), bbMode)
        ,mcRcvBase(name(), variant)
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
