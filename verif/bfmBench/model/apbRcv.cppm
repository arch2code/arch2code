//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=apbRcv --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "apb_channel.h"
#include "push_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
#include "bfmBenchSys.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_apbRcv.block;
import bfmBench_apbRcv.base;
import bfmBench_apb;
import bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
#include "bfmBenchShared.h"
#include "apbLanes.h"
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBench_apb_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(apbRcv), public blockBase, public apbRcvBase
{
private:

public:

    apbRcv(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~apbRcv() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    // One thread per lane; lane A is the one +sc_poll reads.
    void laneA(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::apbRcvLane<apbAddr8St, apbData32St>(log_, m_cfg, inA, AP_LANE_A, false, true, label("A"), finisher());
    }
    void laneB(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::apbRcvLane<apbAddr12St, apbData37St>(log_, m_cfg, inB, AP_LANE_B, true, false, label("B"), finisher());
    }
    std::function<void(bool)> finisher(void) { return [this](bool pass) { m_done.finish(1, pass); }; }
    void report(void) { m_done.send(done, m_cfg.selected, AP_LANES); }
    std::string label(const char *lane) const { return std::format("{}.in{}", name(), lane); }
    const bfmBench::config m_cfg = bfmBench::configOf("apb");
    bfmBench::doneReport m_done;

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(apbRcv);

// === Block factory registration (apbRcv) ===
void register_apbRcv_variants() {
    instanceFactory::registerBlock("apbRcv_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<apbRcv>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _apbRcv_registered = (register_apbRcv_variants(), 0);
} // namespace
// === End block factory registration ===

apbRcv::apbRcv(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("apbRcv", name(), bbMode)
        ,apbRcvBase(name(), variant)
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
};
