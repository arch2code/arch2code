
// GENERATED_CODE_PARAM --project=hierVlDemo --context=../../yaml/hierVlDemo_tb.yaml --mode=module
// 

// GENERATED_CODE_BEGIN --template=moduleScaffold --section=moduleHeader
module;
#include "systemc.h"
#include "logging.h"
#include <algorithm>
#include "bitTwiddling.h"
#include "q_assert.h"

export module hierVlDemo_tb;
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=headers
import hierVlDemo_hierVlSharedTypes;
using namespace hierVlDemo_hierVlSharedTypes_ns;

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=constants
export namespace hierVlDemo_tb_ns {
//constants
inline constexpr uint32_t AXIS_T1_FRAME_BEATS = 1024;  // Beats in one axi4str_t1 frame, sent as one burst
inline constexpr uint32_t AXIS_T2_FRAME_BEATS = 4096;  // Beats in one axi4str_t2 frame: each 256-bit t1 beat splits into four 64-bit t2 beats

} // namespace hierVlDemo_tb_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=types
export namespace hierVlDemo_tb_ns {
// types
typedef uint8_t bv4_t; // [4] Bit Vector 4 bits
typedef uint8_t bv8_t; // [8] Bit Vector 8 bits
typedef uint16_t bv16_t; // [16] Bit Vector 16 bits
typedef uint64_t bv64_t; // [64] Bit Vector 64 bits
struct bv256_t { uint64_t word[ 4 ]; }; // [256] Bit Vector 256 bits

} // namespace hierVlDemo_tb_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=enums
export namespace hierVlDemo_tb_ns {
// enums

} // namespace hierVlDemo_tb_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures
export namespace hierVlDemo_tb_ns {
// structures
struct data_t1_t {
    bv256_t data; //

    data_t1_t() = default;

    static constexpr uint16_t _bitWidth = 256;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt[4];
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const data_t1_t & rhs) const {
        bool ret = true;
        ret = ret && (data.word[ 0 ] == rhs.data.word[ 0 ]);
        ret = ret && (data.word[ 1 ] == rhs.data.word[ 1 ]);
        ret = ret && (data.word[ 2 ] == rhs.data.word[ 2 ]);
        ret = ret && (data.word[ 3 ] == rhs.data.word[ 3 ]);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const data_t1_t & v, const std::string & NAME ) {
        sc_trace(tf,v.data.word[ 0 ], NAME + ".data.word[ 0 ]");
        sc_trace(tf,v.data.word[ 1 ], NAME + ".data.word[ 1 ]");
        sc_trace(tf,v.data.word[ 2 ], NAME + ".data.word[ 2 ]");
        sc_trace(tf,v.data.word[ 3 ], NAME + ".data.word[ 3 ]");
    }
    inline friend ostream& operator << ( ostream& os,  data_t1_t const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("data:0x{:016x}{:016x}{:016x}{:016x}",
           data.word[3],
           data.word[2],
           data.word[1],
           data.word[0]
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        pack_bits((uint64_t *)&_ret, 0, (uint64_t *)&data, 256);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        data.word[0] = ((_src[ _pos >> 6 ] >> (_pos & 63)));
        _pos += 64;
        data.word[1] = ((_src[ _pos >> 6 ] >> (_pos & 63)));
        _pos += 64;
        data.word[2] = ((_src[ _pos >> 6 ] >> (_pos & 63)));
        _pos += 64;
        data.word[3] = ((_src[ _pos >> 6 ] >> (_pos & 63)));
    }
    inline sc_bv<data_t1_t::_bitWidth> sc_pack(void) const
    {
        sc_bv<data_t1_t::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)(_packed[i >> 1] >> ((i & 1) * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "data_t1_t", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<data_t1_t::_bitWidth> &packed_data)
    {
        _packedSt _words{};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _words[i >> 1] |= (uint64_t)packed_data.get_word(i) << ((i & 1) * 32);
        }
        unpack(_words);
    }
    explicit data_t1_t(const sc_bv<data_t1_t::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit data_t1_t(
        bv256_t data_) :
        data(data_)
    {}
    explicit data_t1_t(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(data, _s.data, 256);
    }

};
struct tid_t1_t {
    bv4_t tid; //

    tid_t1_t() = default;

    static constexpr uint16_t _bitWidth = 4;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const tid_t1_t & rhs) const {
        bool ret = true;
        ret = ret && (tid == rhs.tid);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const tid_t1_t & v, const std::string & NAME ) {
        sc_trace(tf,v.tid, NAME + ".tid");
    }
    inline friend ostream& operator << ( ostream& os,  tid_t1_t const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("tid:0x{:01x}",
           (uint64_t) tid
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = tid;
    }
    inline void unpack(const _packedSt &_src)
    {
        tid = (bv4_t)((_src) & ((1ULL << 4) - 1));
    }
    inline sc_bv<tid_t1_t::_bitWidth> sc_pack(void) const
    {
        sc_bv<tid_t1_t::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "tid_t1_t", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<tid_t1_t::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit tid_t1_t(const sc_bv<tid_t1_t::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit tid_t1_t(
        bv4_t tid_) :
        tid(tid_)
    {}
    explicit tid_t1_t(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(tid, _s.tid, 4);
    }

};
struct tdest_t1_t {
    bv4_t tid; //

    tdest_t1_t() = default;

    static constexpr uint16_t _bitWidth = 4;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const tdest_t1_t & rhs) const {
        bool ret = true;
        ret = ret && (tid == rhs.tid);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const tdest_t1_t & v, const std::string & NAME ) {
        sc_trace(tf,v.tid, NAME + ".tid");
    }
    inline friend ostream& operator << ( ostream& os,  tdest_t1_t const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("tid:0x{:01x}",
           (uint64_t) tid
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = tid;
    }
    inline void unpack(const _packedSt &_src)
    {
        tid = (bv4_t)((_src) & ((1ULL << 4) - 1));
    }
    inline sc_bv<tdest_t1_t::_bitWidth> sc_pack(void) const
    {
        sc_bv<tdest_t1_t::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "tdest_t1_t", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<tdest_t1_t::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit tdest_t1_t(const sc_bv<tdest_t1_t::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit tdest_t1_t(
        bv4_t tid_) :
        tid(tid_)
    {}
    explicit tdest_t1_t(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(tid, _s.tid, 4);
    }

};
struct tuser_t1_t {
    bv16_t parity; //

    tuser_t1_t() = default;

    static constexpr uint16_t _bitWidth = 16;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint16_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const tuser_t1_t & rhs) const {
        bool ret = true;
        ret = ret && (parity == rhs.parity);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const tuser_t1_t & v, const std::string & NAME ) {
        sc_trace(tf,v.parity, NAME + ".parity");
    }
    inline friend ostream& operator << ( ostream& os,  tuser_t1_t const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("parity:0x{:04x}",
           (uint64_t) parity
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = parity;
    }
    inline void unpack(const _packedSt &_src)
    {
        parity = (bv16_t)((_src));
    }
    inline sc_bv<tuser_t1_t::_bitWidth> sc_pack(void) const
    {
        sc_bv<tuser_t1_t::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "tuser_t1_t", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<tuser_t1_t::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit tuser_t1_t(const sc_bv<tuser_t1_t::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit tuser_t1_t(
        bv16_t parity_) :
        parity(parity_)
    {}
    explicit tuser_t1_t(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(parity, _s.parity, 16);
    }

};
struct data_t2_t {
    bv64_t data; //

    data_t2_t() = default;

    static constexpr uint16_t _bitWidth = 64;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const data_t2_t & rhs) const {
        bool ret = true;
        ret = ret && (data == rhs.data);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const data_t2_t & v, const std::string & NAME ) {
        sc_trace(tf,v.data, NAME + ".data");
    }
    inline friend ostream& operator << ( ostream& os,  data_t2_t const & v ) {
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
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = data;
    }
    inline void unpack(const _packedSt &_src)
    {
        data = (bv64_t)((_src));
    }
    inline sc_bv<data_t2_t::_bitWidth> sc_pack(void) const
    {
        sc_bv<data_t2_t::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "data_t2_t", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<data_t2_t::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit data_t2_t(const sc_bv<data_t2_t::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit data_t2_t(
        bv64_t data_) :
        data(data_)
    {}
    explicit data_t2_t(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(data, _s.data, 64);
    }

};
struct tid_t2_t {
    bv4_t tid; //

    tid_t2_t() = default;

    static constexpr uint16_t _bitWidth = 4;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const tid_t2_t & rhs) const {
        bool ret = true;
        ret = ret && (tid == rhs.tid);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const tid_t2_t & v, const std::string & NAME ) {
        sc_trace(tf,v.tid, NAME + ".tid");
    }
    inline friend ostream& operator << ( ostream& os,  tid_t2_t const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("tid:0x{:01x}",
           (uint64_t) tid
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = tid;
    }
    inline void unpack(const _packedSt &_src)
    {
        tid = (bv4_t)((_src) & ((1ULL << 4) - 1));
    }
    inline sc_bv<tid_t2_t::_bitWidth> sc_pack(void) const
    {
        sc_bv<tid_t2_t::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "tid_t2_t", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<tid_t2_t::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit tid_t2_t(const sc_bv<tid_t2_t::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit tid_t2_t(
        bv4_t tid_) :
        tid(tid_)
    {}
    explicit tid_t2_t(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(tid, _s.tid, 4);
    }

};
struct tdest_t2_t {
    bv4_t tid; //

    tdest_t2_t() = default;

    static constexpr uint16_t _bitWidth = 4;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const tdest_t2_t & rhs) const {
        bool ret = true;
        ret = ret && (tid == rhs.tid);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const tdest_t2_t & v, const std::string & NAME ) {
        sc_trace(tf,v.tid, NAME + ".tid");
    }
    inline friend ostream& operator << ( ostream& os,  tdest_t2_t const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("tid:0x{:01x}",
           (uint64_t) tid
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = tid;
    }
    inline void unpack(const _packedSt &_src)
    {
        tid = (bv4_t)((_src) & ((1ULL << 4) - 1));
    }
    inline sc_bv<tdest_t2_t::_bitWidth> sc_pack(void) const
    {
        sc_bv<tdest_t2_t::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "tdest_t2_t", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<tdest_t2_t::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit tdest_t2_t(const sc_bv<tdest_t2_t::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit tdest_t2_t(
        bv4_t tid_) :
        tid(tid_)
    {}
    explicit tdest_t2_t(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(tid, _s.tid, 4);
    }

};
struct tuser_t2_t {
    bv4_t parity; //

    tuser_t2_t() = default;

    static constexpr uint16_t _bitWidth = 4;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const tuser_t2_t & rhs) const {
        bool ret = true;
        ret = ret && (parity == rhs.parity);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const tuser_t2_t & v, const std::string & NAME ) {
        sc_trace(tf,v.parity, NAME + ".parity");
    }
    inline friend ostream& operator << ( ostream& os,  tuser_t2_t const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("parity:0x{:01x}",
           (uint64_t) parity
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = parity;
    }
    inline void unpack(const _packedSt &_src)
    {
        parity = (bv4_t)((_src) & ((1ULL << 4) - 1));
    }
    inline sc_bv<tuser_t2_t::_bitWidth> sc_pack(void) const
    {
        sc_bv<tuser_t2_t::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "tuser_t2_t", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<tuser_t2_t::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit tuser_t2_t(const sc_bv<tuser_t2_t::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit tuser_t2_t(
        bv4_t parity_) :
        parity(parity_)
    {}
    explicit tuser_t2_t(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(parity, _s.parity, 4);
    }

};
} // namespace hierVlDemo_tb_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsHeader
export namespace hierVlDemo_tb_ns {
inline sc_bv<data_t1_t::_bitWidth> testRefPack(const data_t1_t &x);
inline void testRefUnpack(data_t1_t &x, const sc_bv<data_t1_t::_bitWidth> &packed_data);
inline sc_bv<tid_t1_t::_bitWidth> testRefPack(const tid_t1_t &x);
inline void testRefUnpack(tid_t1_t &x, const sc_bv<tid_t1_t::_bitWidth> &packed_data);
inline sc_bv<tdest_t1_t::_bitWidth> testRefPack(const tdest_t1_t &x);
inline void testRefUnpack(tdest_t1_t &x, const sc_bv<tdest_t1_t::_bitWidth> &packed_data);
inline sc_bv<tuser_t1_t::_bitWidth> testRefPack(const tuser_t1_t &x);
inline void testRefUnpack(tuser_t1_t &x, const sc_bv<tuser_t1_t::_bitWidth> &packed_data);
inline sc_bv<data_t2_t::_bitWidth> testRefPack(const data_t2_t &x);
inline void testRefUnpack(data_t2_t &x, const sc_bv<data_t2_t::_bitWidth> &packed_data);
inline sc_bv<tid_t2_t::_bitWidth> testRefPack(const tid_t2_t &x);
inline void testRefUnpack(tid_t2_t &x, const sc_bv<tid_t2_t::_bitWidth> &packed_data);
inline sc_bv<tdest_t2_t::_bitWidth> testRefPack(const tdest_t2_t &x);
inline void testRefUnpack(tdest_t2_t &x, const sc_bv<tdest_t2_t::_bitWidth> &packed_data);
inline sc_bv<tuser_t2_t::_bitWidth> testRefPack(const tuser_t2_t &x);
inline void testRefUnpack(tuser_t2_t &x, const sc_bv<tuser_t2_t::_bitWidth> &packed_data);
inline sc_bv<data_t1_t::_bitWidth> testRefPack(const data_t1_t &x)
{
    sc_bv<data_t1_t::_bitWidth> packed_data;
    packed_data.range(0+63, 0+0) = x.data.word[0];
    packed_data.range(0+127, 0+64) = x.data.word[1];
    packed_data.range(0+191, 0+128) = x.data.word[2];
    packed_data.range(0+255, 0+192) = x.data.word[3];
    return packed_data;
}
inline void testRefUnpack(data_t1_t &x, const sc_bv<data_t1_t::_bitWidth> &packed_data)
{
    x.data.word[0] = (uint64_t) packed_data.range(0+63, 0+0).to_uint64();
    x.data.word[1] = (uint64_t) packed_data.range(0+127, 0+64).to_uint64();
    x.data.word[2] = (uint64_t) packed_data.range(0+191, 0+128).to_uint64();
    x.data.word[3] = (uint64_t) packed_data.range(0+255, 0+192).to_uint64();
}
inline sc_bv<tid_t1_t::_bitWidth> testRefPack(const tid_t1_t &x)
{
    sc_bv<tid_t1_t::_bitWidth> packed_data;
    packed_data.range(0+4-1, 0) = x.tid;
    return packed_data;
}
inline void testRefUnpack(tid_t1_t &x, const sc_bv<tid_t1_t::_bitWidth> &packed_data)
{
    x.tid = (bv4_t) packed_data.range(0+4-1, 0).to_uint64();
}
inline sc_bv<tdest_t1_t::_bitWidth> testRefPack(const tdest_t1_t &x)
{
    sc_bv<tdest_t1_t::_bitWidth> packed_data;
    packed_data.range(0+4-1, 0) = x.tid;
    return packed_data;
}
inline void testRefUnpack(tdest_t1_t &x, const sc_bv<tdest_t1_t::_bitWidth> &packed_data)
{
    x.tid = (bv4_t) packed_data.range(0+4-1, 0).to_uint64();
}
inline sc_bv<tuser_t1_t::_bitWidth> testRefPack(const tuser_t1_t &x)
{
    sc_bv<tuser_t1_t::_bitWidth> packed_data;
    packed_data.range(0+16-1, 0) = x.parity;
    return packed_data;
}
inline void testRefUnpack(tuser_t1_t &x, const sc_bv<tuser_t1_t::_bitWidth> &packed_data)
{
    x.parity = (bv16_t) packed_data.range(0+16-1, 0).to_uint64();
}
inline sc_bv<data_t2_t::_bitWidth> testRefPack(const data_t2_t &x)
{
    sc_bv<data_t2_t::_bitWidth> packed_data;
    packed_data.range(0+64-1, 0) = x.data;
    return packed_data;
}
inline void testRefUnpack(data_t2_t &x, const sc_bv<data_t2_t::_bitWidth> &packed_data)
{
    x.data = (bv64_t) packed_data.range(0+64-1, 0).to_uint64();
}
inline sc_bv<tid_t2_t::_bitWidth> testRefPack(const tid_t2_t &x)
{
    sc_bv<tid_t2_t::_bitWidth> packed_data;
    packed_data.range(0+4-1, 0) = x.tid;
    return packed_data;
}
inline void testRefUnpack(tid_t2_t &x, const sc_bv<tid_t2_t::_bitWidth> &packed_data)
{
    x.tid = (bv4_t) packed_data.range(0+4-1, 0).to_uint64();
}
inline sc_bv<tdest_t2_t::_bitWidth> testRefPack(const tdest_t2_t &x)
{
    sc_bv<tdest_t2_t::_bitWidth> packed_data;
    packed_data.range(0+4-1, 0) = x.tid;
    return packed_data;
}
inline void testRefUnpack(tdest_t2_t &x, const sc_bv<tdest_t2_t::_bitWidth> &packed_data)
{
    x.tid = (bv4_t) packed_data.range(0+4-1, 0).to_uint64();
}
inline sc_bv<tuser_t2_t::_bitWidth> testRefPack(const tuser_t2_t &x)
{
    sc_bv<tuser_t2_t::_bitWidth> packed_data;
    packed_data.range(0+4-1, 0) = x.parity;
    return packed_data;
}
inline void testRefUnpack(tuser_t2_t &x, const sc_bv<tuser_t2_t::_bitWidth> &packed_data)
{
    x.parity = (bv4_t) packed_data.range(0+4-1, 0).to_uint64();
}
} // namespace hierVlDemo_tb_ns
export namespace hierVlDemo_tb_test_ns {
class test_hierVlDemo_tb_structs {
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
} // namespace hierVlDemo_tb_test_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsCPP
export namespace hierVlDemo_tb_test_ns {
using namespace hierVlDemo_tb_ns;
std::string test_hierVlDemo_tb_structs::name(void) { return "test_hierVlDemo_tb_structs"; }
void test_hierVlDemo_tb_structs::test(void) {
    std::vector<uint8_t> patterns{0x6a, 0xa6};
    std::vector<uint8_t> signedPatterns{0x00, 0x6a, 0xa6, 0x77, 0x88, 0x55, 0xAA, 0xFF};
    cout << "Running " << name() << endl;
    roundTrip<data_t1_t>("data_t1_t", patterns);
    roundTrip<tid_t1_t>("tid_t1_t", patterns);
    roundTrip<tdest_t1_t>("tdest_t1_t", patterns);
    roundTrip<tuser_t1_t>("tuser_t1_t", patterns);
    roundTrip<data_t2_t>("data_t2_t", patterns);
    roundTrip<tid_t2_t>("tid_t2_t", patterns);
    roundTrip<tdest_t2_t>("tdest_t2_t", patterns);
    roundTrip<tuser_t2_t>("tuser_t2_t", patterns);
}
} // namespace hierVlDemo_tb_test_ns

// GENERATED_CODE_END
