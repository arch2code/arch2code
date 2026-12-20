//

// GENERATED_CODE_PARAM --block=vfsTop --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "rdy_vld_channel.h"
#include "status_channel.h"

export module vlFallSkip_vfsTop.base;
import vlFallSkip_vfs;
using namespace vlFallSkip_vfs_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class vfsTopBase : public virtual blockPortBase
{
public:
    virtual ~vfsTopBase() = default;


    vfsTopBase(std::string name, const char * variant)
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
    };
};
export class vfsTopInverted : public virtual blockPortBase
{
public:


    vfsTopInverted(std::string name)
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
    };
};
export class vfsTopChannels
{
public:


    vfsTopChannels(std::string name, std::string srcName)
    {};
    void bind( vfsTopBase *a, vfsTopInverted *b)
    {
    };
};

// GENERATED_CODE_END
