//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=ipLeaf --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "blockBase.h"

export module ip_test_ipLeaf.base;
import ip_test_ipLeaf;
using namespace ip_test_ipLeaf_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export template<typename Config>
class ipLeafBase : public virtual blockPortBase
{
public:
    virtual ~ipLeafBase() = default;
    static constexpr auto LEAF_DATA_WIDTH = Config::LEAF_DATA_WIDTH;
    static constexpr auto LEAF_MEM_DEPTH = Config::LEAF_MEM_DEPTH;

    a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };

    ipLeafBase(std::string name, const char * variant)
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
    };
    using ipLeafMemAddrT = ipLeafMemAddrT<Config>;
    using ipLeafDataT = ipLeafDataT<Config>;
    using ipLeafMemSt = ipLeafMemSt<Config>;
    using ipLeafMemAddrSt = ipLeafMemAddrSt<Config>;
};
export template<typename Config>
class ipLeafInverted : public virtual blockPortBase
{
public:


    ipLeafInverted(std::string name)
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
    };
};
export template<typename Config>
class ipLeafChannels
{
public:


    ipLeafChannels(std::string name, std::string srcName)
    {};
    void bind( ipLeafBase<Config> *a, ipLeafInverted<Config> *b)
    {
    };
};

// GENERATED_CODE_END
