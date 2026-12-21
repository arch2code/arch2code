
// GENERATED_CODE_PARAM --project=ip --context=../../yaml/ip.yaml --mode=module
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_BEGIN --template=moduleScaffold --section=moduleHeader
module;
#include "systemc.h"
#include "logging.h"
#include <algorithm>
#include "bitTwiddling.h"
#include "q_assert.h"

export module ip;
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=headers

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=constants
export namespace ip_ns {
//constants
inline constexpr uint32_t IP_FIXED_NIBBLE_COUNT = 5;  // Fixed array length for non-parameterized type tests
inline constexpr uint32_t IP_FIXED_PAIR_COUNT = 2;  // Fixed nested-structure array length
inline constexpr uint32_t IP_FIXED_WORD_COUNT = 6;  // Derived fixed array length
inline constexpr uint32_t IP_FIXED_DEPTH = 9;  // Fixed depth for widthLog2 and widthLog2minus1 tests
inline constexpr uint32_t IP_REG_ADDR_WIDTH = 32;  // Leaf register-bus address width
inline constexpr uint32_t IP_REG_DATA_WIDTH = 32;  // Leaf register-bus data width

} // namespace ip_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=types
export namespace ip_ns {
// types
template<uint32_t IP_DATA_WIDTH> struct ipDataT_v { uint64_t word[ 2 ]; }; // [max:128] IP data word, parameterizable
template<typename Config> using ipDataT = ipDataT_v<Config::IP_DATA_WIDTH>;
typedef uint8_t enableT; // [1] Single enable bit
template<uint32_t IP_MEM_DEPTH> using ipMemAddrT_v = uint64_t; // [max:5] Index into ipMem (0 .. IP_MEM_DEPTH-1)
template<typename Config> using ipMemAddrT = ipMemAddrT_v<Config::IP_MEM_DEPTH>;
template<uint32_t IP_DATA_WIDTH> struct ipDerivedWidthT_v { uint64_t word[ 8 ]; }; // [max:512] Type sized by a second-level eval-derived localparam
template<typename Config> using ipDerivedWidthT = ipDerivedWidthT_v<Config::IP_DATA_WIDTH>;
template<uint32_t IP_MEM_DEPTH> using ipDerivedMemAddrT_v = uint64_t; // [max:7] Index into second-level derived-depth memory
template<typename Config> using ipDerivedMemAddrT = ipDerivedMemAddrT_v<Config::IP_MEM_DEPTH>;
template<uint32_t IP_MEM_DEPTH> using ipSignedParamT_v = int64_t; // [max:32] Signed parameterizable value, width tracks IP_MEM_DEPTH
template<typename Config> using ipSignedParamT = ipSignedParamT_v<Config::IP_MEM_DEPTH>;
typedef uint8_t ipFixedT; // [8] Fixed 8-bit byte (non-parameterizable)
typedef uint8_t ipFixedAddrT; // [8] Fixed 8-bit address index (non-parameterizable)
typedef uint8_t ipNibbleT; // [4] Fixed unsigned nibble
typedef int8_t ipSignedNibbleT; // [4] Fixed signed nibble
typedef int8_t ipSigned3T; // [3] Fixed signed 3-bit value
typedef uint8_t ipUnsigned5T; // [5] Fixed unsigned 5-bit value
typedef uint16_t ipUnsigned9T; // [9] Fixed unsigned 9-bit value
typedef uint16_t ipWordT; // [16] Fixed 16-bit word
typedef uint64_t ipWide37T; // [37] Fixed 37-bit value crossing a 32-bit boundary
typedef uint8_t ipFixedCountT; // [4] Fixed count field wide enough for 0..IP_FIXED_DEPTH
typedef uint8_t ipFixedIndexT; // [4] Fixed index field wide enough for 0..IP_FIXED_DEPTH-1
typedef uint32_t ipRegAddrT; // [32] ip leaf register-bus address
typedef uint32_t ipRegDataT; // [32] ip leaf register-bus data

} // namespace ip_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=enums
export namespace ip_ns {
// enums
enum  ipModeT {              //IP operating mode
    IP_MODE_OFF=0,           // Off
    IP_MODE_LOW=1,           // Low power
    IP_MODE_HIGH=2 };        // High performance
inline const char* ipModeT_prt( ipModeT val )
{
    switch( val )
    {
        case IP_MODE_OFF: return( "IP_MODE_OFF" );
        case IP_MODE_LOW: return( "IP_MODE_LOW" );
        case IP_MODE_HIGH: return( "IP_MODE_HIGH" );
    }
    return("!!!BADENUM!!!");
}
enum  ipFixedStatusT {       //Fixed status enum
    IP_STATUS_IDLE=0,        // Idle
    IP_STATUS_BUSY=1,        // Busy
    IP_STATUS_DONE=4 };      // Done
inline const char* ipFixedStatusT_prt( ipFixedStatusT val )
{
    switch( val )
    {
        case IP_STATUS_IDLE: return( "IP_STATUS_IDLE" );
        case IP_STATUS_BUSY: return( "IP_STATUS_BUSY" );
        case IP_STATUS_DONE: return( "IP_STATUS_DONE" );
    }
    return("!!!BADENUM!!!");
}
enum  ipFixedOpcodeT {       //Fixed-width opcode enum
    IP_OP_NOP=0,             // No operation
    IP_OP_LOAD=3,            // Load
    IP_OP_STORE=9 };         // Store
inline const char* ipFixedOpcodeT_prt( ipFixedOpcodeT val )
{
    switch( val )
    {
        case IP_OP_NOP: return( "IP_OP_NOP" );
        case IP_OP_LOAD: return( "IP_OP_LOAD" );
        case IP_OP_STORE: return( "IP_OP_STORE" );
    }
    return("!!!BADENUM!!!");
}

} // namespace ip_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures
export namespace ip_ns {
// structures
template<uint32_t IP_DATA_WIDTH>
struct ipDataSt_v {
    ipDataT_v<IP_DATA_WIDTH> data; //Data word
    enableT marker; //Marker bit expected after the data payload

    ipDataSt_v() = default;

    static constexpr uint16_t _bitWidth = IP_DATA_WIDTH + 1;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt[3];
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const ipDataSt_v<IP_DATA_WIDTH> & rhs) const {
        bool ret = true;
        ret = ret && (marker == rhs.marker);
        ret = ret && (data.word[ 0 ] == rhs.data.word[ 0 ]);
        ret = ret && (data.word[ 1 ] == rhs.data.word[ 1 ]);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const ipDataSt_v<IP_DATA_WIDTH> & v, const std::string & NAME ) {
        sc_trace(tf,v.marker, NAME + ".marker");
        sc_trace(tf,v.data.word[ 0 ], NAME + ".data.word[ 0 ]");
        sc_trace(tf,v.data.word[ 1 ], NAME + ".data.word[ 1 ]");
    }
    inline friend ostream& operator << ( ostream& os,  ipDataSt_v const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("marker:0x{:01x} data:0x{:02x}{:016x}",
           (uint64_t) marker,
           data.word[1],
           data.word[0]
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        pack_bits((uint64_t *)&_ret, _pos, (uint64_t *)&data, IP_DATA_WIDTH);
        _pos += IP_DATA_WIDTH;
        pack_bits((uint64_t *)&_ret, _pos, marker, 1);
        _pos += 1;
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        memset((uint64_t *)&data, 0, sizeof(data));
        unpack_bits((uint64_t *)&data, 0, (uint64_t *)&_src, _pos, IP_DATA_WIDTH);
        _pos += IP_DATA_WIDTH;
        marker = (enableT)((_src[ _pos >> 6 ] >> (_pos & 63)) & 1);
    }
    inline sc_bv<ipDataSt_v<IP_DATA_WIDTH>::_bitWidth> sc_pack(void) const
    {
        sc_bv<ipDataSt_v<IP_DATA_WIDTH>::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)(_packed[i >> 1] >> ((i & 1) * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "ipDataSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<ipDataSt_v<IP_DATA_WIDTH>::_bitWidth> &packed_data)
    {
        _packedSt _words{};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _words[i >> 1] |= (uint64_t)packed_data.get_word(i) << ((i & 1) * 32);
        }
        unpack(_words);
    }
    explicit ipDataSt_v(const sc_bv<ipDataSt_v<IP_DATA_WIDTH>::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit ipDataSt_v(
        ipDataT_v<IP_DATA_WIDTH> data_,
        enableT marker_) :
        data(data_),
        marker(marker_)
    {}
    explicit ipDataSt_v(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(marker, _s.marker, 1);
        assign_field_bits(data, _s.data, IP_DATA_WIDTH);
    }

};
template<typename Config> using ipDataSt = ipDataSt_v<Config::IP_DATA_WIDTH>;
template<uint32_t IP_DATA_WIDTH>
struct ipCfgSt_v {
    ipDataT_v<IP_DATA_WIDTH> threshold; //Threshold value
    ipModeT mode; //Operating mode
    enableT enable; //Enable bit

    ipCfgSt_v() = default;

    static constexpr uint16_t _bitWidth = IP_DATA_WIDTH + 2 + 1;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt[3];
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const ipCfgSt_v<IP_DATA_WIDTH> & rhs) const {
        bool ret = true;
        ret = ret && (enable == rhs.enable);
        ret = ret && (mode == rhs.mode);
        ret = ret && (threshold.word[ 0 ] == rhs.threshold.word[ 0 ]);
        ret = ret && (threshold.word[ 1 ] == rhs.threshold.word[ 1 ]);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const ipCfgSt_v<IP_DATA_WIDTH> & v, const std::string & NAME ) {
        sc_trace(tf,v.enable, NAME + ".enable");
        sc_trace(tf,v.mode, NAME + ".mode");
        sc_trace(tf,v.threshold.word[ 0 ], NAME + ".threshold.word[ 0 ]");
        sc_trace(tf,v.threshold.word[ 1 ], NAME + ".threshold.word[ 1 ]");
    }
    inline friend ostream& operator << ( ostream& os,  ipCfgSt_v const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("enable:0x{:01x} mode:{} threshold:0x{:02x}{:016x}",
           (uint64_t) enable,
           ipModeT_prt( mode ),
           threshold.word[1],
           threshold.word[0]
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        pack_bits((uint64_t *)&_ret, _pos, (uint64_t *)&threshold, IP_DATA_WIDTH);
        _pos += IP_DATA_WIDTH;
        pack_bits((uint64_t *)&_ret, _pos, mode, 2);
        _pos += 2;
        pack_bits((uint64_t *)&_ret, _pos, enable, 1);
        _pos += 1;
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        memset((uint64_t *)&threshold, 0, sizeof(threshold));
        unpack_bits((uint64_t *)&threshold, 0, (uint64_t *)&_src, _pos, IP_DATA_WIDTH);
        _pos += IP_DATA_WIDTH;
        mode = (ipModeT)((_src[ _pos >> 6 ] >> (_pos & 63)) & (~0ULL >> (64 - (2))));
        if ((_pos & 63) + 2 > 64) {
            mode = (ipModeT)(mode | ((_src[ (_pos >> 6) + 1 ] << (64 - (_pos & 63))) & (~0ULL >> (64 - (2)))));
        }
        _pos += 2;
        enable = (enableT)((_src[ _pos >> 6 ] >> (_pos & 63)) & 1);
    }
    inline sc_bv<ipCfgSt_v<IP_DATA_WIDTH>::_bitWidth> sc_pack(void) const
    {
        sc_bv<ipCfgSt_v<IP_DATA_WIDTH>::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)(_packed[i >> 1] >> ((i & 1) * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "ipCfgSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<ipCfgSt_v<IP_DATA_WIDTH>::_bitWidth> &packed_data)
    {
        _packedSt _words{};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _words[i >> 1] |= (uint64_t)packed_data.get_word(i) << ((i & 1) * 32);
        }
        unpack(_words);
    }
    explicit ipCfgSt_v(const sc_bv<ipCfgSt_v<IP_DATA_WIDTH>::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit ipCfgSt_v(
        ipDataT_v<IP_DATA_WIDTH> threshold_,
        ipModeT mode_,
        enableT enable_) :
        threshold(threshold_),
        mode(mode_),
        enable(enable_)
    {}
    explicit ipCfgSt_v(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(enable, _s.enable, 1);
        assign_field_bits(mode, _s.mode, 2);
        assign_field_bits(threshold, _s.threshold, IP_DATA_WIDTH);
    }

};
template<typename Config> using ipCfgSt = ipCfgSt_v<Config::IP_DATA_WIDTH>;
template<uint32_t IP_DATA_WIDTH>
struct ipMemSt_v {
    ipDataT_v<IP_DATA_WIDTH> data; //Data word

    ipMemSt_v() = default;

    static constexpr uint16_t _bitWidth = IP_DATA_WIDTH;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt[2];
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const ipMemSt_v<IP_DATA_WIDTH> & rhs) const {
        bool ret = true;
        ret = ret && (data.word[ 0 ] == rhs.data.word[ 0 ]);
        ret = ret && (data.word[ 1 ] == rhs.data.word[ 1 ]);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const ipMemSt_v<IP_DATA_WIDTH> & v, const std::string & NAME ) {
        sc_trace(tf,v.data.word[ 0 ], NAME + ".data.word[ 0 ]");
        sc_trace(tf,v.data.word[ 1 ], NAME + ".data.word[ 1 ]");
    }
    inline friend ostream& operator << ( ostream& os,  ipMemSt_v const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("data:0x{:02x}{:016x}",
           data.word[1],
           data.word[0]
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        pack_bits((uint64_t *)&_ret, _pos, (uint64_t *)&data, IP_DATA_WIDTH);
        _pos += IP_DATA_WIDTH;
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        memset((uint64_t *)&data, 0, sizeof(data));
        unpack_bits((uint64_t *)&data, 0, (uint64_t *)&_src, _pos, IP_DATA_WIDTH);
    }
    inline sc_bv<ipMemSt_v<IP_DATA_WIDTH>::_bitWidth> sc_pack(void) const
    {
        sc_bv<ipMemSt_v<IP_DATA_WIDTH>::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)(_packed[i >> 1] >> ((i & 1) * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "ipMemSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<ipMemSt_v<IP_DATA_WIDTH>::_bitWidth> &packed_data)
    {
        _packedSt _words{};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _words[i >> 1] |= (uint64_t)packed_data.get_word(i) << ((i & 1) * 32);
        }
        unpack(_words);
    }
    explicit ipMemSt_v(const sc_bv<ipMemSt_v<IP_DATA_WIDTH>::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit ipMemSt_v(
        ipDataT_v<IP_DATA_WIDTH> data_) :
        data(data_)
    {}
    explicit ipMemSt_v(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(data, _s.data, IP_DATA_WIDTH);
    }

};
template<typename Config> using ipMemSt = ipMemSt_v<Config::IP_DATA_WIDTH>;
template<uint32_t IP_MEM_DEPTH>
struct ipMemAddrSt_v {
    ipMemAddrT_v<IP_MEM_DEPTH> address; //Memory address

    ipMemAddrSt_v() = default;

    static constexpr uint16_t _bitWidth = clog2(IP_MEM_DEPTH);
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const ipMemAddrSt_v<IP_MEM_DEPTH> & rhs) const {
        bool ret = true;
        ret = ret && (address == rhs.address);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const ipMemAddrSt_v<IP_MEM_DEPTH> & v, const std::string & NAME ) {
        sc_trace(tf,v.address, NAME + ".address");
    }
    inline friend ostream& operator << ( ostream& os,  ipMemAddrSt_v const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("address:0x{:01x}",
           (uint64_t) address
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        pack_bits((uint64_t *)&_ret, _pos, address, clog2(IP_MEM_DEPTH));
        _pos += clog2(IP_MEM_DEPTH);
    }
    inline void unpack(const _packedSt &_src)
    {
        address = (ipMemAddrT_v<IP_MEM_DEPTH>)((_src) & (~0ULL >> (64 - (clog2(IP_MEM_DEPTH)))));
    }
    inline sc_bv<ipMemAddrSt_v<IP_MEM_DEPTH>::_bitWidth> sc_pack(void) const
    {
        sc_bv<ipMemAddrSt_v<IP_MEM_DEPTH>::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "ipMemAddrSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<ipMemAddrSt_v<IP_MEM_DEPTH>::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit ipMemAddrSt_v(const sc_bv<ipMemAddrSt_v<IP_MEM_DEPTH>::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit ipMemAddrSt_v(
        ipMemAddrT_v<IP_MEM_DEPTH> address_) :
        address(address_)
    {}
    explicit ipMemAddrSt_v(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(address, _s.address, clog2(IP_MEM_DEPTH));
    }

};
template<typename Config> using ipMemAddrSt = ipMemAddrSt_v<Config::IP_MEM_DEPTH>;
template<uint32_t IP_DATA_WIDTH, uint32_t IP_MEM_DEPTH>
struct ipBurstSt_v {
    ipDataT_v<IP_DATA_WIDTH> samples[IP_MEM_DEPTH]; //Burst of parameterizable samples

    ipBurstSt_v() = default;

    static constexpr uint16_t _bitWidth = IP_DATA_WIDTH*IP_MEM_DEPTH;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt[64];
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const ipBurstSt_v<IP_DATA_WIDTH, IP_MEM_DEPTH> & rhs) const {
        bool ret = true;
        for(unsigned int i=0; i<IP_MEM_DEPTH; i++) {
            ret = ret && (samples[i].word[ 0 ] == rhs.samples[i].word[ 0 ]);
            ret = ret && (samples[i].word[ 1 ] == rhs.samples[i].word[ 1 ]);
        }
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const ipBurstSt_v<IP_DATA_WIDTH, IP_MEM_DEPTH> & v, const std::string & NAME ) {
        for(unsigned int i=0; i<IP_MEM_DEPTH; i++) {
            sc_trace(tf,v.samples[i].word[ 0 ], NAME + ".samples[i].word[ 0 ]");
            sc_trace(tf,v.samples[i].word[ 1 ], NAME + ".samples[i].word[ 1 ]");
        }
    }
    inline friend ostream& operator << ( ostream& os,  ipBurstSt_v const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("samples[0:15]: {}",
           static2DArrayPrt<ipDataT_v<IP_DATA_WIDTH>, uint64_t, IP_MEM_DEPTH, 2>(samples, all)
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        for(unsigned int i=0; i<IP_MEM_DEPTH; i++) {
            pack_bits((uint64_t *)&_ret, _pos, (uint64_t *)&samples[i], IP_DATA_WIDTH);
            _pos += IP_DATA_WIDTH;
        }
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        for(unsigned int i=0; i<IP_MEM_DEPTH; i++) {
            uint16_t _bits = IP_DATA_WIDTH;
            uint16_t _consume;
            memset((uint64_t *)&samples[i], 0, sizeof(samples[i]));
            unpack_bits((uint64_t *)&samples[i], 0, (uint64_t *)&_src, _pos, IP_DATA_WIDTH);
            _pos += IP_DATA_WIDTH;
        }
    }
    inline sc_bv<ipBurstSt_v<IP_DATA_WIDTH, IP_MEM_DEPTH>::_bitWidth> sc_pack(void) const
    {
        sc_bv<ipBurstSt_v<IP_DATA_WIDTH, IP_MEM_DEPTH>::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)(_packed[i >> 1] >> ((i & 1) * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "ipBurstSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<ipBurstSt_v<IP_DATA_WIDTH, IP_MEM_DEPTH>::_bitWidth> &packed_data)
    {
        _packedSt _words{};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _words[i >> 1] |= (uint64_t)packed_data.get_word(i) << ((i & 1) * 32);
        }
        unpack(_words);
    }
    explicit ipBurstSt_v(const sc_bv<ipBurstSt_v<IP_DATA_WIDTH, IP_MEM_DEPTH>::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit ipBurstSt_v(
        ipDataT_v<IP_DATA_WIDTH> samples_[IP_MEM_DEPTH])
    {
        memcpy(&samples, &samples_, sizeof(samples));
    }
    explicit ipBurstSt_v(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        static_assert(std::extent_v<decltype(samples)> == std::extent_v<decltype(_s.samples)>, "ipBurstSt::assignFrom: samples has a different array extent on the source");
        for(unsigned int i=0; i<IP_MEM_DEPTH; i++) {
            assign_field_bits(samples[i], _s.samples[i], IP_DATA_WIDTH);
        }
    }

};
template<typename Config> using ipBurstSt = ipBurstSt_v<Config::IP_DATA_WIDTH, Config::IP_MEM_DEPTH>;
template<uint32_t IP_MEM_DEPTH>
struct ipDerivedMemAddrSt_v {
    ipDerivedMemAddrT_v<IP_MEM_DEPTH> address; //Second-level derived-depth memory address

    ipDerivedMemAddrSt_v() = default;

    static constexpr uint16_t _bitWidth = clog2(((IP_MEM_DEPTH * 2) * 2));
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const ipDerivedMemAddrSt_v<IP_MEM_DEPTH> & rhs) const {
        bool ret = true;
        ret = ret && (address == rhs.address);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const ipDerivedMemAddrSt_v<IP_MEM_DEPTH> & v, const std::string & NAME ) {
        sc_trace(tf,v.address, NAME + ".address");
    }
    inline friend ostream& operator << ( ostream& os,  ipDerivedMemAddrSt_v const & v ) {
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
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        pack_bits((uint64_t *)&_ret, _pos, address, clog2(((IP_MEM_DEPTH * 2) * 2)));
        _pos += clog2(((IP_MEM_DEPTH * 2) * 2));
    }
    inline void unpack(const _packedSt &_src)
    {
        address = (ipDerivedMemAddrT_v<IP_MEM_DEPTH>)((_src) & (~0ULL >> (64 - (clog2(((IP_MEM_DEPTH * 2) * 2))))));
    }
    inline sc_bv<ipDerivedMemAddrSt_v<IP_MEM_DEPTH>::_bitWidth> sc_pack(void) const
    {
        sc_bv<ipDerivedMemAddrSt_v<IP_MEM_DEPTH>::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "ipDerivedMemAddrSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<ipDerivedMemAddrSt_v<IP_MEM_DEPTH>::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit ipDerivedMemAddrSt_v(const sc_bv<ipDerivedMemAddrSt_v<IP_MEM_DEPTH>::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit ipDerivedMemAddrSt_v(
        ipDerivedMemAddrT_v<IP_MEM_DEPTH> address_) :
        address(address_)
    {}
    explicit ipDerivedMemAddrSt_v(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(address, _s.address, clog2(((IP_MEM_DEPTH * 2) * 2)));
    }

};
template<typename Config> using ipDerivedMemAddrSt = ipDerivedMemAddrSt_v<Config::IP_MEM_DEPTH>;
struct ipFixedSt {
    ipFixedT b; //Fixed byte

    ipFixedSt() = default;

    static constexpr uint16_t _bitWidth = 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const ipFixedSt & rhs) const {
        bool ret = true;
        ret = ret && (b == rhs.b);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const ipFixedSt & v, const std::string & NAME ) {
        sc_trace(tf,v.b, NAME + ".b");
    }
    inline friend ostream& operator << ( ostream& os,  ipFixedSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("b:0x{:02x}",
           (uint64_t) b
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = b;
    }
    inline void unpack(const _packedSt &_src)
    {
        b = (ipFixedT)((_src));
    }
    inline sc_bv<ipFixedSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<ipFixedSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "ipFixedSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<ipFixedSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit ipFixedSt(const sc_bv<ipFixedSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit ipFixedSt(
        ipFixedT b_) :
        b(b_)
    {}
    explicit ipFixedSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(b, _s.b, 8);
    }

};
struct ipFixedAddrSt {
    ipFixedAddrT a; //Fixed-width address

    ipFixedAddrSt() = default;

    static constexpr uint16_t _bitWidth = 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const ipFixedAddrSt & rhs) const {
        bool ret = true;
        ret = ret && (a == rhs.a);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const ipFixedAddrSt & v, const std::string & NAME ) {
        sc_trace(tf,v.a, NAME + ".a");
    }
    inline friend ostream& operator << ( ostream& os,  ipFixedAddrSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("a:0x{:02x}",
           (uint64_t) a
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = a;
    }
    inline void unpack(const _packedSt &_src)
    {
        a = (ipFixedAddrT)((_src));
    }
    inline sc_bv<ipFixedAddrSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<ipFixedAddrSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "ipFixedAddrSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<ipFixedAddrSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit ipFixedAddrSt(const sc_bv<ipFixedAddrSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit ipFixedAddrSt(
        ipFixedAddrT a_) :
        a(a_)
    {}
    explicit ipFixedAddrSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(a, _s.a, 8);
    }

};
struct ipFixedHeaderSt {
    ipNibbleT tag; //Fixed packet tag
    ipFixedStatusT status; //Fixed status
    ipFixedOpcodeT opcode; //Fixed opcode

    ipFixedHeaderSt() = default;

    static constexpr uint16_t _bitWidth = 4 + 3 + 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint16_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const ipFixedHeaderSt & rhs) const {
        bool ret = true;
        ret = ret && (opcode == rhs.opcode);
        ret = ret && (status == rhs.status);
        ret = ret && (tag == rhs.tag);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const ipFixedHeaderSt & v, const std::string & NAME ) {
        sc_trace(tf,v.opcode, NAME + ".opcode");
        sc_trace(tf,v.status, NAME + ".status");
        sc_trace(tf,v.tag, NAME + ".tag");
    }
    inline friend ostream& operator << ( ostream& os,  ipFixedHeaderSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("opcode:{} status:{} tag:0x{:01x}",
           ipFixedOpcodeT_prt( opcode ),
           ipFixedStatusT_prt( status ),
           (uint64_t) tag
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = tag;
        _ret |= (uint16_t)status << (4 & 15);
        _ret |= (uint16_t)opcode << (7 & 15);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        tag = (ipNibbleT)((_src >> (_pos & 15)) & ((1ULL << 4) - 1));
        _pos += 4;
        status = (ipFixedStatusT)((_src >> (_pos & 15)) & ((1ULL << 3) - 1));
        _pos += 3;
        opcode = (ipFixedOpcodeT)((_src >> (_pos & 15)) & ((1ULL << 8) - 1));
    }
    inline sc_bv<ipFixedHeaderSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<ipFixedHeaderSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "ipFixedHeaderSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<ipFixedHeaderSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit ipFixedHeaderSt(const sc_bv<ipFixedHeaderSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit ipFixedHeaderSt(
        ipNibbleT tag_,
        ipFixedStatusT status_,
        ipFixedOpcodeT opcode_) :
        tag(tag_),
        status(status_),
        opcode(opcode_)
    {}
    explicit ipFixedHeaderSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(opcode, _s.opcode, 8);
        assign_field_bits(status, _s.status, 3);
        assign_field_bits(tag, _s.tag, 4);
    }

};
struct ipFixedSignedSt {
    ipUnsigned9T lane; //Unsigned 9-bit field
    ipUnsigned5T magnitude; //Unsigned 5-bit field
    ipSignedNibbleT offset; //Signed 4-bit field
    ipSigned3T tiny; //Signed 3-bit field

    ipFixedSignedSt() = default;

    static constexpr uint16_t _bitWidth = 9 + 5 + 4 + 3;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const ipFixedSignedSt & rhs) const {
        bool ret = true;
        ret = ret && (tiny == rhs.tiny);
        ret = ret && (offset == rhs.offset);
        ret = ret && (magnitude == rhs.magnitude);
        ret = ret && (lane == rhs.lane);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const ipFixedSignedSt & v, const std::string & NAME ) {
        sc_trace(tf,v.tiny, NAME + ".tiny");
        sc_trace(tf,v.offset, NAME + ".offset");
        sc_trace(tf,v.magnitude, NAME + ".magnitude");
        sc_trace(tf,v.lane, NAME + ".lane");
    }
    inline friend ostream& operator << ( ostream& os,  ipFixedSignedSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("tiny:0x{:01x} offset:0x{:01x} magnitude:0x{:02x} lane:0x{:03x}",
           (uint64_t) tiny,
           (uint64_t) offset,
           (uint64_t) magnitude,
           (uint64_t) lane
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = lane;
        _ret |= (uint32_t)magnitude << (9 & 31);
        _ret |= ((uint32_t)(offset & ((1ULL << (4)) - 1))) << (14 & 31);
        _ret |= ((uint32_t)(tiny & ((1ULL << (3)) - 1))) << (18 & 31);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        lane = (ipUnsigned9T)((_src >> (_pos & 31)) & ((1ULL << 9) - 1));
        _pos += 9;
        magnitude = (ipUnsigned5T)((_src >> (_pos & 31)) & ((1ULL << 5) - 1));
        _pos += 5;
        offset = (ipSignedNibbleT)((_src >> (_pos & 31)) & ((1ULL << 4) - 1));
        _pos += 4;
        // Sign extension for signed type
        if (offset & (1ULL << (4 - 1))) {
            offset = (ipSignedNibbleT)(offset | ~((1ULL << (4)) - 1));
        }
        tiny = (ipSigned3T)((_src >> (_pos & 31)) & ((1ULL << 3) - 1));
        _pos += 3;
        // Sign extension for signed type
        if (tiny & (1ULL << (3 - 1))) {
            tiny = (ipSigned3T)(tiny | ~((1ULL << (3)) - 1));
        }
    }
    inline sc_bv<ipFixedSignedSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<ipFixedSignedSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "ipFixedSignedSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<ipFixedSignedSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit ipFixedSignedSt(const sc_bv<ipFixedSignedSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit ipFixedSignedSt(
        ipUnsigned9T lane_,
        ipUnsigned5T magnitude_,
        ipSignedNibbleT offset_,
        ipSigned3T tiny_) :
        lane(lane_),
        magnitude(magnitude_),
        offset(offset_),
        tiny(tiny_)
    {}
    explicit ipFixedSignedSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(tiny, _s.tiny, 3);
        assign_field_bits(offset, _s.offset, 4);
        assign_field_bits(magnitude, _s.magnitude, 5);
        assign_field_bits(lane, _s.lane, 9);
    }

};
struct ipFixedArraySt {
    ipWordT words[IP_FIXED_PAIR_COUNT]; //Fixed word array
    ipNibbleT nibbles[IP_FIXED_NIBBLE_COUNT]; //Fixed nibble array

    ipFixedArraySt() = default;

    static constexpr uint16_t _bitWidth = 16*IP_FIXED_PAIR_COUNT + 4*IP_FIXED_NIBBLE_COUNT;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const ipFixedArraySt & rhs) const {
        bool ret = true;
        for(unsigned int i=0; i<IP_FIXED_NIBBLE_COUNT; i++) {
            ret = ret && (nibbles[i] == rhs.nibbles[i]);
        }
        for(unsigned int i=0; i<IP_FIXED_PAIR_COUNT; i++) {
            ret = ret && (words[i] == rhs.words[i]);
        }
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const ipFixedArraySt & v, const std::string & NAME ) {
        for(unsigned int i=0; i<IP_FIXED_NIBBLE_COUNT; i++) {
            sc_trace(tf,v.nibbles[i], NAME + ".nibbles[i]");
        }
        for(unsigned int i=0; i<IP_FIXED_PAIR_COUNT; i++) {
            sc_trace(tf,v.words[i], NAME + ".words[i]");
        }
    }
    inline friend ostream& operator << ( ostream& os,  ipFixedArraySt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("nibbles[0:4]: {} words[0:1]: {}",
           staticArrayPrt<ipNibbleT, IP_FIXED_NIBBLE_COUNT>(nibbles, all),
           staticArrayPrt<ipWordT, IP_FIXED_PAIR_COUNT>(words, all)
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        for(unsigned int i=0; i<IP_FIXED_PAIR_COUNT; i++) {
            _ret |= (uint64_t)words[i] << (_pos & 63);
            _pos += 16;
        }
        for(unsigned int i=0; i<IP_FIXED_NIBBLE_COUNT; i++) {
            _ret |= (uint64_t)nibbles[i] << (_pos & 63);
            _pos += 4;
        }
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        for(unsigned int i=0; i<IP_FIXED_PAIR_COUNT; i++) {
            uint16_t _bits = 16;
            uint16_t _consume;
            _consume = std::min(_bits, (uint16_t)(64-(_pos & 63)));
            words[i] = (ipWordT)((_src >> (_pos & 63)) & ((1ULL << 16) - 1));
            _pos += _consume;
            _bits -= _consume;
            if ((_bits > 0) && (_consume != 64)) {
                words[i] = (ipWordT)(words[i] | ((_src << _consume) & ((1ULL << 16) - 1)));
                _pos += _bits;
            }
        }
        for(unsigned int i=0; i<IP_FIXED_NIBBLE_COUNT; i++) {
            uint16_t _bits = 4;
            uint16_t _consume;
            _consume = std::min(_bits, (uint16_t)(64-(_pos & 63)));
            nibbles[i] = (ipNibbleT)((_src >> (_pos & 63)) & ((1ULL << 4) - 1));
            _pos += _consume;
            _bits -= _consume;
            if ((_bits > 0) && (_consume != 64)) {
                nibbles[i] = (ipNibbleT)(nibbles[i] | ((_src << _consume) & ((1ULL << 4) - 1)));
                _pos += _bits;
            }
        }
    }
    inline sc_bv<ipFixedArraySt::_bitWidth> sc_pack(void) const
    {
        sc_bv<ipFixedArraySt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "ipFixedArraySt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<ipFixedArraySt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit ipFixedArraySt(const sc_bv<ipFixedArraySt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit ipFixedArraySt(
        ipWordT words_[IP_FIXED_PAIR_COUNT],
        ipNibbleT nibbles_[IP_FIXED_NIBBLE_COUNT])
    {
        memcpy(&words, &words_, sizeof(words));
        memcpy(&nibbles, &nibbles_, sizeof(nibbles));
    }
    explicit ipFixedArraySt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        static_assert(std::extent_v<decltype(nibbles)> == std::extent_v<decltype(_s.nibbles)>, "ipFixedArraySt::assignFrom: nibbles has a different array extent on the source");
        for(unsigned int i=0; i<IP_FIXED_NIBBLE_COUNT; i++) {
            assign_field_bits(nibbles[i], _s.nibbles[i], 4);
        }
        static_assert(std::extent_v<decltype(words)> == std::extent_v<decltype(_s.words)>, "ipFixedArraySt::assignFrom: words has a different array extent on the source");
        for(unsigned int i=0; i<IP_FIXED_PAIR_COUNT; i++) {
            assign_field_bits(words[i], _s.words[i], 16);
        }
    }

};
struct ipFixedLog2St {
    ipFixedIndexT index; //Fixed widthLog2minus1 index
    ipFixedCountT count; //Fixed widthLog2 count

    ipFixedLog2St() = default;

    static constexpr uint16_t _bitWidth = clog2(IP_FIXED_DEPTH) + clog2(IP_FIXED_DEPTH+1);
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const ipFixedLog2St & rhs) const {
        bool ret = true;
        ret = ret && (count == rhs.count);
        ret = ret && (index == rhs.index);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const ipFixedLog2St & v, const std::string & NAME ) {
        sc_trace(tf,v.count, NAME + ".count");
        sc_trace(tf,v.index, NAME + ".index");
    }
    inline friend ostream& operator << ( ostream& os,  ipFixedLog2St const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("count:0x{:01x} index:0x{:01x}",
           (uint64_t) count,
           (uint64_t) index
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = index;
        _ret |= (uint8_t)count << (4 & 7);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        index = (ipFixedIndexT)((_src >> (_pos & 7)) & ((1ULL << 4) - 1));
        _pos += 4;
        count = (ipFixedCountT)((_src >> (_pos & 7)) & ((1ULL << 4) - 1));
    }
    inline sc_bv<ipFixedLog2St::_bitWidth> sc_pack(void) const
    {
        sc_bv<ipFixedLog2St::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "ipFixedLog2St", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<ipFixedLog2St::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit ipFixedLog2St(const sc_bv<ipFixedLog2St::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit ipFixedLog2St(
        ipFixedIndexT index_,
        ipFixedCountT count_) :
        index(index_),
        count(count_)
    {}
    explicit ipFixedLog2St(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(count, _s.count, clog2(IP_FIXED_DEPTH+1));
        assign_field_bits(index, _s.index, clog2(IP_FIXED_DEPTH));
    }

};
struct ipFixedNestedSt {
    ipWide37T wideValue; //Wide fixed value
    ipFixedLog2St log2Fields; //Nested fixed log2 fields
    ipFixedArraySt arrays[IP_FIXED_PAIR_COUNT]; //Nested fixed arrays
    ipFixedSignedSt signedFields; //Nested signed and narrow fields
    ipFixedHeaderSt header; //Nested fixed header

    ipFixedNestedSt() = default;

    static constexpr uint16_t _bitWidth = 37 + ipFixedLog2St::_bitWidth + ipFixedArraySt::_bitWidth*IP_FIXED_PAIR_COUNT
                                          + ipFixedSignedSt::_bitWidth + ipFixedHeaderSt::_bitWidth;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt[3];
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const ipFixedNestedSt & rhs) const {
        bool ret = true;
        ret = ret && (header == rhs.header);
        ret = ret && (signedFields == rhs.signedFields);
        for(unsigned int i=0; i<IP_FIXED_PAIR_COUNT; i++) {
            ret = ret && (arrays[i] == rhs.arrays[i]);
        }
        ret = ret && (log2Fields == rhs.log2Fields);
        ret = ret && (wideValue == rhs.wideValue);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const ipFixedNestedSt & v, const std::string & NAME ) {
        sc_trace(tf,v.header, NAME + ".header");
        sc_trace(tf,v.signedFields, NAME + ".signedFields");
        for(unsigned int i=0; i<IP_FIXED_PAIR_COUNT; i++) {
            sc_trace(tf,v.arrays[i], NAME + ".arrays[i]");
        }
        sc_trace(tf,v.log2Fields, NAME + ".log2Fields");
        sc_trace(tf,v.wideValue, NAME + ".wideValue");
    }
    inline friend ostream& operator << ( ostream& os,  ipFixedNestedSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("header:<{}> signedFields:<{}>{} log2Fields:<{}> wideValue:0x{:010x}",
           header.prt(all),
           signedFields.prt(all),
           structArrayPrt<ipFixedArraySt, IP_FIXED_PAIR_COUNT>(arrays, "arrays", all),
           log2Fields.prt(all),
           (uint64_t) wideValue
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret[ 0 ] = wideValue;
        {
            ipFixedLog2St::_packedSt _tmp{0};
            log2Fields.pack(_tmp);
            _ret[ 0 ] |= (uint64_t)_tmp << 37;
        }
        uint16_t _pos{45};
        for(unsigned int i=0; i<IP_FIXED_PAIR_COUNT; i++) {
            ipFixedArraySt::_packedSt _tmp{0};
            arrays[i].pack(_tmp);
            pack_bits((uint64_t *)&_ret, _pos, _tmp, ipFixedArraySt::_bitWidth);
            _pos += ipFixedArraySt::_bitWidth;
        }
        {
            ipFixedSignedSt::_packedSt _tmp{0};
            signedFields.pack(_tmp);
            _ret[ 2 ] |= (uint64_t)_tmp << 21;
        }
        {
            ipFixedHeaderSt::_packedSt _tmp{0};
            header.pack(_tmp);
            _ret[ 2 ] |= (uint64_t)_tmp << 42;
        }
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        wideValue = (ipWide37T)((_src[ _pos >> 6 ] >> (_pos & 63)) & ((1ULL << 37) - 1));
        _pos += 37;
        {
            uint64_t _tmp{0};
            unpack_bits((uint64_t *)&_tmp, 0, (uint64_t *)&_src, _pos, ipFixedLog2St::_bitWidth);
            log2Fields.unpack((ipFixedLog2St::_packedSt)_tmp);
        }
        _pos += ipFixedLog2St::_bitWidth;
        for(unsigned int i=0; i<IP_FIXED_PAIR_COUNT; i++) {
            uint16_t _bits = ipFixedArraySt::_bitWidth;
            uint16_t _consume;
            {
                ipFixedArraySt::_packedSt _tmp{0};
                unpack_bits((uint64_t *)&_tmp, 0, (uint64_t *)&_src, _pos, ipFixedArraySt::_bitWidth);
                arrays[i].unpack(_tmp);
            }
            _pos += ipFixedArraySt::_bitWidth;
        }
        {
            uint64_t _tmp{0};
            unpack_bits((uint64_t *)&_tmp, 0, (uint64_t *)&_src, _pos, ipFixedSignedSt::_bitWidth);
            signedFields.unpack((ipFixedSignedSt::_packedSt)_tmp);
        }
        _pos += ipFixedSignedSt::_bitWidth;
        {
            uint64_t _tmp{0};
            unpack_bits((uint64_t *)&_tmp, 0, (uint64_t *)&_src, _pos, ipFixedHeaderSt::_bitWidth);
            header.unpack((ipFixedHeaderSt::_packedSt)_tmp);
        }
    }
    inline sc_bv<ipFixedNestedSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<ipFixedNestedSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)(_packed[i >> 1] >> ((i & 1) * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "ipFixedNestedSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<ipFixedNestedSt::_bitWidth> &packed_data)
    {
        _packedSt _words{};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _words[i >> 1] |= (uint64_t)packed_data.get_word(i) << ((i & 1) * 32);
        }
        unpack(_words);
    }
    explicit ipFixedNestedSt(const sc_bv<ipFixedNestedSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit ipFixedNestedSt(
        ipWide37T wideValue_,
        ipFixedLog2St log2Fields_,
        ipFixedArraySt arrays_[IP_FIXED_PAIR_COUNT],
        ipFixedSignedSt signedFields_,
        ipFixedHeaderSt header_) :
        wideValue(wideValue_),
        log2Fields(log2Fields_),
        signedFields(signedFields_),
        header(header_)
    {
        memcpy(&arrays, &arrays_, sizeof(arrays));
    }
    explicit ipFixedNestedSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        header.assignFrom(_s.header);
        signedFields.assignFrom(_s.signedFields);
        static_assert(std::extent_v<decltype(arrays)> == std::extent_v<decltype(_s.arrays)>, "ipFixedNestedSt::assignFrom: arrays has a different array extent on the source");
        for(unsigned int i=0; i<IP_FIXED_PAIR_COUNT; i++) {
            arrays[i].assignFrom(_s.arrays[i]);
        }
        log2Fields.assignFrom(_s.log2Fields);
        assign_field_bits(wideValue, _s.wideValue, 37);
    }

};
template<uint32_t IP_DATA_WIDTH>
struct ipParamNestedSt_v {
    ipDataSt_v<IP_DATA_WIDTH> payloads[IP_FIXED_PAIR_COUNT]; //Parameterizable nested sub-struct array
    ipCfgSt_v<IP_DATA_WIDTH> cfg; //Single nested parameterizable config sub-struct

    ipParamNestedSt_v() = default;

    static constexpr uint16_t _bitWidth = ipDataSt_v<IP_DATA_WIDTH>::_bitWidth*IP_FIXED_PAIR_COUNT + ipCfgSt_v<IP_DATA_WIDTH>::_bitWidth;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt[7];
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const ipParamNestedSt_v<IP_DATA_WIDTH> & rhs) const {
        bool ret = true;
        ret = ret && (cfg == rhs.cfg);
        for(unsigned int i=0; i<IP_FIXED_PAIR_COUNT; i++) {
            ret = ret && (payloads[i] == rhs.payloads[i]);
        }
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const ipParamNestedSt_v<IP_DATA_WIDTH> & v, const std::string & NAME ) {
        sc_trace(tf,v.cfg, NAME + ".cfg");
        for(unsigned int i=0; i<IP_FIXED_PAIR_COUNT; i++) {
            sc_trace(tf,v.payloads[i], NAME + ".payloads[i]");
        }
    }
    inline friend ostream& operator << ( ostream& os,  ipParamNestedSt_v const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("cfg:<{}>{}",
           cfg.prt(all),
           structArrayPrt<ipDataSt_v<IP_DATA_WIDTH>, IP_FIXED_PAIR_COUNT>(payloads, "payloads", all)
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        for(unsigned int i=0; i<IP_FIXED_PAIR_COUNT; i++) {
            typename ipDataSt_v<IP_DATA_WIDTH>::_packedSt _tmp{0};
            payloads[i].pack(_tmp);
            pack_bits((uint64_t *)&_ret, _pos, (uint64_t *)&_tmp, ipDataSt_v<IP_DATA_WIDTH>::_bitWidth);
            _pos += ipDataSt_v<IP_DATA_WIDTH>::_bitWidth;
        }
        {
            typename ipCfgSt_v<IP_DATA_WIDTH>::_packedSt _tmp{0};
            cfg.pack(_tmp);
            pack_bits((uint64_t *)&_ret, _pos, (uint64_t *)&_tmp, ipCfgSt_v<IP_DATA_WIDTH>::_bitWidth);
            _pos += ipCfgSt_v<IP_DATA_WIDTH>::_bitWidth;
        }
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        for(unsigned int i=0; i<IP_FIXED_PAIR_COUNT; i++) {
            uint16_t _bits = ipDataSt_v<IP_DATA_WIDTH>::_bitWidth;
            uint16_t _consume;
            {
                typename ipDataSt_v<IP_DATA_WIDTH>::_packedSt _tmp{0};
                unpack_bits((uint64_t *)&_tmp, 0, (uint64_t *)&_src, _pos, ipDataSt_v<IP_DATA_WIDTH>::_bitWidth);
                payloads[i].unpack(_tmp);
            }
            _pos += ipDataSt_v<IP_DATA_WIDTH>::_bitWidth;
        }
        {
            typename ipCfgSt_v<IP_DATA_WIDTH>::_packedSt _tmp{0};
            unpack_bits((uint64_t *)&_tmp, 0, (uint64_t *)&_src, _pos, ipCfgSt_v<IP_DATA_WIDTH>::_bitWidth);
            cfg.unpack(_tmp);
        }
    }
    inline sc_bv<ipParamNestedSt_v<IP_DATA_WIDTH>::_bitWidth> sc_pack(void) const
    {
        sc_bv<ipParamNestedSt_v<IP_DATA_WIDTH>::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)(_packed[i >> 1] >> ((i & 1) * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "ipParamNestedSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<ipParamNestedSt_v<IP_DATA_WIDTH>::_bitWidth> &packed_data)
    {
        _packedSt _words{};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _words[i >> 1] |= (uint64_t)packed_data.get_word(i) << ((i & 1) * 32);
        }
        unpack(_words);
    }
    explicit ipParamNestedSt_v(const sc_bv<ipParamNestedSt_v<IP_DATA_WIDTH>::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit ipParamNestedSt_v(
        ipDataSt_v<IP_DATA_WIDTH> payloads_[IP_FIXED_PAIR_COUNT],
        ipCfgSt_v<IP_DATA_WIDTH> cfg_) :
        cfg(cfg_)
    {
        memcpy(&payloads, &payloads_, sizeof(payloads));
    }
    explicit ipParamNestedSt_v(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        cfg.assignFrom(_s.cfg);
        static_assert(std::extent_v<decltype(payloads)> == std::extent_v<decltype(_s.payloads)>, "ipParamNestedSt::assignFrom: payloads has a different array extent on the source");
        for(unsigned int i=0; i<IP_FIXED_PAIR_COUNT; i++) {
            payloads[i].assignFrom(_s.payloads[i]);
        }
    }

};
template<typename Config> using ipParamNestedSt = ipParamNestedSt_v<Config::IP_DATA_WIDTH>;
template<uint32_t IP_MEM_DEPTH>
struct ipSignedParamSt_v {
    ipMemAddrT_v<IP_MEM_DEPTH> index; //Unsigned parameterizable field below it
    ipSignedParamT_v<IP_MEM_DEPTH> offset; //Signed parameterizable field

    ipSignedParamSt_v() = default;

    static constexpr uint16_t _bitWidth = clog2(IP_MEM_DEPTH) + IP_MEM_DEPTH;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const ipSignedParamSt_v<IP_MEM_DEPTH> & rhs) const {
        bool ret = true;
        ret = ret && (offset == rhs.offset);
        ret = ret && (index == rhs.index);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const ipSignedParamSt_v<IP_MEM_DEPTH> & v, const std::string & NAME ) {
        sc_trace(tf,v.offset, NAME + ".offset");
        sc_trace(tf,v.index, NAME + ".index");
    }
    inline friend ostream& operator << ( ostream& os,  ipSignedParamSt_v const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("offset:0x{:04x} index:0x{:01x}",
           (uint64_t) offset,
           (uint64_t) index
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        pack_bits((uint64_t *)&_ret, _pos, index, clog2(IP_MEM_DEPTH));
        _pos += clog2(IP_MEM_DEPTH);
        pack_bits((uint64_t *)&_ret, _pos, offset & (~0ULL >> (64 - (IP_MEM_DEPTH))), IP_MEM_DEPTH);
        _pos += IP_MEM_DEPTH;
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        index = (ipMemAddrT_v<IP_MEM_DEPTH>)((_src >> (_pos & 63)) & (~0ULL >> (64 - (clog2(IP_MEM_DEPTH)))));
        _pos += clog2(IP_MEM_DEPTH);
        offset = (ipSignedParamT_v<IP_MEM_DEPTH>)((_src >> (_pos & 63)) & (~0ULL >> (64 - (IP_MEM_DEPTH))));
        _pos += IP_MEM_DEPTH;
        // Sign extension for signed type
        if (offset & (1ULL << (IP_MEM_DEPTH - 1))) {
            offset = (ipSignedParamT_v<IP_MEM_DEPTH>)(offset | ~(~0ULL >> (64 - (IP_MEM_DEPTH))));
        }
    }
    inline sc_bv<ipSignedParamSt_v<IP_MEM_DEPTH>::_bitWidth> sc_pack(void) const
    {
        sc_bv<ipSignedParamSt_v<IP_MEM_DEPTH>::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "ipSignedParamSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<ipSignedParamSt_v<IP_MEM_DEPTH>::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit ipSignedParamSt_v(const sc_bv<ipSignedParamSt_v<IP_MEM_DEPTH>::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit ipSignedParamSt_v(
        ipMemAddrT_v<IP_MEM_DEPTH> index_,
        ipSignedParamT_v<IP_MEM_DEPTH> offset_) :
        index(index_),
        offset(offset_)
    {}
    explicit ipSignedParamSt_v(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(offset, _s.offset, IP_MEM_DEPTH);
        assign_field_bits(index, _s.index, clog2(IP_MEM_DEPTH));
    }

};
template<typename Config> using ipSignedParamSt = ipSignedParamSt_v<Config::IP_MEM_DEPTH>;
template<uint32_t IP_DATA_WIDTH>
struct ipParamBelowArraySt_v {
    ipDataT_v<IP_DATA_WIDTH> data; //Parameterizable data word at bit 0
    ipNibbleT nibbles[IP_FIXED_NIBBLE_COUNT]; //Fixed nibble array above the data word

    ipParamBelowArraySt_v() = default;

    static constexpr uint16_t _bitWidth = IP_DATA_WIDTH + 4*IP_FIXED_NIBBLE_COUNT;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt[3];
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const ipParamBelowArraySt_v<IP_DATA_WIDTH> & rhs) const {
        bool ret = true;
        for(unsigned int i=0; i<IP_FIXED_NIBBLE_COUNT; i++) {
            ret = ret && (nibbles[i] == rhs.nibbles[i]);
        }
        ret = ret && (data.word[ 0 ] == rhs.data.word[ 0 ]);
        ret = ret && (data.word[ 1 ] == rhs.data.word[ 1 ]);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const ipParamBelowArraySt_v<IP_DATA_WIDTH> & v, const std::string & NAME ) {
        for(unsigned int i=0; i<IP_FIXED_NIBBLE_COUNT; i++) {
            sc_trace(tf,v.nibbles[i], NAME + ".nibbles[i]");
        }
        sc_trace(tf,v.data.word[ 0 ], NAME + ".data.word[ 0 ]");
        sc_trace(tf,v.data.word[ 1 ], NAME + ".data.word[ 1 ]");
    }
    inline friend ostream& operator << ( ostream& os,  ipParamBelowArraySt_v const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("nibbles[0:4]: {} data:0x{:02x}{:016x}",
           staticArrayPrt<ipNibbleT, IP_FIXED_NIBBLE_COUNT>(nibbles, all),
           data.word[1],
           data.word[0]
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        pack_bits((uint64_t *)&_ret, _pos, (uint64_t *)&data, IP_DATA_WIDTH);
        _pos += IP_DATA_WIDTH;
        for(unsigned int i=0; i<IP_FIXED_NIBBLE_COUNT; i++) {
            pack_bits((uint64_t *)&_ret, _pos, nibbles[i], 4);
            _pos += 4;
        }
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        memset((uint64_t *)&data, 0, sizeof(data));
        unpack_bits((uint64_t *)&data, 0, (uint64_t *)&_src, _pos, IP_DATA_WIDTH);
        _pos += IP_DATA_WIDTH;
        for(unsigned int i=0; i<IP_FIXED_NIBBLE_COUNT; i++) {
            uint16_t _bits = 4;
            uint16_t _consume;
            _consume = std::min(_bits, (uint16_t)(64-(_pos & 63)));
            nibbles[i] = (ipNibbleT)((_src[ _pos >> 6 ] >> (_pos & 63)) & (~0ULL >> (64 - (4))));
            _pos += _consume;
            _bits -= _consume;
            if ((_bits > 0) && (_consume != 64)) {
                nibbles[i] = (ipNibbleT)(nibbles[i] | ((_src[ _pos >> 6 ] << _consume) & (~0ULL >> (64 - (4)))));
                _pos += _bits;
            }
        }
    }
    inline sc_bv<ipParamBelowArraySt_v<IP_DATA_WIDTH>::_bitWidth> sc_pack(void) const
    {
        sc_bv<ipParamBelowArraySt_v<IP_DATA_WIDTH>::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)(_packed[i >> 1] >> ((i & 1) * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "ipParamBelowArraySt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<ipParamBelowArraySt_v<IP_DATA_WIDTH>::_bitWidth> &packed_data)
    {
        _packedSt _words{};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _words[i >> 1] |= (uint64_t)packed_data.get_word(i) << ((i & 1) * 32);
        }
        unpack(_words);
    }
    explicit ipParamBelowArraySt_v(const sc_bv<ipParamBelowArraySt_v<IP_DATA_WIDTH>::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit ipParamBelowArraySt_v(
        ipDataT_v<IP_DATA_WIDTH> data_,
        ipNibbleT nibbles_[IP_FIXED_NIBBLE_COUNT]) :
        data(data_)
    {
        memcpy(&nibbles, &nibbles_, sizeof(nibbles));
    }
    explicit ipParamBelowArraySt_v(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        static_assert(std::extent_v<decltype(nibbles)> == std::extent_v<decltype(_s.nibbles)>, "ipParamBelowArraySt::assignFrom: nibbles has a different array extent on the source");
        for(unsigned int i=0; i<IP_FIXED_NIBBLE_COUNT; i++) {
            assign_field_bits(nibbles[i], _s.nibbles[i], 4);
        }
        assign_field_bits(data, _s.data, IP_DATA_WIDTH);
    }

};
template<typename Config> using ipParamBelowArraySt = ipParamBelowArraySt_v<Config::IP_DATA_WIDTH>;
struct ipRegAddrSt {
    ipRegAddrT address; //

    ipRegAddrSt() = default;

    static constexpr uint16_t _bitWidth = IP_REG_ADDR_WIDTH;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const ipRegAddrSt & rhs) const {
        bool ret = true;
        ret = ret && (address == rhs.address);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const ipRegAddrSt & v, const std::string & NAME ) {
        sc_trace(tf,v.address, NAME + ".address");
    }
    inline friend ostream& operator << ( ostream& os,  ipRegAddrSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("address:0x{:08x}",
           (uint64_t) address
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline ipRegAddrT _getAddress(void) const { return( address); }
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = address;
    }
    inline void unpack(const _packedSt &_src)
    {
        address = (ipRegAddrT)((_src));
    }
    inline sc_bv<ipRegAddrSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<ipRegAddrSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "ipRegAddrSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<ipRegAddrSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit ipRegAddrSt(const sc_bv<ipRegAddrSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit ipRegAddrSt(
        ipRegAddrT address_) :
        address(address_)
    {}
    explicit ipRegAddrSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(address, _s.address, IP_REG_ADDR_WIDTH);
    }

};
struct ipRegDataSt {
    ipRegDataT data; //

    ipRegDataSt() = default;

    static constexpr uint16_t _bitWidth = IP_REG_DATA_WIDTH;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const ipRegDataSt & rhs) const {
        bool ret = true;
        ret = ret && (data == rhs.data);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const ipRegDataSt & v, const std::string & NAME ) {
        sc_trace(tf,v.data, NAME + ".data");
    }
    inline friend ostream& operator << ( ostream& os,  ipRegDataSt const & v ) {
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
    inline ipRegDataT _getData(void) { return( data); }
    inline void _setData(ipRegDataT value) { data = value; }
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = data;
    }
    inline void unpack(const _packedSt &_src)
    {
        data = (ipRegDataT)((_src));
    }
    inline sc_bv<ipRegDataSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<ipRegDataSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "ipRegDataSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<ipRegDataSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit ipRegDataSt(const sc_bv<ipRegDataSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit ipRegDataSt(
        ipRegDataT data_) :
        data(data_)
    {}
    explicit ipRegDataSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(data, _s.data, IP_REG_DATA_WIDTH);
    }

};
} // namespace ip_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsHeader
export namespace ip_ns {
template<uint32_t IP_DATA_WIDTH> inline sc_bv<ipDataSt_v<IP_DATA_WIDTH>::_bitWidth> testRefPack(const ipDataSt_v<IP_DATA_WIDTH> &x);
template<uint32_t IP_DATA_WIDTH> inline void testRefUnpack(ipDataSt_v<IP_DATA_WIDTH> &x, const sc_bv<ipDataSt_v<IP_DATA_WIDTH>::_bitWidth> &packed_data);
template<uint32_t IP_DATA_WIDTH> inline sc_bv<ipCfgSt_v<IP_DATA_WIDTH>::_bitWidth> testRefPack(const ipCfgSt_v<IP_DATA_WIDTH> &x);
template<uint32_t IP_DATA_WIDTH> inline void testRefUnpack(ipCfgSt_v<IP_DATA_WIDTH> &x, const sc_bv<ipCfgSt_v<IP_DATA_WIDTH>::_bitWidth> &packed_data);
template<uint32_t IP_DATA_WIDTH> inline sc_bv<ipMemSt_v<IP_DATA_WIDTH>::_bitWidth> testRefPack(const ipMemSt_v<IP_DATA_WIDTH> &x);
template<uint32_t IP_DATA_WIDTH> inline void testRefUnpack(ipMemSt_v<IP_DATA_WIDTH> &x, const sc_bv<ipMemSt_v<IP_DATA_WIDTH>::_bitWidth> &packed_data);
template<uint32_t IP_MEM_DEPTH> inline sc_bv<ipMemAddrSt_v<IP_MEM_DEPTH>::_bitWidth> testRefPack(const ipMemAddrSt_v<IP_MEM_DEPTH> &x);
template<uint32_t IP_MEM_DEPTH> inline void testRefUnpack(ipMemAddrSt_v<IP_MEM_DEPTH> &x, const sc_bv<ipMemAddrSt_v<IP_MEM_DEPTH>::_bitWidth> &packed_data);
template<uint32_t IP_DATA_WIDTH, uint32_t IP_MEM_DEPTH> inline sc_bv<ipBurstSt_v<IP_DATA_WIDTH, IP_MEM_DEPTH>::_bitWidth> testRefPack(const ipBurstSt_v<IP_DATA_WIDTH, IP_MEM_DEPTH> &x);
template<uint32_t IP_DATA_WIDTH, uint32_t IP_MEM_DEPTH> inline void testRefUnpack(ipBurstSt_v<IP_DATA_WIDTH, IP_MEM_DEPTH> &x, const sc_bv<ipBurstSt_v<IP_DATA_WIDTH, IP_MEM_DEPTH>::_bitWidth> &packed_data);
template<uint32_t IP_MEM_DEPTH> inline sc_bv<ipDerivedMemAddrSt_v<IP_MEM_DEPTH>::_bitWidth> testRefPack(const ipDerivedMemAddrSt_v<IP_MEM_DEPTH> &x);
template<uint32_t IP_MEM_DEPTH> inline void testRefUnpack(ipDerivedMemAddrSt_v<IP_MEM_DEPTH> &x, const sc_bv<ipDerivedMemAddrSt_v<IP_MEM_DEPTH>::_bitWidth> &packed_data);
inline sc_bv<ipFixedSt::_bitWidth> testRefPack(const ipFixedSt &x);
inline void testRefUnpack(ipFixedSt &x, const sc_bv<ipFixedSt::_bitWidth> &packed_data);
inline sc_bv<ipFixedAddrSt::_bitWidth> testRefPack(const ipFixedAddrSt &x);
inline void testRefUnpack(ipFixedAddrSt &x, const sc_bv<ipFixedAddrSt::_bitWidth> &packed_data);
inline sc_bv<ipFixedHeaderSt::_bitWidth> testRefPack(const ipFixedHeaderSt &x);
inline void testRefUnpack(ipFixedHeaderSt &x, const sc_bv<ipFixedHeaderSt::_bitWidth> &packed_data);
inline sc_bv<ipFixedSignedSt::_bitWidth> testRefPack(const ipFixedSignedSt &x);
inline void testRefUnpack(ipFixedSignedSt &x, const sc_bv<ipFixedSignedSt::_bitWidth> &packed_data);
inline sc_bv<ipFixedArraySt::_bitWidth> testRefPack(const ipFixedArraySt &x);
inline void testRefUnpack(ipFixedArraySt &x, const sc_bv<ipFixedArraySt::_bitWidth> &packed_data);
inline sc_bv<ipFixedLog2St::_bitWidth> testRefPack(const ipFixedLog2St &x);
inline void testRefUnpack(ipFixedLog2St &x, const sc_bv<ipFixedLog2St::_bitWidth> &packed_data);
inline sc_bv<ipFixedNestedSt::_bitWidth> testRefPack(const ipFixedNestedSt &x);
inline void testRefUnpack(ipFixedNestedSt &x, const sc_bv<ipFixedNestedSt::_bitWidth> &packed_data);
template<uint32_t IP_DATA_WIDTH> inline sc_bv<ipParamNestedSt_v<IP_DATA_WIDTH>::_bitWidth> testRefPack(const ipParamNestedSt_v<IP_DATA_WIDTH> &x);
template<uint32_t IP_DATA_WIDTH> inline void testRefUnpack(ipParamNestedSt_v<IP_DATA_WIDTH> &x, const sc_bv<ipParamNestedSt_v<IP_DATA_WIDTH>::_bitWidth> &packed_data);
template<uint32_t IP_MEM_DEPTH> inline sc_bv<ipSignedParamSt_v<IP_MEM_DEPTH>::_bitWidth> testRefPack(const ipSignedParamSt_v<IP_MEM_DEPTH> &x);
template<uint32_t IP_MEM_DEPTH> inline void testRefUnpack(ipSignedParamSt_v<IP_MEM_DEPTH> &x, const sc_bv<ipSignedParamSt_v<IP_MEM_DEPTH>::_bitWidth> &packed_data);
template<uint32_t IP_DATA_WIDTH> inline sc_bv<ipParamBelowArraySt_v<IP_DATA_WIDTH>::_bitWidth> testRefPack(const ipParamBelowArraySt_v<IP_DATA_WIDTH> &x);
template<uint32_t IP_DATA_WIDTH> inline void testRefUnpack(ipParamBelowArraySt_v<IP_DATA_WIDTH> &x, const sc_bv<ipParamBelowArraySt_v<IP_DATA_WIDTH>::_bitWidth> &packed_data);
inline sc_bv<ipRegAddrSt::_bitWidth> testRefPack(const ipRegAddrSt &x);
inline void testRefUnpack(ipRegAddrSt &x, const sc_bv<ipRegAddrSt::_bitWidth> &packed_data);
inline sc_bv<ipRegDataSt::_bitWidth> testRefPack(const ipRegDataSt &x);
inline void testRefUnpack(ipRegDataSt &x, const sc_bv<ipRegDataSt::_bitWidth> &packed_data);
template<uint32_t IP_DATA_WIDTH> inline sc_bv<ipDataSt_v<IP_DATA_WIDTH>::_bitWidth> testRefPack(const ipDataSt_v<IP_DATA_WIDTH> &x)
{
    sc_bv<ipDataSt_v<IP_DATA_WIDTH>::_bitWidth> packed_data;
    uint16_t _pos{0};
    if (IP_DATA_WIDTH > 0) {
        uint16_t _bits = std::min((uint16_t)64, (uint16_t)(IP_DATA_WIDTH - 0));
        packed_data.range(_pos + 0 + _bits - 1, _pos + 0) = x.data.word[0];
    }
    if (IP_DATA_WIDTH > 64) {
        uint16_t _bits = std::min((uint16_t)64, (uint16_t)(IP_DATA_WIDTH - 64));
        packed_data.range(_pos + 64 + _bits - 1, _pos + 64) = x.data.word[1];
    }
    _pos += IP_DATA_WIDTH;
    packed_data.range(_pos+1-1, _pos) = x.marker;
    _pos += 1;
    return packed_data;
}
template<uint32_t IP_DATA_WIDTH> inline void testRefUnpack(ipDataSt_v<IP_DATA_WIDTH> &x, const sc_bv<ipDataSt_v<IP_DATA_WIDTH>::_bitWidth> &packed_data)
{
    uint16_t _pos{0};
    memset((uint64_t *)&x.data, 0, sizeof(x.data));
    if (IP_DATA_WIDTH > 0) {
        uint16_t _bits = std::min((uint16_t)64, (uint16_t)(IP_DATA_WIDTH - 0));
        x.data.word[0] = (uint64_t) packed_data.range(_pos + 0 + _bits - 1, _pos + 0).to_uint64();
    }
    if (IP_DATA_WIDTH > 64) {
        uint16_t _bits = std::min((uint16_t)64, (uint16_t)(IP_DATA_WIDTH - 64));
        x.data.word[1] = (uint64_t) packed_data.range(_pos + 64 + _bits - 1, _pos + 64).to_uint64();
    }
    _pos += IP_DATA_WIDTH;
    x.marker = (enableT) packed_data.range(_pos+1-1, _pos).to_uint64();
    _pos += 1;
}
template<uint32_t IP_DATA_WIDTH> inline sc_bv<ipCfgSt_v<IP_DATA_WIDTH>::_bitWidth> testRefPack(const ipCfgSt_v<IP_DATA_WIDTH> &x)
{
    sc_bv<ipCfgSt_v<IP_DATA_WIDTH>::_bitWidth> packed_data;
    uint16_t _pos{0};
    if (IP_DATA_WIDTH > 0) {
        uint16_t _bits = std::min((uint16_t)64, (uint16_t)(IP_DATA_WIDTH - 0));
        packed_data.range(_pos + 0 + _bits - 1, _pos + 0) = x.threshold.word[0];
    }
    if (IP_DATA_WIDTH > 64) {
        uint16_t _bits = std::min((uint16_t)64, (uint16_t)(IP_DATA_WIDTH - 64));
        packed_data.range(_pos + 64 + _bits - 1, _pos + 64) = x.threshold.word[1];
    }
    _pos += IP_DATA_WIDTH;
    packed_data.range(_pos+2-1, _pos) = x.mode;
    _pos += 2;
    packed_data.range(_pos+1-1, _pos) = x.enable;
    _pos += 1;
    return packed_data;
}
template<uint32_t IP_DATA_WIDTH> inline void testRefUnpack(ipCfgSt_v<IP_DATA_WIDTH> &x, const sc_bv<ipCfgSt_v<IP_DATA_WIDTH>::_bitWidth> &packed_data)
{
    uint16_t _pos{0};
    memset((uint64_t *)&x.threshold, 0, sizeof(x.threshold));
    if (IP_DATA_WIDTH > 0) {
        uint16_t _bits = std::min((uint16_t)64, (uint16_t)(IP_DATA_WIDTH - 0));
        x.threshold.word[0] = (uint64_t) packed_data.range(_pos + 0 + _bits - 1, _pos + 0).to_uint64();
    }
    if (IP_DATA_WIDTH > 64) {
        uint16_t _bits = std::min((uint16_t)64, (uint16_t)(IP_DATA_WIDTH - 64));
        x.threshold.word[1] = (uint64_t) packed_data.range(_pos + 64 + _bits - 1, _pos + 64).to_uint64();
    }
    _pos += IP_DATA_WIDTH;
    x.mode = (ipModeT) packed_data.range(_pos+2-1, _pos).to_uint64();
    _pos += 2;
    x.enable = (enableT) packed_data.range(_pos+1-1, _pos).to_uint64();
    _pos += 1;
}
template<uint32_t IP_DATA_WIDTH> inline sc_bv<ipMemSt_v<IP_DATA_WIDTH>::_bitWidth> testRefPack(const ipMemSt_v<IP_DATA_WIDTH> &x)
{
    sc_bv<ipMemSt_v<IP_DATA_WIDTH>::_bitWidth> packed_data;
    uint16_t _pos{0};
    if (IP_DATA_WIDTH > 0) {
        uint16_t _bits = std::min((uint16_t)64, (uint16_t)(IP_DATA_WIDTH - 0));
        packed_data.range(_pos + 0 + _bits - 1, _pos + 0) = x.data.word[0];
    }
    if (IP_DATA_WIDTH > 64) {
        uint16_t _bits = std::min((uint16_t)64, (uint16_t)(IP_DATA_WIDTH - 64));
        packed_data.range(_pos + 64 + _bits - 1, _pos + 64) = x.data.word[1];
    }
    _pos += IP_DATA_WIDTH;
    return packed_data;
}
template<uint32_t IP_DATA_WIDTH> inline void testRefUnpack(ipMemSt_v<IP_DATA_WIDTH> &x, const sc_bv<ipMemSt_v<IP_DATA_WIDTH>::_bitWidth> &packed_data)
{
    uint16_t _pos{0};
    memset((uint64_t *)&x.data, 0, sizeof(x.data));
    if (IP_DATA_WIDTH > 0) {
        uint16_t _bits = std::min((uint16_t)64, (uint16_t)(IP_DATA_WIDTH - 0));
        x.data.word[0] = (uint64_t) packed_data.range(_pos + 0 + _bits - 1, _pos + 0).to_uint64();
    }
    if (IP_DATA_WIDTH > 64) {
        uint16_t _bits = std::min((uint16_t)64, (uint16_t)(IP_DATA_WIDTH - 64));
        x.data.word[1] = (uint64_t) packed_data.range(_pos + 64 + _bits - 1, _pos + 64).to_uint64();
    }
    _pos += IP_DATA_WIDTH;
}
template<uint32_t IP_MEM_DEPTH> inline sc_bv<ipMemAddrSt_v<IP_MEM_DEPTH>::_bitWidth> testRefPack(const ipMemAddrSt_v<IP_MEM_DEPTH> &x)
{
    sc_bv<ipMemAddrSt_v<IP_MEM_DEPTH>::_bitWidth> packed_data;
    uint16_t _pos{0};
    packed_data.range(_pos+clog2(IP_MEM_DEPTH)-1, _pos) = x.address;
    _pos += clog2(IP_MEM_DEPTH);
    return packed_data;
}
template<uint32_t IP_MEM_DEPTH> inline void testRefUnpack(ipMemAddrSt_v<IP_MEM_DEPTH> &x, const sc_bv<ipMemAddrSt_v<IP_MEM_DEPTH>::_bitWidth> &packed_data)
{
    uint16_t _pos{0};
    x.address = (ipMemAddrT_v<IP_MEM_DEPTH>) packed_data.range(_pos+clog2(IP_MEM_DEPTH)-1, _pos).to_uint64();
    _pos += clog2(IP_MEM_DEPTH);
}
template<uint32_t IP_DATA_WIDTH, uint32_t IP_MEM_DEPTH> inline sc_bv<ipBurstSt_v<IP_DATA_WIDTH, IP_MEM_DEPTH>::_bitWidth> testRefPack(const ipBurstSt_v<IP_DATA_WIDTH, IP_MEM_DEPTH> &x)
{
    sc_bv<ipBurstSt_v<IP_DATA_WIDTH, IP_MEM_DEPTH>::_bitWidth> packed_data;
    uint16_t _pos{0};
    for(unsigned int i=0; i<IP_MEM_DEPTH; i++) {
        if (IP_DATA_WIDTH > 0) {
            uint16_t _bits = std::min((uint16_t)64, (uint16_t)(IP_DATA_WIDTH - 0));
            packed_data.range(_pos + 0 + _bits - 1, _pos + 0) = x.samples[i].word[0];
        }
        if (IP_DATA_WIDTH > 64) {
            uint16_t _bits = std::min((uint16_t)64, (uint16_t)(IP_DATA_WIDTH - 64));
            packed_data.range(_pos + 64 + _bits - 1, _pos + 64) = x.samples[i].word[1];
        }
        _pos += IP_DATA_WIDTH;
    }
    return packed_data;
}
template<uint32_t IP_DATA_WIDTH, uint32_t IP_MEM_DEPTH> inline void testRefUnpack(ipBurstSt_v<IP_DATA_WIDTH, IP_MEM_DEPTH> &x, const sc_bv<ipBurstSt_v<IP_DATA_WIDTH, IP_MEM_DEPTH>::_bitWidth> &packed_data)
{
    uint16_t _pos{0};
    for(unsigned int i=0; i<IP_MEM_DEPTH; i++) {
        memset((uint64_t *)&x.samples[i], 0, sizeof(x.samples[i]));
        if (IP_DATA_WIDTH > 0) {
            uint16_t _bits = std::min((uint16_t)64, (uint16_t)(IP_DATA_WIDTH - 0));
            x.samples[i].word[0] = (uint64_t) packed_data.range(_pos + 0 + _bits - 1, _pos + 0).to_uint64();
        }
        if (IP_DATA_WIDTH > 64) {
            uint16_t _bits = std::min((uint16_t)64, (uint16_t)(IP_DATA_WIDTH - 64));
            x.samples[i].word[1] = (uint64_t) packed_data.range(_pos + 64 + _bits - 1, _pos + 64).to_uint64();
        }
        _pos += IP_DATA_WIDTH;
    }
}
template<uint32_t IP_MEM_DEPTH> inline sc_bv<ipDerivedMemAddrSt_v<IP_MEM_DEPTH>::_bitWidth> testRefPack(const ipDerivedMemAddrSt_v<IP_MEM_DEPTH> &x)
{
    sc_bv<ipDerivedMemAddrSt_v<IP_MEM_DEPTH>::_bitWidth> packed_data;
    uint16_t _pos{0};
    packed_data.range(_pos+clog2(((IP_MEM_DEPTH * 2) * 2))-1, _pos) = x.address;
    _pos += clog2(((IP_MEM_DEPTH * 2) * 2));
    return packed_data;
}
template<uint32_t IP_MEM_DEPTH> inline void testRefUnpack(ipDerivedMemAddrSt_v<IP_MEM_DEPTH> &x, const sc_bv<ipDerivedMemAddrSt_v<IP_MEM_DEPTH>::_bitWidth> &packed_data)
{
    uint16_t _pos{0};
    x.address = (ipDerivedMemAddrT_v<IP_MEM_DEPTH>) packed_data.range(_pos+clog2(((IP_MEM_DEPTH * 2) * 2))-1, _pos).to_uint64();
    _pos += clog2(((IP_MEM_DEPTH * 2) * 2));
}
inline sc_bv<ipFixedSt::_bitWidth> testRefPack(const ipFixedSt &x)
{
    sc_bv<ipFixedSt::_bitWidth> packed_data;
    packed_data.range(0+8-1, 0) = x.b;
    return packed_data;
}
inline void testRefUnpack(ipFixedSt &x, const sc_bv<ipFixedSt::_bitWidth> &packed_data)
{
    x.b = (ipFixedT) packed_data.range(0+8-1, 0).to_uint64();
}
inline sc_bv<ipFixedAddrSt::_bitWidth> testRefPack(const ipFixedAddrSt &x)
{
    sc_bv<ipFixedAddrSt::_bitWidth> packed_data;
    packed_data.range(0+8-1, 0) = x.a;
    return packed_data;
}
inline void testRefUnpack(ipFixedAddrSt &x, const sc_bv<ipFixedAddrSt::_bitWidth> &packed_data)
{
    x.a = (ipFixedAddrT) packed_data.range(0+8-1, 0).to_uint64();
}
inline sc_bv<ipFixedHeaderSt::_bitWidth> testRefPack(const ipFixedHeaderSt &x)
{
    sc_bv<ipFixedHeaderSt::_bitWidth> packed_data;
    packed_data.range(0+4-1, 0) = x.tag;
    packed_data.range(4+3-1, 4) = x.status;
    packed_data.range(7+8-1, 7) = x.opcode;
    return packed_data;
}
inline void testRefUnpack(ipFixedHeaderSt &x, const sc_bv<ipFixedHeaderSt::_bitWidth> &packed_data)
{
    x.tag = (ipNibbleT) packed_data.range(0+4-1, 0).to_uint64();
    x.status = (ipFixedStatusT) packed_data.range(4+3-1, 4).to_uint64();
    x.opcode = (ipFixedOpcodeT) packed_data.range(7+8-1, 7).to_uint64();
}
inline sc_bv<ipFixedSignedSt::_bitWidth> testRefPack(const ipFixedSignedSt &x)
{
    sc_bv<ipFixedSignedSt::_bitWidth> packed_data;
    packed_data.range(0+9-1, 0) = x.lane;
    packed_data.range(9+5-1, 9) = x.magnitude;
    packed_data.range(14+4-1, 14) = x.offset;
    packed_data.range(18+3-1, 18) = x.tiny;
    return packed_data;
}
inline void testRefUnpack(ipFixedSignedSt &x, const sc_bv<ipFixedSignedSt::_bitWidth> &packed_data)
{
    x.lane = (ipUnsigned9T) packed_data.range(0+9-1, 0).to_uint64();
    x.magnitude = (ipUnsigned5T) packed_data.range(9+5-1, 9).to_uint64();
    x.offset = (ipSignedNibbleT) packed_data.range(14+4-1, 14).to_uint64();
    // Sign extension for signed type
    if (x.offset & (1ULL << (4 - 1))) {
        x.offset = (ipSignedNibbleT)(x.offset | ~((1ULL << (4)) - 1));
    }
    x.tiny = (ipSigned3T) packed_data.range(18+3-1, 18).to_uint64();
    // Sign extension for signed type
    if (x.tiny & (1ULL << (3 - 1))) {
        x.tiny = (ipSigned3T)(x.tiny | ~((1ULL << (3)) - 1));
    }
}
inline sc_bv<ipFixedArraySt::_bitWidth> testRefPack(const ipFixedArraySt &x)
{
    sc_bv<ipFixedArraySt::_bitWidth> packed_data;
    for(unsigned int i=0; i<IP_FIXED_PAIR_COUNT; i++) {
        packed_data.range(0+i*16+16-1, 0+i*16) = x.words[i];
    }
    for(unsigned int i=0; i<IP_FIXED_NIBBLE_COUNT; i++) {
        packed_data.range(32+i*4+4-1, 32+i*4) = x.nibbles[i];
    }
    return packed_data;
}
inline void testRefUnpack(ipFixedArraySt &x, const sc_bv<ipFixedArraySt::_bitWidth> &packed_data)
{
    for(unsigned int i=0; i<IP_FIXED_PAIR_COUNT; i++) {
        x.words[i] = (ipWordT) packed_data.range(0+i*16+16-1, 0+i*16).to_uint64();
    }
    for(unsigned int i=0; i<IP_FIXED_NIBBLE_COUNT; i++) {
        x.nibbles[i] = (ipNibbleT) packed_data.range(32+i*4+4-1, 32+i*4).to_uint64();
    }
}
inline sc_bv<ipFixedLog2St::_bitWidth> testRefPack(const ipFixedLog2St &x)
{
    sc_bv<ipFixedLog2St::_bitWidth> packed_data;
    packed_data.range(0+clog2(IP_FIXED_DEPTH)-1, 0) = x.index;
    packed_data.range(4+clog2(IP_FIXED_DEPTH+1)-1, 4) = x.count;
    return packed_data;
}
inline void testRefUnpack(ipFixedLog2St &x, const sc_bv<ipFixedLog2St::_bitWidth> &packed_data)
{
    x.index = (ipFixedIndexT) packed_data.range(0+clog2(IP_FIXED_DEPTH)-1, 0).to_uint64();
    x.count = (ipFixedCountT) packed_data.range(4+clog2(IP_FIXED_DEPTH+1)-1, 4).to_uint64();
}
inline sc_bv<ipFixedNestedSt::_bitWidth> testRefPack(const ipFixedNestedSt &x)
{
    sc_bv<ipFixedNestedSt::_bitWidth> packed_data;
    packed_data.range(0+37-1, 0) = x.wideValue;
    packed_data.range(37+ipFixedLog2St::_bitWidth-1, 37) = testRefPack(x.log2Fields);
    for(unsigned int i=0; i<IP_FIXED_PAIR_COUNT; i++) {
        packed_data.range(45+i*ipFixedArraySt::_bitWidth+ipFixedArraySt::_bitWidth-1, 45+i*ipFixedArraySt::_bitWidth) = testRefPack(x.arrays[i]);
    }
    packed_data.range(149+ipFixedSignedSt::_bitWidth-1, 149) = testRefPack(x.signedFields);
    packed_data.range(170+ipFixedHeaderSt::_bitWidth-1, 170) = testRefPack(x.header);
    return packed_data;
}
inline void testRefUnpack(ipFixedNestedSt &x, const sc_bv<ipFixedNestedSt::_bitWidth> &packed_data)
{
    x.wideValue = (ipWide37T) packed_data.range(0+37-1, 0).to_uint64();
    testRefUnpack(x.log2Fields, packed_data.range(37+ipFixedLog2St::_bitWidth-1, 37));
    for(unsigned int i=0; i<IP_FIXED_PAIR_COUNT; i++) {
        testRefUnpack(x.arrays[i], packed_data.range(45+i*ipFixedArraySt::_bitWidth+ipFixedArraySt::_bitWidth-1, 45+i*ipFixedArraySt::_bitWidth));
    }
    testRefUnpack(x.signedFields, packed_data.range(149+ipFixedSignedSt::_bitWidth-1, 149));
    testRefUnpack(x.header, packed_data.range(170+ipFixedHeaderSt::_bitWidth-1, 170));
}
template<uint32_t IP_DATA_WIDTH> inline sc_bv<ipParamNestedSt_v<IP_DATA_WIDTH>::_bitWidth> testRefPack(const ipParamNestedSt_v<IP_DATA_WIDTH> &x)
{
    sc_bv<ipParamNestedSt_v<IP_DATA_WIDTH>::_bitWidth> packed_data;
    uint16_t _pos{0};
    for(unsigned int i=0; i<IP_FIXED_PAIR_COUNT; i++) {
        packed_data.range(_pos+ipDataSt_v<IP_DATA_WIDTH>::_bitWidth-1, _pos) = testRefPack(x.payloads[i]);
        _pos += ipDataSt_v<IP_DATA_WIDTH>::_bitWidth;
    }
    packed_data.range(_pos+ipCfgSt_v<IP_DATA_WIDTH>::_bitWidth-1, _pos) = testRefPack(x.cfg);
    _pos += ipCfgSt_v<IP_DATA_WIDTH>::_bitWidth;
    return packed_data;
}
template<uint32_t IP_DATA_WIDTH> inline void testRefUnpack(ipParamNestedSt_v<IP_DATA_WIDTH> &x, const sc_bv<ipParamNestedSt_v<IP_DATA_WIDTH>::_bitWidth> &packed_data)
{
    uint16_t _pos{0};
    for(unsigned int i=0; i<IP_FIXED_PAIR_COUNT; i++) {
        testRefUnpack(x.payloads[i], packed_data.range(_pos+ipDataSt_v<IP_DATA_WIDTH>::_bitWidth-1, _pos));
        _pos += ipDataSt_v<IP_DATA_WIDTH>::_bitWidth;
    }
    testRefUnpack(x.cfg, packed_data.range(_pos+ipCfgSt_v<IP_DATA_WIDTH>::_bitWidth-1, _pos));
    _pos += ipCfgSt_v<IP_DATA_WIDTH>::_bitWidth;
}
template<uint32_t IP_MEM_DEPTH> inline sc_bv<ipSignedParamSt_v<IP_MEM_DEPTH>::_bitWidth> testRefPack(const ipSignedParamSt_v<IP_MEM_DEPTH> &x)
{
    sc_bv<ipSignedParamSt_v<IP_MEM_DEPTH>::_bitWidth> packed_data;
    uint16_t _pos{0};
    packed_data.range(_pos+clog2(IP_MEM_DEPTH)-1, _pos) = x.index;
    _pos += clog2(IP_MEM_DEPTH);
    packed_data.range(_pos+IP_MEM_DEPTH-1, _pos) = x.offset;
    _pos += IP_MEM_DEPTH;
    return packed_data;
}
template<uint32_t IP_MEM_DEPTH> inline void testRefUnpack(ipSignedParamSt_v<IP_MEM_DEPTH> &x, const sc_bv<ipSignedParamSt_v<IP_MEM_DEPTH>::_bitWidth> &packed_data)
{
    uint16_t _pos{0};
    x.index = (ipMemAddrT_v<IP_MEM_DEPTH>) packed_data.range(_pos+clog2(IP_MEM_DEPTH)-1, _pos).to_uint64();
    _pos += clog2(IP_MEM_DEPTH);
    x.offset = (ipSignedParamT_v<IP_MEM_DEPTH>) packed_data.range(_pos+IP_MEM_DEPTH-1, _pos).to_uint64();
    // Sign extension for signed type
    if (x.offset & (1ULL << (IP_MEM_DEPTH - 1))) {
        x.offset = (ipSignedParamT_v<IP_MEM_DEPTH>)(x.offset | ~(~0ULL >> (64 - (IP_MEM_DEPTH))));
    }
    _pos += IP_MEM_DEPTH;
}
template<uint32_t IP_DATA_WIDTH> inline sc_bv<ipParamBelowArraySt_v<IP_DATA_WIDTH>::_bitWidth> testRefPack(const ipParamBelowArraySt_v<IP_DATA_WIDTH> &x)
{
    sc_bv<ipParamBelowArraySt_v<IP_DATA_WIDTH>::_bitWidth> packed_data;
    uint16_t _pos{0};
    if (IP_DATA_WIDTH > 0) {
        uint16_t _bits = std::min((uint16_t)64, (uint16_t)(IP_DATA_WIDTH - 0));
        packed_data.range(_pos + 0 + _bits - 1, _pos + 0) = x.data.word[0];
    }
    if (IP_DATA_WIDTH > 64) {
        uint16_t _bits = std::min((uint16_t)64, (uint16_t)(IP_DATA_WIDTH - 64));
        packed_data.range(_pos + 64 + _bits - 1, _pos + 64) = x.data.word[1];
    }
    _pos += IP_DATA_WIDTH;
    for(unsigned int i=0; i<IP_FIXED_NIBBLE_COUNT; i++) {
        packed_data.range(_pos+4-1, _pos) = x.nibbles[i];
        _pos += 4;
    }
    return packed_data;
}
template<uint32_t IP_DATA_WIDTH> inline void testRefUnpack(ipParamBelowArraySt_v<IP_DATA_WIDTH> &x, const sc_bv<ipParamBelowArraySt_v<IP_DATA_WIDTH>::_bitWidth> &packed_data)
{
    uint16_t _pos{0};
    memset((uint64_t *)&x.data, 0, sizeof(x.data));
    if (IP_DATA_WIDTH > 0) {
        uint16_t _bits = std::min((uint16_t)64, (uint16_t)(IP_DATA_WIDTH - 0));
        x.data.word[0] = (uint64_t) packed_data.range(_pos + 0 + _bits - 1, _pos + 0).to_uint64();
    }
    if (IP_DATA_WIDTH > 64) {
        uint16_t _bits = std::min((uint16_t)64, (uint16_t)(IP_DATA_WIDTH - 64));
        x.data.word[1] = (uint64_t) packed_data.range(_pos + 64 + _bits - 1, _pos + 64).to_uint64();
    }
    _pos += IP_DATA_WIDTH;
    for(unsigned int i=0; i<IP_FIXED_NIBBLE_COUNT; i++) {
        x.nibbles[i] = (ipNibbleT) packed_data.range(_pos+4-1, _pos).to_uint64();
        _pos += 4;
    }
}
inline sc_bv<ipRegAddrSt::_bitWidth> testRefPack(const ipRegAddrSt &x)
{
    sc_bv<ipRegAddrSt::_bitWidth> packed_data;
    packed_data.range(0+IP_REG_ADDR_WIDTH-1, 0) = x.address;
    return packed_data;
}
inline void testRefUnpack(ipRegAddrSt &x, const sc_bv<ipRegAddrSt::_bitWidth> &packed_data)
{
    x.address = (ipRegAddrT) packed_data.range(0+IP_REG_ADDR_WIDTH-1, 0).to_uint64();
}
inline sc_bv<ipRegDataSt::_bitWidth> testRefPack(const ipRegDataSt &x)
{
    sc_bv<ipRegDataSt::_bitWidth> packed_data;
    packed_data.range(0+IP_REG_DATA_WIDTH-1, 0) = x.data;
    return packed_data;
}
inline void testRefUnpack(ipRegDataSt &x, const sc_bv<ipRegDataSt::_bitWidth> &packed_data)
{
    x.data = (ipRegDataT) packed_data.range(0+IP_REG_DATA_WIDTH-1, 0).to_uint64();
}
} // namespace ip_ns
export namespace ip_test_ns {
class test_ip_structs {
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
} // namespace ip_test_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsCPP
export namespace ip_test_ns {
using namespace ip_ns;
struct ipTestConfigDefault {
    static constexpr uint32_t IP_DATA_WIDTH = 70;
    static constexpr uint32_t IP_MEM_DEPTH = 16;
    static constexpr uint32_t IP_NONCONST_DEPTH = 24;
};
struct ipTestConfigMid {
    static constexpr uint32_t IP_DATA_WIDTH = 64;
    static constexpr uint32_t IP_MEM_DEPTH = 16;
    static constexpr uint32_t IP_NONCONST_DEPTH = 12;
};
struct ipTestConfigMax {
    static constexpr uint32_t IP_DATA_WIDTH = 128;
    static constexpr uint32_t IP_MEM_DEPTH = 32;
    static constexpr uint32_t IP_NONCONST_DEPTH = 24;
};
std::string test_ip_structs::name(void) { return "test_ip_structs"; }
void test_ip_structs::test(void) {
    std::vector<uint8_t> patterns{0x6a, 0xa6};
    std::vector<uint8_t> signedPatterns{0x00, 0x6a, 0xa6, 0x77, 0x88, 0x55, 0xAA, 0xFF};
    cout << "Running " << name() << endl;
    roundTrip<ipDataSt<ipTestConfigDefault>>("ipDataSt", patterns);
    roundTrip<ipDataSt<ipTestConfigMid>>("ipDataSt", patterns);
    roundTrip<ipDataSt<ipTestConfigMax>>("ipDataSt", patterns);
    roundTrip<ipCfgSt<ipTestConfigDefault>>("ipCfgSt", patterns);
    roundTrip<ipCfgSt<ipTestConfigMid>>("ipCfgSt", patterns);
    roundTrip<ipCfgSt<ipTestConfigMax>>("ipCfgSt", patterns);
    roundTrip<ipMemSt<ipTestConfigDefault>>("ipMemSt", patterns);
    roundTrip<ipMemSt<ipTestConfigMid>>("ipMemSt", patterns);
    roundTrip<ipMemSt<ipTestConfigMax>>("ipMemSt", patterns);
    roundTrip<ipMemAddrSt<ipTestConfigDefault>>("ipMemAddrSt", patterns);
    roundTrip<ipMemAddrSt<ipTestConfigMid>>("ipMemAddrSt", patterns);
    roundTrip<ipMemAddrSt<ipTestConfigMax>>("ipMemAddrSt", patterns);
    roundTrip<ipBurstSt<ipTestConfigDefault>>("ipBurstSt", patterns);
    roundTrip<ipBurstSt<ipTestConfigMid>>("ipBurstSt", patterns);
    roundTrip<ipBurstSt<ipTestConfigMax>>("ipBurstSt", patterns);
    roundTrip<ipDerivedMemAddrSt<ipTestConfigDefault>>("ipDerivedMemAddrSt", patterns);
    roundTrip<ipDerivedMemAddrSt<ipTestConfigMid>>("ipDerivedMemAddrSt", patterns);
    roundTrip<ipDerivedMemAddrSt<ipTestConfigMax>>("ipDerivedMemAddrSt", patterns);
    roundTrip<ipFixedSt>("ipFixedSt", patterns);
    roundTrip<ipFixedAddrSt>("ipFixedAddrSt", patterns);
    roundTrip<ipFixedHeaderSt>("ipFixedHeaderSt", patterns);
    roundTrip<ipFixedSignedSt>("ipFixedSignedSt", signedPatterns);
    roundTrip<ipFixedArraySt>("ipFixedArraySt", patterns);
    roundTrip<ipFixedLog2St>("ipFixedLog2St", patterns);
    roundTrip<ipFixedNestedSt>("ipFixedNestedSt", signedPatterns);
    roundTrip<ipParamNestedSt<ipTestConfigDefault>>("ipParamNestedSt", patterns);
    roundTrip<ipParamNestedSt<ipTestConfigMid>>("ipParamNestedSt", patterns);
    roundTrip<ipParamNestedSt<ipTestConfigMax>>("ipParamNestedSt", patterns);
    roundTrip<ipSignedParamSt<ipTestConfigDefault>>("ipSignedParamSt", signedPatterns);
    roundTrip<ipSignedParamSt<ipTestConfigMid>>("ipSignedParamSt", signedPatterns);
    roundTrip<ipSignedParamSt<ipTestConfigMax>>("ipSignedParamSt", signedPatterns);
    roundTrip<ipParamBelowArraySt<ipTestConfigDefault>>("ipParamBelowArraySt", patterns);
    roundTrip<ipParamBelowArraySt<ipTestConfigMid>>("ipParamBelowArraySt", patterns);
    roundTrip<ipParamBelowArraySt<ipTestConfigMax>>("ipParamBelowArraySt", patterns);
    roundTrip<ipRegAddrSt>("ipRegAddrSt", patterns);
    roundTrip<ipRegDataSt>("ipRegDataSt", patterns);
}
} // namespace ip_test_ns

// GENERATED_CODE_END
