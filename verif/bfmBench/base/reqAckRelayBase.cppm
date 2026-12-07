//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=reqAckRelay --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "req_ack_channel.h"

export module bfmBench_reqAckRelay.base;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class reqAckRelayBase : public virtual blockPortBase
{
public:
    virtual ~reqAckRelayBase() = default;
    // src ports
    // raPay1If->uRcv: Lane A, 1-bit request and response
    req_ack_out< pay1St, pay1St > outA;
    // raPay37If->uRcv: Lane B, 37-bit request and response
    req_ack_out< pay37St, pay37St > outB;
    // raPay130If->uRcv: Lane C, 130-bit struct request and response
    req_ack_out< pay130St, pay130St > outC;

    // dst ports
    // uSnd->raPay1If: Lane A, 1-bit request and response
    req_ack_in< pay1St, pay1St > inA;
    // uSnd->raPay37If: Lane B, 37-bit request and response
    req_ack_in< pay37St, pay37St > inB;
    // uSnd->raPay130If: Lane C, 130-bit struct request and response
    req_ack_in< pay130St, pay130St > inC;


    reqAckRelayBase(std::string name, const char * variant) :
        outA("outA")
        ,outB("outB")
        ,outC("outC")
        ,inA("inA")
        ,inB("inB")
        ,inC("inC")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        outC->setTimed(nsec, mode);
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
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
        inC->setLogging(verbosity);
    };
};
export class reqAckRelayInverted : public virtual blockPortBase
{
public:
    // src ports
    // raPay1If->uRcv: Lane A, 1-bit request and response
    req_ack_in< pay1St, pay1St > outA;
    // raPay37If->uRcv: Lane B, 37-bit request and response
    req_ack_in< pay37St, pay37St > outB;
    // raPay130If->uRcv: Lane C, 130-bit struct request and response
    req_ack_in< pay130St, pay130St > outC;

    // dst ports
    // uSnd->raPay1If: Lane A, 1-bit request and response
    req_ack_out< pay1St, pay1St > inA;
    // uSnd->raPay37If: Lane B, 37-bit request and response
    req_ack_out< pay37St, pay37St > inB;
    // uSnd->raPay130If: Lane C, 130-bit struct request and response
    req_ack_out< pay130St, pay130St > inC;


    reqAckRelayInverted(std::string name) :
        outA(("outA"+name).c_str())
        ,outB(("outB"+name).c_str())
        ,outC(("outC"+name).c_str())
        ,inA(("inA"+name).c_str())
        ,inB(("inB"+name).c_str())
        ,inC(("inC"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        outC->setTimed(nsec, mode);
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
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
        inC->setLogging(verbosity);
    };
};
export class reqAckRelayChannels
{
public:
    // src ports
    // Lane A, 1-bit request and response
    req_ack_channel< pay1St, pay1St > outA;
    // Lane B, 37-bit request and response
    req_ack_channel< pay37St, pay37St > outB;
    // Lane C, 130-bit struct request and response
    req_ack_channel< pay130St, pay130St > outC;

    // dst ports
    // Lane A, 1-bit request and response
    req_ack_channel< pay1St, pay1St > inA;
    // Lane B, 37-bit request and response
    req_ack_channel< pay37St, pay37St > inB;
    // Lane C, 130-bit struct request and response
    req_ack_channel< pay130St, pay130St > inC;


    reqAckRelayChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName)
    ,outB(("outB"+name).c_str(), srcName)
    ,outC(("outC"+name).c_str(), srcName)
    ,inA(("inA"+name).c_str(), srcName)
    ,inB(("inB"+name).c_str(), srcName)
    ,inC(("inC"+name).c_str(), srcName)
    {};
    void bind( reqAckRelayBase *a, reqAckRelayInverted *b)
    {
        a->outA( outA );
        b->outA( outA );
        a->outB( outB );
        b->outB( outB );
        a->outC( outC );
        b->outC( outC );
        a->inA( inA );
        b->inA( inA );
        a->inB( inB );
        b->inB( inB );
        a->inC( inC );
        b->inC( inC );
    };
};

// GENERATED_CODE_END
