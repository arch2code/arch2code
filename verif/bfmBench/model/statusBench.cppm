//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=statusBench --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "push_ack_channel.h"
#include "status_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_statusBench.block;
import bfmBench_statusBench.base;
import bfmBenchCommon_bfmBenchTypes;
import bfmBench_statusSnd.base;
import bfmBench_statusRcv.base;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(statusBench), public blockBase, public statusBenchBase
{
private:

public:
    // channels
    // Lane A, 37-bit value
    status_channel< pay37St > sndRcvA;
    // Lane B, 1-bit value
    status_channel< pay1St > sndRcvB;
    // Lane C, 130-bit struct value
    status_channel< pay130St > sndRcvC;

    //instances contained in block
    std::shared_ptr<statusSndBase> uSnd;
    std::shared_ptr<statusRcvBase> uRcv;

    statusBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~statusBench() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(statusBench);

// === Block factory registration (statusBench) ===
void register_statusBench_variants() {
    instanceFactory::registerBlock("statusBench_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<statusBench>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _statusBench_registered = (register_statusBench_variants(), 0);
} // namespace
// === End block factory registration ===

statusBench::statusBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("statusBench", name(), bbMode)
        ,statusBenchBase(name(), variant)
        ,sndRcvA("statusRcv_sndRcvA", "statusSnd")
        ,sndRcvB("statusRcv_sndRcvB", "statusSnd")
        ,sndRcvC("statusRcv_sndRcvC", "statusSnd")
        ,uSnd(std::dynamic_pointer_cast<statusSndBase>(instanceFactory::createInstance(name(), "uSnd", "statusSnd", "", "bfmBench")))
        ,uRcv(std::dynamic_pointer_cast<statusRcvBase>(instanceFactory::createInstance(name(), "uRcv", "statusRcv", "", "bfmBench")))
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
    uSnd->outC(sndRcvC);
    uRcv->inC(sndRcvC);
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
};
