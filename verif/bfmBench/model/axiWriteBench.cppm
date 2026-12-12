//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiWriteBench --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "axi_write_channel.h"
#include "push_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_axiWriteBench.block;
import bfmBench_axiWriteBench.base;
import bfmBenchCommon_bfmBenchTypes;
import bfmBench_axiTypes;
import bfmBench_axiWriteSnd.base;
import bfmBench_axiWriteRelay.base;
import bfmBench_axiWriteRcv.base;
import bfmBench_axiWriteEnds.base;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
using namespace bfmBench_axiTypes_ns;
export SC_MODULE(axiWriteBench), public blockBase, public axiWriteBenchBase
{
private:

public:
    // channels
    // Lane A, ID and USER unbound
    axi_write_channel< axiAddrASt, axiDataASt, axiStrbASt > sndRelayA;
    // Lane B, 2-bit ID, AWUSER, WUSER and BUSER bound
    axi_write_channel< axiAddrBSt, axiDataBSt, axiStrbBSt, axiUser5St, axiUser3St, axiUser3St, axiIdB2T, 2 > sndRelayB;
    // Lane A, ID and USER unbound
    axi_write_channel< axiAddrASt, axiDataASt, axiStrbASt > relayRcvA;
    // Lane B, 2-bit ID, AWUSER, WUSER and BUSER bound
    axi_write_channel< axiAddrBSt, axiDataBSt, axiStrbBSt, axiUser5St, axiUser3St, axiUser3St, axiIdB2T, 2 > relayRcvB;
    // Lane A, ID and USER unbound
    axi_write_channel< axiAddrASt, axiDataASt, axiStrbASt > endsRelayA;
    // Lane B, 2-bit ID, AWUSER, WUSER and BUSER bound
    axi_write_channel< axiAddrBSt, axiDataBSt, axiStrbBSt, axiUser5St, axiUser3St, axiUser3St, axiIdB2T, 2 > endsRelayB;
    // Lane A, ID and USER unbound
    axi_write_channel< axiAddrASt, axiDataASt, axiStrbASt > relayEndsA;
    // Lane B, 2-bit ID, AWUSER, WUSER and BUSER bound
    axi_write_channel< axiAddrBSt, axiDataBSt, axiStrbBSt, axiUser5St, axiUser3St, axiUser3St, axiIdB2T, 2 > relayEndsB;

    //instances contained in block
    std::shared_ptr<axiWriteSndBase> uSnd;
    std::shared_ptr<axiWriteRelayBase> uRelay;
    std::shared_ptr<axiWriteRcvBase> uRcv;
    std::shared_ptr<axiWriteEndsBase> uEnds;
    std::shared_ptr<axiWriteRelayBase> uRelay2;

    axiWriteBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~axiWriteBench() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(axiWriteBench);

// === Block factory registration (axiWriteBench) ===
void register_axiWriteBench_variants() {
    instanceFactory::registerBlock("axiWriteBench_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<axiWriteBench>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _axiWriteBench_registered = (register_axiWriteBench_variants(), 0);
} // namespace
// === End block factory registration ===

axiWriteBench::axiWriteBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("axiWriteBench", name(), bbMode)
        ,axiWriteBenchBase(name(), variant)
        ,sndRelayA("axiWriteRelay_sndRelayA", "axiWriteSnd")
        ,sndRelayB("axiWriteRelay_sndRelayB", "axiWriteSnd")
        ,relayRcvA("axiWriteRcv_relayRcvA", "axiWriteRelay")
        ,relayRcvB("axiWriteRcv_relayRcvB", "axiWriteRelay")
        ,endsRelayA("axiWriteRelay_endsRelayA", "axiWriteEnds")
        ,endsRelayB("axiWriteRelay_endsRelayB", "axiWriteEnds")
        ,relayEndsA("axiWriteEnds_relayEndsA", "axiWriteRelay")
        ,relayEndsB("axiWriteEnds_relayEndsB", "axiWriteRelay")
        ,uSnd(std::dynamic_pointer_cast<axiWriteSndBase>(instanceFactory::createInstance(name(), "uSnd", "axiWriteSnd", "", "bfmBench")))
        ,uRelay(std::dynamic_pointer_cast<axiWriteRelayBase>(instanceFactory::createInstance(name(), "uRelay", "axiWriteRelay", "", "bfmBench")))
        ,uRcv(std::dynamic_pointer_cast<axiWriteRcvBase>(instanceFactory::createInstance(name(), "uRcv", "axiWriteRcv", "", "bfmBench")))
        ,uEnds(std::dynamic_pointer_cast<axiWriteEndsBase>(instanceFactory::createInstance(name(), "uEnds", "axiWriteEnds", "", "bfmBench")))
        ,uRelay2(std::dynamic_pointer_cast<axiWriteRelayBase>(instanceFactory::createInstance(name(), "uRelay2", "axiWriteRelay", "", "bfmBench")))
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
