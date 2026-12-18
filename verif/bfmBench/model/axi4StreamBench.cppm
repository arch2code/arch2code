//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axi4StreamBench --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "axi4_stream_channel.h"
#include "push_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_axi4StreamBench.block;
import bfmBench_axi4StreamBench.base;
import bfmBenchCommon_bfmBenchTypes;
import bfmBench_axi4Stream;
import bfmBench_axi4StreamSnd.base;
import bfmBench_axi4StreamRelay.base;
import bfmBench_axi4StreamRcv.base;
import bfmBench_axi4StreamEnds.base;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
using namespace bfmBench_axi4Stream_ns;
export SC_MODULE(axi4StreamBench), public blockBase, public axi4StreamBenchBase
{
private:

public:
    // channels
    // Lane A, 40-bit TDATA, TUSER unbound
    axi4_stream_channel< asData40St, asIdSt, asDestSt > sndRelayA;
    // Lane B, 64-bit TDATA, TUSER bound
    axi4_stream_channel< pay64St, asIdSt, asDestSt, asUserSt > sndRelayB;
    // Lane N, 64-bit TDATA, valid only: the sender ignores TREADY and every receiver holds it high
    axi4_stream_channel< pay64St, asIdSt, asDestSt > sndRelayN;
    // Lane A, 40-bit TDATA, TUSER unbound
    axi4_stream_channel< asData40St, asIdSt, asDestSt > relayRcvA;
    // Lane B, 64-bit TDATA, TUSER bound
    axi4_stream_channel< pay64St, asIdSt, asDestSt, asUserSt > relayRcvB;
    // Lane N, 64-bit TDATA, valid only: the sender ignores TREADY and every receiver holds it high
    axi4_stream_channel< pay64St, asIdSt, asDestSt > relayRcvN;
    // Lane A, 40-bit TDATA, TUSER unbound
    axi4_stream_channel< asData40St, asIdSt, asDestSt > endsRelayA;
    // Lane B, 64-bit TDATA, TUSER bound
    axi4_stream_channel< pay64St, asIdSt, asDestSt, asUserSt > endsRelayB;
    // Lane N, 64-bit TDATA, valid only: the sender ignores TREADY and every receiver holds it high
    axi4_stream_channel< pay64St, asIdSt, asDestSt > endsRelayN;
    // Lane A, 40-bit TDATA, TUSER unbound
    axi4_stream_channel< asData40St, asIdSt, asDestSt > relayEndsA;
    // Lane B, 64-bit TDATA, TUSER bound
    axi4_stream_channel< pay64St, asIdSt, asDestSt, asUserSt > relayEndsB;
    // Lane N, 64-bit TDATA, valid only: the sender ignores TREADY and every receiver holds it high
    axi4_stream_channel< pay64St, asIdSt, asDestSt > relayEndsN;

    //instances contained in block
    std::shared_ptr<axi4StreamSndBase> uSnd;
    std::shared_ptr<axi4StreamRelayBase> uRelay;
    std::shared_ptr<axi4StreamRcvBase> uRcv;
    std::shared_ptr<axi4StreamEndsBase> uEnds;
    std::shared_ptr<axi4StreamRelayBase> uRelay2;

    axi4StreamBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~axi4StreamBench() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(axi4StreamBench);

// === Block factory registration (axi4StreamBench) ===
void register_axi4StreamBench_variants() {
    instanceFactory::registerBlock("axi4StreamBench_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<axi4StreamBench>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _axi4StreamBench_registered = (register_axi4StreamBench_variants(), 0);
} // namespace
// === End block factory registration ===

axi4StreamBench::axi4StreamBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("axi4StreamBench", name(), bbMode)
        ,axi4StreamBenchBase(name(), variant)
        ,sndRelayA("axi4StreamRelay_sndRelayA", "axi4StreamSnd", BACKPRESSURE_ALLOWED)
        ,sndRelayB("axi4StreamRelay_sndRelayB", "axi4StreamSnd", BACKPRESSURE_ALLOWED)
        ,sndRelayN("axi4StreamRelay_sndRelayN", "axi4StreamSnd", BACKPRESSURE_NONE)
        ,relayRcvA("axi4StreamRcv_relayRcvA", "axi4StreamRelay", BACKPRESSURE_ALLOWED)
        ,relayRcvB("axi4StreamRcv_relayRcvB", "axi4StreamRelay", BACKPRESSURE_ALLOWED)
        ,relayRcvN("axi4StreamRcv_relayRcvN", "axi4StreamRelay", BACKPRESSURE_NONE)
        ,endsRelayA("axi4StreamRelay_endsRelayA", "axi4StreamEnds", BACKPRESSURE_ALLOWED)
        ,endsRelayB("axi4StreamRelay_endsRelayB", "axi4StreamEnds", BACKPRESSURE_ALLOWED)
        ,endsRelayN("axi4StreamRelay_endsRelayN", "axi4StreamEnds", BACKPRESSURE_NONE)
        ,relayEndsA("axi4StreamEnds_relayEndsA", "axi4StreamRelay", BACKPRESSURE_ALLOWED)
        ,relayEndsB("axi4StreamEnds_relayEndsB", "axi4StreamRelay", BACKPRESSURE_ALLOWED)
        ,relayEndsN("axi4StreamEnds_relayEndsN", "axi4StreamRelay", BACKPRESSURE_NONE)
        ,uSnd(std::dynamic_pointer_cast<axi4StreamSndBase>(instanceFactory::createInstance(name(), "uSnd", "axi4StreamSnd", "", "bfmBench")))
        ,uRelay(std::dynamic_pointer_cast<axi4StreamRelayBase>(instanceFactory::createInstance(name(), "uRelay", "axi4StreamRelay", "", "bfmBench")))
        ,uRcv(std::dynamic_pointer_cast<axi4StreamRcvBase>(instanceFactory::createInstance(name(), "uRcv", "axi4StreamRcv", "", "bfmBench")))
        ,uEnds(std::dynamic_pointer_cast<axi4StreamEndsBase>(instanceFactory::createInstance(name(), "uEnds", "axi4StreamEnds", "", "bfmBench")))
        ,uRelay2(std::dynamic_pointer_cast<axi4StreamRelayBase>(instanceFactory::createInstance(name(), "uRelay2", "axi4StreamRelay", "", "bfmBench")))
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
    uSnd->outN(sndRelayN);
    uRelay->inN(sndRelayN);
    uRelay->outA(relayRcvA);
    uRcv->inA(relayRcvA);
    uRelay->outB(relayRcvB);
    uRcv->inB(relayRcvB);
    uRelay->outN(relayRcvN);
    uRcv->inN(relayRcvN);
    uEnds->outA(endsRelayA);
    uRelay2->inA(endsRelayA);
    uEnds->outB(endsRelayB);
    uRelay2->inB(endsRelayB);
    uEnds->outN(endsRelayN);
    uRelay2->inN(endsRelayN);
    uRelay2->outA(relayEndsA);
    uEnds->inA(relayEndsA);
    uRelay2->outB(relayEndsB);
    uEnds->inB(relayEndsB);
    uRelay2->outN(relayEndsN);
    uEnds->inN(relayEndsN);
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
};
