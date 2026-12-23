//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=clkGate --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "push_ack_channel.h"
#include "req_ack_channel.h"

export module clkGate.base;
import clkGate;
using namespace clkGate_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class clkGateBase : public virtual blockPortBase
{
public:
    virtual ~clkGateBase() = default;


    clkGateBase(std::string name, const char * variant)
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
    };
};
export class clkGateInverted : public virtual blockPortBase
{
public:


    clkGateInverted(std::string name)
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
    };
};
export class clkGateChannels
{
public:


    clkGateChannels(std::string name, std::string srcName)
    {};
    void bind( clkGateBase *a, clkGateInverted *b)
    {
    };
};

// GENERATED_CODE_END
