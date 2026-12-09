//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=ahbBench --mode=module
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
export module bfmBench_ahbBench.block;
import bfmBench_ahbBench.base;
import bfmBench_ahb;
import bfmBench_ahbSnd.base;
import bfmBench_ahbRelay.base;
import bfmBench_ahbRcv.base;
import bfmBench_ahbEnds.base;
import bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBench_ahb_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(ahbBench), public blockBase, public ahbBenchBase
{
private:

public:
    // channels
    // Lane A, 12-bit address and 32-bit data
    ahb_channel< ahbLaneAAddrSt, ahbLaneADataSt > sndRelayA;
    // Lane B, 16-bit address and 64-bit data
    ahb_channel< ahbLaneBAddrSt, ahbLaneBDataSt > sndRelayB;
    // Lane A, 12-bit address and 32-bit data
    ahb_channel< ahbLaneAAddrSt, ahbLaneADataSt > relayRcvA;
    // Lane B, 16-bit address and 64-bit data
    ahb_channel< ahbLaneBAddrSt, ahbLaneBDataSt > relayRcvB;
    // Lane A, 12-bit address and 32-bit data
    ahb_channel< ahbLaneAAddrSt, ahbLaneADataSt > endsRelayA;
    // Lane B, 16-bit address and 64-bit data
    ahb_channel< ahbLaneBAddrSt, ahbLaneBDataSt > endsRelayB;
    // Lane A, 12-bit address and 32-bit data
    ahb_channel< ahbLaneAAddrSt, ahbLaneADataSt > relayEndsA;
    // Lane B, 16-bit address and 64-bit data
    ahb_channel< ahbLaneBAddrSt, ahbLaneBDataSt > relayEndsB;

    //instances contained in block
    std::shared_ptr<ahbSndBase> uSnd;
    std::shared_ptr<ahbRelayBase> uRelay;
    std::shared_ptr<ahbRcvBase> uRcv;
    std::shared_ptr<ahbEndsBase> uEnds;
    std::shared_ptr<ahbRelayBase> uRelay2;

    ahbBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~ahbBench() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(ahbBench);

// === Block factory registration (ahbBench) ===
void register_ahbBench_variants() {
    instanceFactory::registerBlock("ahbBench_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<ahbBench>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _ahbBench_registered = (register_ahbBench_variants(), 0);
} // namespace
// === End block factory registration ===

ahbBench::ahbBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("ahbBench", name(), bbMode)
        ,ahbBenchBase(name(), variant)
        ,sndRelayA("ahbRelay_sndRelayA", "ahbSnd")
        ,sndRelayB("ahbRelay_sndRelayB", "ahbSnd")
        ,relayRcvA("ahbRcv_relayRcvA", "ahbRelay")
        ,relayRcvB("ahbRcv_relayRcvB", "ahbRelay")
        ,endsRelayA("ahbRelay_endsRelayA", "ahbEnds")
        ,endsRelayB("ahbRelay_endsRelayB", "ahbEnds")
        ,relayEndsA("ahbEnds_relayEndsA", "ahbRelay")
        ,relayEndsB("ahbEnds_relayEndsB", "ahbRelay")
        ,uSnd(std::dynamic_pointer_cast<ahbSndBase>(instanceFactory::createInstance(name(), "uSnd", "ahbSnd", "", "bfmBench")))
        ,uRelay(std::dynamic_pointer_cast<ahbRelayBase>(instanceFactory::createInstance(name(), "uRelay", "ahbRelay", "", "bfmBench")))
        ,uRcv(std::dynamic_pointer_cast<ahbRcvBase>(instanceFactory::createInstance(name(), "uRcv", "ahbRcv", "", "bfmBench")))
        ,uEnds(std::dynamic_pointer_cast<ahbEndsBase>(instanceFactory::createInstance(name(), "uEnds", "ahbEnds", "", "bfmBench")))
        ,uRelay2(std::dynamic_pointer_cast<ahbRelayBase>(instanceFactory::createInstance(name(), "uRelay2", "ahbRelay", "", "bfmBench")))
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
