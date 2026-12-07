//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldSnd --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "push_ack_channel.h"
#include "rdy_vld_channel.h"

export module bfmBench_rdyVldSnd.base;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class rdyVldSndBase : public virtual blockPortBase
{
public:
    virtual ~rdyVldSndBase() = default;
    // src ports
    // rvPay1If->uRelay: Lane A, 1-bit payload
    rdy_vld_out< pay1St > outA;
    // rvPay37If->uRelay: Lane B, 37-bit payload
    rdy_vld_out< pay37St > outB;
    // rvPay130If->uRelay: Lane C, 130-bit struct payload
    rdy_vld_out< pay130St > outC;
    // rvPay37NbpIf->uRelay: Lane N, 37-bit payload, valid only: the sender ignores rdy and every receiver holds it high
    rdy_vld_out< pay37St > outN;
    // rvPay64Mc1If->uRelay: Lane M1, 64-bit beats in fixed 1-beat bursts
    rdy_vld_out< pay64St > outM1;
    // rvPay64Mc2If->uRelay: Lane M2, 64-bit beats in fixed 2-beat bursts; the channel adds a beat less one byte to the size
    rdy_vld_out< pay64St > outM2;
    // rvPay64Mc4If->uRelay: Lane M4, 64-bit beats in fixed 4-beat bursts; the channel adds a beat less one byte to the size
    rdy_vld_out< pay64St > outM4;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > done;


    rdyVldSndBase(std::string name, const char * variant) :
        outA("outA")
        ,outB("outB")
        ,outC("outC")
        ,outN("outN")
        ,outM1("outM1")
        ,outM2("outM2")
        ,outM4("outM4")
        ,done("done")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        outC->setTimed(nsec, mode);
        outN->setTimed(nsec, mode);
        outM1->setTimed(nsec, mode);
        outM2->setTimed(nsec, mode);
        outM4->setTimed(nsec, mode);
        done->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        outC->setLogging(verbosity);
        outN->setLogging(verbosity);
        outM1->setLogging(verbosity);
        outM2->setLogging(verbosity);
        outM4->setLogging(verbosity);
        done->setLogging(verbosity);
    };
};
export class rdyVldSndInverted : public virtual blockPortBase
{
public:
    // src ports
    // rvPay1If->uRelay: Lane A, 1-bit payload
    rdy_vld_in< pay1St > outA;
    // rvPay37If->uRelay: Lane B, 37-bit payload
    rdy_vld_in< pay37St > outB;
    // rvPay130If->uRelay: Lane C, 130-bit struct payload
    rdy_vld_in< pay130St > outC;
    // rvPay37NbpIf->uRelay: Lane N, 37-bit payload, valid only: the sender ignores rdy and every receiver holds it high
    rdy_vld_in< pay37St > outN;
    // rvPay64Mc1If->uRelay: Lane M1, 64-bit beats in fixed 1-beat bursts
    rdy_vld_in< pay64St > outM1;
    // rvPay64Mc2If->uRelay: Lane M2, 64-bit beats in fixed 2-beat bursts; the channel adds a beat less one byte to the size
    rdy_vld_in< pay64St > outM2;
    // rvPay64Mc4If->uRelay: Lane M4, 64-bit beats in fixed 4-beat bursts; the channel adds a beat less one byte to the size
    rdy_vld_in< pay64St > outM4;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > done;


    rdyVldSndInverted(std::string name) :
        outA(("outA"+name).c_str())
        ,outB(("outB"+name).c_str())
        ,outC(("outC"+name).c_str())
        ,outN(("outN"+name).c_str())
        ,outM1(("outM1"+name).c_str())
        ,outM2(("outM2"+name).c_str())
        ,outM4(("outM4"+name).c_str())
        ,done(("done"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        outC->setTimed(nsec, mode);
        outN->setTimed(nsec, mode);
        outM1->setTimed(nsec, mode);
        outM2->setTimed(nsec, mode);
        outM4->setTimed(nsec, mode);
        done->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        outC->setLogging(verbosity);
        outN->setLogging(verbosity);
        outM1->setLogging(verbosity);
        outM2->setLogging(verbosity);
        outM4->setLogging(verbosity);
        done->setLogging(verbosity);
    };
};
export class rdyVldSndChannels
{
public:
    // src ports
    // Lane A, 1-bit payload
    rdy_vld_channel< pay1St > outA;
    // Lane B, 37-bit payload
    rdy_vld_channel< pay37St > outB;
    // Lane C, 130-bit struct payload
    rdy_vld_channel< pay130St > outC;
    // Lane N, 37-bit payload, valid only: the sender ignores rdy and every receiver holds it high
    rdy_vld_channel< pay37St > outN;
    // Lane M1, 64-bit beats in fixed 1-beat bursts
    rdy_vld_channel< pay64St > outM1;
    // Lane M2, 64-bit beats in fixed 2-beat bursts; the channel adds a beat less one byte to the size
    rdy_vld_channel< pay64St > outM2;
    // Lane M4, 64-bit beats in fixed 4-beat bursts; the channel adds a beat less one byte to the size
    rdy_vld_channel< pay64St > outM4;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > done;


    rdyVldSndChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,outB(("outB"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,outC(("outC"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,outN(("outN"+name).c_str(), srcName, BACKPRESSURE_NONE)
    ,outM1(("outM1"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "fixed_size", 1, "")
    ,outM2(("outM2"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "fixed_size", 9, "")
    ,outM4(("outM4"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "fixed_size", 25, "")
    ,done(("done"+name).c_str(), srcName)
    {};
    void bind( rdyVldSndBase *a, rdyVldSndInverted *b)
    {
        a->outA( outA );
        b->outA( outA );
        a->outB( outB );
        b->outB( outB );
        a->outC( outC );
        b->outC( outC );
        a->outN( outN );
        b->outN( outN );
        a->outM1( outM1 );
        b->outM1( outM1 );
        a->outM2( outM2 );
        b->outM2( outM2 );
        a->outM4( outM4 );
        b->outM4( outM4 );
        a->done( done );
        b->done( done );
    };
};

// GENERATED_CODE_END
