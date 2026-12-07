//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=notifyAckEnds --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "notify_ack_channel.h"
#include "push_ack_channel.h"

export module bfmBench_notifyAckEnds.base;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class notifyAckEndsBase : public virtual blockPortBase
{
public:
    virtual ~notifyAckEndsBase() = default;
    // src ports
    // naEventIf->uRelay2: One lane of events, no data
    notify_ack_out< > outA;
    // naEventIf->uRelay2: One lane of events, no data
    notify_ack_out< > outB;
    // naEventIf->uRelay2: One lane of events, no data
    notify_ack_out< > outC;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > sndDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > rcvDone;

    // dst ports
    // uRelay2->naEventIf: One lane of events, no data
    notify_ack_in< > inA;
    // uRelay2->naEventIf: One lane of events, no data
    notify_ack_in< > inB;
    // uRelay2->naEventIf: One lane of events, no data
    notify_ack_in< > inC;


    notifyAckEndsBase(std::string name, const char * variant) :
        outA("outA")
        ,outB("outB")
        ,outC("outC")
        ,sndDone("sndDone")
        ,rcvDone("rcvDone")
        ,inA("inA")
        ,inB("inB")
        ,inC("inC")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        outC->setTimed(nsec, mode);
        sndDone->setTimed(nsec, mode);
        rcvDone->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        inC->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        outC->setLogging(verbosity);
        sndDone->setLogging(verbosity);
        rcvDone->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
        inC->setLogging(verbosity);
    };
};
export class notifyAckEndsInverted : public virtual blockPortBase
{
public:
    // src ports
    // naEventIf->uRelay2: One lane of events, no data
    notify_ack_in< > outA;
    // naEventIf->uRelay2: One lane of events, no data
    notify_ack_in< > outB;
    // naEventIf->uRelay2: One lane of events, no data
    notify_ack_in< > outC;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > sndDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > rcvDone;

    // dst ports
    // uRelay2->naEventIf: One lane of events, no data
    notify_ack_out< > inA;
    // uRelay2->naEventIf: One lane of events, no data
    notify_ack_out< > inB;
    // uRelay2->naEventIf: One lane of events, no data
    notify_ack_out< > inC;


    notifyAckEndsInverted(std::string name) :
        outA(("outA"+name).c_str())
        ,outB(("outB"+name).c_str())
        ,outC(("outC"+name).c_str())
        ,sndDone(("sndDone"+name).c_str())
        ,rcvDone(("rcvDone"+name).c_str())
        ,inA(("inA"+name).c_str())
        ,inB(("inB"+name).c_str())
        ,inC(("inC"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        outC->setTimed(nsec, mode);
        sndDone->setTimed(nsec, mode);
        rcvDone->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        inC->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        outC->setLogging(verbosity);
        sndDone->setLogging(verbosity);
        rcvDone->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
        inC->setLogging(verbosity);
    };
};
export class notifyAckEndsChannels
{
public:
    // src ports
    // One lane of events, no data
    notify_ack_channel< > outA;
    // One lane of events, no data
    notify_ack_channel< > outB;
    // One lane of events, no data
    notify_ack_channel< > outC;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > sndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > rcvDone;

    // dst ports
    // One lane of events, no data
    notify_ack_channel< > inA;
    // One lane of events, no data
    notify_ack_channel< > inB;
    // One lane of events, no data
    notify_ack_channel< > inC;


    notifyAckEndsChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName)
    ,outB(("outB"+name).c_str(), srcName)
    ,outC(("outC"+name).c_str(), srcName)
    ,sndDone(("sndDone"+name).c_str(), srcName)
    ,rcvDone(("rcvDone"+name).c_str(), srcName)
    ,inA(("inA"+name).c_str(), srcName)
    ,inB(("inB"+name).c_str(), srcName)
    ,inC(("inC"+name).c_str(), srcName)
    {};
    void bind( notifyAckEndsBase *a, notifyAckEndsInverted *b)
    {
        a->outA( outA );
        b->outA( outA );
        a->outB( outB );
        b->outB( outB );
        a->outC( outC );
        b->outC( outC );
        a->sndDone( sndDone );
        b->sndDone( sndDone );
        a->rcvDone( rcvDone );
        b->rcvDone( rcvDone );
        a->inA( inA );
        b->inA( inA );
        a->inB( inB );
        b->inB( inB );
        a->inC( inC );
        b->inC( inC );
    };
};

// GENERATED_CODE_END
