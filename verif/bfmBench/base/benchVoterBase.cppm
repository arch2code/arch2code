//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=benchVoter --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "push_ack_channel.h"

export module bfmBench_benchVoter.base;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class benchVoterBase : public virtual blockPortBase
{
public:
    virtual ~benchVoterBase() = default;
    // dst ports
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > rdyVldSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > rdyVldRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > rdyVldEndsSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > rdyVldEndsRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > rdyVldClk2SndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > rdyVldClk2RcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > axi4StreamSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > axi4StreamRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > axi4StreamEndsSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > axi4StreamEndsRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > pushAckSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > pushAckRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > pushAckEndsSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > pushAckEndsRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > notifyAckSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > notifyAckRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > notifyAckEndsSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > notifyAckEndsRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > reqAckSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > reqAckRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > reqAckEndsSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > reqAckEndsRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > popAckSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > popAckRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > popAckEndsSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > popAckEndsRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > memorySndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > memoryRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > externalRegSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > externalRegRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > statusSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > statusRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > rawSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > rawRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > apbSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > apbRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > apbEndsSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > apbEndsRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > axiReadSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > axiReadRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > axiReadEndsSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > axiReadEndsRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > axiWriteSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > axiWriteRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > axiWriteEndsSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > axiWriteEndsRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > ahbSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > ahbRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > ahbEndsSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > ahbEndsRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > mcSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > mcRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > mcEndsSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > mcEndsRcvDone;


    benchVoterBase(std::string name, const char * variant) :
        rdyVldSndDone("rdyVldSndDone")
        ,rdyVldRcvDone("rdyVldRcvDone")
        ,rdyVldEndsSndDone("rdyVldEndsSndDone")
        ,rdyVldEndsRcvDone("rdyVldEndsRcvDone")
        ,rdyVldClk2SndDone("rdyVldClk2SndDone")
        ,rdyVldClk2RcvDone("rdyVldClk2RcvDone")
        ,axi4StreamSndDone("axi4StreamSndDone")
        ,axi4StreamRcvDone("axi4StreamRcvDone")
        ,axi4StreamEndsSndDone("axi4StreamEndsSndDone")
        ,axi4StreamEndsRcvDone("axi4StreamEndsRcvDone")
        ,pushAckSndDone("pushAckSndDone")
        ,pushAckRcvDone("pushAckRcvDone")
        ,pushAckEndsSndDone("pushAckEndsSndDone")
        ,pushAckEndsRcvDone("pushAckEndsRcvDone")
        ,notifyAckSndDone("notifyAckSndDone")
        ,notifyAckRcvDone("notifyAckRcvDone")
        ,notifyAckEndsSndDone("notifyAckEndsSndDone")
        ,notifyAckEndsRcvDone("notifyAckEndsRcvDone")
        ,reqAckSndDone("reqAckSndDone")
        ,reqAckRcvDone("reqAckRcvDone")
        ,reqAckEndsSndDone("reqAckEndsSndDone")
        ,reqAckEndsRcvDone("reqAckEndsRcvDone")
        ,popAckSndDone("popAckSndDone")
        ,popAckRcvDone("popAckRcvDone")
        ,popAckEndsSndDone("popAckEndsSndDone")
        ,popAckEndsRcvDone("popAckEndsRcvDone")
        ,memorySndDone("memorySndDone")
        ,memoryRcvDone("memoryRcvDone")
        ,externalRegSndDone("externalRegSndDone")
        ,externalRegRcvDone("externalRegRcvDone")
        ,statusSndDone("statusSndDone")
        ,statusRcvDone("statusRcvDone")
        ,rawSndDone("rawSndDone")
        ,rawRcvDone("rawRcvDone")
        ,apbSndDone("apbSndDone")
        ,apbRcvDone("apbRcvDone")
        ,apbEndsSndDone("apbEndsSndDone")
        ,apbEndsRcvDone("apbEndsRcvDone")
        ,axiReadSndDone("axiReadSndDone")
        ,axiReadRcvDone("axiReadRcvDone")
        ,axiReadEndsSndDone("axiReadEndsSndDone")
        ,axiReadEndsRcvDone("axiReadEndsRcvDone")
        ,axiWriteSndDone("axiWriteSndDone")
        ,axiWriteRcvDone("axiWriteRcvDone")
        ,axiWriteEndsSndDone("axiWriteEndsSndDone")
        ,axiWriteEndsRcvDone("axiWriteEndsRcvDone")
        ,ahbSndDone("ahbSndDone")
        ,ahbRcvDone("ahbRcvDone")
        ,ahbEndsSndDone("ahbEndsSndDone")
        ,ahbEndsRcvDone("ahbEndsRcvDone")
        ,mcSndDone("mcSndDone")
        ,mcRcvDone("mcRcvDone")
        ,mcEndsSndDone("mcEndsSndDone")
        ,mcEndsRcvDone("mcEndsRcvDone")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        rdyVldSndDone->setTimed(nsec, mode);
        rdyVldRcvDone->setTimed(nsec, mode);
        rdyVldEndsSndDone->setTimed(nsec, mode);
        rdyVldEndsRcvDone->setTimed(nsec, mode);
        rdyVldClk2SndDone->setTimed(nsec, mode);
        rdyVldClk2RcvDone->setTimed(nsec, mode);
        axi4StreamSndDone->setTimed(nsec, mode);
        axi4StreamRcvDone->setTimed(nsec, mode);
        axi4StreamEndsSndDone->setTimed(nsec, mode);
        axi4StreamEndsRcvDone->setTimed(nsec, mode);
        pushAckSndDone->setTimed(nsec, mode);
        pushAckRcvDone->setTimed(nsec, mode);
        pushAckEndsSndDone->setTimed(nsec, mode);
        pushAckEndsRcvDone->setTimed(nsec, mode);
        notifyAckSndDone->setTimed(nsec, mode);
        notifyAckRcvDone->setTimed(nsec, mode);
        notifyAckEndsSndDone->setTimed(nsec, mode);
        notifyAckEndsRcvDone->setTimed(nsec, mode);
        reqAckSndDone->setTimed(nsec, mode);
        reqAckRcvDone->setTimed(nsec, mode);
        reqAckEndsSndDone->setTimed(nsec, mode);
        reqAckEndsRcvDone->setTimed(nsec, mode);
        popAckSndDone->setTimed(nsec, mode);
        popAckRcvDone->setTimed(nsec, mode);
        popAckEndsSndDone->setTimed(nsec, mode);
        popAckEndsRcvDone->setTimed(nsec, mode);
        memorySndDone->setTimed(nsec, mode);
        memoryRcvDone->setTimed(nsec, mode);
        externalRegSndDone->setTimed(nsec, mode);
        externalRegRcvDone->setTimed(nsec, mode);
        statusSndDone->setTimed(nsec, mode);
        statusRcvDone->setTimed(nsec, mode);
        rawSndDone->setTimed(nsec, mode);
        rawRcvDone->setTimed(nsec, mode);
        apbSndDone->setTimed(nsec, mode);
        apbRcvDone->setTimed(nsec, mode);
        apbEndsSndDone->setTimed(nsec, mode);
        apbEndsRcvDone->setTimed(nsec, mode);
        axiReadSndDone->setTimed(nsec, mode);
        axiReadRcvDone->setTimed(nsec, mode);
        axiReadEndsSndDone->setTimed(nsec, mode);
        axiReadEndsRcvDone->setTimed(nsec, mode);
        axiWriteSndDone->setTimed(nsec, mode);
        axiWriteRcvDone->setTimed(nsec, mode);
        axiWriteEndsSndDone->setTimed(nsec, mode);
        axiWriteEndsRcvDone->setTimed(nsec, mode);
        ahbSndDone->setTimed(nsec, mode);
        ahbRcvDone->setTimed(nsec, mode);
        ahbEndsSndDone->setTimed(nsec, mode);
        ahbEndsRcvDone->setTimed(nsec, mode);
        mcSndDone->setTimed(nsec, mode);
        mcRcvDone->setTimed(nsec, mode);
        mcEndsSndDone->setTimed(nsec, mode);
        mcEndsRcvDone->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        rdyVldSndDone->setLogging(verbosity);
        rdyVldRcvDone->setLogging(verbosity);
        rdyVldEndsSndDone->setLogging(verbosity);
        rdyVldEndsRcvDone->setLogging(verbosity);
        rdyVldClk2SndDone->setLogging(verbosity);
        rdyVldClk2RcvDone->setLogging(verbosity);
        axi4StreamSndDone->setLogging(verbosity);
        axi4StreamRcvDone->setLogging(verbosity);
        axi4StreamEndsSndDone->setLogging(verbosity);
        axi4StreamEndsRcvDone->setLogging(verbosity);
        pushAckSndDone->setLogging(verbosity);
        pushAckRcvDone->setLogging(verbosity);
        pushAckEndsSndDone->setLogging(verbosity);
        pushAckEndsRcvDone->setLogging(verbosity);
        notifyAckSndDone->setLogging(verbosity);
        notifyAckRcvDone->setLogging(verbosity);
        notifyAckEndsSndDone->setLogging(verbosity);
        notifyAckEndsRcvDone->setLogging(verbosity);
        reqAckSndDone->setLogging(verbosity);
        reqAckRcvDone->setLogging(verbosity);
        reqAckEndsSndDone->setLogging(verbosity);
        reqAckEndsRcvDone->setLogging(verbosity);
        popAckSndDone->setLogging(verbosity);
        popAckRcvDone->setLogging(verbosity);
        popAckEndsSndDone->setLogging(verbosity);
        popAckEndsRcvDone->setLogging(verbosity);
        memorySndDone->setLogging(verbosity);
        memoryRcvDone->setLogging(verbosity);
        externalRegSndDone->setLogging(verbosity);
        externalRegRcvDone->setLogging(verbosity);
        statusSndDone->setLogging(verbosity);
        statusRcvDone->setLogging(verbosity);
        rawSndDone->setLogging(verbosity);
        rawRcvDone->setLogging(verbosity);
        apbSndDone->setLogging(verbosity);
        apbRcvDone->setLogging(verbosity);
        apbEndsSndDone->setLogging(verbosity);
        apbEndsRcvDone->setLogging(verbosity);
        axiReadSndDone->setLogging(verbosity);
        axiReadRcvDone->setLogging(verbosity);
        axiReadEndsSndDone->setLogging(verbosity);
        axiReadEndsRcvDone->setLogging(verbosity);
        axiWriteSndDone->setLogging(verbosity);
        axiWriteRcvDone->setLogging(verbosity);
        axiWriteEndsSndDone->setLogging(verbosity);
        axiWriteEndsRcvDone->setLogging(verbosity);
        ahbSndDone->setLogging(verbosity);
        ahbRcvDone->setLogging(verbosity);
        ahbEndsSndDone->setLogging(verbosity);
        ahbEndsRcvDone->setLogging(verbosity);
        mcSndDone->setLogging(verbosity);
        mcRcvDone->setLogging(verbosity);
        mcEndsSndDone->setLogging(verbosity);
        mcEndsRcvDone->setLogging(verbosity);
    };
};
export class benchVoterInverted : public virtual blockPortBase
{
public:
    // dst ports
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > rdyVldSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > rdyVldRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > rdyVldEndsSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > rdyVldEndsRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > rdyVldClk2SndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > rdyVldClk2RcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > axi4StreamSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > axi4StreamRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > axi4StreamEndsSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > axi4StreamEndsRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > pushAckSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > pushAckRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > pushAckEndsSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > pushAckEndsRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > notifyAckSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > notifyAckRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > notifyAckEndsSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > notifyAckEndsRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > reqAckSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > reqAckRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > reqAckEndsSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > reqAckEndsRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > popAckSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > popAckRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > popAckEndsSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > popAckEndsRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > memorySndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > memoryRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > externalRegSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > externalRegRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > statusSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > statusRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > rawSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > rawRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > apbSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > apbRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > apbEndsSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > apbEndsRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > axiReadSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > axiReadRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > axiReadEndsSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > axiReadEndsRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > axiWriteSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > axiWriteRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > axiWriteEndsSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > axiWriteEndsRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > ahbSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > ahbRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > ahbEndsSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > ahbEndsRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > mcSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > mcRcvDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > mcEndsSndDone;
    // u_bfmBench->benchDoneIf: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > mcEndsRcvDone;


    benchVoterInverted(std::string name) :
        rdyVldSndDone(("rdyVldSndDone"+name).c_str())
        ,rdyVldRcvDone(("rdyVldRcvDone"+name).c_str())
        ,rdyVldEndsSndDone(("rdyVldEndsSndDone"+name).c_str())
        ,rdyVldEndsRcvDone(("rdyVldEndsRcvDone"+name).c_str())
        ,rdyVldClk2SndDone(("rdyVldClk2SndDone"+name).c_str())
        ,rdyVldClk2RcvDone(("rdyVldClk2RcvDone"+name).c_str())
        ,axi4StreamSndDone(("axi4StreamSndDone"+name).c_str())
        ,axi4StreamRcvDone(("axi4StreamRcvDone"+name).c_str())
        ,axi4StreamEndsSndDone(("axi4StreamEndsSndDone"+name).c_str())
        ,axi4StreamEndsRcvDone(("axi4StreamEndsRcvDone"+name).c_str())
        ,pushAckSndDone(("pushAckSndDone"+name).c_str())
        ,pushAckRcvDone(("pushAckRcvDone"+name).c_str())
        ,pushAckEndsSndDone(("pushAckEndsSndDone"+name).c_str())
        ,pushAckEndsRcvDone(("pushAckEndsRcvDone"+name).c_str())
        ,notifyAckSndDone(("notifyAckSndDone"+name).c_str())
        ,notifyAckRcvDone(("notifyAckRcvDone"+name).c_str())
        ,notifyAckEndsSndDone(("notifyAckEndsSndDone"+name).c_str())
        ,notifyAckEndsRcvDone(("notifyAckEndsRcvDone"+name).c_str())
        ,reqAckSndDone(("reqAckSndDone"+name).c_str())
        ,reqAckRcvDone(("reqAckRcvDone"+name).c_str())
        ,reqAckEndsSndDone(("reqAckEndsSndDone"+name).c_str())
        ,reqAckEndsRcvDone(("reqAckEndsRcvDone"+name).c_str())
        ,popAckSndDone(("popAckSndDone"+name).c_str())
        ,popAckRcvDone(("popAckRcvDone"+name).c_str())
        ,popAckEndsSndDone(("popAckEndsSndDone"+name).c_str())
        ,popAckEndsRcvDone(("popAckEndsRcvDone"+name).c_str())
        ,memorySndDone(("memorySndDone"+name).c_str())
        ,memoryRcvDone(("memoryRcvDone"+name).c_str())
        ,externalRegSndDone(("externalRegSndDone"+name).c_str())
        ,externalRegRcvDone(("externalRegRcvDone"+name).c_str())
        ,statusSndDone(("statusSndDone"+name).c_str())
        ,statusRcvDone(("statusRcvDone"+name).c_str())
        ,rawSndDone(("rawSndDone"+name).c_str())
        ,rawRcvDone(("rawRcvDone"+name).c_str())
        ,apbSndDone(("apbSndDone"+name).c_str())
        ,apbRcvDone(("apbRcvDone"+name).c_str())
        ,apbEndsSndDone(("apbEndsSndDone"+name).c_str())
        ,apbEndsRcvDone(("apbEndsRcvDone"+name).c_str())
        ,axiReadSndDone(("axiReadSndDone"+name).c_str())
        ,axiReadRcvDone(("axiReadRcvDone"+name).c_str())
        ,axiReadEndsSndDone(("axiReadEndsSndDone"+name).c_str())
        ,axiReadEndsRcvDone(("axiReadEndsRcvDone"+name).c_str())
        ,axiWriteSndDone(("axiWriteSndDone"+name).c_str())
        ,axiWriteRcvDone(("axiWriteRcvDone"+name).c_str())
        ,axiWriteEndsSndDone(("axiWriteEndsSndDone"+name).c_str())
        ,axiWriteEndsRcvDone(("axiWriteEndsRcvDone"+name).c_str())
        ,ahbSndDone(("ahbSndDone"+name).c_str())
        ,ahbRcvDone(("ahbRcvDone"+name).c_str())
        ,ahbEndsSndDone(("ahbEndsSndDone"+name).c_str())
        ,ahbEndsRcvDone(("ahbEndsRcvDone"+name).c_str())
        ,mcSndDone(("mcSndDone"+name).c_str())
        ,mcRcvDone(("mcRcvDone"+name).c_str())
        ,mcEndsSndDone(("mcEndsSndDone"+name).c_str())
        ,mcEndsRcvDone(("mcEndsRcvDone"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        rdyVldSndDone->setTimed(nsec, mode);
        rdyVldRcvDone->setTimed(nsec, mode);
        rdyVldEndsSndDone->setTimed(nsec, mode);
        rdyVldEndsRcvDone->setTimed(nsec, mode);
        rdyVldClk2SndDone->setTimed(nsec, mode);
        rdyVldClk2RcvDone->setTimed(nsec, mode);
        axi4StreamSndDone->setTimed(nsec, mode);
        axi4StreamRcvDone->setTimed(nsec, mode);
        axi4StreamEndsSndDone->setTimed(nsec, mode);
        axi4StreamEndsRcvDone->setTimed(nsec, mode);
        pushAckSndDone->setTimed(nsec, mode);
        pushAckRcvDone->setTimed(nsec, mode);
        pushAckEndsSndDone->setTimed(nsec, mode);
        pushAckEndsRcvDone->setTimed(nsec, mode);
        notifyAckSndDone->setTimed(nsec, mode);
        notifyAckRcvDone->setTimed(nsec, mode);
        notifyAckEndsSndDone->setTimed(nsec, mode);
        notifyAckEndsRcvDone->setTimed(nsec, mode);
        reqAckSndDone->setTimed(nsec, mode);
        reqAckRcvDone->setTimed(nsec, mode);
        reqAckEndsSndDone->setTimed(nsec, mode);
        reqAckEndsRcvDone->setTimed(nsec, mode);
        popAckSndDone->setTimed(nsec, mode);
        popAckRcvDone->setTimed(nsec, mode);
        popAckEndsSndDone->setTimed(nsec, mode);
        popAckEndsRcvDone->setTimed(nsec, mode);
        memorySndDone->setTimed(nsec, mode);
        memoryRcvDone->setTimed(nsec, mode);
        externalRegSndDone->setTimed(nsec, mode);
        externalRegRcvDone->setTimed(nsec, mode);
        statusSndDone->setTimed(nsec, mode);
        statusRcvDone->setTimed(nsec, mode);
        rawSndDone->setTimed(nsec, mode);
        rawRcvDone->setTimed(nsec, mode);
        apbSndDone->setTimed(nsec, mode);
        apbRcvDone->setTimed(nsec, mode);
        apbEndsSndDone->setTimed(nsec, mode);
        apbEndsRcvDone->setTimed(nsec, mode);
        axiReadSndDone->setTimed(nsec, mode);
        axiReadRcvDone->setTimed(nsec, mode);
        axiReadEndsSndDone->setTimed(nsec, mode);
        axiReadEndsRcvDone->setTimed(nsec, mode);
        axiWriteSndDone->setTimed(nsec, mode);
        axiWriteRcvDone->setTimed(nsec, mode);
        axiWriteEndsSndDone->setTimed(nsec, mode);
        axiWriteEndsRcvDone->setTimed(nsec, mode);
        ahbSndDone->setTimed(nsec, mode);
        ahbRcvDone->setTimed(nsec, mode);
        ahbEndsSndDone->setTimed(nsec, mode);
        ahbEndsRcvDone->setTimed(nsec, mode);
        mcSndDone->setTimed(nsec, mode);
        mcRcvDone->setTimed(nsec, mode);
        mcEndsSndDone->setTimed(nsec, mode);
        mcEndsRcvDone->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        rdyVldSndDone->setLogging(verbosity);
        rdyVldRcvDone->setLogging(verbosity);
        rdyVldEndsSndDone->setLogging(verbosity);
        rdyVldEndsRcvDone->setLogging(verbosity);
        rdyVldClk2SndDone->setLogging(verbosity);
        rdyVldClk2RcvDone->setLogging(verbosity);
        axi4StreamSndDone->setLogging(verbosity);
        axi4StreamRcvDone->setLogging(verbosity);
        axi4StreamEndsSndDone->setLogging(verbosity);
        axi4StreamEndsRcvDone->setLogging(verbosity);
        pushAckSndDone->setLogging(verbosity);
        pushAckRcvDone->setLogging(verbosity);
        pushAckEndsSndDone->setLogging(verbosity);
        pushAckEndsRcvDone->setLogging(verbosity);
        notifyAckSndDone->setLogging(verbosity);
        notifyAckRcvDone->setLogging(verbosity);
        notifyAckEndsSndDone->setLogging(verbosity);
        notifyAckEndsRcvDone->setLogging(verbosity);
        reqAckSndDone->setLogging(verbosity);
        reqAckRcvDone->setLogging(verbosity);
        reqAckEndsSndDone->setLogging(verbosity);
        reqAckEndsRcvDone->setLogging(verbosity);
        popAckSndDone->setLogging(verbosity);
        popAckRcvDone->setLogging(verbosity);
        popAckEndsSndDone->setLogging(verbosity);
        popAckEndsRcvDone->setLogging(verbosity);
        memorySndDone->setLogging(verbosity);
        memoryRcvDone->setLogging(verbosity);
        externalRegSndDone->setLogging(verbosity);
        externalRegRcvDone->setLogging(verbosity);
        statusSndDone->setLogging(verbosity);
        statusRcvDone->setLogging(verbosity);
        rawSndDone->setLogging(verbosity);
        rawRcvDone->setLogging(verbosity);
        apbSndDone->setLogging(verbosity);
        apbRcvDone->setLogging(verbosity);
        apbEndsSndDone->setLogging(verbosity);
        apbEndsRcvDone->setLogging(verbosity);
        axiReadSndDone->setLogging(verbosity);
        axiReadRcvDone->setLogging(verbosity);
        axiReadEndsSndDone->setLogging(verbosity);
        axiReadEndsRcvDone->setLogging(verbosity);
        axiWriteSndDone->setLogging(verbosity);
        axiWriteRcvDone->setLogging(verbosity);
        axiWriteEndsSndDone->setLogging(verbosity);
        axiWriteEndsRcvDone->setLogging(verbosity);
        ahbSndDone->setLogging(verbosity);
        ahbRcvDone->setLogging(verbosity);
        ahbEndsSndDone->setLogging(verbosity);
        ahbEndsRcvDone->setLogging(verbosity);
        mcSndDone->setLogging(verbosity);
        mcRcvDone->setLogging(verbosity);
        mcEndsSndDone->setLogging(verbosity);
        mcEndsRcvDone->setLogging(verbosity);
    };
};
export class benchVoterChannels
{
public:
    // dst ports
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > rdyVldSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > rdyVldRcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > rdyVldEndsSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > rdyVldEndsRcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > rdyVldClk2SndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > rdyVldClk2RcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > axi4StreamSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > axi4StreamRcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > axi4StreamEndsSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > axi4StreamEndsRcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > pushAckSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > pushAckRcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > pushAckEndsSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > pushAckEndsRcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > notifyAckSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > notifyAckRcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > notifyAckEndsSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > notifyAckEndsRcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > reqAckSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > reqAckRcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > reqAckEndsSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > reqAckEndsRcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > popAckSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > popAckRcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > popAckEndsSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > popAckEndsRcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > memorySndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > memoryRcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > externalRegSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > externalRegRcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > statusSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > statusRcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > rawSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > rawRcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > apbSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > apbRcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > apbEndsSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > apbEndsRcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > axiReadSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > axiReadRcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > axiReadEndsSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > axiReadEndsRcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > axiWriteSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > axiWriteRcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > axiWriteEndsSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > axiWriteEndsRcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > ahbSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > ahbRcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > ahbEndsSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > ahbEndsRcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > mcSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > mcRcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > mcEndsSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > mcEndsRcvDone;


    benchVoterChannels(std::string name, std::string srcName) :
    rdyVldSndDone(("rdyVldSndDone"+name).c_str(), srcName)
    ,rdyVldRcvDone(("rdyVldRcvDone"+name).c_str(), srcName)
    ,rdyVldEndsSndDone(("rdyVldEndsSndDone"+name).c_str(), srcName)
    ,rdyVldEndsRcvDone(("rdyVldEndsRcvDone"+name).c_str(), srcName)
    ,rdyVldClk2SndDone(("rdyVldClk2SndDone"+name).c_str(), srcName)
    ,rdyVldClk2RcvDone(("rdyVldClk2RcvDone"+name).c_str(), srcName)
    ,axi4StreamSndDone(("axi4StreamSndDone"+name).c_str(), srcName)
    ,axi4StreamRcvDone(("axi4StreamRcvDone"+name).c_str(), srcName)
    ,axi4StreamEndsSndDone(("axi4StreamEndsSndDone"+name).c_str(), srcName)
    ,axi4StreamEndsRcvDone(("axi4StreamEndsRcvDone"+name).c_str(), srcName)
    ,pushAckSndDone(("pushAckSndDone"+name).c_str(), srcName)
    ,pushAckRcvDone(("pushAckRcvDone"+name).c_str(), srcName)
    ,pushAckEndsSndDone(("pushAckEndsSndDone"+name).c_str(), srcName)
    ,pushAckEndsRcvDone(("pushAckEndsRcvDone"+name).c_str(), srcName)
    ,notifyAckSndDone(("notifyAckSndDone"+name).c_str(), srcName)
    ,notifyAckRcvDone(("notifyAckRcvDone"+name).c_str(), srcName)
    ,notifyAckEndsSndDone(("notifyAckEndsSndDone"+name).c_str(), srcName)
    ,notifyAckEndsRcvDone(("notifyAckEndsRcvDone"+name).c_str(), srcName)
    ,reqAckSndDone(("reqAckSndDone"+name).c_str(), srcName)
    ,reqAckRcvDone(("reqAckRcvDone"+name).c_str(), srcName)
    ,reqAckEndsSndDone(("reqAckEndsSndDone"+name).c_str(), srcName)
    ,reqAckEndsRcvDone(("reqAckEndsRcvDone"+name).c_str(), srcName)
    ,popAckSndDone(("popAckSndDone"+name).c_str(), srcName)
    ,popAckRcvDone(("popAckRcvDone"+name).c_str(), srcName)
    ,popAckEndsSndDone(("popAckEndsSndDone"+name).c_str(), srcName)
    ,popAckEndsRcvDone(("popAckEndsRcvDone"+name).c_str(), srcName)
    ,memorySndDone(("memorySndDone"+name).c_str(), srcName)
    ,memoryRcvDone(("memoryRcvDone"+name).c_str(), srcName)
    ,externalRegSndDone(("externalRegSndDone"+name).c_str(), srcName)
    ,externalRegRcvDone(("externalRegRcvDone"+name).c_str(), srcName)
    ,statusSndDone(("statusSndDone"+name).c_str(), srcName)
    ,statusRcvDone(("statusRcvDone"+name).c_str(), srcName)
    ,rawSndDone(("rawSndDone"+name).c_str(), srcName)
    ,rawRcvDone(("rawRcvDone"+name).c_str(), srcName)
    ,apbSndDone(("apbSndDone"+name).c_str(), srcName)
    ,apbRcvDone(("apbRcvDone"+name).c_str(), srcName)
    ,apbEndsSndDone(("apbEndsSndDone"+name).c_str(), srcName)
    ,apbEndsRcvDone(("apbEndsRcvDone"+name).c_str(), srcName)
    ,axiReadSndDone(("axiReadSndDone"+name).c_str(), srcName)
    ,axiReadRcvDone(("axiReadRcvDone"+name).c_str(), srcName)
    ,axiReadEndsSndDone(("axiReadEndsSndDone"+name).c_str(), srcName)
    ,axiReadEndsRcvDone(("axiReadEndsRcvDone"+name).c_str(), srcName)
    ,axiWriteSndDone(("axiWriteSndDone"+name).c_str(), srcName)
    ,axiWriteRcvDone(("axiWriteRcvDone"+name).c_str(), srcName)
    ,axiWriteEndsSndDone(("axiWriteEndsSndDone"+name).c_str(), srcName)
    ,axiWriteEndsRcvDone(("axiWriteEndsRcvDone"+name).c_str(), srcName)
    ,ahbSndDone(("ahbSndDone"+name).c_str(), srcName)
    ,ahbRcvDone(("ahbRcvDone"+name).c_str(), srcName)
    ,ahbEndsSndDone(("ahbEndsSndDone"+name).c_str(), srcName)
    ,ahbEndsRcvDone(("ahbEndsRcvDone"+name).c_str(), srcName)
    ,mcSndDone(("mcSndDone"+name).c_str(), srcName)
    ,mcRcvDone(("mcRcvDone"+name).c_str(), srcName)
    ,mcEndsSndDone(("mcEndsSndDone"+name).c_str(), srcName)
    ,mcEndsRcvDone(("mcEndsRcvDone"+name).c_str(), srcName)
    {};
    void bind( benchVoterBase *a, benchVoterInverted *b)
    {
        a->rdyVldSndDone( rdyVldSndDone );
        b->rdyVldSndDone( rdyVldSndDone );
        a->rdyVldRcvDone( rdyVldRcvDone );
        b->rdyVldRcvDone( rdyVldRcvDone );
        a->rdyVldEndsSndDone( rdyVldEndsSndDone );
        b->rdyVldEndsSndDone( rdyVldEndsSndDone );
        a->rdyVldEndsRcvDone( rdyVldEndsRcvDone );
        b->rdyVldEndsRcvDone( rdyVldEndsRcvDone );
        a->rdyVldClk2SndDone( rdyVldClk2SndDone );
        b->rdyVldClk2SndDone( rdyVldClk2SndDone );
        a->rdyVldClk2RcvDone( rdyVldClk2RcvDone );
        b->rdyVldClk2RcvDone( rdyVldClk2RcvDone );
        a->axi4StreamSndDone( axi4StreamSndDone );
        b->axi4StreamSndDone( axi4StreamSndDone );
        a->axi4StreamRcvDone( axi4StreamRcvDone );
        b->axi4StreamRcvDone( axi4StreamRcvDone );
        a->axi4StreamEndsSndDone( axi4StreamEndsSndDone );
        b->axi4StreamEndsSndDone( axi4StreamEndsSndDone );
        a->axi4StreamEndsRcvDone( axi4StreamEndsRcvDone );
        b->axi4StreamEndsRcvDone( axi4StreamEndsRcvDone );
        a->pushAckSndDone( pushAckSndDone );
        b->pushAckSndDone( pushAckSndDone );
        a->pushAckRcvDone( pushAckRcvDone );
        b->pushAckRcvDone( pushAckRcvDone );
        a->pushAckEndsSndDone( pushAckEndsSndDone );
        b->pushAckEndsSndDone( pushAckEndsSndDone );
        a->pushAckEndsRcvDone( pushAckEndsRcvDone );
        b->pushAckEndsRcvDone( pushAckEndsRcvDone );
        a->notifyAckSndDone( notifyAckSndDone );
        b->notifyAckSndDone( notifyAckSndDone );
        a->notifyAckRcvDone( notifyAckRcvDone );
        b->notifyAckRcvDone( notifyAckRcvDone );
        a->notifyAckEndsSndDone( notifyAckEndsSndDone );
        b->notifyAckEndsSndDone( notifyAckEndsSndDone );
        a->notifyAckEndsRcvDone( notifyAckEndsRcvDone );
        b->notifyAckEndsRcvDone( notifyAckEndsRcvDone );
        a->reqAckSndDone( reqAckSndDone );
        b->reqAckSndDone( reqAckSndDone );
        a->reqAckRcvDone( reqAckRcvDone );
        b->reqAckRcvDone( reqAckRcvDone );
        a->reqAckEndsSndDone( reqAckEndsSndDone );
        b->reqAckEndsSndDone( reqAckEndsSndDone );
        a->reqAckEndsRcvDone( reqAckEndsRcvDone );
        b->reqAckEndsRcvDone( reqAckEndsRcvDone );
        a->popAckSndDone( popAckSndDone );
        b->popAckSndDone( popAckSndDone );
        a->popAckRcvDone( popAckRcvDone );
        b->popAckRcvDone( popAckRcvDone );
        a->popAckEndsSndDone( popAckEndsSndDone );
        b->popAckEndsSndDone( popAckEndsSndDone );
        a->popAckEndsRcvDone( popAckEndsRcvDone );
        b->popAckEndsRcvDone( popAckEndsRcvDone );
        a->memorySndDone( memorySndDone );
        b->memorySndDone( memorySndDone );
        a->memoryRcvDone( memoryRcvDone );
        b->memoryRcvDone( memoryRcvDone );
        a->externalRegSndDone( externalRegSndDone );
        b->externalRegSndDone( externalRegSndDone );
        a->externalRegRcvDone( externalRegRcvDone );
        b->externalRegRcvDone( externalRegRcvDone );
        a->statusSndDone( statusSndDone );
        b->statusSndDone( statusSndDone );
        a->statusRcvDone( statusRcvDone );
        b->statusRcvDone( statusRcvDone );
        a->rawSndDone( rawSndDone );
        b->rawSndDone( rawSndDone );
        a->rawRcvDone( rawRcvDone );
        b->rawRcvDone( rawRcvDone );
        a->apbSndDone( apbSndDone );
        b->apbSndDone( apbSndDone );
        a->apbRcvDone( apbRcvDone );
        b->apbRcvDone( apbRcvDone );
        a->apbEndsSndDone( apbEndsSndDone );
        b->apbEndsSndDone( apbEndsSndDone );
        a->apbEndsRcvDone( apbEndsRcvDone );
        b->apbEndsRcvDone( apbEndsRcvDone );
        a->axiReadSndDone( axiReadSndDone );
        b->axiReadSndDone( axiReadSndDone );
        a->axiReadRcvDone( axiReadRcvDone );
        b->axiReadRcvDone( axiReadRcvDone );
        a->axiReadEndsSndDone( axiReadEndsSndDone );
        b->axiReadEndsSndDone( axiReadEndsSndDone );
        a->axiReadEndsRcvDone( axiReadEndsRcvDone );
        b->axiReadEndsRcvDone( axiReadEndsRcvDone );
        a->axiWriteSndDone( axiWriteSndDone );
        b->axiWriteSndDone( axiWriteSndDone );
        a->axiWriteRcvDone( axiWriteRcvDone );
        b->axiWriteRcvDone( axiWriteRcvDone );
        a->axiWriteEndsSndDone( axiWriteEndsSndDone );
        b->axiWriteEndsSndDone( axiWriteEndsSndDone );
        a->axiWriteEndsRcvDone( axiWriteEndsRcvDone );
        b->axiWriteEndsRcvDone( axiWriteEndsRcvDone );
        a->ahbSndDone( ahbSndDone );
        b->ahbSndDone( ahbSndDone );
        a->ahbRcvDone( ahbRcvDone );
        b->ahbRcvDone( ahbRcvDone );
        a->ahbEndsSndDone( ahbEndsSndDone );
        b->ahbEndsSndDone( ahbEndsSndDone );
        a->ahbEndsRcvDone( ahbEndsRcvDone );
        b->ahbEndsRcvDone( ahbEndsRcvDone );
        a->mcSndDone( mcSndDone );
        b->mcSndDone( mcSndDone );
        a->mcRcvDone( mcRcvDone );
        b->mcRcvDone( mcRcvDone );
        a->mcEndsSndDone( mcEndsSndDone );
        b->mcEndsSndDone( mcEndsSndDone );
        a->mcEndsRcvDone( mcEndsRcvDone );
        b->mcEndsRcvDone( mcEndsRcvDone );
    };
};

// GENERATED_CODE_END
