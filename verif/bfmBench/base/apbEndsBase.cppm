//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=apbEnds --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "apb_channel.h"
#include "push_ack_channel.h"

export module bfmBench_apbEnds.base;
import bfmBench_apb;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBench_apb_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class apbEndsBase : public virtual blockPortBase
{
public:
    virtual ~apbEndsBase() = default;
    // src ports
    // apbLaneAIf->uRelay2: Lane A, 8-bit address and 32-bit data
    apb_out< apbAddr8St, apbData32St > outA;
    // apbLaneBIf->uRelay2: Lane B, 12-bit address and 37-bit data
    apb_out< apbAddr12St, apbData37St > outB;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > sndDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > rcvDone;

    // dst ports
    // uRelay2->apbLaneAIf: Lane A, 8-bit address and 32-bit data
    apb_in< apbAddr8St, apbData32St > inA;
    // uRelay2->apbLaneBIf: Lane B, 12-bit address and 37-bit data
    apb_in< apbAddr12St, apbData37St > inB;


    apbEndsBase(std::string name, const char * variant) :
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
export class apbEndsInverted : public virtual blockPortBase
{
public:
    // src ports
    // apbLaneAIf->uRelay2: Lane A, 8-bit address and 32-bit data
    apb_in< apbAddr8St, apbData32St > outA;
    // apbLaneBIf->uRelay2: Lane B, 12-bit address and 37-bit data
    apb_in< apbAddr12St, apbData37St > outB;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > sndDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > rcvDone;

    // dst ports
    // uRelay2->apbLaneAIf: Lane A, 8-bit address and 32-bit data
    apb_out< apbAddr8St, apbData32St > inA;
    // uRelay2->apbLaneBIf: Lane B, 12-bit address and 37-bit data
    apb_out< apbAddr12St, apbData37St > inB;


    apbEndsInverted(std::string name) :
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
export class apbEndsChannels
{
public:
    // src ports
    // Lane A, 8-bit address and 32-bit data
    apb_channel< apbAddr8St, apbData32St > outA;
    // Lane B, 12-bit address and 37-bit data
    apb_channel< apbAddr12St, apbData37St > outB;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > sndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > rcvDone;

    // dst ports
    // Lane A, 8-bit address and 32-bit data
    apb_channel< apbAddr8St, apbData32St > inA;
    // Lane B, 12-bit address and 37-bit data
    apb_channel< apbAddr12St, apbData37St > inB;


    apbEndsChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName)
    ,outB(("outB"+name).c_str(), srcName)
    ,sndDone(("sndDone"+name).c_str(), srcName)
    ,rcvDone(("rcvDone"+name).c_str(), srcName)
    ,inA(("inA"+name).c_str(), srcName)
    ,inB(("inB"+name).c_str(), srcName)
    {};
    void bind( apbEndsBase *a, apbEndsInverted *b)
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
