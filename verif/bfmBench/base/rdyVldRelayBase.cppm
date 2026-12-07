//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldRelay --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "rdy_vld_channel.h"

export module bfmBench_rdyVldRelay.base;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class rdyVldRelayBase : public virtual blockPortBase
{
public:
    virtual ~rdyVldRelayBase() = default;
    // src ports
    // rvPay1If->uRcv: Lane A, 1-bit payload
    rdy_vld_out< pay1St > outA;
    // rvPay37If->uRcv: Lane B, 37-bit payload
    rdy_vld_out< pay37St > outB;
    // rvPay130If->uRcv: Lane C, 130-bit struct payload
    rdy_vld_out< pay130St > outC;
    // rvPay37NbpIf->uRcv: Lane N, 37-bit payload, valid only: the sender ignores rdy and every receiver holds it high
    rdy_vld_out< pay37St > outN;
    // rvPay64Mc1If->uRcv: Lane M1, 64-bit beats in fixed 1-beat bursts
    rdy_vld_out< pay64St > outM1;
    // rvPay64Mc2If->uRcv: Lane M2, 64-bit beats in fixed 2-beat bursts; the channel adds a beat less one byte to the size
    rdy_vld_out< pay64St > outM2;
    // rvPay64Mc4If->uRcv: Lane M4, 64-bit beats in fixed 4-beat bursts; the channel adds a beat less one byte to the size
    rdy_vld_out< pay64St > outM4;

    // dst ports
    // uSnd->rvPay1If: Lane A, 1-bit payload
    rdy_vld_in< pay1St > inA;
    // uSnd->rvPay37If: Lane B, 37-bit payload
    rdy_vld_in< pay37St > inB;
    // uSnd->rvPay130If: Lane C, 130-bit struct payload
    rdy_vld_in< pay130St > inC;
    // uSnd->rvPay37NbpIf: Lane N, 37-bit payload, valid only: the sender ignores rdy and every receiver holds it high
    rdy_vld_in< pay37St > inN;
    // uSnd->rvPay64Mc1If: Lane M1, 64-bit beats in fixed 1-beat bursts
    rdy_vld_in< pay64St > inM1;
    // uSnd->rvPay64Mc2If: Lane M2, 64-bit beats in fixed 2-beat bursts; the channel adds a beat less one byte to the size
    rdy_vld_in< pay64St > inM2;
    // uSnd->rvPay64Mc4If: Lane M4, 64-bit beats in fixed 4-beat bursts; the channel adds a beat less one byte to the size
    rdy_vld_in< pay64St > inM4;


    rdyVldRelayBase(std::string name, const char * variant) :
        outA("outA")
        ,outB("outB")
        ,outC("outC")
        ,outN("outN")
        ,outM1("outM1")
        ,outM2("outM2")
        ,outM4("outM4")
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
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        outC->setTimed(nsec, mode);
        outN->setTimed(nsec, mode);
        outM1->setTimed(nsec, mode);
        outM2->setTimed(nsec, mode);
        outM4->setTimed(nsec, mode);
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
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        outC->setLogging(verbosity);
        outN->setLogging(verbosity);
        outM1->setLogging(verbosity);
        outM2->setLogging(verbosity);
        outM4->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
        inC->setLogging(verbosity);
        inN->setLogging(verbosity);
        inM1->setLogging(verbosity);
        inM2->setLogging(verbosity);
        inM4->setLogging(verbosity);
    };
};
export class rdyVldRelayInverted : public virtual blockPortBase
{
public:
    // src ports
    // rvPay1If->uRcv: Lane A, 1-bit payload
    rdy_vld_in< pay1St > outA;
    // rvPay37If->uRcv: Lane B, 37-bit payload
    rdy_vld_in< pay37St > outB;
    // rvPay130If->uRcv: Lane C, 130-bit struct payload
    rdy_vld_in< pay130St > outC;
    // rvPay37NbpIf->uRcv: Lane N, 37-bit payload, valid only: the sender ignores rdy and every receiver holds it high
    rdy_vld_in< pay37St > outN;
    // rvPay64Mc1If->uRcv: Lane M1, 64-bit beats in fixed 1-beat bursts
    rdy_vld_in< pay64St > outM1;
    // rvPay64Mc2If->uRcv: Lane M2, 64-bit beats in fixed 2-beat bursts; the channel adds a beat less one byte to the size
    rdy_vld_in< pay64St > outM2;
    // rvPay64Mc4If->uRcv: Lane M4, 64-bit beats in fixed 4-beat bursts; the channel adds a beat less one byte to the size
    rdy_vld_in< pay64St > outM4;

    // dst ports
    // uSnd->rvPay1If: Lane A, 1-bit payload
    rdy_vld_out< pay1St > inA;
    // uSnd->rvPay37If: Lane B, 37-bit payload
    rdy_vld_out< pay37St > inB;
    // uSnd->rvPay130If: Lane C, 130-bit struct payload
    rdy_vld_out< pay130St > inC;
    // uSnd->rvPay37NbpIf: Lane N, 37-bit payload, valid only: the sender ignores rdy and every receiver holds it high
    rdy_vld_out< pay37St > inN;
    // uSnd->rvPay64Mc1If: Lane M1, 64-bit beats in fixed 1-beat bursts
    rdy_vld_out< pay64St > inM1;
    // uSnd->rvPay64Mc2If: Lane M2, 64-bit beats in fixed 2-beat bursts; the channel adds a beat less one byte to the size
    rdy_vld_out< pay64St > inM2;
    // uSnd->rvPay64Mc4If: Lane M4, 64-bit beats in fixed 4-beat bursts; the channel adds a beat less one byte to the size
    rdy_vld_out< pay64St > inM4;


    rdyVldRelayInverted(std::string name) :
        outA(("outA"+name).c_str())
        ,outB(("outB"+name).c_str())
        ,outC(("outC"+name).c_str())
        ,outN(("outN"+name).c_str())
        ,outM1(("outM1"+name).c_str())
        ,outM2(("outM2"+name).c_str())
        ,outM4(("outM4"+name).c_str())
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
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        outC->setTimed(nsec, mode);
        outN->setTimed(nsec, mode);
        outM1->setTimed(nsec, mode);
        outM2->setTimed(nsec, mode);
        outM4->setTimed(nsec, mode);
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
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        outC->setLogging(verbosity);
        outN->setLogging(verbosity);
        outM1->setLogging(verbosity);
        outM2->setLogging(verbosity);
        outM4->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
        inC->setLogging(verbosity);
        inN->setLogging(verbosity);
        inM1->setLogging(verbosity);
        inM2->setLogging(verbosity);
        inM4->setLogging(verbosity);
    };
};
export class rdyVldRelayChannels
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


    rdyVldRelayChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,outB(("outB"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,outC(("outC"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,outN(("outN"+name).c_str(), srcName, BACKPRESSURE_NONE)
    ,outM1(("outM1"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "fixed_size", 1, "")
    ,outM2(("outM2"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "fixed_size", 9, "")
    ,outM4(("outM4"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "fixed_size", 25, "")
    ,inA(("inA"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,inB(("inB"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,inC(("inC"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,inN(("inN"+name).c_str(), srcName, BACKPRESSURE_NONE)
    ,inM1(("inM1"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "fixed_size", 1, "")
    ,inM2(("inM2"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "fixed_size", 9, "")
    ,inM4(("inM4"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "fixed_size", 25, "")
    {};
    void bind( rdyVldRelayBase *a, rdyVldRelayInverted *b)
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
