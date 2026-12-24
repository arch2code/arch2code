//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=firstBlock --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "rdy_vld_channel.h"

export module nested_firstBlock.base;
import nested;
using namespace nested_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class firstBlockBase : public virtual blockPortBase
{
public:
    virtual ~firstBlockBase() = default;
    // src ports
    // alpha->uSecond: Test interface alpha
    rdy_vld_out< test_st > primary;

    // dst ports
    // uLast->gamma: Test interface gamma
    rdy_vld_in< test_st > response;

    a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };

    firstBlockBase(std::string name, const char * variant) :
        primary("primary")
        ,response("response")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        primary->setTimed(nsec, mode);
        response->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        primary->setLogging(verbosity);
        response->setLogging(verbosity);
    };
};
export class firstBlockInverted : public virtual blockPortBase
{
public:
    // src ports
    // alpha->uSecond: Test interface alpha
    rdy_vld_in< test_st > primary;

    // dst ports
    // uLast->gamma: Test interface gamma
    rdy_vld_out< test_st > response;


    firstBlockInverted(std::string name) :
        primary(("primary"+name).c_str())
        ,response(("response"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        primary->setTimed(nsec, mode);
        response->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        primary->setLogging(verbosity);
        response->setLogging(verbosity);
    };
};
export class firstBlockChannels
{
public:
    // src ports
    // Test interface alpha
    rdy_vld_channel< test_st > primary;

    // dst ports
    // Test interface gamma
    rdy_vld_channel< test_st > response;


    firstBlockChannels(std::string name, std::string srcName) :
    primary(("primary"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,response(("response"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    {};
    void bind( firstBlockBase *a, firstBlockInverted *b)
    {
        a->primary( primary );
        b->primary( primary );
        a->response( response );
        b->response( response );
    };
};

// GENERATED_CODE_END
