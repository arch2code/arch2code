//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=mcEnds --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "axi4_stream_channel.h"
#include "axi_read_channel.h"
#include "axi_write_channel.h"
#include "push_ack_channel.h"
#include "rdy_vld_channel.h"

export module bfmBench_mcEnds.base;
import bfmBenchCommon_bfmBenchTypes;
import bfmBench_multicycle;
import bfmBench_axiTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
using namespace bfmBench_multicycle_ns;
using namespace bfmBench_axiTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class mcEndsBase : public virtual blockPortBase
{
public:
    virtual ~mcEndsBase() = default;
    // src ports
    // mcRvListIf->uRelay2: Lane RL, 64-bit beats in bursts whose size the sender or the receiver gives
    rdy_vld_out< pay64St > outRL;
    // mcRvTagIf->uRelay2: Lane RK, 64-bit beats in bursts held in the mcTag tracker's buffers
    rdy_vld_out< pay64St > outRK;
    // mcAsFixedIf->uRelay2: Lane SF, 64-bit TDATA in packets of MC_AS_BEATS beats
    axi4_stream_out< pay64St, mcIdSt, mcDestSt > outSF;
    // mcAsListIf->uRelay2: Lane SL, 64-bit TDATA in packets whose size the sender or the receiver gives
    axi4_stream_out< pay64St, mcIdSt, mcDestSt > outSL;
    // mcAsTagIf->uRelay2: Lane SK, 64-bit TDATA in packets held in the mcTag tracker's buffers
    axi4_stream_out< pay64St, mcIdSt, mcDestSt > outSK;
    // mcAxRdFixedIf->uRelay2: Lane AF, read bursts of MC_AX_BEATS beats
    axi_read_out< axiAddrASt, axiDataASt > outAF;
    // mcAxRdListIf->uRelay2: Lane AL, read bursts of every length the axi_read bench uses
    axi_read_out< axiAddrASt, axiDataASt > outAL;
    // mcAxWrFixedIf->uRelay2: Lane WF, write bursts of MC_AX_BEATS beats
    axi_write_out< axiAddrASt, axiDataASt, axiStrbASt > outWF;
    // mcAxWrListIf->uRelay2: Lane WL, write bursts of every length the axi_write bench uses
    axi_write_out< axiAddrASt, axiDataASt, axiStrbASt > outWL;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > sndDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > rcvDone;

    // dst ports
    // uRelay2->mcRvListIf: Lane RL, 64-bit beats in bursts whose size the sender or the receiver gives
    rdy_vld_in< pay64St > inRL;
    // uRelay2->mcRvTagIf: Lane RK, 64-bit beats in bursts held in the mcTag tracker's buffers
    rdy_vld_in< pay64St > inRK;
    // uRelay2->mcAsFixedIf: Lane SF, 64-bit TDATA in packets of MC_AS_BEATS beats
    axi4_stream_in< pay64St, mcIdSt, mcDestSt > inSF;
    // uRelay2->mcAsListIf: Lane SL, 64-bit TDATA in packets whose size the sender or the receiver gives
    axi4_stream_in< pay64St, mcIdSt, mcDestSt > inSL;
    // uRelay2->mcAsTagIf: Lane SK, 64-bit TDATA in packets held in the mcTag tracker's buffers
    axi4_stream_in< pay64St, mcIdSt, mcDestSt > inSK;
    // uRelay2->mcAxRdFixedIf: Lane AF, read bursts of MC_AX_BEATS beats
    axi_read_in< axiAddrASt, axiDataASt > inAF;
    // uRelay2->mcAxRdListIf: Lane AL, read bursts of every length the axi_read bench uses
    axi_read_in< axiAddrASt, axiDataASt > inAL;
    // uRelay2->mcAxWrFixedIf: Lane WF, write bursts of MC_AX_BEATS beats
    axi_write_in< axiAddrASt, axiDataASt, axiStrbASt > inWF;
    // uRelay2->mcAxWrListIf: Lane WL, write bursts of every length the axi_write bench uses
    axi_write_in< axiAddrASt, axiDataASt, axiStrbASt > inWL;


    mcEndsBase(std::string name, const char * variant) :
        outRL("outRL")
        ,outRK("outRK")
        ,outSF("outSF")
        ,outSL("outSL")
        ,outSK("outSK")
        ,outAF("outAF")
        ,outAL("outAL")
        ,outWF("outWF")
        ,outWL("outWL")
        ,sndDone("sndDone")
        ,rcvDone("rcvDone")
        ,inRL("inRL")
        ,inRK("inRK")
        ,inSF("inSF")
        ,inSL("inSL")
        ,inSK("inSK")
        ,inAF("inAF")
        ,inAL("inAL")
        ,inWF("inWF")
        ,inWL("inWL")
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
        sndDone->setTimed(nsec, mode);
        rcvDone->setTimed(nsec, mode);
        inRL->setTimed(nsec, mode);
        inRK->setTimed(nsec, mode);
        inSF->setTimed(nsec, mode);
        inSL->setTimed(nsec, mode);
        inSK->setTimed(nsec, mode);
        inAF->setTimed(nsec, mode);
        inAL->setTimed(nsec, mode);
        inWF->setTimed(nsec, mode);
        inWL->setTimed(nsec, mode);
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
        sndDone->setLogging(verbosity);
        rcvDone->setLogging(verbosity);
        inRL->setLogging(verbosity);
        inRK->setLogging(verbosity);
        inSF->setLogging(verbosity);
        inSL->setLogging(verbosity);
        inSK->setLogging(verbosity);
        inAF->setLogging(verbosity);
        inAL->setLogging(verbosity);
        inWF->setLogging(verbosity);
        inWL->setLogging(verbosity);
    };
};
export class mcEndsInverted : public virtual blockPortBase
{
public:
    // src ports
    // mcRvListIf->uRelay2: Lane RL, 64-bit beats in bursts whose size the sender or the receiver gives
    rdy_vld_in< pay64St > outRL;
    // mcRvTagIf->uRelay2: Lane RK, 64-bit beats in bursts held in the mcTag tracker's buffers
    rdy_vld_in< pay64St > outRK;
    // mcAsFixedIf->uRelay2: Lane SF, 64-bit TDATA in packets of MC_AS_BEATS beats
    axi4_stream_in< pay64St, mcIdSt, mcDestSt > outSF;
    // mcAsListIf->uRelay2: Lane SL, 64-bit TDATA in packets whose size the sender or the receiver gives
    axi4_stream_in< pay64St, mcIdSt, mcDestSt > outSL;
    // mcAsTagIf->uRelay2: Lane SK, 64-bit TDATA in packets held in the mcTag tracker's buffers
    axi4_stream_in< pay64St, mcIdSt, mcDestSt > outSK;
    // mcAxRdFixedIf->uRelay2: Lane AF, read bursts of MC_AX_BEATS beats
    axi_read_in< axiAddrASt, axiDataASt > outAF;
    // mcAxRdListIf->uRelay2: Lane AL, read bursts of every length the axi_read bench uses
    axi_read_in< axiAddrASt, axiDataASt > outAL;
    // mcAxWrFixedIf->uRelay2: Lane WF, write bursts of MC_AX_BEATS beats
    axi_write_in< axiAddrASt, axiDataASt, axiStrbASt > outWF;
    // mcAxWrListIf->uRelay2: Lane WL, write bursts of every length the axi_write bench uses
    axi_write_in< axiAddrASt, axiDataASt, axiStrbASt > outWL;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > sndDone;
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > rcvDone;

    // dst ports
    // uRelay2->mcRvListIf: Lane RL, 64-bit beats in bursts whose size the sender or the receiver gives
    rdy_vld_out< pay64St > inRL;
    // uRelay2->mcRvTagIf: Lane RK, 64-bit beats in bursts held in the mcTag tracker's buffers
    rdy_vld_out< pay64St > inRK;
    // uRelay2->mcAsFixedIf: Lane SF, 64-bit TDATA in packets of MC_AS_BEATS beats
    axi4_stream_out< pay64St, mcIdSt, mcDestSt > inSF;
    // uRelay2->mcAsListIf: Lane SL, 64-bit TDATA in packets whose size the sender or the receiver gives
    axi4_stream_out< pay64St, mcIdSt, mcDestSt > inSL;
    // uRelay2->mcAsTagIf: Lane SK, 64-bit TDATA in packets held in the mcTag tracker's buffers
    axi4_stream_out< pay64St, mcIdSt, mcDestSt > inSK;
    // uRelay2->mcAxRdFixedIf: Lane AF, read bursts of MC_AX_BEATS beats
    axi_read_out< axiAddrASt, axiDataASt > inAF;
    // uRelay2->mcAxRdListIf: Lane AL, read bursts of every length the axi_read bench uses
    axi_read_out< axiAddrASt, axiDataASt > inAL;
    // uRelay2->mcAxWrFixedIf: Lane WF, write bursts of MC_AX_BEATS beats
    axi_write_out< axiAddrASt, axiDataASt, axiStrbASt > inWF;
    // uRelay2->mcAxWrListIf: Lane WL, write bursts of every length the axi_write bench uses
    axi_write_out< axiAddrASt, axiDataASt, axiStrbASt > inWL;


    mcEndsInverted(std::string name) :
        outRL(("outRL"+name).c_str())
        ,outRK(("outRK"+name).c_str())
        ,outSF(("outSF"+name).c_str())
        ,outSL(("outSL"+name).c_str())
        ,outSK(("outSK"+name).c_str())
        ,outAF(("outAF"+name).c_str())
        ,outAL(("outAL"+name).c_str())
        ,outWF(("outWF"+name).c_str())
        ,outWL(("outWL"+name).c_str())
        ,sndDone(("sndDone"+name).c_str())
        ,rcvDone(("rcvDone"+name).c_str())
        ,inRL(("inRL"+name).c_str())
        ,inRK(("inRK"+name).c_str())
        ,inSF(("inSF"+name).c_str())
        ,inSL(("inSL"+name).c_str())
        ,inSK(("inSK"+name).c_str())
        ,inAF(("inAF"+name).c_str())
        ,inAL(("inAL"+name).c_str())
        ,inWF(("inWF"+name).c_str())
        ,inWL(("inWL"+name).c_str())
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
        sndDone->setTimed(nsec, mode);
        rcvDone->setTimed(nsec, mode);
        inRL->setTimed(nsec, mode);
        inRK->setTimed(nsec, mode);
        inSF->setTimed(nsec, mode);
        inSL->setTimed(nsec, mode);
        inSK->setTimed(nsec, mode);
        inAF->setTimed(nsec, mode);
        inAL->setTimed(nsec, mode);
        inWF->setTimed(nsec, mode);
        inWL->setTimed(nsec, mode);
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
        sndDone->setLogging(verbosity);
        rcvDone->setLogging(verbosity);
        inRL->setLogging(verbosity);
        inRK->setLogging(verbosity);
        inSF->setLogging(verbosity);
        inSL->setLogging(verbosity);
        inSK->setLogging(verbosity);
        inAF->setLogging(verbosity);
        inAL->setLogging(verbosity);
        inWF->setLogging(verbosity);
        inWL->setLogging(verbosity);
    };
};
export class mcEndsChannels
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
    push_ack_channel< doneSt > sndDone;
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > rcvDone;

    // dst ports
    // Lane RL, 64-bit beats in bursts whose size the sender or the receiver gives
    rdy_vld_channel< pay64St > inRL;
    // Lane RK, 64-bit beats in bursts held in the mcTag tracker's buffers
    rdy_vld_channel< pay64St > inRK;
    // Lane SF, 64-bit TDATA in packets of MC_AS_BEATS beats
    axi4_stream_channel< pay64St, mcIdSt, mcDestSt > inSF;
    // Lane SL, 64-bit TDATA in packets whose size the sender or the receiver gives
    axi4_stream_channel< pay64St, mcIdSt, mcDestSt > inSL;
    // Lane SK, 64-bit TDATA in packets held in the mcTag tracker's buffers
    axi4_stream_channel< pay64St, mcIdSt, mcDestSt > inSK;
    // Lane AF, read bursts of MC_AX_BEATS beats
    axi_read_channel< axiAddrASt, axiDataASt > inAF;
    // Lane AL, read bursts of every length the axi_read bench uses
    axi_read_channel< axiAddrASt, axiDataASt > inAL;
    // Lane WF, write bursts of MC_AX_BEATS beats
    axi_write_channel< axiAddrASt, axiDataASt, axiStrbASt > inWF;
    // Lane WL, write bursts of every length the axi_write bench uses
    axi_write_channel< axiAddrASt, axiDataASt, axiStrbASt > inWL;


    mcEndsChannels(std::string name, std::string srcName) :
    outRL(("outRL"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "api_list_size", MC_RV_BYTES, "")
    ,outRK(("outRK"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "api_list_tracker", 0, "tracker:mcTag")
    ,outSF(("outSF"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "fixed_size", MC_AS_BEATS, "")
    ,outSL(("outSL"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "api_list_size", MC_AS_BEATS, "")
    ,outSK(("outSK"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "api_list_tracker", 0, "tracker:mcTag")
    ,outAF(("outAF"+name).c_str(), srcName, "fixed_size", MC_AX_BEATS, "")
    ,outAL(("outAL"+name).c_str(), srcName, "api_list_size", MC_AX_MAX_BEATS, "")
    ,outWF(("outWF"+name).c_str(), srcName, "fixed_size", MC_AX_BEATS, "")
    ,outWL(("outWL"+name).c_str(), srcName, "api_list_size", MC_AX_MAX_BEATS, "")
    ,sndDone(("sndDone"+name).c_str(), srcName)
    ,rcvDone(("rcvDone"+name).c_str(), srcName)
    ,inRL(("inRL"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "api_list_size", MC_RV_BYTES, "")
    ,inRK(("inRK"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "api_list_tracker", 0, "tracker:mcTag")
    ,inSF(("inSF"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "fixed_size", MC_AS_BEATS, "")
    ,inSL(("inSL"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "api_list_size", MC_AS_BEATS, "")
    ,inSK(("inSK"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "api_list_tracker", 0, "tracker:mcTag")
    ,inAF(("inAF"+name).c_str(), srcName, "fixed_size", MC_AX_BEATS, "")
    ,inAL(("inAL"+name).c_str(), srcName, "api_list_size", MC_AX_MAX_BEATS, "")
    ,inWF(("inWF"+name).c_str(), srcName, "fixed_size", MC_AX_BEATS, "")
    ,inWL(("inWL"+name).c_str(), srcName, "api_list_size", MC_AX_MAX_BEATS, "")
    {};
    void bind( mcEndsBase *a, mcEndsInverted *b)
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
        a->sndDone( sndDone );
        b->sndDone( sndDone );
        a->rcvDone( rcvDone );
        b->rcvDone( rcvDone );
        a->inRL( inRL );
        b->inRL( inRL );
        a->inRK( inRK );
        b->inRK( inRK );
        a->inSF( inSF );
        b->inSF( inSF );
        a->inSL( inSL );
        b->inSL( inSL );
        a->inSK( inSK );
        b->inSK( inSK );
        a->inAF( inAF );
        b->inAF( inAF );
        a->inAL( inAL );
        b->inAL( inAL );
        a->inWF( inWF );
        b->inWF( inWF );
        a->inWL( inWL );
        b->inWL( inWL );
    };
};

// GENERATED_CODE_END
