//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=secondSubB --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "rdy_vld_channel.h"

export module nested_secondSubB.base;
import nested;
using namespace nested_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class secondSubBBase : public virtual blockPortBase
{
public:
    virtual ~secondSubBBase() = default;
    // src ports
    // beta->External: Test interface beta
    rdy_vld_out< test_st > beta;

    // dst ports
    // uSecondSubA->test: Test interface
    rdy_vld_in< test_st > test;

    a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };

    secondSubBBase(std::string name, const char * variant) :
        beta("beta")
        ,test("test")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        beta->setTimed(nsec, mode);
        test->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        beta->setLogging(verbosity);
        test->setLogging(verbosity);
    };
};
export class secondSubBInverted : public virtual blockPortBase
{
public:
    // src ports
    // beta->External: Test interface beta
    rdy_vld_in< test_st > beta;

    // dst ports
    // uSecondSubA->test: Test interface
    rdy_vld_out< test_st > test;


    secondSubBInverted(std::string name) :
        beta(("beta"+name).c_str())
        ,test(("test"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        beta->setTimed(nsec, mode);
        test->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        beta->setLogging(verbosity);
        test->setLogging(verbosity);
    };
};
export class secondSubBChannels
{
public:
    // src ports
    // Test interface beta
    rdy_vld_channel< test_st > beta;

    // dst ports
    // Test interface
    rdy_vld_channel< test_st > test;


    secondSubBChannels(std::string name, std::string srcName) :
    beta(("beta"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,test(("test"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    {};
    void bind( secondSubBBase *a, secondSubBInverted *b)
    {
        a->beta( beta );
        b->beta( beta );
        a->test( test );
        b->test( test );
    };
};

// GENERATED_CODE_END
