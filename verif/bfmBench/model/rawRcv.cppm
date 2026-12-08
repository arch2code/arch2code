//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rawRcv --mode=module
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
export module bfmBench_rawRcv.block;
import bfmBench_rawRcv.base;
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
export SC_MODULE(rawRcv), public blockBase, public rawRcvBase
{
private:

public:

    rawRcv(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~rawRcv() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    // One thread per lane, which never waits between read() calls unless an
    // option asks it to.
    void laneA(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::levelRcvLane<pay37St>(log_, m_cfg, inA, bfmBench_raw_ns::RW_LANE_A, true, false, label("A"), finisher());
    }
    void laneB(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::levelRcvLane<pay1St>(log_, m_cfg, inB, bfmBench_raw_ns::RW_LANE_B, false, false, label("B"), finisher());
    }
    void laneC(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::levelRcvLane<pay130St>(log_, m_cfg, inC, bfmBench_raw_ns::RW_LANE_C, false, false, label("C"), finisher());
    }
    std::function<void(bool)> finisher(void) { return [this](bool pass) { m_done.finish(1, pass); }; }
    void report(void) { m_done.send(done, m_cfg.selected, bfmBench_raw_ns::RW_LANES); }
    std::string label(const char *lane) const { return std::format("{}.in{}", name(), lane); }
    const bfmBench::config m_cfg = bfmBench::configOf("raw");
    bfmBench::doneReport m_done;

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(rawRcv);

// === Block factory registration (rawRcv) ===
void register_rawRcv_variants() {
    instanceFactory::registerBlock("rawRcv_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<rawRcv>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _rawRcv_registered = (register_rawRcv_variants(), 0);
} // namespace
// === End block factory registration ===

rawRcv::rawRcv(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("rawRcv", name(), bbMode)
        ,rawRcvBase(name(), variant)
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
