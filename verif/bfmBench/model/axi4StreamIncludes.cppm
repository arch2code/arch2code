
// GENERATED_CODE_PARAM --project=bfmBench --context=../yaml/axi4Stream.yaml --mode=module
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_BEGIN --template=moduleScaffold --section=moduleHeader
module;
#include "systemc.h"
#include "logging.h"
#include <algorithm>
#include "bitTwiddling.h"
#include "q_assert.h"

export module bfmBench_axi4Stream;
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=headers
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=constants
export namespace bfmBench_axi4Stream_ns {
//constants
inline constexpr uint32_t AS_LANE_A = 0;  // Lane A, 40-bit TDATA, no TUSER; its TVALID is the far end of the +bad_comb interlock
inline constexpr uint32_t AS_LANE_B = 1;  // Lane B, 64-bit TDATA with TUSER; carries the oracle and misuse faults
inline constexpr uint32_t AS_LANE_N = 2;  // Lane N, 64-bit TDATA, no TUSER, backpressure false
inline constexpr uint32_t AS_LANES = 3;  // Lanes in each axi4_stream chain
inline constexpr uint32_t AS_ID_BITS = 4;  // TID and TDEST width
inline constexpr uint32_t AS_USER_BITS = 8;  // TUSER width on lane B
inline constexpr uint32_t AS_DATA_A_BITS = 40;  // TDATA width on lane A, five bytes

} // namespace bfmBench_axi4Stream_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=types
export namespace bfmBench_axi4Stream_ns {
// types
typedef uint8_t asBit4T; // [4] TID or TDEST field
typedef uint8_t asBit8T; // [8] TUSER field
typedef uint64_t asBit40T; // [40] 40-bit TDATA field, five bytes

} // namespace bfmBench_axi4Stream_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=enums
export namespace bfmBench_axi4Stream_ns {
// enums

} // namespace bfmBench_axi4Stream_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures
export namespace bfmBench_axi4Stream_ns {
// structures
struct asData40St {
    asBit40T d; //40-bit TDATA

    asData40St() = default;

    static constexpr uint16_t _bitWidth = AS_DATA_A_BITS;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const asData40St & rhs) const {
        bool ret = true;
        ret = ret && (d == rhs.d);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const asData40St & v, const std::string & NAME ) {
        sc_trace(tf,v.d, NAME + ".d");
    }
    inline friend ostream& operator << ( ostream& os,  asData40St const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("d:0x{:010x}",
           (uint64_t) d
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = d;
    }
    inline void unpack(const _packedSt &_src)
    {
        d = (asBit40T)((_src) & ((1ULL << 40) - 1));
    }
    inline sc_bv<asData40St::_bitWidth> sc_pack(void) const
    {
        sc_bv<asData40St::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "asData40St", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<asData40St::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit asData40St(const sc_bv<asData40St::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit asData40St(
        asBit40T d_) :
        d(d_)
    {}
    explicit asData40St(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(d, _s.d, AS_DATA_A_BITS);
    }

};
struct asIdSt {
    asBit4T id; //TID

    asIdSt() = default;

    static constexpr uint16_t _bitWidth = AS_ID_BITS;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const asIdSt & rhs) const {
        bool ret = true;
        ret = ret && (id == rhs.id);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const asIdSt & v, const std::string & NAME ) {
        sc_trace(tf,v.id, NAME + ".id");
    }
    inline friend ostream& operator << ( ostream& os,  asIdSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("id:0x{:01x}",
           (uint64_t) id
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = id;
    }
    inline void unpack(const _packedSt &_src)
    {
        id = (asBit4T)((_src) & ((1ULL << 4) - 1));
    }
    inline sc_bv<asIdSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<asIdSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "asIdSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<asIdSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit asIdSt(const sc_bv<asIdSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit asIdSt(
        asBit4T id_) :
        id(id_)
    {}
    explicit asIdSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(id, _s.id, AS_ID_BITS);
    }

};
struct asDestSt {
    asBit4T dest; //TDEST

    asDestSt() = default;

    static constexpr uint16_t _bitWidth = AS_ID_BITS;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const asDestSt & rhs) const {
        bool ret = true;
        ret = ret && (dest == rhs.dest);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const asDestSt & v, const std::string & NAME ) {
        sc_trace(tf,v.dest, NAME + ".dest");
    }
    inline friend ostream& operator << ( ostream& os,  asDestSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("dest:0x{:01x}",
           (uint64_t) dest
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = dest;
    }
    inline void unpack(const _packedSt &_src)
    {
        dest = (asBit4T)((_src) & ((1ULL << 4) - 1));
    }
    inline sc_bv<asDestSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<asDestSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "asDestSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<asDestSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit asDestSt(const sc_bv<asDestSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit asDestSt(
        asBit4T dest_) :
        dest(dest_)
    {}
    explicit asDestSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(dest, _s.dest, AS_ID_BITS);
    }

};
struct asUserSt {
    asBit8T user; //TUSER

    asUserSt() = default;

    static constexpr uint16_t _bitWidth = AS_USER_BITS;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const asUserSt & rhs) const {
        bool ret = true;
        ret = ret && (user == rhs.user);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const asUserSt & v, const std::string & NAME ) {
        sc_trace(tf,v.user, NAME + ".user");
    }
    inline friend ostream& operator << ( ostream& os,  asUserSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("user:0x{:02x}",
           (uint64_t) user
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = user;
    }
    inline void unpack(const _packedSt &_src)
    {
        user = (asBit8T)((_src));
    }
    inline sc_bv<asUserSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<asUserSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "asUserSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<asUserSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit asUserSt(const sc_bv<asUserSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit asUserSt(
        asBit8T user_) :
        user(user_)
    {}
    explicit asUserSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(user, _s.user, AS_USER_BITS);
    }

};
} // namespace bfmBench_axi4Stream_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsHeader
export namespace bfmBench_axi4Stream_ns {
inline sc_bv<asData40St::_bitWidth> testRefPack(const asData40St &x);
inline void testRefUnpack(asData40St &x, const sc_bv<asData40St::_bitWidth> &packed_data);
inline sc_bv<asIdSt::_bitWidth> testRefPack(const asIdSt &x);
inline void testRefUnpack(asIdSt &x, const sc_bv<asIdSt::_bitWidth> &packed_data);
inline sc_bv<asDestSt::_bitWidth> testRefPack(const asDestSt &x);
inline void testRefUnpack(asDestSt &x, const sc_bv<asDestSt::_bitWidth> &packed_data);
inline sc_bv<asUserSt::_bitWidth> testRefPack(const asUserSt &x);
inline void testRefUnpack(asUserSt &x, const sc_bv<asUserSt::_bitWidth> &packed_data);
inline sc_bv<asData40St::_bitWidth> testRefPack(const asData40St &x)
{
    sc_bv<asData40St::_bitWidth> packed_data;
    packed_data.range(0+AS_DATA_A_BITS-1, 0) = x.d;
    return packed_data;
}
inline void testRefUnpack(asData40St &x, const sc_bv<asData40St::_bitWidth> &packed_data)
{
    x.d = (asBit40T) packed_data.range(0+AS_DATA_A_BITS-1, 0).to_uint64();
}
inline sc_bv<asIdSt::_bitWidth> testRefPack(const asIdSt &x)
{
    sc_bv<asIdSt::_bitWidth> packed_data;
    packed_data.range(0+AS_ID_BITS-1, 0) = x.id;
    return packed_data;
}
inline void testRefUnpack(asIdSt &x, const sc_bv<asIdSt::_bitWidth> &packed_data)
{
    x.id = (asBit4T) packed_data.range(0+AS_ID_BITS-1, 0).to_uint64();
}
inline sc_bv<asDestSt::_bitWidth> testRefPack(const asDestSt &x)
{
    sc_bv<asDestSt::_bitWidth> packed_data;
    packed_data.range(0+AS_ID_BITS-1, 0) = x.dest;
    return packed_data;
}
inline void testRefUnpack(asDestSt &x, const sc_bv<asDestSt::_bitWidth> &packed_data)
{
    x.dest = (asBit4T) packed_data.range(0+AS_ID_BITS-1, 0).to_uint64();
}
inline sc_bv<asUserSt::_bitWidth> testRefPack(const asUserSt &x)
{
    sc_bv<asUserSt::_bitWidth> packed_data;
    packed_data.range(0+AS_USER_BITS-1, 0) = x.user;
    return packed_data;
}
inline void testRefUnpack(asUserSt &x, const sc_bv<asUserSt::_bitWidth> &packed_data)
{
    x.user = (asBit8T) packed_data.range(0+AS_USER_BITS-1, 0).to_uint64();
}
} // namespace bfmBench_axi4Stream_ns
export namespace bfmBench_axi4Stream_test_ns {
class test_axi4Stream_structs {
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
} // namespace bfmBench_axi4Stream_test_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsCPP
export namespace bfmBench_axi4Stream_test_ns {
using namespace bfmBench_axi4Stream_ns;
std::string test_axi4Stream_structs::name(void) { return "test_axi4Stream_structs"; }
void test_axi4Stream_structs::test(void) {
    std::vector<uint8_t> patterns{0x6a, 0xa6};
    std::vector<uint8_t> signedPatterns{0x00, 0x6a, 0xa6, 0x77, 0x88, 0x55, 0xAA, 0xFF};
    cout << "Running " << name() << endl;
    roundTrip<asData40St>("asData40St", patterns);
    roundTrip<asIdSt>("asIdSt", patterns);
    roundTrip<asDestSt>("asDestSt", patterns);
    roundTrip<asUserSt>("asUserSt", patterns);
}
} // namespace bfmBench_axi4Stream_test_ns

// GENERATED_CODE_END
