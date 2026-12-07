//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldSnd --mode=module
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
export module bfmBench_rdyVldSnd.block;
import bfmBench_rdyVldSnd.base;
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
export SC_MODULE(rdyVldSnd), public blockBase, public rdyVldSndBase
{
private:

public:

    rdyVldSnd(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~rdyVldSnd() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    // One thread per lane, so each lane moves a beat per clock against RTL.
    // +sc_pair runs lanes B and C from one thread instead (G18, R13).
    void laneA(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        m_done.finish(1, bfmBench::sendLane(log_, m_cfg, outA, bfmBench::RV_LANE_A, label("A"), false));
    }
    void laneB(void)
    {
        if (!m_cfg.selected || bfmBench::plusargSet("sc_pair")) {
            return;
        }
        m_done.finish(1, bfmBench::sendLane(log_, m_cfg, outB, bfmBench::RV_LANE_B, label("B"), false));
    }
    void laneC(void)
    {
        if (!m_cfg.selected || bfmBench::plusargSet("sc_pair")) {
            return;
        }
        m_done.finish(1, bfmBench::sendLane(log_, m_cfg, outC, bfmBench::RV_LANE_C, label("C"), false));
    }
    void laneN(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        m_done.finish(1, bfmBench::sendLane(log_, m_cfg, outN, bfmBench::RV_LANE_N, label("N"), false));
    }
    void laneM1(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        m_done.finish(1, bfmBench::sendLane(log_, m_cfg, outM1, bfmBench::RV_LANE_M1, label("M1"), true));
    }
    void laneM2(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        m_done.finish(1, bfmBench::sendLane(log_, m_cfg, outM2, bfmBench::RV_LANE_M2, label("M2"), true));
    }
    void laneM4(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        m_done.finish(1, bfmBench::sendLane(log_, m_cfg, outM4, bfmBench::RV_LANE_M4, label("M4"), true));
    }
    void pairBC(void)
    {
        if (!m_cfg.selected || !bfmBench::plusargSet("sc_pair")) {
            return;
        }
        bfmBench::sendPair(m_cfg, outB, bfmBench::RV_LANE_B, outC, bfmBench::RV_LANE_C);
        m_done.finish(2, true);
    }
    void report(void) { m_done.send(done, m_cfg.selected, bfmBench::RV_LANES); }
    std::string label(const char *lane) const { return std::format("{}.out{}", name(), lane); }
    const bfmBench::config m_cfg = bfmBench::configOf("rdy_vld");
    bfmBench::doneReport m_done;

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(rdyVldSnd);

// === Block factory registration (rdyVldSnd) ===
void register_rdyVldSnd_variants() {
    instanceFactory::registerBlock("rdyVldSnd_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<rdyVldSnd>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _rdyVldSnd_registered = (register_rdyVldSnd_variants(), 0);
} // namespace
// === End block factory registration ===

rdyVldSnd::rdyVldSnd(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("rdyVldSnd", name(), bbMode)
        ,rdyVldSndBase(name(), variant)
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
    SC_THREAD(laneN);
    SC_THREAD(laneM1);
    SC_THREAD(laneM2);
    SC_THREAD(laneM4);
    SC_THREAD(report);
}
