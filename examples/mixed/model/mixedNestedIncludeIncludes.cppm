
// GENERATED_CODE_PARAM --project=mixed --context=mixedNestedInclude.yaml --mode=module
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_BEGIN --template=moduleScaffold --section=moduleHeader
module;
#include "systemc.h"
#include "logging.h"
#include <algorithm>
#include "bitTwiddling.h"
#include "q_assert.h"

export module mixed_mixedNestedInclude;
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=headers

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=constants
export namespace mixed_mixedNestedInclude_ns {
//constants
inline constexpr uint32_t DSIZE = 1;  // The size of D
inline constexpr uint32_t DSIZE2 = 2;  // The size of D2

} // namespace mixed_mixedNestedInclude_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=types
export namespace mixed_mixedNestedInclude_ns {
// types
typedef uint16_t dupTestT; // [13] yet another type

} // namespace mixed_mixedNestedInclude_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=enums
export namespace mixed_mixedNestedInclude_ns {
// enums

} // namespace mixed_mixedNestedInclude_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures
export namespace mixed_mixedNestedInclude_ns {
// structures
struct dupTestSt {
    dupTestT bob; //A test structure

    dupTestSt() = default;

    static constexpr uint16_t _bitWidth = 13;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint16_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const dupTestSt & rhs) const {
        bool ret = true;
        ret = ret && (bob == rhs.bob);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const dupTestSt & v, const std::string & NAME ) {
        sc_trace(tf,v.bob, NAME + ".bob");
    }
    inline friend ostream& operator << ( ostream& os,  dupTestSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("bob:0x{:04x}",
           (uint64_t) bob
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = bob;
    }
    inline void unpack(const _packedSt &_src)
    {
        bob = (dupTestT)((_src) & ((1ULL << 13) - 1));
    }
    inline sc_bv<dupTestSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<dupTestSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "dupTestSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<dupTestSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit dupTestSt(const sc_bv<dupTestSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit dupTestSt(
        dupTestT bob_) :
        bob(bob_)
    {}
    explicit dupTestSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(bob, _s.bob, 13);
    }

};
} // namespace mixed_mixedNestedInclude_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsHeader
export namespace mixed_mixedNestedInclude_ns {
inline sc_bv<dupTestSt::_bitWidth> testRefPack(const dupTestSt &x);
inline void testRefUnpack(dupTestSt &x, const sc_bv<dupTestSt::_bitWidth> &packed_data);
inline sc_bv<dupTestSt::_bitWidth> testRefPack(const dupTestSt &x)
{
    sc_bv<dupTestSt::_bitWidth> packed_data;
    packed_data.range(0+13-1, 0) = x.bob;
    return packed_data;
}
inline void testRefUnpack(dupTestSt &x, const sc_bv<dupTestSt::_bitWidth> &packed_data)
{
    x.bob = (dupTestT) packed_data.range(0+13-1, 0).to_uint64();
}
} // namespace mixed_mixedNestedInclude_ns
export namespace mixed_mixedNestedInclude_test_ns {
class test_mixedNestedInclude_structs {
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
} // namespace mixed_mixedNestedInclude_test_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsCPP
export namespace mixed_mixedNestedInclude_test_ns {
using namespace mixed_mixedNestedInclude_ns;
std::string test_mixedNestedInclude_structs::name(void) { return "test_mixedNestedInclude_structs"; }
void test_mixedNestedInclude_structs::test(void) {
    std::vector<uint8_t> patterns{0x6a, 0xa6};
    std::vector<uint8_t> signedPatterns{0x00, 0x6a, 0xa6, 0x77, 0x88, 0x55, 0xAA, 0xFF};
    cout << "Running " << name() << endl;
    roundTrip<dupTestSt>("dupTestSt", patterns);
}
} // namespace mixed_mixedNestedInclude_test_ns

// GENERATED_CODE_END
