
// GENERATED_CODE_PARAM --project=bfmBench --context=../yaml/ahb.yaml --mode=module
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_BEGIN --template=moduleScaffold --section=moduleHeader
module;
#include "systemc.h"
#include "logging.h"
#include <algorithm>
#include "bitTwiddling.h"
#include "q_assert.h"

export module bfmBench_ahb;
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=headers
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=constants
export namespace bfmBench_ahb_ns {
//constants
inline constexpr uint32_t AH_LANE_A = 0;  // Lane A, 12-bit address and 32-bit data
inline constexpr uint32_t AH_LANE_B = 1;  // Lane B, 16-bit address and 64-bit data; carries the oracle and misuse faults
inline constexpr uint32_t AH_LANES = 2;  // Lanes in each ahb chain
inline constexpr uint32_t AH_WORDS = 32;  // Words a subordinate lane keeps, addressed by haddr / bytes per word

} // namespace bfmBench_ahb_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=types
export namespace bfmBench_ahb_ns {
// types
typedef uint16_t ahbAddr12T; // [12] Lane A byte address; bit 11 selects the ERROR range
typedef uint16_t ahbAddr16T; // [16] Lane B byte address; bit 15 selects the ERROR range
typedef uint32_t ahbData32T; // [32] Lane A data
typedef uint64_t ahbData64T; // [64] Lane B data

} // namespace bfmBench_ahb_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=enums
export namespace bfmBench_ahb_ns {
// enums

} // namespace bfmBench_ahb_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures
export namespace bfmBench_ahb_ns {
// structures
struct ahbLaneAAddrSt {
    ahbAddr12T address; //

    ahbLaneAAddrSt() = default;

    static constexpr uint16_t _bitWidth = 12;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint16_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const ahbLaneAAddrSt & rhs) const {
        bool ret = true;
        ret = ret && (address == rhs.address);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const ahbLaneAAddrSt & v, const std::string & NAME ) {
        sc_trace(tf,v.address, NAME + ".address");
    }
    inline friend ostream& operator << ( ostream& os,  ahbLaneAAddrSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("address:0x{:03x}",
           (uint64_t) address
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline ahbAddr12T _getAddress(void) const { return( address); }
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = address;
    }
    inline void unpack(const _packedSt &_src)
    {
        address = (ahbAddr12T)((_src) & ((1ULL << 12) - 1));
    }
    inline sc_bv<ahbLaneAAddrSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<ahbLaneAAddrSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "ahbLaneAAddrSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<ahbLaneAAddrSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit ahbLaneAAddrSt(const sc_bv<ahbLaneAAddrSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit ahbLaneAAddrSt(
        ahbAddr12T address_) :
        address(address_)
    {}
    explicit ahbLaneAAddrSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(address, _s.address, 12);
    }

};
struct ahbLaneBAddrSt {
    ahbAddr16T address; //

    ahbLaneBAddrSt() = default;

    static constexpr uint16_t _bitWidth = 16;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint16_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const ahbLaneBAddrSt & rhs) const {
        bool ret = true;
        ret = ret && (address == rhs.address);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const ahbLaneBAddrSt & v, const std::string & NAME ) {
        sc_trace(tf,v.address, NAME + ".address");
    }
    inline friend ostream& operator << ( ostream& os,  ahbLaneBAddrSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("address:0x{:04x}",
           (uint64_t) address
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline ahbAddr16T _getAddress(void) const { return( address); }
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = address;
    }
    inline void unpack(const _packedSt &_src)
    {
        address = (ahbAddr16T)((_src));
    }
    inline sc_bv<ahbLaneBAddrSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<ahbLaneBAddrSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "ahbLaneBAddrSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<ahbLaneBAddrSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit ahbLaneBAddrSt(const sc_bv<ahbLaneBAddrSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit ahbLaneBAddrSt(
        ahbAddr16T address_) :
        address(address_)
    {}
    explicit ahbLaneBAddrSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(address, _s.address, 16);
    }

};
struct ahbLaneADataSt {
    ahbData32T data; //

    ahbLaneADataSt() = default;

    static constexpr uint16_t _bitWidth = 32;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const ahbLaneADataSt & rhs) const {
        bool ret = true;
        ret = ret && (data == rhs.data);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const ahbLaneADataSt & v, const std::string & NAME ) {
        sc_trace(tf,v.data, NAME + ".data");
    }
    inline friend ostream& operator << ( ostream& os,  ahbLaneADataSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("data:0x{:08x}",
           (uint64_t) data
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline ahbData32T _getData(void) { return( data); }
    inline void _setData(ahbData32T value) { data = value; }
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = data;
    }
    inline void unpack(const _packedSt &_src)
    {
        data = (ahbData32T)((_src));
    }
    inline sc_bv<ahbLaneADataSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<ahbLaneADataSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "ahbLaneADataSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<ahbLaneADataSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit ahbLaneADataSt(const sc_bv<ahbLaneADataSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit ahbLaneADataSt(
        ahbData32T data_) :
        data(data_)
    {}
    explicit ahbLaneADataSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(data, _s.data, 32);
    }

};
struct ahbLaneBDataSt {
    ahbData64T data; //

    ahbLaneBDataSt() = default;

    static constexpr uint16_t _bitWidth = 64;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const ahbLaneBDataSt & rhs) const {
        bool ret = true;
        ret = ret && (data == rhs.data);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const ahbLaneBDataSt & v, const std::string & NAME ) {
        sc_trace(tf,v.data, NAME + ".data");
    }
    inline friend ostream& operator << ( ostream& os,  ahbLaneBDataSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("data:0x{:016x}",
           (uint64_t) data
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline ahbData64T _getData(void) { return( data); }
    inline void _setData(ahbData64T value) { data = value; }
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = data;
    }
    inline void unpack(const _packedSt &_src)
    {
        data = (ahbData64T)((_src));
    }
    inline sc_bv<ahbLaneBDataSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<ahbLaneBDataSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "ahbLaneBDataSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<ahbLaneBDataSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit ahbLaneBDataSt(const sc_bv<ahbLaneBDataSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit ahbLaneBDataSt(
        ahbData64T data_) :
        data(data_)
    {}
    explicit ahbLaneBDataSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(data, _s.data, 64);
    }

};
} // namespace bfmBench_ahb_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsHeader
export namespace bfmBench_ahb_ns {
inline sc_bv<ahbLaneAAddrSt::_bitWidth> testRefPack(const ahbLaneAAddrSt &x);
inline void testRefUnpack(ahbLaneAAddrSt &x, const sc_bv<ahbLaneAAddrSt::_bitWidth> &packed_data);
inline sc_bv<ahbLaneBAddrSt::_bitWidth> testRefPack(const ahbLaneBAddrSt &x);
inline void testRefUnpack(ahbLaneBAddrSt &x, const sc_bv<ahbLaneBAddrSt::_bitWidth> &packed_data);
inline sc_bv<ahbLaneADataSt::_bitWidth> testRefPack(const ahbLaneADataSt &x);
inline void testRefUnpack(ahbLaneADataSt &x, const sc_bv<ahbLaneADataSt::_bitWidth> &packed_data);
inline sc_bv<ahbLaneBDataSt::_bitWidth> testRefPack(const ahbLaneBDataSt &x);
inline void testRefUnpack(ahbLaneBDataSt &x, const sc_bv<ahbLaneBDataSt::_bitWidth> &packed_data);
inline sc_bv<ahbLaneAAddrSt::_bitWidth> testRefPack(const ahbLaneAAddrSt &x)
{
    sc_bv<ahbLaneAAddrSt::_bitWidth> packed_data;
    packed_data.range(0+12-1, 0) = x.address;
    return packed_data;
}
inline void testRefUnpack(ahbLaneAAddrSt &x, const sc_bv<ahbLaneAAddrSt::_bitWidth> &packed_data)
{
    x.address = (ahbAddr12T) packed_data.range(0+12-1, 0).to_uint64();
}
inline sc_bv<ahbLaneBAddrSt::_bitWidth> testRefPack(const ahbLaneBAddrSt &x)
{
    sc_bv<ahbLaneBAddrSt::_bitWidth> packed_data;
    packed_data.range(0+16-1, 0) = x.address;
    return packed_data;
}
inline void testRefUnpack(ahbLaneBAddrSt &x, const sc_bv<ahbLaneBAddrSt::_bitWidth> &packed_data)
{
    x.address = (ahbAddr16T) packed_data.range(0+16-1, 0).to_uint64();
}
inline sc_bv<ahbLaneADataSt::_bitWidth> testRefPack(const ahbLaneADataSt &x)
{
    sc_bv<ahbLaneADataSt::_bitWidth> packed_data;
    packed_data.range(0+32-1, 0) = x.data;
    return packed_data;
}
inline void testRefUnpack(ahbLaneADataSt &x, const sc_bv<ahbLaneADataSt::_bitWidth> &packed_data)
{
    x.data = (ahbData32T) packed_data.range(0+32-1, 0).to_uint64();
}
inline sc_bv<ahbLaneBDataSt::_bitWidth> testRefPack(const ahbLaneBDataSt &x)
{
    sc_bv<ahbLaneBDataSt::_bitWidth> packed_data;
    packed_data.range(0+64-1, 0) = x.data;
    return packed_data;
}
inline void testRefUnpack(ahbLaneBDataSt &x, const sc_bv<ahbLaneBDataSt::_bitWidth> &packed_data)
{
    x.data = (ahbData64T) packed_data.range(0+64-1, 0).to_uint64();
}
} // namespace bfmBench_ahb_ns
export namespace bfmBench_ahb_test_ns {
class test_ahb_structs {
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
} // namespace bfmBench_ahb_test_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsCPP
export namespace bfmBench_ahb_test_ns {
using namespace bfmBench_ahb_ns;
std::string test_ahb_structs::name(void) { return "test_ahb_structs"; }
void test_ahb_structs::test(void) {
    std::vector<uint8_t> patterns{0x6a, 0xa6};
    std::vector<uint8_t> signedPatterns{0x00, 0x6a, 0xa6, 0x77, 0x88, 0x55, 0xAA, 0xFF};
    cout << "Running " << name() << endl;
    roundTrip<ahbLaneAAddrSt>("ahbLaneAAddrSt", patterns);
    roundTrip<ahbLaneBAddrSt>("ahbLaneBAddrSt", patterns);
    roundTrip<ahbLaneADataSt>("ahbLaneADataSt", patterns);
    roundTrip<ahbLaneBDataSt>("ahbLaneBDataSt", patterns);
}
} // namespace bfmBench_ahb_test_ns

// GENERATED_CODE_END
