//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=apbRelay --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "apb_channel.h"

export module bfmBench_apbRelay.base;
import bfmBench_apb;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBench_apb_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class apbRelayBase : public virtual blockPortBase
{
public:
    virtual ~apbRelayBase() = default;
    // src ports
    // apbLaneAIf->uRcv: Lane A, 8-bit address and 32-bit data
    apb_out< apbAddr8St, apbData32St > outA;
    // apbLaneBIf->uRcv: Lane B, 12-bit address and 37-bit data
    apb_out< apbAddr12St, apbData37St > outB;

    // dst ports
    // uSnd->apbLaneAIf: Lane A, 8-bit address and 32-bit data
    apb_in< apbAddr8St, apbData32St > inA;
    // uSnd->apbLaneBIf: Lane B, 12-bit address and 37-bit data
    apb_in< apbAddr12St, apbData37St > inB;


    apbRelayBase(std::string name, const char * variant) :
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
export class apbRelayInverted : public virtual blockPortBase
{
public:
    // src ports
    // apbLaneAIf->uRcv: Lane A, 8-bit address and 32-bit data
    apb_in< apbAddr8St, apbData32St > outA;
    // apbLaneBIf->uRcv: Lane B, 12-bit address and 37-bit data
    apb_in< apbAddr12St, apbData37St > outB;

    // dst ports
    // uSnd->apbLaneAIf: Lane A, 8-bit address and 32-bit data
    apb_out< apbAddr8St, apbData32St > inA;
    // uSnd->apbLaneBIf: Lane B, 12-bit address and 37-bit data
    apb_out< apbAddr12St, apbData37St > inB;


    apbRelayInverted(std::string name) :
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
export class apbRelayChannels
{
public:
    // src ports
    // Lane A, 8-bit address and 32-bit data
    apb_channel< apbAddr8St, apbData32St > outA;
    // Lane B, 12-bit address and 37-bit data
    apb_channel< apbAddr12St, apbData37St > outB;

    // dst ports
    // Lane A, 8-bit address and 32-bit data
    apb_channel< apbAddr8St, apbData32St > inA;
    // Lane B, 12-bit address and 37-bit data
    apb_channel< apbAddr12St, apbData37St > inB;


    apbRelayChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName)
    ,outB(("outB"+name).c_str(), srcName)
    ,inA(("inA"+name).c_str(), srcName)
    ,inB(("inB"+name).c_str(), srcName)
    {};
    void bind( apbRelayBase *a, apbRelayInverted *b)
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
