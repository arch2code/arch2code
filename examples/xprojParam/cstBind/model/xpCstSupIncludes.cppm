
// GENERATED_CODE_PARAM --project=xpCstBind --context=../../yaml/xpCstSup.yaml --mode=module
//

// GENERATED_CODE_BEGIN --template=moduleScaffold --section=moduleHeader
module;
#include "systemc.h"
#include "logging.h"
#include <algorithm>
#include "bitTwiddling.h"
#include "q_assert.h"

export module xpCstBind_xpCstSup;
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=headers
import xpCstIp;
using namespace xpCstIp_ns;

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=constants
export namespace xpCstBind_xpCstSup_ns {
//constants

} // namespace xpCstBind_xpCstSup_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=types
export namespace xpCstBind_xpCstSup_ns {
// types
template<uint32_t CS_OWN_WIDTH> using csOwnPixelT_v = uint64_t; // [max:32] Own-knob parameterizable pixel word
template<typename Config> using csOwnPixelT = csOwnPixelT_v<Config::CS_OWN_WIDTH>;
template<uint32_t CS_PIXEL_WIDTH> using csIncPixelT_v = uint64_t; // [max:32] Parameterizable pixel word, width from the included constant
template<typename Config> using csIncPixelT = csIncPixelT_v<Config::CS_PIXEL_WIDTH>;

} // namespace xpCstBind_xpCstSup_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=enums
export namespace xpCstBind_xpCstSup_ns {
// enums

} // namespace xpCstBind_xpCstSup_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures
export namespace xpCstBind_xpCstSup_ns {
// structures
template<uint32_t CS_OWN_WIDTH>
struct csOwnSt_v {
    csMarkT mark; //Trailing marker
    csOwnPixelT_v<CS_OWN_WIDTH> data; //Parameterizable pixel payload
    csCfgT cfg; //Width the producing block resolved its pixel width to
    csTagT tag; //Sample sequence tag

    csOwnSt_v() = default;

    static constexpr uint16_t _bitWidth = 8 + CS_OWN_WIDTH + 8 + 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const csOwnSt_v<CS_OWN_WIDTH> & rhs) const {
        bool ret = true;
        ret = ret && (tag == rhs.tag);
        ret = ret && (cfg == rhs.cfg);
        ret = ret && (data == rhs.data);
        ret = ret && (mark == rhs.mark);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const csOwnSt_v<CS_OWN_WIDTH> & v, const std::string & NAME ) {
        sc_trace(tf,v.tag, NAME + ".tag");
        sc_trace(tf,v.cfg, NAME + ".cfg");
        sc_trace(tf,v.data, NAME + ".data");
        sc_trace(tf,v.mark, NAME + ".mark");
    }
    inline friend ostream& operator << ( ostream& os,  csOwnSt_v const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("tag:0x{:02x} cfg:0x{:02x} data:0x{:03x} mark:0x{:02x}",
           (uint64_t) tag,
           (uint64_t) cfg,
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
        pack_bits((uint64_t *)&_ret, _pos, data, CS_OWN_WIDTH);
        _pos += CS_OWN_WIDTH;
        pack_bits((uint64_t *)&_ret, _pos, cfg, 8);
        _pos += 8;
        pack_bits((uint64_t *)&_ret, _pos, tag, 8);
        _pos += 8;
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        mark = (csMarkT)((_src >> (_pos & 63)) & (~0ULL >> (64 - (8))));
        _pos += 8;
        data = (csOwnPixelT_v<CS_OWN_WIDTH>)((_src >> (_pos & 63)) & (~0ULL >> (64 - (CS_OWN_WIDTH))));
        _pos += CS_OWN_WIDTH;
        cfg = (csCfgT)((_src >> (_pos & 63)) & (~0ULL >> (64 - (8))));
        _pos += 8;
        tag = (csTagT)((_src >> (_pos & 63)) & (~0ULL >> (64 - (8))));
    }
    inline sc_bv<csOwnSt_v<CS_OWN_WIDTH>::_bitWidth> sc_pack(void) const
    {
        sc_bv<csOwnSt_v<CS_OWN_WIDTH>::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "csOwnSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<csOwnSt_v<CS_OWN_WIDTH>::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit csOwnSt_v(const sc_bv<csOwnSt_v<CS_OWN_WIDTH>::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit csOwnSt_v(
        csMarkT mark_,
        csOwnPixelT_v<CS_OWN_WIDTH> data_,
        csCfgT cfg_,
        csTagT tag_) :
        mark(mark_),
        data(data_),
        cfg(cfg_),
        tag(tag_)
    {}
    explicit csOwnSt_v(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(tag, _s.tag, 8);
        assign_field_bits(cfg, _s.cfg, 8);
        assign_field_bits(data, _s.data, CS_OWN_WIDTH);
        assign_field_bits(mark, _s.mark, 8);
    }

};
template<typename Config> using csOwnSt = csOwnSt_v<Config::CS_OWN_WIDTH>;
template<uint32_t CS_PIXEL_WIDTH>
struct csIncSt_v {
    csMarkT mark; //Trailing marker
    csIncPixelT_v<CS_PIXEL_WIDTH> data; //Parameterizable pixel payload
    csCfgT cfg; //Width the producing block resolved its pixel width to
    csTagT tag; //Sample sequence tag

    csIncSt_v() = default;

    static constexpr uint16_t _bitWidth = 8 + CS_PIXEL_WIDTH + 8 + 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const csIncSt_v<CS_PIXEL_WIDTH> & rhs) const {
        bool ret = true;
        ret = ret && (tag == rhs.tag);
        ret = ret && (cfg == rhs.cfg);
        ret = ret && (data == rhs.data);
        ret = ret && (mark == rhs.mark);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const csIncSt_v<CS_PIXEL_WIDTH> & v, const std::string & NAME ) {
        sc_trace(tf,v.tag, NAME + ".tag");
        sc_trace(tf,v.cfg, NAME + ".cfg");
        sc_trace(tf,v.data, NAME + ".data");
        sc_trace(tf,v.mark, NAME + ".mark");
    }
    inline friend ostream& operator << ( ostream& os,  csIncSt_v const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("tag:0x{:02x} cfg:0x{:02x} data:0x{:03x} mark:0x{:02x}",
           (uint64_t) tag,
           (uint64_t) cfg,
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
        pack_bits((uint64_t *)&_ret, _pos, data, CS_PIXEL_WIDTH);
        _pos += CS_PIXEL_WIDTH;
        pack_bits((uint64_t *)&_ret, _pos, cfg, 8);
        _pos += 8;
        pack_bits((uint64_t *)&_ret, _pos, tag, 8);
        _pos += 8;
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        mark = (csMarkT)((_src >> (_pos & 63)) & (~0ULL >> (64 - (8))));
        _pos += 8;
        data = (csIncPixelT_v<CS_PIXEL_WIDTH>)((_src >> (_pos & 63)) & (~0ULL >> (64 - (CS_PIXEL_WIDTH))));
        _pos += CS_PIXEL_WIDTH;
        cfg = (csCfgT)((_src >> (_pos & 63)) & (~0ULL >> (64 - (8))));
        _pos += 8;
        tag = (csTagT)((_src >> (_pos & 63)) & (~0ULL >> (64 - (8))));
    }
    inline sc_bv<csIncSt_v<CS_PIXEL_WIDTH>::_bitWidth> sc_pack(void) const
    {
        sc_bv<csIncSt_v<CS_PIXEL_WIDTH>::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "csIncSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<csIncSt_v<CS_PIXEL_WIDTH>::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit csIncSt_v(const sc_bv<csIncSt_v<CS_PIXEL_WIDTH>::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit csIncSt_v(
        csMarkT mark_,
        csIncPixelT_v<CS_PIXEL_WIDTH> data_,
        csCfgT cfg_,
        csTagT tag_) :
        mark(mark_),
        data(data_),
        cfg(cfg_),
        tag(tag_)
    {}
    explicit csIncSt_v(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(tag, _s.tag, 8);
        assign_field_bits(cfg, _s.cfg, 8);
        assign_field_bits(data, _s.data, CS_PIXEL_WIDTH);
        assign_field_bits(mark, _s.mark, 8);
    }

};
template<typename Config> using csIncSt = csIncSt_v<Config::CS_PIXEL_WIDTH>;
} // namespace xpCstBind_xpCstSup_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsHeader
export namespace xpCstBind_xpCstSup_ns {
template<uint32_t CS_OWN_WIDTH> inline sc_bv<csOwnSt_v<CS_OWN_WIDTH>::_bitWidth> testRefPack(const csOwnSt_v<CS_OWN_WIDTH> &x);
template<uint32_t CS_OWN_WIDTH> inline void testRefUnpack(csOwnSt_v<CS_OWN_WIDTH> &x, const sc_bv<csOwnSt_v<CS_OWN_WIDTH>::_bitWidth> &packed_data);
template<uint32_t CS_PIXEL_WIDTH> inline sc_bv<csIncSt_v<CS_PIXEL_WIDTH>::_bitWidth> testRefPack(const csIncSt_v<CS_PIXEL_WIDTH> &x);
template<uint32_t CS_PIXEL_WIDTH> inline void testRefUnpack(csIncSt_v<CS_PIXEL_WIDTH> &x, const sc_bv<csIncSt_v<CS_PIXEL_WIDTH>::_bitWidth> &packed_data);
template<uint32_t CS_OWN_WIDTH> inline sc_bv<csOwnSt_v<CS_OWN_WIDTH>::_bitWidth> testRefPack(const csOwnSt_v<CS_OWN_WIDTH> &x)
{
    sc_bv<csOwnSt_v<CS_OWN_WIDTH>::_bitWidth> packed_data;
    uint16_t _pos{0};
    packed_data.range(_pos+8-1, _pos) = x.mark;
    _pos += 8;
    packed_data.range(_pos+CS_OWN_WIDTH-1, _pos) = x.data;
    _pos += CS_OWN_WIDTH;
    packed_data.range(_pos+8-1, _pos) = x.cfg;
    _pos += 8;
    packed_data.range(_pos+8-1, _pos) = x.tag;
    _pos += 8;
    return packed_data;
}
template<uint32_t CS_OWN_WIDTH> inline void testRefUnpack(csOwnSt_v<CS_OWN_WIDTH> &x, const sc_bv<csOwnSt_v<CS_OWN_WIDTH>::_bitWidth> &packed_data)
{
    uint16_t _pos{0};
    x.mark = (csMarkT) packed_data.range(_pos+8-1, _pos).to_uint64();
    _pos += 8;
    x.data = (csOwnPixelT_v<CS_OWN_WIDTH>) packed_data.range(_pos+CS_OWN_WIDTH-1, _pos).to_uint64();
    _pos += CS_OWN_WIDTH;
    x.cfg = (csCfgT) packed_data.range(_pos+8-1, _pos).to_uint64();
    _pos += 8;
    x.tag = (csTagT) packed_data.range(_pos+8-1, _pos).to_uint64();
    _pos += 8;
}
template<uint32_t CS_PIXEL_WIDTH> inline sc_bv<csIncSt_v<CS_PIXEL_WIDTH>::_bitWidth> testRefPack(const csIncSt_v<CS_PIXEL_WIDTH> &x)
{
    sc_bv<csIncSt_v<CS_PIXEL_WIDTH>::_bitWidth> packed_data;
    uint16_t _pos{0};
    packed_data.range(_pos+8-1, _pos) = x.mark;
    _pos += 8;
    packed_data.range(_pos+CS_PIXEL_WIDTH-1, _pos) = x.data;
    _pos += CS_PIXEL_WIDTH;
    packed_data.range(_pos+8-1, _pos) = x.cfg;
    _pos += 8;
    packed_data.range(_pos+8-1, _pos) = x.tag;
    _pos += 8;
    return packed_data;
}
template<uint32_t CS_PIXEL_WIDTH> inline void testRefUnpack(csIncSt_v<CS_PIXEL_WIDTH> &x, const sc_bv<csIncSt_v<CS_PIXEL_WIDTH>::_bitWidth> &packed_data)
{
    uint16_t _pos{0};
    x.mark = (csMarkT) packed_data.range(_pos+8-1, _pos).to_uint64();
    _pos += 8;
    x.data = (csIncPixelT_v<CS_PIXEL_WIDTH>) packed_data.range(_pos+CS_PIXEL_WIDTH-1, _pos).to_uint64();
    _pos += CS_PIXEL_WIDTH;
    x.cfg = (csCfgT) packed_data.range(_pos+8-1, _pos).to_uint64();
    _pos += 8;
    x.tag = (csTagT) packed_data.range(_pos+8-1, _pos).to_uint64();
    _pos += 8;
}
} // namespace xpCstBind_xpCstSup_ns
export namespace xpCstBind_xpCstSup_test_ns {
class test_xpCstSup_structs {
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
} // namespace xpCstBind_xpCstSup_test_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsCPP
export namespace xpCstBind_xpCstSup_test_ns {
using namespace xpCstBind_xpCstSup_ns;
struct xpCstSupTestConfigDefault {
    static constexpr uint32_t CS_OWN_WIDTH = 12;
    static constexpr uint32_t CS_PIXEL_WIDTH = 12;
};
struct xpCstSupTestConfigMid {
    static constexpr uint32_t CS_OWN_WIDTH = 16;
    static constexpr uint32_t CS_PIXEL_WIDTH = 16;
};
struct xpCstSupTestConfigMax {
    static constexpr uint32_t CS_OWN_WIDTH = 32;
    static constexpr uint32_t CS_PIXEL_WIDTH = 32;
};
std::string test_xpCstSup_structs::name(void) { return "test_xpCstSup_structs"; }
void test_xpCstSup_structs::test(void) {
    std::vector<uint8_t> patterns{0x6a, 0xa6};
    std::vector<uint8_t> signedPatterns{0x00, 0x6a, 0xa6, 0x77, 0x88, 0x55, 0xAA, 0xFF};
    cout << "Running " << name() << endl;
    roundTrip<csOwnSt<xpCstSupTestConfigDefault>>("csOwnSt", patterns);
    roundTrip<csOwnSt<xpCstSupTestConfigMid>>("csOwnSt", patterns);
    roundTrip<csOwnSt<xpCstSupTestConfigMax>>("csOwnSt", patterns);
    roundTrip<csIncSt<xpCstSupTestConfigDefault>>("csIncSt", patterns);
    roundTrip<csIncSt<xpCstSupTestConfigMid>>("csIncSt", patterns);
    roundTrip<csIncSt<xpCstSupTestConfigMax>>("csIncSt", patterns);
}
} // namespace xpCstBind_xpCstSup_test_ns

// GENERATED_CODE_END
