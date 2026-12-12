//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=bfmBench --mode=module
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
export module bfmBench.block;
import bfmBench.base;
import bfmBench_rdyVldBench.base;
import bfmBench_rdyVldClk2Bench.base;
import bfmBench_axi4StreamBench.base;
import bfmBench_pushAckBench.base;
import bfmBench_notifyAckBench.base;
import bfmBench_reqAckBench.base;
import bfmBench_popAckBench.base;
import bfmBench_memoryBench.base;
import bfmBench_externalRegBench.base;
import bfmBench_statusBench.base;
import bfmBench_rawBench.base;
import bfmBench_apbBench.base;
import bfmBench_axiReadBench.base;
import bfmBench_axiWriteBench.base;
import bfmBench_ahbBench.base;
import bfmBench_mcBench.base;
import bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(bfmBench), public blockBase, public bfmBenchBase
{
private:

public:
    //instances contained in block
    std::shared_ptr<rdyVldBenchBase> uRdyVld;
    std::shared_ptr<rdyVldClk2BenchBase> uRdyVldClk2;
    std::shared_ptr<axi4StreamBenchBase> uAxi4Stream;
    std::shared_ptr<pushAckBenchBase> uPushAck;
    std::shared_ptr<notifyAckBenchBase> uNotifyAck;
    std::shared_ptr<reqAckBenchBase> uReqAck;
    std::shared_ptr<popAckBenchBase> uPopAck;
    std::shared_ptr<memoryBenchBase> uMemory;
    std::shared_ptr<externalRegBenchBase> uExternalReg;
    std::shared_ptr<statusBenchBase> uStatus;
    std::shared_ptr<rawBenchBase> uRaw;
    std::shared_ptr<apbBenchBase> uApb;
    std::shared_ptr<axiReadBenchBase> uAxiRead;
    std::shared_ptr<axiWriteBenchBase> uAxiWrite;
    std::shared_ptr<ahbBenchBase> uAhb;
    std::shared_ptr<mcBenchBase> uMulticycle;

    bfmBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~bfmBench() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(bfmBench);

// === Block factory registration (bfmBench) ===
void register_bfmBench_variants() {
    instanceFactory::registerBlock("bfmBench_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<bfmBench>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _bfmBench_registered = (register_bfmBench_variants(), 0);
} // namespace
// === End block factory registration ===

bfmBench::bfmBench(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("bfmBench", name(), bbMode)
        ,bfmBenchBase(name(), variant)
        ,uRdyVld(std::dynamic_pointer_cast<rdyVldBenchBase>(instanceFactory::createInstance(name(), "uRdyVld", "rdyVldBench", "", "bfmBench")))
        ,uRdyVldClk2(std::dynamic_pointer_cast<rdyVldClk2BenchBase>(instanceFactory::createInstance(name(), "uRdyVldClk2", "rdyVldClk2Bench", "", "bfmBench")))
        ,uAxi4Stream(std::dynamic_pointer_cast<axi4StreamBenchBase>(instanceFactory::createInstance(name(), "uAxi4Stream", "axi4StreamBench", "", "bfmBench")))
        ,uPushAck(std::dynamic_pointer_cast<pushAckBenchBase>(instanceFactory::createInstance(name(), "uPushAck", "pushAckBench", "", "bfmBench")))
        ,uNotifyAck(std::dynamic_pointer_cast<notifyAckBenchBase>(instanceFactory::createInstance(name(), "uNotifyAck", "notifyAckBench", "", "bfmBench")))
        ,uReqAck(std::dynamic_pointer_cast<reqAckBenchBase>(instanceFactory::createInstance(name(), "uReqAck", "reqAckBench", "", "bfmBench")))
        ,uPopAck(std::dynamic_pointer_cast<popAckBenchBase>(instanceFactory::createInstance(name(), "uPopAck", "popAckBench", "", "bfmBench")))
        ,uMemory(std::dynamic_pointer_cast<memoryBenchBase>(instanceFactory::createInstance(name(), "uMemory", "memoryBench", "", "bfmBench")))
        ,uExternalReg(std::dynamic_pointer_cast<externalRegBenchBase>(instanceFactory::createInstance(name(), "uExternalReg", "externalRegBench", "", "bfmBench")))
        ,uStatus(std::dynamic_pointer_cast<statusBenchBase>(instanceFactory::createInstance(name(), "uStatus", "statusBench", "", "bfmBench")))
        ,uRaw(std::dynamic_pointer_cast<rawBenchBase>(instanceFactory::createInstance(name(), "uRaw", "rawBench", "", "bfmBench")))
        ,uApb(std::dynamic_pointer_cast<apbBenchBase>(instanceFactory::createInstance(name(), "uApb", "apbBench", "", "bfmBench")))
        ,uAxiRead(std::dynamic_pointer_cast<axiReadBenchBase>(instanceFactory::createInstance(name(), "uAxiRead", "axiReadBench", "", "bfmBench")))
        ,uAxiWrite(std::dynamic_pointer_cast<axiWriteBenchBase>(instanceFactory::createInstance(name(), "uAxiWrite", "axiWriteBench", "", "bfmBench")))
        ,uAhb(std::dynamic_pointer_cast<ahbBenchBase>(instanceFactory::createInstance(name(), "uAhb", "ahbBench", "", "bfmBench")))
        ,uMulticycle(std::dynamic_pointer_cast<mcBenchBase>(instanceFactory::createInstance(name(), "uMulticycle", "mcBench", "", "bfmBench")))
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
// hierarchical connections: instance port->parent port (dst->dst, src-src without channels)
    uRdyVld->sndDone(rdyVldSndDone);
    uRdyVld->rcvDone(rdyVldRcvDone);
    uRdyVld->endsSndDone(rdyVldEndsSndDone);
    uRdyVld->endsRcvDone(rdyVldEndsRcvDone);
    uRdyVldClk2->sndDone(rdyVldClk2SndDone);
    uRdyVldClk2->rcvDone(rdyVldClk2RcvDone);
    uAxi4Stream->sndDone(axi4StreamSndDone);
    uAxi4Stream->rcvDone(axi4StreamRcvDone);
    uAxi4Stream->endsSndDone(axi4StreamEndsSndDone);
    uAxi4Stream->endsRcvDone(axi4StreamEndsRcvDone);
    uPushAck->sndDone(pushAckSndDone);
    uPushAck->rcvDone(pushAckRcvDone);
    uPushAck->endsSndDone(pushAckEndsSndDone);
    uPushAck->endsRcvDone(pushAckEndsRcvDone);
    uNotifyAck->sndDone(notifyAckSndDone);
    uNotifyAck->rcvDone(notifyAckRcvDone);
    uNotifyAck->endsSndDone(notifyAckEndsSndDone);
    uNotifyAck->endsRcvDone(notifyAckEndsRcvDone);
    uReqAck->sndDone(reqAckSndDone);
    uReqAck->rcvDone(reqAckRcvDone);
    uReqAck->endsSndDone(reqAckEndsSndDone);
    uReqAck->endsRcvDone(reqAckEndsRcvDone);
    uPopAck->sndDone(popAckSndDone);
    uPopAck->rcvDone(popAckRcvDone);
    uPopAck->endsSndDone(popAckEndsSndDone);
    uPopAck->endsRcvDone(popAckEndsRcvDone);
    uMemory->sndDone(memorySndDone);
    uMemory->rcvDone(memoryRcvDone);
    uExternalReg->sndDone(externalRegSndDone);
    uExternalReg->rcvDone(externalRegRcvDone);
    uStatus->sndDone(statusSndDone);
    uStatus->rcvDone(statusRcvDone);
    uRaw->sndDone(rawSndDone);
    uRaw->rcvDone(rawRcvDone);
    uApb->sndDone(apbSndDone);
    uApb->rcvDone(apbRcvDone);
    uApb->endsSndDone(apbEndsSndDone);
    uApb->endsRcvDone(apbEndsRcvDone);
    uAxiRead->sndDone(axiReadSndDone);
    uAxiRead->rcvDone(axiReadRcvDone);
    uAxiRead->endsSndDone(axiReadEndsSndDone);
    uAxiRead->endsRcvDone(axiReadEndsRcvDone);
    uAxiWrite->sndDone(axiWriteSndDone);
    uAxiWrite->rcvDone(axiWriteRcvDone);
    uAxiWrite->endsSndDone(axiWriteEndsSndDone);
    uAxiWrite->endsRcvDone(axiWriteEndsRcvDone);
    uAhb->sndDone(ahbSndDone);
    uAhb->rcvDone(ahbRcvDone);
    uAhb->endsSndDone(ahbEndsSndDone);
    uAhb->endsRcvDone(ahbEndsRcvDone);
    uMulticycle->sndDone(mcSndDone);
    uMulticycle->rcvDone(mcRcvDone);
    uMulticycle->endsSndDone(mcEndsSndDone);
    uMulticycle->endsRcvDone(mcEndsRcvDone);
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
};
