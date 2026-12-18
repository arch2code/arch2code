//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axi4StreamSnd --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "axi4_stream_channel.h"
#include "push_ack_channel.h"

export module bfmBench_axi4StreamSnd.base;
import bfmBench_axi4Stream;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBench_axi4Stream_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class axi4StreamSndBase : public virtual blockPortBase
{
public:
    virtual ~axi4StreamSndBase() = default;
    // src ports
    // asData40If->uRelay: Lane A, 40-bit TDATA, TUSER unbound
    axi4_stream_out< asData40St, asIdSt, asDestSt > outA;
    // asData64UserIf->uRelay: Lane B, 64-bit TDATA, TUSER bound
    axi4_stream_out< pay64St, asIdSt, asDestSt, asUserSt > outB;
    // asData64NbpIf->uRelay: Lane N, 64-bit TDATA, valid only: the sender ignores TREADY and every receiver holds it high
    axi4_stream_out< pay64St, asIdSt, asDestSt > outN;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > done;


    axi4StreamSndBase(std::string name, const char * variant) :
        outA("outA")
        ,outB("outB")
        ,outN("outN")
        ,done("done")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        outN->setTimed(nsec, mode);
        done->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        outN->setLogging(verbosity);
        done->setLogging(verbosity);
    };
};
export class axi4StreamSndInverted : public virtual blockPortBase
{
public:
    // src ports
    // asData40If->uRelay: Lane A, 40-bit TDATA, TUSER unbound
    axi4_stream_in< asData40St, asIdSt, asDestSt > outA;
    // asData64UserIf->uRelay: Lane B, 64-bit TDATA, TUSER bound
    axi4_stream_in< pay64St, asIdSt, asDestSt, asUserSt > outB;
    // asData64NbpIf->uRelay: Lane N, 64-bit TDATA, valid only: the sender ignores TREADY and every receiver holds it high
    axi4_stream_in< pay64St, asIdSt, asDestSt > outN;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > done;


    axi4StreamSndInverted(std::string name) :
        outA(("outA"+name).c_str())
        ,outB(("outB"+name).c_str())
        ,outN(("outN"+name).c_str())
        ,done(("done"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        outN->setTimed(nsec, mode);
        done->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        outN->setLogging(verbosity);
        done->setLogging(verbosity);
    };
};
export class axi4StreamSndChannels
{
public:
    // src ports
    // Lane A, 40-bit TDATA, TUSER unbound
    axi4_stream_channel< asData40St, asIdSt, asDestSt > outA;
    // Lane B, 64-bit TDATA, TUSER bound
    axi4_stream_channel< pay64St, asIdSt, asDestSt, asUserSt > outB;
    // Lane N, 64-bit TDATA, valid only: the sender ignores TREADY and every receiver holds it high
    axi4_stream_channel< pay64St, asIdSt, asDestSt > outN;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > done;


    axi4StreamSndChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,outB(("outB"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,outN(("outN"+name).c_str(), srcName, BACKPRESSURE_NONE)
    ,done(("done"+name).c_str(), srcName)
    {};
    void bind( axi4StreamSndBase *a, axi4StreamSndInverted *b)
    {
        a->outA( outA );
        b->outA( outA );
        a->outB( outB );
        b->outB( outB );
        a->outN( outN );
        b->outN( outN );
        a->done( done );
        b->done( done );
    };
};

// GENERATED_CODE_END
