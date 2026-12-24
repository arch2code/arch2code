//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=blockD --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "external_reg_channel.h"
#include "memory_channel.h"
#include "rdy_vld_channel.h"
#include "req_ack_channel.h"
#include "status_channel.h"

export module mixed_blockD.base;
import mixed;
import mixed_mixedBlockC;
import mixed_mixedInclude;
using namespace mixed_ns;
using namespace mixed_mixedBlockC_ns;
using namespace mixed_mixedInclude_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class blockDBase : public virtual blockPortBase
{
public:
    virtual ~blockDBase() = default;
    // src ports
    // cStuffIf->uThreeCs: An interface for C
    rdy_vld_out< seeSt > cStuffIf;
    // dStuffIf->uBlockF0: An interface for D
    rdy_vld_out< dSt > dee0;
    // dStuffIf->uBlockF1: An interface for D
    rdy_vld_out< dSt > dee1;
    // dStuffIf->uBlockF0: An interface for D
    rdy_vld_out< dSt > outD;
    // blockB->reg(roBsize) A Read Only register with a structure that has a definition from an included context
    status_out< bSizeRegSt > roBsize;
    // blockB->mem(blockBTable1) Dual Port with one connection
    memory_out< bSizeSt, bigSt > blockBTable1;
    // blockB->mem(blockBTableSP) Single Port with connection
    memory_out< bSizeSt, nestedSt > blockBTableSP;

    // dst ports
    // uBlockF1->dStuffIf: An interface for D
    rdy_vld_in< dSt > inD;
    // External->aStuffIf: An interface for A
    req_ack_in< aSt, aASt > btod;
    // blockB->reg(rwD) A Read Write register
    status_in< dRegSt > rwD;
    // blockB->reg(blockBTableExt) Memory register - firmware accessible memory-mapped storage
    memory_in< bSizeSt, seeSt > blockBTableExt;
    // blockB->reg(blockBTable37Bit) External 37-bit memory register - firmware accessible with 8-byte stride
    memory_in< bSizeSt, test37BitRegSt > blockBTable37Bit;
    // blockB->reg(rwArr) A Read Write register array
    status_in< dRegSt > rwArr;
    // blockB->reg(extArr) An External register array
    sc_vector< external_reg_in< dRegSt > > extArr;

    a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };

    blockDBase(std::string name, const char * variant) :
        cStuffIf("cStuffIf")
        ,dee0("dee0")
        ,dee1("dee1")
        ,outD("outD")
        ,roBsize("roBsize")
        ,blockBTable1("blockBTable1")
        ,blockBTableSP("blockBTableSP")
        ,inD("inD")
        ,btod("btod")
        ,rwD("rwD")
        ,blockBTableExt("blockBTableExt")
        ,blockBTable37Bit("blockBTable37Bit")
        ,rwArr("rwArr")
        ,extArr("extArr", REGARR_N)
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        cStuffIf->setTimed(nsec, mode);
        dee0->setTimed(nsec, mode);
        dee1->setTimed(nsec, mode);
        outD->setTimed(nsec, mode);
        roBsize->setTimed(nsec, mode);
        blockBTable1->setTimed(nsec, mode);
        blockBTableSP->setTimed(nsec, mode);
        inD->setTimed(nsec, mode);
        btod->setTimed(nsec, mode);
        rwD->setTimed(nsec, mode);
        blockBTableExt->setTimed(nsec, mode);
        blockBTable37Bit->setTimed(nsec, mode);
        rwArr->setTimed(nsec, mode);
        for (auto & p : extArr) p->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        cStuffIf->setLogging(verbosity);
        dee0->setLogging(verbosity);
        dee1->setLogging(verbosity);
        outD->setLogging(verbosity);
        roBsize->setLogging(verbosity);
        blockBTable1->setLogging(verbosity);
        blockBTableSP->setLogging(verbosity);
        inD->setLogging(verbosity);
        btod->setLogging(verbosity);
        rwD->setLogging(verbosity);
        blockBTableExt->setLogging(verbosity);
        blockBTable37Bit->setLogging(verbosity);
        rwArr->setLogging(verbosity);
        for (auto & p : extArr) p->setLogging(verbosity);
    };
};
export class blockDInverted : public virtual blockPortBase
{
public:
    // src ports
    // cStuffIf->uThreeCs: An interface for C
    rdy_vld_in< seeSt > cStuffIf;
    // dStuffIf->uBlockF0: An interface for D
    rdy_vld_in< dSt > dee0;
    // dStuffIf->uBlockF1: An interface for D
    rdy_vld_in< dSt > dee1;
    // dStuffIf->uBlockF0: An interface for D
    rdy_vld_in< dSt > outD;
    // blockB->reg(roBsize) A Read Only register with a structure that has a definition from an included context
    status_in< bSizeRegSt > roBsize;
    // blockB->mem(blockBTable1) Dual Port with one connection
    memory_in< bSizeSt, bigSt > blockBTable1;
    // blockB->mem(blockBTableSP) Single Port with connection
    memory_in< bSizeSt, nestedSt > blockBTableSP;

    // dst ports
    // uBlockF1->dStuffIf: An interface for D
    rdy_vld_out< dSt > inD;
    // External->aStuffIf: An interface for A
    req_ack_out< aSt, aASt > btod;
    // blockB->reg(rwD) A Read Write register
    status_out< dRegSt > rwD;
    // blockB->reg(blockBTableExt) Memory register - firmware accessible memory-mapped storage
    memory_out< bSizeSt, seeSt > blockBTableExt;
    // blockB->reg(blockBTable37Bit) External 37-bit memory register - firmware accessible with 8-byte stride
    memory_out< bSizeSt, test37BitRegSt > blockBTable37Bit;
    // blockB->reg(rwArr) A Read Write register array
    status_out< dRegSt > rwArr;
    // blockB->reg(extArr) An External register array
    sc_vector< external_reg_out< dRegSt > > extArr;


    blockDInverted(std::string name) :
        cStuffIf(("cStuffIf"+name).c_str())
        ,dee0(("dee0"+name).c_str())
        ,dee1(("dee1"+name).c_str())
        ,outD(("outD"+name).c_str())
        ,roBsize(("roBsize"+name).c_str())
        ,blockBTable1(("blockBTable1"+name).c_str())
        ,blockBTableSP(("blockBTableSP"+name).c_str())
        ,inD(("inD"+name).c_str())
        ,btod(("btod"+name).c_str())
        ,rwD(("rwD"+name).c_str())
        ,blockBTableExt(("blockBTableExt"+name).c_str())
        ,blockBTable37Bit(("blockBTable37Bit"+name).c_str())
        ,rwArr(("rwArr"+name).c_str())
        ,extArr(("extArr"+name).c_str(), REGARR_N)
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        cStuffIf->setTimed(nsec, mode);
        dee0->setTimed(nsec, mode);
        dee1->setTimed(nsec, mode);
        outD->setTimed(nsec, mode);
        roBsize->setTimed(nsec, mode);
        blockBTable1->setTimed(nsec, mode);
        blockBTableSP->setTimed(nsec, mode);
        inD->setTimed(nsec, mode);
        btod->setTimed(nsec, mode);
        rwD->setTimed(nsec, mode);
        blockBTableExt->setTimed(nsec, mode);
        blockBTable37Bit->setTimed(nsec, mode);
        rwArr->setTimed(nsec, mode);
        for (auto & p : extArr) p->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        cStuffIf->setLogging(verbosity);
        dee0->setLogging(verbosity);
        dee1->setLogging(verbosity);
        outD->setLogging(verbosity);
        roBsize->setLogging(verbosity);
        blockBTable1->setLogging(verbosity);
        blockBTableSP->setLogging(verbosity);
        inD->setLogging(verbosity);
        btod->setLogging(verbosity);
        rwD->setLogging(verbosity);
        blockBTableExt->setLogging(verbosity);
        blockBTable37Bit->setLogging(verbosity);
        rwArr->setLogging(verbosity);
        for (auto & p : extArr) p->setLogging(verbosity);
    };
};
export class blockDChannels
{
public:
    // src ports
    // An interface for C
    rdy_vld_channel< seeSt > cStuffIf;
    // An interface for D
    rdy_vld_channel< dSt > dee0;
    // An interface for D
    rdy_vld_channel< dSt > dee1;
    // An interface for D
    rdy_vld_channel< dSt > outD;
    // A Read Only register with a structure that has a definition from an included context
    status_channel< bSizeRegSt > roBsize;
    // Dual Port with one connection
    memory_channel< bSizeSt, bigSt > blockBTable1;
    // Single Port with connection
    memory_channel< bSizeSt, nestedSt > blockBTableSP;

    // dst ports
    // An interface for D
    rdy_vld_channel< dSt > inD;
    // An interface for A
    req_ack_channel< aSt, aASt > btod;
    // A Read Write register
    status_channel< dRegSt > rwD;
    // Memory register - firmware accessible memory-mapped storage
    memory_channel< bSizeSt, seeSt > blockBTableExt;
    // External 37-bit memory register - firmware accessible with 8-byte stride
    memory_channel< bSizeSt, test37BitRegSt > blockBTable37Bit;
    // A Read Write register array
    status_channel< dRegSt > rwArr;
    // An External register array
    sc_vector< external_reg_channel< dRegSt > > extArr;


    blockDChannels(std::string name, std::string srcName) :
    cStuffIf(("cStuffIf"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,dee0(("dee0"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,dee1(("dee1"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,outD(("outD"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,roBsize(("roBsize"+name).c_str(), srcName, bSizeRegSt::_packedSt(0x0))
    ,blockBTable1(("blockBTable1"+name).c_str(), srcName)
    ,blockBTableSP(("blockBTableSP"+name).c_str(), srcName)
    ,inD(("inD"+name).c_str(), srcName, BACKPRESSURE_ALLOWED)
    ,btod(("btod"+name).c_str(), srcName)
    ,rwD(("rwD"+name).c_str(), srcName, dRegSt::_packedSt(0x0))
    ,blockBTableExt(("blockBTableExt"+name).c_str(), srcName)
    ,blockBTable37Bit(("blockBTable37Bit"+name).c_str(), srcName)
    ,rwArr(("rwArr"+name).c_str(), srcName, dRegSt::_packedSt(0x0))
    ,extArr(("extArr"+name).c_str(), REGARR_N, [&](const char * nm, size_t) { return new external_reg_channel< dRegSt >(nm, srcName, dRegSt::_packedSt(0x0)); })
    {};
    void bind( blockDBase *a, blockDInverted *b)
    {
        a->cStuffIf( cStuffIf );
        b->cStuffIf( cStuffIf );
        a->dee0( dee0 );
        b->dee0( dee0 );
        a->dee1( dee1 );
        b->dee1( dee1 );
        a->outD( outD );
        b->outD( outD );
        a->roBsize( roBsize );
        b->roBsize( roBsize );
        a->blockBTable1( blockBTable1 );
        b->blockBTable1( blockBTable1 );
        a->blockBTableSP( blockBTableSP );
        b->blockBTableSP( blockBTableSP );
        a->inD( inD );
        b->inD( inD );
        a->btod( btod );
        b->btod( btod );
        a->rwD( rwD );
        b->rwD( rwD );
        a->blockBTableExt( blockBTableExt );
        b->blockBTableExt( blockBTableExt );
        a->blockBTable37Bit( blockBTable37Bit );
        b->blockBTable37Bit( blockBTable37Bit );
        a->rwArr( rwArr );
        b->rwArr( rwArr );
        a->extArr.bind( extArr );
        b->extArr.bind( extArr );
    };
};

// GENERATED_CODE_END
