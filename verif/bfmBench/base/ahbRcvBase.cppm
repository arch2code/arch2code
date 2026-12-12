//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=ahbRcv --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "ahb_channel.h"
#include "push_ack_channel.h"

export module bfmBench_ahbRcv.base;
import bfmBench_ahb;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBench_ahb_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class ahbRcvBase : public virtual blockPortBase
{
public:
    virtual ~ahbRcvBase() = default;
    // src ports
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > done;

    // dst ports
    // uRelay->ahbLaneAIf: Lane A, 12-bit address and 32-bit data
    ahb_in< ahbLaneAAddrSt, ahbLaneADataSt > inA;
    // uRelay->ahbLaneBIf: Lane B, 16-bit address and 64-bit data
    ahb_in< ahbLaneBAddrSt, ahbLaneBDataSt > inB;


    ahbRcvBase(std::string name, const char * variant) :
        done("done")
        ,inA("inA")
        ,inB("inB")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        done->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        done->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
    };
};
export class ahbRcvInverted : public virtual blockPortBase
{
public:
    // src ports
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > done;

    // dst ports
    // uRelay->ahbLaneAIf: Lane A, 12-bit address and 32-bit data
    ahb_out< ahbLaneAAddrSt, ahbLaneADataSt > inA;
    // uRelay->ahbLaneBIf: Lane B, 16-bit address and 64-bit data
    ahb_out< ahbLaneBAddrSt, ahbLaneBDataSt > inB;


    ahbRcvInverted(std::string name) :
        done(("done"+name).c_str())
        ,inA(("inA"+name).c_str())
        ,inB(("inB"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        done->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        done->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
    };
};
export class ahbRcvChannels
{
public:
    // src ports
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > done;

    // dst ports
    // Lane A, 12-bit address and 32-bit data
    ahb_channel< ahbLaneAAddrSt, ahbLaneADataSt > inA;
    // Lane B, 16-bit address and 64-bit data
    ahb_channel< ahbLaneBAddrSt, ahbLaneBDataSt > inB;


    ahbRcvChannels(std::string name, std::string srcName) :
    done(("done"+name).c_str(), srcName)
    ,inA(("inA"+name).c_str(), srcName)
    ,inB(("inB"+name).c_str(), srcName)
    {};
    void bind( ahbRcvBase *a, ahbRcvInverted *b)
    {
        a->done( done );
        b->done( done );
        a->inA( inA );
        b->inA( inA );
        a->inB( inB );
        b->inB( inB );
    };
};

// GENERATED_CODE_END
