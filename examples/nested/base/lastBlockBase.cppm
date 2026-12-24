//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=lastBlock --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "rdy_vld_channel.h"

export module nested_lastBlock.base;
import nested;
using namespace nested_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class lastBlockBase : public virtual blockPortBase
{
public:
    virtual ~lastBlockBase() = default;
    // src ports
    // gamma->uFirst: Test interface gamma
    rdy_vld_out< test_st > response;

    // dst ports
    // uSecond->beta: Test interface beta
    rdy_vld_in< test_st > beta;

    a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };

    lastBlockBase(std::string name, const char * variant) :
        response("response")
        ,beta("beta")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        response->setTimed(nsec, mode);
        beta->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        response->setLogging(verbosity);
        beta->setLogging(verbosity);
    };
};
export class lastBlockInverted : public virtual blockPortBase
{
public:
    // src ports
    // gamma->uFirst: Test interface gamma
    rdy_vld_in< test_st > response;

    // dst ports
    // uSecond->beta: Test interface beta
    rdy_vld_out< test_st > beta;


    lastBlockInverted(std::string name) :
        response(("response"+name).c_str())
        ,beta(("beta"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        response->setTimed(nsec, mode);
        beta->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        response->setLogging(verbosity);
        beta->setLogging(verbosity);
    };
};
export class lastBlockChannels
{
public:
    // src ports
    // Test interface gamma
    rdy_vld_channel< test_st > response;

    // dst ports
    // Test interface beta
    rdy_vld_channel< test_st > beta;


    lastBlockChannels(std::string name, std::string srcName) :
    response(("response"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,beta(("beta"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    {};
    void bind( lastBlockBase *a, lastBlockInverted *b)
    {
        a->response( response );
        b->response( response );
        a->beta( beta );
        b->beta( beta );
    };
};

// GENERATED_CODE_END
