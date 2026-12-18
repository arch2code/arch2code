//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axi4StreamBench --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "axi4_stream_channel.h"
#include "push_ack_channel.h"

export module bfmBench_axi4StreamBench.base;
import bfmBenchCommon_bfmBenchTypes;
import bfmBench_axi4Stream;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
using namespace bfmBench_axi4Stream_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class axi4StreamBenchBase : public virtual blockPortBase
{
public:
    virtual ~axi4StreamBenchBase() = default;
    // src ports
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > sndDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > rcvDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > endsSndDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > endsRcvDone;


    axi4StreamBenchBase(std::string name, const char * variant) :
        sndDone("sndDone")
        ,rcvDone("rcvDone")
        ,endsSndDone("endsSndDone")
        ,endsRcvDone("endsRcvDone")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        sndDone->setTimed(nsec, mode);
        rcvDone->setTimed(nsec, mode);
        endsSndDone->setTimed(nsec, mode);
        endsRcvDone->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        sndDone->setLogging(verbosity);
        rcvDone->setLogging(verbosity);
        endsSndDone->setLogging(verbosity);
        endsRcvDone->setLogging(verbosity);
    };
};
export class axi4StreamBenchInverted : public virtual blockPortBase
{
public:
    // src ports
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > sndDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > rcvDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > endsSndDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > endsRcvDone;


    axi4StreamBenchInverted(std::string name) :
        sndDone(("sndDone"+name).c_str())
        ,rcvDone(("rcvDone"+name).c_str())
        ,endsSndDone(("endsSndDone"+name).c_str())
        ,endsRcvDone(("endsRcvDone"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        sndDone->setTimed(nsec, mode);
        rcvDone->setTimed(nsec, mode);
        endsSndDone->setTimed(nsec, mode);
        endsRcvDone->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        sndDone->setLogging(verbosity);
        rcvDone->setLogging(verbosity);
        endsSndDone->setLogging(verbosity);
        endsRcvDone->setLogging(verbosity);
    };
};
export class axi4StreamBenchChannels
{
public:
    // src ports
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > sndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > rcvDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > endsSndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > endsRcvDone;


    axi4StreamBenchChannels(std::string name, std::string srcName) :
    sndDone(("sndDone"+name).c_str(), srcName)
    ,rcvDone(("rcvDone"+name).c_str(), srcName)
    ,endsSndDone(("endsSndDone"+name).c_str(), srcName)
    ,endsRcvDone(("endsRcvDone"+name).c_str(), srcName)
    {};
    void bind( axi4StreamBenchBase *a, axi4StreamBenchInverted *b)
    {
        a->sndDone( sndDone );
        b->sndDone( sndDone );
        a->rcvDone( rcvDone );
        b->rcvDone( rcvDone );
        a->endsSndDone( endsSndDone );
        b->endsSndDone( endsSndDone );
        a->endsRcvDone( endsRcvDone );
        b->endsRcvDone( endsRcvDone );
    };
};

// GENERATED_CODE_END
