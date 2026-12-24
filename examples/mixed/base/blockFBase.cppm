//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=blockF --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "external_reg_channel.h"
#include "rdy_vld_channel.h"
#include "status_channel.h"

export module mixed_blockF.base;
import mixed_mixedBlockC;
import mixed;
using namespace mixed_mixedBlockC_ns;
using namespace mixed_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export template<typename Config>
class blockFBase : public virtual blockPortBase
{
public:
    virtual ~blockFBase() = default;
    static constexpr auto bob = Config::bob;
    static constexpr auto fred = Config::fred;
    // src ports
    // cStuffIf->uThreeCs: An interface for C
    rdy_vld_out< seeSt > cStuffIf;
    // dStuffIf->uBlockF1: An interface for D
    rdy_vld_out< dSt > dSout;
    // blockB->reg(roFArr) A Read Only register array with one element per blockF instance
    status_out< dRegSt > roFArr;

    // dst ports
    // uBlockD->dStuffIf: An interface for D
    rdy_vld_in< dSt > dStuffIf;
    // uBlockD->dStuffIf: An interface for D
    rdy_vld_in< dSt > dSin;
    // blockB->reg(rwD) A Read Write register
    status_in< dRegSt > rwD;
    // blockB->reg(rwArr) A Read Write register array
    sc_vector< status_in< dRegSt > > rwArr;
    // blockB->reg(extFArr) An External register array with one element per blockF instance
    external_reg_in< dRegSt > extFArr;

    a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };

    blockFBase(std::string name, const char * variant) :
        cStuffIf("cStuffIf")
        ,dSout("dSout")
        ,roFArr("roFArr")
        ,dStuffIf("dStuffIf")
        ,dSin("dSin")
        ,rwD("rwD")
        ,rwArr("rwArr", REGARR_N)
        ,extFArr("extFArr")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        cStuffIf->setTimed(nsec, mode);
        dSout->setTimed(nsec, mode);
        roFArr->setTimed(nsec, mode);
        dStuffIf->setTimed(nsec, mode);
        dSin->setTimed(nsec, mode);
        rwD->setTimed(nsec, mode);
        for (auto & p : rwArr) p->setTimed(nsec, mode);
        extFArr->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        cStuffIf->setLogging(verbosity);
        dSout->setLogging(verbosity);
        roFArr->setLogging(verbosity);
        dStuffIf->setLogging(verbosity);
        dSin->setLogging(verbosity);
        rwD->setLogging(verbosity);
        for (auto & p : rwArr) p->setLogging(verbosity);
        extFArr->setLogging(verbosity);
    };
};
export template<typename Config>
class blockFInverted : public virtual blockPortBase
{
public:
    // src ports
    // cStuffIf->uThreeCs: An interface for C
    rdy_vld_in< seeSt > cStuffIf;
    // dStuffIf->uBlockF1: An interface for D
    rdy_vld_in< dSt > dSout;
    // blockB->reg(roFArr) A Read Only register array with one element per blockF instance
    status_in< dRegSt > roFArr;

    // dst ports
    // uBlockD->dStuffIf: An interface for D
    rdy_vld_out< dSt > dStuffIf;
    // uBlockD->dStuffIf: An interface for D
    rdy_vld_out< dSt > dSin;
    // blockB->reg(rwD) A Read Write register
    status_out< dRegSt > rwD;
    // blockB->reg(rwArr) A Read Write register array
    sc_vector< status_out< dRegSt > > rwArr;
    // blockB->reg(extFArr) An External register array with one element per blockF instance
    external_reg_out< dRegSt > extFArr;


    blockFInverted(std::string name) :
        cStuffIf(("cStuffIf"+name).c_str())
        ,dSout(("dSout"+name).c_str())
        ,roFArr(("roFArr"+name).c_str())
        ,dStuffIf(("dStuffIf"+name).c_str())
        ,dSin(("dSin"+name).c_str())
        ,rwD(("rwD"+name).c_str())
        ,rwArr(("rwArr"+name).c_str(), REGARR_N)
        ,extFArr(("extFArr"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        cStuffIf->setTimed(nsec, mode);
        dSout->setTimed(nsec, mode);
        roFArr->setTimed(nsec, mode);
        dStuffIf->setTimed(nsec, mode);
        dSin->setTimed(nsec, mode);
        rwD->setTimed(nsec, mode);
        for (auto & p : rwArr) p->setTimed(nsec, mode);
        extFArr->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        cStuffIf->setLogging(verbosity);
        dSout->setLogging(verbosity);
        roFArr->setLogging(verbosity);
        dStuffIf->setLogging(verbosity);
        dSin->setLogging(verbosity);
        rwD->setLogging(verbosity);
        for (auto & p : rwArr) p->setLogging(verbosity);
        extFArr->setLogging(verbosity);
    };
};
export template<typename Config>
class blockFChannels
{
public:
    // src ports
    // An interface for C
    rdy_vld_channel< seeSt > cStuffIf;
    // An interface for D
    rdy_vld_channel< dSt > dSout;
    // A Read Only register array with one element per blockF instance
    status_channel< dRegSt > roFArr;

    // dst ports
    // An interface for D
    rdy_vld_channel< dSt > dStuffIf;
    // An interface for D
    rdy_vld_channel< dSt > dSin;
    // A Read Write register
    status_channel< dRegSt > rwD;
    // A Read Write register array
    sc_vector< status_channel< dRegSt > > rwArr;
    // An External register array with one element per blockF instance
    external_reg_channel< dRegSt > extFArr;


    blockFChannels(std::string name, std::string srcName) :
    cStuffIf(("cStuffIf"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,dSout(("dSout"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,roFArr(("roFArr"+name).c_str(), srcName, dRegSt::_packedSt(0x0))
    ,dStuffIf(("dStuffIf"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,dSin(("dSin"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,rwD(("rwD"+name).c_str(), srcName, dRegSt::_packedSt(0x0))
    ,rwArr(("rwArr"+name).c_str(), REGARR_N, [&](const char * nm, size_t) { return new status_channel< dRegSt >(nm, srcName, dRegSt::_packedSt(0x0)); })
    ,extFArr(("extFArr"+name).c_str(), srcName, dRegSt::_packedSt(0x0))
    {};
    void bind( blockFBase<Config> *a, blockFInverted<Config> *b)
    {
        a->cStuffIf( cStuffIf );
        b->cStuffIf( cStuffIf );
        a->dSout( dSout );
        b->dSout( dSout );
        a->roFArr( roFArr );
        b->roFArr( roFArr );
        a->dStuffIf( dStuffIf );
        b->dStuffIf( dStuffIf );
        a->dSin( dSin );
        b->dSin( dSin );
        a->rwD( rwD );
        b->rwD( rwD );
        a->rwArr.bind( rwArr );
        b->rwArr.bind( rwArr );
        a->extFArr( extFArr );
        b->extFArr( extFArr );
    };
};

// GENERATED_CODE_END
