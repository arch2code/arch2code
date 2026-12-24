//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=blockC --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "rdy_vld_channel.h"

export module mixed_blockC.base;
import mixed_mixedBlockC;
using namespace mixed_mixedBlockC_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class blockCBase : public virtual blockPortBase
{
public:
    virtual ~blockCBase() = default;
    // dst ports
    // uBlockA->cStuffIf: An interface for C
    rdy_vld_in< seeSt > see;

    a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };

    blockCBase(std::string name, const char * variant) :
        see("see")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        see->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        see->setLogging(verbosity);
    };
};
export class blockCInverted : public virtual blockPortBase
{
public:
    // dst ports
    // uBlockA->cStuffIf: An interface for C
    rdy_vld_out< seeSt > see;


    blockCInverted(std::string name) :
        see(("see"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        see->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        see->setLogging(verbosity);
    };
};
export class blockCChannels
{
public:
    // dst ports
    // An interface for C
    rdy_vld_channel< seeSt > see;


    blockCChannels(std::string name, std::string srcName) :
    see(("see"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    {};
    void bind( blockCBase *a, blockCInverted *b)
    {
        a->see( see );
        b->see( see );
    };
};

// GENERATED_CODE_END
