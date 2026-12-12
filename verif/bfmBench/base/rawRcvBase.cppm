//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rawRcv --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "push_ack_channel.h"
#include "raw_channel.h"

export module bfmBench_rawRcv.base;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class rawRcvBase : public virtual blockPortBase
{
public:
    virtual ~rawRcvBase() = default;
    // src ports
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > done;

    // dst ports
    // uSnd->rwPay37If: Lane A, 37-bit word
    raw_in< pay37St > inA;
    // uSnd->rwPay1If: Lane B, 1-bit word
    raw_in< pay1St > inB;
    // uSnd->rwPay130If: Lane C, 130-bit struct word
    raw_in< pay130St > inC;


    rawRcvBase(std::string name, const char * variant) :
        done("done")
        ,inA("inA")
        ,inB("inB")
        ,inC("inC")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        done->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        inC->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        done->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
        inC->setLogging(verbosity);
    };
};
export class rawRcvInverted : public virtual blockPortBase
{
public:
    // src ports
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > done;

    // dst ports
    // uSnd->rwPay37If: Lane A, 37-bit word
    raw_out< pay37St > inA;
    // uSnd->rwPay1If: Lane B, 1-bit word
    raw_out< pay1St > inB;
    // uSnd->rwPay130If: Lane C, 130-bit struct word
    raw_out< pay130St > inC;


    rawRcvInverted(std::string name) :
        done(("done"+name).c_str())
        ,inA(("inA"+name).c_str())
        ,inB(("inB"+name).c_str())
        ,inC(("inC"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        done->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        inC->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        done->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
        inC->setLogging(verbosity);
    };
};
export class rawRcvChannels
{
public:
    // src ports
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > done;

    // dst ports
    // Lane A, 37-bit word
    raw_channel< pay37St > inA;
    // Lane B, 1-bit word
    raw_channel< pay1St > inB;
    // Lane C, 130-bit struct word
    raw_channel< pay130St > inC;


    rawRcvChannels(std::string name, std::string srcName) :
    done(("done"+name).c_str(), srcName)
    ,inA(("inA"+name).c_str(), srcName)
    ,inB(("inB"+name).c_str(), srcName)
    ,inC(("inC"+name).c_str(), srcName)
    {};
    void bind( rawRcvBase *a, rawRcvInverted *b)
    {
        a->done( done );
        b->done( done );
        a->inA( inA );
        b->inA( inA );
        a->inB( inB );
        b->inB( inB );
        a->inC( inC );
        b->inC( inC );
    };
};

// GENERATED_CODE_END
