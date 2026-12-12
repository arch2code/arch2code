//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rawSnd --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "push_ack_channel.h"
#include "raw_channel.h"

export module bfmBench_rawSnd.base;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class rawSndBase : public virtual blockPortBase
{
public:
    virtual ~rawSndBase() = default;
    // src ports
    // rwPay37If->uRcv: Lane A, 37-bit word
    raw_out< pay37St > outA;
    // rwPay1If->uRcv: Lane B, 1-bit word
    raw_out< pay1St > outB;
    // rwPay130If->uRcv: Lane C, 130-bit struct word
    raw_out< pay130St > outC;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > done;


    rawSndBase(std::string name, const char * variant) :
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
export class rawSndInverted : public virtual blockPortBase
{
public:
    // src ports
    // rwPay37If->uRcv: Lane A, 37-bit word
    raw_in< pay37St > outA;
    // rwPay1If->uRcv: Lane B, 1-bit word
    raw_in< pay1St > outB;
    // rwPay130If->uRcv: Lane C, 130-bit struct word
    raw_in< pay130St > outC;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > done;


    rawSndInverted(std::string name) :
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
export class rawSndChannels
{
public:
    // src ports
    // Lane A, 37-bit word
    raw_channel< pay37St > outA;
    // Lane B, 1-bit word
    raw_channel< pay1St > outB;
    // Lane C, 130-bit struct word
    raw_channel< pay130St > outC;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > done;


    rawSndChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName)
    ,outB(("outB"+name).c_str(), srcName)
    ,outC(("outC"+name).c_str(), srcName)
    ,done(("done"+name).c_str(), srcName)
    {};
    void bind( rawSndBase *a, rawSndInverted *b)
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
