//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axi4StreamRcv --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "axi4_stream_channel.h"
#include "push_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
#include "bfmBenchSys.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_axi4StreamRcv.block;
import bfmBench_axi4StreamRcv.base;
import bfmBench_axi4Stream;
import bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
import bfmBench_axi4Stream;
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
#include "bfmBenchShared.h"
#include "axi4StreamLanes.h"
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBench_axi4Stream_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(axi4StreamRcv), public blockBase, public axi4StreamRcvBase
{
private:

public:

    axi4StreamRcv(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~axi4StreamRcv() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    // One thread per lane, so each lane moves a beat per clock against RTL.
    void laneA(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::asRcvLane(log_, m_cfg, inA, bfmBench::AS_LANE_A, label("A"), finisher());
    }
    void laneB(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::asRcvLane(log_, m_cfg, inB, bfmBench::AS_LANE_B, label("B"), finisher());
    }
    void laneN(void)
    {
        if (!m_cfg.selected) {
            return;
        }
        bfmBench::asRcvLane(log_, m_cfg, inN, bfmBench::AS_LANE_N, label("N"), finisher());
    }
    std::function<void(bool)> finisher(void) { return [this](bool pass) { m_done.finish(1, pass); }; }
    void report(void) { m_done.send(done, m_cfg.selected, bfmBench::AS_LANES); }
    std::string label(const char *lane) const { return std::format("{}.in{}", name(), lane); }
    const bfmBench::config m_cfg = bfmBench::configOf("axi4_stream");
    bfmBench::doneReport m_done;

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(axi4StreamRcv);

// === Block factory registration (axi4StreamRcv) ===
void register_axi4StreamRcv_variants() {
    instanceFactory::registerBlock("axi4StreamRcv_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<axi4StreamRcv>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _axi4StreamRcv_registered = (register_axi4StreamRcv_variants(), 0);
} // namespace
// === End block factory registration ===

axi4StreamRcv::axi4StreamRcv(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("axi4StreamRcv", name(), bbMode)
        ,axi4StreamRcvBase(name(), variant)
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
    SC_THREAD(laneN);
    SC_THREAD(report);
};
