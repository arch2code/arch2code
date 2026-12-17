//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldClk2Bench --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "push_ack_channel.h"
#include "rdy_vld_channel.h"

export module bfmBench_rdyVldClk2Bench.base;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class rdyVldClk2BenchBase : public virtual blockPortBase
{
public:
    virtual ~rdyVldClk2BenchBase() = default;
    // src ports
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > sndDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > rcvDone;


    rdyVldClk2BenchBase(std::string name, const char * variant) :
        sndDone("sndDone")
        ,rcvDone("rcvDone")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        sndDone->setTimed(nsec, mode);
        rcvDone->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        sndDone->setLogging(verbosity);
        rcvDone->setLogging(verbosity);
    };
};
export class rdyVldClk2BenchInverted : public virtual blockPortBase
{
public:
    // src ports
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > sndDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > rcvDone;


    rdyVldClk2BenchInverted(std::string name) :
        sndDone(("sndDone"+name).c_str())
        ,rcvDone(("rcvDone"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        sndDone->setTimed(nsec, mode);
        rcvDone->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        sndDone->setLogging(verbosity);
        rcvDone->setLogging(verbosity);
    };
};
export class rdyVldClk2BenchChannels
{
public:
    // src ports
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > sndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > rcvDone;


    rdyVldClk2BenchChannels(std::string name, std::string srcName) :
    sndDone(("sndDone"+name).c_str(), srcName)
    ,rcvDone(("rcvDone"+name).c_str(), srcName)
    {};
    void bind( rdyVldClk2BenchBase *a, rdyVldClk2BenchInverted *b)
    {
        a->sndDone( sndDone );
        b->sndDone( sndDone );
        a->rcvDone( rcvDone );
        b->rcvDone( rcvDone );
    };
};

// GENERATED_CODE_END
