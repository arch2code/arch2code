//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axi4StreamEnds --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "axi4_stream_channel.h"
#include "push_ack_channel.h"

export module bfmBench_axi4StreamEnds.base;
import bfmBench_axi4Stream;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBench_axi4Stream_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class axi4StreamEndsBase : public virtual blockPortBase
{
public:
    virtual ~axi4StreamEndsBase() = default;
    // src ports
    // asData40If->uRelay2: Lane A, 40-bit TDATA, TUSER unbound
    axi4_stream_out< asData40St, asIdSt, asDestSt > outA;
    // asData64UserIf->uRelay2: Lane B, 64-bit TDATA, TUSER bound
    axi4_stream_out< pay64St, asIdSt, asDestSt, asUserSt > outB;
    // asData64NbpIf->uRelay2: Lane N, 64-bit TDATA, valid only: the sender ignores TREADY and every receiver holds it high
    axi4_stream_out< pay64St, asIdSt, asDestSt > outN;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > sndDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > rcvDone;

    // dst ports
    // uRelay2->asData40If: Lane A, 40-bit TDATA, TUSER unbound
    axi4_stream_in< asData40St, asIdSt, asDestSt > inA;
    // uRelay2->asData64UserIf: Lane B, 64-bit TDATA, TUSER bound
    axi4_stream_in< pay64St, asIdSt, asDestSt, asUserSt > inB;
    // uRelay2->asData64NbpIf: Lane N, 64-bit TDATA, valid only: the sender ignores TREADY and every receiver holds it high
    axi4_stream_in< pay64St, asIdSt, asDestSt > inN;


    axi4StreamEndsBase(std::string name, const char * variant) :
        outA("outA")
        ,outB("outB")
        ,outN("outN")
        ,sndDone("sndDone")
        ,rcvDone("rcvDone")
        ,inA("inA")
        ,inB("inB")
        ,inN("inN")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        outN->setTimed(nsec, mode);
        sndDone->setTimed(nsec, mode);
        rcvDone->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        inN->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        outN->setLogging(verbosity);
        sndDone->setLogging(verbosity);
        rcvDone->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
        inN->setLogging(verbosity);
    };
};
export class axi4StreamEndsInverted : public virtual blockPortBase
{
public:
    // src ports
    // asData40If->uRelay2: Lane A, 40-bit TDATA, TUSER unbound
    axi4_stream_in< asData40St, asIdSt, asDestSt > outA;
    // asData64UserIf->uRelay2: Lane B, 64-bit TDATA, TUSER bound
    axi4_stream_in< pay64St, asIdSt, asDestSt, asUserSt > outB;
    // asData64NbpIf->uRelay2: Lane N, 64-bit TDATA, valid only: the sender ignores TREADY and every receiver holds it high
    axi4_stream_in< pay64St, asIdSt, asDestSt > outN;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > sndDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > rcvDone;

    // dst ports
    // uRelay2->asData40If: Lane A, 40-bit TDATA, TUSER unbound
    axi4_stream_out< asData40St, asIdSt, asDestSt > inA;
    // uRelay2->asData64UserIf: Lane B, 64-bit TDATA, TUSER bound
    axi4_stream_out< pay64St, asIdSt, asDestSt, asUserSt > inB;
    // uRelay2->asData64NbpIf: Lane N, 64-bit TDATA, valid only: the sender ignores TREADY and every receiver holds it high
    axi4_stream_out< pay64St, asIdSt, asDestSt > inN;


    axi4StreamEndsInverted(std::string name) :
        outA(("outA"+name).c_str())
        ,outB(("outB"+name).c_str())
        ,outN(("outN"+name).c_str())
        ,sndDone(("sndDone"+name).c_str())
        ,rcvDone(("rcvDone"+name).c_str())
        ,inA(("inA"+name).c_str())
        ,inB(("inB"+name).c_str())
        ,inN(("inN"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        outN->setTimed(nsec, mode);
        sndDone->setTimed(nsec, mode);
        rcvDone->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        inN->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        outN->setLogging(verbosity);
        sndDone->setLogging(verbosity);
        rcvDone->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
        inN->setLogging(verbosity);
    };
};
export class axi4StreamEndsChannels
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
    push_ack_channel< doneSt > sndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > rcvDone;

    // dst ports
    // Lane A, 40-bit TDATA, TUSER unbound
    axi4_stream_channel< asData40St, asIdSt, asDestSt > inA;
    // Lane B, 64-bit TDATA, TUSER bound
    axi4_stream_channel< pay64St, asIdSt, asDestSt, asUserSt > inB;
    // Lane N, 64-bit TDATA, valid only: the sender ignores TREADY and every receiver holds it high
    axi4_stream_channel< pay64St, asIdSt, asDestSt > inN;


    axi4StreamEndsChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,outB(("outB"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,outN(("outN"+name).c_str(), srcName, BACKPRESSURE_NONE)
    ,sndDone(("sndDone"+name).c_str(), srcName)
    ,rcvDone(("rcvDone"+name).c_str(), srcName)
    ,inA(("inA"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,inB(("inB"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,inN(("inN"+name).c_str(), srcName, BACKPRESSURE_NONE)
    {};
    void bind( axi4StreamEndsBase *a, axi4StreamEndsInverted *b)
    {
        a->outA( outA );
        b->outA( outA );
        a->outB( outB );
        b->outB( outB );
        a->outN( outN );
        b->outN( outN );
        a->sndDone( sndDone );
        b->sndDone( sndDone );
        a->rcvDone( rcvDone );
        b->rcvDone( rcvDone );
        a->inA( inA );
        b->inA( inA );
        a->inB( inB );
        b->inB( inB );
        a->inN( inN );
        b->inN( inN );
    };
};

// GENERATED_CODE_END
