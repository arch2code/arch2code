//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiReadRelay --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "axi_read_channel.h"

export module bfmBench_axiReadRelay.base;
import bfmBench_axiTypes;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBench_axiTypes_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class axiReadRelayBase : public virtual blockPortBase
{
public:
    virtual ~axiReadRelayBase() = default;
    // src ports
    // axiRdAIf->uRcv: Lane A, ID and USER unbound
    axi_read_out< axiAddrASt, axiDataASt > outA;
    // axiRdBIf->uRcv: Lane B, 2-bit ID, ARUSER and RUSER bound
    axi_read_out< axiAddrBSt, axiDataBSt, axiUser5St, axiUser3St, axiIdB2T, 2 > outB;

    // dst ports
    // uSnd->axiRdAIf: Lane A, ID and USER unbound
    axi_read_in< axiAddrASt, axiDataASt > inA;
    // uSnd->axiRdBIf: Lane B, 2-bit ID, ARUSER and RUSER bound
    axi_read_in< axiAddrBSt, axiDataBSt, axiUser5St, axiUser3St, axiIdB2T, 2 > inB;


    axiReadRelayBase(std::string name, const char * variant) :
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
export class axiReadRelayInverted : public virtual blockPortBase
{
public:
    // src ports
    // axiRdAIf->uRcv: Lane A, ID and USER unbound
    axi_read_in< axiAddrASt, axiDataASt > outA;
    // axiRdBIf->uRcv: Lane B, 2-bit ID, ARUSER and RUSER bound
    axi_read_in< axiAddrBSt, axiDataBSt, axiUser5St, axiUser3St, axiIdB2T, 2 > outB;

    // dst ports
    // uSnd->axiRdAIf: Lane A, ID and USER unbound
    axi_read_out< axiAddrASt, axiDataASt > inA;
    // uSnd->axiRdBIf: Lane B, 2-bit ID, ARUSER and RUSER bound
    axi_read_out< axiAddrBSt, axiDataBSt, axiUser5St, axiUser3St, axiIdB2T, 2 > inB;


    axiReadRelayInverted(std::string name) :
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
export class axiReadRelayChannels
{
public:
    // src ports
    // Lane A, ID and USER unbound
    axi_read_channel< axiAddrASt, axiDataASt > outA;
    // Lane B, 2-bit ID, ARUSER and RUSER bound
    axi_read_channel< axiAddrBSt, axiDataBSt, axiUser5St, axiUser3St, axiIdB2T, 2 > outB;

    // dst ports
    // Lane A, ID and USER unbound
    axi_read_channel< axiAddrASt, axiDataASt > inA;
    // Lane B, 2-bit ID, ARUSER and RUSER bound
    axi_read_channel< axiAddrBSt, axiDataBSt, axiUser5St, axiUser3St, axiIdB2T, 2 > inB;


    axiReadRelayChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName)
    ,outB(("outB"+name).c_str(), srcName)
    ,inA(("inA"+name).c_str(), srcName)
    ,inB(("inB"+name).c_str(), srcName)
    {};
    void bind( axiReadRelayBase *a, axiReadRelayInverted *b)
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
