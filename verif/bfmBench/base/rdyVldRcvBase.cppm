//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldRcv --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "push_ack_channel.h"
#include "rdy_vld_channel.h"

export module bfmBench_rdyVldRcv.base;
import bfmBench_bfmBenchTypes;
using namespace bfmBench_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class rdyVldRcvBase : public virtual blockPortBase
{
public:
    virtual ~rdyVldRcvBase() = default;
    // src ports
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > done;

    // dst ports
    // uRelay->rvPay1If: Lane A, 1-bit payload
    rdy_vld_in< pay1St > inA;
    // uRelay->rvPay37If: Lane B, 37-bit payload
    rdy_vld_in< pay37St > inB;
    // uRelay->rvPay130If: Lane C, 130-bit struct payload
    rdy_vld_in< pay130St > inC;
    // uRelay->rvPay37NbpIf: Lane N, 37-bit payload, valid only: the sender ignores rdy and every receiver holds it high
    rdy_vld_in< pay37St > inN;


    rdyVldRcvBase(std::string name, const char * variant) :
        done("done")
        ,inA("inA")
        ,inB("inB")
        ,inC("inC")
        ,inN("inN")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        done->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        inC->setTimed(nsec, mode);
        inN->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        done->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
        inC->setLogging(verbosity);
        inN->setLogging(verbosity);
    };
};
export class rdyVldRcvInverted : public virtual blockPortBase
{
public:
    // src ports
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > done;

    // dst ports
    // uRelay->rvPay1If: Lane A, 1-bit payload
    rdy_vld_out< pay1St > inA;
    // uRelay->rvPay37If: Lane B, 37-bit payload
    rdy_vld_out< pay37St > inB;
    // uRelay->rvPay130If: Lane C, 130-bit struct payload
    rdy_vld_out< pay130St > inC;
    // uRelay->rvPay37NbpIf: Lane N, 37-bit payload, valid only: the sender ignores rdy and every receiver holds it high
    rdy_vld_out< pay37St > inN;


    rdyVldRcvInverted(std::string name) :
        done(("done"+name).c_str())
        ,inA(("inA"+name).c_str())
        ,inB(("inB"+name).c_str())
        ,inC(("inC"+name).c_str())
        ,inN(("inN"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        done->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        inC->setTimed(nsec, mode);
        inN->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        done->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
        inC->setLogging(verbosity);
        inN->setLogging(verbosity);
    };
};
export class rdyVldRcvChannels
{
public:
    // src ports
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > done;

    // dst ports
    // Lane A, 1-bit payload
    rdy_vld_channel< pay1St > inA;
    // Lane B, 37-bit payload
    rdy_vld_channel< pay37St > inB;
    // Lane C, 130-bit struct payload
    rdy_vld_channel< pay130St > inC;
    // Lane N, 37-bit payload, valid only: the sender ignores rdy and every receiver holds it high
    rdy_vld_channel< pay37St > inN;


    rdyVldRcvChannels(std::string name, std::string srcName) :
    done(("done"+name).c_str(), srcName)
    ,inA(("inA"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,inB(("inB"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,inC(("inC"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,inN(("inN"+name).c_str(), srcName, BACKPRESSURE_NONE)
    {};
    void bind( rdyVldRcvBase *a, rdyVldRcvInverted *b)
    {
        a->done( done );
        b->done( done );
        a->inA( inA );
        b->inA( inA );
        a->inB( inB );
        b->inB( inB );
        a->inC( inC );
        b->inC( inC );
        a->inN( inN );
        b->inN( inN );
    };
};

// GENERATED_CODE_END
