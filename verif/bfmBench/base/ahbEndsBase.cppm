//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=ahbEnds --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "ahb_channel.h"
#include "push_ack_channel.h"

export module bfmBench_ahbEnds.base;
import bfmBench_ahb;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBench_ahb_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class ahbEndsBase : public virtual blockPortBase
{
public:
    virtual ~ahbEndsBase() = default;
    // src ports
    // ahbLaneAIf->uRelay2: Lane A, 12-bit address and 32-bit data
    ahb_out< ahbLaneAAddrSt, ahbLaneADataSt > outA;
    // ahbLaneBIf->uRelay2: Lane B, 16-bit address and 64-bit data
    ahb_out< ahbLaneBAddrSt, ahbLaneBDataSt > outB;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > sndDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > rcvDone;

    // dst ports
    // uRelay2->ahbLaneAIf: Lane A, 12-bit address and 32-bit data
    ahb_in< ahbLaneAAddrSt, ahbLaneADataSt > inA;
    // uRelay2->ahbLaneBIf: Lane B, 16-bit address and 64-bit data
    ahb_in< ahbLaneBAddrSt, ahbLaneBDataSt > inB;


    ahbEndsBase(std::string name, const char * variant) :
        outA("outA")
        ,outB("outB")
        ,sndDone("sndDone")
        ,rcvDone("rcvDone")
        ,inA("inA")
        ,inB("inB")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        sndDone->setTimed(nsec, mode);
        rcvDone->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        sndDone->setLogging(verbosity);
        rcvDone->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
    };
};
export class ahbEndsInverted : public virtual blockPortBase
{
public:
    // src ports
    // ahbLaneAIf->uRelay2: Lane A, 12-bit address and 32-bit data
    ahb_in< ahbLaneAAddrSt, ahbLaneADataSt > outA;
    // ahbLaneBIf->uRelay2: Lane B, 16-bit address and 64-bit data
    ahb_in< ahbLaneBAddrSt, ahbLaneBDataSt > outB;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > sndDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > rcvDone;

    // dst ports
    // uRelay2->ahbLaneAIf: Lane A, 12-bit address and 32-bit data
    ahb_out< ahbLaneAAddrSt, ahbLaneADataSt > inA;
    // uRelay2->ahbLaneBIf: Lane B, 16-bit address and 64-bit data
    ahb_out< ahbLaneBAddrSt, ahbLaneBDataSt > inB;


    ahbEndsInverted(std::string name) :
        outA(("outA"+name).c_str())
        ,outB(("outB"+name).c_str())
        ,sndDone(("sndDone"+name).c_str())
        ,rcvDone(("rcvDone"+name).c_str())
        ,inA(("inA"+name).c_str())
        ,inB(("inB"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        sndDone->setTimed(nsec, mode);
        rcvDone->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        sndDone->setLogging(verbosity);
        rcvDone->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
    };
};
export class ahbEndsChannels
{
public:
    // src ports
    // Lane A, 12-bit address and 32-bit data
    ahb_channel< ahbLaneAAddrSt, ahbLaneADataSt > outA;
    // Lane B, 16-bit address and 64-bit data
    ahb_channel< ahbLaneBAddrSt, ahbLaneBDataSt > outB;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > sndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > rcvDone;

    // dst ports
    // Lane A, 12-bit address and 32-bit data
    ahb_channel< ahbLaneAAddrSt, ahbLaneADataSt > inA;
    // Lane B, 16-bit address and 64-bit data
    ahb_channel< ahbLaneBAddrSt, ahbLaneBDataSt > inB;


    ahbEndsChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName)
    ,outB(("outB"+name).c_str(), srcName)
    ,sndDone(("sndDone"+name).c_str(), srcName)
    ,rcvDone(("rcvDone"+name).c_str(), srcName)
    ,inA(("inA"+name).c_str(), srcName)
    ,inB(("inB"+name).c_str(), srcName)
    {};
    void bind( ahbEndsBase *a, ahbEndsInverted *b)
    {
        a->outA( outA );
        b->outA( outA );
        a->outB( outB );
        b->outB( outB );
        a->sndDone( sndDone );
        b->sndDone( sndDone );
        a->rcvDone( rcvDone );
        b->rcvDone( rcvDone );
        a->inA( inA );
        b->inA( inA );
        a->inB( inB );
        b->inB( inB );
    };
};

// GENERATED_CODE_END
