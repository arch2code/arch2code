//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=nestedL4 --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "rdy_vld_channel.h"

export module nested_nestedL4.base;
import nested;
using namespace nested_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class nestedL4Base : public virtual blockPortBase
{
public:
    virtual ~nestedL4Base() = default;
    // dst ports
    // External->test: Test interface
    rdy_vld_in< test_st > nested4;

    a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };

    nestedL4Base(std::string name, const char * variant) :
        nested4("nested4")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        nested4->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        nested4->setLogging(verbosity);
    };
};
export class nestedL4Inverted : public virtual blockPortBase
{
public:
    // dst ports
    // External->test: Test interface
    rdy_vld_out< test_st > nested4;


    nestedL4Inverted(std::string name) :
        nested4(("nested4"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        nested4->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        nested4->setLogging(verbosity);
    };
};
export class nestedL4Channels
{
public:
    // dst ports
    // Test interface
    rdy_vld_channel< test_st > nested4;


    nestedL4Channels(std::string name, std::string srcName) :
    nested4(("nested4"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    {};
    void bind( nestedL4Base *a, nestedL4Inverted *b)
    {
        a->nested4( nested4 );
        b->nested4( nested4 );
    };
};

// GENERATED_CODE_END
