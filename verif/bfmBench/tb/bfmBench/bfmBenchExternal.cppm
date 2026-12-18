//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=bfmBench_tb --excludeInst=u_bfmBench --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=tbExternalModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport --fileMapKey=tbExternal
export module bfmBench.external;
import a2c.endOfTest;
import bfmBench.base;
import bfmBench_benchVoter.base;
import bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=tbExternal --section=header

using namespace bfmBenchCommon_bfmBenchTypes_ns;

export class bfmBenchExternal: public sc_module, public bfmBenchInverted {

    logBlock log_;

public:

    std::shared_ptr<benchVoterBase> uVoter;

    SC_HAS_PROCESS (bfmBenchExternal);

    bfmBenchExternal(sc_module_name modulename);

    // Thread monitoring the end of test event to stop simulation
    void eotThread(void) {
        wait((endOfTestState::GetInstance().eotEvent));
        sc_stop();
    }

    // GENERATED_CODE_END
    // external implementation members
    // No tests here: plusargs pick the case, and uVoter ends the run once
    // every endpoint has reported done.

};

// GENERATED_CODE_BEGIN --template=tbExternal --section=init

bfmBenchExternal::bfmBenchExternal(sc_module_name modulename) :
    bfmBenchInverted("Chnl"),
    log_(name())

   ,uVoter(std::dynamic_pointer_cast<benchVoterBase>(instanceFactory::createInstance(name(), "uVoter", "benchVoter", "", "bfmBench")))
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=tbExternal --section=body
{
    // instance to instance connections via channel
    uVoter->rdyVldSndDone(rdyVldSndDone);
    uVoter->rdyVldRcvDone(rdyVldRcvDone);
    uVoter->rdyVldEndsSndDone(rdyVldEndsSndDone);
    uVoter->rdyVldEndsRcvDone(rdyVldEndsRcvDone);
    uVoter->rdyVldClk2SndDone(rdyVldClk2SndDone);
    uVoter->rdyVldClk2RcvDone(rdyVldClk2RcvDone);
    uVoter->axi4StreamSndDone(axi4StreamSndDone);
    uVoter->axi4StreamRcvDone(axi4StreamRcvDone);
    uVoter->axi4StreamEndsSndDone(axi4StreamEndsSndDone);
    uVoter->axi4StreamEndsRcvDone(axi4StreamEndsRcvDone);
    uVoter->pushAckSndDone(pushAckSndDone);
    uVoter->pushAckRcvDone(pushAckRcvDone);
    uVoter->pushAckEndsSndDone(pushAckEndsSndDone);
    uVoter->pushAckEndsRcvDone(pushAckEndsRcvDone);
    uVoter->notifyAckSndDone(notifyAckSndDone);
    uVoter->notifyAckRcvDone(notifyAckRcvDone);
    uVoter->notifyAckEndsSndDone(notifyAckEndsSndDone);
    uVoter->notifyAckEndsRcvDone(notifyAckEndsRcvDone);
    uVoter->reqAckSndDone(reqAckSndDone);
    uVoter->reqAckRcvDone(reqAckRcvDone);
    uVoter->reqAckEndsSndDone(reqAckEndsSndDone);
    uVoter->reqAckEndsRcvDone(reqAckEndsRcvDone);
    uVoter->popAckSndDone(popAckSndDone);
    uVoter->popAckRcvDone(popAckRcvDone);
    uVoter->popAckEndsSndDone(popAckEndsSndDone);
    uVoter->popAckEndsRcvDone(popAckEndsRcvDone);
    uVoter->memorySndDone(memorySndDone);
    uVoter->memoryRcvDone(memoryRcvDone);
    uVoter->externalRegSndDone(externalRegSndDone);
    uVoter->externalRegRcvDone(externalRegRcvDone);
    uVoter->statusSndDone(statusSndDone);
    uVoter->statusRcvDone(statusRcvDone);
    uVoter->rawSndDone(rawSndDone);
    uVoter->rawRcvDone(rawRcvDone);
    uVoter->apbSndDone(apbSndDone);
    uVoter->apbRcvDone(apbRcvDone);
    uVoter->apbEndsSndDone(apbEndsSndDone);
    uVoter->apbEndsRcvDone(apbEndsRcvDone);
    uVoter->axiReadSndDone(axiReadSndDone);
    uVoter->axiReadRcvDone(axiReadRcvDone);
    uVoter->axiReadEndsSndDone(axiReadEndsSndDone);
    uVoter->axiReadEndsRcvDone(axiReadEndsRcvDone);
    uVoter->axiWriteSndDone(axiWriteSndDone);
    uVoter->axiWriteRcvDone(axiWriteRcvDone);
    uVoter->axiWriteEndsSndDone(axiWriteEndsSndDone);
    uVoter->axiWriteEndsRcvDone(axiWriteEndsRcvDone);
    uVoter->ahbSndDone(ahbSndDone);
    uVoter->ahbRcvDone(ahbRcvDone);
    uVoter->ahbEndsSndDone(ahbEndsSndDone);
    uVoter->ahbEndsRcvDone(ahbEndsRcvDone);
    uVoter->mcSndDone(mcSndDone);
    uVoter->mcRcvDone(mcRcvDone);
    uVoter->mcEndsSndDone(mcEndsSndDone);
    uVoter->mcEndsRcvDone(mcEndsRcvDone);

    SC_THREAD(eotThread);
    // GENERATED_CODE_END
};
