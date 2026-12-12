
#ifndef HIERVLDEMO_TBINCLUDESFW_H_
#define HIERVLDEMO_TBINCLUDESFW_H_
// 

// GENERATED_CODE_PARAM --project=hierVlDemo --context=../../yaml/hierVlDemo_tb.yaml --mode=fw
// GENERATED_CODE_BEGIN --template=headers --fileMapKey=includeFW_hdr
#include "hierVlSharedTypesIncludesFW.h"
namespace fw_ns::hierVlDemo_tb {}
namespace fw_ns { using namespace hierVlDemo_tb; }

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=headerIncludes
#include <cstdint>
#include <cstring>
#include <algorithm>
#include "bitTwiddling.h"

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=constants
namespace fw_ns::hierVlDemo_tb {
//constants
inline constexpr uint32_t AXIS_T1_FRAME_BEATS = 1024;  // Beats in one axi4str_t1 frame, sent as one burst
inline constexpr uint32_t AXIS_T2_FRAME_BEATS = 4096;  // Beats in one axi4str_t2 frame: each 256-bit t1 beat splits into four 64-bit t2 beats

} // namespace fw_ns::hierVlDemo_tb
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=types
namespace fw_ns::hierVlDemo_tb {
// types
typedef uint8_t bv4_t; // [4] Bit Vector 4 bits
typedef uint8_t bv8_t; // [8] Bit Vector 8 bits
typedef uint16_t bv16_t; // [16] Bit Vector 16 bits
typedef uint64_t bv64_t; // [64] Bit Vector 64 bits
struct bv256_t { uint64_t word[ 4 ]; }; // [256] Bit Vector 256 bits

} // namespace fw_ns::hierVlDemo_tb
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=enums
namespace fw_ns::hierVlDemo_tb {
// enums

} // namespace fw_ns::hierVlDemo_tb
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures
namespace fw_ns::hierVlDemo_tb {
// structures
struct data_t1_t {
    bv256_t data; /* [255:0] */ //

    data_t1_t() { memset(this, 0, sizeof(data_t1_t)); }

    static constexpr uint16_t _bitWidth = 256;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt[4];
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        pack_bits((uint64_t *)&_ret, 0, (uint64_t *)&data, 256);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        data.word[0] = ((_src[ _pos >> 6 ] >> (_pos & 63)));
        _pos += 64;
        data.word[1] = ((_src[ _pos >> 6 ] >> (_pos & 63)));
        _pos += 64;
        data.word[2] = ((_src[ _pos >> 6 ] >> (_pos & 63)));
        _pos += 64;
        data.word[3] = ((_src[ _pos >> 6 ] >> (_pos & 63)));
    }
    explicit data_t1_t(
        bv256_t data_) :
        data(data_)
    {}

};
struct tid_t1_t {
    bv4_t tid; /* [3:0] */ //

    tid_t1_t() { memset(this, 0, sizeof(tid_t1_t)); }

    static constexpr uint16_t _bitWidth = 4;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = tid;
    }
    inline void unpack(const _packedSt &_src)
    {
        tid = (bv4_t)((_src) & ((1ULL << 4) - 1));
    }
    explicit tid_t1_t(
        bv4_t tid_) :
        tid(tid_)
    {}

};
struct tdest_t1_t {
    bv4_t tid; /* [3:0] */ //

    tdest_t1_t() { memset(this, 0, sizeof(tdest_t1_t)); }

    static constexpr uint16_t _bitWidth = 4;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = tid;
    }
    inline void unpack(const _packedSt &_src)
    {
        tid = (bv4_t)((_src) & ((1ULL << 4) - 1));
    }
    explicit tdest_t1_t(
        bv4_t tid_) :
        tid(tid_)
    {}

};
struct tuser_t1_t {
    bv16_t parity; /* [15:0] */ //

    tuser_t1_t() { memset(this, 0, sizeof(tuser_t1_t)); }

    static constexpr uint16_t _bitWidth = 16;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint16_t _packedSt;
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = parity;
    }
    inline void unpack(const _packedSt &_src)
    {
        parity = (bv16_t)((_src));
    }
    explicit tuser_t1_t(
        bv16_t parity_) :
        parity(parity_)
    {}

};
struct data_t2_t {
    bv64_t data; /* [63:0] */ //

    data_t2_t() { memset(this, 0, sizeof(data_t2_t)); }

    static constexpr uint16_t _bitWidth = 64;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = data;
    }
    inline void unpack(const _packedSt &_src)
    {
        data = (bv64_t)((_src));
    }
    explicit data_t2_t(
        bv64_t data_) :
        data(data_)
    {}

};
struct tid_t2_t {
    bv4_t tid; /* [3:0] */ //

    tid_t2_t() { memset(this, 0, sizeof(tid_t2_t)); }

    static constexpr uint16_t _bitWidth = 4;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = tid;
    }
    inline void unpack(const _packedSt &_src)
    {
        tid = (bv4_t)((_src) & ((1ULL << 4) - 1));
    }
    explicit tid_t2_t(
        bv4_t tid_) :
        tid(tid_)
    {}

};
struct tdest_t2_t {
    bv4_t tid; /* [3:0] */ //

    tdest_t2_t() { memset(this, 0, sizeof(tdest_t2_t)); }

    static constexpr uint16_t _bitWidth = 4;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = tid;
    }
    inline void unpack(const _packedSt &_src)
    {
        tid = (bv4_t)((_src) & ((1ULL << 4) - 1));
    }
    explicit tdest_t2_t(
        bv4_t tid_) :
        tid(tid_)
    {}

};
struct tuser_t2_t {
    bv4_t parity; /* [3:0] */ //

    tuser_t2_t() { memset(this, 0, sizeof(tuser_t2_t)); }

    static constexpr uint16_t _bitWidth = 4;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = parity;
    }
    inline void unpack(const _packedSt &_src)
    {
        parity = (bv4_t)((_src) & ((1ULL << 4) - 1));
    }
    explicit tuser_t2_t(
        bv4_t parity_) :
        parity(parity_)
    {}

};
} // namespace fw_ns::hierVlDemo_tb

// GENERATED_CODE_END
#endif //HIERVLDEMO_TBINCLUDESFW_H_
