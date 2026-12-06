//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=benchVoter --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "push_ack_channel.h"

export module bfmBench_benchVoter.base;
import bfmBench_bfmBenchTypes;
using namespace bfmBench_bfmBenchTypes_ns;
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
    };
};

// GENERATED_CODE_END
