
#ifndef APBDECODEINCLUDESFW_H_
#define APBDECODEINCLUDESFW_H_
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --project=apbDecode --context=apbDecode.yaml --mode=fw
// GENERATED_CODE_BEGIN --template=headers --fileMapKey=includeFW_hdr
namespace fw_ns::apbDecode {}
namespace fw_ns { using namespace apbDecode; }

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=headerIncludes
#include <cstdint>
#include <cstring>
#include <algorithm>
#include "bitTwiddling.h"

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=constants
namespace fw_ns::apbDecode {
//constants
inline constexpr uint32_t ASIZE = 29;  // The size of A
inline constexpr uint32_t DWORD = 32;  // size of a double word
inline constexpr uint32_t REGARR_N = 4;  // Number of elements of the rwArr and roArr register arrays
inline constexpr uint32_t ROARR_BIAS = 4096;  // Added to each roArr element blockA derives from rwArr
inline constexpr uint32_t MEMORYA_WORDS = 19;  // Address wordlines for memory A
inline constexpr uint32_t MEMORYA_WORDS_LOG2 = 5;  // Address wordlines for memory A log2
inline constexpr uint32_t MEMORYA_WIDTH = 63;  // Bit width of content for memory A, more than 32, less than 64
inline constexpr uint32_t MEMORYB_WORDS = 21;  // Address wordlines for memory B
inline constexpr uint32_t MEMORYB_WORDS_LOG2 = 5;  // Address wordlines for memory B log2

} // namespace fw_ns::apbDecode
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=types
namespace fw_ns::apbDecode {
// types
typedef uint64_t thirtySevenBitT; // [37] Used as a thirty seven bit register structure
typedef uint32_t aSizeT; // [29] type of width ASIZE
typedef uint32_t apbAddrT; // [32] for addressing register via APB
typedef uint32_t apbDataT; // [32] for the data sent or received via APB
typedef uint8_t aAddrBitsT; // [5] size of memory A address in bits
typedef uint64_t aDataBitsT; // [63] size of memory A data in bits
typedef uint8_t bAddrBitsT; // [5] size of memory B address in bits
typedef uint8_t u3T; // [3] three bit integral type
typedef uint8_t u4T; // [4] four bit integral type
typedef uint8_t u8T; // [8] Byte integral type
typedef uint16_t u16T; // [16] sixteen bit integral type
typedef uint32_t u32T; // [32] thirty two bit integral type
typedef uint64_t u64T; // [64] sixty four bit integral type

} // namespace fw_ns::apbDecode
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=enums
namespace fw_ns::apbDecode {
// enums
enum  addr_id_top {          //Generated type for addressing top instances
    ADDR_ID_TOP_UBLOCKA=0,   // uBlockA instance address
    ADDR_ID_TOP_UBLOCKB=1 }; // uBlockB instance address
inline const char* addr_id_top_prt( addr_id_top val )
{
    switch( val )
    {
        case ADDR_ID_TOP_UBLOCKA: return( "ADDR_ID_TOP_UBLOCKA" );
        case ADDR_ID_TOP_UBLOCKB: return( "ADDR_ID_TOP_UBLOCKB" );
    }
    return("!!!BADENUM!!!");
}

} // namespace fw_ns::apbDecode
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures
namespace fw_ns::apbDecode {
// structures
struct aRegSt {
    thirtySevenBitT a; /* [36:0] */ //

    aRegSt() { memset(this, 0, sizeof(aRegSt)); }

    static constexpr uint16_t _bitWidth = 37;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = a;
    }
    inline void unpack(const _packedSt &_src)
    {
        a = (thirtySevenBitT)((_src) & ((1ULL << 37) - 1));
    }
    explicit aRegSt(
        thirtySevenBitT a_) :
        a(a_)
    {}

};
struct un0BRegSt {
    u16T fb; /* [15:0] */ //[15:0] - bytes 0-1
    u8T fa; /* [23:16] */ //[23:16] - byte 2

    un0BRegSt() { memset(this, 0, sizeof(un0BRegSt)); }

    static constexpr uint16_t _bitWidth = 16 + 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = fb;
        _ret |= (uint32_t)fa << (16 & 31);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        fb = (u16T)((_src >> (_pos & 31)) & ((1ULL << 16) - 1));
        _pos += 16;
        fa = (u8T)((_src >> (_pos & 31)) & ((1ULL << 8) - 1));
    }
    explicit un0BRegSt(
        u16T fb_,
        u8T fa_) :
        fb(fb_),
        fa(fa_)
    {}

};
struct un0ARegSt {
    u8T fc; /* [7:0] */ //[7:0] - byte 0
    u32T fb; /* [39:8] */ //[39:8] - bytes 1-4
    u8T fa; /* [47:40] */ //[47:40] - byte 5

    un0ARegSt() { memset(this, 0, sizeof(un0ARegSt)); }

    static constexpr uint16_t _bitWidth = 8 + 32 + 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = fc;
        _ret |= (uint64_t)fb << (8 & 63);
        _ret |= (uint64_t)fa << (40 & 63);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        fc = (u8T)((_src >> (_pos & 63)) & ((1ULL << 8) - 1));
        _pos += 8;
        fb = (u32T)((_src >> (_pos & 63)) & ((1ULL << 32) - 1));
        _pos += 32;
        fa = (u8T)((_src >> (_pos & 63)) & ((1ULL << 8) - 1));
    }
    explicit un0ARegSt(
        u8T fc_,
        u32T fb_,
        u8T fa_) :
        fc(fc_),
        fb(fb_),
        fa(fa_)
    {}

};
struct un0ExtRegSt {
    u8T fc; /* [7:0] */ //[7:0] - byte 0
    u16T fb; /* [23:8] */ //[23:8] - bytes 1-2
    u8T fa; /* [31:24] */ //[31:24] - byte 3

    un0ExtRegSt() { memset(this, 0, sizeof(un0ExtRegSt)); }

    static constexpr uint16_t _bitWidth = 8 + 16 + 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = fc;
        _ret |= (uint32_t)fb << (8 & 31);
        _ret |= (uint32_t)fa << (24 & 31);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        fc = (u8T)((_src >> (_pos & 31)) & ((1ULL << 8) - 1));
        _pos += 8;
        fb = (u16T)((_src >> (_pos & 31)) & ((1ULL << 16) - 1));
        _pos += 16;
        fa = (u8T)((_src >> (_pos & 31)) & ((1ULL << 8) - 1));
    }
    explicit un0ExtRegSt(
        u8T fc_,
        u16T fb_,
        u8T fa_) :
        fc(fc_),
        fb(fb_),
        fa(fa_)
    {}

};
struct aSizeRegSt {
    aSizeT index; /* [28:0] */ //

    aSizeRegSt() { memset(this, 0, sizeof(aSizeRegSt)); }

    static constexpr uint16_t _bitWidth = ASIZE;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = index;
    }
    inline void unpack(const _packedSt &_src)
    {
        index = (aSizeT)((_src) & ((1ULL << 29) - 1));
    }
    explicit aSizeRegSt(
        aSizeT index_) :
        index(index_)
    {}

};
struct arrRegSt {
    u16T d; /* [15:0] */ //Register array element payload

    arrRegSt() { memset(this, 0, sizeof(arrRegSt)); }

    static constexpr uint16_t _bitWidth = 16;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint16_t _packedSt;
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = d;
    }
    inline void unpack(const _packedSt &_src)
    {
        d = (u16T)((_src));
    }
    explicit arrRegSt(
        u16T d_) :
        d(d_)
    {}

};
struct alignRegSt {
    u3T lo; /* [2:0] */ //Low bits
    uint8_t reserved0; /* [7:3] */ //Reserved
    u8T mid; /* [15:8] */ //Middle byte
    u4T tag; /* [19:16] */ //Tag nibble
    uint8_t reserved1; /* [23:20] */ //Reserved
    u8T hi; /* [31:24] */ //High byte

    alignRegSt() { memset(this, 0, sizeof(alignRegSt)); }

    static constexpr uint16_t _bitWidth = 3 + 5 + 8 + 4 + 4 + 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = lo;
        _ret |= (uint32_t)reserved0 << (3 & 31);
        _ret |= (uint32_t)mid << (8 & 31);
        _ret |= (uint32_t)tag << (16 & 31);
        _ret |= (uint32_t)reserved1 << (20 & 31);
        _ret |= (uint32_t)hi << (24 & 31);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        lo = (u3T)((_src >> (_pos & 31)) & ((1ULL << 3) - 1));
        _pos += 3;
        reserved0 = (uint8_t)((_src >> (_pos & 31)) & ((1ULL << 5) - 1));
        _pos += 5;
        mid = (u8T)((_src >> (_pos & 31)) & ((1ULL << 8) - 1));
        _pos += 8;
        tag = (u4T)((_src >> (_pos & 31)) & ((1ULL << 4) - 1));
        _pos += 4;
        reserved1 = (uint8_t)((_src >> (_pos & 31)) & ((1ULL << 4) - 1));
        _pos += 4;
        hi = (u8T)((_src >> (_pos & 31)) & ((1ULL << 8) - 1));
    }
    explicit alignRegSt(
        u3T lo_,
        uint8_t reserved0_,
        u8T mid_,
        u4T tag_,
        uint8_t reserved1_,
        u8T hi_) :
        lo(lo_),
        reserved0(reserved0_),
        mid(mid_),
        tag(tag_),
        reserved1(reserved1_),
        hi(hi_)
    {}

};
struct onceSt {
    u16T lo; /* [15:0] */ //[15:0] - word 0
    u16T mid; /* [31:16] */ //[31:16] - word 0
    u16T hi; /* [47:32] */ //[47:32] - word 1

    onceSt() { memset(this, 0, sizeof(onceSt)); }

    static constexpr uint16_t _bitWidth = 16 + 16 + 16;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = lo;
        _ret |= (uint64_t)mid << (16 & 63);
        _ret |= (uint64_t)hi << (32 & 63);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        lo = (u16T)((_src >> (_pos & 63)) & ((1ULL << 16) - 1));
        _pos += 16;
        mid = (u16T)((_src >> (_pos & 63)) & ((1ULL << 16) - 1));
        _pos += 16;
        hi = (u16T)((_src >> (_pos & 63)) & ((1ULL << 16) - 1));
    }
    explicit onceSt(
        u16T lo_,
        u16T mid_,
        u16T hi_) :
        lo(lo_),
        mid(mid_),
        hi(hi_)
    {}

};
struct rsvdRegSt {
    u4T lo; /* [3:0] */ //Copy of rwAlign tag
    uint8_t rsvd; /* [7:4] */ //Reserved
    u8T hi; /* [15:8] */ //Copy of rwAlign mid

    rsvdRegSt() { memset(this, 0, sizeof(rsvdRegSt)); }

    static constexpr uint16_t _bitWidth = 4 + 4 + 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint16_t _packedSt;
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = lo;
        _ret |= (uint16_t)rsvd << (4 & 15);
        _ret |= (uint16_t)hi << (8 & 15);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        lo = (u4T)((_src >> (_pos & 15)) & ((1ULL << 4) - 1));
        _pos += 4;
        rsvd = (uint8_t)((_src >> (_pos & 15)) & ((1ULL << 4) - 1));
        _pos += 4;
        hi = (u8T)((_src >> (_pos & 15)) & ((1ULL << 8) - 1));
    }
    explicit rsvdRegSt(
        u4T lo_,
        uint8_t rsvd_,
        u8T hi_) :
        lo(lo_),
        rsvd(rsvd_),
        hi(hi_)
    {}

};
struct apbAddrSt {
    apbAddrT address; /* [31:0] */ //

    apbAddrSt() { memset(this, 0, sizeof(apbAddrSt)); }

    static constexpr uint16_t _bitWidth = DWORD;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = address;
    }
    inline void unpack(const _packedSt &_src)
    {
        address = (apbAddrT)((_src));
    }
    explicit apbAddrSt(
        apbAddrT address_) :
        address(address_)
    {}

};
struct apbDataSt {
    apbDataT data; /* [31:0] */ //

    apbDataSt() { memset(this, 0, sizeof(apbDataSt)); }

    static constexpr uint16_t _bitWidth = DWORD;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = data;
    }
    inline void unpack(const _packedSt &_src)
    {
        data = (apbDataT)((_src));
    }
    explicit apbDataSt(
        apbDataT data_) :
        data(data_)
    {}

};
struct aMemAddrSt {
    aAddrBitsT address; /* [4:0] */ //

    aMemAddrSt() { memset(this, 0, sizeof(aMemAddrSt)); }

    static constexpr uint16_t _bitWidth = MEMORYA_WORDS_LOG2;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = address;
    }
    inline void unpack(const _packedSt &_src)
    {
        address = (aAddrBitsT)((_src) & ((1ULL << 5) - 1));
    }
    explicit aMemAddrSt(
        aAddrBitsT address_) :
        address(address_)
    {}

};
struct aMemSt {
    aDataBitsT data; /* [62:0] */ //

    aMemSt() { memset(this, 0, sizeof(aMemSt)); }

    static constexpr uint16_t _bitWidth = MEMORYA_WIDTH;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = data;
    }
    inline void unpack(const _packedSt &_src)
    {
        data = (aDataBitsT)((_src) & ((1ULL << 63) - 1));
    }
    explicit aMemSt(
        aDataBitsT data_) :
        data(data_)
    {}

};
struct bMemAddrSt {
    bAddrBitsT address; /* [4:0] */ //

    bMemAddrSt() { memset(this, 0, sizeof(bMemAddrSt)); }

    static constexpr uint16_t _bitWidth = MEMORYB_WORDS_LOG2;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = address;
    }
    inline void unpack(const _packedSt &_src)
    {
        address = (bAddrBitsT)((_src) & ((1ULL << 5) - 1));
    }
    explicit bMemAddrSt(
        bAddrBitsT address_) :
        address(address_)
    {}

};
struct bMemSt {
    u32T data[3]; /* [95:0] */ //

    bMemSt() { memset(this, 0, sizeof(bMemSt)); }

    static constexpr uint16_t _bitWidth = 32*3;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt[2];
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        for(unsigned int i=0; i<3; i++) {
            pack_bits((uint64_t *)&_ret, _pos, data[i], 32);
            _pos += 32;
        }
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        for(unsigned int i=0; i<3; i++) {
            uint16_t _bits = 32;
            uint16_t _consume;
            _consume = std::min(_bits, (uint16_t)(64-(_pos & 63)));
            data[i] = (u32T)((_src[ _pos >> 6 ] >> (_pos & 63)) & ((1ULL << 32) - 1));
            _pos += _consume;
            _bits -= _consume;
            if ((_bits > 0) && (_consume != 64)) {
                data[i] = (u32T)(data[i] | ((_src[ _pos >> 6 ] << _consume) & ((1ULL << 32) - 1)));
                _pos += _bits;
            }
        }
    }
    explicit bMemSt(
        u32T data_[3])
    {
        memcpy(&data, &data_, sizeof(data));
    }

};
} // namespace fw_ns::apbDecode

// GENERATED_CODE_END
#endif //APBDECODEINCLUDESFW_H_
