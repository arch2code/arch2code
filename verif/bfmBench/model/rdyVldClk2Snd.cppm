//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldClk2Snd --mode=module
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
export module bfmBench_rdyVldClk2Snd.block;
import bfmBench_rdyVldClk2Snd.base;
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
export SC_MODULE(rdyVldClk2Snd), public blockBase, public rdyVldClk2SndBase
{
private:

public:

    rdyVldClk2Snd(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~rdyVldClk2Snd() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    // One thread per lane, so each lane moves a beat per clock against RTL.
    void laneA(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        m_done.finish(1, bfmBench::sendLane(log_, m_cfg, outA, bfmBench::RV_LANE_A, label("A"), false));
    }
    void laneB(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        m_done.finish(1, bfmBench::sendLane(log_, m_cfg, outB, bfmBench::RV_LANE_B, label("B"), false));
    }
    void report(void) { m_done.send(done, m_cfg.selected, 2); }
    std::string label(const char *lane) const { return std::format("{}.out{}", name(), lane); }
    const bfmBench::config m_cfg = bfmBench::configOf("rdy_vld_clk2");
    bfmBench::doneReport m_done;

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(rdyVldClk2Snd);

// === Block factory registration (rdyVldClk2Snd) ===
void register_rdyVldClk2Snd_variants() {
    instanceFactory::registerBlock("rdyVldClk2Snd_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<rdyVldClk2Snd>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _rdyVldClk2Snd_registered = (register_rdyVldClk2Snd_variants(), 0);
} // namespace
// === End block factory registration ===

rdyVldClk2Snd::rdyVldClk2Snd(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("rdyVldClk2Snd", name(), bbMode)
        ,rdyVldClk2SndBase(name(), variant)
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
    SC_THREAD(report);
}
