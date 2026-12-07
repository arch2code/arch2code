//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axi4StreamRcv --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "axi4_stream_channel.h"
#include "push_ack_channel.h"

export module bfmBench_axi4StreamRcv.base;
import bfmBench_axi4Stream;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBench_axi4Stream_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class axi4StreamRcvBase : public virtual blockPortBase
{
public:
    virtual ~axi4StreamRcvBase() = default;
    // src ports
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > done;

    // dst ports
    // uRelay->asData40If: Lane A, 40-bit TDATA, TUSER unbound
    axi4_stream_in< asData40St, asIdSt, asDestSt > inA;
    // uRelay->asData64UserIf: Lane B, 64-bit TDATA, TUSER bound
    axi4_stream_in< pay64St, asIdSt, asDestSt, asUserSt > inB;
    // uRelay->asData64NbpIf: Lane N, 64-bit TDATA, valid only: the sender ignores TREADY and every receiver holds it high
    axi4_stream_in< pay64St, asIdSt, asDestSt > inN;


    axi4StreamRcvBase(std::string name, const char * variant) :
        done("done")
        ,inA("inA")
        ,inB("inB")
        ,inN("inN")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        done->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        inN->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        done->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
        inN->setLogging(verbosity);
    };
};
export class axi4StreamRcvInverted : public virtual blockPortBase
{
public:
    // src ports
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > done;

    // dst ports
    // uRelay->asData40If: Lane A, 40-bit TDATA, TUSER unbound
    axi4_stream_out< asData40St, asIdSt, asDestSt > inA;
    // uRelay->asData64UserIf: Lane B, 64-bit TDATA, TUSER bound
    axi4_stream_out< pay64St, asIdSt, asDestSt, asUserSt > inB;
    // uRelay->asData64NbpIf: Lane N, 64-bit TDATA, valid only: the sender ignores TREADY and every receiver holds it high
    axi4_stream_out< pay64St, asIdSt, asDestSt > inN;


    axi4StreamRcvInverted(std::string name) :
        done(("done"+name).c_str())
        ,inA(("inA"+name).c_str())
        ,inB(("inB"+name).c_str())
        ,inN(("inN"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        done->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        inN->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        done->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
        inN->setLogging(verbosity);
    };
};
export class axi4StreamRcvChannels
{
public:
    // src ports
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > done;

    // dst ports
    // Lane A, 40-bit TDATA, TUSER unbound
    axi4_stream_channel< asData40St, asIdSt, asDestSt > inA;
    // Lane B, 64-bit TDATA, TUSER bound
    axi4_stream_channel< pay64St, asIdSt, asDestSt, asUserSt > inB;
    // Lane N, 64-bit TDATA, valid only: the sender ignores TREADY and every receiver holds it high
    axi4_stream_channel< pay64St, asIdSt, asDestSt > inN;


    axi4StreamRcvChannels(std::string name, std::string srcName) :
    done(("done"+name).c_str(), srcName)
    ,inA(("inA"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,inB(("inB"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,inN(("inN"+name).c_str(), srcName, BACKPRESSURE_NONE)
    {};
    void bind( axi4StreamRcvBase *a, axi4StreamRcvInverted *b)
    {
        a->done( done );
        b->done( done );
        a->inA( inA );
        b->inA( inA );
        a->inB( inB );
        b->inB( inB );
        a->inN( inN );
        b->inN( inN );
    };
};

// GENERATED_CODE_END
