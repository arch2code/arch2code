//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiWriteRcv --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "axi_write_channel.h"
#include "push_ack_channel.h"

export module bfmBench_axiWriteRcv.base;
import bfmBench_axiTypes;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBench_axiTypes_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class axiWriteRcvBase : public virtual blockPortBase
{
public:
    virtual ~axiWriteRcvBase() = default;
    // src ports
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > done;

    // dst ports
    // uRelay->axiWrAIf: Lane A, ID and USER unbound
    axi_write_in< axiAddrASt, axiDataASt, axiStrbASt > inA;
    // uRelay->axiWrBIf: Lane B, 2-bit ID, AWUSER, WUSER and BUSER bound
    axi_write_in< axiAddrBSt, axiDataBSt, axiStrbBSt, axiUser5St, axiUser3St, axiUser3St, axiIdB2T, 2 > inB;


    axiWriteRcvBase(std::string name, const char * variant) :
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
export class axiWriteRcvInverted : public virtual blockPortBase
{
public:
    // src ports
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > done;

    // dst ports
    // uRelay->axiWrAIf: Lane A, ID and USER unbound
    axi_write_out< axiAddrASt, axiDataASt, axiStrbASt > inA;
    // uRelay->axiWrBIf: Lane B, 2-bit ID, AWUSER, WUSER and BUSER bound
    axi_write_out< axiAddrBSt, axiDataBSt, axiStrbBSt, axiUser5St, axiUser3St, axiUser3St, axiIdB2T, 2 > inB;


    axiWriteRcvInverted(std::string name) :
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
export class axiWriteRcvChannels
{
public:
    // src ports
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > done;

    // dst ports
    // Lane A, ID and USER unbound
    axi_write_channel< axiAddrASt, axiDataASt, axiStrbASt > inA;
    // Lane B, 2-bit ID, AWUSER, WUSER and BUSER bound
    axi_write_channel< axiAddrBSt, axiDataBSt, axiStrbBSt, axiUser5St, axiUser3St, axiUser3St, axiIdB2T, 2 > inB;


    axiWriteRcvChannels(std::string name, std::string srcName) :
    done(("done"+name).c_str(), srcName)
    ,inA(("inA"+name).c_str(), srcName)
    ,inB(("inB"+name).c_str(), srcName)
    {};
    void bind( axiWriteRcvBase *a, axiWriteRcvInverted *b)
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
