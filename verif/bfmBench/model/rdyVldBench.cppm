//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldBench --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "push_ack_channel.h"
#include "rdy_vld_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_rdyVldBench.block;
import bfmBench_rdyVldBench.base;
import bfmBench_bfmBenchTypes;
import bfmBench_rdyVldSnd.base;
import bfmBench_rdyVldRelay.base;
import bfmBench_rdyVldRcv.base;
import bfmBench_rdyVldEnds.base;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBench_bfmBenchTypes_ns;
export SC_MODULE(rdyVldBench), public blockBase, public rdyVldBenchBase
{
private:

public:
    // channels
    // Lane A, 1-bit payload
    rdy_vld_channel< pay1St > sndRelayA;
    // Lane B, 37-bit payload
    rdy_vld_channel< pay37St > sndRelayB;
    // Lane C, 130-bit struct payload
    rdy_vld_channel< pay130St > sndRelayC;
    // Lane N, 37-bit payload, valid only: the sender ignores rdy and every receiver holds it high
    rdy_vld_channel< pay37St > sndRelayN;
    // Lane A, 1-bit payload
    rdy_vld_channel< pay1St > relayRcvA;
    // Lane B, 37-bit payload
    rdy_vld_channel< pay37St > relayRcvB;
    // Lane C, 130-bit struct payload
    rdy_vld_channel< pay130St > relayRcvC;
    // Lane N, 37-bit payload, valid only: the sender ignores rdy and every receiver holds it high
    rdy_vld_channel< pay37St > relayRcvN;
    // Lane A, 1-bit payload
    rdy_vld_channel< pay1St > endsRelayA;
    // Lane B, 37-bit payload
    rdy_vld_channel< pay37St > endsRelayB;
    // Lane C, 130-bit struct payload
    rdy_vld_channel< pay130St > endsRelayC;
    // Lane N, 37-bit payload, valid only: the sender ignores rdy and every receiver holds it high
    rdy_vld_channel< pay37St > endsRelayN;
    // Lane A, 1-bit payload
    rdy_vld_channel< pay1St > relayEndsA;
    // Lane B, 37-bit payload
    rdy_vld_channel< pay37St > relayEndsB;
    // Lane C, 130-bit struct payload
    rdy_vld_channel< pay130St > relayEndsC;
    // Lane N, 37-bit payload, valid only: the sender ignores rdy and every receiver holds it high
    rdy_vld_channel< pay37St > relayEndsN;

    //instances contained in block
    std::shared_ptr<rdyVldSndBase> uSnd;
    std::shared_ptr<rdyVldRelayBase> uRelay;
    std::shared_ptr<rdyVldRcvBase> uRcv;
    std::shared_ptr<rdyVldEndsBase> uEnds;
    std::shared_ptr<rdyVldRelayBase> uRelay2;

    rdyVldBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~rdyVldBench() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(rdyVldBench);

// === Block factory registration (rdyVldBench) ===
void register_rdyVldBench_variants() {
    instanceFactory::registerBlock("rdyVldBench_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<rdyVldBench>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _rdyVldBench_registered = (register_rdyVldBench_variants(), 0);
} // namespace
// === End block factory registration ===

rdyVldBench::rdyVldBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("rdyVldBench", name(), bbMode)
        ,rdyVldBenchBase(name(), variant)
        ,sndRelayA("rdyVldRelay_sndRelayA", "rdyVldSnd", BACKPRESSURE_ALLOWED)
        ,sndRelayB("rdyVldRelay_sndRelayB", "rdyVldSnd", BACKPRESSURE_ALLOWED)
        ,sndRelayC("rdyVldRelay_sndRelayC", "rdyVldSnd", BACKPRESSURE_ALLOWED)
        ,sndRelayN("rdyVldRelay_sndRelayN", "rdyVldSnd", BACKPRESSURE_NONE)
        ,relayRcvA("rdyVldRcv_relayRcvA", "rdyVldRelay", BACKPRESSURE_ALLOWED)
        ,relayRcvB("rdyVldRcv_relayRcvB", "rdyVldRelay", BACKPRESSURE_ALLOWED)
        ,relayRcvC("rdyVldRcv_relayRcvC", "rdyVldRelay", BACKPRESSURE_ALLOWED)
        ,relayRcvN("rdyVldRcv_relayRcvN", "rdyVldRelay", BACKPRESSURE_NONE)
        ,endsRelayA("rdyVldRelay_endsRelayA", "rdyVldEnds", BACKPRESSURE_ALLOWED)
        ,endsRelayB("rdyVldRelay_endsRelayB", "rdyVldEnds", BACKPRESSURE_ALLOWED)
        ,endsRelayC("rdyVldRelay_endsRelayC", "rdyVldEnds", BACKPRESSURE_ALLOWED)
        ,endsRelayN("rdyVldRelay_endsRelayN", "rdyVldEnds", BACKPRESSURE_NONE)
        ,relayEndsA("rdyVldEnds_relayEndsA", "rdyVldRelay", BACKPRESSURE_ALLOWED)
        ,relayEndsB("rdyVldEnds_relayEndsB", "rdyVldRelay", BACKPRESSURE_ALLOWED)
        ,relayEndsC("rdyVldEnds_relayEndsC", "rdyVldRelay", BACKPRESSURE_ALLOWED)
        ,relayEndsN("rdyVldEnds_relayEndsN", "rdyVldRelay", BACKPRESSURE_NONE)
        ,uSnd(std::dynamic_pointer_cast<rdyVldSndBase>(instanceFactory::createInstance(name(), "uSnd", "rdyVldSnd", "", "bfmBench")))
        ,uRelay(std::dynamic_pointer_cast<rdyVldRelayBase>(instanceFactory::createInstance(name(), "uRelay", "rdyVldRelay", "", "bfmBench")))
        ,uRcv(std::dynamic_pointer_cast<rdyVldRcvBase>(instanceFactory::createInstance(name(), "uRcv", "rdyVldRcv", "", "bfmBench")))
        ,uEnds(std::dynamic_pointer_cast<rdyVldEndsBase>(instanceFactory::createInstance(name(), "uEnds", "rdyVldEnds", "", "bfmBench")))
        ,uRelay2(std::dynamic_pointer_cast<rdyVldRelayBase>(instanceFactory::createInstance(name(), "uRelay2", "rdyVldRelay", "", "bfmBench")))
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
    uSnd->outN(sndRelayN);
    uRelay->inN(sndRelayN);
    uRelay->outA(relayRcvA);
    uRcv->inA(relayRcvA);
    uRelay->outB(relayRcvB);
    uRcv->inB(relayRcvB);
    uRelay->outC(relayRcvC);
    uRcv->inC(relayRcvC);
    uRelay->outN(relayRcvN);
    uRcv->inN(relayRcvN);
    uEnds->outA(endsRelayA);
    uRelay2->inA(endsRelayA);
    uEnds->outB(endsRelayB);
    uRelay2->inB(endsRelayB);
    uEnds->outC(endsRelayC);
    uRelay2->inC(endsRelayC);
    uEnds->outN(endsRelayN);
    uRelay2->inN(endsRelayN);
    uRelay2->outA(relayEndsA);
    uEnds->inA(relayEndsA);
    uRelay2->outB(relayEndsB);
    uEnds->inB(relayEndsB);
    uRelay2->outC(relayEndsC);
    uEnds->inC(relayEndsC);
    uRelay2->outN(relayEndsN);
    uEnds->inN(relayEndsN);
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
};
