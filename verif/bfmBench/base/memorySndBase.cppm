//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=memorySnd --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "memory_channel.h"
#include "push_ack_channel.h"

export module bfmBench_memorySnd.base;
import bfmBenchCommon_bfmBenchTypes;
import bfmBench_memory;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
using namespace bfmBench_memory_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class memorySndBase : public virtual blockPortBase
{
public:
    virtual ~memorySndBase() = default;
    // src ports
    // meWord37If->uRcv: Lane A, 37-bit words
    memory_out< meAddrSt, pay37St > outA;
    // meWord130If->uRcv: Lane B, 130-bit struct words
    memory_out< meAddrSt, pay130St > outB;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > done;


    memorySndBase(std::string name, const char * variant) :
        outA("outA")
        ,outB("outB")
        ,done("done")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        done->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        done->setLogging(verbosity);
    };
};
export class memorySndInverted : public virtual blockPortBase
{
public:
    // src ports
    // meWord37If->uRcv: Lane A, 37-bit words
    memory_in< meAddrSt, pay37St > outA;
    // meWord130If->uRcv: Lane B, 130-bit struct words
    memory_in< meAddrSt, pay130St > outB;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > done;


    memorySndInverted(std::string name) :
        outA(("outA"+name).c_str())
        ,outB(("outB"+name).c_str())
        ,done(("done"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        done->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        done->setLogging(verbosity);
    };
};
export class memorySndChannels
{
public:
    // src ports
    // Lane A, 37-bit words
    memory_channel< meAddrSt, pay37St > outA;
    // Lane B, 130-bit struct words
    memory_channel< meAddrSt, pay130St > outB;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > done;


    memorySndChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName)
    ,outB(("outB"+name).c_str(), srcName)
    ,done(("done"+name).c_str(), srcName)
    {};
    void bind( memorySndBase *a, memorySndInverted *b)
    {
        a->outA( outA );
        b->outA( outA );
        a->outB( outB );
        b->outB( outB );
        a->done( done );
        b->done( done );
    };
};

// GENERATED_CODE_END
