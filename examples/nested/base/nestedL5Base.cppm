//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=nestedL5 --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "rdy_vld_channel.h"

export module nested_nestedL5.base;
import nested;
using namespace nested_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class nestedL5Base : public virtual blockPortBase
{
public:
    virtual ~nestedL5Base() = default;
    // dst ports
    // External->test: Test interface
    rdy_vld_in< test_st > nested5;

    a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };

    nestedL5Base(std::string name, const char * variant) :
        nested5("nested5")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        nested5->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        nested5->setLogging(verbosity);
    };
};
export class nestedL5Inverted : public virtual blockPortBase
{
public:
    // dst ports
    // External->test: Test interface
    rdy_vld_out< test_st > nested5;


    nestedL5Inverted(std::string name) :
        nested5(("nested5"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        nested5->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        nested5->setLogging(verbosity);
    };
};
export class nestedL5Channels
{
public:
    // dst ports
    // Test interface
    rdy_vld_channel< test_st > nested5;


    nestedL5Channels(std::string name, std::string srcName) :
    nested5(("nested5"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    {};
    void bind( nestedL5Base *a, nestedL5Inverted *b)
    {
        a->nested5( nested5 );
        b->nested5( nested5 );
    };
};

// GENERATED_CODE_END
