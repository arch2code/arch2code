//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=mcBench --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "axi4_stream_channel.h"
#include "axi_read_channel.h"
#include "axi_write_channel.h"
#include "push_ack_channel.h"
#include "rdy_vld_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_mcBench.block;
import bfmBench_mcBench.base;
import bfmBenchCommon_bfmBenchTypes;
import bfmBench_multicycle;
import bfmBench_axiTypes;
import bfmBench_mcSnd.base;
import bfmBench_mcRelay.base;
import bfmBench_mcRcv.base;
import bfmBench_mcEnds.base;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
using namespace bfmBench_multicycle_ns;
using namespace bfmBench_axiTypes_ns;
export SC_MODULE(mcBench), public blockBase, public mcBenchBase
{
private:

public:
    // channels
    // Lane RL, 64-bit beats in bursts whose size the sender or the receiver gives
    rdy_vld_channel< pay64St > sndRelayRL;
    // Lane RK, 64-bit beats in bursts held in the mcTag tracker's buffers
    rdy_vld_channel< pay64St > sndRelayRK;
    // Lane SF, 64-bit TDATA in packets of MC_AS_BEATS beats
    axi4_stream_channel< pay64St, mcIdSt, mcDestSt > sndRelaySF;
    // Lane SL, 64-bit TDATA in packets whose size the sender or the receiver gives
    axi4_stream_channel< pay64St, mcIdSt, mcDestSt > sndRelaySL;
    // Lane SK, 64-bit TDATA in packets held in the mcTag tracker's buffers
    axi4_stream_channel< pay64St, mcIdSt, mcDestSt > sndRelaySK;
    // Lane RL, 64-bit beats in bursts whose size the sender or the receiver gives
    rdy_vld_channel< pay64St > relayRcvRL;
    // Lane RK, 64-bit beats in bursts held in the mcTag tracker's buffers
    rdy_vld_channel< pay64St > relayRcvRK;
    // Lane SF, 64-bit TDATA in packets of MC_AS_BEATS beats
    axi4_stream_channel< pay64St, mcIdSt, mcDestSt > relayRcvSF;
    // Lane SL, 64-bit TDATA in packets whose size the sender or the receiver gives
    axi4_stream_channel< pay64St, mcIdSt, mcDestSt > relayRcvSL;
    // Lane SK, 64-bit TDATA in packets held in the mcTag tracker's buffers
    axi4_stream_channel< pay64St, mcIdSt, mcDestSt > relayRcvSK;
    // Lane RL, 64-bit beats in bursts whose size the sender or the receiver gives
    rdy_vld_channel< pay64St > endsRelayRL;
    // Lane RK, 64-bit beats in bursts held in the mcTag tracker's buffers
    rdy_vld_channel< pay64St > endsRelayRK;
    // Lane SF, 64-bit TDATA in packets of MC_AS_BEATS beats
    axi4_stream_channel< pay64St, mcIdSt, mcDestSt > endsRelaySF;
    // Lane SL, 64-bit TDATA in packets whose size the sender or the receiver gives
    axi4_stream_channel< pay64St, mcIdSt, mcDestSt > endsRelaySL;
    // Lane SK, 64-bit TDATA in packets held in the mcTag tracker's buffers
    axi4_stream_channel< pay64St, mcIdSt, mcDestSt > endsRelaySK;
    // Lane RL, 64-bit beats in bursts whose size the sender or the receiver gives
    rdy_vld_channel< pay64St > relayEndsRL;
    // Lane RK, 64-bit beats in bursts held in the mcTag tracker's buffers
    rdy_vld_channel< pay64St > relayEndsRK;
    // Lane SF, 64-bit TDATA in packets of MC_AS_BEATS beats
    axi4_stream_channel< pay64St, mcIdSt, mcDestSt > relayEndsSF;
    // Lane SL, 64-bit TDATA in packets whose size the sender or the receiver gives
    axi4_stream_channel< pay64St, mcIdSt, mcDestSt > relayEndsSL;
    // Lane SK, 64-bit TDATA in packets held in the mcTag tracker's buffers
    axi4_stream_channel< pay64St, mcIdSt, mcDestSt > relayEndsSK;
    // Lane AF, read bursts of MC_AX_BEATS beats
    axi_read_channel< axiAddrASt, axiDataASt > sndRelayAF;
    // Lane AL, read bursts of every length the axi_read bench uses
    axi_read_channel< axiAddrASt, axiDataASt > sndRelayAL;
    // Lane WF, write bursts of MC_AX_BEATS beats
    axi_write_channel< axiAddrASt, axiDataASt, axiStrbASt > sndRelayWF;
    // Lane WL, write bursts of every length the axi_write bench uses
    axi_write_channel< axiAddrASt, axiDataASt, axiStrbASt > sndRelayWL;
    // Lane AF, read bursts of MC_AX_BEATS beats
    axi_read_channel< axiAddrASt, axiDataASt > relayRcvAF;
    // Lane AL, read bursts of every length the axi_read bench uses
    axi_read_channel< axiAddrASt, axiDataASt > relayRcvAL;
    // Lane WF, write bursts of MC_AX_BEATS beats
    axi_write_channel< axiAddrASt, axiDataASt, axiStrbASt > relayRcvWF;
    // Lane WL, write bursts of every length the axi_write bench uses
    axi_write_channel< axiAddrASt, axiDataASt, axiStrbASt > relayRcvWL;
    // Lane AF, read bursts of MC_AX_BEATS beats
    axi_read_channel< axiAddrASt, axiDataASt > endsRelayAF;
    // Lane AL, read bursts of every length the axi_read bench uses
    axi_read_channel< axiAddrASt, axiDataASt > endsRelayAL;
    // Lane WF, write bursts of MC_AX_BEATS beats
    axi_write_channel< axiAddrASt, axiDataASt, axiStrbASt > endsRelayWF;
    // Lane WL, write bursts of every length the axi_write bench uses
    axi_write_channel< axiAddrASt, axiDataASt, axiStrbASt > endsRelayWL;
    // Lane AF, read bursts of MC_AX_BEATS beats
    axi_read_channel< axiAddrASt, axiDataASt > relayEndsAF;
    // Lane AL, read bursts of every length the axi_read bench uses
    axi_read_channel< axiAddrASt, axiDataASt > relayEndsAL;
    // Lane WF, write bursts of MC_AX_BEATS beats
    axi_write_channel< axiAddrASt, axiDataASt, axiStrbASt > relayEndsWF;
    // Lane WL, write bursts of every length the axi_write bench uses
    axi_write_channel< axiAddrASt, axiDataASt, axiStrbASt > relayEndsWL;

    //instances contained in block
    std::shared_ptr<mcSndBase> uSnd;
    std::shared_ptr<mcRelayBase> uRelay;
    std::shared_ptr<mcRcvBase> uRcv;
    std::shared_ptr<mcEndsBase> uEnds;
    std::shared_ptr<mcRelayBase> uRelay2;

    mcBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~mcBench() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(mcBench);

// === Block factory registration (mcBench) ===
void register_mcBench_variants() {
    instanceFactory::registerBlock("mcBench_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<mcBench>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _mcBench_registered = (register_mcBench_variants(), 0);
} // namespace
// === End block factory registration ===

mcBench::mcBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("mcBench", name(), bbMode)
        ,mcBenchBase(name(), variant)
        ,sndRelayRL("mcRelay_sndRelayRL", "mcSnd", BACKPRESSURE_ALLOWED, "api_list_size", MC_RV_BYTES, "")
        ,sndRelayRK("mcRelay_sndRelayRK", "mcSnd", BACKPRESSURE_ALLOWED, "api_list_tracker", 0, "tracker:mcTag")
        ,sndRelaySF("mcRelay_sndRelaySF", "mcSnd", BACKPRESSURE_ALLOWED, "fixed_size", MC_AS_BEATS, "")
        ,sndRelaySL("mcRelay_sndRelaySL", "mcSnd", BACKPRESSURE_ALLOWED, "api_list_size", MC_AS_BEATS, "")
        ,sndRelaySK("mcRelay_sndRelaySK", "mcSnd", BACKPRESSURE_ALLOWED, "api_list_tracker", 0, "tracker:mcTag")
        ,relayRcvRL("mcRcv_relayRcvRL", "mcRelay", BACKPRESSURE_ALLOWED, "api_list_size", MC_RV_BYTES, "")
        ,relayRcvRK("mcRcv_relayRcvRK", "mcRelay", BACKPRESSURE_ALLOWED, "api_list_tracker", 0, "tracker:mcTag")
        ,relayRcvSF("mcRcv_relayRcvSF", "mcRelay", BACKPRESSURE_ALLOWED, "fixed_size", MC_AS_BEATS, "")
        ,relayRcvSL("mcRcv_relayRcvSL", "mcRelay", BACKPRESSURE_ALLOWED, "api_list_size", MC_AS_BEATS, "")
        ,relayRcvSK("mcRcv_relayRcvSK", "mcRelay", BACKPRESSURE_ALLOWED, "api_list_tracker", 0, "tracker:mcTag")
        ,endsRelayRL("mcRelay_endsRelayRL", "mcEnds", BACKPRESSURE_ALLOWED, "api_list_size", MC_RV_BYTES, "")
        ,endsRelayRK("mcRelay_endsRelayRK", "mcEnds", BACKPRESSURE_ALLOWED, "api_list_tracker", 0, "tracker:mcTag")
        ,endsRelaySF("mcRelay_endsRelaySF", "mcEnds", BACKPRESSURE_ALLOWED, "fixed_size", MC_AS_BEATS, "")
        ,endsRelaySL("mcRelay_endsRelaySL", "mcEnds", BACKPRESSURE_ALLOWED, "api_list_size", MC_AS_BEATS, "")
        ,endsRelaySK("mcRelay_endsRelaySK", "mcEnds", BACKPRESSURE_ALLOWED, "api_list_tracker", 0, "tracker:mcTag")
        ,relayEndsRL("mcEnds_relayEndsRL", "mcRelay", BACKPRESSURE_ALLOWED, "api_list_size", MC_RV_BYTES, "")
        ,relayEndsRK("mcEnds_relayEndsRK", "mcRelay", BACKPRESSURE_ALLOWED, "api_list_tracker", 0, "tracker:mcTag")
        ,relayEndsSF("mcEnds_relayEndsSF", "mcRelay", BACKPRESSURE_ALLOWED, "fixed_size", MC_AS_BEATS, "")
        ,relayEndsSL("mcEnds_relayEndsSL", "mcRelay", BACKPRESSURE_ALLOWED, "api_list_size", MC_AS_BEATS, "")
        ,relayEndsSK("mcEnds_relayEndsSK", "mcRelay", BACKPRESSURE_ALLOWED, "api_list_tracker", 0, "tracker:mcTag")
        ,sndRelayAF("mcRelay_sndRelayAF", "mcSnd", "fixed_size", MC_AX_BEATS, "")
        ,sndRelayAL("mcRelay_sndRelayAL", "mcSnd", "api_list_size", MC_AX_MAX_BEATS, "")
        ,sndRelayWF("mcRelay_sndRelayWF", "mcSnd", "fixed_size", MC_AX_BEATS, "")
        ,sndRelayWL("mcRelay_sndRelayWL", "mcSnd", "api_list_size", MC_AX_MAX_BEATS, "")
        ,relayRcvAF("mcRcv_relayRcvAF", "mcRelay", "fixed_size", MC_AX_BEATS, "")
        ,relayRcvAL("mcRcv_relayRcvAL", "mcRelay", "api_list_size", MC_AX_MAX_BEATS, "")
        ,relayRcvWF("mcRcv_relayRcvWF", "mcRelay", "fixed_size", MC_AX_BEATS, "")
        ,relayRcvWL("mcRcv_relayRcvWL", "mcRelay", "api_list_size", MC_AX_MAX_BEATS, "")
        ,endsRelayAF("mcRelay_endsRelayAF", "mcEnds", "fixed_size", MC_AX_BEATS, "")
        ,endsRelayAL("mcRelay_endsRelayAL", "mcEnds", "api_list_size", MC_AX_MAX_BEATS, "")
        ,endsRelayWF("mcRelay_endsRelayWF", "mcEnds", "fixed_size", MC_AX_BEATS, "")
        ,endsRelayWL("mcRelay_endsRelayWL", "mcEnds", "api_list_size", MC_AX_MAX_BEATS, "")
        ,relayEndsAF("mcEnds_relayEndsAF", "mcRelay", "fixed_size", MC_AX_BEATS, "")
        ,relayEndsAL("mcEnds_relayEndsAL", "mcRelay", "api_list_size", MC_AX_MAX_BEATS, "")
        ,relayEndsWF("mcEnds_relayEndsWF", "mcRelay", "fixed_size", MC_AX_BEATS, "")
        ,relayEndsWL("mcEnds_relayEndsWL", "mcRelay", "api_list_size", MC_AX_MAX_BEATS, "")
        ,uSnd(std::dynamic_pointer_cast<mcSndBase>(instanceFactory::createInstance(name(), "uSnd", "mcSnd", "", "bfmBench")))
        ,uRelay(std::dynamic_pointer_cast<mcRelayBase>(instanceFactory::createInstance(name(), "uRelay", "mcRelay", "", "bfmBench")))
        ,uRcv(std::dynamic_pointer_cast<mcRcvBase>(instanceFactory::createInstance(name(), "uRcv", "mcRcv", "", "bfmBench")))
        ,uEnds(std::dynamic_pointer_cast<mcEndsBase>(instanceFactory::createInstance(name(), "uEnds", "mcEnds", "", "bfmBench")))
        ,uRelay2(std::dynamic_pointer_cast<mcRelayBase>(instanceFactory::createInstance(name(), "uRelay2", "mcRelay", "", "bfmBench")))
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
// hierarchical connections: instance port->parent port (dst->dst, src-src without channels)
    uSnd->done(sndDone);
    uRcv->done(rcvDone);
    uEnds->sndDone(endsSndDone);
    uEnds->rcvDone(endsRcvDone);
    // instance to instance connections via channel
    uSnd->outRL(sndRelayRL);
    uRelay->inRL(sndRelayRL);
    uSnd->outRK(sndRelayRK);
    uRelay->inRK(sndRelayRK);
    uSnd->outSF(sndRelaySF);
    uRelay->inSF(sndRelaySF);
    uSnd->outSL(sndRelaySL);
    uRelay->inSL(sndRelaySL);
    uSnd->outSK(sndRelaySK);
    uRelay->inSK(sndRelaySK);
    uRelay->outRL(relayRcvRL);
    uRcv->inRL(relayRcvRL);
    uRelay->outRK(relayRcvRK);
    uRcv->inRK(relayRcvRK);
    uRelay->outSF(relayRcvSF);
    uRcv->inSF(relayRcvSF);
    uRelay->outSL(relayRcvSL);
    uRcv->inSL(relayRcvSL);
    uRelay->outSK(relayRcvSK);
    uRcv->inSK(relayRcvSK);
    uEnds->outRL(endsRelayRL);
    uRelay2->inRL(endsRelayRL);
    uEnds->outRK(endsRelayRK);
    uRelay2->inRK(endsRelayRK);
    uEnds->outSF(endsRelaySF);
    uRelay2->inSF(endsRelaySF);
    uEnds->outSL(endsRelaySL);
    uRelay2->inSL(endsRelaySL);
    uEnds->outSK(endsRelaySK);
    uRelay2->inSK(endsRelaySK);
    uRelay2->outRL(relayEndsRL);
    uEnds->inRL(relayEndsRL);
    uRelay2->outRK(relayEndsRK);
    uEnds->inRK(relayEndsRK);
    uRelay2->outSF(relayEndsSF);
    uEnds->inSF(relayEndsSF);
    uRelay2->outSL(relayEndsSL);
    uEnds->inSL(relayEndsSL);
    uRelay2->outSK(relayEndsSK);
    uEnds->inSK(relayEndsSK);
    uSnd->outAF(sndRelayAF);
    uRelay->inAF(sndRelayAF);
    uSnd->outAL(sndRelayAL);
    uRelay->inAL(sndRelayAL);
    uSnd->outWF(sndRelayWF);
    uRelay->inWF(sndRelayWF);
    uSnd->outWL(sndRelayWL);
    uRelay->inWL(sndRelayWL);
    uRelay->outAF(relayRcvAF);
    uRcv->inAF(relayRcvAF);
    uRelay->outAL(relayRcvAL);
    uRcv->inAL(relayRcvAL);
    uRelay->outWF(relayRcvWF);
    uRcv->inWF(relayRcvWF);
    uRelay->outWL(relayRcvWL);
    uRcv->inWL(relayRcvWL);
    uEnds->outAF(endsRelayAF);
    uRelay2->inAF(endsRelayAF);
    uEnds->outAL(endsRelayAL);
    uRelay2->inAL(endsRelayAL);
    uEnds->outWF(endsRelayWF);
    uRelay2->inWF(endsRelayWF);
    uEnds->outWL(endsRelayWL);
    uRelay2->inWL(endsRelayWL);
    uRelay2->outAF(relayEndsAF);
    uEnds->inAF(relayEndsAF);
    uRelay2->outAL(relayEndsAL);
    uEnds->inAL(relayEndsAL);
    uRelay2->outWF(relayEndsWF);
    uEnds->inWF(relayEndsWF);
    uRelay2->outWL(relayEndsWL);
    uEnds->inWL(relayEndsWL);
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
};
