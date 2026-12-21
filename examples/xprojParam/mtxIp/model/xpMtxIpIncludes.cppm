
// GENERATED_CODE_PARAM --project=xpMtxIp --context=../../yaml/xpMtxIp.yaml --mode=module
//

// GENERATED_CODE_BEGIN --template=moduleScaffold --section=moduleHeader
module;
#include "systemc.h"
#include "logging.h"
#include <algorithm>
#include "bitTwiddling.h"
#include "q_assert.h"

export module xpMtxIp;
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=headers

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=constants
export namespace xpMtxIp_ns {
//constants

} // namespace xpMtxIp_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=types
export namespace xpMtxIp_ns {
// types
template<uint32_t MI_SRC_WIDTH> using miSrcPixelT_v = uint64_t; // [max:32] Producer parameterizable pixel word
template<typename Config> using miSrcPixelT = miSrcPixelT_v<Config::MI_SRC_WIDTH>;
template<uint32_t MI_DST_WIDTH> using miDstPixelT_v = uint64_t; // [max:64] Consumer parameterizable pixel word
template<typename Config> using miDstPixelT = miDstPixelT_v<Config::MI_DST_WIDTH>;
typedef uint8_t miTagT; // [8] Sample sequence tag; low packed position
typedef uint8_t miMarkT; // [8] Trailing marker; sits above the pixel so a wrong-width pixel shifts it
typedef uint16_t miLitPixelT; // [12] Literal pixel word at the same resolved width as the parameterized ones

} // namespace xpMtxIp_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=enums
export namespace xpMtxIp_ns {
// enums

} // namespace xpMtxIp_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures
export namespace xpMtxIp_ns {
// structures
struct miSrcLitSt {
    miMarkT mark; //Trailing marker
    miLitPixelT data; //Literal pixel payload
    miTagT tag; //Sample sequence tag

    miSrcLitSt() = default;

    static constexpr uint16_t _bitWidth = 8 + 12 + 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const miSrcLitSt & rhs) const {
        bool ret = true;
        ret = ret && (tag == rhs.tag);
        ret = ret && (data == rhs.data);
        ret = ret && (mark == rhs.mark);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const miSrcLitSt & v, const std::string & NAME ) {
        sc_trace(tf,v.tag, NAME + ".tag");
        sc_trace(tf,v.data, NAME + ".data");
        sc_trace(tf,v.mark, NAME + ".mark");
    }
    inline friend ostream& operator << ( ostream& os,  miSrcLitSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("tag:0x{:02x} data:0x{:03x} mark:0x{:02x}",
           (uint64_t) tag,
           (uint64_t) data,
           (uint64_t) mark
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = mark;
        _ret |= (uint32_t)data << (8 & 31);
        _ret |= (uint32_t)tag << (20 & 31);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        mark = (miMarkT)((_src >> (_pos & 31)) & ((1ULL << 8) - 1));
        _pos += 8;
        data = (miLitPixelT)((_src >> (_pos & 31)) & ((1ULL << 12) - 1));
        _pos += 12;
        tag = (miTagT)((_src >> (_pos & 31)) & ((1ULL << 8) - 1));
    }
    inline sc_bv<miSrcLitSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<miSrcLitSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "miSrcLitSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<miSrcLitSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit miSrcLitSt(const sc_bv<miSrcLitSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit miSrcLitSt(
        miMarkT mark_,
        miLitPixelT data_,
        miTagT tag_) :
        mark(mark_),
        data(data_),
        tag(tag_)
    {}
    explicit miSrcLitSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(tag, _s.tag, 8);
        assign_field_bits(data, _s.data, 12);
        assign_field_bits(mark, _s.mark, 8);
    }

};
template<uint32_t MI_SRC_WIDTH>
struct miSrcParSt_v {
    miMarkT mark; //Trailing marker
    miSrcPixelT_v<MI_SRC_WIDTH> data; //Parameterizable pixel payload
    miTagT tag; //Sample sequence tag

    miSrcParSt_v() = default;

    static constexpr uint16_t _bitWidth = 8 + MI_SRC_WIDTH + 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const miSrcParSt_v<MI_SRC_WIDTH> & rhs) const {
        bool ret = true;
        ret = ret && (tag == rhs.tag);
        ret = ret && (data == rhs.data);
        ret = ret && (mark == rhs.mark);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const miSrcParSt_v<MI_SRC_WIDTH> & v, const std::string & NAME ) {
        sc_trace(tf,v.tag, NAME + ".tag");
        sc_trace(tf,v.data, NAME + ".data");
        sc_trace(tf,v.mark, NAME + ".mark");
    }
    inline friend ostream& operator << ( ostream& os,  miSrcParSt_v const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("tag:0x{:02x} data:0x{:03x} mark:0x{:02x}",
           (uint64_t) tag,
           (uint64_t) data,
           (uint64_t) mark
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        pack_bits((uint64_t *)&_ret, _pos, mark, 8);
        _pos += 8;
        pack_bits((uint64_t *)&_ret, _pos, data, MI_SRC_WIDTH);
        _pos += MI_SRC_WIDTH;
        pack_bits((uint64_t *)&_ret, _pos, tag, 8);
        _pos += 8;
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        mark = (miMarkT)((_src >> (_pos & 63)) & (~0ULL >> (64 - (8))));
        _pos += 8;
        data = (miSrcPixelT_v<MI_SRC_WIDTH>)((_src >> (_pos & 63)) & (~0ULL >> (64 - (MI_SRC_WIDTH))));
        _pos += MI_SRC_WIDTH;
        tag = (miTagT)((_src >> (_pos & 63)) & (~0ULL >> (64 - (8))));
    }
    inline sc_bv<miSrcParSt_v<MI_SRC_WIDTH>::_bitWidth> sc_pack(void) const
    {
        sc_bv<miSrcParSt_v<MI_SRC_WIDTH>::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "miSrcParSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<miSrcParSt_v<MI_SRC_WIDTH>::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit miSrcParSt_v(const sc_bv<miSrcParSt_v<MI_SRC_WIDTH>::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit miSrcParSt_v(
        miMarkT mark_,
        miSrcPixelT_v<MI_SRC_WIDTH> data_,
        miTagT tag_) :
        mark(mark_),
        data(data_),
        tag(tag_)
    {}
    explicit miSrcParSt_v(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(tag, _s.tag, 8);
        assign_field_bits(data, _s.data, MI_SRC_WIDTH);
        assign_field_bits(mark, _s.mark, 8);
    }

};
template<typename Config> using miSrcParSt = miSrcParSt_v<Config::MI_SRC_WIDTH>;
struct miDstLitSt {
    miMarkT mark; //Trailing marker
    miLitPixelT data; //Literal pixel payload
    miTagT tag; //Sample sequence tag

    miDstLitSt() = default;

    static constexpr uint16_t _bitWidth = 8 + 12 + 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const miDstLitSt & rhs) const {
        bool ret = true;
        ret = ret && (tag == rhs.tag);
        ret = ret && (data == rhs.data);
        ret = ret && (mark == rhs.mark);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const miDstLitSt & v, const std::string & NAME ) {
        sc_trace(tf,v.tag, NAME + ".tag");
        sc_trace(tf,v.data, NAME + ".data");
        sc_trace(tf,v.mark, NAME + ".mark");
    }
    inline friend ostream& operator << ( ostream& os,  miDstLitSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("tag:0x{:02x} data:0x{:03x} mark:0x{:02x}",
           (uint64_t) tag,
           (uint64_t) data,
           (uint64_t) mark
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = mark;
        _ret |= (uint32_t)data << (8 & 31);
        _ret |= (uint32_t)tag << (20 & 31);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        mark = (miMarkT)((_src >> (_pos & 31)) & ((1ULL << 8) - 1));
        _pos += 8;
        data = (miLitPixelT)((_src >> (_pos & 31)) & ((1ULL << 12) - 1));
        _pos += 12;
        tag = (miTagT)((_src >> (_pos & 31)) & ((1ULL << 8) - 1));
    }
    inline sc_bv<miDstLitSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<miDstLitSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "miDstLitSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<miDstLitSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit miDstLitSt(const sc_bv<miDstLitSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit miDstLitSt(
        miMarkT mark_,
        miLitPixelT data_,
        miTagT tag_) :
        mark(mark_),
        data(data_),
        tag(tag_)
    {}
    explicit miDstLitSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(tag, _s.tag, 8);
        assign_field_bits(data, _s.data, 12);
        assign_field_bits(mark, _s.mark, 8);
    }

};
template<uint32_t MI_DST_WIDTH>
struct miDstParSt_v {
    miMarkT mark; //Trailing marker
    miDstPixelT_v<MI_DST_WIDTH> data; //Parameterizable pixel payload
    miTagT tag; //Sample sequence tag

    miDstParSt_v() = default;

    static constexpr uint16_t _bitWidth = 8 + MI_DST_WIDTH + 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt[2];
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const miDstParSt_v<MI_DST_WIDTH> & rhs) const {
        bool ret = true;
        ret = ret && (tag == rhs.tag);
        ret = ret && (data == rhs.data);
        ret = ret && (mark == rhs.mark);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const miDstParSt_v<MI_DST_WIDTH> & v, const std::string & NAME ) {
        sc_trace(tf,v.tag, NAME + ".tag");
        sc_trace(tf,v.data, NAME + ".data");
        sc_trace(tf,v.mark, NAME + ".mark");
    }
    inline friend ostream& operator << ( ostream& os,  miDstParSt_v const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("tag:0x{:02x} data:0x{:03x} mark:0x{:02x}",
           (uint64_t) tag,
           (uint64_t) data,
           (uint64_t) mark
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        pack_bits((uint64_t *)&_ret, _pos, mark, 8);
        _pos += 8;
        pack_bits((uint64_t *)&_ret, _pos, data, MI_DST_WIDTH);
        _pos += MI_DST_WIDTH;
        pack_bits((uint64_t *)&_ret, _pos, tag, 8);
        _pos += 8;
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        mark = (miMarkT)((_src[ _pos >> 6 ] >> (_pos & 63)) & (~0ULL >> (64 - (8))));
        _pos += 8;
        data = (miDstPixelT_v<MI_DST_WIDTH>)((_src[ _pos >> 6 ] >> (_pos & 63)) & (~0ULL >> (64 - (MI_DST_WIDTH))));
        if ((_pos & 63) + MI_DST_WIDTH > 64) {
            data = (miDstPixelT_v<MI_DST_WIDTH>)(data | ((_src[ (_pos >> 6) + 1 ] << (64 - (_pos & 63))) & (~0ULL >> (64 - (MI_DST_WIDTH)))));
        }
        _pos += MI_DST_WIDTH;
        tag = (miTagT)((_src[ _pos >> 6 ] >> (_pos & 63)) & (~0ULL >> (64 - (8))));
        if ((_pos & 63) + 8 > 64) {
            tag = (miTagT)(tag | ((_src[ (_pos >> 6) + 1 ] << (64 - (_pos & 63))) & (~0ULL >> (64 - (8)))));
        }
    }
    inline sc_bv<miDstParSt_v<MI_DST_WIDTH>::_bitWidth> sc_pack(void) const
    {
        sc_bv<miDstParSt_v<MI_DST_WIDTH>::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)(_packed[i >> 1] >> ((i & 1) * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "miDstParSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<miDstParSt_v<MI_DST_WIDTH>::_bitWidth> &packed_data)
    {
        _packedSt _words{};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _words[i >> 1] |= (uint64_t)packed_data.get_word(i) << ((i & 1) * 32);
        }
        unpack(_words);
    }
    explicit miDstParSt_v(const sc_bv<miDstParSt_v<MI_DST_WIDTH>::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit miDstParSt_v(
        miMarkT mark_,
        miDstPixelT_v<MI_DST_WIDTH> data_,
        miTagT tag_) :
        mark(mark_),
        data(data_),
        tag(tag_)
    {}
    explicit miDstParSt_v(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(tag, _s.tag, 8);
        assign_field_bits(data, _s.data, MI_DST_WIDTH);
        assign_field_bits(mark, _s.mark, 8);
    }

};
template<typename Config> using miDstParSt = miDstParSt_v<Config::MI_DST_WIDTH>;
} // namespace xpMtxIp_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsHeader
export namespace xpMtxIp_ns {
inline sc_bv<miSrcLitSt::_bitWidth> testRefPack(const miSrcLitSt &x);
inline void testRefUnpack(miSrcLitSt &x, const sc_bv<miSrcLitSt::_bitWidth> &packed_data);
template<uint32_t MI_SRC_WIDTH> inline sc_bv<miSrcParSt_v<MI_SRC_WIDTH>::_bitWidth> testRefPack(const miSrcParSt_v<MI_SRC_WIDTH> &x);
template<uint32_t MI_SRC_WIDTH> inline void testRefUnpack(miSrcParSt_v<MI_SRC_WIDTH> &x, const sc_bv<miSrcParSt_v<MI_SRC_WIDTH>::_bitWidth> &packed_data);
inline sc_bv<miDstLitSt::_bitWidth> testRefPack(const miDstLitSt &x);
inline void testRefUnpack(miDstLitSt &x, const sc_bv<miDstLitSt::_bitWidth> &packed_data);
template<uint32_t MI_DST_WIDTH> inline sc_bv<miDstParSt_v<MI_DST_WIDTH>::_bitWidth> testRefPack(const miDstParSt_v<MI_DST_WIDTH> &x);
template<uint32_t MI_DST_WIDTH> inline void testRefUnpack(miDstParSt_v<MI_DST_WIDTH> &x, const sc_bv<miDstParSt_v<MI_DST_WIDTH>::_bitWidth> &packed_data);
inline sc_bv<miSrcLitSt::_bitWidth> testRefPack(const miSrcLitSt &x)
{
    sc_bv<miSrcLitSt::_bitWidth> packed_data;
    packed_data.range(0+8-1, 0) = x.mark;
    packed_data.range(8+12-1, 8) = x.data;
    packed_data.range(20+8-1, 20) = x.tag;
    return packed_data;
}
inline void testRefUnpack(miSrcLitSt &x, const sc_bv<miSrcLitSt::_bitWidth> &packed_data)
{
    x.mark = (miMarkT) packed_data.range(0+8-1, 0).to_uint64();
    x.data = (miLitPixelT) packed_data.range(8+12-1, 8).to_uint64();
    x.tag = (miTagT) packed_data.range(20+8-1, 20).to_uint64();
}
template<uint32_t MI_SRC_WIDTH> inline sc_bv<miSrcParSt_v<MI_SRC_WIDTH>::_bitWidth> testRefPack(const miSrcParSt_v<MI_SRC_WIDTH> &x)
{
    sc_bv<miSrcParSt_v<MI_SRC_WIDTH>::_bitWidth> packed_data;
    uint16_t _pos{0};
    packed_data.range(_pos+8-1, _pos) = x.mark;
    _pos += 8;
    packed_data.range(_pos+MI_SRC_WIDTH-1, _pos) = x.data;
    _pos += MI_SRC_WIDTH;
    packed_data.range(_pos+8-1, _pos) = x.tag;
    _pos += 8;
    return packed_data;
}
template<uint32_t MI_SRC_WIDTH> inline void testRefUnpack(miSrcParSt_v<MI_SRC_WIDTH> &x, const sc_bv<miSrcParSt_v<MI_SRC_WIDTH>::_bitWidth> &packed_data)
{
    uint16_t _pos{0};
    x.mark = (miMarkT) packed_data.range(_pos+8-1, _pos).to_uint64();
    _pos += 8;
    x.data = (miSrcPixelT_v<MI_SRC_WIDTH>) packed_data.range(_pos+MI_SRC_WIDTH-1, _pos).to_uint64();
    _pos += MI_SRC_WIDTH;
    x.tag = (miTagT) packed_data.range(_pos+8-1, _pos).to_uint64();
    _pos += 8;
}
inline sc_bv<miDstLitSt::_bitWidth> testRefPack(const miDstLitSt &x)
{
    sc_bv<miDstLitSt::_bitWidth> packed_data;
    packed_data.range(0+8-1, 0) = x.mark;
    packed_data.range(8+12-1, 8) = x.data;
    packed_data.range(20+8-1, 20) = x.tag;
    return packed_data;
}
inline void testRefUnpack(miDstLitSt &x, const sc_bv<miDstLitSt::_bitWidth> &packed_data)
{
    x.mark = (miMarkT) packed_data.range(0+8-1, 0).to_uint64();
    x.data = (miLitPixelT) packed_data.range(8+12-1, 8).to_uint64();
    x.tag = (miTagT) packed_data.range(20+8-1, 20).to_uint64();
}
template<uint32_t MI_DST_WIDTH> inline sc_bv<miDstParSt_v<MI_DST_WIDTH>::_bitWidth> testRefPack(const miDstParSt_v<MI_DST_WIDTH> &x)
{
    sc_bv<miDstParSt_v<MI_DST_WIDTH>::_bitWidth> packed_data;
    uint16_t _pos{0};
    packed_data.range(_pos+8-1, _pos) = x.mark;
    _pos += 8;
    packed_data.range(_pos+MI_DST_WIDTH-1, _pos) = x.data;
    _pos += MI_DST_WIDTH;
    packed_data.range(_pos+8-1, _pos) = x.tag;
    _pos += 8;
    return packed_data;
}
template<uint32_t MI_DST_WIDTH> inline void testRefUnpack(miDstParSt_v<MI_DST_WIDTH> &x, const sc_bv<miDstParSt_v<MI_DST_WIDTH>::_bitWidth> &packed_data)
{
    uint16_t _pos{0};
    x.mark = (miMarkT) packed_data.range(_pos+8-1, _pos).to_uint64();
    _pos += 8;
    x.data = (miDstPixelT_v<MI_DST_WIDTH>) packed_data.range(_pos+MI_DST_WIDTH-1, _pos).to_uint64();
    _pos += MI_DST_WIDTH;
    x.tag = (miTagT) packed_data.range(_pos+8-1, _pos).to_uint64();
    _pos += 8;
}
} // namespace xpMtxIp_ns
export namespace xpMtxIp_test_ns {
class test_xpMtxIp_structs {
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
} // namespace xpMtxIp_test_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsCPP
export namespace xpMtxIp_test_ns {
using namespace xpMtxIp_ns;
struct xpMtxIpTestConfigDefault {
    static constexpr uint32_t MI_SRC_WIDTH = 12;
    static constexpr uint32_t MI_DST_WIDTH = 12;
};
struct xpMtxIpTestConfigMid {
    static constexpr uint32_t MI_SRC_WIDTH = 16;
    static constexpr uint32_t MI_DST_WIDTH = 32;
};
struct xpMtxIpTestConfigMax {
    static constexpr uint32_t MI_SRC_WIDTH = 32;
    static constexpr uint32_t MI_DST_WIDTH = 64;
};
std::string test_xpMtxIp_structs::name(void) { return "test_xpMtxIp_structs"; }
void test_xpMtxIp_structs::test(void) {
    std::vector<uint8_t> patterns{0x6a, 0xa6};
    std::vector<uint8_t> signedPatterns{0x00, 0x6a, 0xa6, 0x77, 0x88, 0x55, 0xAA, 0xFF};
    cout << "Running " << name() << endl;
    roundTrip<miSrcLitSt>("miSrcLitSt", patterns);
    roundTrip<miSrcParSt<xpMtxIpTestConfigDefault>>("miSrcParSt", patterns);
    roundTrip<miSrcParSt<xpMtxIpTestConfigMid>>("miSrcParSt", patterns);
    roundTrip<miSrcParSt<xpMtxIpTestConfigMax>>("miSrcParSt", patterns);
    roundTrip<miDstLitSt>("miDstLitSt", patterns);
    roundTrip<miDstParSt<xpMtxIpTestConfigDefault>>("miDstParSt", patterns);
    roundTrip<miDstParSt<xpMtxIpTestConfigMid>>("miDstParSt", patterns);
    roundTrip<miDstParSt<xpMtxIpTestConfigMax>>("miDstParSt", patterns);
}
} // namespace xpMtxIp_test_ns

// GENERATED_CODE_END
