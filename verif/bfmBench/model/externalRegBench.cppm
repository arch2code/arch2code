//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=externalRegBench --mode=module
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
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_externalRegBench.block;
import bfmBench_externalRegBench.base;
import bfmBenchCommon_bfmBenchTypes;
import bfmBench_externalRegSnd.base;
import bfmBench_externalRegRcv.base;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(externalRegBench), public blockBase, public externalRegBenchBase
{
private:

public:
    // channels
    // Lane A, 37-bit register
    external_reg_channel< pay37St > sndRcvA;
    // Lane B, 130-bit struct register
    external_reg_channel< pay130St > sndRcvB;

    //instances contained in block
    std::shared_ptr<externalRegSndBase> uSnd;
    std::shared_ptr<externalRegRcvBase> uRcv;

    externalRegBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~externalRegBench() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(externalRegBench);

// === Block factory registration (externalRegBench) ===
void register_externalRegBench_variants() {
    instanceFactory::registerBlock("externalRegBench_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<externalRegBench>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _externalRegBench_registered = (register_externalRegBench_variants(), 0);
} // namespace
// === End block factory registration ===

externalRegBench::externalRegBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("externalRegBench", name(), bbMode)
        ,externalRegBenchBase(name(), variant)
        ,sndRcvA("externalRegRcv_sndRcvA", "externalRegSnd")
        ,sndRcvB("externalRegRcv_sndRcvB", "externalRegSnd")
        ,uSnd(std::dynamic_pointer_cast<externalRegSndBase>(instanceFactory::createInstance(name(), "uSnd", "externalRegSnd", "", "bfmBench")))
        ,uRcv(std::dynamic_pointer_cast<externalRegRcvBase>(instanceFactory::createInstance(name(), "uRcv", "externalRegRcv", "", "bfmBench")))
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
// hierarchical connections: instance port->parent port (dst->dst, src-src without channels)
    uSnd->done(sndDone);
    uRcv->done(rcvDone);
    // instance to instance connections via channel
    uSnd->outA(sndRcvA);
    uRcv->inA(sndRcvA);
    uSnd->outB(sndRcvB);
    uRcv->inB(sndRcvB);
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
};
