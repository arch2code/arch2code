//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiWriteSnd --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "axi_write_channel.h"
#include "push_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
#include "bfmBenchSys.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_axiWriteSnd.block;
import bfmBench_axiWriteSnd.base;
import bfmBench_axiTypes;
import bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
#include "bfmBenchShared.h"
#include "axiLanes.h"
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBench_axiTypes_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(axiWriteSnd), public blockBase, public axiWriteSndBase
{
private:

public:

    axiWriteSnd(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~axiWriteSnd() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    // The lanes move W beats one at a time. Their ports declare it before
    // the run starts, as the channel asserts.
    void end_of_elaboration() override
    {
        if (m_cfg.selected) {
            outA->setCycleTransaction(PORTTYPE_OUT);
            outB->setCycleTransaction(PORTTYPE_OUT);
        }
    }
    // One thread per lane.
    void laneA(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        m_done.finish(1, bfmBench::axiWrSendLane(log_, m_cfg, outA, AX_LANE_A, false, label("A")));
    }
    void laneB(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        m_done.finish(1, bfmBench::axiWrSendLane(log_, m_cfg, outB, AX_LANE_B, true, label("B")));
    }
    void report(void) { m_done.send(done, m_cfg.selected, AX_LANES); }
    std::string label(const char *lane) const { return std::format("{}.out{}", name(), lane); }
    const bfmBench::config m_cfg = bfmBench::configOf("axi_write");
    bfmBench::doneReport m_done;

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(axiWriteSnd);

// === Block factory registration (axiWriteSnd) ===
void register_axiWriteSnd_variants() {
    instanceFactory::registerBlock("axiWriteSnd_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<axiWriteSnd>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _axiWriteSnd_registered = (register_axiWriteSnd_variants(), 0);
} // namespace
// === End block factory registration ===

axiWriteSnd::axiWriteSnd(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("axiWriteSnd", name(), bbMode)
        ,axiWriteSndBase(name(), variant)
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
