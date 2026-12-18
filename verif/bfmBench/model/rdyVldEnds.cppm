//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldEnds --mode=module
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
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_rdyVldEnds.block;
import bfmBench_rdyVldEnds.base;
import bfmBench_rdyVldSnd.base;
import bfmBench_rdyVldRcv.base;
import bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(rdyVldEnds), public blockBase, public rdyVldEndsBase
{
private:

public:
    //instances contained in block
    std::shared_ptr<rdyVldSndBase> uEndSnd;
    std::shared_ptr<rdyVldRcvBase> uEndRcv;

    rdyVldEnds(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~rdyVldEnds() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(rdyVldEnds);

// === Block factory registration (rdyVldEnds) ===
void register_rdyVldEnds_variants() {
    instanceFactory::registerBlock("rdyVldEnds_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<rdyVldEnds>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _rdyVldEnds_registered = (register_rdyVldEnds_variants(), 0);
} // namespace
// === End block factory registration ===

rdyVldEnds::rdyVldEnds(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("rdyVldEnds", name(), bbMode)
        ,rdyVldEndsBase(name(), variant)
        ,uEndSnd(std::dynamic_pointer_cast<rdyVldSndBase>(instanceFactory::createInstance(name(), "uEndSnd", "rdyVldSnd", "", "bfmBench")))
        ,uEndRcv(std::dynamic_pointer_cast<rdyVldRcvBase>(instanceFactory::createInstance(name(), "uEndRcv", "rdyVldRcv", "", "bfmBench")))
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
// hierarchical connections: instance port->parent port (dst->dst, src-src without channels)
    uEndSnd->outA(outA);
    uEndSnd->outB(outB);
    uEndSnd->outC(outC);
    uEndSnd->outN(outN);
    uEndSnd->outM1(outM1);
    uEndSnd->outM2(outM2);
    uEndSnd->outM4(outM4);
    uEndRcv->inA(inA);
    uEndRcv->inB(inB);
    uEndRcv->inC(inC);
    uEndRcv->inN(inN);
    uEndRcv->inM1(inM1);
    uEndRcv->inM2(inM2);
    uEndRcv->inM4(inM4);
    uEndSnd->done(sndDone);
    uEndRcv->done(rcvDone);
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
};
