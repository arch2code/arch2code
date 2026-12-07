//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=apbBench --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "apb_channel.h"
#include "push_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_apbBench.block;
import bfmBench_apbBench.base;
import bfmBenchCommon_bfmBenchTypes;
import bfmBench_apb;
import bfmBench_apbSnd.base;
import bfmBench_apbRelay.base;
import bfmBench_apbRcv.base;
import bfmBench_apbEnds.base;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
using namespace bfmBench_apb_ns;
export SC_MODULE(apbBench), public blockBase, public apbBenchBase
{
private:

public:
    // channels
    // Lane A, 8-bit address and 32-bit data
    apb_channel< apbAddr8St, apbData32St > sndRelayA;
    // Lane B, 12-bit address and 37-bit data
    apb_channel< apbAddr12St, apbData37St > sndRelayB;
    // Lane A, 8-bit address and 32-bit data
    apb_channel< apbAddr8St, apbData32St > relayRcvA;
    // Lane B, 12-bit address and 37-bit data
    apb_channel< apbAddr12St, apbData37St > relayRcvB;
    // Lane A, 8-bit address and 32-bit data
    apb_channel< apbAddr8St, apbData32St > endsRelayA;
    // Lane B, 12-bit address and 37-bit data
    apb_channel< apbAddr12St, apbData37St > endsRelayB;
    // Lane A, 8-bit address and 32-bit data
    apb_channel< apbAddr8St, apbData32St > relayEndsA;
    // Lane B, 12-bit address and 37-bit data
    apb_channel< apbAddr12St, apbData37St > relayEndsB;

    //instances contained in block
    std::shared_ptr<apbSndBase> uSnd;
    std::shared_ptr<apbRelayBase> uRelay;
    std::shared_ptr<apbRcvBase> uRcv;
    std::shared_ptr<apbEndsBase> uEnds;
    std::shared_ptr<apbRelayBase> uRelay2;

    apbBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~apbBench() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(apbBench);

// === Block factory registration (apbBench) ===
void register_apbBench_variants() {
    instanceFactory::registerBlock("apbBench_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<apbBench>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _apbBench_registered = (register_apbBench_variants(), 0);
} // namespace
// === End block factory registration ===

apbBench::apbBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("apbBench", name(), bbMode)
        ,apbBenchBase(name(), variant)
        ,sndRelayA("apbRelay_sndRelayA", "apbSnd")
        ,sndRelayB("apbRelay_sndRelayB", "apbSnd")
        ,relayRcvA("apbRcv_relayRcvA", "apbRelay")
        ,relayRcvB("apbRcv_relayRcvB", "apbRelay")
        ,endsRelayA("apbRelay_endsRelayA", "apbEnds")
        ,endsRelayB("apbRelay_endsRelayB", "apbEnds")
        ,relayEndsA("apbEnds_relayEndsA", "apbRelay")
        ,relayEndsB("apbEnds_relayEndsB", "apbRelay")
        ,uSnd(std::dynamic_pointer_cast<apbSndBase>(instanceFactory::createInstance(name(), "uSnd", "apbSnd", "", "bfmBench")))
        ,uRelay(std::dynamic_pointer_cast<apbRelayBase>(instanceFactory::createInstance(name(), "uRelay", "apbRelay", "", "bfmBench")))
        ,uRcv(std::dynamic_pointer_cast<apbRcvBase>(instanceFactory::createInstance(name(), "uRcv", "apbRcv", "", "bfmBench")))
        ,uEnds(std::dynamic_pointer_cast<apbEndsBase>(instanceFactory::createInstance(name(), "uEnds", "apbEnds", "", "bfmBench")))
        ,uRelay2(std::dynamic_pointer_cast<apbRelayBase>(instanceFactory::createInstance(name(), "uRelay2", "apbRelay", "", "bfmBench")))
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
// hierarchical connections: instance port->parent port (dst->dst, src-src without channels)
    uSnd->done(sndDone);
    uRcv->done(rcvDone);
    uEnds->sndDone(endsSndDone);
    uEnds->rcvDone(endsRcvDone);
    // instance to instance connections via channel
    uSnd->outA(sndRelayA);
    uRelay->inA(sndRelayA);
    uSnd->outB(sndRelayB);
    uRelay->inB(sndRelayB);
    uRelay->outA(relayRcvA);
    uRcv->inA(relayRcvA);
    uRelay->outB(relayRcvB);
    uRcv->inB(relayRcvB);
    uEnds->outA(endsRelayA);
    uRelay2->inA(endsRelayA);
    uEnds->outB(endsRelayB);
    uRelay2->inB(endsRelayB);
    uRelay2->outA(relayEndsA);
    uEnds->inA(relayEndsA);
    uRelay2->outB(relayEndsB);
    uEnds->inB(relayEndsB);
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
};
