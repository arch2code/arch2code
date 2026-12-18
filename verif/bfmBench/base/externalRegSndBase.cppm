//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=externalRegSnd --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "external_reg_channel.h"
#include "push_ack_channel.h"

export module bfmBench_externalRegSnd.base;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class externalRegSndBase : public virtual blockPortBase
{
public:
    virtual ~externalRegSndBase() = default;
    // src ports
    // erReg37If->uRcv: Lane A, 37-bit register
    external_reg_out< pay37St > outA;
    // erReg130If->uRcv: Lane B, 130-bit struct register
    external_reg_out< pay130St > outB;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > done;


    externalRegSndBase(std::string name, const char * variant) :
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
export class externalRegSndInverted : public virtual blockPortBase
{
public:
    // src ports
    // erReg37If->uRcv: Lane A, 37-bit register
    external_reg_in< pay37St > outA;
    // erReg130If->uRcv: Lane B, 130-bit struct register
    external_reg_in< pay130St > outB;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > done;


    externalRegSndInverted(std::string name) :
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
export class externalRegSndChannels
{
public:
    // src ports
    // Lane A, 37-bit register
    external_reg_channel< pay37St > outA;
    // Lane B, 130-bit struct register
    external_reg_channel< pay130St > outB;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > done;


    externalRegSndChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName)
    ,outB(("outB"+name).c_str(), srcName)
    ,done(("done"+name).c_str(), srcName)
    {};
    void bind( externalRegSndBase *a, externalRegSndInverted *b)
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
