//

// GENERATED_CODE_PARAM --block=vcgTop --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "rdy_vld_channel.h"
#include "status_channel.h"

export module vlCosimGaps_vcgTop.base;
import vlCosimGaps_vcg;
using namespace vlCosimGaps_vcg_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class vcgTopBase : public virtual blockPortBase
{
public:
    virtual ~vcgTopBase() = default;


    vcgTopBase(std::string name, const char * variant)
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
    };
};
export class vcgTopInverted : public virtual blockPortBase
{
public:


    vcgTopInverted(std::string name)
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
    };
};
export class vcgTopChannels
{
public:


    vcgTopChannels(std::string name, std::string srcName)
    {};
    void bind( vcgTopBase *a, vcgTopInverted *b)
    {
    };
};

// GENERATED_CODE_END
