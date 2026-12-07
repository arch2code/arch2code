//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=notifyAckBench --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "notify_ack_channel.h"
#include "push_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_notifyAckBench.block;
import bfmBench_notifyAckBench.base;
import bfmBench_notifyAckSnd.base;
import bfmBench_notifyAckRelay.base;
import bfmBench_notifyAckRcv.base;
import bfmBench_notifyAckEnds.base;
import bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(notifyAckBench), public blockBase, public notifyAckBenchBase
{
private:

public:
    // channels
    // One lane of events, no data
    notify_ack_channel< > sndRelayA;
    // One lane of events, no data
    notify_ack_channel< > sndRelayB;
    // One lane of events, no data
    notify_ack_channel< > sndRelayC;
    // One lane of events, no data
    notify_ack_channel< > relayRcvA;
    // One lane of events, no data
    notify_ack_channel< > relayRcvB;
    // One lane of events, no data
    notify_ack_channel< > relayRcvC;
    // One lane of events, no data
    notify_ack_channel< > endsRelayA;
    // One lane of events, no data
    notify_ack_channel< > endsRelayB;
    // One lane of events, no data
    notify_ack_channel< > endsRelayC;
    // One lane of events, no data
    notify_ack_channel< > relayEndsA;
    // One lane of events, no data
    notify_ack_channel< > relayEndsB;
    // One lane of events, no data
    notify_ack_channel< > relayEndsC;

    //instances contained in block
    std::shared_ptr<notifyAckSndBase> uSnd;
    std::shared_ptr<notifyAckRelayBase> uRelay;
    std::shared_ptr<notifyAckRcvBase> uRcv;
    std::shared_ptr<notifyAckEndsBase> uEnds;
    std::shared_ptr<notifyAckRelayBase> uRelay2;

    notifyAckBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~notifyAckBench() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(notifyAckBench);

// === Block factory registration (notifyAckBench) ===
void register_notifyAckBench_variants() {
    instanceFactory::registerBlock("notifyAckBench_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<notifyAckBench>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _notifyAckBench_registered = (register_notifyAckBench_variants(), 0);
} // namespace
// === End block factory registration ===

notifyAckBench::notifyAckBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("notifyAckBench", name(), bbMode)
        ,notifyAckBenchBase(name(), variant)
        ,sndRelayA("notifyAckRelay_sndRelayA", "notifyAckSnd")
        ,sndRelayB("notifyAckRelay_sndRelayB", "notifyAckSnd")
        ,sndRelayC("notifyAckRelay_sndRelayC", "notifyAckSnd")
        ,relayRcvA("notifyAckRcv_relayRcvA", "notifyAckRelay")
        ,relayRcvB("notifyAckRcv_relayRcvB", "notifyAckRelay")
        ,relayRcvC("notifyAckRcv_relayRcvC", "notifyAckRelay")
        ,endsRelayA("notifyAckRelay_endsRelayA", "notifyAckEnds")
        ,endsRelayB("notifyAckRelay_endsRelayB", "notifyAckEnds")
        ,endsRelayC("notifyAckRelay_endsRelayC", "notifyAckEnds")
        ,relayEndsA("notifyAckEnds_relayEndsA", "notifyAckRelay")
        ,relayEndsB("notifyAckEnds_relayEndsB", "notifyAckRelay")
        ,relayEndsC("notifyAckEnds_relayEndsC", "notifyAckRelay")
        ,uSnd(std::dynamic_pointer_cast<notifyAckSndBase>(instanceFactory::createInstance(name(), "uSnd", "notifyAckSnd", "", "bfmBench")))
        ,uRelay(std::dynamic_pointer_cast<notifyAckRelayBase>(instanceFactory::createInstance(name(), "uRelay", "notifyAckRelay", "", "bfmBench")))
        ,uRcv(std::dynamic_pointer_cast<notifyAckRcvBase>(instanceFactory::createInstance(name(), "uRcv", "notifyAckRcv", "", "bfmBench")))
        ,uEnds(std::dynamic_pointer_cast<notifyAckEndsBase>(instanceFactory::createInstance(name(), "uEnds", "notifyAckEnds", "", "bfmBench")))
        ,uRelay2(std::dynamic_pointer_cast<notifyAckRelayBase>(instanceFactory::createInstance(name(), "uRelay2", "notifyAckRelay", "", "bfmBench")))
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
