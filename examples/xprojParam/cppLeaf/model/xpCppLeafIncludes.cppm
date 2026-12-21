
// GENERATED_CODE_PARAM --project=xpCppLeaf --context=../../yaml/xpCppLeaf.yaml --mode=module
//

// GENERATED_CODE_BEGIN --template=moduleScaffold --section=moduleHeader
module;
#include "systemc.h"
#include "logging.h"
#include <algorithm>
#include "bitTwiddling.h"
#include "q_assert.h"

export module xpCppLeaf;
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=headers

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=constants
export namespace xpCppLeaf_ns {
//constants

} // namespace xpCppLeaf_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=types
export namespace xpCppLeaf_ns {
// types
template<uint32_t LEAF_PIXEL_WIDTH> using leafPixelT_v = uint64_t; // [max:32] Parameterizable pixel word
template<typename Config> using leafPixelT = leafPixelT_v<Config::LEAF_PIXEL_WIDTH>;
template<uint32_t LEAF_PIXEL_WIDTH> using leafSignedPixelT_v = int64_t; // [max:32] Signed parameterizable pixel word
template<typename Config> using leafSignedPixelT = leafSignedPixelT_v<Config::LEAF_PIXEL_WIDTH>;
typedef uint8_t leafTagT; // [8] Sample sequence tag
typedef uint32_t leafWordT; // [32] 32-bit header word
typedef uint8_t leafFlagT; // [8] 8-bit header flag

} // namespace xpCppLeaf_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=enums
export namespace xpCppLeaf_ns {
// enums

} // namespace xpCppLeaf_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures
export namespace xpCppLeaf_ns {
// structures
template<uint32_t LEAF_PIXEL_WIDTH>
struct leafEqSt_v {
    leafPixelT_v<LEAF_PIXEL_WIDTH> data; //Pixel payload
    leafTagT tag; //Sample sequence tag

    leafEqSt_v() = default;

    static constexpr uint16_t _bitWidth = LEAF_PIXEL_WIDTH + 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const leafEqSt_v<LEAF_PIXEL_WIDTH> & rhs) const {
        bool ret = true;
        ret = ret && (tag == rhs.tag);
        ret = ret && (data == rhs.data);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const leafEqSt_v<LEAF_PIXEL_WIDTH> & v, const std::string & NAME ) {
        sc_trace(tf,v.tag, NAME + ".tag");
        sc_trace(tf,v.data, NAME + ".data");
    }
    inline friend ostream& operator << ( ostream& os,  leafEqSt_v const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("tag:0x{:02x} data:0x{:02x}",
           (uint64_t) tag,
           (uint64_t) data
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        pack_bits((uint64_t *)&_ret, _pos, data, LEAF_PIXEL_WIDTH);
        _pos += LEAF_PIXEL_WIDTH;
        pack_bits((uint64_t *)&_ret, _pos, tag, 8);
        _pos += 8;
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        data = (leafPixelT_v<LEAF_PIXEL_WIDTH>)((_src >> (_pos & 63)) & (~0ULL >> (64 - (LEAF_PIXEL_WIDTH))));
        _pos += LEAF_PIXEL_WIDTH;
        tag = (leafTagT)((_src >> (_pos & 63)) & (~0ULL >> (64 - (8))));
    }
    inline sc_bv<leafEqSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> sc_pack(void) const
    {
        sc_bv<leafEqSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "leafEqSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<leafEqSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit leafEqSt_v(const sc_bv<leafEqSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit leafEqSt_v(
        leafPixelT_v<LEAF_PIXEL_WIDTH> data_,
        leafTagT tag_) :
        data(data_),
        tag(tag_)
    {}
    explicit leafEqSt_v(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(tag, _s.tag, 8);
        assign_field_bits(data, _s.data, LEAF_PIXEL_WIDTH);
    }

};
template<typename Config> using leafEqSt = leafEqSt_v<Config::LEAF_PIXEL_WIDTH>;
template<uint32_t LEAF_PIXEL_WIDTH>
struct leafOrderSt_v {
    leafPixelT_v<LEAF_PIXEL_WIDTH> second; //Parameterizable member at the high packed position
    leafFlagT first; //Literal member at the low packed position

    leafOrderSt_v() = default;

    static constexpr uint16_t _bitWidth = LEAF_PIXEL_WIDTH + 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const leafOrderSt_v<LEAF_PIXEL_WIDTH> & rhs) const {
        bool ret = true;
        ret = ret && (first == rhs.first);
        ret = ret && (second == rhs.second);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const leafOrderSt_v<LEAF_PIXEL_WIDTH> & v, const std::string & NAME ) {
        sc_trace(tf,v.first, NAME + ".first");
        sc_trace(tf,v.second, NAME + ".second");
    }
    inline friend ostream& operator << ( ostream& os,  leafOrderSt_v const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("first:0x{:02x} second:0x{:02x}",
           (uint64_t) first,
           (uint64_t) second
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        pack_bits((uint64_t *)&_ret, _pos, second, LEAF_PIXEL_WIDTH);
        _pos += LEAF_PIXEL_WIDTH;
        pack_bits((uint64_t *)&_ret, _pos, first, 8);
        _pos += 8;
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        second = (leafPixelT_v<LEAF_PIXEL_WIDTH>)((_src >> (_pos & 63)) & (~0ULL >> (64 - (LEAF_PIXEL_WIDTH))));
        _pos += LEAF_PIXEL_WIDTH;
        first = (leafFlagT)((_src >> (_pos & 63)) & (~0ULL >> (64 - (8))));
    }
    inline sc_bv<leafOrderSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> sc_pack(void) const
    {
        sc_bv<leafOrderSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "leafOrderSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<leafOrderSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit leafOrderSt_v(const sc_bv<leafOrderSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit leafOrderSt_v(
        leafPixelT_v<LEAF_PIXEL_WIDTH> second_,
        leafFlagT first_) :
        second(second_),
        first(first_)
    {}
    explicit leafOrderSt_v(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(first, _s.first, 8);
        assign_field_bits(second, _s.second, LEAF_PIXEL_WIDTH);
    }

};
template<typename Config> using leafOrderSt = leafOrderSt_v<Config::LEAF_PIXEL_WIDTH>;
template<uint32_t LEAF_PIXEL_WIDTH>
struct leafSignSt_v {
    leafSignedPixelT_v<LEAF_PIXEL_WIDTH> data; //Signed pixel payload

    leafSignSt_v() = default;

    static constexpr uint16_t _bitWidth = LEAF_PIXEL_WIDTH;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const leafSignSt_v<LEAF_PIXEL_WIDTH> & rhs) const {
        bool ret = true;
        ret = ret && (data == rhs.data);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const leafSignSt_v<LEAF_PIXEL_WIDTH> & v, const std::string & NAME ) {
        sc_trace(tf,v.data, NAME + ".data");
    }
    inline friend ostream& operator << ( ostream& os,  leafSignSt_v const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("data:0x{:02x}",
           (uint64_t) data
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        pack_bits((uint64_t *)&_ret, _pos, data & (~0ULL >> (64 - (LEAF_PIXEL_WIDTH))), LEAF_PIXEL_WIDTH);
        _pos += LEAF_PIXEL_WIDTH;
    }
    inline void unpack(const _packedSt &_src)
    {
        data = (leafSignedPixelT_v<LEAF_PIXEL_WIDTH>)((_src) & (~0ULL >> (64 - (LEAF_PIXEL_WIDTH))));
        // Sign extension for signed type
        if (data & (1ULL << (LEAF_PIXEL_WIDTH - 1))) {
            data = (leafSignedPixelT_v<LEAF_PIXEL_WIDTH>)(data | ~(~0ULL >> (64 - (LEAF_PIXEL_WIDTH))));
        }
    }
    inline sc_bv<leafSignSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> sc_pack(void) const
    {
        sc_bv<leafSignSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "leafSignSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<leafSignSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit leafSignSt_v(const sc_bv<leafSignSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit leafSignSt_v(
        leafSignedPixelT_v<LEAF_PIXEL_WIDTH> data_) :
        data(data_)
    {}
    explicit leafSignSt_v(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(data, _s.data, LEAF_PIXEL_WIDTH);
    }

};
template<typename Config> using leafSignSt = leafSignSt_v<Config::LEAF_PIXEL_WIDTH>;
template<uint32_t LEAF_PIXEL_WIDTH>
struct leafNestSt_v {
    leafPixelT_v<LEAF_PIXEL_WIDTH> data; //Pixel payload
    leafFlagT tail; //Trailing flag
    leafFlagT flag; //Header flag
    leafWordT word; //Header word

    leafNestSt_v() = default;

    static constexpr uint16_t _bitWidth = LEAF_PIXEL_WIDTH + 8 + 8 + 32;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt[2];
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const leafNestSt_v<LEAF_PIXEL_WIDTH> & rhs) const {
        bool ret = true;
        ret = ret && (word == rhs.word);
        ret = ret && (flag == rhs.flag);
        ret = ret && (tail == rhs.tail);
        ret = ret && (data == rhs.data);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const leafNestSt_v<LEAF_PIXEL_WIDTH> & v, const std::string & NAME ) {
        sc_trace(tf,v.word, NAME + ".word");
        sc_trace(tf,v.flag, NAME + ".flag");
        sc_trace(tf,v.tail, NAME + ".tail");
        sc_trace(tf,v.data, NAME + ".data");
    }
    inline friend ostream& operator << ( ostream& os,  leafNestSt_v const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("word:0x{:08x} flag:0x{:02x} tail:0x{:02x} data:0x{:02x}",
           (uint64_t) word,
           (uint64_t) flag,
           (uint64_t) tail,
           (uint64_t) data
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        pack_bits((uint64_t *)&_ret, _pos, data, LEAF_PIXEL_WIDTH);
        _pos += LEAF_PIXEL_WIDTH;
        pack_bits((uint64_t *)&_ret, _pos, tail, 8);
        _pos += 8;
        pack_bits((uint64_t *)&_ret, _pos, flag, 8);
        _pos += 8;
        pack_bits((uint64_t *)&_ret, _pos, word, 32);
        _pos += 32;
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        data = (leafPixelT_v<LEAF_PIXEL_WIDTH>)((_src[ _pos >> 6 ] >> (_pos & 63)) & (~0ULL >> (64 - (LEAF_PIXEL_WIDTH))));
        _pos += LEAF_PIXEL_WIDTH;
        tail = (leafFlagT)((_src[ _pos >> 6 ] >> (_pos & 63)) & (~0ULL >> (64 - (8))));
        if ((_pos & 63) + 8 > 64) {
            tail = (leafFlagT)(tail | ((_src[ (_pos >> 6) + 1 ] << (64 - (_pos & 63))) & (~0ULL >> (64 - (8)))));
        }
        _pos += 8;
        flag = (leafFlagT)((_src[ _pos >> 6 ] >> (_pos & 63)) & (~0ULL >> (64 - (8))));
        if ((_pos & 63) + 8 > 64) {
            flag = (leafFlagT)(flag | ((_src[ (_pos >> 6) + 1 ] << (64 - (_pos & 63))) & (~0ULL >> (64 - (8)))));
        }
        _pos += 8;
        word = (leafWordT)((_src[ _pos >> 6 ] >> (_pos & 63)) & (~0ULL >> (64 - (32))));
        if ((_pos & 63) + 32 > 64) {
            word = (leafWordT)(word | ((_src[ (_pos >> 6) + 1 ] << (64 - (_pos & 63))) & (~0ULL >> (64 - (32)))));
        }
    }
    inline sc_bv<leafNestSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> sc_pack(void) const
    {
        sc_bv<leafNestSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)(_packed[i >> 1] >> ((i & 1) * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "leafNestSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<leafNestSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> &packed_data)
    {
        _packedSt _words{};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _words[i >> 1] |= (uint64_t)packed_data.get_word(i) << ((i & 1) * 32);
        }
        unpack(_words);
    }
    explicit leafNestSt_v(const sc_bv<leafNestSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit leafNestSt_v(
        leafPixelT_v<LEAF_PIXEL_WIDTH> data_,
        leafFlagT tail_,
        leafFlagT flag_,
        leafWordT word_) :
        data(data_),
        tail(tail_),
        flag(flag_),
        word(word_)
    {}
    explicit leafNestSt_v(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(word, _s.word, 32);
        assign_field_bits(flag, _s.flag, 8);
        assign_field_bits(tail, _s.tail, 8);
        assign_field_bits(data, _s.data, LEAF_PIXEL_WIDTH);
    }

};
template<typename Config> using leafNestSt = leafNestSt_v<Config::LEAF_PIXEL_WIDTH>;
} // namespace xpCppLeaf_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsHeader
export namespace xpCppLeaf_ns {
template<uint32_t LEAF_PIXEL_WIDTH> inline sc_bv<leafEqSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> testRefPack(const leafEqSt_v<LEAF_PIXEL_WIDTH> &x);
template<uint32_t LEAF_PIXEL_WIDTH> inline void testRefUnpack(leafEqSt_v<LEAF_PIXEL_WIDTH> &x, const sc_bv<leafEqSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> &packed_data);
template<uint32_t LEAF_PIXEL_WIDTH> inline sc_bv<leafOrderSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> testRefPack(const leafOrderSt_v<LEAF_PIXEL_WIDTH> &x);
template<uint32_t LEAF_PIXEL_WIDTH> inline void testRefUnpack(leafOrderSt_v<LEAF_PIXEL_WIDTH> &x, const sc_bv<leafOrderSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> &packed_data);
template<uint32_t LEAF_PIXEL_WIDTH> inline sc_bv<leafSignSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> testRefPack(const leafSignSt_v<LEAF_PIXEL_WIDTH> &x);
template<uint32_t LEAF_PIXEL_WIDTH> inline void testRefUnpack(leafSignSt_v<LEAF_PIXEL_WIDTH> &x, const sc_bv<leafSignSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> &packed_data);
template<uint32_t LEAF_PIXEL_WIDTH> inline sc_bv<leafNestSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> testRefPack(const leafNestSt_v<LEAF_PIXEL_WIDTH> &x);
template<uint32_t LEAF_PIXEL_WIDTH> inline void testRefUnpack(leafNestSt_v<LEAF_PIXEL_WIDTH> &x, const sc_bv<leafNestSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> &packed_data);
template<uint32_t LEAF_PIXEL_WIDTH> inline sc_bv<leafEqSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> testRefPack(const leafEqSt_v<LEAF_PIXEL_WIDTH> &x)
{
    sc_bv<leafEqSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> packed_data;
    uint16_t _pos{0};
    packed_data.range(_pos+LEAF_PIXEL_WIDTH-1, _pos) = x.data;
    _pos += LEAF_PIXEL_WIDTH;
    packed_data.range(_pos+8-1, _pos) = x.tag;
    _pos += 8;
    return packed_data;
}
template<uint32_t LEAF_PIXEL_WIDTH> inline void testRefUnpack(leafEqSt_v<LEAF_PIXEL_WIDTH> &x, const sc_bv<leafEqSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> &packed_data)
{
    uint16_t _pos{0};
    x.data = (leafPixelT_v<LEAF_PIXEL_WIDTH>) packed_data.range(_pos+LEAF_PIXEL_WIDTH-1, _pos).to_uint64();
    _pos += LEAF_PIXEL_WIDTH;
    x.tag = (leafTagT) packed_data.range(_pos+8-1, _pos).to_uint64();
    _pos += 8;
}
template<uint32_t LEAF_PIXEL_WIDTH> inline sc_bv<leafOrderSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> testRefPack(const leafOrderSt_v<LEAF_PIXEL_WIDTH> &x)
{
    sc_bv<leafOrderSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> packed_data;
    uint16_t _pos{0};
    packed_data.range(_pos+LEAF_PIXEL_WIDTH-1, _pos) = x.second;
    _pos += LEAF_PIXEL_WIDTH;
    packed_data.range(_pos+8-1, _pos) = x.first;
    _pos += 8;
    return packed_data;
}
template<uint32_t LEAF_PIXEL_WIDTH> inline void testRefUnpack(leafOrderSt_v<LEAF_PIXEL_WIDTH> &x, const sc_bv<leafOrderSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> &packed_data)
{
    uint16_t _pos{0};
    x.second = (leafPixelT_v<LEAF_PIXEL_WIDTH>) packed_data.range(_pos+LEAF_PIXEL_WIDTH-1, _pos).to_uint64();
    _pos += LEAF_PIXEL_WIDTH;
    x.first = (leafFlagT) packed_data.range(_pos+8-1, _pos).to_uint64();
    _pos += 8;
}
template<uint32_t LEAF_PIXEL_WIDTH> inline sc_bv<leafSignSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> testRefPack(const leafSignSt_v<LEAF_PIXEL_WIDTH> &x)
{
    sc_bv<leafSignSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> packed_data;
    uint16_t _pos{0};
    packed_data.range(_pos+LEAF_PIXEL_WIDTH-1, _pos) = x.data;
    _pos += LEAF_PIXEL_WIDTH;
    return packed_data;
}
template<uint32_t LEAF_PIXEL_WIDTH> inline void testRefUnpack(leafSignSt_v<LEAF_PIXEL_WIDTH> &x, const sc_bv<leafSignSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> &packed_data)
{
    uint16_t _pos{0};
    x.data = (leafSignedPixelT_v<LEAF_PIXEL_WIDTH>) packed_data.range(_pos+LEAF_PIXEL_WIDTH-1, _pos).to_uint64();
    // Sign extension for signed type
    if (x.data & (1ULL << (LEAF_PIXEL_WIDTH - 1))) {
        x.data = (leafSignedPixelT_v<LEAF_PIXEL_WIDTH>)(x.data | ~(~0ULL >> (64 - (LEAF_PIXEL_WIDTH))));
    }
    _pos += LEAF_PIXEL_WIDTH;
}
template<uint32_t LEAF_PIXEL_WIDTH> inline sc_bv<leafNestSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> testRefPack(const leafNestSt_v<LEAF_PIXEL_WIDTH> &x)
{
    sc_bv<leafNestSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> packed_data;
    uint16_t _pos{0};
    packed_data.range(_pos+LEAF_PIXEL_WIDTH-1, _pos) = x.data;
    _pos += LEAF_PIXEL_WIDTH;
    packed_data.range(_pos+8-1, _pos) = x.tail;
    _pos += 8;
    packed_data.range(_pos+8-1, _pos) = x.flag;
    _pos += 8;
    packed_data.range(_pos+32-1, _pos) = x.word;
    _pos += 32;
    return packed_data;
}
template<uint32_t LEAF_PIXEL_WIDTH> inline void testRefUnpack(leafNestSt_v<LEAF_PIXEL_WIDTH> &x, const sc_bv<leafNestSt_v<LEAF_PIXEL_WIDTH>::_bitWidth> &packed_data)
{
    uint16_t _pos{0};
    x.data = (leafPixelT_v<LEAF_PIXEL_WIDTH>) packed_data.range(_pos+LEAF_PIXEL_WIDTH-1, _pos).to_uint64();
    _pos += LEAF_PIXEL_WIDTH;
    x.tail = (leafFlagT) packed_data.range(_pos+8-1, _pos).to_uint64();
    _pos += 8;
    x.flag = (leafFlagT) packed_data.range(_pos+8-1, _pos).to_uint64();
    _pos += 8;
    x.word = (leafWordT) packed_data.range(_pos+32-1, _pos).to_uint64();
    _pos += 32;
}
} // namespace xpCppLeaf_ns
export namespace xpCppLeaf_test_ns {
class test_xpCppLeaf_structs {
public:
    static std::string name(void);
    static void test(void);
private:
    template<typename T>
    static void roundTrip(const char* sName, const std::vector<uint8_t>& patterns) {
        for(auto pattern : patterns) {
            roundTripBytes<T>(sName, pattern, 0);
        }
        // Bytes that differ by position expose a field placed a whole number of bytes off.
        roundTripBytes<T>(sName, 0x5b, 0x35);
    }
    template<typename T>
    static void roundTripBytes(const char* sName, uint8_t first, uint8_t step) {
        using P = typename T::_packedSt;
        P words{};
        sc_bv<T::_bitWidth> aInit;
        for (int i = 0; i < T::_byteWidth; i++) {
            uint8_t byte = (uint8_t)(first + i * step);
            int end = std::min((i+1)*8-1, T::_bitWidth-1);
            aInit.range(end, i*8) = byte;
            if constexpr (std::is_array_v<P>) {
                words[i / 8] |= (uint64_t)byte << ((i % 8) * 8);
            } else {
                words |= (P)((uint64_t)byte << (i * 8));
            }
        }
        T ref;
        testRefUnpack(ref, aInit);
        Q_ASSERT(testRefPack(ref) == aInit, std::string(sName) + ": testRefPack(testRefUnpack(pattern)) is not the pattern");
        T b;
        b.unpack(words);
        if (!(b == ref)) {
            cout << ref.prt() << endl << b.prt() << endl;
            Q_ASSERT(false, std::string(sName) + ": unpack() differs from the reference layout");
        }
        T d;
        d.assignFrom(ref);
        if (!(d == ref)) {
            cout << ref.prt() << endl << d.prt() << endl;
            Q_ASSERT(false, std::string(sName) + ": assignFrom() of the same type differs from the reference layout");
        }
        T c;
        c.sc_unpack(aInit);
        if (!(c == ref)) {
            cout << ref.prt() << endl << c.prt() << endl;
            Q_ASSERT(false, std::string(sName) + ": sc_unpack() differs from the reference layout");
        }
        P out;
        ref.pack(out);
        sc_bv<T::_bitWidth> outBits;
        for (int i = 0; i < T::_bitWidth; i++) {
            uint64_t word;
            if constexpr (std::is_array_v<P>) {
                word = out[i / 64];
            } else {
                word = (uint64_t)out;
            }
            outBits[i] = (bool)((word >> (i % 64)) & 1);
        }
        if (!(outBits == aInit)) {
            cout << ref.prt() << endl << outBits << endl << aInit << endl;
            Q_ASSERT(false, std::string(sName) + ": pack() differs from the reference layout");
        }
        sc_bv<T::_bitWidth> scPacked = ref.sc_pack();
        if (!(scPacked == aInit)) {
            cout << ref.prt() << endl << scPacked << endl << aInit << endl;
            Q_ASSERT(false, std::string(sName) + ": sc_pack() differs from the reference layout");
        }
        b.pack(out);
        for (int i = 0; i < T::_bitWidth; i++) {
            uint64_t word;
            if constexpr (std::is_array_v<P>) {
                word = out[i / 64];
            } else {
                word = (uint64_t)out;
            }
            outBits[i] = (bool)((word >> (i % 64)) & 1);
        }
        if (!(outBits == aInit)) {
            cout << b.prt() << endl << outBits << endl << aInit << endl;
            Q_ASSERT(false, std::string(sName) + ": pack(unpack(pattern)) is not the pattern");
        }
    }
};
} // namespace xpCppLeaf_test_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsCPP
export namespace xpCppLeaf_test_ns {
using namespace xpCppLeaf_ns;
struct xpCppLeafTestConfigDefault {
    static constexpr uint32_t LEAF_PIXEL_WIDTH = 8;
};
struct xpCppLeafTestConfigMid {
    static constexpr uint32_t LEAF_PIXEL_WIDTH = 16;
};
struct xpCppLeafTestConfigMax {
    static constexpr uint32_t LEAF_PIXEL_WIDTH = 32;
};
std::string test_xpCppLeaf_structs::name(void) { return "test_xpCppLeaf_structs"; }
void test_xpCppLeaf_structs::test(void) {
    std::vector<uint8_t> patterns{0x6a, 0xa6};
    std::vector<uint8_t> signedPatterns{0x00, 0x6a, 0xa6, 0x77, 0x88, 0x55, 0xAA, 0xFF};
    cout << "Running " << name() << endl;
    roundTrip<leafEqSt<xpCppLeafTestConfigDefault>>("leafEqSt", patterns);
    roundTrip<leafEqSt<xpCppLeafTestConfigMid>>("leafEqSt", patterns);
    roundTrip<leafEqSt<xpCppLeafTestConfigMax>>("leafEqSt", patterns);
    roundTrip<leafOrderSt<xpCppLeafTestConfigDefault>>("leafOrderSt", patterns);
    roundTrip<leafOrderSt<xpCppLeafTestConfigMid>>("leafOrderSt", patterns);
    roundTrip<leafOrderSt<xpCppLeafTestConfigMax>>("leafOrderSt", patterns);
    roundTrip<leafSignSt<xpCppLeafTestConfigDefault>>("leafSignSt", signedPatterns);
    roundTrip<leafSignSt<xpCppLeafTestConfigMid>>("leafSignSt", signedPatterns);
    roundTrip<leafSignSt<xpCppLeafTestConfigMax>>("leafSignSt", signedPatterns);
    roundTrip<leafNestSt<xpCppLeafTestConfigDefault>>("leafNestSt", patterns);
    roundTrip<leafNestSt<xpCppLeafTestConfigMid>>("leafNestSt", patterns);
    roundTrip<leafNestSt<xpCppLeafTestConfigMax>>("leafNestSt", patterns);
}
} // namespace xpCppLeaf_test_ns

// GENERATED_CODE_END
