//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=apbSnd --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "apb_channel.h"
#include "push_ack_channel.h"

export module bfmBench_apbSnd.base;
import bfmBench_apb;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBench_apb_ns;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class apbSndBase : public virtual blockPortBase
{
public:
    virtual ~apbSndBase() = default;
    // src ports
    // apbLaneAIf->uRelay: Lane A, 8-bit address and 32-bit data
    apb_out< apbAddr8St, apbData32St > outA;
    // apbLaneBIf->uRelay: Lane B, 12-bit address and 37-bit data
    apb_out< apbAddr12St, apbData37St > outB;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > done;


    apbSndBase(std::string name, const char * variant) :
        outA("outA")
        ,outB("outB")
        ,done("done")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        done->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        done->setLogging(verbosity);
    };
};
export class apbSndInverted : public virtual blockPortBase
{
public:
    // src ports
    // apbLaneAIf->uRelay: Lane A, 8-bit address and 32-bit data
    apb_in< apbAddr8St, apbData32St > outA;
    // apbLaneBIf->uRelay: Lane B, 12-bit address and 37-bit data
    apb_in< apbAddr12St, apbData37St > outB;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > done;


    apbSndInverted(std::string name) :
        outA(("outA"+name).c_str())
        ,outB(("outB"+name).c_str())
        ,done(("done"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        done->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        done->setLogging(verbosity);
    };
};
export class apbSndChannels
{
public:
    // src ports
    // Lane A, 8-bit address and 32-bit data
    apb_channel< apbAddr8St, apbData32St > outA;
    // Lane B, 12-bit address and 37-bit data
    apb_channel< apbAddr12St, apbData37St > outB;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > done;


    apbSndChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName)
    ,outB(("outB"+name).c_str(), srcName)
    ,done(("done"+name).c_str(), srcName)
    {};
    void bind( apbSndBase *a, apbSndInverted *b)
    {
        a->outA( outA );
        b->outA( outA );
        a->outB( outB );
        b->outB( outB );
        a->done( done );
        b->done( done );
    };
};

// GENERATED_CODE_END
