//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldRcv --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "push_ack_channel.h"
#include "rdy_vld_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
#include "bfmBenchSys.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_rdyVldRcv.block;
import bfmBench_rdyVldRcv.base;
import bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
import bfmBench_rdyVld;
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
#include "bfmBenchShared.h"
#include "rdyVldLanes.h"
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(rdyVldRcv), public blockBase, public rdyVldRcvBase
{
private:

public:

    rdyVldRcv(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~rdyVldRcv() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    // One thread per lane, so each lane moves a beat per clock against RTL.
    void laneA(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::rcvLane(log_, m_cfg, inA, bfmBench::RV_LANE_A, label("A"), false, finisher());
    }
    void laneB(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::rcvLane(log_, m_cfg, inB, bfmBench::RV_LANE_B, label("B"), false, finisher());
    }
    void laneC(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::rcvLane(log_, m_cfg, inC, bfmBench::RV_LANE_C, label("C"), false, finisher());
    }
    void laneN(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::rcvLane(log_, m_cfg, inN, bfmBench::RV_LANE_N, label("N"), false, finisher());
    }
    void laneM1(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::rcvLane(log_, m_cfg, inM1, bfmBench::RV_LANE_M1, label("M1"), true, finisher());
    }
    void laneM2(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::rcvLane(log_, m_cfg, inM2, bfmBench::RV_LANE_M2, label("M2"), true, finisher());
    }
    void laneM4(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::rcvLane(log_, m_cfg, inM4, bfmBench::RV_LANE_M4, label("M4"), true, finisher());
    }
    std::function<void(bool)> finisher(void) { return [this](bool pass) { m_done.finish(1, pass); }; }
    void report(void) { m_done.send(done, m_cfg.selected, bfmBench::RV_LANES); }
    std::string label(const char *lane) const { return std::format("{}.in{}", name(), lane); }
    const bfmBench::config m_cfg = bfmBench::configOf("rdy_vld");
    bfmBench::doneReport m_done;

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(rdyVldRcv);

// === Block factory registration (rdyVldRcv) ===
void register_rdyVldRcv_variants() {
    instanceFactory::registerBlock("rdyVldRcv_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<rdyVldRcv>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _rdyVldRcv_registered = (register_rdyVldRcv_variants(), 0);
} // namespace
// === End block factory registration ===

rdyVldRcv::rdyVldRcv(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("rdyVldRcv", name(), bbMode)
        ,rdyVldRcvBase(name(), variant)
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
    SC_THREAD(laneN);
    SC_THREAD(laneM1);
    SC_THREAD(laneM2);
    SC_THREAD(laneM4);
    SC_THREAD(report);
}
