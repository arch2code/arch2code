//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=cpu --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "apb_channel.h"
// GENERATED_CODE_END
#include "regAddresses.h"
#include "testController.h"
// user #includes here
#include "q_assert.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module apbDecode_cpu.block;
import apbDecode_cpu.base;
import apbDecode;
// GENERATED_CODE_END
// user imports here
import a2c.endOfTest;
// GENERATED_CODE_BEGIN --template=classDecl
using namespace apbDecode_ns;
export SC_MODULE(cpu), public blockBase, public cpuBase
{
private:

public:

    cpu(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~cpu() override = default;

    // GENERATED_CODE_END
    // block implementation members
    // Time for a verilated block to leave its reset.
    static constexpr int RTL_SETTLE_NS = 20;
    // The bits of field d of arrRegSt: unpacking all ones masks each field to its own width.
    static inline const uint32_t D_MASK = [] { arrRegSt m; m.unpack(arrRegSt::_packedSt(~arrRegSt::_packedSt(0))); return uint32_t(m.d); }();

    void test_apbDecode(void);
    void endOfTestThread(void);
    void memAccessTest(void);
    void test_reg_cpu_arr(void);
    void test_reg_align(void);
    void test_reg_access_types(void);

    void writeBlockATable0Mem(const int, aMemSt &);
    void readBlockATable0Mem(const int, aMemSt &);
    void writeBlockATable1Mem(const int, aMemSt &);
    void readBlockATable1Mem(const int, aMemSt &);
    void writeBlockBTableMem(const int, bMemSt &);
    void readBlockBTableMem(const int, bMemSt &);
};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(cpu);

// === Block factory registration (cpu) ===
void register_cpu_variants() {
    instanceFactory::registerBlock("cpu_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<cpu>(blockName, variant, bbMode)); }, "", "apbDecode");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _cpu_registered = (register_cpu_variants(), 0);
} // namespace
// === End block factory registration ===

cpu::cpu(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("cpu", name(), bbMode)
        ,cpuBase(name(), variant)
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
    ADD_TEST(test_apbDecode);
    ADD_TEST(test_reg_cpu_arr);
    SC_THREAD(endOfTestThread);
};

void cpu::endOfTestThread(void)
{
    endOfTest eot(true);
    testController::GetInstance().wait_all_tests_complete();
    eot.setEndOfTest(true);
}

void cpu::test_apbDecode(void)
{
    apbAddrSt addr;
    apbDataSt writeData;
    apbDataSt readData;
    addr.address = BASE_ADDR_UBLOCKB + REG_BLOCKB_RWUN0B;
    writeData.data = 0x1;
    apbReg->request(true, addr, writeData);
    apbReg->request(false, addr, readData);
    Q_ASSERT(readData.data == writeData.data, "readData.data == writeData.data");
    apbReg->request(false, addr, readData);
    writeData.data = 0x0;
    apbReg->request(true, addr, writeData);
    apbReg->request(false, addr, readData);
    Q_ASSERT(readData.data == writeData.data, "readData.data == writeData.data");
    addr.address = BASE_ADDR_UBLOCKA + REG_BLOCKA_EXTA;
    apbReg->request(false, addr, readData);
    Q_ASSERT(readData.data == 0x61123463, std::format("extA seed got {:#x}", (uint64_t)readData.data));
    writeData.data = 0xdeadbeef;
    apbReg->request(true, addr, writeData);
    apbReg->request(false, addr, readData);
    Q_ASSERT(readData.data == 0xdeadbeef, std::format("extA readback got {:#x}", (uint64_t)readData.data));

    memAccessTest();
    test_reg_align();
    test_reg_access_types();
}

// rwAlign stores every bit, padding included. Its fields sit at the bits align gives them, and blockB copies
// mid and tag into roRsvd around a reserved nibble.
void cpu::test_reg_align(void)
{
    apbAddrSt addr;
    apbDataSt wr, rd;
    addr.address = BASE_ADDR_UBLOCKB + REG_BLOCKB_RWALIGN;
    wr.data = 0xdeadbeef;
    apbReg->request(true, addr, wr);
    apbReg->request(false, addr, rd);
    Q_ASSERT(rd.data == 0xdeadbeef, std::format("rwAlign readback got {:#x}", (uint64_t)rd.data));
    alignRegSt a;
    a.unpack(alignRegSt::_packedSt(rd.data));
    Q_ASSERT(a.hi == 0xde, std::format("rwAlign.hi [31:24] got {:#x}", (uint64_t)a.hi));
    Q_ASSERT(a.reserved1 == 0xa, std::format("rwAlign.reserved1 [23:20] got {:#x}", (uint64_t)a.reserved1));
    Q_ASSERT(a.tag == 0xd, std::format("rwAlign.tag [19:16] got {:#x}", (uint64_t)a.tag));
    Q_ASSERT(a.mid == 0xbe, std::format("rwAlign.mid [15:8] got {:#x}", (uint64_t)a.mid));
    Q_ASSERT(a.reserved0 == 0x1d, std::format("rwAlign.reserved0 [7:3] got {:#x}", (uint64_t)a.reserved0));
    Q_ASSERT(a.lo == 0x7, std::format("rwAlign.lo [2:0] got {:#x}", (uint64_t)a.lo));
    addr.address = BASE_ADDR_UBLOCKB + REG_BLOCKB_RORSVD;
    apbReg->request(false, addr, rd);
    Q_ASSERT(rd.data == 0xbe0d, std::format("roRsvd got {:#x} want 0xbe0d", (uint64_t)rd.data));
    log_.logPrint("CPU aligned and reserved register field check success", LOG_ALWAYS);
}

// woB reads 0 while blockB holds each value written. Each field of w1B takes
// its first write after reset and drops later ones; a write to word 0 writes
// mid and lo, a write to word 1 writes hi. wo1B drops its second write and
// reads 0. roWoEcho and roWo1Echo show what blockB holds. The Reserved fields
// of w1Align are write-once too, and each element of w1Arr has its own flags.
void cpu::test_reg_access_types(void)
{
    apbAddrSt addr;
    apbDataSt wr, rd;
    auto write = [&](uint64_t offset, uint32_t data) {
        addr.address = BASE_ADDR_UBLOCKB + offset;
        wr.data = data;
        apbReg->request(true, addr, wr);
    };
    auto expect = [&](uint64_t offset, uint32_t want, const char *what) {
        addr.address = BASE_ADDR_UBLOCKB + offset;
        apbReg->request(false, addr, rd);
        Q_ASSERT(rd.data == want, std::format("{} got {:#x} want {:#x}", what, (uint64_t)rd.data, want));
    };

    write(REG_BLOCKB_WOB, 0x12345678);
    expect(REG_BLOCKB_WOB, 0, "woB read");
    expect(REG_BLOCKB_ROWOECHO, 0x12345678, "roWoEcho after a woB write");
    write(REG_BLOCKB_WOB, 0x9abcdef0);
    expect(REG_BLOCKB_ROWOECHO, 0x9abcdef0, "roWoEcho after a second woB write");

    expect(REG_BLOCKB_W1B, 0xa5a5a5a5, "w1B word 0 at reset");
    write(REG_BLOCKB_W1B, 0x11112222);
    write(REG_BLOCKB_W1B, 0x33334444);
    expect(REG_BLOCKB_W1B, 0x11112222, "w1B word 0 after a second write");
    expect(REG_BLOCKB_W1B + 4, 0, "w1B word 1 before its first write");
    write(REG_BLOCKB_W1B + 4, 0x5555);
    write(REG_BLOCKB_W1B + 4, 0x6666);
    expect(REG_BLOCKB_W1B + 4, 0x5555, "w1B word 1 after a second write");

    write(REG_BLOCKB_WO1B, 0xcafef00d);
    write(REG_BLOCKB_WO1B, 0x0badf00d);
    expect(REG_BLOCKB_WO1B, 0, "wo1B read");
    expect(REG_BLOCKB_ROWO1ECHO, 0xcafef00d, "roWo1Echo after two wo1B writes");

    write(REG_BLOCKB_W1ALIGN, 0xdeadbeef);
    write(REG_BLOCKB_W1ALIGN, 0x21524110);
    expect(REG_BLOCKB_W1ALIGN, 0xdeadbeef, "w1Align, Reserved fields included, after a second write");

    for (uint32_t i = 0; i < REGARR_N; i++)
    {
        write(REG_BLOCKB_W1ARR + i * REG_BLOCKB_W1ARR_STRIDE, 0x100 + i);
    }
    for (uint32_t i = 0; i < REGARR_N; i++)
    {
        write(REG_BLOCKB_W1ARR + i * REG_BLOCKB_W1ARR_STRIDE, 0xffff);
        expect(REG_BLOCKB_W1ARR + i * REG_BLOCKB_W1ARR_STRIDE, 0x100 + i, "w1Arr element after a second write");
    }
    log_.logPrint("CPU wo, w1 and wo1 register check success", LOG_ALWAYS);
}

std::array<aMemSt, MEMORYA_WORDS>  aTableData0_ = {{
    aMemSt(sc_bv<63>(0x0617ed57089d9dd8)), aMemSt(sc_bv<63>(0x00e1111176b48444)), aMemSt(sc_bv<63>(0xc695507f0721c20c)), aMemSt(sc_bv<63>(0xa9787eb627ba61ce)),
    aMemSt(sc_bv<63>(0x3d9316874d65a751)), aMemSt(sc_bv<63>(0x7e14fd9e64eaa6dd)), aMemSt(sc_bv<63>(0x30f6175fdd4a9768)), aMemSt(sc_bv<63>(0xb92c463b00c783d6)),
    aMemSt(sc_bv<63>(0x5f36b26d40beb726)), aMemSt(sc_bv<63>(0x59099386bf2035d0)), aMemSt(sc_bv<63>(0x3de22bac8fdb39c3)), aMemSt(sc_bv<63>(0x03cdcc6b6ba930fc)),
    aMemSt(sc_bv<63>(0x4537798ed3264c5e)), aMemSt(sc_bv<63>(0x438a961f78d16d62)), aMemSt(sc_bv<63>(0x968daae93a7170fe)), aMemSt(sc_bv<63>(0xfb46e2a569dafdf4)),
    aMemSt(sc_bv<63>(0xbe8bd93ad728dfdc)), aMemSt(sc_bv<63>(0x3500da5e40b57a8c)), aMemSt(sc_bv<63>(0x0a6f54c648de9a9c))
}};

typedef sc_bv<63> aMemScT;
typedef sc_bv<96> bMemScT;

void cpu::memAccessTest(void)
{
    apbAddrSt addr;
    apbDataSt writeData;
    apbDataSt readData;

    // Memory blockATable0
    std::array<aMemSt, MEMORYA_WORDS>  aTableData0;

    // Memory blockATable0 Write sequential
    for(unsigned int rowId=0; rowId<MEMORYA_WORDS; rowId++)
        writeBlockATable0Mem(rowId, aTableData0_[rowId]);

    // Memory blockATable0 Read sequential
    for(unsigned int rowId=0; rowId<MEMORYA_WORDS; rowId++)
        readBlockATable0Mem(rowId, aTableData0[rowId]);

    // Compare data from blockATable0 array
    if(aTableData0 == aTableData0_)
        log_.logPrint( "blockATable0 write/read sequential success" );
    else
        Q_ASSERT(false, "blockATable0 write/read sequential fail");

    bMemSt bMemEntry, bMemEntry_;

    bMemEntry_.data[0] = 0x1234abcd;
    bMemEntry_.data[1] = 0x1ef66da9;
    bMemEntry_.data[2] = 0x39f5e44f;

    writeBlockBTableMem(0x5, bMemEntry_);
    readBlockBTableMem(0x5, bMemEntry);

    // Compare data from blockBTable array
    if(bMemEntry == bMemEntry_)
        log_.logPrint( "blockBTable write/read single success" );
    else
        Q_ASSERT(false, "blockBTable write/read single fail");


    aMemSt aMemEntry, aMemEntry_;

    aMemEntry_.data = 0x2a782d645e49c378; // From blockA HW @ 0x5

    readBlockATable1Mem(0x5, aMemEntry);

    // Compare data from blockA1Table array
    if(aMemEntry == aMemEntry_)
        log_.logPrint( "blockA1Table write/read single success" );
    else
        Q_ASSERT(false, "blockA1Table write/read single fail");

}

void cpu::writeBlockATable0Mem(const int rowId, aMemSt &entry) {
    apbAddrSt apbAddr;
    apbDataSt apbData;

    aMemScT aMemSc;

    aMemSc = entry.sc_pack();

    apbAddr.address = BASE_ADDR_UBLOCKA + REG_BLOCKA_BLOCKATABLE0 + rowId * 0x8 + 0x0;
    apbData.data = aMemSc.range(31, 0).to_int();
    apbReg->request(true, apbAddr, apbData);

    apbAddr.address = BASE_ADDR_UBLOCKA + REG_BLOCKA_BLOCKATABLE0 + rowId * 0x8 + 0x4;
    apbData.data = (apbDataT) aMemSc.range(62, 32).to_int();
    apbReg->request(true, apbAddr, apbData);
}

void cpu::readBlockATable0Mem(const int rowId, aMemSt &entry) {
    apbAddrSt apbAddr;
    apbDataSt apbData;

    aMemScT aMemSc;

    apbAddr.address = BASE_ADDR_UBLOCKA + REG_BLOCKA_BLOCKATABLE0 + rowId * 0x8 + 0x0;
    apbReg->request(false, apbAddr, apbData);
    aMemSc.range(31, 0) = apbData.data;

    apbAddr.address = BASE_ADDR_UBLOCKA + REG_BLOCKA_BLOCKATABLE0 + rowId * 0x8 + 0x4;
    apbReg->request(false, apbAddr, apbData);
    aMemSc.range(62, 32) = apbData.data;

    entry.sc_unpack(aMemSc);
}

void cpu::writeBlockATable1Mem(const int rowId, aMemSt &entry) {
    apbAddrSt apbAddr;
    apbDataSt apbData;

    aMemScT aMemSc;

    aMemSc = entry.sc_pack();

    apbAddr.address = BASE_ADDR_UBLOCKA + REG_BLOCKA_BLOCKATABLE1 + rowId * 0x8 + 0x0;
    apbData.data = aMemSc.range(31, 0).to_int();
    apbReg->request(true, apbAddr, apbData);

    apbAddr.address = BASE_ADDR_UBLOCKA + REG_BLOCKA_BLOCKATABLE1 + rowId * 0x8 + 0x4;
    apbData.data = (apbDataT) aMemSc.range(62, 32).to_int();
    apbReg->request(true, apbAddr, apbData);
}

void cpu::readBlockATable1Mem(const int rowId, aMemSt &entry) {
    apbAddrSt apbAddr;
    apbDataSt apbData;

    aMemScT aMemSc;

    apbAddr.address = BASE_ADDR_UBLOCKA + REG_BLOCKA_BLOCKATABLE1 + rowId * 0x8 + 0x0;
    apbReg->request(false, apbAddr, apbData);
    aMemSc.range(31, 0) = apbData.data;

    apbAddr.address = BASE_ADDR_UBLOCKA + REG_BLOCKA_BLOCKATABLE1 + rowId * 0x8 + 0x4;
    apbReg->request(false, apbAddr, apbData);
    aMemSc.range(62, 32) = apbData.data;

    entry.sc_unpack(aMemSc);
}

void cpu::writeBlockBTableMem(const int rowId, bMemSt &entry) {
    apbAddrSt apbAddr;
    apbDataSt apbData;

    bMemScT bMemSc;

    bMemSc = entry.sc_pack();

    apbAddr.address = BASE_ADDR_UBLOCKB + REG_BLOCKB_BLOCKBTABLE + rowId * 0x10 + 0x0;
    apbData.data = bMemSc.range(31, 0).to_int();
    apbReg->request(true, apbAddr, apbData);

    apbAddr.address = BASE_ADDR_UBLOCKB + REG_BLOCKB_BLOCKBTABLE + rowId * 0x10 + 0x4;
    apbData.data = (apbDataT) bMemSc.range(63, 32).to_int();
    apbReg->request(true, apbAddr, apbData);

    apbAddr.address = BASE_ADDR_UBLOCKB + REG_BLOCKB_BLOCKBTABLE + rowId * 0x10 + 0x8;
    apbData.data = (apbDataT) bMemSc.range(95, 64).to_int();
    apbReg->request(true, apbAddr, apbData);
}

void cpu::readBlockBTableMem(const int rowId, bMemSt &entry) {
    apbAddrSt apbAddr;
    apbDataSt apbData;

    bMemScT bMemSc;

    apbAddr.address = BASE_ADDR_UBLOCKB + REG_BLOCKB_BLOCKBTABLE + rowId * 0x10 + 0x0;
    apbReg->request(false, apbAddr, apbData);
    bMemSc.range(31, 0) = apbData.data;

    apbAddr.address = BASE_ADDR_UBLOCKB + REG_BLOCKB_BLOCKBTABLE + rowId * 0x10 + 0x4;
    apbReg->request(false, apbAddr, apbData);
    bMemSc.range(63, 32) = apbData.data;

    apbAddr.address = BASE_ADDR_UBLOCKB + REG_BLOCKB_BLOCKBTABLE + rowId * 0x10 + 0x8;
    apbReg->request(false, apbAddr, apbData);
    bMemSc.range(95, 64) = apbData.data;

    entry.sc_unpack(bMemSc);
}


// Register array test. Write every rwArr element at BASE + i * STRIDE, then read every rwArr and roArr element back.
// roArr[i] is driven by blockA from rwArr[(i+1)%N] + i + ROARR_BIAS. A write to an ro element must leave it unchanged.
void cpu::test_reg_cpu_arr(void)
{
    // The verilated blockA is in reset for its first cycles. Start after it.
    wait(RTL_SETTLE_NS, SC_NS);
    apbAddrSt addr;
    apbDataSt wr, rd;
    auto rwAddr = [](uint32_t i) { return BASE_ADDR_UBLOCKA + REG_BLOCKA_RWARR + i * REG_BLOCKA_RWARR_STRIDE; };
    auto roAddr = [](uint32_t i) { return BASE_ADDR_UBLOCKA + REG_BLOCKA_ROARR + i * REG_BLOCKA_ROARR_STRIDE; };
    static_assert(REG_BLOCKA_RWARR_COUNT == REGARR_N && REG_BLOCKA_ROARR_COUNT == REGARR_N, "count mismatch");
    auto val = [](uint32_t i) { return 0xa000u + 0x111u * (i + 1); };
    for (uint32_t i = 0; i < REG_BLOCKA_RWARR_COUNT; i++) {
        addr.address = rwAddr(i);
        wr.data = val(i);
        log_.logPrint(std::format("cpu rwArr[{}] write addr {:#x} data {:#x}", i, (uint64_t)addr.address, (uint64_t)wr.data));
        apbReg->request(true, addr, wr);
    }
    for (uint32_t i = 0; i < REG_BLOCKA_RWARR_COUNT; i++) {
        addr.address = rwAddr(i);
        apbReg->request(false, addr, rd);
        Q_ASSERT(rd.data == val(i), std::format("rwArr[{}] @{:#x} got {:#x} want {:#x}", i, (uint64_t)addr.address, (uint64_t)rd.data, val(i)));
    }
    for (uint32_t i = 0; i < REG_BLOCKA_ROARR_COUNT; i++) {
        addr.address = roAddr(i);
        apbReg->request(false, addr, rd);
        uint32_t want = (val((i + 1) % REGARR_N) + i + ROARR_BIAS) & D_MASK;
        log_.logPrint(std::format("cpu roArr[{}] read addr {:#x} data {:#x}", i, (uint64_t)addr.address, (uint64_t)rd.data));
        Q_ASSERT(rd.data == want, std::format("roArr[{}] @{:#x} got {:#x} want {:#x}", i, (uint64_t)addr.address, (uint64_t)rd.data, want));
    }
    // ro write is dropped
    addr.address = roAddr(1);
    wr.data = 0xdead;
    apbReg->request(true, addr, wr);
    apbReg->request(false, addr, rd);
    uint32_t want1 = (val(2) + 1 + ROARR_BIAS) & D_MASK;
    Q_ASSERT(rd.data == want1, std::format("roArr[1] changed by an ro write: got {:#x} want {:#x}", (uint64_t)rd.data, want1));
    // a second rw write moves the matching ro element, and only that one
    addr.address = rwAddr(3);
    wr.data = 0x1234;
    apbReg->request(true, addr, wr);
    addr.address = roAddr(2);
    apbReg->request(false, addr, rd);
    Q_ASSERT(rd.data == ((0x1234u + 2 + ROARR_BIAS) & D_MASK), std::format("roArr[2] after rwArr[3] update got {:#x}", (uint64_t)rd.data));
    addr.address = roAddr(3);
    apbReg->request(false, addr, rd);
    Q_ASSERT(rd.data == ((val(0) + 3 + ROARR_BIAS) & D_MASK), std::format("roArr[3] disturbed: got {:#x}", (uint64_t)rd.data));
    log_.logPrint("CPU register array write/readback success (rwArr[0..3], roArr[0..3])", LOG_ALWAYS);
}
