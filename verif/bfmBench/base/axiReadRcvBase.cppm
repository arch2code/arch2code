//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiReadRcv --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "axi_read_channel.h"
#include "push_ack_channel.h"

export module bfmBench_axiReadRcv.base;
import bfmBench_axiTypes;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBench_axiTypes_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class axiReadRcvBase : public virtual blockPortBase
{
public:
    virtual ~axiReadRcvBase() = default;
    // src ports
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > done;

    // dst ports
    // uRelay->axiRdAIf: Lane A, ID and USER unbound
    axi_read_in< axiAddrASt, axiDataASt > inA;
    // uRelay->axiRdBIf: Lane B, 2-bit ID, ARUSER and RUSER bound
    axi_read_in< axiAddrBSt, axiDataBSt, axiUser5St, axiUser3St, axiIdB2T, 2 > inB;


    axiReadRcvBase(std::string name, const char * variant) :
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
export class axiReadRcvInverted : public virtual blockPortBase
{
public:
    // src ports
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > done;

    // dst ports
    // uRelay->axiRdAIf: Lane A, ID and USER unbound
    axi_read_out< axiAddrASt, axiDataASt > inA;
    // uRelay->axiRdBIf: Lane B, 2-bit ID, ARUSER and RUSER bound
    axi_read_out< axiAddrBSt, axiDataBSt, axiUser5St, axiUser3St, axiIdB2T, 2 > inB;


    axiReadRcvInverted(std::string name) :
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
export class axiReadRcvChannels
{
public:
    // src ports
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > done;

    // dst ports
    // Lane A, ID and USER unbound
    axi_read_channel< axiAddrASt, axiDataASt > inA;
    // Lane B, 2-bit ID, ARUSER and RUSER bound
    axi_read_channel< axiAddrBSt, axiDataBSt, axiUser5St, axiUser3St, axiIdB2T, 2 > inB;


    axiReadRcvChannels(std::string name, std::string srcName) :
    done(("done"+name).c_str(), srcName)
    ,inA(("inA"+name).c_str(), srcName)
    ,inB(("inB"+name).c_str(), srcName)
    {};
    void bind( axiReadRcvBase *a, axiReadRcvInverted *b)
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
