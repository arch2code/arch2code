
// GENERATED_CODE_PARAM --project=xpInhLayout --context=../../yaml/xpInhLayoutTop.yaml --mode=module
//

// GENERATED_CODE_BEGIN --template=moduleScaffold --section=moduleHeader
module;
#include "systemc.h"
#include "logging.h"
#include <algorithm>
#include "bitTwiddling.h"
#include "q_assert.h"

export module xpInhLayout_xpInhLayoutTop;
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=headers

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=constants
export namespace xpInhLayout_xpInhLayoutTop_ns {
//constants

} // namespace xpInhLayout_xpInhLayoutTop_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=types
export namespace xpInhLayout_xpInhLayoutTop_ns {
// types
template<uint32_t IL_WIDTH> using ilPixelT_v = uint64_t; // [max:32] Parameterizable pixel word
template<typename Config> using ilPixelT = ilPixelT_v<Config::IL_WIDTH>;
typedef uint8_t ilTagT; // [8] Sample tag; lowest packed position
typedef uint8_t ilMarkT; // [8] Trailing marker, so a width change also moves an offset

} // namespace xpInhLayout_xpInhLayoutTop_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=enums
export namespace xpInhLayout_xpInhLayoutTop_ns {
// enums

} // namespace xpInhLayout_xpInhLayoutTop_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures
export namespace xpInhLayout_xpInhLayoutTop_ns {
// structures
template<uint32_t IL_WIDTH>
struct ilSt_v {
    ilMarkT mark; //Trailing marker
    ilPixelT_v<IL_WIDTH> data; //Parameterizable pixel payload
    ilTagT tag; //Sample tag

    ilSt_v() = default;

    static constexpr uint16_t _bitWidth = 8 + IL_WIDTH + 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const ilSt_v<IL_WIDTH> & rhs) const {
        bool ret = true;
        ret = ret && (tag == rhs.tag);
        ret = ret && (data == rhs.data);
        ret = ret && (mark == rhs.mark);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const ilSt_v<IL_WIDTH> & v, const std::string & NAME ) {
        sc_trace(tf,v.tag, NAME + ".tag");
        sc_trace(tf,v.data, NAME + ".data");
        sc_trace(tf,v.mark, NAME + ".mark");
    }
    inline friend ostream& operator << ( ostream& os,  ilSt_v const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("tag:0x{:02x} data:0x{:02x} mark:0x{:02x}",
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
        pack_bits((uint64_t *)&_ret, _pos, data, IL_WIDTH);
        _pos += IL_WIDTH;
        pack_bits((uint64_t *)&_ret, _pos, tag, 8);
        _pos += 8;
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        mark = (ilMarkT)((_src >> (_pos & 63)) & (~0ULL >> (64 - (8))));
        _pos += 8;
        data = (ilPixelT_v<IL_WIDTH>)((_src >> (_pos & 63)) & (~0ULL >> (64 - (IL_WIDTH))));
        _pos += IL_WIDTH;
        tag = (ilTagT)((_src >> (_pos & 63)) & (~0ULL >> (64 - (8))));
    }
    inline sc_bv<ilSt_v<IL_WIDTH>::_bitWidth> sc_pack(void) const
    {
        sc_bv<ilSt_v<IL_WIDTH>::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "ilSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<ilSt_v<IL_WIDTH>::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit ilSt_v(const sc_bv<ilSt_v<IL_WIDTH>::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit ilSt_v(
        ilMarkT mark_,
        ilPixelT_v<IL_WIDTH> data_,
        ilTagT tag_) :
        mark(mark_),
        data(data_),
        tag(tag_)
    {}
    explicit ilSt_v(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(tag, _s.tag, 8);
        assign_field_bits(data, _s.data, IL_WIDTH);
        assign_field_bits(mark, _s.mark, 8);
    }

};
template<typename Config> using ilSt = ilSt_v<Config::IL_WIDTH>;
} // namespace xpInhLayout_xpInhLayoutTop_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsHeader
export namespace xpInhLayout_xpInhLayoutTop_ns {
template<uint32_t IL_WIDTH> inline sc_bv<ilSt_v<IL_WIDTH>::_bitWidth> testRefPack(const ilSt_v<IL_WIDTH> &x);
template<uint32_t IL_WIDTH> inline void testRefUnpack(ilSt_v<IL_WIDTH> &x, const sc_bv<ilSt_v<IL_WIDTH>::_bitWidth> &packed_data);
template<uint32_t IL_WIDTH> inline sc_bv<ilSt_v<IL_WIDTH>::_bitWidth> testRefPack(const ilSt_v<IL_WIDTH> &x)
{
    sc_bv<ilSt_v<IL_WIDTH>::_bitWidth> packed_data;
    uint16_t _pos{0};
    packed_data.range(_pos+8-1, _pos) = x.mark;
    _pos += 8;
    packed_data.range(_pos+IL_WIDTH-1, _pos) = x.data;
    _pos += IL_WIDTH;
    packed_data.range(_pos+8-1, _pos) = x.tag;
    _pos += 8;
    return packed_data;
}
template<uint32_t IL_WIDTH> inline void testRefUnpack(ilSt_v<IL_WIDTH> &x, const sc_bv<ilSt_v<IL_WIDTH>::_bitWidth> &packed_data)
{
    uint16_t _pos{0};
    x.mark = (ilMarkT) packed_data.range(_pos+8-1, _pos).to_uint64();
    _pos += 8;
    x.data = (ilPixelT_v<IL_WIDTH>) packed_data.range(_pos+IL_WIDTH-1, _pos).to_uint64();
    _pos += IL_WIDTH;
    x.tag = (ilTagT) packed_data.range(_pos+8-1, _pos).to_uint64();
    _pos += 8;
}
} // namespace xpInhLayout_xpInhLayoutTop_ns
export namespace xpInhLayout_xpInhLayoutTop_test_ns {
class test_xpInhLayoutTop_structs {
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
} // namespace xpInhLayout_xpInhLayoutTop_test_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsCPP
export namespace xpInhLayout_xpInhLayoutTop_test_ns {
using namespace xpInhLayout_xpInhLayoutTop_ns;
struct xpInhLayoutTopTestConfigDefault {
    static constexpr uint32_t IL_WIDTH = 8;
};
struct xpInhLayoutTopTestConfigMid {
    static constexpr uint32_t IL_WIDTH = 16;
};
struct xpInhLayoutTopTestConfigMax {
    static constexpr uint32_t IL_WIDTH = 32;
};
std::string test_xpInhLayoutTop_structs::name(void) { return "test_xpInhLayoutTop_structs"; }
void test_xpInhLayoutTop_structs::test(void) {
    std::vector<uint8_t> patterns{0x6a, 0xa6};
    std::vector<uint8_t> signedPatterns{0x00, 0x6a, 0xa6, 0x77, 0x88, 0x55, 0xAA, 0xFF};
    cout << "Running " << name() << endl;
    roundTrip<ilSt<xpInhLayoutTopTestConfigDefault>>("ilSt", patterns);
    roundTrip<ilSt<xpInhLayoutTopTestConfigMid>>("ilSt", patterns);
    roundTrip<ilSt<xpInhLayoutTopTestConfigMax>>("ilSt", patterns);
}
} // namespace xpInhLayout_xpInhLayoutTop_test_ns

// GENERATED_CODE_END
