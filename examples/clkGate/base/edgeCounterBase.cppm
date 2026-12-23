//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=edgeCounter --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "req_ack_channel.h"
#include "a2cClockGate.h"

export module clkGate_edgeCounter.base;
import clkGate;
using namespace clkGate_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class edgeCounterBase : public virtual blockPortBase
{
public:
    virtual ~edgeCounterBase() = default;
    // dst ports
    // uStim->clkGateCountIf: How many edges of the counter's clock run in a range
    req_ack_in< clkGateRangeSt, clkGateCountSt > q;

    a2cClock clk_clock{ false };

    edgeCounterBase(std::string name, const char * variant) :
        q("q")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        q->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        q->setLogging(verbosity);
    };
};
export class edgeCounterInverted : public virtual blockPortBase
{
public:
    // dst ports
    // uStim->clkGateCountIf: How many edges of the counter's clock run in a range
    req_ack_out< clkGateRangeSt, clkGateCountSt > q;


    edgeCounterInverted(std::string name) :
        q(("q"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        q->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        q->setLogging(verbosity);
    };
};
export class edgeCounterChannels
{
public:
    // dst ports
    // How many edges of the counter's clock run in a range
    req_ack_channel< clkGateRangeSt, clkGateCountSt > q;


    edgeCounterChannels(std::string name, std::string srcName) :
    q(("q"+name).c_str(), srcName)
    {};
    void bind( edgeCounterBase *a, edgeCounterInverted *b)
    {
        a->q( q );
        b->q( q );
    };
};

// GENERATED_CODE_END
