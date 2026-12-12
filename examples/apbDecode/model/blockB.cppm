//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=blockB --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "apb_channel.h"
#include "addressMap.h"
#include "hwRegister.h"
#include "hwMemory.h"
// GENERATED_CODE_END
#include "regAddresses.h"
// user #includes here
// GENERATED_CODE_BEGIN --template=moduleExport
export module apbDecode_blockB.block;
import apbDecode_blockB.base;
import apbDecode;
// GENERATED_CODE_END
// user imports here
// GENERATED_CODE_BEGIN --template=classDecl
using namespace apbDecode_ns;
export SC_MODULE(blockB), public blockBase, public blockBBase
{
private:
    void regHandler(void);
    addressMap _a2cRegs;

public:

    //registers
    hwRegister< un0BRegSt, 4 > rwUn0B; // A unaligned three bytes Read Write register
    hwRegister< aSizeRegSt, 4, true > roB; // A Read Only register
    hwRegister< alignRegSt, 4 > rwAlign; // A Read Write register whose fields align pads
    hwRegister< rsvdRegSt, 4, true > roRsvd; // A Read Only register with a reserved field, driven from rwAlign
    hwRegister< un0ExtRegSt, 4, false, true > woB; // A Write Only register; reads return 0
    hwRegister< un0ExtRegSt, 4, true > roWoEcho; // A Read Only register blockB drives from woB
    hwRegister< onceSt, 8, false, false, true > w1B; // A Write Once register wider than the bus; each field takes its first write after reset
    hwRegister< un0ExtRegSt, 4, false, true, true > wo1B; // A Write Once register whose reads return 0
    hwRegister< un0ExtRegSt, 4, true > roWo1Echo; // A Read Only register blockB drives from wo1B
    hwRegister< alignRegSt, 4, false, false, true > w1Align; // A Write Once register whose align padding is Reserved fields, each write-once
    std::array< hwRegister< arrRegSt, 4, false, false, true >, REGARR_N > w1Arr; // A Write Once register array

    memories mems;
    //memories
    hwMemory< bMemSt > blockBTable;

    blockB(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~blockB() override = default;
    void setTimed(int nsec, timedDelayMode mode) override
    {
        blockBBase::setTimed(nsec, mode);
        mems.setTimed(nsec, mode);
    }

    // GENERATED_CODE_END
    // block implementation members

private:
    // roRsvd carries rwAlign.mid in hi and rwAlign.tag in lo, as the RTL drives it.
    void rsvdDrive();
};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(blockB);

// === Block factory registration (blockB) ===
void register_blockB_variants() {
    instanceFactory::registerBlock("blockB_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<blockB>(blockName, variant, bbMode)); }, "", "apbDecode");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _blockB_registered = (register_blockB_variants(), 0);
} // namespace
// === End block factory registration ===

void blockB::regHandler(void) { //handle register decode
    registerHandler< apbAddrSt, apbDataSt >(_a2cRegs, apbReg, (1<<(10))-1); }

blockB::blockB(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("blockB", name(), bbMode)
        ,blockBBase(name(), variant)
        ,_a2cRegs(log_)
        ,rwUn0B(un0BRegSt::_packedSt(0x0))
        ,roB()
        ,rwAlign(alignRegSt::_packedSt(0x0))
        ,roRsvd()
        ,woB(un0ExtRegSt::_packedSt(0x0))
        ,roWoEcho()
        ,w1B(onceSt::_packedSt(0xa5a5a5a5), std::string(this->name()) + ".w1B", {{"hi", 47, 32}, {"mid", 31, 16}, {"lo", 15, 0}})
        ,wo1B(un0ExtRegSt::_packedSt(0x0), std::string(this->name()) + ".wo1B", {{"fa", 31, 24}, {"fb", 23, 8}, {"fc", 7, 0}})
        ,roWo1Echo()
        ,w1Align(alignRegSt::_packedSt(0x0), std::string(this->name()) + ".w1Align", {{"hi", 31, 24}, {"reserved1", 23, 20}, {"tag", 19, 16}, {"mid", 15, 8}, {"reserved0", 7, 3}, {"lo", 2, 0}})
        ,w1Arr{ { {arrRegSt::_packedSt(0x0), std::string(this->name()) + ".w1Arr[0]", {{"d", 15, 0}}}, {arrRegSt::_packedSt(0x0), std::string(this->name()) + ".w1Arr[1]", {{"d", 15, 0}}}, {arrRegSt::_packedSt(0x0), std::string(this->name()) + ".w1Arr[2]", {{"d", 15, 0}}}, {arrRegSt::_packedSt(0x0), std::string(this->name()) + ".w1Arr[3]", {{"d", 15, 0}}} } }
        ,blockBTable(name(), "blockBTable", mems, MEMORYB_WORDS)
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    // Generated register/memory address offsets
    constexpr uint64_t REG_ADDR_BLOCKB_BLOCKBTABLE = 0x0;
    constexpr uint64_t REG_ADDR_BLOCKB_W1ARR = 0x200;
    constexpr uint64_t REG_ADDR_BLOCKB_W1ARR_STRIDE = 0x8;
    constexpr uint64_t REG_ADDR_BLOCKB_RWUN0B = 0x220;
    constexpr uint64_t REG_ADDR_BLOCKB_ROB = 0x228;
    constexpr uint64_t REG_ADDR_BLOCKB_RWALIGN = 0x230;
    constexpr uint64_t REG_ADDR_BLOCKB_RORSVD = 0x238;
    constexpr uint64_t REG_ADDR_BLOCKB_WOB = 0x240;
    constexpr uint64_t REG_ADDR_BLOCKB_ROWOECHO = 0x248;
    constexpr uint64_t REG_ADDR_BLOCKB_W1B = 0x250;
    constexpr uint64_t REG_ADDR_BLOCKB_WO1B = 0x258;
    constexpr uint64_t REG_ADDR_BLOCKB_ROWO1ECHO = 0x260;
    constexpr uint64_t REG_ADDR_BLOCKB_W1ALIGN = 0x268;

    // register memories for FW access
    _a2cRegs.addMemory( REG_ADDR_BLOCKB_BLOCKBTABLE, bMemSt::_byteWidth, MEMORYB_WORDS, std::string(this->name()) + ".blockBTable", &blockBTable);
    // register registers for FW access
    for (uint32_t i = 0; i < REGARR_N; i++)
        _a2cRegs.addRegister( REG_ADDR_BLOCKB_W1ARR + i * REG_ADDR_BLOCKB_W1ARR_STRIDE, 2, std::format("w1Arr[{}]", i), &w1Arr[i] );
    _a2cRegs.addRegister( REG_ADDR_BLOCKB_RWUN0B, 3, "rwUn0B", &rwUn0B );
    _a2cRegs.addRegister( REG_ADDR_BLOCKB_ROB, 4, "roB", &roB );
    _a2cRegs.addRegister( REG_ADDR_BLOCKB_RWALIGN, 4, "rwAlign", &rwAlign );
    _a2cRegs.addRegister( REG_ADDR_BLOCKB_RORSVD, 2, "roRsvd", &roRsvd );
    _a2cRegs.addRegister( REG_ADDR_BLOCKB_WOB, 4, "woB", &woB );
    _a2cRegs.addRegister( REG_ADDR_BLOCKB_ROWOECHO, 4, "roWoEcho", &roWoEcho );
    _a2cRegs.addRegister( REG_ADDR_BLOCKB_W1B, 6, "w1B", &w1B );
    _a2cRegs.addRegister( REG_ADDR_BLOCKB_WO1B, 4, "wo1B", &wo1B );
    _a2cRegs.addRegister( REG_ADDR_BLOCKB_ROWO1ECHO, 4, "roWo1Echo", &roWo1Echo );
    _a2cRegs.addRegister( REG_ADDR_BLOCKB_W1ALIGN, 4, "w1Align", &w1Align );
    SC_THREAD(regHandler);
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
    // The bus thread calls the handler after it stores the word, so roRsvd follows every rwAlign write.
    rwAlign.setWriteErrorHandler([this](uint64_t, uint32_t) { rsvdDrive(); return false; });
    // roWoEcho and roWo1Echo show firmware the values blockB holds in woB and wo1B, whose reads return 0.
    woB.setWriteErrorHandler([this](uint64_t, uint32_t) { roWoEcho.write(woB.read()); return false; });
    wo1B.setWriteErrorHandler([this](uint64_t, uint32_t) { roWo1Echo.write(wo1B.read()); return false; });
};

void blockB::rsvdDrive() {
    alignRegSt a = rwAlign.read();
    rsvdRegSt r;
    r.hi = a.mid;
    r.rsvd = 0;
    r.lo = a.tag;
    roRsvd.write(r);
}

