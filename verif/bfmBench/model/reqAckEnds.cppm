//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=reqAckEnds --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "push_ack_channel.h"
#include "req_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_reqAckEnds.block;
import bfmBench_reqAckEnds.base;
import bfmBench_reqAckSnd.base;
import bfmBench_reqAckRcv.base;
import bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(reqAckEnds), public blockBase, public reqAckEndsBase
{
private:

public:
    //instances contained in block
    std::shared_ptr<reqAckSndBase> uEndSnd;
    std::shared_ptr<reqAckRcvBase> uEndRcv;

    reqAckEnds(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~reqAckEnds() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(reqAckEnds);

// === Block factory registration (reqAckEnds) ===
void register_reqAckEnds_variants() {
    instanceFactory::registerBlock("reqAckEnds_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<reqAckEnds>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _reqAckEnds_registered = (register_reqAckEnds_variants(), 0);
} // namespace
// === End block factory registration ===

reqAckEnds::reqAckEnds(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("reqAckEnds", name(), bbMode)
        ,reqAckEndsBase(name(), variant)
        ,uEndSnd(std::dynamic_pointer_cast<reqAckSndBase>(instanceFactory::createInstance(name(), "uEndSnd", "reqAckSnd", "", "bfmBench")))
        ,uEndRcv(std::dynamic_pointer_cast<reqAckRcvBase>(instanceFactory::createInstance(name(), "uEndRcv", "reqAckRcv", "", "bfmBench")))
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
