//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiWriteRelay --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "axi_write_channel.h"

export module bfmBench_axiWriteRelay.base;
import bfmBench_axiTypes;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBench_axiTypes_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class axiWriteRelayBase : public virtual blockPortBase
{
public:
    virtual ~axiWriteRelayBase() = default;
    // src ports
    // axiWrAIf->uRcv: Lane A, ID and USER unbound
    axi_write_out< axiAddrASt, axiDataASt, axiStrbASt > outA;
    // axiWrBIf->uRcv: Lane B, 2-bit ID, AWUSER, WUSER and BUSER bound
    axi_write_out< axiAddrBSt, axiDataBSt, axiStrbBSt, axiUser5St, axiUser3St, axiUser3St, axiIdB2T, 2 > outB;

    // dst ports
    // uSnd->axiWrAIf: Lane A, ID and USER unbound
    axi_write_in< axiAddrASt, axiDataASt, axiStrbASt > inA;
    // uSnd->axiWrBIf: Lane B, 2-bit ID, AWUSER, WUSER and BUSER bound
    axi_write_in< axiAddrBSt, axiDataBSt, axiStrbBSt, axiUser5St, axiUser3St, axiUser3St, axiIdB2T, 2 > inB;


    axiWriteRelayBase(std::string name, const char * variant) :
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
export class axiWriteRelayInverted : public virtual blockPortBase
{
public:
    // src ports
    // axiWrAIf->uRcv: Lane A, ID and USER unbound
    axi_write_in< axiAddrASt, axiDataASt, axiStrbASt > outA;
    // axiWrBIf->uRcv: Lane B, 2-bit ID, AWUSER, WUSER and BUSER bound
    axi_write_in< axiAddrBSt, axiDataBSt, axiStrbBSt, axiUser5St, axiUser3St, axiUser3St, axiIdB2T, 2 > outB;

    // dst ports
    // uSnd->axiWrAIf: Lane A, ID and USER unbound
    axi_write_out< axiAddrASt, axiDataASt, axiStrbASt > inA;
    // uSnd->axiWrBIf: Lane B, 2-bit ID, AWUSER, WUSER and BUSER bound
    axi_write_out< axiAddrBSt, axiDataBSt, axiStrbBSt, axiUser5St, axiUser3St, axiUser3St, axiIdB2T, 2 > inB;


    axiWriteRelayInverted(std::string name) :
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
export class axiWriteRelayChannels
{
public:
    // src ports
    // Lane A, ID and USER unbound
    axi_write_channel< axiAddrASt, axiDataASt, axiStrbASt > outA;
    // Lane B, 2-bit ID, AWUSER, WUSER and BUSER bound
    axi_write_channel< axiAddrBSt, axiDataBSt, axiStrbBSt, axiUser5St, axiUser3St, axiUser3St, axiIdB2T, 2 > outB;

    // dst ports
    // Lane A, ID and USER unbound
    axi_write_channel< axiAddrASt, axiDataASt, axiStrbASt > inA;
    // Lane B, 2-bit ID, AWUSER, WUSER and BUSER bound
    axi_write_channel< axiAddrBSt, axiDataBSt, axiStrbBSt, axiUser5St, axiUser3St, axiUser3St, axiIdB2T, 2 > inB;


    axiWriteRelayChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName)
    ,outB(("outB"+name).c_str(), srcName)
    ,inA(("inA"+name).c_str(), srcName)
    ,inB(("inB"+name).c_str(), srcName)
    {};
    void bind( axiWriteRelayBase *a, axiWriteRelayInverted *b)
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
