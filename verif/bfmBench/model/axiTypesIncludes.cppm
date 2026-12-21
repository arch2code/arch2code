
// GENERATED_CODE_PARAM --project=bfmBench --context=../yaml/axiTypes.yaml --mode=module
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_BEGIN --template=moduleScaffold --section=moduleHeader
module;
#include "systemc.h"
#include "logging.h"
#include <algorithm>
#include "bitTwiddling.h"
#include "q_assert.h"

export module bfmBench_axiTypes;
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=headers
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=constants
export namespace bfmBench_axiTypes_ns {
//constants
inline constexpr uint32_t AX_LANE_A = 0;  // Lane A, 32-bit address and data; ID and USER unbound
inline constexpr uint32_t AX_LANE_B = 1;  // Lane B, 40-bit address and 128-bit data, 2-bit ID and USER bound; carries the oracle and misuse faults
inline constexpr uint32_t AX_LANES = 2;  // Lanes in each AXI chain

} // namespace bfmBench_axiTypes_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=types
export namespace bfmBench_axiTypes_ns {
// types
typedef uint32_t axiAddr32T; // [32] Lane A byte address
typedef uint64_t axiAddr40T; // [40] Lane B byte address
typedef uint32_t axiWord32T; // [32] Lane A data
typedef uint8_t axiStrb4T; // [4] Lane A write strobes
typedef uint16_t axiStrb16T; // [16] Lane B write strobes
typedef uint8_t axiIdB2T; // [2] Lane B transaction ID
typedef uint8_t axiUser3T; // [3] A 3-bit USER sideband
typedef uint8_t axiUser5T; // [5] A 5-bit USER sideband

} // namespace bfmBench_axiTypes_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=enums
export namespace bfmBench_axiTypes_ns {
// enums

} // namespace bfmBench_axiTypes_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures
export namespace bfmBench_axiTypes_ns {
// structures
struct axiAddrASt {
    axiAddr32T addr; //Byte address

    axiAddrASt() = default;

    static constexpr uint16_t _bitWidth = 32;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const axiAddrASt & rhs) const {
        bool ret = true;
        ret = ret && (addr == rhs.addr);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const axiAddrASt & v, const std::string & NAME ) {
        sc_trace(tf,v.addr, NAME + ".addr");
    }
    inline friend ostream& operator << ( ostream& os,  axiAddrASt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("addr:0x{:08x}",
           (uint64_t) addr
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = addr;
    }
    inline void unpack(const _packedSt &_src)
    {
        addr = (axiAddr32T)((_src));
    }
    inline sc_bv<axiAddrASt::_bitWidth> sc_pack(void) const
    {
        sc_bv<axiAddrASt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "axiAddrASt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<axiAddrASt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit axiAddrASt(const sc_bv<axiAddrASt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit axiAddrASt(
        axiAddr32T addr_) :
        addr(addr_)
    {}
    explicit axiAddrASt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(addr, _s.addr, 32);
    }

};
struct axiAddrBSt {
    axiAddr40T addr; //Byte address

    axiAddrBSt() = default;

    static constexpr uint16_t _bitWidth = 40;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const axiAddrBSt & rhs) const {
        bool ret = true;
        ret = ret && (addr == rhs.addr);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const axiAddrBSt & v, const std::string & NAME ) {
        sc_trace(tf,v.addr, NAME + ".addr");
    }
    inline friend ostream& operator << ( ostream& os,  axiAddrBSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("addr:0x{:010x}",
           (uint64_t) addr
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = addr;
    }
    inline void unpack(const _packedSt &_src)
    {
        addr = (axiAddr40T)((_src) & ((1ULL << 40) - 1));
    }
    inline sc_bv<axiAddrBSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<axiAddrBSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "axiAddrBSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<axiAddrBSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit axiAddrBSt(const sc_bv<axiAddrBSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit axiAddrBSt(
        axiAddr40T addr_) :
        addr(addr_)
    {}
    explicit axiAddrBSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(addr, _s.addr, 40);
    }

};
struct axiDataASt {
    axiWord32T d; //Data

    axiDataASt() = default;

    static constexpr uint16_t _bitWidth = 32;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const axiDataASt & rhs) const {
        bool ret = true;
        ret = ret && (d == rhs.d);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const axiDataASt & v, const std::string & NAME ) {
        sc_trace(tf,v.d, NAME + ".d");
    }
    inline friend ostream& operator << ( ostream& os,  axiDataASt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("d:0x{:08x}",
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
        d = (axiWord32T)((_src));
    }
    inline sc_bv<axiDataASt::_bitWidth> sc_pack(void) const
    {
        sc_bv<axiDataASt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "axiDataASt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<axiDataASt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit axiDataASt(const sc_bv<axiDataASt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit axiDataASt(
        axiWord32T d_) :
        d(d_)
    {}
    explicit axiDataASt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(d, _s.d, 32);
    }

};
struct axiDataBSt {
    benchBit64T lo; //Bits 63:0
    benchBit64T hi; //Bits 127:64

    axiDataBSt() = default;

    static constexpr uint16_t _bitWidth = 64 + 64;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt[2];
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const axiDataBSt & rhs) const {
        bool ret = true;
        ret = ret && (hi == rhs.hi);
        ret = ret && (lo == rhs.lo);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const axiDataBSt & v, const std::string & NAME ) {
        sc_trace(tf,v.hi, NAME + ".hi");
        sc_trace(tf,v.lo, NAME + ".lo");
    }
    inline friend ostream& operator << ( ostream& os,  axiDataBSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("hi:0x{:016x} lo:0x{:016x}",
           (uint64_t) hi,
           (uint64_t) lo
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret[ 0 ] = lo;
        pack_bits((uint64_t *)&_ret, 64, hi, 64);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        lo = (benchBit64T)((_src[ _pos >> 6 ] >> (_pos & 63)));
        _pos += 64;
        hi = (benchBit64T)((_src[ _pos >> 6 ] >> (_pos & 63)));
    }
    inline sc_bv<axiDataBSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<axiDataBSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)(_packed[i >> 1] >> ((i & 1) * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "axiDataBSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<axiDataBSt::_bitWidth> &packed_data)
    {
        _packedSt _words{};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _words[i >> 1] |= (uint64_t)packed_data.get_word(i) << ((i & 1) * 32);
        }
        unpack(_words);
    }
    explicit axiDataBSt(const sc_bv<axiDataBSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit axiDataBSt(
        benchBit64T lo_,
        benchBit64T hi_) :
        lo(lo_),
        hi(hi_)
    {}
    explicit axiDataBSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(hi, _s.hi, 64);
        assign_field_bits(lo, _s.lo, 64);
    }

};
struct axiStrbASt {
    axiStrb4T s; //Strobes

    axiStrbASt() = default;

    static constexpr uint16_t _bitWidth = 4;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const axiStrbASt & rhs) const {
        bool ret = true;
        ret = ret && (s == rhs.s);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const axiStrbASt & v, const std::string & NAME ) {
        sc_trace(tf,v.s, NAME + ".s");
    }
    inline friend ostream& operator << ( ostream& os,  axiStrbASt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("s:0x{:01x}",
           (uint64_t) s
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = s;
    }
    inline void unpack(const _packedSt &_src)
    {
        s = (axiStrb4T)((_src) & ((1ULL << 4) - 1));
    }
    inline sc_bv<axiStrbASt::_bitWidth> sc_pack(void) const
    {
        sc_bv<axiStrbASt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "axiStrbASt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<axiStrbASt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit axiStrbASt(const sc_bv<axiStrbASt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit axiStrbASt(
        axiStrb4T s_) :
        s(s_)
    {}
    explicit axiStrbASt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(s, _s.s, 4);
    }

};
struct axiStrbBSt {
    axiStrb16T s; //Strobes

    axiStrbBSt() = default;

    static constexpr uint16_t _bitWidth = 16;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint16_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const axiStrbBSt & rhs) const {
        bool ret = true;
        ret = ret && (s == rhs.s);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const axiStrbBSt & v, const std::string & NAME ) {
        sc_trace(tf,v.s, NAME + ".s");
    }
    inline friend ostream& operator << ( ostream& os,  axiStrbBSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("s:0x{:04x}",
           (uint64_t) s
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = s;
    }
    inline void unpack(const _packedSt &_src)
    {
        s = (axiStrb16T)((_src));
    }
    inline sc_bv<axiStrbBSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<axiStrbBSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "axiStrbBSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<axiStrbBSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit axiStrbBSt(const sc_bv<axiStrbBSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit axiStrbBSt(
        axiStrb16T s_) :
        s(s_)
    {}
    explicit axiStrbBSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(s, _s.s, 16);
    }

};
struct axiUser3St {
    axiUser3T u; //USER

    axiUser3St() = default;

    static constexpr uint16_t _bitWidth = 3;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const axiUser3St & rhs) const {
        bool ret = true;
        ret = ret && (u == rhs.u);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const axiUser3St & v, const std::string & NAME ) {
        sc_trace(tf,v.u, NAME + ".u");
    }
    inline friend ostream& operator << ( ostream& os,  axiUser3St const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("u:0x{:01x}",
           (uint64_t) u
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = u;
    }
    inline void unpack(const _packedSt &_src)
    {
        u = (axiUser3T)((_src) & ((1ULL << 3) - 1));
    }
    inline sc_bv<axiUser3St::_bitWidth> sc_pack(void) const
    {
        sc_bv<axiUser3St::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "axiUser3St", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<axiUser3St::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit axiUser3St(const sc_bv<axiUser3St::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit axiUser3St(
        axiUser3T u_) :
        u(u_)
    {}
    explicit axiUser3St(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(u, _s.u, 3);
    }

};
struct axiUser5St {
    axiUser5T u; //USER

    axiUser5St() = default;

    static constexpr uint16_t _bitWidth = 5;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const axiUser5St & rhs) const {
        bool ret = true;
        ret = ret && (u == rhs.u);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const axiUser5St & v, const std::string & NAME ) {
        sc_trace(tf,v.u, NAME + ".u");
    }
    inline friend ostream& operator << ( ostream& os,  axiUser5St const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("u:0x{:02x}",
           (uint64_t) u
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = u;
    }
    inline void unpack(const _packedSt &_src)
    {
        u = (axiUser5T)((_src) & ((1ULL << 5) - 1));
    }
    inline sc_bv<axiUser5St::_bitWidth> sc_pack(void) const
    {
        sc_bv<axiUser5St::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "axiUser5St", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<axiUser5St::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit axiUser5St(const sc_bv<axiUser5St::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit axiUser5St(
        axiUser5T u_) :
        u(u_)
    {}
    explicit axiUser5St(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(u, _s.u, 5);
    }

};
} // namespace bfmBench_axiTypes_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsHeader
export namespace bfmBench_axiTypes_ns {
inline sc_bv<axiAddrASt::_bitWidth> testRefPack(const axiAddrASt &x);
inline void testRefUnpack(axiAddrASt &x, const sc_bv<axiAddrASt::_bitWidth> &packed_data);
inline sc_bv<axiAddrBSt::_bitWidth> testRefPack(const axiAddrBSt &x);
inline void testRefUnpack(axiAddrBSt &x, const sc_bv<axiAddrBSt::_bitWidth> &packed_data);
inline sc_bv<axiDataASt::_bitWidth> testRefPack(const axiDataASt &x);
inline void testRefUnpack(axiDataASt &x, const sc_bv<axiDataASt::_bitWidth> &packed_data);
inline sc_bv<axiDataBSt::_bitWidth> testRefPack(const axiDataBSt &x);
inline void testRefUnpack(axiDataBSt &x, const sc_bv<axiDataBSt::_bitWidth> &packed_data);
inline sc_bv<axiStrbASt::_bitWidth> testRefPack(const axiStrbASt &x);
inline void testRefUnpack(axiStrbASt &x, const sc_bv<axiStrbASt::_bitWidth> &packed_data);
inline sc_bv<axiStrbBSt::_bitWidth> testRefPack(const axiStrbBSt &x);
inline void testRefUnpack(axiStrbBSt &x, const sc_bv<axiStrbBSt::_bitWidth> &packed_data);
inline sc_bv<axiUser3St::_bitWidth> testRefPack(const axiUser3St &x);
inline void testRefUnpack(axiUser3St &x, const sc_bv<axiUser3St::_bitWidth> &packed_data);
inline sc_bv<axiUser5St::_bitWidth> testRefPack(const axiUser5St &x);
inline void testRefUnpack(axiUser5St &x, const sc_bv<axiUser5St::_bitWidth> &packed_data);
inline sc_bv<axiAddrASt::_bitWidth> testRefPack(const axiAddrASt &x)
{
    sc_bv<axiAddrASt::_bitWidth> packed_data;
    packed_data.range(0+32-1, 0) = x.addr;
    return packed_data;
}
inline void testRefUnpack(axiAddrASt &x, const sc_bv<axiAddrASt::_bitWidth> &packed_data)
{
    x.addr = (axiAddr32T) packed_data.range(0+32-1, 0).to_uint64();
}
inline sc_bv<axiAddrBSt::_bitWidth> testRefPack(const axiAddrBSt &x)
{
    sc_bv<axiAddrBSt::_bitWidth> packed_data;
    packed_data.range(0+40-1, 0) = x.addr;
    return packed_data;
}
inline void testRefUnpack(axiAddrBSt &x, const sc_bv<axiAddrBSt::_bitWidth> &packed_data)
{
    x.addr = (axiAddr40T) packed_data.range(0+40-1, 0).to_uint64();
}
inline sc_bv<axiDataASt::_bitWidth> testRefPack(const axiDataASt &x)
{
    sc_bv<axiDataASt::_bitWidth> packed_data;
    packed_data.range(0+32-1, 0) = x.d;
    return packed_data;
}
inline void testRefUnpack(axiDataASt &x, const sc_bv<axiDataASt::_bitWidth> &packed_data)
{
    x.d = (axiWord32T) packed_data.range(0+32-1, 0).to_uint64();
}
inline sc_bv<axiDataBSt::_bitWidth> testRefPack(const axiDataBSt &x)
{
    sc_bv<axiDataBSt::_bitWidth> packed_data;
    packed_data.range(0+64-1, 0) = x.lo;
    packed_data.range(64+64-1, 64) = x.hi;
    return packed_data;
}
inline void testRefUnpack(axiDataBSt &x, const sc_bv<axiDataBSt::_bitWidth> &packed_data)
{
    x.lo = (benchBit64T) packed_data.range(0+64-1, 0).to_uint64();
    x.hi = (benchBit64T) packed_data.range(64+64-1, 64).to_uint64();
}
inline sc_bv<axiStrbASt::_bitWidth> testRefPack(const axiStrbASt &x)
{
    sc_bv<axiStrbASt::_bitWidth> packed_data;
    packed_data.range(0+4-1, 0) = x.s;
    return packed_data;
}
inline void testRefUnpack(axiStrbASt &x, const sc_bv<axiStrbASt::_bitWidth> &packed_data)
{
    x.s = (axiStrb4T) packed_data.range(0+4-1, 0).to_uint64();
}
inline sc_bv<axiStrbBSt::_bitWidth> testRefPack(const axiStrbBSt &x)
{
    sc_bv<axiStrbBSt::_bitWidth> packed_data;
    packed_data.range(0+16-1, 0) = x.s;
    return packed_data;
}
inline void testRefUnpack(axiStrbBSt &x, const sc_bv<axiStrbBSt::_bitWidth> &packed_data)
{
    x.s = (axiStrb16T) packed_data.range(0+16-1, 0).to_uint64();
}
inline sc_bv<axiUser3St::_bitWidth> testRefPack(const axiUser3St &x)
{
    sc_bv<axiUser3St::_bitWidth> packed_data;
    packed_data.range(0+3-1, 0) = x.u;
    return packed_data;
}
inline void testRefUnpack(axiUser3St &x, const sc_bv<axiUser3St::_bitWidth> &packed_data)
{
    x.u = (axiUser3T) packed_data.range(0+3-1, 0).to_uint64();
}
inline sc_bv<axiUser5St::_bitWidth> testRefPack(const axiUser5St &x)
{
    sc_bv<axiUser5St::_bitWidth> packed_data;
    packed_data.range(0+5-1, 0) = x.u;
    return packed_data;
}
inline void testRefUnpack(axiUser5St &x, const sc_bv<axiUser5St::_bitWidth> &packed_data)
{
    x.u = (axiUser5T) packed_data.range(0+5-1, 0).to_uint64();
}
} // namespace bfmBench_axiTypes_ns
export namespace bfmBench_axiTypes_test_ns {
class test_axiTypes_structs {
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
} // namespace bfmBench_axiTypes_test_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsCPP
export namespace bfmBench_axiTypes_test_ns {
using namespace bfmBench_axiTypes_ns;
std::string test_axiTypes_structs::name(void) { return "test_axiTypes_structs"; }
void test_axiTypes_structs::test(void) {
    std::vector<uint8_t> patterns{0x6a, 0xa6};
    std::vector<uint8_t> signedPatterns{0x00, 0x6a, 0xa6, 0x77, 0x88, 0x55, 0xAA, 0xFF};
    cout << "Running " << name() << endl;
    roundTrip<axiAddrASt>("axiAddrASt", patterns);
    roundTrip<axiAddrBSt>("axiAddrBSt", patterns);
    roundTrip<axiDataASt>("axiDataASt", patterns);
    roundTrip<axiDataBSt>("axiDataBSt", patterns);
    roundTrip<axiStrbASt>("axiStrbASt", patterns);
    roundTrip<axiStrbBSt>("axiStrbBSt", patterns);
    roundTrip<axiUser3St>("axiUser3St", patterns);
    roundTrip<axiUser5St>("axiUser5St", patterns);
}
} // namespace bfmBench_axiTypes_test_ns

// GENERATED_CODE_END
