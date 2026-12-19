//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=popAckEnds --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "pop_ack_channel.h"
#include "push_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_popAckEnds.block;
import bfmBench_popAckEnds.base;
import bfmBench_popAckSnd.base;
import bfmBench_popAckRcv.base;
import bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(popAckEnds), public blockBase, public popAckEndsBase
{
private:

public:
    //instances contained in block
    std::shared_ptr<popAckSndBase> uEndSnd;
    std::shared_ptr<popAckRcvBase> uEndRcv;

    popAckEnds(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~popAckEnds() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(popAckEnds);

// === Block factory registration (popAckEnds) ===
void register_popAckEnds_variants() {
    instanceFactory::registerBlock("popAckEnds_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<popAckEnds>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _popAckEnds_registered = (register_popAckEnds_variants(), 0);
} // namespace
// === End block factory registration ===

popAckEnds::popAckEnds(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("popAckEnds", name(), bbMode)
        ,popAckEndsBase(name(), variant)
        ,uEndSnd(std::dynamic_pointer_cast<popAckSndBase>(instanceFactory::createInstance(name(), "uEndSnd", "popAckSnd", "", "bfmBench")))
        ,uEndRcv(std::dynamic_pointer_cast<popAckRcvBase>(instanceFactory::createInstance(name(), "uEndRcv", "popAckRcv", "", "bfmBench")))
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
// hierarchical connections: instance port->parent port (dst->dst, src-src without channels)
    uEndSnd->outA(outA);
    uEndSnd->outB(outB);
    uEndSnd->outC(outC);
    uEndRcv->inA(inA);
    uEndRcv->inB(inB);
    uEndRcv->inC(inC);
    uEndSnd->done(sndDone);
    uEndRcv->done(rcvDone);
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
};
