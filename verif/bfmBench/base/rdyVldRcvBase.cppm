//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldRcv --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "push_ack_channel.h"
#include "rdy_vld_channel.h"

export module bfmBench_rdyVldRcv.base;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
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
    // uRelay->rvPay64Mc1If: Lane M1, 64-bit beats in fixed 1-beat bursts
    rdy_vld_in< pay64St > inM1;
    // uRelay->rvPay64Mc2If: Lane M2, 64-bit beats in fixed 2-beat bursts; the channel adds a beat less one byte to the size
    rdy_vld_in< pay64St > inM2;
    // uRelay->rvPay64Mc4If: Lane M4, 64-bit beats in fixed 4-beat bursts; the channel adds a beat less one byte to the size
    rdy_vld_in< pay64St > inM4;


    rdyVldRcvBase(std::string name, const char * variant) :
        done("done")
        ,inA("inA")
        ,inB("inB")
        ,inC("inC")
        ,inN("inN")
        ,inM1("inM1")
        ,inM2("inM2")
        ,inM4("inM4")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        done->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        inC->setTimed(nsec, mode);
        inN->setTimed(nsec, mode);
        inM1->setTimed(nsec, mode);
        inM2->setTimed(nsec, mode);
        inM4->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        done->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
        inC->setLogging(verbosity);
        inN->setLogging(verbosity);
        inM1->setLogging(verbosity);
        inM2->setLogging(verbosity);
        inM4->setLogging(verbosity);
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
    // uRelay->rvPay64Mc1If: Lane M1, 64-bit beats in fixed 1-beat bursts
    rdy_vld_out< pay64St > inM1;
    // uRelay->rvPay64Mc2If: Lane M2, 64-bit beats in fixed 2-beat bursts; the channel adds a beat less one byte to the size
    rdy_vld_out< pay64St > inM2;
    // uRelay->rvPay64Mc4If: Lane M4, 64-bit beats in fixed 4-beat bursts; the channel adds a beat less one byte to the size
    rdy_vld_out< pay64St > inM4;


    rdyVldRcvInverted(std::string name) :
        done(("done"+name).c_str())
        ,inA(("inA"+name).c_str())
        ,inB(("inB"+name).c_str())
        ,inC(("inC"+name).c_str())
        ,inN(("inN"+name).c_str())
        ,inM1(("inM1"+name).c_str())
        ,inM2(("inM2"+name).c_str())
        ,inM4(("inM4"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        done->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        inC->setTimed(nsec, mode);
        inN->setTimed(nsec, mode);
        inM1->setTimed(nsec, mode);
        inM2->setTimed(nsec, mode);
        inM4->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        done->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
        inC->setLogging(verbosity);
        inN->setLogging(verbosity);
        inM1->setLogging(verbosity);
        inM2->setLogging(verbosity);
        inM4->setLogging(verbosity);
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
    // Lane M1, 64-bit beats in fixed 1-beat bursts
    rdy_vld_channel< pay64St > inM1;
    // Lane M2, 64-bit beats in fixed 2-beat bursts; the channel adds a beat less one byte to the size
    rdy_vld_channel< pay64St > inM2;
    // Lane M4, 64-bit beats in fixed 4-beat bursts; the channel adds a beat less one byte to the size
    rdy_vld_channel< pay64St > inM4;


    rdyVldRcvChannels(std::string name, std::string srcName) :
    done(("done"+name).c_str(), srcName)
    ,inA(("inA"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,inB(("inB"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,inC(("inC"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,inN(("inN"+name).c_str(), srcName, BACKPRESSURE_NONE)
    ,inM1(("inM1"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "fixed_size", 1, "")
    ,inM2(("inM2"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "fixed_size", 9, "")
    ,inM4(("inM4"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "fixed_size", 25, "")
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
        a->inM1( inM1 );
        b->inM1( inM1 );
        a->inM2( inM2 );
        b->inM2( inM2 );
        a->inM4( inM4 );
        b->inM4( inM4 );
    };
};

// GENERATED_CODE_END
