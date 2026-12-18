// hwMemory on reused heap memory: every allocation is filled with 0xA5, as a
// heap block freed by earlier work would be. The row types have the shape of
// generated structures: pack() ORs fields in unmasked, unpack() masks each field
// to its width and sign-extends signed fields, and sc_pack() asserts when a
// field holds more bits than its type. After construction the bits that exist
// in hardware keep the pattern, the bits above an unsigned field's width are
// zero, and firmware can write and read a row the model never wrote. Prints one
// "checks:N failures:M" line.
#include "systemc.h"
#include "hwMemory.h"
#include "logging.h"
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <new>

static constexpr uint8_t PATTERN = 0xA5;

void *operator new(std::size_t size) {
    void *p = std::malloc(size ? size : 1);
    if (!p) throw std::bad_alloc();
    std::memset(p, PATTERN, size);
    return p;
}
void *operator new[](std::size_t size) { return operator new(size); }
void operator delete(void *p) noexcept { std::free(p); }
void operator delete[](void *p) noexcept { std::free(p); }
void operator delete(void *p, std::size_t) noexcept { std::free(p); }
void operator delete[](void *p, std::size_t) noexcept { std::free(p); }

// q_assert.cpp needs the module build; an assert here is a harness failure.
void q_assert_body(bool dump, const char *file, int line, std::string ctx, std::string msg, std::string ctx_msg) {
    std::cout << "Q_ASSERT " << file << ":" << line << " " << ctx << " " << msg << '\n';
    std::abort();
}

#define SC_PACK_TAIL_CHECK(NAME)                                                                       \
    constexpr int _last = (_bitWidth + 31) / 32 - 1;                                                   \
    Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0, \
                 NAME, "a field holds more bits than its type");

// One 17-bit field in a uint32_t.
struct narrowSt {
    uint32_t coeff;
    narrowSt() {}
    static constexpr uint16_t _bitWidth = 17;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    std::string prt(bool all = false) const { return std::format("coeff:0x{:05x}", coeff); }
    void pack(_packedSt &_ret) const {
        memset(&_ret, 0, sizeof(_ret));
        _ret = coeff;
    }
    void unpack(const _packedSt &_src) { coeff = (uint32_t)((_src) & 0x1ffff); }
    sc_bv<_bitWidth> sc_pack(void) const {
        sc_bv<_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        SC_PACK_TAIL_CHECK("narrowSt")
        return packed_data;
    }
    void sc_unpack(const sc_bv<_bitWidth> &packed_data) {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
};

// Two unsigned fields and a signed 12-bit field in an int16_t: a[0:9], b[10:15], s[16:27].
struct mixedSt {
    uint16_t a;
    uint8_t b;
    int16_t s;
    mixedSt() {}
    static constexpr uint16_t _bitWidth = 28;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    std::string prt(bool all = false) const { return std::format("a:0x{:03x} b:0x{:02x} s:{}", a, b, s); }
    void pack(_packedSt &_ret) const {
        memset(&_ret, 0, sizeof(_ret));
        _ret = a;
        _ret |= (uint32_t)b << (10 & 31);
        _ret |= ((uint32_t)(s & ((1ULL << 12) - 1))) << (16 & 31);
    }
    void unpack(const _packedSt &_src) {
        a = (uint16_t)((_src) & 0x3ff);
        b = (uint8_t)((_src >> 10) & 0x3f);
        s = (int16_t)((_src >> 16) & 0xfff);
        if (s & (1ULL << (12 - 1))) {
            s = (int16_t)(s | ~((1ULL << (12)) - 1));
        }
    }
    sc_bv<_bitWidth> sc_pack(void) const {
        sc_bv<_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        SC_PACK_TAIL_CHECK("mixedSt")
        return packed_data;
    }
    void sc_unpack(const sc_bv<_bitWidth> &packed_data) {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
};

// 72 bits: a 40-bit field in a uint64_t, then a 32-bit field, packed with pack_bits.
struct wideSt {
    uint64_t lo;
    uint32_t hi;
    wideSt() {}
    static constexpr uint16_t _bitWidth = 72;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt[2];
    std::string prt(bool all = false) const { return std::format("lo:0x{:010x} hi:0x{:08x}", lo, hi); }
    void pack(_packedSt &_ret) const {
        memset(&_ret, 0, sizeof(_ret));
        pack_bits((uint64_t *)&_ret, 0, lo, 40);
        pack_bits((uint64_t *)&_ret, 40, hi, 32);
    }
    void unpack(const _packedSt &_src) {
        lo = 0;
        unpack_bits((uint64_t *)&lo, 0, (uint64_t *)&_src, 0, 40);
        uint64_t _tmp = 0;
        unpack_bits(&_tmp, 0, (uint64_t *)&_src, 40, 32);
        hi = (uint32_t)_tmp;
    }
    sc_bv<_bitWidth> sc_pack(void) const {
        sc_bv<_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)(_packed[i >> 1] >> ((i & 1) * 32)));
        }
        SC_PACK_TAIL_CHECK("wideSt")
        return packed_data;
    }
    void sc_unpack(const sc_bv<_bitWidth> &packed_data) {
        _packedSt _words{};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _words[i >> 1] |= (uint64_t)packed_data.get_word(i) << ((i & 1) * 32);
        }
        unpack(_words);
    }
};

static int checks = 0, failures = 0;
static void check(bool ok, const std::string &what) {
    checks++;
    if (!ok) {
        failures++;
        std::cout << "FAIL: " << what << '\n';
    }
}

static constexpr uint64_t ROWS = 8;
static constexpr uint16_t P16 = 0xA5A5;
static constexpr uint32_t P32 = 0xA5A5A5A5;
static constexpr uint64_t P64 = 0xA5A5A5A5A5A5A5A5ULL;

int sc_main(int argc, char *argv[]) {
    memories mems;
    hwMemory<narrowSt> narrow("top", "narrow", mems, ROWS);
    hwMemory<mixedSt> mixed("top", "mixed", mems, ROWS);
    hwMemory<wideSt> wide("top", "wide", mems, ROWS);

    for (uint64_t r = 0; r < ROWS; r++) {
        std::string row = "[" + std::to_string(r) + "] ";
        check(narrow[r].coeff == (P32 & 0x1ffff), "narrow" + row + "coeff keeps the pattern in its 17 bits and nothing above: " + narrow[r].prt());
        check(mixed[r].a == (P16 & 0x3ff), "mixed" + row + "a keeps the pattern in its 10 bits and nothing above: " + mixed[r].prt());
        check(mixed[r].b == (0xA5 & 0x3f), "mixed" + row + "b keeps the pattern in its 6 bits and nothing above: " + mixed[r].prt());
        check((uint16_t)mixed[r].s == P16, "mixed" + row + "signed s storage is unchanged: " + mixed[r].prt());
        check(wide[r].lo == (P64 & ((1ULL << 40) - 1)), "wide" + row + "lo keeps the pattern in its 40 bits and nothing above: " + wide[r].prt());
        check(wide[r].hi == P32, "wide" + row + "hi keeps the pattern in all 32 bits: " + wide[r].prt());
    }

    // Firmware read-modify-writes one word of a row the model never wrote.
    narrow.cpu_write(3 * 4, 0x1234);
    check(narrow[3].coeff == 0x1234, "narrow cpu_write stores the word: " + narrow[3].prt());
    check(narrow.cpu_read(3 * 4) == 0x1234, "narrow cpu_read returns the word");

    mixed.cpu_write(5 * 4, 0x0abc0123);
    check(mixed[5].a == 0x123 && mixed[5].b == 0 && mixed[5].s == (int16_t)0xfabc, "mixed cpu_write stores the fields: " + mixed[5].prt());
    check(mixed.cpu_read(5 * 4) == 0x0abc0123, "mixed cpu_read returns the word");

    wide.cpu_write(2 * 16 + 4, 0x11223344);
    check(wide[2].lo == ((0x44ULL << 32) | (P64 & 0xffffffffULL)), "wide cpu_write of word 1 stores lo[32:39]: " + wide[2].prt());
    check(wide[2].hi == ((P32 & 0xff000000) | 0x112233), "wide cpu_write of word 1 stores hi[0:23]: " + wide[2].prt());
    check(wide.cpu_read(2 * 16 + 4) == 0x11223344, "wide cpu_read returns word 1");
    check(wide.cpu_read(2 * 16 + 8) == (P32 >> 24), "wide cpu_read returns word 2, hi[24:31] only");

    std::cout << "checks:" << checks << " failures:" << failures << '\n';
    return 0;
}
