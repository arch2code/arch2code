//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiReadBench --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "axi_read_channel.h"
#include "push_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_axiReadBench.block;
import bfmBench_axiReadBench.base;
import bfmBenchCommon_bfmBenchTypes;
import bfmBench_axiTypes;
import bfmBench_axiReadSnd.base;
import bfmBench_axiReadRelay.base;
import bfmBench_axiReadRcv.base;
import bfmBench_axiReadEnds.base;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
using namespace bfmBench_axiTypes_ns;
export SC_MODULE(axiReadBench), public blockBase, public axiReadBenchBase
{
private:

public:
    // channels
    // Lane A, ID and USER unbound
    axi_read_channel< axiAddrASt, axiDataASt > sndRelayA;
    // Lane B, 2-bit ID, ARUSER and RUSER bound
    axi_read_channel< axiAddrBSt, axiDataBSt, axiUser5St, axiUser3St, axiIdB2T, 2 > sndRelayB;
    // Lane A, ID and USER unbound
    axi_read_channel< axiAddrASt, axiDataASt > relayRcvA;
    // Lane B, 2-bit ID, ARUSER and RUSER bound
    axi_read_channel< axiAddrBSt, axiDataBSt, axiUser5St, axiUser3St, axiIdB2T, 2 > relayRcvB;
    // Lane A, ID and USER unbound
    axi_read_channel< axiAddrASt, axiDataASt > endsRelayA;
    // Lane B, 2-bit ID, ARUSER and RUSER bound
    axi_read_channel< axiAddrBSt, axiDataBSt, axiUser5St, axiUser3St, axiIdB2T, 2 > endsRelayB;
    // Lane A, ID and USER unbound
    axi_read_channel< axiAddrASt, axiDataASt > relayEndsA;
    // Lane B, 2-bit ID, ARUSER and RUSER bound
    axi_read_channel< axiAddrBSt, axiDataBSt, axiUser5St, axiUser3St, axiIdB2T, 2 > relayEndsB;

    //instances contained in block
    std::shared_ptr<axiReadSndBase> uSnd;
    std::shared_ptr<axiReadRelayBase> uRelay;
    std::shared_ptr<axiReadRcvBase> uRcv;
    std::shared_ptr<axiReadEndsBase> uEnds;
    std::shared_ptr<axiReadRelayBase> uRelay2;

    axiReadBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~axiReadBench() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(axiReadBench);

// === Block factory registration (axiReadBench) ===
void register_axiReadBench_variants() {
    instanceFactory::registerBlock("axiReadBench_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<axiReadBench>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _axiReadBench_registered = (register_axiReadBench_variants(), 0);
} // namespace
// === End block factory registration ===

axiReadBench::axiReadBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("axiReadBench", name(), bbMode)
        ,axiReadBenchBase(name(), variant)
        ,sndRelayA("axiReadRelay_sndRelayA", "axiReadSnd")
        ,sndRelayB("axiReadRelay_sndRelayB", "axiReadSnd")
        ,relayRcvA("axiReadRcv_relayRcvA", "axiReadRelay")
        ,relayRcvB("axiReadRcv_relayRcvB", "axiReadRelay")
        ,endsRelayA("axiReadRelay_endsRelayA", "axiReadEnds")
        ,endsRelayB("axiReadRelay_endsRelayB", "axiReadEnds")
        ,relayEndsA("axiReadEnds_relayEndsA", "axiReadRelay")
        ,relayEndsB("axiReadEnds_relayEndsB", "axiReadRelay")
        ,uSnd(std::dynamic_pointer_cast<axiReadSndBase>(instanceFactory::createInstance(name(), "uSnd", "axiReadSnd", "", "bfmBench")))
        ,uRelay(std::dynamic_pointer_cast<axiReadRelayBase>(instanceFactory::createInstance(name(), "uRelay", "axiReadRelay", "", "bfmBench")))
        ,uRcv(std::dynamic_pointer_cast<axiReadRcvBase>(instanceFactory::createInstance(name(), "uRcv", "axiReadRcv", "", "bfmBench")))
        ,uEnds(std::dynamic_pointer_cast<axiReadEndsBase>(instanceFactory::createInstance(name(), "uEnds", "axiReadEnds", "", "bfmBench")))
        ,uRelay2(std::dynamic_pointer_cast<axiReadRelayBase>(instanceFactory::createInstance(name(), "uRelay2", "axiReadRelay", "", "bfmBench")))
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
