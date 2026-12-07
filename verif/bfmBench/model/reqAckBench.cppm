//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=reqAckBench --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "push_ack_channel.h"
#include "req_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_reqAckBench.block;
import bfmBench_reqAckBench.base;
import bfmBenchCommon_bfmBenchTypes;
import bfmBench_reqAckSnd.base;
import bfmBench_reqAckRelay.base;
import bfmBench_reqAckRcv.base;
import bfmBench_reqAckEnds.base;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(reqAckBench), public blockBase, public reqAckBenchBase
{
private:

public:
    // channels
    // Lane A, 1-bit request and response
    req_ack_channel< pay1St, pay1St > sndRelayA;
    // Lane B, 37-bit request and response
    req_ack_channel< pay37St, pay37St > sndRelayB;
    // Lane C, 130-bit struct request and response
    req_ack_channel< pay130St, pay130St > sndRelayC;
    // Lane A, 1-bit request and response
    req_ack_channel< pay1St, pay1St > relayRcvA;
    // Lane B, 37-bit request and response
    req_ack_channel< pay37St, pay37St > relayRcvB;
    // Lane C, 130-bit struct request and response
    req_ack_channel< pay130St, pay130St > relayRcvC;
    // Lane A, 1-bit request and response
    req_ack_channel< pay1St, pay1St > endsRelayA;
    // Lane B, 37-bit request and response
    req_ack_channel< pay37St, pay37St > endsRelayB;
    // Lane C, 130-bit struct request and response
    req_ack_channel< pay130St, pay130St > endsRelayC;
    // Lane A, 1-bit request and response
    req_ack_channel< pay1St, pay1St > relayEndsA;
    // Lane B, 37-bit request and response
    req_ack_channel< pay37St, pay37St > relayEndsB;
    // Lane C, 130-bit struct request and response
    req_ack_channel< pay130St, pay130St > relayEndsC;

    //instances contained in block
    std::shared_ptr<reqAckSndBase> uSnd;
    std::shared_ptr<reqAckRelayBase> uRelay;
    std::shared_ptr<reqAckRcvBase> uRcv;
    std::shared_ptr<reqAckEndsBase> uEnds;
    std::shared_ptr<reqAckRelayBase> uRelay2;

    reqAckBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~reqAckBench() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(reqAckBench);

// === Block factory registration (reqAckBench) ===
void register_reqAckBench_variants() {
    instanceFactory::registerBlock("reqAckBench_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<reqAckBench>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _reqAckBench_registered = (register_reqAckBench_variants(), 0);
} // namespace
// === End block factory registration ===

reqAckBench::reqAckBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("reqAckBench", name(), bbMode)
        ,reqAckBenchBase(name(), variant)
        ,sndRelayA("reqAckRelay_sndRelayA", "reqAckSnd")
        ,sndRelayB("reqAckRelay_sndRelayB", "reqAckSnd")
        ,sndRelayC("reqAckRelay_sndRelayC", "reqAckSnd")
        ,relayRcvA("reqAckRcv_relayRcvA", "reqAckRelay")
        ,relayRcvB("reqAckRcv_relayRcvB", "reqAckRelay")
        ,relayRcvC("reqAckRcv_relayRcvC", "reqAckRelay")
        ,endsRelayA("reqAckRelay_endsRelayA", "reqAckEnds")
        ,endsRelayB("reqAckRelay_endsRelayB", "reqAckEnds")
        ,endsRelayC("reqAckRelay_endsRelayC", "reqAckEnds")
        ,relayEndsA("reqAckEnds_relayEndsA", "reqAckRelay")
        ,relayEndsB("reqAckEnds_relayEndsB", "reqAckRelay")
        ,relayEndsC("reqAckEnds_relayEndsC", "reqAckRelay")
        ,uSnd(std::dynamic_pointer_cast<reqAckSndBase>(instanceFactory::createInstance(name(), "uSnd", "reqAckSnd", "", "bfmBench")))
        ,uRelay(std::dynamic_pointer_cast<reqAckRelayBase>(instanceFactory::createInstance(name(), "uRelay", "reqAckRelay", "", "bfmBench")))
        ,uRcv(std::dynamic_pointer_cast<reqAckRcvBase>(instanceFactory::createInstance(name(), "uRcv", "reqAckRcv", "", "bfmBench")))
        ,uEnds(std::dynamic_pointer_cast<reqAckEndsBase>(instanceFactory::createInstance(name(), "uEnds", "reqAckEnds", "", "bfmBench")))
        ,uRelay2(std::dynamic_pointer_cast<reqAckRelayBase>(instanceFactory::createInstance(name(), "uRelay2", "reqAckRelay", "", "bfmBench")))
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
