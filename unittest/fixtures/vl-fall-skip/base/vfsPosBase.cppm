//

// GENERATED_CODE_PARAM --block=vfsPos --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "rdy_vld_channel.h"
#include "status_channel.h"

export module vlFallSkip_vfsPos.base;
import vlFallSkip_vfs;
using namespace vlFallSkip_vfs_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class vfsPosBase : public virtual blockPortBase
{
public:
    virtual ~vfsPosBase() = default;
    // src ports
    // vfsOutIf->uSnkP: One beat per clock out of a leaf
    rdy_vld_out< vfsOutSt > out;
    // vfsLvlIf->uSnkP: A level the leaf drives; the sink logs each value it sees
    status_out< vfsLvlSt > lvl;

    // dst ports
    // uSrcP->vfsInIf: Samples into a leaf
    rdy_vld_in< vfsInSt > in;


    vfsPosBase(std::string name, const char * variant) :
        out("out")
        ,lvl("lvl")
        ,in("in")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        out->setTimed(nsec, mode);
        lvl->setTimed(nsec, mode);
        in->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        out->setLogging(verbosity);
        lvl->setLogging(verbosity);
        in->setLogging(verbosity);
    };
};
export class vfsPosInverted : public virtual blockPortBase
{
public:
    // src ports
    // vfsOutIf->uSnkP: One beat per clock out of a leaf
    rdy_vld_in< vfsOutSt > out;
    // vfsLvlIf->uSnkP: A level the leaf drives; the sink logs each value it sees
    status_in< vfsLvlSt > lvl;

    // dst ports
    // uSrcP->vfsInIf: Samples into a leaf
    rdy_vld_out< vfsInSt > in;


    vfsPosInverted(std::string name) :
        out(("out"+name).c_str())
        ,lvl(("lvl"+name).c_str())
        ,in(("in"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        out->setTimed(nsec, mode);
        lvl->setTimed(nsec, mode);
        in->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        out->setLogging(verbosity);
        lvl->setLogging(verbosity);
        in->setLogging(verbosity);
    };
};
export class vfsPosChannels
{
public:
    // src ports
    // One beat per clock out of a leaf
    rdy_vld_channel< vfsOutSt > out;
    // A level the leaf drives; the sink logs each value it sees
    status_channel< vfsLvlSt > lvl;

    // dst ports
    // Samples into a leaf
    rdy_vld_channel< vfsInSt > in;


    vfsPosChannels(std::string name, std::string srcName) :
    out(("out"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,lvl(("lvl"+name).c_str(), srcName)
    ,in(("in"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    {};
    void bind( vfsPosBase *a, vfsPosInverted *b)
    {
        a->out( out );
        b->out( out );
        a->lvl( lvl );
        b->lvl( lvl );
        a->in( in );
        b->in( in );
    };
};

// GENERATED_CODE_END
