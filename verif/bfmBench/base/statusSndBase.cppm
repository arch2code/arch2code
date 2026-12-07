//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=statusSnd --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "push_ack_channel.h"
#include "status_channel.h"

export module bfmBench_statusSnd.base;
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class statusSndBase : public virtual blockPortBase
{
public:
    virtual ~statusSndBase() = default;
    // src ports
    // stPay37If->uRcv: Lane A, 37-bit value
    status_out< pay37St > outA;
    // stPay1If->uRcv: Lane B, 1-bit value
    status_out< pay1St > outB;
    // stPay130If->uRcv: Lane C, 130-bit struct value
    status_out< pay130St > outC;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > done;


    statusSndBase(std::string name, const char * variant) :
        outA("outA")
        ,outB("outB")
        ,outC("outC")
        ,done("done")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        outC->setTimed(nsec, mode);
        done->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        outC->setLogging(verbosity);
        done->setLogging(verbosity);
    };
};
export class statusSndInverted : public virtual blockPortBase
{
public:
    // src ports
    // stPay37If->uRcv: Lane A, 37-bit value
    status_in< pay37St > outA;
    // stPay1If->uRcv: Lane B, 1-bit value
    status_in< pay1St > outB;
    // stPay130If->uRcv: Lane C, 130-bit struct value
    status_in< pay130St > outC;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > done;


    statusSndInverted(std::string name) :
        outA(("outA"+name).c_str())
        ,outB(("outB"+name).c_str())
        ,outC(("outC"+name).c_str())
        ,done(("done"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outA->setTimed(nsec, mode);
        outB->setTimed(nsec, mode);
        outC->setTimed(nsec, mode);
        done->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outA->setLogging(verbosity);
        outB->setLogging(verbosity);
        outC->setLogging(verbosity);
        done->setLogging(verbosity);
    };
};
export class statusSndChannels
{
public:
    // src ports
    // Lane A, 37-bit value
    status_channel< pay37St > outA;
    // Lane B, 1-bit value
    status_channel< pay1St > outB;
    // Lane C, 130-bit struct value
    status_channel< pay130St > outC;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > done;


    statusSndChannels(std::string name, std::string srcName) :
    outA(("outA"+name).c_str(), srcName)
    ,outB(("outB"+name).c_str(), srcName)
    ,outC(("outC"+name).c_str(), srcName)
    ,done(("done"+name).c_str(), srcName)
    {};
    void bind( statusSndBase *a, statusSndInverted *b)
    {
        a->outA( outA );
        b->outA( outA );
        a->outB( outB );
        b->outB( outB );
        a->outC( outC );
        b->outC( outC );
        a->done( done );
        b->done( done );
    };
};

// GENERATED_CODE_END
