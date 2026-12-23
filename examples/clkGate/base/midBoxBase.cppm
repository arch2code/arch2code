//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=midBox --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "push_ack_channel.h"
#include "req_ack_channel.h"
#include "a2cClockGate.h"

export module clkGate_midBox.base;
import clkGate;
using namespace clkGate_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class midBoxBase : public virtual blockPortBase
{
public:
    virtual ~midBoxBase() = default;
    // dst ports
    // uStim->clkGateEnIf: A change of a gate's enable, from an edge on
    push_ack_in< clkGateEnSt > en2;
    // uStim->clkGateCountIf: How many edges of the counter's clock run in a range
    req_ack_in< clkGateRangeSt, clkGateCountSt > qB;

    a2cClock clk_clock{ false };
    a2cClock gout_clock{ false };

    midBoxBase(std::string name, const char * variant) :
        en2("en2")
        ,qB("qB")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        en2->setTimed(nsec, mode);
        qB->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        en2->setLogging(verbosity);
        qB->setLogging(verbosity);
    };
};
export class midBoxInverted : public virtual blockPortBase
{
public:
    // dst ports
    // uStim->clkGateEnIf: A change of a gate's enable, from an edge on
    push_ack_out< clkGateEnSt > en2;
    // uStim->clkGateCountIf: How many edges of the counter's clock run in a range
    req_ack_out< clkGateRangeSt, clkGateCountSt > qB;


    midBoxInverted(std::string name) :
        en2(("en2"+name).c_str())
        ,qB(("qB"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        en2->setTimed(nsec, mode);
        qB->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        en2->setLogging(verbosity);
        qB->setLogging(verbosity);
    };
};
export class midBoxChannels
{
public:
    // dst ports
    // A change of a gate's enable, from an edge on
    push_ack_channel< clkGateEnSt > en2;
    // How many edges of the counter's clock run in a range
    req_ack_channel< clkGateRangeSt, clkGateCountSt > qB;


    midBoxChannels(std::string name, std::string srcName) :
    en2(("en2"+name).c_str(), srcName)
    ,qB(("qB"+name).c_str(), srcName)
    {};
    void bind( midBoxBase *a, midBoxInverted *b)
    {
        a->en2( en2 );
        b->en2( en2 );
        a->qB( qB );
        b->qB( qB );
    };
};

// GENERATED_CODE_END
