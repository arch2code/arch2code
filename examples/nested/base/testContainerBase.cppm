//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=testContainer --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "rdy_vld_channel.h"

export module nested_testContainer.base;
import nested;
using namespace nested_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class testContainerBase : public virtual blockPortBase
{
public:
    virtual ~testContainerBase() = default;
    // src ports
    // test->uNestedL1: Test interface
    rdy_vld_out< test_st > test;

    a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };

    testContainerBase(std::string name, const char * variant) :
        test("test")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        test->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        test->setLogging(verbosity);
    };
};
export class testContainerInverted : public virtual blockPortBase
{
public:
    // src ports
    // test->uNestedL1: Test interface
    rdy_vld_in< test_st > test;


    testContainerInverted(std::string name) :
        test(("test"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        test->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        test->setLogging(verbosity);
    };
};
export class testContainerChannels
{
public:
    // src ports
    // Test interface
    rdy_vld_channel< test_st > test;


    testContainerChannels(std::string name, std::string srcName) :
    test(("test"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    {};
    void bind( testContainerBase *a, testContainerInverted *b)
    {
        a->test( test );
        b->test( test );
    };
};

// GENERATED_CODE_END
