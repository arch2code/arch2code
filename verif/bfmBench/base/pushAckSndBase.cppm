//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=pushAckSnd --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "push_ack_channel.h"

export module bfmBench_pushAckSnd.base;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class pushAckSndBase : public virtual blockPortBase
{
public:
    virtual ~pushAckSndBase() = default;
    // src ports
    // paPay1If->uRelay: Lane A, 1-bit payload
    push_ack_out< pay1St > outA;
    // paPay37If->uRelay: Lane B, 37-bit payload
    push_ack_out< pay37St > outB;
    // paPay130If->uRelay: Lane C, 130-bit struct payload
    push_ack_out< pay130St > outC;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > done;


    pushAckSndBase(std::string name, const char * variant) :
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
export class pushAckSndInverted : public virtual blockPortBase
{
public:
    // src ports
    // paPay1If->uRelay: Lane A, 1-bit payload
    push_ack_in< pay1St > outA;
    // paPay37If->uRelay: Lane B, 37-bit payload
    push_ack_in< pay37St > outB;
    // paPay130If->uRelay: Lane C, 130-bit struct payload
    push_ack_in< pay130St > outC;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > done;


    pushAckSndInverted(std::string name) :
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
export class pushAckSndChannels
{
public:
    // src ports
    // Lane A, 1-bit payload
    push_ack_channel< pay1St > outA;
    // Lane B, 37-bit payload
    push_ack_channel< pay37St > outB;
    // Lane C, 130-bit struct payload
    push_ack_channel< pay130St > outC;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > done;


    pushAckSndChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName)
    ,outB(("outB"+name).c_str(), srcName)
    ,outC(("outC"+name).c_str(), srcName)
    ,done(("done"+name).c_str(), srcName)
    {};
    void bind( pushAckSndBase *a, pushAckSndInverted *b)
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
