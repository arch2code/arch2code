//

// GENERATED_CODE_PARAM --block=vcgLvl --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "rdy_vld_channel.h"
#include "status_channel.h"

export module vlCosimGaps_vcgLvl.base;
import vlCosimGaps_vcg;
using namespace vlCosimGaps_vcg_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class vcgLvlBase : public virtual blockPortBase
{
public:
    virtual ~vcgLvlBase() = default;
    // src ports
    // vcgLvlIf->uSnk: Status that changes with each beat
    status_out< vcgLvlSt > lvl;
    // vcgBeatIf->uSnk: Beats out of vcgLvl
    rdy_vld_out< vcgBeatSt > beat;


    vcgLvlBase(std::string name, const char * variant) :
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
export class vcgLvlInverted : public virtual blockPortBase
{
public:
    // src ports
    // vcgLvlIf->uSnk: Status that changes with each beat
    status_in< vcgLvlSt > lvl;
    // vcgBeatIf->uSnk: Beats out of vcgLvl
    rdy_vld_in< vcgBeatSt > beat;


    vcgLvlInverted(std::string name) :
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
export class vcgLvlChannels
{
public:
    // src ports
    // Status that changes with each beat
    status_channel< vcgLvlSt > lvl;
    // Beats out of vcgLvl
    rdy_vld_channel< vcgBeatSt > beat;


    vcgLvlChannels(std::string name, std::string srcName) :
    lvl(("lvl"+name).c_str(), srcName)
    ,beat(("beat"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    {};
    void bind( vcgLvlBase *a, vcgLvlInverted *b)
    {
        a->lvl( lvl );
        b->lvl( lvl );
        a->beat( beat );
        b->beat( beat );
    };
};

// GENERATED_CODE_END
