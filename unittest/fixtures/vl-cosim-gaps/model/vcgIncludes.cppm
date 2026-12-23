
// GENERATED_CODE_PARAM --project=vlCosimGaps --context=../../yaml/vcg.yaml --mode=module
//

// GENERATED_CODE_BEGIN --template=moduleScaffold --section=moduleHeader
module;
#include "systemc.h"
#include "logging.h"
#include <algorithm>
#include "bitTwiddling.h"
#include "q_assert.h"

export module vlCosimGaps_vcg;
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=headers

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=constants
export namespace vlCosimGaps_vcg_ns {
//constants
inline constexpr uint32_t VCG_BEATS = 48;  // Beats vcgLvl sends and vcgSnk takes
inline constexpr uint32_t VCG_TAKEN = 255;  // Status vcgLvl shows from the edge that takes a beat to its next beat

} // namespace vlCosimGaps_vcg_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=types
export namespace vlCosimGaps_vcg_ns {
// types
typedef uint8_t vcgByteT; // [8] Beat value and status

} // namespace vlCosimGaps_vcg_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=enums
export namespace vlCosimGaps_vcg_ns {
// enums

} // namespace vlCosimGaps_vcg_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures
export namespace vlCosimGaps_vcg_ns {
// structures
struct vcgLvlSt {
    vcgByteT lvl; //The value of the beat on offer, or VCG_TAKEN

    vcgLvlSt() {}

    static constexpr uint16_t _bitWidth = 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    inline bool operator == (const vcgLvlSt & rhs) const {
        bool ret = true;
        ret = ret && (lvl == rhs.lvl);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const vcgLvlSt & v, const std::string & NAME ) {
        sc_trace(tf,v.lvl, NAME + ".lvl");
    }
    inline friend ostream& operator << ( ostream& os,  vcgLvlSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("lvl:0x{:02x}",
           (uint64_t) lvl
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = lvl;
    }
    inline void unpack(const _packedSt &_src)
    {
        lvl = (vcgByteT)((_src));
    }
    inline sc_bv<vcgLvlSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<vcgLvlSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "vcgLvlSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<vcgLvlSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit vcgLvlSt(const sc_bv<vcgLvlSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit vcgLvlSt(
        vcgByteT lvl_) :
        lvl(lvl_)
    {}
    explicit vcgLvlSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(lvl, _s.lvl, 8);
    }

};
struct vcgBeatSt {
    vcgByteT val; //Beat value, 1 to VCG_BEATS

    vcgBeatSt() {}

    static constexpr uint16_t _bitWidth = 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    inline bool operator == (const vcgBeatSt & rhs) const {
        bool ret = true;
        ret = ret && (val == rhs.val);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const vcgBeatSt & v, const std::string & NAME ) {
        sc_trace(tf,v.val, NAME + ".val");
    }
    inline friend ostream& operator << ( ostream& os,  vcgBeatSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("val:0x{:02x}",
           (uint64_t) val
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = val;
    }
    inline void unpack(const _packedSt &_src)
    {
        val = (vcgByteT)((_src));
    }
    inline sc_bv<vcgBeatSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<vcgBeatSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "vcgBeatSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<vcgBeatSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit vcgBeatSt(const sc_bv<vcgBeatSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit vcgBeatSt(
        vcgByteT val_) :
        val(val_)
    {}
    explicit vcgBeatSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(val, _s.val, 8);
    }

};
} // namespace vlCosimGaps_vcg_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsHeader
export namespace vlCosimGaps_vcg_ns {
inline sc_bv<vcgLvlSt::_bitWidth> testRefPack(const vcgLvlSt &x);
inline void testRefUnpack(vcgLvlSt &x, const sc_bv<vcgLvlSt::_bitWidth> &packed_data);
inline sc_bv<vcgBeatSt::_bitWidth> testRefPack(const vcgBeatSt &x);
inline void testRefUnpack(vcgBeatSt &x, const sc_bv<vcgBeatSt::_bitWidth> &packed_data);
inline sc_bv<vcgLvlSt::_bitWidth> testRefPack(const vcgLvlSt &x)
{
    sc_bv<vcgLvlSt::_bitWidth> packed_data;
    packed_data.range(0+8-1, 0) = x.lvl;
    return packed_data;
}
inline void testRefUnpack(vcgLvlSt &x, const sc_bv<vcgLvlSt::_bitWidth> &packed_data)
{
    x.lvl = (vcgByteT) packed_data.range(0+8-1, 0).to_uint64();
}
inline sc_bv<vcgBeatSt::_bitWidth> testRefPack(const vcgBeatSt &x)
{
    sc_bv<vcgBeatSt::_bitWidth> packed_data;
    packed_data.range(0+8-1, 0) = x.val;
    return packed_data;
}
inline void testRefUnpack(vcgBeatSt &x, const sc_bv<vcgBeatSt::_bitWidth> &packed_data)
{
    x.val = (vcgByteT) packed_data.range(0+8-1, 0).to_uint64();
}
} // namespace vlCosimGaps_vcg_ns
export namespace vlCosimGaps_vcg_test_ns {
class test_vcg_structs {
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
} // namespace vlCosimGaps_vcg_test_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsCPP
export namespace vlCosimGaps_vcg_test_ns {
using namespace vlCosimGaps_vcg_ns;
std::string test_vcg_structs::name(void) { return "test_vcg_structs"; }
void test_vcg_structs::test(void) {
    std::vector<uint8_t> patterns{0x6a, 0xa6};
    std::vector<uint8_t> signedPatterns{0x00, 0x6a, 0xa6, 0x77, 0x88, 0x55, 0xAA, 0xFF};
    cout << "Running " << name() << endl;
    roundTrip<vcgLvlSt>("vcgLvlSt", patterns);
    roundTrip<vcgBeatSt>("vcgBeatSt", patterns);
}
} // namespace vlCosimGaps_vcg_test_ns

// GENERATED_CODE_END
