//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=popAckSnd --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "pop_ack_channel.h"
#include "push_ack_channel.h"

export module bfmBench_popAckSnd.base;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class popAckSndBase : public virtual blockPortBase
{
public:
    virtual ~popAckSndBase() = default;
    // src ports
    // poPay1If->uRelay: Lane A, 1-bit response
    pop_ack_out< pay1St > outA;
    // poPay37If->uRelay: Lane B, 37-bit response
    pop_ack_out< pay37St > outB;
    // poPay130If->uRelay: Lane C, 130-bit struct response
    pop_ack_out< pay130St > outC;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > done;


    popAckSndBase(std::string name, const char * variant) :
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
export class popAckSndInverted : public virtual blockPortBase
{
public:
    // src ports
    // poPay1If->uRelay: Lane A, 1-bit response
    pop_ack_in< pay1St > outA;
    // poPay37If->uRelay: Lane B, 37-bit response
    pop_ack_in< pay37St > outB;
    // poPay130If->uRelay: Lane C, 130-bit struct response
    pop_ack_in< pay130St > outC;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > done;


    popAckSndInverted(std::string name) :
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
export class popAckSndChannels
{
public:
    // src ports
    // Lane A, 1-bit response
    pop_ack_channel< pay1St > outA;
    // Lane B, 37-bit response
    pop_ack_channel< pay37St > outB;
    // Lane C, 130-bit struct response
    pop_ack_channel< pay130St > outC;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > done;


    popAckSndChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName)
    ,outB(("outB"+name).c_str(), srcName)
    ,outC(("outC"+name).c_str(), srcName)
    ,done(("done"+name).c_str(), srcName)
    {};
    void bind( popAckSndBase *a, popAckSndInverted *b)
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
