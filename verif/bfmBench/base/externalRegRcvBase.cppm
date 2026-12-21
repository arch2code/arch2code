//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=externalRegRcv --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "external_reg_channel.h"
#include "push_ack_channel.h"

export module bfmBench_externalRegRcv.base;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class externalRegRcvBase : public virtual blockPortBase
{
public:
    virtual ~externalRegRcvBase() = default;
    // src ports
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > done;

    // dst ports
    // uSnd->erReg37If: Lane A, 37-bit register
    external_reg_in< pay37St > inA;
    // uSnd->erReg130If: Lane B, 130-bit struct register
    external_reg_in< pay130St > inB;


    externalRegRcvBase(std::string name, const char * variant) :
        done("done")
        ,inA("inA")
        ,inB("inB")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        done->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        done->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
    };
};
export class externalRegRcvInverted : public virtual blockPortBase
{
public:
    // src ports
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > done;

    // dst ports
    // uSnd->erReg37If: Lane A, 37-bit register
    external_reg_out< pay37St > inA;
    // uSnd->erReg130If: Lane B, 130-bit struct register
    external_reg_out< pay130St > inB;


    externalRegRcvInverted(std::string name) :
        done(("done"+name).c_str())
        ,inA(("inA"+name).c_str())
        ,inB(("inB"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        done->setTimed(nsec, mode);
        inA->setTimed(nsec, mode);
        inB->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        done->setLogging(verbosity);
        inA->setLogging(verbosity);
        inB->setLogging(verbosity);
    };
};
export class externalRegRcvChannels
{
public:
    // src ports
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > done;

    // dst ports
    // Lane A, 37-bit register
    external_reg_channel< pay37St > inA;
    // Lane B, 130-bit struct register
    external_reg_channel< pay130St > inB;


    externalRegRcvChannels(std::string name, std::string srcName) :
    done(("done"+name).c_str(), srcName)
    ,inA(("inA"+name).c_str(), srcName)
    ,inB(("inB"+name).c_str(), srcName)
    {};
    void bind( externalRegRcvBase *a, externalRegRcvInverted *b)
    {
        a->done( done );
        b->done( done );
        a->inA( inA );
        b->inA( inA );
        a->inB( inB );
        b->inB( inB );
    };
};

// GENERATED_CODE_END
