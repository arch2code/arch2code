//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=pushAckBench --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "push_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_pushAckBench.block;
import bfmBench_pushAckBench.base;
import bfmBenchCommon_bfmBenchTypes;
import bfmBench_pushAckSnd.base;
import bfmBench_pushAckRelay.base;
import bfmBench_pushAckRcv.base;
import bfmBench_pushAckEnds.base;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(pushAckBench), public blockBase, public pushAckBenchBase
{
private:

public:
    // channels
    // Lane A, 1-bit payload
    push_ack_channel< pay1St > sndRelayA;
    // Lane B, 37-bit payload
    push_ack_channel< pay37St > sndRelayB;
    // Lane C, 130-bit struct payload
    push_ack_channel< pay130St > sndRelayC;
    // Lane A, 1-bit payload
    push_ack_channel< pay1St > relayRcvA;
    // Lane B, 37-bit payload
    push_ack_channel< pay37St > relayRcvB;
    // Lane C, 130-bit struct payload
    push_ack_channel< pay130St > relayRcvC;
    // Lane A, 1-bit payload
    push_ack_channel< pay1St > endsRelayA;
    // Lane B, 37-bit payload
    push_ack_channel< pay37St > endsRelayB;
    // Lane C, 130-bit struct payload
    push_ack_channel< pay130St > endsRelayC;
    // Lane A, 1-bit payload
    push_ack_channel< pay1St > relayEndsA;
    // Lane B, 37-bit payload
    push_ack_channel< pay37St > relayEndsB;
    // Lane C, 130-bit struct payload
    push_ack_channel< pay130St > relayEndsC;

    //instances contained in block
    std::shared_ptr<pushAckSndBase> uSnd;
    std::shared_ptr<pushAckRelayBase> uRelay;
    std::shared_ptr<pushAckRcvBase> uRcv;
    std::shared_ptr<pushAckEndsBase> uEnds;
    std::shared_ptr<pushAckRelayBase> uRelay2;

    pushAckBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~pushAckBench() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(pushAckBench);

// === Block factory registration (pushAckBench) ===
void register_pushAckBench_variants() {
    instanceFactory::registerBlock("pushAckBench_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<pushAckBench>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _pushAckBench_registered = (register_pushAckBench_variants(), 0);
} // namespace
// === End block factory registration ===

pushAckBench::pushAckBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("pushAckBench", name(), bbMode)
        ,pushAckBenchBase(name(), variant)
        ,sndRelayA("pushAckRelay_sndRelayA", "pushAckSnd")
        ,sndRelayB("pushAckRelay_sndRelayB", "pushAckSnd")
        ,sndRelayC("pushAckRelay_sndRelayC", "pushAckSnd")
        ,relayRcvA("pushAckRcv_relayRcvA", "pushAckRelay")
        ,relayRcvB("pushAckRcv_relayRcvB", "pushAckRelay")
        ,relayRcvC("pushAckRcv_relayRcvC", "pushAckRelay")
        ,endsRelayA("pushAckRelay_endsRelayA", "pushAckEnds")
        ,endsRelayB("pushAckRelay_endsRelayB", "pushAckEnds")
        ,endsRelayC("pushAckRelay_endsRelayC", "pushAckEnds")
        ,relayEndsA("pushAckEnds_relayEndsA", "pushAckRelay")
        ,relayEndsB("pushAckEnds_relayEndsB", "pushAckRelay")
        ,relayEndsC("pushAckEnds_relayEndsC", "pushAckRelay")
        ,uSnd(std::dynamic_pointer_cast<pushAckSndBase>(instanceFactory::createInstance(name(), "uSnd", "pushAckSnd", "", "bfmBench")))
        ,uRelay(std::dynamic_pointer_cast<pushAckRelayBase>(instanceFactory::createInstance(name(), "uRelay", "pushAckRelay", "", "bfmBench")))
        ,uRcv(std::dynamic_pointer_cast<pushAckRcvBase>(instanceFactory::createInstance(name(), "uRcv", "pushAckRcv", "", "bfmBench")))
        ,uEnds(std::dynamic_pointer_cast<pushAckEndsBase>(instanceFactory::createInstance(name(), "uEnds", "pushAckEnds", "", "bfmBench")))
        ,uRelay2(std::dynamic_pointer_cast<pushAckRelayBase>(instanceFactory::createInstance(name(), "uRelay2", "pushAckRelay", "", "bfmBench")))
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
