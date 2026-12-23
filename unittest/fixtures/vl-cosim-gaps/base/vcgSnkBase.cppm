//

// GENERATED_CODE_PARAM --block=vcgSnk --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "rdy_vld_channel.h"
#include "status_channel.h"

export module vlCosimGaps_vcgSnk.base;
import vlCosimGaps_vcg;
using namespace vlCosimGaps_vcg_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class vcgSnkBase : public virtual blockPortBase
{
public:
    virtual ~vcgSnkBase() = default;
    // dst ports
    // uLvl->vcgLvlIf: Status that changes with each beat
    status_in< vcgLvlSt > lvl;
    // uLvl->vcgBeatIf: Beats out of vcgLvl
    rdy_vld_in< vcgBeatSt > beat;


    vcgSnkBase(std::string name, const char * variant) :
        lvl("lvl")
        ,beat("beat")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        lvl->setTimed(nsec, mode);
        beat->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        lvl->setLogging(verbosity);
        beat->setLogging(verbosity);
    };
};
export class vcgSnkInverted : public virtual blockPortBase
{
public:
    // dst ports
    // uLvl->vcgLvlIf: Status that changes with each beat
    status_out< vcgLvlSt > lvl;
    // uLvl->vcgBeatIf: Beats out of vcgLvl
    rdy_vld_out< vcgBeatSt > beat;


    vcgSnkInverted(std::string name) :
        lvl(("lvl"+name).c_str())
        ,beat(("beat"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        lvl->setTimed(nsec, mode);
        beat->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        lvl->setLogging(verbosity);
        beat->setLogging(verbosity);
    };
};
export class vcgSnkChannels
{
public:
    // dst ports
    // Status that changes with each beat
    status_channel< vcgLvlSt > lvl;
    // Beats out of vcgLvl
    rdy_vld_channel< vcgBeatSt > beat;


    vcgSnkChannels(std::string name, std::string srcName) :
    lvl(("lvl"+name).c_str(), srcName)
    ,beat(("beat"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    {};
    void bind( vcgSnkBase *a, vcgSnkInverted *b)
    {
        a->lvl( lvl );
        b->lvl( lvl );
        a->beat( beat );
        b->beat( beat );
    };
};

// GENERATED_CODE_END
