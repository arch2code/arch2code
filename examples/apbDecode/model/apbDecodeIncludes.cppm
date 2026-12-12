
// GENERATED_CODE_PARAM --project=apbDecode --context=apbDecode.yaml --mode=module
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_BEGIN --template=moduleScaffold --section=moduleHeader
module;
#include "systemc.h"
#include "logging.h"
#include <algorithm>
#include "bitTwiddling.h"
#include "q_assert.h"

export module apbDecode;
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=headers

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=constants
export namespace apbDecode_ns {
//constants
inline constexpr uint32_t ASIZE = 29;  // The size of A
inline constexpr uint32_t DWORD = 32;  // size of a double word
inline constexpr uint32_t REGARR_N = 4;  // Number of elements of the rwArr and roArr register arrays
inline constexpr uint32_t ROARR_BIAS = 4096;  // Added to each roArr element blockA derives from rwArr
inline constexpr uint32_t MEMORYA_WORDS = 19;  // Address wordlines for memory A
inline constexpr uint32_t MEMORYA_WORDS_LOG2 = 5;  // Address wordlines for memory A log2
inline constexpr uint32_t MEMORYA_WIDTH = 63;  // Bit width of content for memory A, more than 32, less than 64
inline constexpr uint32_t MEMORYB_WORDS = 21;  // Address wordlines for memory B
inline constexpr uint32_t MEMORYB_WORDS_LOG2 = 5;  // Address wordlines for memory B log2

} // namespace apbDecode_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=types
export namespace apbDecode_ns {
// types
typedef uint64_t thirtySevenBitT; // [37] Used as a thirty seven bit register structure
typedef uint32_t aSizeT; // [29] type of width ASIZE
typedef uint32_t apbAddrT; // [32] for addressing register via APB
typedef uint32_t apbDataT; // [32] for the data sent or received via APB
typedef uint8_t aAddrBitsT; // [5] size of memory A address in bits
typedef uint64_t aDataBitsT; // [63] size of memory A data in bits
typedef uint8_t bAddrBitsT; // [5] size of memory B address in bits
typedef uint8_t u3T; // [3] three bit integral type
typedef uint8_t u4T; // [4] four bit integral type
typedef uint8_t u8T; // [8] Byte integral type
typedef uint16_t u16T; // [16] sixteen bit integral type
typedef uint32_t u32T; // [32] thirty two bit integral type
typedef uint64_t u64T; // [64] sixty four bit integral type

} // namespace apbDecode_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=enums
export namespace apbDecode_ns {
// enums
enum  addr_id_top {          //Generated type for addressing top instances
    ADDR_ID_TOP_UBLOCKA=0,   // uBlockA instance address
    ADDR_ID_TOP_UBLOCKB=1 }; // uBlockB instance address
inline const char* addr_id_top_prt( addr_id_top val )
{
    switch( val )
    {
        case ADDR_ID_TOP_UBLOCKA: return( "ADDR_ID_TOP_UBLOCKA" );
        case ADDR_ID_TOP_UBLOCKB: return( "ADDR_ID_TOP_UBLOCKB" );
    }
    return("!!!BADENUM!!!");
}

} // namespace apbDecode_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures
export namespace apbDecode_ns {
// structures
struct aRegSt {
    thirtySevenBitT a; //

    aRegSt() {}

    static constexpr uint16_t _bitWidth = 37;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    inline bool operator == (const aRegSt & rhs) const {
        bool ret = true;
        ret = ret && (a == rhs.a);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const aRegSt & v, const std::string & NAME ) {
        sc_trace(tf,v.a, NAME + ".a");
    }
    inline friend ostream& operator << ( ostream& os,  aRegSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("a:0x{:010x}",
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
        a = (thirtySevenBitT)((_src) & ((1ULL << 37) - 1));
    }
    // register functions
    inline int _size(void) {return( (_bitWidth + 7) >> 4 ); }
    uint64_t _getValue(void)
    {
        uint64_t ret =
        (( a & ((1ULL<<37)-1) ) << 0);
        return( ret );
    }
    void _setValue(uint64_t packedValue)
    {
        a = ( thirtySevenBitT ) (( packedValue >> 0 ) & (( (uint64_t)1 << 37 ) - 1)) ;
        }
    inline sc_bv<aRegSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<aRegSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "aRegSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<aRegSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit aRegSt(const sc_bv<aRegSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit aRegSt(
        thirtySevenBitT a_) :
        a(a_)
    {}
    explicit aRegSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }

};
struct un0BRegSt {
    u16T fb; //[15:0] - bytes 0-1
    u8T fa; //[23:16] - byte 2

    un0BRegSt() {}

    static constexpr uint16_t _bitWidth = 16 + 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    inline bool operator == (const un0BRegSt & rhs) const {
        bool ret = true;
        ret = ret && (fa == rhs.fa);
        ret = ret && (fb == rhs.fb);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const un0BRegSt & v, const std::string & NAME ) {
        sc_trace(tf,v.fa, NAME + ".fa");
        sc_trace(tf,v.fb, NAME + ".fb");
    }
    inline friend ostream& operator << ( ostream& os,  un0BRegSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("fa:0x{:02x} fb:0x{:04x}",
           (uint64_t) fa,
           (uint64_t) fb
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = fb;
        _ret |= (uint32_t)fa << (16 & 31);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        fb = (u16T)((_src >> (_pos & 31)) & ((1ULL << 16) - 1));
        _pos += 16;
        fa = (u8T)((_src >> (_pos & 31)) & ((1ULL << 8) - 1));
    }
    // register functions
    inline int _size(void) {return( (_bitWidth + 7) >> 4 ); }
    uint64_t _getValue(void)
    {
        uint64_t ret =
        (( fa & ((1ULL<<8)-1) ) << 16)
 +
        (( fb & ((1ULL<<16)-1) ) << 0);
        return( ret );
    }
    void _setValue(uint64_t packedValue)
    {
        fa = ( u8T ) (( packedValue >> 16 ) & (( (uint64_t)1 << 8 ) - 1)) ;
        fb = ( u16T ) (( packedValue >> 0 ) & (( (uint64_t)1 << 16 ) - 1)) ;
        }
    inline sc_bv<un0BRegSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<un0BRegSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "un0BRegSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<un0BRegSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit un0BRegSt(const sc_bv<un0BRegSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit un0BRegSt(
        u16T fb_,
        u8T fa_) :
        fb(fb_),
        fa(fa_)
    {}
    explicit un0BRegSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }

};
struct un0ARegSt {
    u8T fc; //[7:0] - byte 0
    u32T fb; //[39:8] - bytes 1-4
    u8T fa; //[47:40] - byte 5

    un0ARegSt() {}

    static constexpr uint16_t _bitWidth = 8 + 32 + 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    inline bool operator == (const un0ARegSt & rhs) const {
        bool ret = true;
        ret = ret && (fa == rhs.fa);
        ret = ret && (fb == rhs.fb);
        ret = ret && (fc == rhs.fc);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const un0ARegSt & v, const std::string & NAME ) {
        sc_trace(tf,v.fa, NAME + ".fa");
        sc_trace(tf,v.fb, NAME + ".fb");
        sc_trace(tf,v.fc, NAME + ".fc");
    }
    inline friend ostream& operator << ( ostream& os,  un0ARegSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("fa:0x{:02x} fb:0x{:08x} fc:0x{:02x}",
           (uint64_t) fa,
           (uint64_t) fb,
           (uint64_t) fc
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = fc;
        _ret |= (uint64_t)fb << (8 & 63);
        _ret |= (uint64_t)fa << (40 & 63);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        fc = (u8T)((_src >> (_pos & 63)) & ((1ULL << 8) - 1));
        _pos += 8;
        fb = (u32T)((_src >> (_pos & 63)) & ((1ULL << 32) - 1));
        _pos += 32;
        fa = (u8T)((_src >> (_pos & 63)) & ((1ULL << 8) - 1));
    }
    // register functions
    inline int _size(void) {return( (_bitWidth + 7) >> 4 ); }
    uint64_t _getValue(void)
    {
        uint64_t ret =
        (( fa & ((1ULL<<8)-1) ) << 40)
 +
        (( fb & ((1ULL<<32)-1) ) << 8)
 +
        (( fc & ((1ULL<<8)-1) ) << 0);
        return( ret );
    }
    void _setValue(uint64_t packedValue)
    {
        fa = ( u8T ) (( packedValue >> 40 ) & (( (uint64_t)1 << 8 ) - 1)) ;
        fb = ( u32T ) (( packedValue >> 8 ) & (( (uint64_t)1 << 32 ) - 1)) ;
        fc = ( u8T ) (( packedValue >> 0 ) & (( (uint64_t)1 << 8 ) - 1)) ;
        }
    inline sc_bv<un0ARegSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<un0ARegSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "un0ARegSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<un0ARegSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit un0ARegSt(const sc_bv<un0ARegSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit un0ARegSt(
        u8T fc_,
        u32T fb_,
        u8T fa_) :
        fc(fc_),
        fb(fb_),
        fa(fa_)
    {}
    explicit un0ARegSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }

};
struct un0ExtRegSt {
    u8T fc; //[7:0] - byte 0
    u16T fb; //[23:8] - bytes 1-2
    u8T fa; //[31:24] - byte 3

    un0ExtRegSt() {}

    static constexpr uint16_t _bitWidth = 8 + 16 + 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    inline bool operator == (const un0ExtRegSt & rhs) const {
        bool ret = true;
        ret = ret && (fa == rhs.fa);
        ret = ret && (fb == rhs.fb);
        ret = ret && (fc == rhs.fc);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const un0ExtRegSt & v, const std::string & NAME ) {
        sc_trace(tf,v.fa, NAME + ".fa");
        sc_trace(tf,v.fb, NAME + ".fb");
        sc_trace(tf,v.fc, NAME + ".fc");
    }
    inline friend ostream& operator << ( ostream& os,  un0ExtRegSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("fa:0x{:02x} fb:0x{:04x} fc:0x{:02x}",
           (uint64_t) fa,
           (uint64_t) fb,
           (uint64_t) fc
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = fc;
        _ret |= (uint32_t)fb << (8 & 31);
        _ret |= (uint32_t)fa << (24 & 31);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        fc = (u8T)((_src >> (_pos & 31)) & ((1ULL << 8) - 1));
        _pos += 8;
        fb = (u16T)((_src >> (_pos & 31)) & ((1ULL << 16) - 1));
        _pos += 16;
        fa = (u8T)((_src >> (_pos & 31)) & ((1ULL << 8) - 1));
    }
    // register functions
    inline int _size(void) {return( (_bitWidth + 7) >> 4 ); }
    uint64_t _getValue(void)
    {
        uint64_t ret =
        (( fa & ((1ULL<<8)-1) ) << 24)
 +
        (( fb & ((1ULL<<16)-1) ) << 8)
 +
        (( fc & ((1ULL<<8)-1) ) << 0);
        return( ret );
    }
    void _setValue(uint64_t packedValue)
    {
        fa = ( u8T ) (( packedValue >> 24 ) & (( (uint64_t)1 << 8 ) - 1)) ;
        fb = ( u16T ) (( packedValue >> 8 ) & (( (uint64_t)1 << 16 ) - 1)) ;
        fc = ( u8T ) (( packedValue >> 0 ) & (( (uint64_t)1 << 8 ) - 1)) ;
        }
    inline sc_bv<un0ExtRegSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<un0ExtRegSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "un0ExtRegSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<un0ExtRegSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit un0ExtRegSt(const sc_bv<un0ExtRegSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit un0ExtRegSt(
        u8T fc_,
        u16T fb_,
        u8T fa_) :
        fc(fc_),
        fb(fb_),
        fa(fa_)
    {}
    explicit un0ExtRegSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }

};
struct aSizeRegSt {
    aSizeT index; //

    aSizeRegSt() {}

    static constexpr uint16_t _bitWidth = ASIZE;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    inline bool operator == (const aSizeRegSt & rhs) const {
        bool ret = true;
        ret = ret && (index == rhs.index);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const aSizeRegSt & v, const std::string & NAME ) {
        sc_trace(tf,v.index, NAME + ".index");
    }
    inline friend ostream& operator << ( ostream& os,  aSizeRegSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("index:0x{:08x}",
           (uint64_t) index
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = index;
    }
    inline void unpack(const _packedSt &_src)
    {
        index = (aSizeT)((_src) & ((1ULL << 29) - 1));
    }
    // register functions
    inline int _size(void) {return( (_bitWidth + 7) >> 4 ); }
    uint64_t _getValue(void)
    {
        uint64_t ret =
        (( index & ((1ULL<<ASIZE)-1) ) << 0);
        return( ret );
    }
    void _setValue(uint64_t packedValue)
    {
        index = ( aSizeT ) (( packedValue >> 0 ) & (( (uint64_t)1 << ASIZE ) - 1)) ;
        }
    inline sc_bv<aSizeRegSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<aSizeRegSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "aSizeRegSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<aSizeRegSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit aSizeRegSt(const sc_bv<aSizeRegSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit aSizeRegSt(
        aSizeT index_) :
        index(index_)
    {}
    explicit aSizeRegSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }

};
struct arrRegSt {
    u16T d; //Register array element payload

    arrRegSt() {}

    static constexpr uint16_t _bitWidth = 16;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint16_t _packedSt;
    inline bool operator == (const arrRegSt & rhs) const {
        bool ret = true;
        ret = ret && (d == rhs.d);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const arrRegSt & v, const std::string & NAME ) {
        sc_trace(tf,v.d, NAME + ".d");
    }
    inline friend ostream& operator << ( ostream& os,  arrRegSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("d:0x{:04x}",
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
        d = (u16T)((_src));
    }
    // register functions
    inline int _size(void) {return( (_bitWidth + 7) >> 4 ); }
    uint64_t _getValue(void)
    {
        uint64_t ret =
        (( d & ((1ULL<<16)-1) ) << 0);
        return( ret );
    }
    void _setValue(uint64_t packedValue)
    {
        d = ( u16T ) (( packedValue >> 0 ) & (( (uint64_t)1 << 16 ) - 1)) ;
        }
    inline sc_bv<arrRegSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<arrRegSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "arrRegSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<arrRegSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit arrRegSt(const sc_bv<arrRegSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit arrRegSt(
        u16T d_) :
        d(d_)
    {}
    explicit arrRegSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }

};
struct alignRegSt {
    u3T lo; //Low bits
    uint8_t reserved0; //Reserved
    u8T mid; //Middle byte
    u4T tag; //Tag nibble
    uint8_t reserved1; //Reserved
    u8T hi; //High byte

    alignRegSt() {}

    static constexpr uint16_t _bitWidth = 3 + 5 + 8 + 4 + 4 + 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    inline bool operator == (const alignRegSt & rhs) const {
        bool ret = true;
        ret = ret && (hi == rhs.hi);
        ret = ret && (reserved1 == rhs.reserved1);
        ret = ret && (tag == rhs.tag);
        ret = ret && (mid == rhs.mid);
        ret = ret && (reserved0 == rhs.reserved0);
        ret = ret && (lo == rhs.lo);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const alignRegSt & v, const std::string & NAME ) {
        sc_trace(tf,v.hi, NAME + ".hi");
        sc_trace(tf,v.reserved1, NAME + ".reserved1");
        sc_trace(tf,v.tag, NAME + ".tag");
        sc_trace(tf,v.mid, NAME + ".mid");
        sc_trace(tf,v.reserved0, NAME + ".reserved0");
        sc_trace(tf,v.lo, NAME + ".lo");
    }
    inline friend ostream& operator << ( ostream& os,  alignRegSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("hi:0x{:02x} reserved1:0x{:01x} tag:0x{:01x} mid:0x{:02x} reserved0:0x{:02x} lo:0x{:01x}",
           (uint64_t) hi,
           (uint64_t) reserved1,
           (uint64_t) tag,
           (uint64_t) mid,
           (uint64_t) reserved0,
           (uint64_t) lo
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = lo;
        _ret |= (uint32_t)reserved0 << (3 & 31);
        _ret |= (uint32_t)mid << (8 & 31);
        _ret |= (uint32_t)tag << (16 & 31);
        _ret |= (uint32_t)reserved1 << (20 & 31);
        _ret |= (uint32_t)hi << (24 & 31);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        lo = (u3T)((_src >> (_pos & 31)) & ((1ULL << 3) - 1));
        _pos += 3;
        reserved0 = (uint8_t)((_src >> (_pos & 31)) & ((1ULL << 5) - 1));
        _pos += 5;
        mid = (u8T)((_src >> (_pos & 31)) & ((1ULL << 8) - 1));
        _pos += 8;
        tag = (u4T)((_src >> (_pos & 31)) & ((1ULL << 4) - 1));
        _pos += 4;
        reserved1 = (uint8_t)((_src >> (_pos & 31)) & ((1ULL << 4) - 1));
        _pos += 4;
        hi = (u8T)((_src >> (_pos & 31)) & ((1ULL << 8) - 1));
    }
    // register functions
    inline int _size(void) {return( (_bitWidth + 7) >> 4 ); }
    uint64_t _getValue(void)
    {
        uint64_t ret =
        (( hi & ((1ULL<<8)-1) ) << 24)
 +
        (( reserved1 & ((1ULL<<4)-1) ) << 20)
 +
        (( tag & ((1ULL<<4)-1) ) << 16)
 +
        (( mid & ((1ULL<<8)-1) ) << 8)
 +
        (( reserved0 & ((1ULL<<5)-1) ) << 3)
 +
        (( lo & ((1ULL<<3)-1) ) << 0);
        return( ret );
    }
    void _setValue(uint64_t packedValue)
    {
        hi = ( u8T ) (( packedValue >> 24 ) & (( (uint64_t)1 << 8 ) - 1)) ;
        reserved1 = ( uint8_t ) (( packedValue >> 20 ) & (( (uint64_t)1 << 4 ) - 1)) ;
        tag = ( u4T ) (( packedValue >> 16 ) & (( (uint64_t)1 << 4 ) - 1)) ;
        mid = ( u8T ) (( packedValue >> 8 ) & (( (uint64_t)1 << 8 ) - 1)) ;
        reserved0 = ( uint8_t ) (( packedValue >> 3 ) & (( (uint64_t)1 << 5 ) - 1)) ;
        lo = ( u3T ) (( packedValue >> 0 ) & (( (uint64_t)1 << 3 ) - 1)) ;
        }
    inline sc_bv<alignRegSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<alignRegSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "alignRegSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<alignRegSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit alignRegSt(const sc_bv<alignRegSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit alignRegSt(
        u3T lo_,
        uint8_t reserved0_,
        u8T mid_,
        u4T tag_,
        uint8_t reserved1_,
        u8T hi_) :
        lo(lo_),
        reserved0(reserved0_),
        mid(mid_),
        tag(tag_),
        reserved1(reserved1_),
        hi(hi_)
    {}
    explicit alignRegSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }

};
struct onceSt {
    u16T lo; //[15:0] - word 0
    u16T mid; //[31:16] - word 0
    u16T hi; //[47:32] - word 1

    onceSt() {}

    static constexpr uint16_t _bitWidth = 16 + 16 + 16;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    inline bool operator == (const onceSt & rhs) const {
        bool ret = true;
        ret = ret && (hi == rhs.hi);
        ret = ret && (mid == rhs.mid);
        ret = ret && (lo == rhs.lo);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const onceSt & v, const std::string & NAME ) {
        sc_trace(tf,v.hi, NAME + ".hi");
        sc_trace(tf,v.mid, NAME + ".mid");
        sc_trace(tf,v.lo, NAME + ".lo");
    }
    inline friend ostream& operator << ( ostream& os,  onceSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("hi:0x{:04x} mid:0x{:04x} lo:0x{:04x}",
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
        _ret = lo;
        _ret |= (uint64_t)mid << (16 & 63);
        _ret |= (uint64_t)hi << (32 & 63);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        lo = (u16T)((_src >> (_pos & 63)) & ((1ULL << 16) - 1));
        _pos += 16;
        mid = (u16T)((_src >> (_pos & 63)) & ((1ULL << 16) - 1));
        _pos += 16;
        hi = (u16T)((_src >> (_pos & 63)) & ((1ULL << 16) - 1));
    }
    // register functions
    inline int _size(void) {return( (_bitWidth + 7) >> 4 ); }
    uint64_t _getValue(void)
    {
        uint64_t ret =
        (( hi & ((1ULL<<16)-1) ) << 32)
 +
        (( mid & ((1ULL<<16)-1) ) << 16)
 +
        (( lo & ((1ULL<<16)-1) ) << 0);
        return( ret );
    }
    void _setValue(uint64_t packedValue)
    {
        hi = ( u16T ) (( packedValue >> 32 ) & (( (uint64_t)1 << 16 ) - 1)) ;
        mid = ( u16T ) (( packedValue >> 16 ) & (( (uint64_t)1 << 16 ) - 1)) ;
        lo = ( u16T ) (( packedValue >> 0 ) & (( (uint64_t)1 << 16 ) - 1)) ;
        }
    inline sc_bv<onceSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<onceSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "onceSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<onceSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit onceSt(const sc_bv<onceSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit onceSt(
        u16T lo_,
        u16T mid_,
        u16T hi_) :
        lo(lo_),
        mid(mid_),
        hi(hi_)
    {}
    explicit onceSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }

};
struct rsvdRegSt {
    u4T lo; //Copy of rwAlign tag
    uint8_t rsvd; //Reserved
    u8T hi; //Copy of rwAlign mid

    rsvdRegSt() {}

    static constexpr uint16_t _bitWidth = 4 + 4 + 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint16_t _packedSt;
    inline bool operator == (const rsvdRegSt & rhs) const {
        bool ret = true;
        ret = ret && (hi == rhs.hi);
        ret = ret && (rsvd == rhs.rsvd);
        ret = ret && (lo == rhs.lo);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const rsvdRegSt & v, const std::string & NAME ) {
        sc_trace(tf,v.hi, NAME + ".hi");
        sc_trace(tf,v.rsvd, NAME + ".rsvd");
        sc_trace(tf,v.lo, NAME + ".lo");
    }
    inline friend ostream& operator << ( ostream& os,  rsvdRegSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("hi:0x{:02x} rsvd:0x{:01x} lo:0x{:01x}",
           (uint64_t) hi,
           (uint64_t) rsvd,
           (uint64_t) lo
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = lo;
        _ret |= (uint16_t)rsvd << (4 & 15);
        _ret |= (uint16_t)hi << (8 & 15);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        lo = (u4T)((_src >> (_pos & 15)) & ((1ULL << 4) - 1));
        _pos += 4;
        rsvd = (uint8_t)((_src >> (_pos & 15)) & ((1ULL << 4) - 1));
        _pos += 4;
        hi = (u8T)((_src >> (_pos & 15)) & ((1ULL << 8) - 1));
    }
    // register functions
    inline int _size(void) {return( (_bitWidth + 7) >> 4 ); }
    uint64_t _getValue(void)
    {
        uint64_t ret =
        (( hi & ((1ULL<<8)-1) ) << 8)
 +
        (( rsvd & ((1ULL<<4)-1) ) << 4)
 +
        (( lo & ((1ULL<<4)-1) ) << 0);
        return( ret );
    }
    void _setValue(uint64_t packedValue)
    {
        hi = ( u8T ) (( packedValue >> 8 ) & (( (uint64_t)1 << 8 ) - 1)) ;
        rsvd = ( uint8_t ) (( packedValue >> 4 ) & (( (uint64_t)1 << 4 ) - 1)) ;
        lo = ( u4T ) (( packedValue >> 0 ) & (( (uint64_t)1 << 4 ) - 1)) ;
        }
    inline sc_bv<rsvdRegSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<rsvdRegSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "rsvdRegSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<rsvdRegSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit rsvdRegSt(const sc_bv<rsvdRegSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit rsvdRegSt(
        u4T lo_,
        uint8_t rsvd_,
        u8T hi_) :
        lo(lo_),
        rsvd(rsvd_),
        hi(hi_)
    {}
    explicit rsvdRegSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }

};
struct apbAddrSt {
    apbAddrT address; //

    apbAddrSt() {}

    static constexpr uint16_t _bitWidth = DWORD;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    inline bool operator == (const apbAddrSt & rhs) const {
        bool ret = true;
        ret = ret && (address == rhs.address);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const apbAddrSt & v, const std::string & NAME ) {
        sc_trace(tf,v.address, NAME + ".address");
    }
    inline friend ostream& operator << ( ostream& os,  apbAddrSt const & v ) {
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
    inline apbAddrT _getAddress(void) const { return( address); }
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = address;
    }
    inline void unpack(const _packedSt &_src)
    {
        address = (apbAddrT)((_src));
    }
    inline sc_bv<apbAddrSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<apbAddrSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "apbAddrSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<apbAddrSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit apbAddrSt(const sc_bv<apbAddrSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit apbAddrSt(
        apbAddrT address_) :
        address(address_)
    {}
    explicit apbAddrSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }

};
struct apbDataSt {
    apbDataT data; //

    apbDataSt() {}

    static constexpr uint16_t _bitWidth = DWORD;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    inline bool operator == (const apbDataSt & rhs) const {
        bool ret = true;
        ret = ret && (data == rhs.data);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const apbDataSt & v, const std::string & NAME ) {
        sc_trace(tf,v.data, NAME + ".data");
    }
    inline friend ostream& operator << ( ostream& os,  apbDataSt const & v ) {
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
    inline apbDataT _getData(void) { return( data); }
    inline void _setData(apbDataT value) { data = value; }
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = data;
    }
    inline void unpack(const _packedSt &_src)
    {
        data = (apbDataT)((_src));
    }
    inline sc_bv<apbDataSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<apbDataSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "apbDataSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<apbDataSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit apbDataSt(const sc_bv<apbDataSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit apbDataSt(
        apbDataT data_) :
        data(data_)
    {}
    explicit apbDataSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }

};
struct aMemAddrSt {
    aAddrBitsT address; //

    aMemAddrSt() {}

    static constexpr uint16_t _bitWidth = MEMORYA_WORDS_LOG2;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    inline bool operator == (const aMemAddrSt & rhs) const {
        bool ret = true;
        ret = ret && (address == rhs.address);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const aMemAddrSt & v, const std::string & NAME ) {
        sc_trace(tf,v.address, NAME + ".address");
    }
    inline friend ostream& operator << ( ostream& os,  aMemAddrSt const & v ) {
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
        _ret = address;
    }
    inline void unpack(const _packedSt &_src)
    {
        address = (aAddrBitsT)((_src) & ((1ULL << 5) - 1));
    }
    inline sc_bv<aMemAddrSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<aMemAddrSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "aMemAddrSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<aMemAddrSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit aMemAddrSt(const sc_bv<aMemAddrSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit aMemAddrSt(
        aAddrBitsT address_) :
        address(address_)
    {}
    explicit aMemAddrSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }

};
struct aMemSt {
    aDataBitsT data; //

    aMemSt() {}

    static constexpr uint16_t _bitWidth = MEMORYA_WIDTH;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    inline bool operator == (const aMemSt & rhs) const {
        bool ret = true;
        ret = ret && (data == rhs.data);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const aMemSt & v, const std::string & NAME ) {
        sc_trace(tf,v.data, NAME + ".data");
    }
    inline friend ostream& operator << ( ostream& os,  aMemSt const & v ) {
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
        data = (aDataBitsT)((_src) & ((1ULL << 63) - 1));
    }
    inline sc_bv<aMemSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<aMemSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "aMemSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<aMemSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit aMemSt(const sc_bv<aMemSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit aMemSt(
        aDataBitsT data_) :
        data(data_)
    {}
    explicit aMemSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }

};
struct bMemAddrSt {
    bAddrBitsT address; //

    bMemAddrSt() {}

    static constexpr uint16_t _bitWidth = MEMORYB_WORDS_LOG2;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    inline bool operator == (const bMemAddrSt & rhs) const {
        bool ret = true;
        ret = ret && (address == rhs.address);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const bMemAddrSt & v, const std::string & NAME ) {
        sc_trace(tf,v.address, NAME + ".address");
    }
    inline friend ostream& operator << ( ostream& os,  bMemAddrSt const & v ) {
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
        _ret = address;
    }
    inline void unpack(const _packedSt &_src)
    {
        address = (bAddrBitsT)((_src) & ((1ULL << 5) - 1));
    }
    inline sc_bv<bMemAddrSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<bMemAddrSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "bMemAddrSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<bMemAddrSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit bMemAddrSt(const sc_bv<bMemAddrSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit bMemAddrSt(
        bAddrBitsT address_) :
        address(address_)
    {}
    explicit bMemAddrSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }

};
struct bMemSt {
    u32T data[3]; //

    bMemSt() {}

    static constexpr uint16_t _bitWidth = 32*3;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt[2];
    inline bool operator == (const bMemSt & rhs) const {
        bool ret = true;
        for(unsigned int i=0; i<3; i++) {
            ret = ret && (data[i] == rhs.data[i]);
        }
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const bMemSt & v, const std::string & NAME ) {
        for(unsigned int i=0; i<3; i++) {
            sc_trace(tf,v.data[i], NAME + ".data[i]");
        }
    }
    inline friend ostream& operator << ( ostream& os,  bMemSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("data[0:2]: {}",
           staticArrayPrt<u32T, 3>(data, all)
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        for(unsigned int i=0; i<3; i++) {
            pack_bits((uint64_t *)&_ret, _pos, data[i], 32);
            _pos += 32;
        }
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        for(unsigned int i=0; i<3; i++) {
            uint16_t _bits = 32;
            uint16_t _consume;
            _consume = std::min(_bits, (uint16_t)(64-(_pos & 63)));
            data[i] = (u32T)((_src[ _pos >> 6 ] >> (_pos & 63)) & ((1ULL << 32) - 1));
            _pos += _consume;
            _bits -= _consume;
            if ((_bits > 0) && (_consume != 64)) {
                data[i] = (u32T)(data[i] | ((_src[ _pos >> 6 ] << _consume) & ((1ULL << 32) - 1)));
                _pos += _bits;
            }
        }
    }
    inline sc_bv<bMemSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<bMemSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)(_packed[i >> 1] >> ((i & 1) * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "bMemSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<bMemSt::_bitWidth> &packed_data)
    {
        _packedSt _words{};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _words[i >> 1] |= (uint64_t)packed_data.get_word(i) << ((i & 1) * 32);
        }
        unpack(_words);
    }
    explicit bMemSt(const sc_bv<bMemSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit bMemSt(
        u32T data_[3])
    {
        memcpy(&data, &data_, sizeof(data));
    }
    explicit bMemSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }

};
} // namespace apbDecode_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsHeader
export namespace apbDecode_ns {
inline sc_bv<aRegSt::_bitWidth> testRefPack(const aRegSt &x);
inline void testRefUnpack(aRegSt &x, const sc_bv<aRegSt::_bitWidth> &packed_data);
inline sc_bv<un0BRegSt::_bitWidth> testRefPack(const un0BRegSt &x);
inline void testRefUnpack(un0BRegSt &x, const sc_bv<un0BRegSt::_bitWidth> &packed_data);
inline sc_bv<un0ARegSt::_bitWidth> testRefPack(const un0ARegSt &x);
inline void testRefUnpack(un0ARegSt &x, const sc_bv<un0ARegSt::_bitWidth> &packed_data);
inline sc_bv<un0ExtRegSt::_bitWidth> testRefPack(const un0ExtRegSt &x);
inline void testRefUnpack(un0ExtRegSt &x, const sc_bv<un0ExtRegSt::_bitWidth> &packed_data);
inline sc_bv<aSizeRegSt::_bitWidth> testRefPack(const aSizeRegSt &x);
inline void testRefUnpack(aSizeRegSt &x, const sc_bv<aSizeRegSt::_bitWidth> &packed_data);
inline sc_bv<arrRegSt::_bitWidth> testRefPack(const arrRegSt &x);
inline void testRefUnpack(arrRegSt &x, const sc_bv<arrRegSt::_bitWidth> &packed_data);
inline sc_bv<alignRegSt::_bitWidth> testRefPack(const alignRegSt &x);
inline void testRefUnpack(alignRegSt &x, const sc_bv<alignRegSt::_bitWidth> &packed_data);
inline sc_bv<onceSt::_bitWidth> testRefPack(const onceSt &x);
inline void testRefUnpack(onceSt &x, const sc_bv<onceSt::_bitWidth> &packed_data);
inline sc_bv<rsvdRegSt::_bitWidth> testRefPack(const rsvdRegSt &x);
inline void testRefUnpack(rsvdRegSt &x, const sc_bv<rsvdRegSt::_bitWidth> &packed_data);
inline sc_bv<apbAddrSt::_bitWidth> testRefPack(const apbAddrSt &x);
inline void testRefUnpack(apbAddrSt &x, const sc_bv<apbAddrSt::_bitWidth> &packed_data);
inline sc_bv<apbDataSt::_bitWidth> testRefPack(const apbDataSt &x);
inline void testRefUnpack(apbDataSt &x, const sc_bv<apbDataSt::_bitWidth> &packed_data);
inline sc_bv<aMemAddrSt::_bitWidth> testRefPack(const aMemAddrSt &x);
inline void testRefUnpack(aMemAddrSt &x, const sc_bv<aMemAddrSt::_bitWidth> &packed_data);
inline sc_bv<aMemSt::_bitWidth> testRefPack(const aMemSt &x);
inline void testRefUnpack(aMemSt &x, const sc_bv<aMemSt::_bitWidth> &packed_data);
inline sc_bv<bMemAddrSt::_bitWidth> testRefPack(const bMemAddrSt &x);
inline void testRefUnpack(bMemAddrSt &x, const sc_bv<bMemAddrSt::_bitWidth> &packed_data);
inline sc_bv<bMemSt::_bitWidth> testRefPack(const bMemSt &x);
inline void testRefUnpack(bMemSt &x, const sc_bv<bMemSt::_bitWidth> &packed_data);
inline sc_bv<aRegSt::_bitWidth> testRefPack(const aRegSt &x)
{
    sc_bv<aRegSt::_bitWidth> packed_data;
    packed_data.range(0+37-1, 0) = x.a;
    return packed_data;
}
inline void testRefUnpack(aRegSt &x, const sc_bv<aRegSt::_bitWidth> &packed_data)
{
    x.a = (thirtySevenBitT) packed_data.range(0+37-1, 0).to_uint64();
}
inline sc_bv<un0BRegSt::_bitWidth> testRefPack(const un0BRegSt &x)
{
    sc_bv<un0BRegSt::_bitWidth> packed_data;
    packed_data.range(0+16-1, 0) = x.fb;
    packed_data.range(16+8-1, 16) = x.fa;
    return packed_data;
}
inline void testRefUnpack(un0BRegSt &x, const sc_bv<un0BRegSt::_bitWidth> &packed_data)
{
    x.fb = (u16T) packed_data.range(0+16-1, 0).to_uint64();
    x.fa = (u8T) packed_data.range(16+8-1, 16).to_uint64();
}
inline sc_bv<un0ARegSt::_bitWidth> testRefPack(const un0ARegSt &x)
{
    sc_bv<un0ARegSt::_bitWidth> packed_data;
    packed_data.range(0+8-1, 0) = x.fc;
    packed_data.range(8+32-1, 8) = x.fb;
    packed_data.range(40+8-1, 40) = x.fa;
    return packed_data;
}
inline void testRefUnpack(un0ARegSt &x, const sc_bv<un0ARegSt::_bitWidth> &packed_data)
{
    x.fc = (u8T) packed_data.range(0+8-1, 0).to_uint64();
    x.fb = (u32T) packed_data.range(8+32-1, 8).to_uint64();
    x.fa = (u8T) packed_data.range(40+8-1, 40).to_uint64();
}
inline sc_bv<un0ExtRegSt::_bitWidth> testRefPack(const un0ExtRegSt &x)
{
    sc_bv<un0ExtRegSt::_bitWidth> packed_data;
    packed_data.range(0+8-1, 0) = x.fc;
    packed_data.range(8+16-1, 8) = x.fb;
    packed_data.range(24+8-1, 24) = x.fa;
    return packed_data;
}
inline void testRefUnpack(un0ExtRegSt &x, const sc_bv<un0ExtRegSt::_bitWidth> &packed_data)
{
    x.fc = (u8T) packed_data.range(0+8-1, 0).to_uint64();
    x.fb = (u16T) packed_data.range(8+16-1, 8).to_uint64();
    x.fa = (u8T) packed_data.range(24+8-1, 24).to_uint64();
}
inline sc_bv<aSizeRegSt::_bitWidth> testRefPack(const aSizeRegSt &x)
{
    sc_bv<aSizeRegSt::_bitWidth> packed_data;
    packed_data.range(0+ASIZE-1, 0) = x.index;
    return packed_data;
}
inline void testRefUnpack(aSizeRegSt &x, const sc_bv<aSizeRegSt::_bitWidth> &packed_data)
{
    x.index = (aSizeT) packed_data.range(0+ASIZE-1, 0).to_uint64();
}
inline sc_bv<arrRegSt::_bitWidth> testRefPack(const arrRegSt &x)
{
    sc_bv<arrRegSt::_bitWidth> packed_data;
    packed_data.range(0+16-1, 0) = x.d;
    return packed_data;
}
inline void testRefUnpack(arrRegSt &x, const sc_bv<arrRegSt::_bitWidth> &packed_data)
{
    x.d = (u16T) packed_data.range(0+16-1, 0).to_uint64();
}
inline sc_bv<alignRegSt::_bitWidth> testRefPack(const alignRegSt &x)
{
    sc_bv<alignRegSt::_bitWidth> packed_data;
    packed_data.range(0+3-1, 0) = x.lo;
    packed_data.range(3+5-1, 3) = x.reserved0;
    packed_data.range(8+8-1, 8) = x.mid;
    packed_data.range(16+4-1, 16) = x.tag;
    packed_data.range(20+4-1, 20) = x.reserved1;
    packed_data.range(24+8-1, 24) = x.hi;
    return packed_data;
}
inline void testRefUnpack(alignRegSt &x, const sc_bv<alignRegSt::_bitWidth> &packed_data)
{
    x.lo = (u3T) packed_data.range(0+3-1, 0).to_uint64();
    x.reserved0 = (uint8_t) packed_data.range(3+5-1, 3).to_uint64();
    x.mid = (u8T) packed_data.range(8+8-1, 8).to_uint64();
    x.tag = (u4T) packed_data.range(16+4-1, 16).to_uint64();
    x.reserved1 = (uint8_t) packed_data.range(20+4-1, 20).to_uint64();
    x.hi = (u8T) packed_data.range(24+8-1, 24).to_uint64();
}
inline sc_bv<onceSt::_bitWidth> testRefPack(const onceSt &x)
{
    sc_bv<onceSt::_bitWidth> packed_data;
    packed_data.range(0+16-1, 0) = x.lo;
    packed_data.range(16+16-1, 16) = x.mid;
    packed_data.range(32+16-1, 32) = x.hi;
    return packed_data;
}
inline void testRefUnpack(onceSt &x, const sc_bv<onceSt::_bitWidth> &packed_data)
{
    x.lo = (u16T) packed_data.range(0+16-1, 0).to_uint64();
    x.mid = (u16T) packed_data.range(16+16-1, 16).to_uint64();
    x.hi = (u16T) packed_data.range(32+16-1, 32).to_uint64();
}
inline sc_bv<rsvdRegSt::_bitWidth> testRefPack(const rsvdRegSt &x)
{
    sc_bv<rsvdRegSt::_bitWidth> packed_data;
    packed_data.range(0+4-1, 0) = x.lo;
    packed_data.range(4+4-1, 4) = x.rsvd;
    packed_data.range(8+8-1, 8) = x.hi;
    return packed_data;
}
inline void testRefUnpack(rsvdRegSt &x, const sc_bv<rsvdRegSt::_bitWidth> &packed_data)
{
    x.lo = (u4T) packed_data.range(0+4-1, 0).to_uint64();
    x.rsvd = (uint8_t) packed_data.range(4+4-1, 4).to_uint64();
    x.hi = (u8T) packed_data.range(8+8-1, 8).to_uint64();
}
inline sc_bv<apbAddrSt::_bitWidth> testRefPack(const apbAddrSt &x)
{
    sc_bv<apbAddrSt::_bitWidth> packed_data;
    packed_data.range(0+DWORD-1, 0) = x.address;
    return packed_data;
}
inline void testRefUnpack(apbAddrSt &x, const sc_bv<apbAddrSt::_bitWidth> &packed_data)
{
    x.address = (apbAddrT) packed_data.range(0+DWORD-1, 0).to_uint64();
}
inline sc_bv<apbDataSt::_bitWidth> testRefPack(const apbDataSt &x)
{
    sc_bv<apbDataSt::_bitWidth> packed_data;
    packed_data.range(0+DWORD-1, 0) = x.data;
    return packed_data;
}
inline void testRefUnpack(apbDataSt &x, const sc_bv<apbDataSt::_bitWidth> &packed_data)
{
    x.data = (apbDataT) packed_data.range(0+DWORD-1, 0).to_uint64();
}
inline sc_bv<aMemAddrSt::_bitWidth> testRefPack(const aMemAddrSt &x)
{
    sc_bv<aMemAddrSt::_bitWidth> packed_data;
    packed_data.range(0+MEMORYA_WORDS_LOG2-1, 0) = x.address;
    return packed_data;
}
inline void testRefUnpack(aMemAddrSt &x, const sc_bv<aMemAddrSt::_bitWidth> &packed_data)
{
    x.address = (aAddrBitsT) packed_data.range(0+MEMORYA_WORDS_LOG2-1, 0).to_uint64();
}
inline sc_bv<aMemSt::_bitWidth> testRefPack(const aMemSt &x)
{
    sc_bv<aMemSt::_bitWidth> packed_data;
    packed_data.range(0+MEMORYA_WIDTH-1, 0) = x.data;
    return packed_data;
}
inline void testRefUnpack(aMemSt &x, const sc_bv<aMemSt::_bitWidth> &packed_data)
{
    x.data = (aDataBitsT) packed_data.range(0+MEMORYA_WIDTH-1, 0).to_uint64();
}
inline sc_bv<bMemAddrSt::_bitWidth> testRefPack(const bMemAddrSt &x)
{
    sc_bv<bMemAddrSt::_bitWidth> packed_data;
    packed_data.range(0+MEMORYB_WORDS_LOG2-1, 0) = x.address;
    return packed_data;
}
inline void testRefUnpack(bMemAddrSt &x, const sc_bv<bMemAddrSt::_bitWidth> &packed_data)
{
    x.address = (bAddrBitsT) packed_data.range(0+MEMORYB_WORDS_LOG2-1, 0).to_uint64();
}
inline sc_bv<bMemSt::_bitWidth> testRefPack(const bMemSt &x)
{
    sc_bv<bMemSt::_bitWidth> packed_data;
    for(unsigned int i=0; i<3; i++) {
        packed_data.range(0+i*32+32-1, 0+i*32) = x.data[i];
    }
    return packed_data;
}
inline void testRefUnpack(bMemSt &x, const sc_bv<bMemSt::_bitWidth> &packed_data)
{
    for(unsigned int i=0; i<3; i++) {
        x.data[i] = (u32T) packed_data.range(0+i*32+32-1, 0+i*32).to_uint64();
    }
}
} // namespace apbDecode_ns
export namespace apbDecode_test_ns {
class test_apbDecode_structs {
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
} // namespace apbDecode_test_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsCPP
export namespace apbDecode_test_ns {
using namespace apbDecode_ns;
std::string test_apbDecode_structs::name(void) { return "test_apbDecode_structs"; }
void test_apbDecode_structs::test(void) {
    std::vector<uint8_t> patterns{0x6a, 0xa6};
    std::vector<uint8_t> signedPatterns{0x00, 0x6a, 0xa6, 0x77, 0x88, 0x55, 0xAA, 0xFF};
    cout << "Running " << name() << endl;
    roundTrip<aRegSt>("aRegSt", patterns);
    roundTrip<un0BRegSt>("un0BRegSt", patterns);
    roundTrip<un0ARegSt>("un0ARegSt", patterns);
    roundTrip<un0ExtRegSt>("un0ExtRegSt", patterns);
    roundTrip<aSizeRegSt>("aSizeRegSt", patterns);
    roundTrip<arrRegSt>("arrRegSt", patterns);
    roundTrip<alignRegSt>("alignRegSt", patterns);
    roundTrip<onceSt>("onceSt", patterns);
    roundTrip<rsvdRegSt>("rsvdRegSt", patterns);
    roundTrip<apbAddrSt>("apbAddrSt", patterns);
    roundTrip<apbDataSt>("apbDataSt", patterns);
    roundTrip<aMemAddrSt>("aMemAddrSt", patterns);
    roundTrip<aMemSt>("aMemSt", patterns);
    roundTrip<bMemAddrSt>("bMemAddrSt", patterns);
    roundTrip<bMemSt>("bMemSt", patterns);
}
} // namespace apbDecode_test_ns

// GENERATED_CODE_END
