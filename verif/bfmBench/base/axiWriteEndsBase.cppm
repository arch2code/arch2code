//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiWriteEnds --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "axi_write_channel.h"
#include "push_ack_channel.h"

export module bfmBench_axiWriteEnds.base;
import bfmBench_axiTypes;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBench_axiTypes_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class axiWriteEndsBase : public virtual blockPortBase
{
public:
    virtual ~axiWriteEndsBase() = default;
    // src ports
    // axiWrAIf->uRelay2: Lane A, ID and USER unbound
    axi_write_out< axiAddrASt, axiDataASt, axiStrbASt > outA;
    // axiWrBIf->uRelay2: Lane B, 2-bit ID, AWUSER, WUSER and BUSER bound
    axi_write_out< axiAddrBSt, axiDataBSt, axiStrbBSt, axiUser5St, axiUser3St, axiUser3St, axiIdB2T, 2 > outB;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > sndDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > rcvDone;

    // dst ports
    // uRelay2->axiWrAIf: Lane A, ID and USER unbound
    axi_write_in< axiAddrASt, axiDataASt, axiStrbASt > inA;
    // uRelay2->axiWrBIf: Lane B, 2-bit ID, AWUSER, WUSER and BUSER bound
    axi_write_in< axiAddrBSt, axiDataBSt, axiStrbBSt, axiUser5St, axiUser3St, axiUser3St, axiIdB2T, 2 > inB;


    axiWriteEndsBase(std::string name, const char * variant) :
        outA("outA")
        ,outB("outB")
        ,sndDone("sndDone")
        ,rcvDone("rcvDone")
        ,inA("inA")
        ,inB("inB")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        sndDone->setTimed(nsec, mode);
        rcvDone->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        sndDone->setLogging(verbosity);
        rcvDone->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
    };
};
export class axiWriteEndsInverted : public virtual blockPortBase
{
public:
    // src ports
    // axiWrAIf->uRelay2: Lane A, ID and USER unbound
    axi_write_in< axiAddrASt, axiDataASt, axiStrbASt > outA;
    // axiWrBIf->uRelay2: Lane B, 2-bit ID, AWUSER, WUSER and BUSER bound
    axi_write_in< axiAddrBSt, axiDataBSt, axiStrbBSt, axiUser5St, axiUser3St, axiUser3St, axiIdB2T, 2 > outB;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > sndDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > rcvDone;

    // dst ports
    // uRelay2->axiWrAIf: Lane A, ID and USER unbound
    axi_write_out< axiAddrASt, axiDataASt, axiStrbASt > inA;
    // uRelay2->axiWrBIf: Lane B, 2-bit ID, AWUSER, WUSER and BUSER bound
    axi_write_out< axiAddrBSt, axiDataBSt, axiStrbBSt, axiUser5St, axiUser3St, axiUser3St, axiIdB2T, 2 > inB;


    axiWriteEndsInverted(std::string name) :
        outA(("outA"+name).c_str())
        ,outB(("outB"+name).c_str())
        ,sndDone(("sndDone"+name).c_str())
        ,rcvDone(("rcvDone"+name).c_str())
        ,inA(("inA"+name).c_str())
        ,inB(("inB"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        sndDone->setTimed(nsec, mode);
        rcvDone->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        sndDone->setLogging(verbosity);
        rcvDone->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
    };
};
export class axiWriteEndsChannels
{
public:
    // src ports
    // Lane A, ID and USER unbound
    axi_write_channel< axiAddrASt, axiDataASt, axiStrbASt > outA;
    // Lane B, 2-bit ID, AWUSER, WUSER and BUSER bound
    axi_write_channel< axiAddrBSt, axiDataBSt, axiStrbBSt, axiUser5St, axiUser3St, axiUser3St, axiIdB2T, 2 > outB;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > sndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > rcvDone;

    // dst ports
    // Lane A, ID and USER unbound
    axi_write_channel< axiAddrASt, axiDataASt, axiStrbASt > inA;
    // Lane B, 2-bit ID, AWUSER, WUSER and BUSER bound
    axi_write_channel< axiAddrBSt, axiDataBSt, axiStrbBSt, axiUser5St, axiUser3St, axiUser3St, axiIdB2T, 2 > inB;


    axiWriteEndsChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName)
    ,outB(("outB"+name).c_str(), srcName)
    ,sndDone(("sndDone"+name).c_str(), srcName)
    ,rcvDone(("rcvDone"+name).c_str(), srcName)
    ,inA(("inA"+name).c_str(), srcName)
    ,inB(("inB"+name).c_str(), srcName)
    {};
    void bind( axiWriteEndsBase *a, axiWriteEndsInverted *b)
    {
        a->outA( outA );
        b->outA( outA );
        a->outB( outB );
        b->outB( outB );
        a->sndDone( sndDone );
        b->sndDone( sndDone );
        a->rcvDone( rcvDone );
        b->rcvDone( rcvDone );
        a->inA( inA );
        b->inA( inA );
        a->inB( inB );
        b->inB( inB );
    };
};

// GENERATED_CODE_END
