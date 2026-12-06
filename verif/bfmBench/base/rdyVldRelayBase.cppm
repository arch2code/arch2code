//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldRelay --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "rdy_vld_channel.h"

export module bfmBench_rdyVldRelay.base;
import bfmBench_bfmBenchTypes;
using namespace bfmBench_bfmBenchTypes_ns;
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

    // dst ports
    // uSnd->rvPay1If: Lane A, 1-bit payload
    rdy_vld_in< pay1St > inA;
    // uSnd->rvPay37If: Lane B, 37-bit payload
    rdy_vld_in< pay37St > inB;
    // uSnd->rvPay130If: Lane C, 130-bit struct payload
    rdy_vld_in< pay130St > inC;
    // uSnd->rvPay37NbpIf: Lane N, 37-bit payload, valid only: the sender ignores rdy and every receiver holds it high
    rdy_vld_in< pay37St > inN;


    rdyVldRelayBase(std::string name, const char * variant) :
        outA("outA")
        ,outB("outB")
        ,outC("outC")
        ,outN("outN")
        ,inA("inA")
        ,inB("inB")
        ,inC("inC")
        ,inN("inN")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        outC->setTimed(nsec, mode);
        outN->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        inC->setTimed(nsec, mode);
        inN->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        outC->setLogging(verbosity);
        outN->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
        inC->setLogging(verbosity);
        inN->setLogging(verbosity);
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

    // dst ports
    // uSnd->rvPay1If: Lane A, 1-bit payload
    rdy_vld_out< pay1St > inA;
    // uSnd->rvPay37If: Lane B, 37-bit payload
    rdy_vld_out< pay37St > inB;
    // uSnd->rvPay130If: Lane C, 130-bit struct payload
    rdy_vld_out< pay130St > inC;
    // uSnd->rvPay37NbpIf: Lane N, 37-bit payload, valid only: the sender ignores rdy and every receiver holds it high
    rdy_vld_out< pay37St > inN;


    rdyVldRelayInverted(std::string name) :
        outA(("outA"+name).c_str())
        ,outB(("outB"+name).c_str())
        ,outC(("outC"+name).c_str())
        ,outN(("outN"+name).c_str())
        ,inA(("inA"+name).c_str())
        ,inB(("inB"+name).c_str())
        ,inC(("inC"+name).c_str())
        ,inN(("inN"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        outC->setTimed(nsec, mode);
        outN->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        inC->setTimed(nsec, mode);
        inN->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        outC->setLogging(verbosity);
        outN->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
        inC->setLogging(verbosity);
        inN->setLogging(verbosity);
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

    // dst ports
    // Lane A, 1-bit payload
    rdy_vld_channel< pay1St > inA;
    // Lane B, 37-bit payload
    rdy_vld_channel< pay37St > inB;
    // Lane C, 130-bit struct payload
    rdy_vld_channel< pay130St > inC;
    // Lane N, 37-bit payload, valid only: the sender ignores rdy and every receiver holds it high
    rdy_vld_channel< pay37St > inN;


    rdyVldRelayChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,outB(("outB"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,outC(("outC"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,outN(("outN"+name).c_str(), srcName, BACKPRESSURE_NONE)
    ,inA(("inA"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,inB(("inB"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,inC(("inC"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,inN(("inN"+name).c_str(), srcName, BACKPRESSURE_NONE)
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
