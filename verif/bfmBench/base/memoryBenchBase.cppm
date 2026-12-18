//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=memoryBench --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "memory_channel.h"
#include "push_ack_channel.h"

export module bfmBench_memoryBench.base;
import bfmBenchCommon_bfmBenchTypes;
import bfmBench_memory;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
using namespace bfmBench_memory_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class memoryBenchBase : public virtual blockPortBase
{
public:
    virtual ~memoryBenchBase() = default;
    // src ports
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > sndDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > rcvDone;


    memoryBenchBase(std::string name, const char * variant) :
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
export class memoryBenchInverted : public virtual blockPortBase
{
public:
    // src ports
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > sndDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > rcvDone;


    memoryBenchInverted(std::string name) :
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
export class memoryBenchChannels
{
public:
    // src ports
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > sndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > rcvDone;


    memoryBenchChannels(std::string name, std::string srcName) :
    sndDone(("sndDone"+name).c_str(), srcName)
    ,rcvDone(("rcvDone"+name).c_str(), srcName)
    {};
    void bind( memoryBenchBase *a, memoryBenchInverted *b)
    {
        a->sndDone( sndDone );
        b->sndDone( sndDone );
        a->rcvDone( rcvDone );
        b->rcvDone( rcvDone );
    };
};

// GENERATED_CODE_END
