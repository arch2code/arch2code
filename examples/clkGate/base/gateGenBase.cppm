//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=gateGen --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "push_ack_channel.h"
#include "a2cClockGate.h"

export module clkGate_gateGen.base;
import clkGate;
using namespace clkGate_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class gateGenBase : public virtual blockPortBase
{
public:
    virtual ~gateGenBase() = default;
    // dst ports
    // uStim->clkGateEnIf: A change of a gate's enable, from an edge on
    push_ack_in< clkGateEnSt > en;

    a2cClock clk_clock{ false };
    a2cClock gclk_clock{ true };

    gateGenBase(std::string name, const char * variant) :
        en("en")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        en->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        en->setLogging(verbosity);
    };
};
export class gateGenInverted : public virtual blockPortBase
{
public:
    // dst ports
    // uStim->clkGateEnIf: A change of a gate's enable, from an edge on
    push_ack_out< clkGateEnSt > en;


    gateGenInverted(std::string name) :
        en(("en"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        en->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        en->setLogging(verbosity);
    };
};
export class gateGenChannels
{
public:
    // dst ports
    // A change of a gate's enable, from an edge on
    push_ack_channel< clkGateEnSt > en;


    gateGenChannels(std::string name, std::string srcName) :
    en(("en"+name).c_str(), srcName)
    {};
    void bind( gateGenBase *a, gateGenInverted *b)
    {
        a->en( en );
        b->en( en );
    };
};

// GENERATED_CODE_END
