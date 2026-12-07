//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=popAckBench --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "pop_ack_channel.h"
#include "push_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_popAckBench.block;
import bfmBench_popAckBench.base;
import bfmBenchCommon_bfmBenchTypes;
import bfmBench_popAckSnd.base;
import bfmBench_popAckRelay.base;
import bfmBench_popAckRcv.base;
import bfmBench_popAckEnds.base;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(popAckBench), public blockBase, public popAckBenchBase
{
private:

public:
    // channels
    // Lane A, 1-bit response
    pop_ack_channel< pay1St > sndRelayA;
    // Lane B, 37-bit response
    pop_ack_channel< pay37St > sndRelayB;
    // Lane C, 130-bit struct response
    pop_ack_channel< pay130St > sndRelayC;
    // Lane A, 1-bit response
    pop_ack_channel< pay1St > relayRcvA;
    // Lane B, 37-bit response
    pop_ack_channel< pay37St > relayRcvB;
    // Lane C, 130-bit struct response
    pop_ack_channel< pay130St > relayRcvC;
    // Lane A, 1-bit response
    pop_ack_channel< pay1St > endsRelayA;
    // Lane B, 37-bit response
    pop_ack_channel< pay37St > endsRelayB;
    // Lane C, 130-bit struct response
    pop_ack_channel< pay130St > endsRelayC;
    // Lane A, 1-bit response
    pop_ack_channel< pay1St > relayEndsA;
    // Lane B, 37-bit response
    pop_ack_channel< pay37St > relayEndsB;
    // Lane C, 130-bit struct response
    pop_ack_channel< pay130St > relayEndsC;

    //instances contained in block
    std::shared_ptr<popAckSndBase> uSnd;
    std::shared_ptr<popAckRelayBase> uRelay;
    std::shared_ptr<popAckRcvBase> uRcv;
    std::shared_ptr<popAckEndsBase> uEnds;
    std::shared_ptr<popAckRelayBase> uRelay2;

    popAckBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~popAckBench() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(popAckBench);

// === Block factory registration (popAckBench) ===
void register_popAckBench_variants() {
    instanceFactory::registerBlock("popAckBench_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<popAckBench>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _popAckBench_registered = (register_popAckBench_variants(), 0);
} // namespace
// === End block factory registration ===

popAckBench::popAckBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("popAckBench", name(), bbMode)
        ,popAckBenchBase(name(), variant)
        ,sndRelayA("popAckRelay_sndRelayA", "popAckSnd")
        ,sndRelayB("popAckRelay_sndRelayB", "popAckSnd")
        ,sndRelayC("popAckRelay_sndRelayC", "popAckSnd")
        ,relayRcvA("popAckRcv_relayRcvA", "popAckRelay")
        ,relayRcvB("popAckRcv_relayRcvB", "popAckRelay")
        ,relayRcvC("popAckRcv_relayRcvC", "popAckRelay")
        ,endsRelayA("popAckRelay_endsRelayA", "popAckEnds")
        ,endsRelayB("popAckRelay_endsRelayB", "popAckEnds")
        ,endsRelayC("popAckRelay_endsRelayC", "popAckEnds")
        ,relayEndsA("popAckEnds_relayEndsA", "popAckRelay")
        ,relayEndsB("popAckEnds_relayEndsB", "popAckRelay")
        ,relayEndsC("popAckEnds_relayEndsC", "popAckRelay")
        ,uSnd(std::dynamic_pointer_cast<popAckSndBase>(instanceFactory::createInstance(name(), "uSnd", "popAckSnd", "", "bfmBench")))
        ,uRelay(std::dynamic_pointer_cast<popAckRelayBase>(instanceFactory::createInstance(name(), "uRelay", "popAckRelay", "", "bfmBench")))
        ,uRcv(std::dynamic_pointer_cast<popAckRcvBase>(instanceFactory::createInstance(name(), "uRcv", "popAckRcv", "", "bfmBench")))
        ,uEnds(std::dynamic_pointer_cast<popAckEndsBase>(instanceFactory::createInstance(name(), "uEnds", "popAckEnds", "", "bfmBench")))
        ,uRelay2(std::dynamic_pointer_cast<popAckRelayBase>(instanceFactory::createInstance(name(), "uRelay2", "popAckRelay", "", "bfmBench")))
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
    uSnd->outC(sndRelayC);
    uRelay->inC(sndRelayC);
    uRelay->outA(relayRcvA);
    uRcv->inA(relayRcvA);
    uRelay->outB(relayRcvB);
    uRcv->inB(relayRcvB);
    uRelay->outC(relayRcvC);
    uRcv->inC(relayRcvC);
    uEnds->outA(endsRelayA);
    uRelay2->inA(endsRelayA);
    uEnds->outB(endsRelayB);
    uRelay2->inB(endsRelayB);
    uEnds->outC(endsRelayC);
    uRelay2->inC(endsRelayC);
    uRelay2->outA(relayEndsA);
    uEnds->inA(relayEndsA);
    uRelay2->outB(relayEndsB);
    uEnds->inB(relayEndsB);
    uRelay2->outC(relayEndsC);
    uEnds->inC(relayEndsC);
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
};
