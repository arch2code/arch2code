//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=ahbRelay --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "ahb_channel.h"

export module bfmBench_ahbRelay.base;
import bfmBench_ahb;
using namespace bfmBench_ahb_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class ahbRelayBase : public virtual blockPortBase
{
public:
    virtual ~ahbRelayBase() = default;
    // src ports
    // ahbLaneAIf->uRcv: Lane A, 12-bit address and 32-bit data
    ahb_out< ahbLaneAAddrSt, ahbLaneADataSt > outA;
    // ahbLaneBIf->uRcv: Lane B, 16-bit address and 64-bit data
    ahb_out< ahbLaneBAddrSt, ahbLaneBDataSt > outB;

    // dst ports
    // uSnd->ahbLaneAIf: Lane A, 12-bit address and 32-bit data
    ahb_in< ahbLaneAAddrSt, ahbLaneADataSt > inA;
    // uSnd->ahbLaneBIf: Lane B, 16-bit address and 64-bit data
    ahb_in< ahbLaneBAddrSt, ahbLaneBDataSt > inB;


    ahbRelayBase(std::string name, const char * variant) :
        outA("outA")
        ,outB("outB")
        ,inA("inA")
        ,inB("inB")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
    };
};
export class ahbRelayInverted : public virtual blockPortBase
{
public:
    // src ports
    // ahbLaneAIf->uRcv: Lane A, 12-bit address and 32-bit data
    ahb_in< ahbLaneAAddrSt, ahbLaneADataSt > outA;
    // ahbLaneBIf->uRcv: Lane B, 16-bit address and 64-bit data
    ahb_in< ahbLaneBAddrSt, ahbLaneBDataSt > outB;

    // dst ports
    // uSnd->ahbLaneAIf: Lane A, 12-bit address and 32-bit data
    ahb_out< ahbLaneAAddrSt, ahbLaneADataSt > inA;
    // uSnd->ahbLaneBIf: Lane B, 16-bit address and 64-bit data
    ahb_out< ahbLaneBAddrSt, ahbLaneBDataSt > inB;


    ahbRelayInverted(std::string name) :
        outA(("outA"+name).c_str())
        ,outB(("outB"+name).c_str())
        ,inA(("inA"+name).c_str())
        ,inB(("inB"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
    };
};
export class ahbRelayChannels
{
public:
    // src ports
    // Lane A, 12-bit address and 32-bit data
    ahb_channel< ahbLaneAAddrSt, ahbLaneADataSt > outA;
    // Lane B, 16-bit address and 64-bit data
    ahb_channel< ahbLaneBAddrSt, ahbLaneBDataSt > outB;

    // dst ports
    // Lane A, 12-bit address and 32-bit data
    ahb_channel< ahbLaneAAddrSt, ahbLaneADataSt > inA;
    // Lane B, 16-bit address and 64-bit data
    ahb_channel< ahbLaneBAddrSt, ahbLaneBDataSt > inB;


    ahbRelayChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName)
    ,outB(("outB"+name).c_str(), srcName)
    ,inA(("inA"+name).c_str(), srcName)
    ,inB(("inB"+name).c_str(), srcName)
    {};
    void bind( ahbRelayBase *a, ahbRelayInverted *b)
    {
        a->outA( outA );
        b->outA( outA );
        a->outB( outB );
        b->outB( outB );
        a->inA( inA );
        b->inA( inA );
        a->inB( inB );
        b->inB( inB );
    };
};

// GENERATED_CODE_END
