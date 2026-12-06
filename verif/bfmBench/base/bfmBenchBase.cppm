//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=bfmBench --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "push_ack_channel.h"

export module bfmBench.base;
import bfmBench_bfmBenchTypes;
using namespace bfmBench_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class bfmBenchBase : public virtual blockPortBase
{
public:
    virtual ~bfmBenchBase() = default;
    // src ports
    // benchDoneIf->uVoter: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > rdyVldSndDone;
    // benchDoneIf->uVoter: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > rdyVldRcvDone;
    // benchDoneIf->uVoter: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > rdyVldEndsSndDone;
    // benchDoneIf->uVoter: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > rdyVldEndsRcvDone;
    // benchDoneIf->uVoter: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > rdyVldClk2SndDone;
    // benchDoneIf->uVoter: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > rdyVldClk2RcvDone;


    bfmBenchBase(std::string name, const char * variant) :
        rdyVldSndDone("rdyVldSndDone")
        ,rdyVldRcvDone("rdyVldRcvDone")
        ,rdyVldEndsSndDone("rdyVldEndsSndDone")
        ,rdyVldEndsRcvDone("rdyVldEndsRcvDone")
        ,rdyVldClk2SndDone("rdyVldClk2SndDone")
        ,rdyVldClk2RcvDone("rdyVldClk2RcvDone")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        rdyVldSndDone->setTimed(nsec, mode);
        rdyVldRcvDone->setTimed(nsec, mode);
        rdyVldEndsSndDone->setTimed(nsec, mode);
        rdyVldEndsRcvDone->setTimed(nsec, mode);
        rdyVldClk2SndDone->setTimed(nsec, mode);
        rdyVldClk2RcvDone->setTimed(nsec, mode);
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
    };
};
export class bfmBenchInverted : public virtual blockPortBase
{
public:
    // src ports
    // benchDoneIf->uVoter: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > rdyVldSndDone;
    // benchDoneIf->uVoter: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > rdyVldRcvDone;
    // benchDoneIf->uVoter: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > rdyVldEndsSndDone;
    // benchDoneIf->uVoter: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > rdyVldEndsRcvDone;
    // benchDoneIf->uVoter: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > rdyVldClk2SndDone;
    // benchDoneIf->uVoter: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > rdyVldClk2RcvDone;


    bfmBenchInverted(std::string name) :
        rdyVldSndDone(("rdyVldSndDone"+name).c_str())
        ,rdyVldRcvDone(("rdyVldRcvDone"+name).c_str())
        ,rdyVldEndsSndDone(("rdyVldEndsSndDone"+name).c_str())
        ,rdyVldEndsRcvDone(("rdyVldEndsRcvDone"+name).c_str())
        ,rdyVldClk2SndDone(("rdyVldClk2SndDone"+name).c_str())
        ,rdyVldClk2RcvDone(("rdyVldClk2RcvDone"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        rdyVldSndDone->setTimed(nsec, mode);
        rdyVldRcvDone->setTimed(nsec, mode);
        rdyVldEndsSndDone->setTimed(nsec, mode);
        rdyVldEndsRcvDone->setTimed(nsec, mode);
        rdyVldClk2SndDone->setTimed(nsec, mode);
        rdyVldClk2RcvDone->setTimed(nsec, mode);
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
    };
};
export class bfmBenchChannels
{
public:
    // src ports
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


    bfmBenchChannels(std::string name, std::string srcName) :
    rdyVldSndDone(("rdyVldSndDone"+name).c_str(), srcName)
    ,rdyVldRcvDone(("rdyVldRcvDone"+name).c_str(), srcName)
    ,rdyVldEndsSndDone(("rdyVldEndsSndDone"+name).c_str(), srcName)
    ,rdyVldEndsRcvDone(("rdyVldEndsRcvDone"+name).c_str(), srcName)
    ,rdyVldClk2SndDone(("rdyVldClk2SndDone"+name).c_str(), srcName)
    ,rdyVldClk2RcvDone(("rdyVldClk2RcvDone"+name).c_str(), srcName)
    {};
    void bind( bfmBenchBase *a, bfmBenchInverted *b)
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
    };
};

// GENERATED_CODE_END
