//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=ahbEnds --mode=module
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
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_ahbEnds.block;
import bfmBench_ahbEnds.base;
import bfmBench_ahbSnd.base;
import bfmBench_ahbRcv.base;
import bfmBench_ahb;
import bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBench_ahb_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(ahbEnds), public blockBase, public ahbEndsBase
{
private:

public:
    //instances contained in block
    std::shared_ptr<ahbSndBase> uEndSnd;
    std::shared_ptr<ahbRcvBase> uEndRcv;

    ahbEnds(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~ahbEnds() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(ahbEnds);

// === Block factory registration (ahbEnds) ===
void register_ahbEnds_variants() {
    instanceFactory::registerBlock("ahbEnds_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<ahbEnds>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _ahbEnds_registered = (register_ahbEnds_variants(), 0);
} // namespace
// === End block factory registration ===

ahbEnds::ahbEnds(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("ahbEnds", name(), bbMode)
        ,ahbEndsBase(name(), variant)
        ,uEndSnd(std::dynamic_pointer_cast<ahbSndBase>(instanceFactory::createInstance(name(), "uEndSnd", "ahbSnd", "", "bfmBench")))
        ,uEndRcv(std::dynamic_pointer_cast<ahbRcvBase>(instanceFactory::createInstance(name(), "uEndRcv", "ahbRcv", "", "bfmBench")))
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
// hierarchical connections: instance port->parent port (dst->dst, src-src without channels)
    uEndSnd->outA(outA);
    uEndSnd->outB(outB);
    uEndRcv->inA(inA);
    uEndRcv->inB(inB);
    uEndSnd->done(sndDone);
    uEndRcv->done(rcvDone);
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
};
