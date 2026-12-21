
// GENERATED_CODE_PARAM --project=bfmBenchCommon --context=../yaml/bfmBenchTypes.yaml --mode=module
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_BEGIN --template=moduleScaffold --section=moduleHeader
module;
#include "systemc.h"
#include "logging.h"
#include <algorithm>
#include "bitTwiddling.h"
#include "q_assert.h"

export module bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=headers

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=constants
export namespace bfmBenchCommon_bfmBenchTypes_ns {
//constants
inline constexpr uint32_t BENCH_N_DEFAULT = 256;  // Transfers per lane when +n= is not given
inline constexpr uint32_t BENCH_FIRST_CLOCK = 1;  // Clock count of the first edge out of reset that can transfer
inline constexpr uint32_t BENCH_LONG_CLOCKS = 16;  // Length of the long gap and the long stall patterns, in clocks
inline constexpr uint32_t BENCH_DRAIN_NS = 500;  // Time the voter waits after the last done report, so a beat past the n-th still reaches its receiver

} // namespace bfmBenchCommon_bfmBenchTypes_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=types
export namespace bfmBenchCommon_bfmBenchTypes_ns {
// types
typedef uint8_t benchBit1T; // [1] 1-bit payload field
typedef uint8_t benchBit2T; // [2] 2-bit payload field
typedef uint64_t benchBit37T; // [37] 37-bit payload field, wider than a 32-bit word
typedef uint64_t benchBit64T; // [64] 64-bit payload field, and the generator seed
typedef uint32_t benchCountT; // [32] Transfer index, clock count or pattern length in the bench RTL

} // namespace bfmBenchCommon_bfmBenchTypes_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=enums
export namespace bfmBenchCommon_bfmBenchTypes_ns {
// enums

} // namespace bfmBenchCommon_bfmBenchTypes_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures
export namespace bfmBenchCommon_bfmBenchTypes_ns {
// structures
struct pay1St {
    benchBit1T d; //1-bit payload

    pay1St() = default;

    static constexpr uint16_t _bitWidth = 1;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const pay1St & rhs) const {
        bool ret = true;
        ret = ret && (d == rhs.d);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const pay1St & v, const std::string & NAME ) {
        sc_trace(tf,v.d, NAME + ".d");
    }
    inline friend ostream& operator << ( ostream& os,  pay1St const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("d:0x{:01x}",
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
        d = (benchBit1T)((_src) & 1);
    }
    inline bool sc_pack(void) const
    {
        bool packed_data;
        packed_data = (bool) d;
        return packed_data;
    }
    inline void sc_unpack(bool packed_data)
    {
        d = (benchBit1T) packed_data;
    }
    inline void sc_unpack(const sc_bv<pay1St::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit pay1St(bool packed_data) { sc_unpack(packed_data); }
    explicit pay1St(
        benchBit1T d_) :
        d(d_)
    {}
    explicit pay1St(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(d, _s.d, 1);
    }

};
struct pay37St {
    benchBit37T d; //37-bit payload

    pay37St() = default;

    static constexpr uint16_t _bitWidth = 37;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const pay37St & rhs) const {
        bool ret = true;
        ret = ret && (d == rhs.d);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const pay37St & v, const std::string & NAME ) {
        sc_trace(tf,v.d, NAME + ".d");
    }
    inline friend ostream& operator << ( ostream& os,  pay37St const & v ) {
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
        d = (benchBit37T)((_src) & ((1ULL << 37) - 1));
    }
    inline sc_bv<pay37St::_bitWidth> sc_pack(void) const
    {
        sc_bv<pay37St::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "pay37St", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<pay37St::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit pay37St(const sc_bv<pay37St::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit pay37St(
        benchBit37T d_) :
        d(d_)
    {}
    explicit pay37St(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(d, _s.d, 37);
    }

};
struct pay64St {
    benchBit64T d; //64-bit payload, one beat of a multicycle burst

    pay64St() = default;

    static constexpr uint16_t _bitWidth = 64;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const pay64St & rhs) const {
        bool ret = true;
        ret = ret && (d == rhs.d);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const pay64St & v, const std::string & NAME ) {
        sc_trace(tf,v.d, NAME + ".d");
    }
    inline friend ostream& operator << ( ostream& os,  pay64St const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("d:0x{:016x}",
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
        d = (benchBit64T)((_src));
    }
    inline sc_bv<pay64St::_bitWidth> sc_pack(void) const
    {
        sc_bv<pay64St::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "pay64St", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<pay64St::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit pay64St(const sc_bv<pay64St::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit pay64St(
        benchBit64T d_) :
        d(d_)
    {}
    explicit pay64St(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(d, _s.d, 64);
    }

};
struct pay130St {
    benchBit64T lo; //Bits 63:0
    benchBit64T mid; //Bits 127:64
    benchBit2T hi; //Bits 129:128

    pay130St() = default;

    static constexpr uint16_t _bitWidth = 64 + 64 + 2;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt[3];
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const pay130St & rhs) const {
        bool ret = true;
        ret = ret && (hi == rhs.hi);
        ret = ret && (mid == rhs.mid);
        ret = ret && (lo == rhs.lo);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const pay130St & v, const std::string & NAME ) {
        sc_trace(tf,v.hi, NAME + ".hi");
        sc_trace(tf,v.mid, NAME + ".mid");
        sc_trace(tf,v.lo, NAME + ".lo");
    }
    inline friend ostream& operator << ( ostream& os,  pay130St const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("hi:0x{:01x} mid:0x{:016x} lo:0x{:016x}",
           (uint64_t) hi,
           (uint64_t) mid,
           (uint64_t) lo
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret[ 0 ] = lo;
        pack_bits((uint64_t *)&_ret, 64, mid, 64);
        pack_bits((uint64_t *)&_ret, 128, hi, 2);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        lo = (benchBit64T)((_src[ _pos >> 6 ] >> (_pos & 63)));
        _pos += 64;
        mid = (benchBit64T)((_src[ _pos >> 6 ] >> (_pos & 63)));
        _pos += 64;
        hi = (benchBit2T)((_src[ _pos >> 6 ] >> (_pos & 63)) & ((1ULL << 2) - 1));
    }
    inline sc_bv<pay130St::_bitWidth> sc_pack(void) const
    {
        sc_bv<pay130St::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)(_packed[i >> 1] >> ((i & 1) * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "pay130St", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<pay130St::_bitWidth> &packed_data)
    {
        _packedSt _words{};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _words[i >> 1] |= (uint64_t)packed_data.get_word(i) << ((i & 1) * 32);
        }
        unpack(_words);
    }
    explicit pay130St(const sc_bv<pay130St::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit pay130St(
        benchBit64T lo_,
        benchBit64T mid_,
        benchBit2T hi_) :
        lo(lo_),
        mid(mid_),
        hi(hi_)
    {}
    explicit pay130St(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(hi, _s.hi, 2);
        assign_field_bits(mid, _s.mid, 64);
        assign_field_bits(lo, _s.lo, 64);
    }

};
struct doneSt {
    benchBit1T ran; //1 when +bench= selected the endpoint's bench; 0 when it reported at once without traffic
    benchBit1T pass; //1 when every check of the endpoint passed

    doneSt() = default;

    static constexpr uint16_t _bitWidth = 1 + 1;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const doneSt & rhs) const {
        bool ret = true;
        ret = ret && (pass == rhs.pass);
        ret = ret && (ran == rhs.ran);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const doneSt & v, const std::string & NAME ) {
        sc_trace(tf,v.pass, NAME + ".pass");
        sc_trace(tf,v.ran, NAME + ".ran");
    }
    inline friend ostream& operator << ( ostream& os,  doneSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("pass:0x{:01x} ran:0x{:01x}",
           (uint64_t) pass,
           (uint64_t) ran
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = ran;
        _ret |= (uint8_t)pass << (1 & 7);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        ran = (benchBit1T)((_src >> (_pos & 7)) & 1);
        _pos += 1;
        pass = (benchBit1T)((_src >> (_pos & 7)) & 1);
    }
    inline sc_bv<doneSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<doneSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "doneSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<doneSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit doneSt(const sc_bv<doneSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit doneSt(
        benchBit1T ran_,
        benchBit1T pass_) :
        ran(ran_),
        pass(pass_)
    {}
    explicit doneSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(pass, _s.pass, 1);
        assign_field_bits(ran, _s.ran, 1);
    }

};
} // namespace bfmBenchCommon_bfmBenchTypes_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsHeader
export namespace bfmBenchCommon_bfmBenchTypes_ns {
inline sc_bv<pay1St::_bitWidth> testRefPack(const pay1St &x);
inline void testRefUnpack(pay1St &x, const sc_bv<pay1St::_bitWidth> &packed_data);
inline sc_bv<pay37St::_bitWidth> testRefPack(const pay37St &x);
inline void testRefUnpack(pay37St &x, const sc_bv<pay37St::_bitWidth> &packed_data);
inline sc_bv<pay64St::_bitWidth> testRefPack(const pay64St &x);
inline void testRefUnpack(pay64St &x, const sc_bv<pay64St::_bitWidth> &packed_data);
inline sc_bv<pay130St::_bitWidth> testRefPack(const pay130St &x);
inline void testRefUnpack(pay130St &x, const sc_bv<pay130St::_bitWidth> &packed_data);
inline sc_bv<doneSt::_bitWidth> testRefPack(const doneSt &x);
inline void testRefUnpack(doneSt &x, const sc_bv<doneSt::_bitWidth> &packed_data);
inline sc_bv<pay1St::_bitWidth> testRefPack(const pay1St &x)
{
    sc_bv<pay1St::_bitWidth> packed_data;
    packed_data.range(0+1-1, 0) = x.d;
    return packed_data;
}
inline void testRefUnpack(pay1St &x, const sc_bv<pay1St::_bitWidth> &packed_data)
{
    x.d = (benchBit1T) packed_data.range(0+1-1, 0).to_uint64();
}
inline sc_bv<pay37St::_bitWidth> testRefPack(const pay37St &x)
{
    sc_bv<pay37St::_bitWidth> packed_data;
    packed_data.range(0+37-1, 0) = x.d;
    return packed_data;
}
inline void testRefUnpack(pay37St &x, const sc_bv<pay37St::_bitWidth> &packed_data)
{
    x.d = (benchBit37T) packed_data.range(0+37-1, 0).to_uint64();
}
inline sc_bv<pay64St::_bitWidth> testRefPack(const pay64St &x)
{
    sc_bv<pay64St::_bitWidth> packed_data;
    packed_data.range(0+64-1, 0) = x.d;
    return packed_data;
}
inline void testRefUnpack(pay64St &x, const sc_bv<pay64St::_bitWidth> &packed_data)
{
    x.d = (benchBit64T) packed_data.range(0+64-1, 0).to_uint64();
}
inline sc_bv<pay130St::_bitWidth> testRefPack(const pay130St &x)
{
    sc_bv<pay130St::_bitWidth> packed_data;
    packed_data.range(0+64-1, 0) = x.lo;
    packed_data.range(64+64-1, 64) = x.mid;
    packed_data.range(128+2-1, 128) = x.hi;
    return packed_data;
}
inline void testRefUnpack(pay130St &x, const sc_bv<pay130St::_bitWidth> &packed_data)
{
    x.lo = (benchBit64T) packed_data.range(0+64-1, 0).to_uint64();
    x.mid = (benchBit64T) packed_data.range(64+64-1, 64).to_uint64();
    x.hi = (benchBit2T) packed_data.range(128+2-1, 128).to_uint64();
}
inline sc_bv<doneSt::_bitWidth> testRefPack(const doneSt &x)
{
    sc_bv<doneSt::_bitWidth> packed_data;
    packed_data.range(0+1-1, 0) = x.ran;
    packed_data.range(1+1-1, 1) = x.pass;
    return packed_data;
}
inline void testRefUnpack(doneSt &x, const sc_bv<doneSt::_bitWidth> &packed_data)
{
    x.ran = (benchBit1T) packed_data.range(0+1-1, 0).to_uint64();
    x.pass = (benchBit1T) packed_data.range(1+1-1, 1).to_uint64();
}
} // namespace bfmBenchCommon_bfmBenchTypes_ns
export namespace bfmBenchCommon_bfmBenchTypes_test_ns {
class test_bfmBenchTypes_structs {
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
} // namespace bfmBenchCommon_bfmBenchTypes_test_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsCPP
export namespace bfmBenchCommon_bfmBenchTypes_test_ns {
using namespace bfmBenchCommon_bfmBenchTypes_ns;
std::string test_bfmBenchTypes_structs::name(void) { return "test_bfmBenchTypes_structs"; }
void test_bfmBenchTypes_structs::test(void) {
    std::vector<uint8_t> patterns{0x6a, 0xa6};
    std::vector<uint8_t> signedPatterns{0x00, 0x6a, 0xa6, 0x77, 0x88, 0x55, 0xAA, 0xFF};
    cout << "Running " << name() << endl;
    roundTrip<pay1St>("pay1St", patterns);
    roundTrip<pay37St>("pay37St", patterns);
    roundTrip<pay64St>("pay64St", patterns);
    roundTrip<pay130St>("pay130St", patterns);
    roundTrip<doneSt>("doneSt", patterns);
}
} // namespace bfmBenchCommon_bfmBenchTypes_test_ns

// GENERATED_CODE_END
