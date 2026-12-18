//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=mcRcv --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "axi4_stream_channel.h"
#include "axi_read_channel.h"
#include "axi_write_channel.h"
#include "push_ack_channel.h"
#include "rdy_vld_channel.h"

export module bfmBench_mcRcv.base;
import bfmBenchCommon_bfmBenchTypes;
import bfmBench_multicycle;
import bfmBench_axiTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
using namespace bfmBench_multicycle_ns;
using namespace bfmBench_axiTypes_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class mcRcvBase : public virtual blockPortBase
{
public:
    virtual ~mcRcvBase() = default;
    // src ports
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_out< doneSt > done;

    // dst ports
    // uRelay->mcRvListIf: Lane RL, 64-bit beats in bursts whose size the sender or the receiver gives
    rdy_vld_in< pay64St > inRL;
    // uRelay->mcRvTagIf: Lane RK, 64-bit beats in bursts held in the mcTag tracker's buffers
    rdy_vld_in< pay64St > inRK;
    // uRelay->mcAsFixedIf: Lane SF, 64-bit TDATA in packets of MC_AS_BEATS beats
    axi4_stream_in< pay64St, mcIdSt, mcDestSt > inSF;
    // uRelay->mcAsListIf: Lane SL, 64-bit TDATA in packets whose size the sender or the receiver gives
    axi4_stream_in< pay64St, mcIdSt, mcDestSt > inSL;
    // uRelay->mcAsTagIf: Lane SK, 64-bit TDATA in packets held in the mcTag tracker's buffers
    axi4_stream_in< pay64St, mcIdSt, mcDestSt > inSK;
    // uRelay->mcAxRdFixedIf: Lane AF, read bursts of MC_AX_BEATS beats
    axi_read_in< axiAddrASt, axiDataASt > inAF;
    // uRelay->mcAxRdListIf: Lane AL, read bursts of every length the axi_read bench uses
    axi_read_in< axiAddrASt, axiDataASt > inAL;
    // uRelay->mcAxWrFixedIf: Lane WF, write bursts of MC_AX_BEATS beats
    axi_write_in< axiAddrASt, axiDataASt, axiStrbASt > inWF;
    // uRelay->mcAxWrListIf: Lane WL, write bursts of every length the axi_write bench uses
    axi_write_in< axiAddrASt, axiDataASt, axiStrbASt > inWL;


    mcRcvBase(std::string name, const char * variant) :
        done("done")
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
        done->setTimed(nsec, mode);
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
        done->setLogging(verbosity);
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
export class mcRcvInverted : public virtual blockPortBase
{
public:
    // src ports
    // benchDoneIf->External: An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_in< doneSt > done;

    // dst ports
    // uRelay->mcRvListIf: Lane RL, 64-bit beats in bursts whose size the sender or the receiver gives
    rdy_vld_out< pay64St > inRL;
    // uRelay->mcRvTagIf: Lane RK, 64-bit beats in bursts held in the mcTag tracker's buffers
    rdy_vld_out< pay64St > inRK;
    // uRelay->mcAsFixedIf: Lane SF, 64-bit TDATA in packets of MC_AS_BEATS beats
    axi4_stream_out< pay64St, mcIdSt, mcDestSt > inSF;
    // uRelay->mcAsListIf: Lane SL, 64-bit TDATA in packets whose size the sender or the receiver gives
    axi4_stream_out< pay64St, mcIdSt, mcDestSt > inSL;
    // uRelay->mcAsTagIf: Lane SK, 64-bit TDATA in packets held in the mcTag tracker's buffers
    axi4_stream_out< pay64St, mcIdSt, mcDestSt > inSK;
    // uRelay->mcAxRdFixedIf: Lane AF, read bursts of MC_AX_BEATS beats
    axi_read_out< axiAddrASt, axiDataASt > inAF;
    // uRelay->mcAxRdListIf: Lane AL, read bursts of every length the axi_read bench uses
    axi_read_out< axiAddrASt, axiDataASt > inAL;
    // uRelay->mcAxWrFixedIf: Lane WF, write bursts of MC_AX_BEATS beats
    axi_write_out< axiAddrASt, axiDataASt, axiStrbASt > inWF;
    // uRelay->mcAxWrListIf: Lane WL, write bursts of every length the axi_write bench uses
    axi_write_out< axiAddrASt, axiDataASt, axiStrbASt > inWL;


    mcRcvInverted(std::string name) :
        done(("done"+name).c_str())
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
        done->setTimed(nsec, mode);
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
        done->setLogging(verbosity);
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
export class mcRcvChannels
{
public:
    // src ports
    // An endpoint's single report to the end-of-test voter, sent once its scripted transfers are done
    push_ack_channel< doneSt > done;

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


    mcRcvChannels(std::string name, std::string srcName) :
    done(("done"+name).c_str(), srcName)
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
    void bind( mcRcvBase *a, mcRcvInverted *b)
    {
        a->done( done );
        b->done( done );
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
