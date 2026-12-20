//

// GENERATED_CODE_PARAM --block=vfsSrc --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "rdy_vld_channel.h"

export module vlFallSkip_vfsSrc.base;
import vlFallSkip_vfs;
using namespace vlFallSkip_vfs_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class vfsSrcBase : public virtual blockPortBase
{
public:
    virtual ~vfsSrcBase() = default;
    // src ports
    // vfsInIf->uPos: Samples into a leaf
    rdy_vld_out< vfsInSt > out;


    vfsSrcBase(std::string name, const char * variant) :
        out("out")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        out->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        out->setLogging(verbosity);
    };
};
export class vfsSrcInverted : public virtual blockPortBase
{
public:
    // src ports
    // vfsInIf->uPos: Samples into a leaf
    rdy_vld_in< vfsInSt > out;


    vfsSrcInverted(std::string name) :
        out(("out"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        out->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        out->setLogging(verbosity);
    };
};
export class vfsSrcChannels
{
public:
    // src ports
    // Samples into a leaf
    rdy_vld_channel< vfsInSt > out;


    vfsSrcChannels(std::string name, std::string srcName) :
    out(("out"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    {};
    void bind( vfsSrcBase *a, vfsSrcInverted *b)
    {
        a->out( out );
        b->out( out );
    };
};

// GENERATED_CODE_END
