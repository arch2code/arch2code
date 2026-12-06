//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=notifyAckRelay --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "notify_ack_channel.h"

export module bfmBench_notifyAckRelay.base;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class notifyAckRelayBase : public virtual blockPortBase
{
public:
    virtual ~notifyAckRelayBase() = default;
    // src ports
    // naEventIf->uRcv: One lane of events, no data
    notify_ack_out< > outA;
    // naEventIf->uRcv: One lane of events, no data
    notify_ack_out< > outB;
    // naEventIf->uRcv: One lane of events, no data
    notify_ack_out< > outC;

    // dst ports
    // uSnd->naEventIf: One lane of events, no data
    notify_ack_in< > inA;
    // uSnd->naEventIf: One lane of events, no data
    notify_ack_in< > inB;
    // uSnd->naEventIf: One lane of events, no data
    notify_ack_in< > inC;


    notifyAckRelayBase(std::string name, const char * variant) :
        outA("outA")
        ,outB("outB")
        ,outC("outC")
        ,inA("inA")
        ,inB("inB")
        ,inC("inC")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        outC->setTimed(nsec, mode);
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
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
        inC->setLogging(verbosity);
    };
};
export class notifyAckRelayInverted : public virtual blockPortBase
{
public:
    // src ports
    // naEventIf->uRcv: One lane of events, no data
    notify_ack_in< > outA;
    // naEventIf->uRcv: One lane of events, no data
    notify_ack_in< > outB;
    // naEventIf->uRcv: One lane of events, no data
    notify_ack_in< > outC;

    // dst ports
    // uSnd->naEventIf: One lane of events, no data
    notify_ack_out< > inA;
    // uSnd->naEventIf: One lane of events, no data
    notify_ack_out< > inB;
    // uSnd->naEventIf: One lane of events, no data
    notify_ack_out< > inC;


    notifyAckRelayInverted(std::string name) :
        outA(("outA"+name).c_str())
        ,outB(("outB"+name).c_str())
        ,outC(("outC"+name).c_str())
        ,inA(("inA"+name).c_str())
        ,inB(("inB"+name).c_str())
        ,inC(("inC"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        outC->setTimed(nsec, mode);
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
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
        inC->setLogging(verbosity);
    };
};
export class notifyAckRelayChannels
{
public:
    // src ports
    // One lane of events, no data
    notify_ack_channel< > outA;
    // One lane of events, no data
    notify_ack_channel< > outB;
    // One lane of events, no data
    notify_ack_channel< > outC;

    // dst ports
    // One lane of events, no data
    notify_ack_channel< > inA;
    // One lane of events, no data
    notify_ack_channel< > inB;
    // One lane of events, no data
    notify_ack_channel< > inC;


    notifyAckRelayChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName)
    ,outB(("outB"+name).c_str(), srcName)
    ,outC(("outC"+name).c_str(), srcName)
    ,inA(("inA"+name).c_str(), srcName)
    ,inB(("inB"+name).c_str(), srcName)
    ,inC(("inC"+name).c_str(), srcName)
    {};
    void bind( notifyAckRelayBase *a, notifyAckRelayInverted *b)
    {
        a->outA( outA );
        b->outA( outA );
        a->outB( outB );
        b->outB( outB );
        a->outC( outC );
        b->outC( outC );
        a->inA( inA );
        b->inA( inA );
        a->inB( inB );
        b->inB( inB );
        a->inC( inC );
        b->inC( inC );
    };
};

// GENERATED_CODE_END
