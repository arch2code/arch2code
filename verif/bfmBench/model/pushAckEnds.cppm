//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=pushAckEnds --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "push_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_pushAckEnds.block;
import bfmBench_pushAckEnds.base;
import bfmBench_pushAckSnd.base;
import bfmBench_pushAckRcv.base;
import bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(pushAckEnds), public blockBase, public pushAckEndsBase
{
private:

public:
    //instances contained in block
    std::shared_ptr<pushAckSndBase> uEndSnd;
    std::shared_ptr<pushAckRcvBase> uEndRcv;

    pushAckEnds(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~pushAckEnds() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(pushAckEnds);

// === Block factory registration (pushAckEnds) ===
void register_pushAckEnds_variants() {
    instanceFactory::registerBlock("pushAckEnds_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<pushAckEnds>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _pushAckEnds_registered = (register_pushAckEnds_variants(), 0);
} // namespace
// === End block factory registration ===

pushAckEnds::pushAckEnds(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("pushAckEnds", name(), bbMode)
        ,pushAckEndsBase(name(), variant)
        ,uEndSnd(std::dynamic_pointer_cast<pushAckSndBase>(instanceFactory::createInstance(name(), "uEndSnd", "pushAckSnd", "", "bfmBench")))
        ,uEndRcv(std::dynamic_pointer_cast<pushAckRcvBase>(instanceFactory::createInstance(name(), "uEndRcv", "pushAckRcv", "", "bfmBench")))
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
