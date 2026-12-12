//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldClk2Bench --mode=module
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
export module bfmBench_rdyVldClk2Bench.block;
import bfmBench_rdyVldClk2Bench.base;
import bfmBenchCommon_bfmBenchTypes;
import bfmBench_rdyVldClk2Snd.base;
import bfmBench_rdyVldClk2Relay.base;
import bfmBench_rdyVldClk2Rcv.base;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(rdyVldClk2Bench), public blockBase, public rdyVldClk2BenchBase
{
private:

public:
    // channels
    // Lane A, 1-bit payload
    rdy_vld_channel< pay1St > sndRelayA;
    // Lane B, 37-bit payload
    rdy_vld_channel< pay37St > sndRelayB;
    // Lane A, 1-bit payload
    rdy_vld_channel< pay1St > relayRcvA;
    // Lane B, 37-bit payload
    rdy_vld_channel< pay37St > relayRcvB;

    //instances contained in block
    std::shared_ptr<rdyVldClk2SndBase> uSnd;
    std::shared_ptr<rdyVldClk2RelayBase> uRelay;
    std::shared_ptr<rdyVldClk2RcvBase> uRcv;

    rdyVldClk2Bench(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~rdyVldClk2Bench() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(rdyVldClk2Bench);

// === Block factory registration (rdyVldClk2Bench) ===
void register_rdyVldClk2Bench_variants() {
    instanceFactory::registerBlock("rdyVldClk2Bench_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<rdyVldClk2Bench>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _rdyVldClk2Bench_registered = (register_rdyVldClk2Bench_variants(), 0);
} // namespace
// === End block factory registration ===

rdyVldClk2Bench::rdyVldClk2Bench(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("rdyVldClk2Bench", name(), bbMode)
        ,rdyVldClk2BenchBase(name(), variant)
        ,sndRelayA("rdyVldClk2Relay_sndRelayA", "rdyVldClk2Snd", BACKPRESSURE_ALLOWED)
        ,sndRelayB("rdyVldClk2Relay_sndRelayB", "rdyVldClk2Snd", BACKPRESSURE_ALLOWED)
        ,relayRcvA("rdyVldClk2Rcv_relayRcvA", "rdyVldClk2Relay", BACKPRESSURE_ALLOWED)
        ,relayRcvB("rdyVldClk2Rcv_relayRcvB", "rdyVldClk2Relay", BACKPRESSURE_ALLOWED)
        ,uSnd(std::dynamic_pointer_cast<rdyVldClk2SndBase>(instanceFactory::createInstance(name(), "uSnd", "rdyVldClk2Snd", "", "bfmBench")))
        ,uRelay(std::dynamic_pointer_cast<rdyVldClk2RelayBase>(instanceFactory::createInstance(name(), "uRelay", "rdyVldClk2Relay", "", "bfmBench")))
        ,uRcv(std::dynamic_pointer_cast<rdyVldClk2RcvBase>(instanceFactory::createInstance(name(), "uRcv", "rdyVldClk2Rcv", "", "bfmBench")))
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
// hierarchical connections: instance port->parent port (dst->dst, src-src without channels)
    uSnd->done(sndDone);
    uRcv->done(rcvDone);
    // instance to instance connections via channel
    uSnd->outA(sndRelayA);
    uRelay->inA(sndRelayA);
    uSnd->outB(sndRelayB);
    uRelay->inB(sndRelayB);
    uRelay->outA(relayRcvA);
    uRcv->inA(relayRcvA);
    uRelay->outB(relayRcvB);
    uRcv->inB(relayRcvB);
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
};
