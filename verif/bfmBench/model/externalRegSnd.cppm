//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=externalRegSnd --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "external_reg_channel.h"
#include "push_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
#include "bfmBenchSys.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_externalRegSnd.block;
import bfmBench_externalRegSnd.base;
import bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
import bfmBench_externalReg;
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
#include "bfmBenchShared.h"
#include "externalRegLanes.h"
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(externalRegSnd), public blockBase, public externalRegSndBase
{
private:

public:

    externalRegSnd(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~externalRegSnd() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    // One thread per lane, as a register handler has per register.
    void laneA(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        m_done.finish(1, bfmBench::erSendLane<pay37St>(log_, m_cfg, outA, bfmBench_externalReg_ns::ER_LANE_A, true, label("A"), m_waiting[0]));
    }
    void laneB(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        m_done.finish(1, bfmBench::erSendLane<pay130St>(log_, m_cfg, outB, bfmBench_externalReg_ns::ER_LANE_B, false, label("B"), m_waiting[1]));
    }
    // A lane still waiting for its marker says so, so a run that ends on the
    // time limit names what it waited for.
    void end_of_simulation(void) override
    {
        for (const std::string &w : m_waiting) {
            if (!w.empty()) {
                log_.logPrint(w, LOG_ALWAYS);
            }
        }
    }
    std::string m_waiting[2];
    void report(void) { m_done.send(done, m_cfg.selected, bfmBench_externalReg_ns::ER_LANES); }
    std::string label(const char *lane) const { return std::format("{}.out{}", name(), lane); }
    const bfmBench::config m_cfg = bfmBench::configOf("external_reg");
    bfmBench::doneReport m_done;

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(externalRegSnd);

// === Block factory registration (externalRegSnd) ===
void register_externalRegSnd_variants() {
    instanceFactory::registerBlock("externalRegSnd_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<externalRegSnd>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _externalRegSnd_registered = (register_externalRegSnd_variants(), 0);
} // namespace
// === End block factory registration ===

externalRegSnd::externalRegSnd(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("externalRegSnd", name(), bbMode)
        ,externalRegSndBase(name(), variant)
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
