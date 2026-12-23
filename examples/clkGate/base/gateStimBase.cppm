//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=gateStim --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "push_ack_channel.h"
#include "req_ack_channel.h"

export module clkGate_gateStim.base;
import clkGate;
using namespace clkGate_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class gateStimBase : public virtual blockPortBase
{
public:
    virtual ~gateStimBase() = default;
    // src ports
    // clkGateEnIf->uGate: A change of a gate's enable, from an edge on
    push_ack_out< clkGateEnSt > en;
    // clkGateEnIf->uMid: A change of a gate's enable, from an edge on
    push_ack_out< clkGateEnSt > en2;
    // clkGateCountIf->uCountA: How many edges of the counter's clock run in a range
    req_ack_out< clkGateRangeSt, clkGateCountSt > qA;
    // clkGateCountIf->uMid: How many edges of the counter's clock run in a range
    req_ack_out< clkGateRangeSt, clkGateCountSt > qB;
    // clkGateCountIf->uCountC: How many edges of the counter's clock run in a range
    req_ack_out< clkGateRangeSt, clkGateCountSt > qC;
    // clkGateCountIf->uCountD: How many edges of the counter's clock run in a range
    req_ack_out< clkGateRangeSt, clkGateCountSt > qD;


    gateStimBase(std::string name, const char * variant) :
        en("en")
        ,en2("en2")
        ,qA("qA")
        ,qB("qB")
        ,qC("qC")
        ,qD("qD")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        en->setTimed(nsec, mode);
        en2->setTimed(nsec, mode);
        qA->setTimed(nsec, mode);
        qB->setTimed(nsec, mode);
        qC->setTimed(nsec, mode);
        qD->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        en->setLogging(verbosity);
        en2->setLogging(verbosity);
        qA->setLogging(verbosity);
        qB->setLogging(verbosity);
        qC->setLogging(verbosity);
        qD->setLogging(verbosity);
    };
};
export class gateStimInverted : public virtual blockPortBase
{
public:
    // src ports
    // clkGateEnIf->uGate: A change of a gate's enable, from an edge on
    push_ack_in< clkGateEnSt > en;
    // clkGateEnIf->uMid: A change of a gate's enable, from an edge on
    push_ack_in< clkGateEnSt > en2;
    // clkGateCountIf->uCountA: How many edges of the counter's clock run in a range
    req_ack_in< clkGateRangeSt, clkGateCountSt > qA;
    // clkGateCountIf->uMid: How many edges of the counter's clock run in a range
    req_ack_in< clkGateRangeSt, clkGateCountSt > qB;
    // clkGateCountIf->uCountC: How many edges of the counter's clock run in a range
    req_ack_in< clkGateRangeSt, clkGateCountSt > qC;
    // clkGateCountIf->uCountD: How many edges of the counter's clock run in a range
    req_ack_in< clkGateRangeSt, clkGateCountSt > qD;


    gateStimInverted(std::string name) :
        en(("en"+name).c_str())
        ,en2(("en2"+name).c_str())
        ,qA(("qA"+name).c_str())
        ,qB(("qB"+name).c_str())
        ,qC(("qC"+name).c_str())
        ,qD(("qD"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        en->setTimed(nsec, mode);
        en2->setTimed(nsec, mode);
        qA->setTimed(nsec, mode);
        qB->setTimed(nsec, mode);
        qC->setTimed(nsec, mode);
        qD->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        en->setLogging(verbosity);
        en2->setLogging(verbosity);
        qA->setLogging(verbosity);
        qB->setLogging(verbosity);
        qC->setLogging(verbosity);
        qD->setLogging(verbosity);
    };
};
export class gateStimChannels
{
public:
    // src ports
    // A change of a gate's enable, from an edge on
    push_ack_channel< clkGateEnSt > en;
    // A change of a gate's enable, from an edge on
    push_ack_channel< clkGateEnSt > en2;
    // How many edges of the counter's clock run in a range
    req_ack_channel< clkGateRangeSt, clkGateCountSt > qA;
    // How many edges of the counter's clock run in a range
    req_ack_channel< clkGateRangeSt, clkGateCountSt > qB;
    // How many edges of the counter's clock run in a range
    req_ack_channel< clkGateRangeSt, clkGateCountSt > qC;
    // How many edges of the counter's clock run in a range
    req_ack_channel< clkGateRangeSt, clkGateCountSt > qD;


    gateStimChannels(std::string name, std::string srcName) :
    en(("en"+name).c_str(), srcName)
    ,en2(("en2"+name).c_str(), srcName)
    ,qA(("qA"+name).c_str(), srcName)
    ,qB(("qB"+name).c_str(), srcName)
    ,qC(("qC"+name).c_str(), srcName)
    ,qD(("qD"+name).c_str(), srcName)
    {};
    void bind( gateStimBase *a, gateStimInverted *b)
    {
        a->en( en );
        b->en( en );
        a->en2( en2 );
        b->en2( en2 );
        a->qA( qA );
        b->qA( qA );
        a->qB( qB );
        b->qB( qB );
        a->qC( qC );
        b->qC( qC );
        a->qD( qD );
        b->qD( qD );
    };
};

// GENERATED_CODE_END
