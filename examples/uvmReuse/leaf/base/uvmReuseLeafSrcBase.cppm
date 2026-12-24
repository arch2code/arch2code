//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=uvmReuseLeafSrc --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "rdy_vld_channel.h"

export module uvmReuseLeaf_uvmReuseLeafSrc.base;
import uvmReuseLeaf;
using namespace uvmReuseLeaf_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class uvmReuseLeafSrcBase : public virtual blockPortBase
{
public:
    virtual ~uvmReuseLeafSrcBase() = default;
    // src ports
    // uvmReuseStreamIf->u_uvmReuseLeaf: Packets, one word per beat
    rdy_vld_out< uvmReuseBeatSt > out;

    a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };

    uvmReuseLeafSrcBase(std::string name, const char * variant) :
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
export class uvmReuseLeafSrcInverted : public virtual blockPortBase
{
public:
    // src ports
    // uvmReuseStreamIf->u_uvmReuseLeaf: Packets, one word per beat
    rdy_vld_in< uvmReuseBeatSt > out;


    uvmReuseLeafSrcInverted(std::string name) :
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
export class uvmReuseLeafSrcChannels
{
public:
    // src ports
    // Packets, one word per beat
    rdy_vld_channel< uvmReuseBeatSt > out;


    uvmReuseLeafSrcChannels(std::string name, std::string srcName) :
    out(("out"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    {};
    void bind( uvmReuseLeafSrcBase *a, uvmReuseLeafSrcInverted *b)
    {
        a->out( out );
        b->out( out );
    };
};

// GENERATED_CODE_END
