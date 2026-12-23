//

// GENERATED_CODE_PARAM --block=vfsSnk --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "rdy_vld_channel.h"
#include "status_channel.h"

export module vlFallSkip_vfsSnk.base;
import vlFallSkip_vfs;
using namespace vlFallSkip_vfs_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class vfsSnkBase : public virtual blockPortBase
{
public:
    virtual ~vfsSnkBase() = default;
    // dst ports
    // uPos->vfsOutIf: One beat per clock out of a leaf
    rdy_vld_in< vfsOutSt > in;
    // uPos->vfsLvlIf: A level the leaf drives; the sink logs each value it sees
    status_in< vfsLvlSt > lvl;


    vfsSnkBase(std::string name, const char * variant) :
        in("in")
        ,lvl("lvl")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        in->setTimed(nsec, mode);
        lvl->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        in->setLogging(verbosity);
        lvl->setLogging(verbosity);
    };
};
export class vfsSnkInverted : public virtual blockPortBase
{
public:
    // dst ports
    // uPos->vfsOutIf: One beat per clock out of a leaf
    rdy_vld_out< vfsOutSt > in;
    // uPos->vfsLvlIf: A level the leaf drives; the sink logs each value it sees
    status_out< vfsLvlSt > lvl;


    vfsSnkInverted(std::string name) :
        in(("in"+name).c_str())
        ,lvl(("lvl"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        in->setTimed(nsec, mode);
        lvl->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        in->setLogging(verbosity);
        lvl->setLogging(verbosity);
    };
};
export class vfsSnkChannels
{
public:
    // dst ports
    // One beat per clock out of a leaf
    rdy_vld_channel< vfsOutSt > in;
    // A level the leaf drives; the sink logs each value it sees
    status_channel< vfsLvlSt > lvl;


    vfsSnkChannels(std::string name, std::string srcName) :
    in(("in"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,lvl(("lvl"+name).c_str(), srcName)
    {};
    void bind( vfsSnkBase *a, vfsSnkInverted *b)
    {
        a->in( in );
        b->in( in );
        a->lvl( lvl );
        b->lvl( lvl );
    };
};

// GENERATED_CODE_END
