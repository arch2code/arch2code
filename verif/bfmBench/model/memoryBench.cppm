//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=memoryBench --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "memory_channel.h"
#include "push_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_memoryBench.block;
import bfmBench_memoryBench.base;
import bfmBenchCommon_bfmBenchTypes;
import bfmBench_memory;
import bfmBench_memorySnd.base;
import bfmBench_memoryRcv.base;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
using namespace bfmBench_memory_ns;
export SC_MODULE(memoryBench), public blockBase, public memoryBenchBase
{
private:

public:
    // channels
    // Lane A, 37-bit words
    memory_channel< meAddrSt, pay37St > sndRcvA;
    // Lane B, 130-bit struct words
    memory_channel< meAddrSt, pay130St > sndRcvB;

    //instances contained in block
    std::shared_ptr<memorySndBase> uSnd;
    std::shared_ptr<memoryRcvBase> uRcv;

    memoryBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~memoryBench() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(memoryBench);

// === Block factory registration (memoryBench) ===
void register_memoryBench_variants() {
    instanceFactory::registerBlock("memoryBench_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<memoryBench>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _memoryBench_registered = (register_memoryBench_variants(), 0);
} // namespace
// === End block factory registration ===

memoryBench::memoryBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("memoryBench", name(), bbMode)
        ,memoryBenchBase(name(), variant)
        ,sndRcvA("memoryRcv_sndRcvA", "memorySnd")
        ,sndRcvB("memoryRcv_sndRcvB", "memorySnd")
        ,uSnd(std::dynamic_pointer_cast<memorySndBase>(instanceFactory::createInstance(name(), "uSnd", "memorySnd", "", "bfmBench")))
        ,uRcv(std::dynamic_pointer_cast<memoryRcvBase>(instanceFactory::createInstance(name(), "uRcv", "memoryRcv", "", "bfmBench")))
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
