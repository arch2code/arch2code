//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldClk2Relay --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "rdy_vld_channel.h"

export module bfmBench_rdyVldClk2Relay.base;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class rdyVldClk2RelayBase : public virtual blockPortBase
{
public:
    virtual ~rdyVldClk2RelayBase() = default;
    // src ports
    // rvPay1If->uRcv: Lane A, 1-bit payload
    rdy_vld_out< pay1St > outA;
    // rvPay37If->uRcv: Lane B, 37-bit payload
    rdy_vld_out< pay37St > outB;

    // dst ports
    // uSnd->rvPay1If: Lane A, 1-bit payload
    rdy_vld_in< pay1St > inA;
    // uSnd->rvPay37If: Lane B, 37-bit payload
    rdy_vld_in< pay37St > inB;


    rdyVldClk2RelayBase(std::string name, const char * variant) :
        outA("outA")
        ,outB("outB")
        ,inA("inA")
        ,inB("inB")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
    };
};
export class rdyVldClk2RelayInverted : public virtual blockPortBase
{
public:
    // src ports
    // rvPay1If->uRcv: Lane A, 1-bit payload
    rdy_vld_in< pay1St > outA;
    // rvPay37If->uRcv: Lane B, 37-bit payload
    rdy_vld_in< pay37St > outB;

    // dst ports
    // uSnd->rvPay1If: Lane A, 1-bit payload
    rdy_vld_out< pay1St > inA;
    // uSnd->rvPay37If: Lane B, 37-bit payload
    rdy_vld_out< pay37St > inB;


    rdyVldClk2RelayInverted(std::string name) :
        outA(("outA"+name).c_str())
        ,outB(("outB"+name).c_str())
        ,inA(("inA"+name).c_str())
        ,inB(("inB"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
    };
};
export class rdyVldClk2RelayChannels
{
public:
    // src ports
    // Lane A, 1-bit payload
    rdy_vld_channel< pay1St > outA;
    // Lane B, 37-bit payload
    rdy_vld_channel< pay37St > outB;

    // dst ports
    // Lane A, 1-bit payload
    rdy_vld_channel< pay1St > inA;
    // Lane B, 37-bit payload
    rdy_vld_channel< pay37St > inB;


    rdyVldClk2RelayChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,outB(("outB"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,inA(("inA"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,inB(("inB"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    {};
    void bind( rdyVldClk2RelayBase *a, rdyVldClk2RelayInverted *b)
    {
        a->outA( outA );
        b->outA( outA );
        a->outB( outB );
        b->outB( outB );
        a->inA( inA );
        b->inA( inA );
        a->inB( inB );
        b->inB( inB );
    };
};

// GENERATED_CODE_END
