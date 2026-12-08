//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=ahbSnd --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "ahb_channel.h"
#include "push_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
#include "bfmBenchSys.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_ahbSnd.block;
import bfmBench_ahbSnd.base;
import bfmBench_ahb;
import bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
#include "bfmBenchShared.h"
#include "ahbLanes.h"
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBench_ahb_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(ahbSnd), public blockBase, public ahbSndBase
{
private:

public:

    ahbSnd(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~ahbSnd() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    // Two threads per lane, one sending and one taking responses.
    void sendA(void)
    {
        if (m_cfg.selected) {
            m_a.sendLoop();
        }
    }
    void respA(void)
    {
        if (m_cfg.selected) {
            m_done.finish(1, m_a.respLoop());
        }
    }
    void sendB(void)
    {
        if (m_cfg.selected) {
            m_b.sendLoop();
        }
    }
    void respB(void)
    {
        if (m_cfg.selected) {
            m_done.finish(1, m_b.respLoop());
        }
    }
    void report(void) { m_done.send(done, m_cfg.selected, AH_LANES); }
    std::string label(const char *lane) const { return std::format("{}.out{}", name(), lane); }
    const bfmBench::config m_cfg = bfmBench::configOf("ahb");
    bfmBench::doneReport m_done;
    bfmBench::ahbSender<ahbLaneAAddrSt, ahbLaneADataSt, decltype(outA)> m_a{log_, m_cfg, outA, AH_LANE_A, false, label("A")};
    bfmBench::ahbSender<ahbLaneBAddrSt, ahbLaneBDataSt, decltype(outB)> m_b{log_, m_cfg, outB, AH_LANE_B, true, label("B")};

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(ahbSnd);

// === Block factory registration (ahbSnd) ===
void register_ahbSnd_variants() {
    instanceFactory::registerBlock("ahbSnd_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<ahbSnd>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _ahbSnd_registered = (register_ahbSnd_variants(), 0);
} // namespace
// === End block factory registration ===

ahbSnd::ahbSnd(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("ahbSnd", name(), bbMode)
        ,ahbSndBase(name(), variant)
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
    // Every thread exists in every run and returns at once when the run does not
    // select it. Xcelium elaborates the snapshot without the run's plusargs and
    // stops a run whose SystemC processes differ from the snapshot's.
    SC_THREAD(sendA);
    SC_THREAD(respA);
    SC_THREAD(sendB);
    SC_THREAD(respB);
    SC_THREAD(report);
};
