
// GENERATED_CODE_PARAM --project=bfmBench --context=../yaml/apb.yaml --mode=module
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_BEGIN --template=moduleScaffold --section=moduleHeader
module;
#include "systemc.h"
#include "logging.h"
#include <algorithm>
#include "bitTwiddling.h"
#include "q_assert.h"

export module bfmBench_apb;
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=headers
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=constants
export namespace bfmBench_apb_ns {
//constants
inline constexpr uint32_t AP_LANE_A = 0;  // Lane A, 8-bit address and 32-bit data
inline constexpr uint32_t AP_LANE_B = 1;  // Lane B, 12-bit address and 37-bit data; carries the oracle and misuse faults
inline constexpr uint32_t AP_LANES = 2;  // Lanes in each apb chain
inline constexpr uint32_t AP_WORDS = 16;  // Words a completer lane keeps, addressed by paddr[5:2]

} // namespace bfmBench_apb_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=types
export namespace bfmBench_apb_ns {
// types
typedef uint8_t apbAddr8T; // [8] Lane A byte address; bit 7 selects the PSLVERR range
typedef uint16_t apbAddr12T; // [12] Lane B byte address; bit 11 selects the PSLVERR range
typedef uint32_t apbData32T; // [32] Lane A data

} // namespace bfmBench_apb_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=enums
export namespace bfmBench_apb_ns {
// enums

} // namespace bfmBench_apb_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures
export namespace bfmBench_apb_ns {
// structures
struct apbAddr8St {
    apbAddr8T address; //

    apbAddr8St() = default;

    static constexpr uint16_t _bitWidth = 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const apbAddr8St & rhs) const {
        bool ret = true;
        ret = ret && (address == rhs.address);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const apbAddr8St & v, const std::string & NAME ) {
        sc_trace(tf,v.address, NAME + ".address");
    }
    inline friend ostream& operator << ( ostream& os,  apbAddr8St const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("address:0x{:02x}",
           (uint64_t) address
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline apbAddr8T _getAddress(void) const { return( address); }
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = address;
    }
    inline void unpack(const _packedSt &_src)
    {
        address = (apbAddr8T)((_src));
    }
    inline sc_bv<apbAddr8St::_bitWidth> sc_pack(void) const
    {
        sc_bv<apbAddr8St::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "apbAddr8St", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<apbAddr8St::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit apbAddr8St(const sc_bv<apbAddr8St::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit apbAddr8St(
        apbAddr8T address_) :
        address(address_)
    {}
    explicit apbAddr8St(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(address, _s.address, 8);
    }

};
struct apbAddr12St {
    apbAddr12T address; //

    apbAddr12St() = default;

    static constexpr uint16_t _bitWidth = 12;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint16_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const apbAddr12St & rhs) const {
        bool ret = true;
        ret = ret && (address == rhs.address);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const apbAddr12St & v, const std::string & NAME ) {
        sc_trace(tf,v.address, NAME + ".address");
    }
    inline friend ostream& operator << ( ostream& os,  apbAddr12St const & v ) {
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
    inline apbAddr12T _getAddress(void) const { return( address); }
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = address;
    }
    inline void unpack(const _packedSt &_src)
    {
        address = (apbAddr12T)((_src) & ((1ULL << 12) - 1));
    }
    inline sc_bv<apbAddr12St::_bitWidth> sc_pack(void) const
    {
        sc_bv<apbAddr12St::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "apbAddr12St", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<apbAddr12St::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit apbAddr12St(const sc_bv<apbAddr12St::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit apbAddr12St(
        apbAddr12T address_) :
        address(address_)
    {}
    explicit apbAddr12St(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(address, _s.address, 12);
    }

};
struct apbData32St {
    apbData32T data; //

    apbData32St() = default;

    static constexpr uint16_t _bitWidth = 32;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const apbData32St & rhs) const {
        bool ret = true;
        ret = ret && (data == rhs.data);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const apbData32St & v, const std::string & NAME ) {
        sc_trace(tf,v.data, NAME + ".data");
    }
    inline friend ostream& operator << ( ostream& os,  apbData32St const & v ) {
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
    inline apbData32T _getData(void) { return( data); }
    inline void _setData(apbData32T value) { data = value; }
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = data;
    }
    inline void unpack(const _packedSt &_src)
    {
        data = (apbData32T)((_src));
    }
    inline sc_bv<apbData32St::_bitWidth> sc_pack(void) const
    {
        sc_bv<apbData32St::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "apbData32St", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<apbData32St::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit apbData32St(const sc_bv<apbData32St::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit apbData32St(
        apbData32T data_) :
        data(data_)
    {}
    explicit apbData32St(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(data, _s.data, 32);
    }

};
struct apbData37St {
    benchBit37T data; //

    apbData37St() = default;

    static constexpr uint16_t _bitWidth = 37;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const apbData37St & rhs) const {
        bool ret = true;
        ret = ret && (data == rhs.data);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const apbData37St & v, const std::string & NAME ) {
        sc_trace(tf,v.data, NAME + ".data");
    }
    inline friend ostream& operator << ( ostream& os,  apbData37St const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("data:0x{:010x}",
           (uint64_t) data
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline benchBit37T _getData(void) { return( data); }
    inline void _setData(benchBit37T value) { data = value; }
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = data;
    }
    inline void unpack(const _packedSt &_src)
    {
        data = (benchBit37T)((_src) & ((1ULL << 37) - 1));
    }
    inline sc_bv<apbData37St::_bitWidth> sc_pack(void) const
    {
        sc_bv<apbData37St::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "apbData37St", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<apbData37St::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit apbData37St(const sc_bv<apbData37St::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit apbData37St(
        benchBit37T data_) :
        data(data_)
    {}
    explicit apbData37St(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(data, _s.data, 37);
    }

};
} // namespace bfmBench_apb_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsHeader
export namespace bfmBench_apb_ns {
inline sc_bv<apbAddr8St::_bitWidth> testRefPack(const apbAddr8St &x);
inline void testRefUnpack(apbAddr8St &x, const sc_bv<apbAddr8St::_bitWidth> &packed_data);
inline sc_bv<apbAddr12St::_bitWidth> testRefPack(const apbAddr12St &x);
inline void testRefUnpack(apbAddr12St &x, const sc_bv<apbAddr12St::_bitWidth> &packed_data);
inline sc_bv<apbData32St::_bitWidth> testRefPack(const apbData32St &x);
inline void testRefUnpack(apbData32St &x, const sc_bv<apbData32St::_bitWidth> &packed_data);
inline sc_bv<apbData37St::_bitWidth> testRefPack(const apbData37St &x);
inline void testRefUnpack(apbData37St &x, const sc_bv<apbData37St::_bitWidth> &packed_data);
inline sc_bv<apbAddr8St::_bitWidth> testRefPack(const apbAddr8St &x)
{
    sc_bv<apbAddr8St::_bitWidth> packed_data;
    packed_data.range(0+8-1, 0) = x.address;
    return packed_data;
}
inline void testRefUnpack(apbAddr8St &x, const sc_bv<apbAddr8St::_bitWidth> &packed_data)
{
    x.address = (apbAddr8T) packed_data.range(0+8-1, 0).to_uint64();
}
inline sc_bv<apbAddr12St::_bitWidth> testRefPack(const apbAddr12St &x)
{
    sc_bv<apbAddr12St::_bitWidth> packed_data;
    packed_data.range(0+12-1, 0) = x.address;
    return packed_data;
}
inline void testRefUnpack(apbAddr12St &x, const sc_bv<apbAddr12St::_bitWidth> &packed_data)
{
    x.address = (apbAddr12T) packed_data.range(0+12-1, 0).to_uint64();
}
inline sc_bv<apbData32St::_bitWidth> testRefPack(const apbData32St &x)
{
    sc_bv<apbData32St::_bitWidth> packed_data;
    packed_data.range(0+32-1, 0) = x.data;
    return packed_data;
}
inline void testRefUnpack(apbData32St &x, const sc_bv<apbData32St::_bitWidth> &packed_data)
{
    x.data = (apbData32T) packed_data.range(0+32-1, 0).to_uint64();
}
inline sc_bv<apbData37St::_bitWidth> testRefPack(const apbData37St &x)
{
    sc_bv<apbData37St::_bitWidth> packed_data;
    packed_data.range(0+37-1, 0) = x.data;
    return packed_data;
}
inline void testRefUnpack(apbData37St &x, const sc_bv<apbData37St::_bitWidth> &packed_data)
{
    x.data = (benchBit37T) packed_data.range(0+37-1, 0).to_uint64();
}
} // namespace bfmBench_apb_ns
export namespace bfmBench_apb_test_ns {
class test_apb_structs {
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
} // namespace bfmBench_apb_test_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsCPP
export namespace bfmBench_apb_test_ns {
using namespace bfmBench_apb_ns;
std::string test_apb_structs::name(void) { return "test_apb_structs"; }
void test_apb_structs::test(void) {
    std::vector<uint8_t> patterns{0x6a, 0xa6};
    std::vector<uint8_t> signedPatterns{0x00, 0x6a, 0xa6, 0x77, 0x88, 0x55, 0xAA, 0xFF};
    cout << "Running " << name() << endl;
    roundTrip<apbAddr8St>("apbAddr8St", patterns);
    roundTrip<apbAddr12St>("apbAddr12St", patterns);
    roundTrip<apbData32St>("apbData32St", patterns);
    roundTrip<apbData37St>("apbData37St", patterns);
}
} // namespace bfmBench_apb_test_ns

// GENERATED_CODE_END
