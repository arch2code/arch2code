//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=subSys --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "ahb_channel.h"

export module ahbDecode_subSys.base;
import ahbDecode;
using namespace ahbDecode_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class subSysBase : public virtual blockPortBase
{
public:
    virtual ~subSysBase() = default;
    // dst ports
    // uRouter->ahbReg: CPU access to the registers in the design
    ahb_in< ahbRegAddrSt, ahbRegDataSt > ahbReg;

    a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };

    subSysBase(std::string name, const char * variant) :
        ahbReg("ahbReg")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        ahbReg->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        ahbReg->setLogging(verbosity);
    };
};
export class subSysInverted : public virtual blockPortBase
{
public:
    // dst ports
    // uRouter->ahbReg: CPU access to the registers in the design
    ahb_out< ahbRegAddrSt, ahbRegDataSt > ahbReg;


    subSysInverted(std::string name) :
        ahbReg(("ahbReg"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        ahbReg->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        ahbReg->setLogging(verbosity);
    };
};
export class subSysChannels
{
public:
    // dst ports
    // CPU access to the registers in the design
    ahb_channel< ahbRegAddrSt, ahbRegDataSt > ahbReg;


    subSysChannels(std::string name, std::string srcName) :
    ahbReg(("ahbReg"+name).c_str(), srcName)
    {};
    void bind( subSysBase *a, subSysInverted *b)
    {
        a->ahbReg( ahbReg );
        b->ahbReg( ahbReg );
    };
};

// GENERATED_CODE_END
