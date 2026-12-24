//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=consumer --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "pop_ack_channel.h"
#include "push_ack_channel.h"
#include "rdy_vld_channel.h"
#include "req_ack_channel.h"

export module helloWorld_consumer.base;
import helloWorld_tb;
using namespace helloWorld_tb_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class consumerBase : public virtual blockPortBase
{
public:
    virtual ~consumerBase() = default;
    // dst ports
    // uProducer->test_rdy_vld: Ready Valid Test interface
    rdy_vld_in< data_st > test_rdy_vld;
    // uProducer->test_req_ack: Req Ack Test interface
    req_ack_in< data_st, data_st > test_req_ack;
    // uProducer->test_push_ack: Valid Ack Test interface
    push_ack_in< data_st > test_push_ack;
    // uProducer->test_pop_ack: Ready Ack Test interface
    pop_ack_in< data_st > test_pop_ack;
    // uProducer->test_rdy_vld: Ready Valid Test interface
    rdy_vld_in< data_st > test_rdy_vld_arb0;
    // uProducer->test_rdy_vld: Ready Valid Test interface
    rdy_vld_in< data_st > test_rdy_vld_arb1;

    a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };

    consumerBase(std::string name, const char * variant) :
        test_rdy_vld("test_rdy_vld")
        ,test_req_ack("test_req_ack")
        ,test_push_ack("test_push_ack")
        ,test_pop_ack("test_pop_ack")
        ,test_rdy_vld_arb0("test_rdy_vld_arb0")
        ,test_rdy_vld_arb1("test_rdy_vld_arb1")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        test_rdy_vld->setTimed(nsec, mode);
        test_req_ack->setTimed(nsec, mode);
        test_push_ack->setTimed(nsec, mode);
        test_pop_ack->setTimed(nsec, mode);
        test_rdy_vld_arb0->setTimed(nsec, mode);
        test_rdy_vld_arb1->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        test_rdy_vld->setLogging(verbosity);
        test_req_ack->setLogging(verbosity);
        test_push_ack->setLogging(verbosity);
        test_pop_ack->setLogging(verbosity);
        test_rdy_vld_arb0->setLogging(verbosity);
        test_rdy_vld_arb1->setLogging(verbosity);
    };
};
export class consumerInverted : public virtual blockPortBase
{
public:
    // dst ports
    // uProducer->test_rdy_vld: Ready Valid Test interface
    rdy_vld_out< data_st > test_rdy_vld;
    // uProducer->test_req_ack: Req Ack Test interface
    req_ack_out< data_st, data_st > test_req_ack;
    // uProducer->test_push_ack: Valid Ack Test interface
    push_ack_out< data_st > test_push_ack;
    // uProducer->test_pop_ack: Ready Ack Test interface
    pop_ack_out< data_st > test_pop_ack;
    // uProducer->test_rdy_vld: Ready Valid Test interface
    rdy_vld_out< data_st > test_rdy_vld_arb0;
    // uProducer->test_rdy_vld: Ready Valid Test interface
    rdy_vld_out< data_st > test_rdy_vld_arb1;


    consumerInverted(std::string name) :
        test_rdy_vld(("test_rdy_vld"+name).c_str())
        ,test_req_ack(("test_req_ack"+name).c_str())
        ,test_push_ack(("test_push_ack"+name).c_str())
        ,test_pop_ack(("test_pop_ack"+name).c_str())
        ,test_rdy_vld_arb0(("test_rdy_vld_arb0"+name).c_str())
        ,test_rdy_vld_arb1(("test_rdy_vld_arb1"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        test_rdy_vld->setTimed(nsec, mode);
        test_req_ack->setTimed(nsec, mode);
        test_push_ack->setTimed(nsec, mode);
        test_pop_ack->setTimed(nsec, mode);
        test_rdy_vld_arb0->setTimed(nsec, mode);
        test_rdy_vld_arb1->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        test_rdy_vld->setLogging(verbosity);
        test_req_ack->setLogging(verbosity);
        test_push_ack->setLogging(verbosity);
        test_pop_ack->setLogging(verbosity);
        test_rdy_vld_arb0->setLogging(verbosity);
        test_rdy_vld_arb1->setLogging(verbosity);
    };
};
export class consumerChannels
{
public:
    // dst ports
    // Ready Valid Test interface
    rdy_vld_channel< data_st > test_rdy_vld;
    // Req Ack Test interface
    req_ack_channel< data_st, data_st > test_req_ack;
    // Valid Ack Test interface
    push_ack_channel< data_st > test_push_ack;
    // Ready Ack Test interface
    pop_ack_channel< data_st > test_pop_ack;
    // Ready Valid Test interface
    rdy_vld_channel< data_st > test_rdy_vld_arb0;
    // Ready Valid Test interface
    rdy_vld_channel< data_st > test_rdy_vld_arb1;


    consumerChannels(std::string name, std::string srcName) :
    test_rdy_vld(("test_rdy_vld"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,test_req_ack(("test_req_ack"+name).c_str(), srcName)
    ,test_push_ack(("test_push_ack"+name).c_str(), srcName)
    ,test_pop_ack(("test_pop_ack"+name).c_str(), srcName)
    ,test_rdy_vld_arb0(("test_rdy_vld_arb0"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,test_rdy_vld_arb1(("test_rdy_vld_arb1"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    {};
    void bind( consumerBase *a, consumerInverted *b)
    {
        a->test_rdy_vld( test_rdy_vld );
        b->test_rdy_vld( test_rdy_vld );
        a->test_req_ack( test_req_ack );
        b->test_req_ack( test_req_ack );
        a->test_push_ack( test_push_ack );
        b->test_push_ack( test_push_ack );
        a->test_pop_ack( test_pop_ack );
        b->test_pop_ack( test_pop_ack );
        a->test_rdy_vld_arb0( test_rdy_vld_arb0 );
        b->test_rdy_vld_arb0( test_rdy_vld_arb0 );
        a->test_rdy_vld_arb1( test_rdy_vld_arb1 );
        b->test_rdy_vld_arb1( test_rdy_vld_arb1 );
    };
};

// GENERATED_CODE_END
