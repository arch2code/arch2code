//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axi4StreamEnds --mode=module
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
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_axi4StreamEnds.block;
import bfmBench_axi4StreamEnds.base;
import bfmBench_axi4StreamSnd.base;
import bfmBench_axi4StreamRcv.base;
import bfmBench_axi4Stream;
import bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBench_axi4Stream_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(axi4StreamEnds), public blockBase, public axi4StreamEndsBase
{
private:

public:
    //instances contained in block
    std::shared_ptr<axi4StreamSndBase> uEndSnd;
    std::shared_ptr<axi4StreamRcvBase> uEndRcv;

    axi4StreamEnds(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~axi4StreamEnds() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(axi4StreamEnds);

// === Block factory registration (axi4StreamEnds) ===
void register_axi4StreamEnds_variants() {
    instanceFactory::registerBlock("axi4StreamEnds_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<axi4StreamEnds>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _axi4StreamEnds_registered = (register_axi4StreamEnds_variants(), 0);
} // namespace
// === End block factory registration ===

axi4StreamEnds::axi4StreamEnds(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("axi4StreamEnds", name(), bbMode)
        ,axi4StreamEndsBase(name(), variant)
        ,uEndSnd(std::dynamic_pointer_cast<axi4StreamSndBase>(instanceFactory::createInstance(name(), "uEndSnd", "axi4StreamSnd", "", "bfmBench")))
        ,uEndRcv(std::dynamic_pointer_cast<axi4StreamRcvBase>(instanceFactory::createInstance(name(), "uEndRcv", "axi4StreamRcv", "", "bfmBench")))
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
// hierarchical connections: instance port->parent port (dst->dst, src-src without channels)
    uEndSnd->outA(outA);
    uEndSnd->outB(outB);
    uEndSnd->outN(outN);
    uEndRcv->inA(inA);
    uEndRcv->inB(inB);
    uEndRcv->inN(inN);
    uEndSnd->done(sndDone);
    uEndRcv->done(rcvDone);
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
};
