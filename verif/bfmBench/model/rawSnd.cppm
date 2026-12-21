//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rawSnd --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "push_ack_channel.h"
#include "raw_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
#include "bfmBenchSys.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_rawSnd.block;
import bfmBench_rawSnd.base;
import bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
import bfmBench_raw;
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
#include "bfmBenchShared.h"
#include "levelLanes.h"
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(rawSnd), public blockBase, public rawSndBase
{
private:

public:

    rawSnd(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~rawSnd() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    // One thread per lane; the RTL receivers check the values.
    void laneA(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::levelSendLane<pay37St>(m_cfg, outA, bfmBench_raw_ns::RW_LANE_A, true); m_done.finish(1, true);
    }
    void laneB(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::levelSendLane<pay1St>(m_cfg, outB, bfmBench_raw_ns::RW_LANE_B, false); m_done.finish(1, true);
    }
    void laneC(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::levelSendLane<pay130St>(m_cfg, outC, bfmBench_raw_ns::RW_LANE_C, false); m_done.finish(1, true);
    }
    void report(void) { m_done.send(done, m_cfg.selected, bfmBench_raw_ns::RW_LANES); }
    const bfmBench::config m_cfg = bfmBench::configOf("raw");
    bfmBench::doneReport m_done;

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(rawSnd);

// === Block factory registration (rawSnd) ===
void register_rawSnd_variants() {
    instanceFactory::registerBlock("rawSnd_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<rawSnd>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _rawSnd_registered = (register_rawSnd_variants(), 0);
} // namespace
// === End block factory registration ===

rawSnd::rawSnd(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("rawSnd", name(), bbMode)
        ,rawSndBase(name(), variant)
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
