//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldClk2Snd --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "push_ack_channel.h"
#include "rdy_vld_channel.h"

export module bfmBench_rdyVldClk2Snd.base;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class rdyVldClk2SndBase : public virtual blockPortBase
{
public:
    virtual ~rdyVldClk2SndBase() = default;
    // src ports
    // rvPay1If->uRelay: Lane A, 1-bit payload
    rdy_vld_out< pay1St > outA;
    // rvPay37If->uRelay: Lane B, 37-bit payload
    rdy_vld_out< pay37St > outB;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > done;


    rdyVldClk2SndBase(std::string name, const char * variant) :
        outA("outA")
        ,outB("outB")
        ,done("done")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        done->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        done->setLogging(verbosity);
    };
};
export class rdyVldClk2SndInverted : public virtual blockPortBase
{
public:
    // src ports
    // rvPay1If->uRelay: Lane A, 1-bit payload
    rdy_vld_in< pay1St > outA;
    // rvPay37If->uRelay: Lane B, 37-bit payload
    rdy_vld_in< pay37St > outB;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > done;


    rdyVldClk2SndInverted(std::string name) :
        outA(("outA"+name).c_str())
        ,outB(("outB"+name).c_str())
        ,done(("done"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        done->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        done->setLogging(verbosity);
    };
};
export class rdyVldClk2SndChannels
{
public:
    // src ports
    // Lane A, 1-bit payload
    rdy_vld_channel< pay1St > outA;
    // Lane B, 37-bit payload
    rdy_vld_channel< pay37St > outB;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > done;


    rdyVldClk2SndChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,outB(("outB"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,done(("done"+name).c_str(), srcName)
    {};
    void bind( rdyVldClk2SndBase *a, rdyVldClk2SndInverted *b)
    {
        a->outA( outA );
        b->outA( outA );
        a->outB( outB );
        b->outB( outB );
        a->done( done );
        b->done( done );
    };
};

// GENERATED_CODE_END
