//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiReadSnd --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "axi_read_channel.h"
#include "push_ack_channel.h"

export module bfmBench_axiReadSnd.base;
import bfmBench_axiTypes;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBench_axiTypes_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class axiReadSndBase : public virtual blockPortBase
{
public:
    virtual ~axiReadSndBase() = default;
    // src ports
    // axiRdAIf->uRelay: Lane A, ID and USER unbound
    axi_read_out< axiAddrASt, axiDataASt > outA;
    // axiRdBIf->uRelay: Lane B, 2-bit ID, ARUSER and RUSER bound
    axi_read_out< axiAddrBSt, axiDataBSt, axiUser5St, axiUser3St, axiIdB2T, 2 > outB;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > done;


    axiReadSndBase(std::string name, const char * variant) :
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
export class axiReadSndInverted : public virtual blockPortBase
{
public:
    // src ports
    // axiRdAIf->uRelay: Lane A, ID and USER unbound
    axi_read_in< axiAddrASt, axiDataASt > outA;
    // axiRdBIf->uRelay: Lane B, 2-bit ID, ARUSER and RUSER bound
    axi_read_in< axiAddrBSt, axiDataBSt, axiUser5St, axiUser3St, axiIdB2T, 2 > outB;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > done;


    axiReadSndInverted(std::string name) :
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
export class axiReadSndChannels
{
public:
    // src ports
    // Lane A, ID and USER unbound
    axi_read_channel< axiAddrASt, axiDataASt > outA;
    // Lane B, 2-bit ID, ARUSER and RUSER bound
    axi_read_channel< axiAddrBSt, axiDataBSt, axiUser5St, axiUser3St, axiIdB2T, 2 > outB;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > done;


    axiReadSndChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName)
    ,outB(("outB"+name).c_str(), srcName)
    ,done(("done"+name).c_str(), srcName)
    {};
    void bind( axiReadSndBase *a, axiReadSndInverted *b)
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
