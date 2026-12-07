//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiReadEnds --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "axi_read_channel.h"
#include "push_ack_channel.h"

export module bfmBench_axiReadEnds.base;
import bfmBench_axiTypes;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBench_axiTypes_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class axiReadEndsBase : public virtual blockPortBase
{
public:
    virtual ~axiReadEndsBase() = default;
    // src ports
    // axiRdAIf->uRelay2: Lane A, ID and USER unbound
    axi_read_out< axiAddrASt, axiDataASt > outA;
    // axiRdBIf->uRelay2: Lane B, 2-bit ID, ARUSER and RUSER bound
    axi_read_out< axiAddrBSt, axiDataBSt, axiUser5St, axiUser3St, axiIdB2T, 2 > outB;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > sndDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > rcvDone;

    // dst ports
    // uRelay2->axiRdAIf: Lane A, ID and USER unbound
    axi_read_in< axiAddrASt, axiDataASt > inA;
    // uRelay2->axiRdBIf: Lane B, 2-bit ID, ARUSER and RUSER bound
    axi_read_in< axiAddrBSt, axiDataBSt, axiUser5St, axiUser3St, axiIdB2T, 2 > inB;


    axiReadEndsBase(std::string name, const char * variant) :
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
export class axiReadEndsInverted : public virtual blockPortBase
{
public:
    // src ports
    // axiRdAIf->uRelay2: Lane A, ID and USER unbound
    axi_read_in< axiAddrASt, axiDataASt > outA;
    // axiRdBIf->uRelay2: Lane B, 2-bit ID, ARUSER and RUSER bound
    axi_read_in< axiAddrBSt, axiDataBSt, axiUser5St, axiUser3St, axiIdB2T, 2 > outB;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > sndDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > rcvDone;

    // dst ports
    // uRelay2->axiRdAIf: Lane A, ID and USER unbound
    axi_read_out< axiAddrASt, axiDataASt > inA;
    // uRelay2->axiRdBIf: Lane B, 2-bit ID, ARUSER and RUSER bound
    axi_read_out< axiAddrBSt, axiDataBSt, axiUser5St, axiUser3St, axiIdB2T, 2 > inB;


    axiReadEndsInverted(std::string name) :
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
export class axiReadEndsChannels
{
public:
    // src ports
    // Lane A, ID and USER unbound
    axi_read_channel< axiAddrASt, axiDataASt > outA;
    // Lane B, 2-bit ID, ARUSER and RUSER bound
    axi_read_channel< axiAddrBSt, axiDataBSt, axiUser5St, axiUser3St, axiIdB2T, 2 > outB;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > sndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > rcvDone;

    // dst ports
    // Lane A, ID and USER unbound
    axi_read_channel< axiAddrASt, axiDataASt > inA;
    // Lane B, 2-bit ID, ARUSER and RUSER bound
    axi_read_channel< axiAddrBSt, axiDataBSt, axiUser5St, axiUser3St, axiIdB2T, 2 > inB;


    axiReadEndsChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName)
    ,outB(("outB"+name).c_str(), srcName)
    ,sndDone(("sndDone"+name).c_str(), srcName)
    ,rcvDone(("rcvDone"+name).c_str(), srcName)
    ,inA(("inA"+name).c_str(), srcName)
    ,inB(("inB"+name).c_str(), srcName)
    {};
    void bind( axiReadEndsBase *a, axiReadEndsInverted *b)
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
