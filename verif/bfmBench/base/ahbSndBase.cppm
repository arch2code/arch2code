//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=ahbSnd --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "ahb_channel.h"
#include "push_ack_channel.h"

export module bfmBench_ahbSnd.base;
import bfmBench_ahb;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBench_ahb_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class ahbSndBase : public virtual blockPortBase
{
public:
    virtual ~ahbSndBase() = default;
    // src ports
    // ahbLaneAIf->uRelay: Lane A, 12-bit address and 32-bit data
    ahb_out< ahbLaneAAddrSt, ahbLaneADataSt > outA;
    // ahbLaneBIf->uRelay: Lane B, 16-bit address and 64-bit data
    ahb_out< ahbLaneBAddrSt, ahbLaneBDataSt > outB;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > done;


    ahbSndBase(std::string name, const char * variant) :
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
export class ahbSndInverted : public virtual blockPortBase
{
public:
    // src ports
    // ahbLaneAIf->uRelay: Lane A, 12-bit address and 32-bit data
    ahb_in< ahbLaneAAddrSt, ahbLaneADataSt > outA;
    // ahbLaneBIf->uRelay: Lane B, 16-bit address and 64-bit data
    ahb_in< ahbLaneBAddrSt, ahbLaneBDataSt > outB;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > done;


    ahbSndInverted(std::string name) :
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
export class ahbSndChannels
{
public:
    // src ports
    // Lane A, 12-bit address and 32-bit data
    ahb_channel< ahbLaneAAddrSt, ahbLaneADataSt > outA;
    // Lane B, 16-bit address and 64-bit data
    ahb_channel< ahbLaneBAddrSt, ahbLaneBDataSt > outB;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > done;


    ahbSndChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName)
    ,outB(("outB"+name).c_str(), srcName)
    ,done(("done"+name).c_str(), srcName)
    {};
    void bind( ahbSndBase *a, ahbSndInverted *b)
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
