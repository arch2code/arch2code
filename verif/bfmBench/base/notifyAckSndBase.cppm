//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=notifyAckSnd --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "notify_ack_channel.h"
#include "push_ack_channel.h"

export module bfmBench_notifyAckSnd.base;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class notifyAckSndBase : public virtual blockPortBase
{
public:
    virtual ~notifyAckSndBase() = default;
    // src ports
    // naEventIf->uRelay: One lane of events, no data
    notify_ack_out< > outA;
    // naEventIf->uRelay: One lane of events, no data
    notify_ack_out< > outB;
    // naEventIf->uRelay: One lane of events, no data
    notify_ack_out< > outC;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > done;


    notifyAckSndBase(std::string name, const char * variant) :
        outA("outA")
        ,outB("outB")
        ,outC("outC")
        ,done("done")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        outC->setTimed(nsec, mode);
        done->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        outC->setLogging(verbosity);
        done->setLogging(verbosity);
    };
};
export class notifyAckSndInverted : public virtual blockPortBase
{
public:
    // src ports
    // naEventIf->uRelay: One lane of events, no data
    notify_ack_in< > outA;
    // naEventIf->uRelay: One lane of events, no data
    notify_ack_in< > outB;
    // naEventIf->uRelay: One lane of events, no data
    notify_ack_in< > outC;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > done;


    notifyAckSndInverted(std::string name) :
        outA(("outA"+name).c_str())
        ,outB(("outB"+name).c_str())
        ,outC(("outC"+name).c_str())
        ,done(("done"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        outC->setTimed(nsec, mode);
        done->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        outC->setLogging(verbosity);
        done->setLogging(verbosity);
    };
};
export class notifyAckSndChannels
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
    push_ack_channel< doneSt > done;


    notifyAckSndChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName)
    ,outB(("outB"+name).c_str(), srcName)
    ,outC(("outC"+name).c_str(), srcName)
    ,done(("done"+name).c_str(), srcName)
    {};
    void bind( notifyAckSndBase *a, notifyAckSndInverted *b)
    {
        a->outA( outA );
        b->outA( outA );
        a->outB( outB );
        b->outB( outB );
        a->outC( outC );
        b->outC( outC );
        a->done( done );
        b->done( done );
    };
};

// GENERATED_CODE_END
