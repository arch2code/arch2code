//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=blockA --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "apb_channel.h"
#include "notify_ack_channel.h"
#include "rdy_vld_channel.h"
#include "req_ack_channel.h"

export module mixed_blockA.base;
import mixed;
import mixed_mixedBlockC;
import mixed_mixedInclude;
using namespace mixed_ns;
using namespace mixed_mixedBlockC_ns;
using namespace mixed_mixedInclude_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class blockABase : public virtual blockPortBase
{
public:
    virtual ~blockABase() = default;
    // src ports
    // aStuffIf->uBlockB: An interface for A
    req_ack_out< aSt, aASt > aStuffIf;
    // cStuffIf->uBlockC: An interface for C
    rdy_vld_out< seeSt > cStuffIf;
    // startDone->uBlockB: A start done interface
    notify_ack_out< > startDone;
    // dupIf->uBlockB: Duplicate interface def
    rdy_vld_out< seeSt > dupIf;

    // dst ports
    // uAPBDecode->apbReg: CPU access to SoC registers in the design
    apb_in< apbAddrSt, apbDataSt > apbReg;

    a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };

    blockABase(std::string name, const char * variant) :
        aStuffIf("aStuffIf")
        ,cStuffIf("cStuffIf")
        ,startDone("startDone")
        ,dupIf("dupIf")
        ,apbReg("apbReg")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        aStuffIf->setTimed(nsec, mode);
        cStuffIf->setTimed(nsec, mode);
        startDone->setTimed(nsec, mode);
        dupIf->setTimed(nsec, mode);
        apbReg->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        aStuffIf->setLogging(verbosity);
        cStuffIf->setLogging(verbosity);
        startDone->setLogging(verbosity);
        dupIf->setLogging(verbosity);
        apbReg->setLogging(verbosity);
    };
};
export class blockAInverted : public virtual blockPortBase
{
public:
    // src ports
    // aStuffIf->uBlockB: An interface for A
    req_ack_in< aSt, aASt > aStuffIf;
    // cStuffIf->uBlockC: An interface for C
    rdy_vld_in< seeSt > cStuffIf;
    // startDone->uBlockB: A start done interface
    notify_ack_in< > startDone;
    // dupIf->uBlockB: Duplicate interface def
    rdy_vld_in< seeSt > dupIf;

    // dst ports
    // uAPBDecode->apbReg: CPU access to SoC registers in the design
    apb_out< apbAddrSt, apbDataSt > apbReg;


    blockAInverted(std::string name) :
        aStuffIf(("aStuffIf"+name).c_str())
        ,cStuffIf(("cStuffIf"+name).c_str())
        ,startDone(("startDone"+name).c_str())
        ,dupIf(("dupIf"+name).c_str())
        ,apbReg(("apbReg"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        aStuffIf->setTimed(nsec, mode);
        cStuffIf->setTimed(nsec, mode);
        startDone->setTimed(nsec, mode);
        dupIf->setTimed(nsec, mode);
        apbReg->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        aStuffIf->setLogging(verbosity);
        cStuffIf->setLogging(verbosity);
        startDone->setLogging(verbosity);
        dupIf->setLogging(verbosity);
        apbReg->setLogging(verbosity);
    };
};
export class blockAChannels
{
public:
    // src ports
    // An interface for A
    req_ack_channel< aSt, aASt > aStuffIf;
    // An interface for C
    rdy_vld_channel< seeSt > cStuffIf;
    // A start done interface
    notify_ack_channel< > startDone;
    // Duplicate interface def
    rdy_vld_channel< seeSt > dupIf;

    // dst ports
    // CPU access to SoC registers in the design
    apb_channel< apbAddrSt, apbDataSt > apbReg;


    blockAChannels(std::string name, std::string srcName) :
    aStuffIf(("aStuffIf"+name).c_str(), srcName)
    ,cStuffIf(("cStuffIf"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,startDone(("startDone"+name).c_str(), srcName)
    ,dupIf(("dupIf"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,apbReg(("apbReg"+name).c_str(), srcName)
    {};
    void bind( blockABase *a, blockAInverted *b)
    {
        a->aStuffIf( aStuffIf );
        b->aStuffIf( aStuffIf );
        a->cStuffIf( cStuffIf );
        b->cStuffIf( cStuffIf );
        a->startDone( startDone );
        b->startDone( startDone );
        a->dupIf( dupIf );
        b->dupIf( dupIf );
        a->apbReg( apbReg );
        b->apbReg( apbReg );
    };
};

// GENERATED_CODE_END
