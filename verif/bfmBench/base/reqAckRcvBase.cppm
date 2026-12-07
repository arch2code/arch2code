//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=reqAckRcv --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "push_ack_channel.h"
#include "req_ack_channel.h"

export module bfmBench_reqAckRcv.base;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class reqAckRcvBase : public virtual blockPortBase
{
public:
    virtual ~reqAckRcvBase() = default;
    // src ports
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > done;

    // dst ports
    // uRelay->raPay1If: Lane A, 1-bit request and response
    req_ack_in< pay1St, pay1St > inA;
    // uRelay->raPay37If: Lane B, 37-bit request and response
    req_ack_in< pay37St, pay37St > inB;
    // uRelay->raPay130If: Lane C, 130-bit struct request and response
    req_ack_in< pay130St, pay130St > inC;


    reqAckRcvBase(std::string name, const char * variant) :
        done("done")
        ,inA("inA")
        ,inB("inB")
        ,inC("inC")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        done->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        inC->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        done->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
        inC->setLogging(verbosity);
    };
};
export class reqAckRcvInverted : public virtual blockPortBase
{
public:
    // src ports
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > done;

    // dst ports
    // uRelay->raPay1If: Lane A, 1-bit request and response
    req_ack_out< pay1St, pay1St > inA;
    // uRelay->raPay37If: Lane B, 37-bit request and response
    req_ack_out< pay37St, pay37St > inB;
    // uRelay->raPay130If: Lane C, 130-bit struct request and response
    req_ack_out< pay130St, pay130St > inC;


    reqAckRcvInverted(std::string name) :
        done(("done"+name).c_str())
        ,inA(("inA"+name).c_str())
        ,inB(("inB"+name).c_str())
        ,inC(("inC"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        done->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        inC->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        done->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
        inC->setLogging(verbosity);
    };
};
export class reqAckRcvChannels
{
public:
    // src ports
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > done;

    // dst ports
    // Lane A, 1-bit request and response
    req_ack_channel< pay1St, pay1St > inA;
    // Lane B, 37-bit request and response
    req_ack_channel< pay37St, pay37St > inB;
    // Lane C, 130-bit struct request and response
    req_ack_channel< pay130St, pay130St > inC;


    reqAckRcvChannels(std::string name, std::string srcName) :
    done(("done"+name).c_str(), srcName)
    ,inA(("inA"+name).c_str(), srcName)
    ,inB(("inB"+name).c_str(), srcName)
    ,inC(("inC"+name).c_str(), srcName)
    {};
    void bind( reqAckRcvBase *a, reqAckRcvInverted *b)
    {
        a->done( done );
        b->done( done );
        a->inA( inA );
        b->inA( inA );
        a->inB( inB );
        b->inB( inB );
        a->inC( inC );
        b->inC( inC );
    };
};

// GENERATED_CODE_END
