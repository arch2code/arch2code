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
#include "bfmBenchLanes.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_rdyVldRcv.block;
import bfmBench_rdyVldRcv.base;
import bfmBench_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBench_bfmBenchTypes_ns;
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
    void laneA(void) { finish(bfmBenchGen::rcvLane(log_, inA, bfmBenchGen::LANE_A, label("A"))); }
    void laneB(void) { finish(bfmBenchGen::rcvLane(log_, inB, bfmBenchGen::LANE_B, label("B"))); }
    void laneC(void) { finish(bfmBenchGen::rcvLane(log_, inC, bfmBenchGen::LANE_C, label("C"))); }
    void laneN(void) { finish(bfmBenchGen::rcvLane(log_, inN, bfmBenchGen::LANE_N, label("N"))); }
    void report(void);
    void finish(bool pass)
    {
        m_pass = m_pass && pass;
        m_lanes++;
        m_laneDone.notify();
    }
    std::string label(const char *lane) const { return std::format("{}.in{}", name(), lane); }
    bool m_pass = true;
    unsigned m_lanes = 0;
    sc_event m_laneDone;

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
    SC_THREAD(laneA);
    SC_THREAD(laneB);
    SC_THREAD(laneC);
    SC_THREAD(laneN);
    SC_THREAD(report);
}

// Reports done once every lane has received and checked its n payloads.
void rdyVldRcv::report(void)
{
    while (m_lanes < bfmBenchGen::LANES) {
        wait(m_laneDone);
    }
    doneSt d;
    d.pass = m_pass;
    d.xfers = bfmBenchGen::LANES * bfmBenchGen::transfers();
    done->push(d);
}
