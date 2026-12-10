//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=mcSnd --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "axi4_stream_channel.h"
#include "axi_read_channel.h"
#include "axi_write_channel.h"
#include "push_ack_channel.h"
#include "rdy_vld_channel.h"

export module bfmBench_mcSnd.base;
import bfmBenchCommon_bfmBenchTypes;
import bfmBench_multicycle;
import bfmBench_axiTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
using namespace bfmBench_multicycle_ns;
using namespace bfmBench_axiTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class mcSndBase : public virtual blockPortBase
{
public:
    virtual ~mcSndBase() = default;
    // src ports
    // mcRvListIf->uRelay: Lane RL, 64-bit beats in bursts whose size the sender or the receiver gives
    rdy_vld_out< pay64St > outRL;
    // mcRvTagIf->uRelay: Lane RK, 64-bit beats in bursts held in the mcTag tracker's buffers
    rdy_vld_out< pay64St > outRK;
    // mcAsFixedIf->uRelay: Lane SF, 64-bit TDATA in packets of MC_AS_BEATS beats
    axi4_stream_out< pay64St, mcIdSt, mcDestSt > outSF;
    // mcAsListIf->uRelay: Lane SL, 64-bit TDATA in packets whose size the sender or the receiver gives
    axi4_stream_out< pay64St, mcIdSt, mcDestSt > outSL;
    // mcAsTagIf->uRelay: Lane SK, 64-bit TDATA in packets held in the mcTag tracker's buffers
    axi4_stream_out< pay64St, mcIdSt, mcDestSt > outSK;
    // mcAxRdFixedIf->uRelay: Lane AF, read bursts of MC_AX_BEATS beats
    axi_read_out< axiAddrASt, axiDataASt > outAF;
    // mcAxRdListIf->uRelay: Lane AL, read bursts of every length the axi_read bench uses
    axi_read_out< axiAddrASt, axiDataASt > outAL;
    // mcAxWrFixedIf->uRelay: Lane WF, write bursts of MC_AX_BEATS beats
    axi_write_out< axiAddrASt, axiDataASt, axiStrbASt > outWF;
    // mcAxWrListIf->uRelay: Lane WL, write bursts of every length the axi_write bench uses
    axi_write_out< axiAddrASt, axiDataASt, axiStrbASt > outWL;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > done;


    mcSndBase(std::string name, const char * variant) :
        outRL("outRL")
        ,outRK("outRK")
        ,outSF("outSF")
        ,outSL("outSL")
        ,outSK("outSK")
        ,outAF("outAF")
        ,outAL("outAL")
        ,outWF("outWF")
        ,outWL("outWL")
        ,done("done")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outRL->setTimed(nsec, mode);
        outRK->setTimed(nsec, mode);
        outSF->setTimed(nsec, mode);
        outSL->setTimed(nsec, mode);
        outSK->setTimed(nsec, mode);
        outAF->setTimed(nsec, mode);
        outAL->setTimed(nsec, mode);
        outWF->setTimed(nsec, mode);
        outWL->setTimed(nsec, mode);
        done->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outRL->setLogging(verbosity);
        outRK->setLogging(verbosity);
        outSF->setLogging(verbosity);
        outSL->setLogging(verbosity);
        outSK->setLogging(verbosity);
        outAF->setLogging(verbosity);
        outAL->setLogging(verbosity);
        outWF->setLogging(verbosity);
        outWL->setLogging(verbosity);
        done->setLogging(verbosity);
    };
};
export class mcSndInverted : public virtual blockPortBase
{
public:
    // src ports
    // mcRvListIf->uRelay: Lane RL, 64-bit beats in bursts whose size the sender or the receiver gives
    rdy_vld_in< pay64St > outRL;
    // mcRvTagIf->uRelay: Lane RK, 64-bit beats in bursts held in the mcTag tracker's buffers
    rdy_vld_in< pay64St > outRK;
    // mcAsFixedIf->uRelay: Lane SF, 64-bit TDATA in packets of MC_AS_BEATS beats
    axi4_stream_in< pay64St, mcIdSt, mcDestSt > outSF;
    // mcAsListIf->uRelay: Lane SL, 64-bit TDATA in packets whose size the sender or the receiver gives
    axi4_stream_in< pay64St, mcIdSt, mcDestSt > outSL;
    // mcAsTagIf->uRelay: Lane SK, 64-bit TDATA in packets held in the mcTag tracker's buffers
    axi4_stream_in< pay64St, mcIdSt, mcDestSt > outSK;
    // mcAxRdFixedIf->uRelay: Lane AF, read bursts of MC_AX_BEATS beats
    axi_read_in< axiAddrASt, axiDataASt > outAF;
    // mcAxRdListIf->uRelay: Lane AL, read bursts of every length the axi_read bench uses
    axi_read_in< axiAddrASt, axiDataASt > outAL;
    // mcAxWrFixedIf->uRelay: Lane WF, write bursts of MC_AX_BEATS beats
    axi_write_in< axiAddrASt, axiDataASt, axiStrbASt > outWF;
    // mcAxWrListIf->uRelay: Lane WL, write bursts of every length the axi_write bench uses
    axi_write_in< axiAddrASt, axiDataASt, axiStrbASt > outWL;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > done;


    mcSndInverted(std::string name) :
        outRL(("outRL"+name).c_str())
        ,outRK(("outRK"+name).c_str())
        ,outSF(("outSF"+name).c_str())
        ,outSL(("outSL"+name).c_str())
        ,outSK(("outSK"+name).c_str())
        ,outAF(("outAF"+name).c_str())
        ,outAL(("outAL"+name).c_str())
        ,outWF(("outWF"+name).c_str())
        ,outWL(("outWL"+name).c_str())
        ,done(("done"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        outRL->setTimed(nsec, mode);
        outRK->setTimed(nsec, mode);
        outSF->setTimed(nsec, mode);
        outSL->setTimed(nsec, mode);
        outSK->setTimed(nsec, mode);
        outAF->setTimed(nsec, mode);
        outAL->setTimed(nsec, mode);
        outWF->setTimed(nsec, mode);
        outWL->setTimed(nsec, mode);
        done->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        outRL->setLogging(verbosity);
        outRK->setLogging(verbosity);
        outSF->setLogging(verbosity);
        outSL->setLogging(verbosity);
        outSK->setLogging(verbosity);
        outAF->setLogging(verbosity);
        outAL->setLogging(verbosity);
        outWF->setLogging(verbosity);
        outWL->setLogging(verbosity);
        done->setLogging(verbosity);
    };
};
export class mcSndChannels
{
public:
    // src ports
    // Lane RL, 64-bit beats in bursts whose size the sender or the receiver gives
    rdy_vld_channel< pay64St > outRL;
    // Lane RK, 64-bit beats in bursts held in the mcTag tracker's buffers
    rdy_vld_channel< pay64St > outRK;
    // Lane SF, 64-bit TDATA in packets of MC_AS_BEATS beats
    axi4_stream_channel< pay64St, mcIdSt, mcDestSt > outSF;
    // Lane SL, 64-bit TDATA in packets whose size the sender or the receiver gives
    axi4_stream_channel< pay64St, mcIdSt, mcDestSt > outSL;
    // Lane SK, 64-bit TDATA in packets held in the mcTag tracker's buffers
    axi4_stream_channel< pay64St, mcIdSt, mcDestSt > outSK;
    // Lane AF, read bursts of MC_AX_BEATS beats
    axi_read_channel< axiAddrASt, axiDataASt > outAF;
    // Lane AL, read bursts of every length the axi_read bench uses
    axi_read_channel< axiAddrASt, axiDataASt > outAL;
    // Lane WF, write bursts of MC_AX_BEATS beats
    axi_write_channel< axiAddrASt, axiDataASt, axiStrbASt > outWF;
    // Lane WL, write bursts of every length the axi_write bench uses
    axi_write_channel< axiAddrASt, axiDataASt, axiStrbASt > outWL;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > done;


    mcSndChannels(std::string name, std::string srcName) :
    outRL(("outRL"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "api_list_size", MC_RV_BYTES, "")
    ,outRK(("outRK"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "api_list_tracker", 0, "tracker:mcTag")
    ,outSF(("outSF"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "fixed_size", MC_AS_BEATS, "")
    ,outSL(("outSL"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "api_list_size", MC_AS_BEATS, "")
    ,outSK(("outSK"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "api_list_tracker", 0, "tracker:mcTag")
    ,outAF(("outAF"+name).c_str(), srcName, "fixed_size", MC_AX_BEATS, "")
    ,outAL(("outAL"+name).c_str(), srcName, "api_list_size", MC_AX_MAX_BEATS, "")
    ,outWF(("outWF"+name).c_str(), srcName, "fixed_size", MC_AX_BEATS, "")
    ,outWL(("outWL"+name).c_str(), srcName, "api_list_size", MC_AX_MAX_BEATS, "")
    ,done(("done"+name).c_str(), srcName)
    {};
    void bind( mcSndBase *a, mcSndInverted *b)
    {
        a->outRL( outRL );
        b->outRL( outRL );
        a->outRK( outRK );
        b->outRK( outRK );
        a->outSF( outSF );
        b->outSF( outSF );
        a->outSL( outSL );
        b->outSL( outSL );
        a->outSK( outSK );
        b->outSK( outSK );
        a->outAF( outAF );
        b->outAF( outAF );
        a->outAL( outAL );
        b->outAL( outAL );
        a->outWF( outWF );
        b->outWF( outWF );
        a->outWL( outWL );
        b->outWL( outWL );
        a->done( done );
        b->done( done );
    };
};

// GENERATED_CODE_END
