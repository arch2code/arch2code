//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=reqAckEnds --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "push_ack_channel.h"
#include "req_ack_channel.h"

export module bfmBench_reqAckEnds.base;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class reqAckEndsBase : public virtual blockPortBase
{
public:
    virtual ~reqAckEndsBase() = default;
    // src ports
    // raPay1If->uRelay2: Lane A, 1-bit request and response
    req_ack_out< pay1St, pay1St > outA;
    // raPay37If->uRelay2: Lane B, 37-bit request and response
    req_ack_out< pay37St, pay37St > outB;
    // raPay130If->uRelay2: Lane C, 130-bit struct request and response
    req_ack_out< pay130St, pay130St > outC;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > sndDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > rcvDone;

    // dst ports
    // uRelay2->raPay1If: Lane A, 1-bit request and response
    req_ack_in< pay1St, pay1St > inA;
    // uRelay2->raPay37If: Lane B, 37-bit request and response
    req_ack_in< pay37St, pay37St > inB;
    // uRelay2->raPay130If: Lane C, 130-bit struct request and response
    req_ack_in< pay130St, pay130St > inC;


    reqAckEndsBase(std::string name, const char * variant) :
        outA("outA")
        ,outB("outB")
        ,outC("outC")
        ,sndDone("sndDone")
        ,rcvDone("rcvDone")
        ,inA("inA")
        ,inB("inB")
        ,inC("inC")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        outC->setTimed(nsec, mode);
        sndDone->setTimed(nsec, mode);
        rcvDone->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        inC->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        outC->setLogging(verbosity);
        sndDone->setLogging(verbosity);
        rcvDone->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
        inC->setLogging(verbosity);
    };
};
export class reqAckEndsInverted : public virtual blockPortBase
{
public:
    // src ports
    // raPay1If->uRelay2: Lane A, 1-bit request and response
    req_ack_in< pay1St, pay1St > outA;
    // raPay37If->uRelay2: Lane B, 37-bit request and response
    req_ack_in< pay37St, pay37St > outB;
    // raPay130If->uRelay2: Lane C, 130-bit struct request and response
    req_ack_in< pay130St, pay130St > outC;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > sndDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > rcvDone;

    // dst ports
    // uRelay2->raPay1If: Lane A, 1-bit request and response
    req_ack_out< pay1St, pay1St > inA;
    // uRelay2->raPay37If: Lane B, 37-bit request and response
    req_ack_out< pay37St, pay37St > inB;
    // uRelay2->raPay130If: Lane C, 130-bit struct request and response
    req_ack_out< pay130St, pay130St > inC;


    reqAckEndsInverted(std::string name) :
        outA(("outA"+name).c_str())
        ,outB(("outB"+name).c_str())
        ,outC(("outC"+name).c_str())
        ,sndDone(("sndDone"+name).c_str())
        ,rcvDone(("rcvDone"+name).c_str())
        ,inA(("inA"+name).c_str())
        ,inB(("inB"+name).c_str())
        ,inC(("inC"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        outC->setTimed(nsec, mode);
        sndDone->setTimed(nsec, mode);
        rcvDone->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        inC->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        outC->setLogging(verbosity);
        sndDone->setLogging(verbosity);
        rcvDone->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
        inC->setLogging(verbosity);
    };
};
export class reqAckEndsChannels
{
public:
    // src ports
    // Lane A, 1-bit request and response
    req_ack_channel< pay1St, pay1St > outA;
    // Lane B, 37-bit request and response
    req_ack_channel< pay37St, pay37St > outB;
    // Lane C, 130-bit struct request and response
    req_ack_channel< pay130St, pay130St > outC;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > sndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > rcvDone;

    // dst ports
    // Lane A, 1-bit request and response
    req_ack_channel< pay1St, pay1St > inA;
    // Lane B, 37-bit request and response
    req_ack_channel< pay37St, pay37St > inB;
    // Lane C, 130-bit struct request and response
    req_ack_channel< pay130St, pay130St > inC;


    reqAckEndsChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName)
    ,outB(("outB"+name).c_str(), srcName)
    ,outC(("outC"+name).c_str(), srcName)
    ,sndDone(("sndDone"+name).c_str(), srcName)
    ,rcvDone(("rcvDone"+name).c_str(), srcName)
    ,inA(("inA"+name).c_str(), srcName)
    ,inB(("inB"+name).c_str(), srcName)
    ,inC(("inC"+name).c_str(), srcName)
    {};
    void bind( reqAckEndsBase *a, reqAckEndsInverted *b)
    {
        a->outA( outA );
        b->outA( outA );
        a->outB( outB );
        b->outB( outB );
        a->outC( outC );
        b->outC( outC );
        a->sndDone( sndDone );
        b->sndDone( sndDone );
        a->rcvDone( rcvDone );
        b->rcvDone( rcvDone );
        a->inA( inA );
        b->inA( inA );
        a->inB( inB );
        b->inB( inB );
        a->inC( inC );
        b->inC( inC );
    };
};

// GENERATED_CODE_END
