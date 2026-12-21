
// GENERATED_CODE_PARAM --project=mixed --context=mixed.yaml --mode=module
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_BEGIN --template=moduleScaffold --section=moduleHeader
module;
#include "systemc.h"
#include "logging.h"
#include <algorithm>
#include "bitTwiddling.h"
#include "q_assert.h"

export module mixed;
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=headers
import mixed_mixedInclude;
import mixed_mixedNestedInclude;
import mixed_mixedBlockC;
using namespace mixed_mixedInclude_ns;
using namespace mixed_mixedNestedInclude_ns;
using namespace mixed_mixedBlockC_ns;

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=constants
export namespace mixed_ns {
//constants
inline constexpr uint32_t ASIZE = 1;  // The size of A
inline constexpr uint32_t ASIZE2 = 2;  // The size of A+1
inline constexpr uint32_t INTP = 4294966272;  // Test constant for numbers of unsigned integer type
inline constexpr int32_t INTN = -2147482624;  // Test constant for numbers of signed integer type (two's complement negative)
inline constexpr uint64_t LONGP = 0X1FFFFFFFFFFFFC00UL;  // Test constant for numbers unsigned long type
inline constexpr int64_t LONGN = -0XFFFFFC00L;  // Test constant for numbers signed long type (two's complement negative)
inline constexpr uint64_t BIGE33 = 0X1FFFFFFFFUL;  // Test constant for numbers slightly bigger than 32 bits
inline constexpr uint64_t BIGE53 = 0X3FFFFFFFFFFFFFUL;  // Test constant for numbers slightly bigger than 32 bits
inline constexpr uint64_t YUGE = 0X7FFFFFFFFFFFFFFFUL;  // Test constant for numbers of 63 bits
inline constexpr uint32_t DWORD = 32;  // size of a double word
inline constexpr uint32_t DWORD_LOG2 = 6;  // size of a double word log2
inline constexpr uint32_t REGARR_N = 4;  // Number of elements of the rwArr and extArr register arrays
inline constexpr uint32_t RWARR_SEED = 16;  // test_reg_cpu_arr writes RWARR_SEED + i to rwArr element i
inline constexpr uint32_t EXTFARR_N = 2;  // Number of elements of the extFArr and roFArr register arrays, one per blockF instance
inline constexpr uint32_t ROFARR_SEED = 80;  // Each blockF instance drives ROFARR_SEED + fred on its roFArr element
inline constexpr uint32_t BOB0 = 16;  // Memory size for instance 0
inline constexpr uint32_t BOB1 = 15;  // Memory size for instance 1
inline constexpr uint32_t TESTCONST1 = 1;  // A test constant
inline constexpr uint32_t TESTCONST2 = 6;  // A test constant using an enum value
inline constexpr double REAL_PI = 3.0;  // Test constant for floating point (real) type
inline constexpr double REAL_HALF = 16.0;  // Test constant for real from eval expression
inline constexpr uint32_t OPCODEABASE_READ = 0;  // base value for Read command
inline constexpr uint32_t OPCODEABASE_WRITE = 64;  // base value for Write command
inline constexpr uint32_t OPCODEABASE_WAIT = 128;  // base value for Wait command
inline constexpr uint32_t OPCODEABASE_EVICT = 192;  // base value for Evict command
inline constexpr uint32_t OPCODEABASE_TRIM = 256;  // base value for Trim command

} // namespace mixed_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=types
export namespace mixed_ns {
// types
typedef uint16_t opcodeTagT; // [9] opcode tag
typedef uint8_t twoBitT; // [2] this is a 2 bit type
typedef uint8_t threeBitT; // [3] this is a 3 bit type
typedef uint8_t fourBitT; // [4] this is a 4 bit type
typedef uint8_t sevenBitT; // [7] Used as a threeBitT plus a fourBitT for the register structure dRegSt
typedef uint8_t aSizeT; // [1] type of width ASIZE
typedef uint8_t aBiggerT; // [2] yet another type
typedef uint8_t bSizeT; // [4] for addressing memory
typedef uint16_t wordT; // [16] a word type, used for test
typedef uint32_t apbAddrT; // [32] for addressing register via APB
typedef uint32_t apbDataT; // [32] for the data sent or received via APB
typedef int8_t signedByte_t; // [8] Signed 8-bit type (-128 to 127)
typedef int16_t signedWord_t; // [16] Signed 16-bit type (-32768 to 32767)
typedef int32_t signedDword_t; // [32] Signed 32-bit type
typedef int8_t signedNibble_t; // [4] Signed 4-bit type (-8 to 7) for testing small signed values
typedef int8_t signed3bit_t; // [3] Signed 3-bit type (-4 to 3) non-byte-aligned
typedef int8_t signed5bit_t; // [5] Signed 5-bit type (-16 to 15) non-byte-aligned
typedef int8_t signed7bit_t; // [7] Signed 7-bit type (-64 to 63) non-byte-aligned
typedef int16_t signed11bit_t; // [11] Signed 11-bit type (-1024 to 1023) non-byte-aligned
typedef uint8_t unsigned5bit_t; // [5] Unsigned 5-bit type for mixed testing
typedef uint16_t unsigned9bit_t; // [9] Unsigned 9-bit type for mixed testing
typedef uint64_t bigT; // [64] 64-bit type for mixed testing
typedef uint64_t test37BitT; // [37] 37-bit type for testing non-power-of-2 memory address calculations (5 bytes, rounds to 8-byte stride)
typedef uint8_t bSizeCountT; // [4] Type wide enough to count 0..BSIZE (widthLog2 with constant)
typedef uint8_t bSizeIndexT; // [4] Type wide enough to index 0..BSIZE-1 (widthLog2minus1 with constant)
typedef uint8_t log2LiteralT; // [5] Type wide enough to count 0..16 using widthLog2 with literal (5 bits)
typedef uint8_t log2minus1LiteralT; // [3] Type wide enough to index 0..7 using widthLog2minus1 with literal (3 bits)
typedef int8_t signedLog2T; // [5] Signed type using widthLog2 — gets +1 bit for sign

} // namespace mixed_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=enums
export namespace mixed_ns {
// enums
enum  test1EnumT {           //a test enum
    TEST1_A=0,               // Test A
    TEST1_B=1,               // Test B
    TEST1_C=2 };             // Test C
inline const char* test1EnumT_prt( test1EnumT val )
{
    switch( val )
    {
        case TEST1_A: return( "TEST1_A" );
        case TEST1_B: return( "TEST1_B" );
        case TEST1_C: return( "TEST1_C" );
    }
    return("!!!BADENUM!!!");
}
enum  opcodeEnumT {          //Type of opcodeEnA (auto generated from encoder section)
    OPCODEATYPE_READ=0,      // Read command
    OPCODEATYPE_WRITE=1,     // Write command
    OPCODEATYPE_WAIT=2,      // Wait command
    OPCODEATYPE_EVICT=3,     // Evict command
    OPCODEATYPE_TRIM=4 };    // Trim command
inline const char* opcodeEnumT_prt( opcodeEnumT val )
{
    switch( val )
    {
        case OPCODEATYPE_READ: return( "OPCODEATYPE_READ" );
        case OPCODEATYPE_WRITE: return( "OPCODEATYPE_WRITE" );
        case OPCODEATYPE_WAIT: return( "OPCODEATYPE_WAIT" );
        case OPCODEATYPE_EVICT: return( "OPCODEATYPE_EVICT" );
        case OPCODEATYPE_TRIM: return( "OPCODEATYPE_TRIM" );
    }
    return("!!!BADENUM!!!");
}
enum  testEnumT {            //a test enum
    TEST_A=0,                // Test A
    TEST_B=5,                // Test B
    TEST_C=2 };              // Test C
inline const char* testEnumT_prt( testEnumT val )
{
    switch( val )
    {
        case TEST_A: return( "TEST_A" );
        case TEST_B: return( "TEST_B" );
        case TEST_C: return( "TEST_C" );
    }
    return("!!!BADENUM!!!");
}
enum  readyT {               //either ready or not ready
    READY_NO=0,              // Not ready
    READY_YES=1 };           // Ready
inline const char* readyT_prt( readyT val )
{
    switch( val )
    {
        case READY_NO: return( "READY_NO" );
        case READY_YES: return( "READY_YES" );
    }
    return("!!!BADENUM!!!");
}
enum  opcodeT {              //opcode with fixed width
    ADD=0,                   // Add
    SUB=5 };                 // Subtract
inline const char* opcodeT_prt( opcodeT val )
{
    switch( val )
    {
        case ADD: return( "ADD" );
        case SUB: return( "SUB" );
    }
    return("!!!BADENUM!!!");
}
enum  addr_id_top {          //Generated type for addressing top instances
    ADDR_ID_TOP_UBLOCKA=0,   // uBlockA instance address
    ADDR_ID_TOP_UBLOCKB=1,   // uBlockB instance address
    ADDR_ID_TOP_UBLOCKG=2 }; // uBlockG instance address
inline const char* addr_id_top_prt( addr_id_top val )
{
    switch( val )
    {
        case ADDR_ID_TOP_UBLOCKA: return( "ADDR_ID_TOP_UBLOCKA" );
        case ADDR_ID_TOP_UBLOCKB: return( "ADDR_ID_TOP_UBLOCKB" );
        case ADDR_ID_TOP_UBLOCKG: return( "ADDR_ID_TOP_UBLOCKG" );
    }
    return("!!!BADENUM!!!");
}

} // namespace mixed_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures
export namespace mixed_ns {
// structures
struct aSt {
    twoBitT variablea2; //
    aSizeT variablea[ASIZE2]; //One bit of A

    aSt() = default;

    static constexpr uint16_t _bitWidth = 2 + ASIZE*ASIZE2;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const aSt & rhs) const {
        bool ret = true;
        for(unsigned int i=0; i<ASIZE2; i++) {
            ret = ret && (variablea[i] == rhs.variablea[i]);
        }
        ret = ret && (variablea2 == rhs.variablea2);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const aSt & v, const std::string & NAME ) {
        for(unsigned int i=0; i<ASIZE2; i++) {
            sc_trace(tf,v.variablea[i], NAME + ".variablea[i]");
        }
        sc_trace(tf,v.variablea2, NAME + ".variablea2");
    }
    inline friend ostream& operator << ( ostream& os,  aSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("variablea[0:1]: {} variablea2:0x{:01x}",
           staticArrayPrt<aSizeT, ASIZE2>(variablea, all),
           (uint64_t) variablea2
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = variablea2;
        uint16_t _pos{2};
        for(unsigned int i=0; i<ASIZE2; i++) {
            _ret |= (uint8_t)variablea[i] << (_pos & 7);
            _pos += ASIZE;
        }
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        variablea2 = (twoBitT)((_src >> (_pos & 7)) & ((1ULL << 2) - 1));
        _pos += 2;
        for(unsigned int i=0; i<ASIZE2; i++) {
            uint16_t _bits = ASIZE;
            uint16_t _consume;
            _consume = std::min(_bits, (uint16_t)(8-(_pos & 7)));
            variablea[i] = (aSizeT)((_src >> (_pos & 7)) & 1);
            _pos += _consume;
            _bits -= _consume;
            if ((_bits > 0) && (_consume != 8)) {
                variablea[i] = (aSizeT)(variablea[i] | ((_src << _consume) & 1));
                _pos += _bits;
            }
        }
    }
    inline sc_bv<aSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<aSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "aSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<aSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit aSt(const sc_bv<aSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit aSt(
        twoBitT variablea2_,
        aSizeT variablea_[ASIZE2]) :
        variablea2(variablea2_)
    {
        memcpy(&variablea, &variablea_, sizeof(variablea));
    }
    explicit aSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        static_assert(std::extent_v<decltype(variablea)> == std::extent_v<decltype(_s.variablea)>, "aSt::assignFrom: variablea has a different array extent on the source");
        for(unsigned int i=0; i<ASIZE2; i++) {
            assign_field_bits(variablea[i], _s.variablea[i], ASIZE);
        }
        assign_field_bits(variablea2, _s.variablea2, 2);
    }

};
struct aASt {
    aSizeT variablea; //One bit of A

    aASt() = default;

    static constexpr uint16_t _bitWidth = ASIZE;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const aASt & rhs) const {
        bool ret = true;
        ret = ret && (variablea == rhs.variablea);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const aASt & v, const std::string & NAME ) {
        sc_trace(tf,v.variablea, NAME + ".variablea");
    }
    inline friend ostream& operator << ( ostream& os,  aASt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("variablea:0x{:01x}",
           (uint64_t) variablea
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = variablea;
    }
    inline void unpack(const _packedSt &_src)
    {
        variablea = (aSizeT)((_src) & 1);
    }
    inline bool sc_pack(void) const
    {
        bool packed_data;
        packed_data = (bool) variablea;
        return packed_data;
    }
    inline void sc_unpack(bool packed_data)
    {
        variablea = (aSizeT) packed_data;
    }
    inline void sc_unpack(const sc_bv<aASt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit aASt(bool packed_data) { sc_unpack(packed_data); }
    explicit aASt(
        aSizeT variablea_) :
        variablea(variablea_)
    {}
    explicit aASt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(variablea, _s.variablea, ASIZE);
    }

};
struct aRegSt {
    sevenBitT a; //

    aRegSt() = default;

    static constexpr uint16_t _bitWidth = 7;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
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
        a = (sevenBitT)((_src) & ((1ULL << 7) - 1));
    }
    // register functions
    inline int _size(void) {return( (_bitWidth + 7) >> 4 ); }
    uint64_t _getValue(void)
    {
        uint64_t ret =
        (( a & ((1ULL<<7)-1) ) << 0);
        return( ret );
    }
    void _setValue(uint64_t packedValue)
    {
        a = ( sevenBitT ) (( packedValue >> 0 ) & (( (uint64_t)1 << 7 ) - 1)) ;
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
        sevenBitT a_) :
        a(a_)
    {}
    explicit aRegSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(a, _s.a, 7);
    }

};
struct dRegSt {
    sevenBitT d; //

    dRegSt() = default;

    static constexpr uint16_t _bitWidth = 7;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const dRegSt & rhs) const {
        bool ret = true;
        ret = ret && (d == rhs.d);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const dRegSt & v, const std::string & NAME ) {
        sc_trace(tf,v.d, NAME + ".d");
    }
    inline friend ostream& operator << ( ostream& os,  dRegSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("d:0x{:02x}",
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
        d = (sevenBitT)((_src) & ((1ULL << 7) - 1));
    }
    // register functions
    inline int _size(void) {return( (_bitWidth + 7) >> 4 ); }
    uint64_t _getValue(void)
    {
        uint64_t ret =
        (( d & ((1ULL<<7)-1) ) << 0);
        return( ret );
    }
    void _setValue(uint64_t packedValue)
    {
        d = ( sevenBitT ) (( packedValue >> 0 ) & (( (uint64_t)1 << 7 ) - 1)) ;
        }
    inline sc_bv<dRegSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<dRegSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "dRegSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<dRegSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit dRegSt(const sc_bv<dRegSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit dRegSt(
        sevenBitT d_) :
        d(d_)
    {}
    explicit dRegSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(d, _s.d, 7);
    }

};
struct dSt {
    fourBitT variabled2; //Four bits of D
    threeBitT variabled; //Three bits of D

    dSt() = default;

    static constexpr uint16_t _bitWidth = 4 + 3;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const dSt & rhs) const {
        bool ret = true;
        ret = ret && (variabled == rhs.variabled);
        ret = ret && (variabled2 == rhs.variabled2);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const dSt & v, const std::string & NAME ) {
        sc_trace(tf,v.variabled, NAME + ".variabled");
        sc_trace(tf,v.variabled2, NAME + ".variabled2");
    }
    inline friend ostream& operator << ( ostream& os,  dSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("variabled:0x{:01x} variabled2:0x{:01x}",
           (uint64_t) variabled,
           (uint64_t) variabled2
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = variabled2;
        _ret |= (uint8_t)variabled << (4 & 7);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        variabled2 = (fourBitT)((_src >> (_pos & 7)) & ((1ULL << 4) - 1));
        _pos += 4;
        variabled = (threeBitT)((_src >> (_pos & 7)) & ((1ULL << 3) - 1));
    }
    inline sc_bv<dSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<dSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "dSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<dSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit dSt(const sc_bv<dSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit dSt(
        fourBitT variabled2_,
        threeBitT variabled_) :
        variabled2(variabled2_),
        variabled(variabled_)
    {}
    explicit dSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(variabled, _s.variabled, 3);
        assign_field_bits(variabled2, _s.variabled2, 4);
    }

};
struct bigSt {
    bigT big; //

    bigSt() = default;

    static constexpr uint16_t _bitWidth = 64;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const bigSt & rhs) const {
        bool ret = true;
        ret = ret && (big == rhs.big);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const bigSt & v, const std::string & NAME ) {
        sc_trace(tf,v.big, NAME + ".big");
    }
    inline friend ostream& operator << ( ostream& os,  bigSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("big:0x{:016x}",
           (uint64_t) big
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = big;
    }
    inline void unpack(const _packedSt &_src)
    {
        big = (bigT)((_src));
    }
    inline sc_bv<bigSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<bigSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "bigSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<bigSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit bigSt(const sc_bv<bigSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit bigSt(
        bigT big_) :
        big(big_)
    {}
    explicit bigSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(big, _s.big, 64);
    }

};
struct nestedSt {
    seeSt joe[2]; //Need two of these
    dSt bob; //
    aSizeT variablea; //One bit of A

    nestedSt() = default;

    static constexpr uint16_t _bitWidth = seeSt::_bitWidth*2 + dSt::_bitWidth + ASIZE;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const nestedSt & rhs) const {
        bool ret = true;
        ret = ret && (variablea == rhs.variablea);
        ret = ret && (bob == rhs.bob);
        for(unsigned int i=0; i<2; i++) {
            ret = ret && (joe[i] == rhs.joe[i]);
        }
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const nestedSt & v, const std::string & NAME ) {
        sc_trace(tf,v.variablea, NAME + ".variablea");
        sc_trace(tf,v.bob, NAME + ".bob");
        for(unsigned int i=0; i<2; i++) {
            sc_trace(tf,v.joe[i], NAME + ".joe[i]");
        }
    }
    inline friend ostream& operator << ( ostream& os,  nestedSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("variablea:0x{:01x} bob:<{}>{}",
           (uint64_t) variablea,
           bob.prt(all),
           structArrayPrt<seeSt, 2>(joe, "joe", all)
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        for(unsigned int i=0; i<2; i++) {
            seeSt::_packedSt _tmp{0};
            joe[i].pack(_tmp);
            _ret |= (uint32_t)_tmp << (_pos & 31);
            _pos += seeSt::_bitWidth;
        }
        {
            dSt::_packedSt _tmp{0};
            bob.pack(_tmp);
            _ret |= (uint32_t)_tmp << (10 & 31);
        }
        _ret |= (uint32_t)variablea << (17 & 31);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        for(unsigned int i=0; i<2; i++) {
            uint16_t _bits = seeSt::_bitWidth;
            uint16_t _consume;
            {
                uint64_t _tmp{0};
                _tmp = (_src >> _pos) & ((1ULL << (seeSt::_bitWidth)) - 1);
                joe[i].unpack((seeSt::_packedSt)_tmp);
            }
            _pos += seeSt::_bitWidth;
        }
        {
            uint64_t _tmp{0};
            _tmp = (_src >> _pos) & ((1ULL << (dSt::_bitWidth)) - 1);
            bob.unpack((dSt::_packedSt)_tmp);
        }
        _pos += dSt::_bitWidth;
        variablea = (aSizeT)((_src >> (_pos & 31)) & 1);
    }
    inline sc_bv<nestedSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<nestedSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "nestedSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<nestedSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit nestedSt(const sc_bv<nestedSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit nestedSt(
        seeSt joe_[2],
        dSt bob_,
        aSizeT variablea_) :
        bob(bob_),
        variablea(variablea_)
    {
        memcpy(&joe, &joe_, sizeof(joe));
    }
    explicit nestedSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(variablea, _s.variablea, ASIZE);
        bob.assignFrom(_s.bob);
        static_assert(std::extent_v<decltype(joe)> == std::extent_v<decltype(_s.joe)>, "nestedSt::assignFrom: joe has a different array extent on the source");
        for(unsigned int i=0; i<2; i++) {
            joe[i].assignFrom(_s.joe[i]);
        }
    }

};
struct bSizeRegSt {
    bSizeT index; //

    bSizeRegSt() = default;

    static constexpr uint16_t _bitWidth = BSIZE_LOG2;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const bSizeRegSt & rhs) const {
        bool ret = true;
        ret = ret && (index == rhs.index);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const bSizeRegSt & v, const std::string & NAME ) {
        sc_trace(tf,v.index, NAME + ".index");
    }
    inline friend ostream& operator << ( ostream& os,  bSizeRegSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("index:0x{:01x}",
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
        index = (bSizeT)((_src) & ((1ULL << 4) - 1));
    }
    // register functions
    inline int _size(void) {return( (_bitWidth + 7) >> 4 ); }
    uint64_t _getValue(void)
    {
        uint64_t ret =
        (( index & ((1ULL<<BSIZE_LOG2)-1) ) << 0);
        return( ret );
    }
    void _setValue(uint64_t packedValue)
    {
        index = ( bSizeT ) (( packedValue >> 0 ) & (( (uint64_t)1 << BSIZE_LOG2 ) - 1)) ;
        }
    inline sc_bv<bSizeRegSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<bSizeRegSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "bSizeRegSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<bSizeRegSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit bSizeRegSt(const sc_bv<bSizeRegSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit bSizeRegSt(
        bSizeT index_) :
        index(index_)
    {}
    explicit bSizeRegSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(index, _s.index, BSIZE_LOG2);
    }

};
struct bSizeSt {
    bSizeT index; //

    bSizeSt() = default;

    static constexpr uint16_t _bitWidth = BSIZE_LOG2;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const bSizeSt & rhs) const {
        bool ret = true;
        ret = ret && (index == rhs.index);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const bSizeSt & v, const std::string & NAME ) {
        sc_trace(tf,v.index, NAME + ".index");
    }
    inline friend ostream& operator << ( ostream& os,  bSizeSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("index:0x{:01x}",
           (uint64_t) index
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline bSizeT _getAddress(void) const { return( index); }
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = index;
    }
    inline void unpack(const _packedSt &_src)
    {
        index = (bSizeT)((_src) & ((1ULL << 4) - 1));
    }
    inline sc_bv<bSizeSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<bSizeSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "bSizeSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<bSizeSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit bSizeSt(const sc_bv<bSizeSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit bSizeSt(
        bSizeT index_) :
        index(index_)
    {}
    explicit bSizeSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(index, _s.index, BSIZE_LOG2);
    }

};
struct apbAddrSt {
    apbAddrT address; //

    apbAddrSt() = default;

    static constexpr uint16_t _bitWidth = DWORD;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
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
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(address, _s.address, DWORD);
    }

};
struct apbDataSt {
    apbDataT data; //

    apbDataSt() = default;

    static constexpr uint16_t _bitWidth = DWORD;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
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
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(data, _s.data, DWORD);
    }

};
struct cSt {
    sevenBitT sevenBitArray[5]; //An array of total size > 32 bit and < 64 bits

    cSt() = default;

    static constexpr uint16_t _bitWidth = 7*5;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const cSt & rhs) const {
        bool ret = true;
        for(unsigned int i=0; i<5; i++) {
            ret = ret && (sevenBitArray[i] == rhs.sevenBitArray[i]);
        }
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const cSt & v, const std::string & NAME ) {
        for(unsigned int i=0; i<5; i++) {
            sc_trace(tf,v.sevenBitArray[i], NAME + ".sevenBitArray[i]");
        }
    }
    inline friend ostream& operator << ( ostream& os,  cSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("sevenBitArray[0:4]: {}",
           staticArrayPrt<sevenBitT, 5>(sevenBitArray, all)
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        for(unsigned int i=0; i<5; i++) {
            _ret |= (uint64_t)sevenBitArray[i] << (_pos & 63);
            _pos += 7;
        }
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        for(unsigned int i=0; i<5; i++) {
            uint16_t _bits = 7;
            uint16_t _consume;
            _consume = std::min(_bits, (uint16_t)(64-(_pos & 63)));
            sevenBitArray[i] = (sevenBitT)((_src >> (_pos & 63)) & ((1ULL << 7) - 1));
            _pos += _consume;
            _bits -= _consume;
            if ((_bits > 0) && (_consume != 64)) {
                sevenBitArray[i] = (sevenBitT)(sevenBitArray[i] | ((_src << _consume) & ((1ULL << 7) - 1)));
                _pos += _bits;
            }
        }
    }
    inline sc_bv<cSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<cSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "cSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<cSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit cSt(const sc_bv<cSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit cSt(
        sevenBitT sevenBitArray_[5])
    {
        memcpy(&sevenBitArray, &sevenBitArray_, sizeof(sevenBitArray));
    }
    explicit cSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        static_assert(std::extent_v<decltype(sevenBitArray)> == std::extent_v<decltype(_s.sevenBitArray)>, "cSt::assignFrom: sevenBitArray has a different array extent on the source");
        for(unsigned int i=0; i<5; i++) {
            assign_field_bits(sevenBitArray[i], _s.sevenBitArray[i], 7);
        }
    }

};
struct test1St {
    sevenBitT sevenBitArray2[5]; //An array of total size > 32 bit and < 64 bits
    sevenBitT sevenBitArray[5]; //An array of total size > 32 bit and < 64 bits

    test1St() = default;

    static constexpr uint16_t _bitWidth = 7*5 + 7*5;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt[2];
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const test1St & rhs) const {
        bool ret = true;
        for(unsigned int i=0; i<5; i++) {
            ret = ret && (sevenBitArray[i] == rhs.sevenBitArray[i]);
        }
        for(unsigned int i=0; i<5; i++) {
            ret = ret && (sevenBitArray2[i] == rhs.sevenBitArray2[i]);
        }
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const test1St & v, const std::string & NAME ) {
        for(unsigned int i=0; i<5; i++) {
            sc_trace(tf,v.sevenBitArray[i], NAME + ".sevenBitArray[i]");
        }
        for(unsigned int i=0; i<5; i++) {
            sc_trace(tf,v.sevenBitArray2[i], NAME + ".sevenBitArray2[i]");
        }
    }
    inline friend ostream& operator << ( ostream& os,  test1St const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("sevenBitArray[0:4]: {} sevenBitArray2[0:4]: {}",
           staticArrayPrt<sevenBitT, 5>(sevenBitArray, all),
           staticArrayPrt<sevenBitT, 5>(sevenBitArray2, all)
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        for(unsigned int i=0; i<5; i++) {
            pack_bits((uint64_t *)&_ret, _pos, sevenBitArray2[i], 7);
            _pos += 7;
        }
        for(unsigned int i=0; i<5; i++) {
            pack_bits((uint64_t *)&_ret, _pos, sevenBitArray[i], 7);
            _pos += 7;
        }
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        for(unsigned int i=0; i<5; i++) {
            uint16_t _bits = 7;
            uint16_t _consume;
            _consume = std::min(_bits, (uint16_t)(64-(_pos & 63)));
            sevenBitArray2[i] = (sevenBitT)((_src[ _pos >> 6 ] >> (_pos & 63)) & ((1ULL << 7) - 1));
            _pos += _consume;
            _bits -= _consume;
            if ((_bits > 0) && (_consume != 64)) {
                sevenBitArray2[i] = (sevenBitT)(sevenBitArray2[i] | ((_src[ _pos >> 6 ] << _consume) & ((1ULL << 7) - 1)));
                _pos += _bits;
            }
        }
        for(unsigned int i=0; i<5; i++) {
            uint16_t _bits = 7;
            uint16_t _consume;
            _consume = std::min(_bits, (uint16_t)(64-(_pos & 63)));
            sevenBitArray[i] = (sevenBitT)((_src[ _pos >> 6 ] >> (_pos & 63)) & ((1ULL << 7) - 1));
            _pos += _consume;
            _bits -= _consume;
            if ((_bits > 0) && (_consume != 64)) {
                sevenBitArray[i] = (sevenBitT)(sevenBitArray[i] | ((_src[ _pos >> 6 ] << _consume) & ((1ULL << 7) - 1)));
                _pos += _bits;
            }
        }
    }
    inline sc_bv<test1St::_bitWidth> sc_pack(void) const
    {
        sc_bv<test1St::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)(_packed[i >> 1] >> ((i & 1) * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "test1St", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<test1St::_bitWidth> &packed_data)
    {
        _packedSt _words{};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _words[i >> 1] |= (uint64_t)packed_data.get_word(i) << ((i & 1) * 32);
        }
        unpack(_words);
    }
    explicit test1St(const sc_bv<test1St::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit test1St(
        sevenBitT sevenBitArray2_[5],
        sevenBitT sevenBitArray_[5])
    {
        memcpy(&sevenBitArray2, &sevenBitArray2_, sizeof(sevenBitArray2));
        memcpy(&sevenBitArray, &sevenBitArray_, sizeof(sevenBitArray));
    }
    explicit test1St(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        static_assert(std::extent_v<decltype(sevenBitArray)> == std::extent_v<decltype(_s.sevenBitArray)>, "test1St::assignFrom: sevenBitArray has a different array extent on the source");
        for(unsigned int i=0; i<5; i++) {
            assign_field_bits(sevenBitArray[i], _s.sevenBitArray[i], 7);
        }
        static_assert(std::extent_v<decltype(sevenBitArray2)> == std::extent_v<decltype(_s.sevenBitArray2)>, "test1St::assignFrom: sevenBitArray2 has a different array extent on the source");
        for(unsigned int i=0; i<5; i++) {
            assign_field_bits(sevenBitArray2[i], _s.sevenBitArray2[i], 7);
        }
    }

};
struct test2St {
    cSt thirtyFiveBitArray[5]; //An array of 35 bit * 5

    test2St() = default;

    static constexpr uint16_t _bitWidth = cSt::_bitWidth*5;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt[3];
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const test2St & rhs) const {
        bool ret = true;
        for(unsigned int i=0; i<5; i++) {
            ret = ret && (thirtyFiveBitArray[i] == rhs.thirtyFiveBitArray[i]);
        }
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const test2St & v, const std::string & NAME ) {
        for(unsigned int i=0; i<5; i++) {
            sc_trace(tf,v.thirtyFiveBitArray[i], NAME + ".thirtyFiveBitArray[i]");
        }
    }
    inline friend ostream& operator << ( ostream& os,  test2St const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("{}",
           structArrayPrt<cSt, 5>(thirtyFiveBitArray, "thirtyFiveBitArray", all)
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        for(unsigned int i=0; i<5; i++) {
            cSt::_packedSt _tmp{0};
            thirtyFiveBitArray[i].pack(_tmp);
            pack_bits((uint64_t *)&_ret, _pos, _tmp, cSt::_bitWidth);
            _pos += cSt::_bitWidth;
        }
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        for(unsigned int i=0; i<5; i++) {
            uint16_t _bits = cSt::_bitWidth;
            uint16_t _consume;
            {
                cSt::_packedSt _tmp{0};
                unpack_bits((uint64_t *)&_tmp, 0, (uint64_t *)&_src, _pos, cSt::_bitWidth);
                thirtyFiveBitArray[i].unpack(_tmp);
            }
            _pos += cSt::_bitWidth;
        }
    }
    inline sc_bv<test2St::_bitWidth> sc_pack(void) const
    {
        sc_bv<test2St::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)(_packed[i >> 1] >> ((i & 1) * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "test2St", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<test2St::_bitWidth> &packed_data)
    {
        _packedSt _words{};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _words[i >> 1] |= (uint64_t)packed_data.get_word(i) << ((i & 1) * 32);
        }
        unpack(_words);
    }
    explicit test2St(const sc_bv<test2St::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit test2St(
        cSt thirtyFiveBitArray_[5])
    {
        memcpy(&thirtyFiveBitArray, &thirtyFiveBitArray_, sizeof(thirtyFiveBitArray));
    }
    explicit test2St(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        static_assert(std::extent_v<decltype(thirtyFiveBitArray)> == std::extent_v<decltype(_s.thirtyFiveBitArray)>, "test2St::assignFrom: thirtyFiveBitArray has a different array extent on the source");
        for(unsigned int i=0; i<5; i++) {
            thirtyFiveBitArray[i].assignFrom(_s.thirtyFiveBitArray[i]);
        }
    }

};
struct test3St {
    aRegSt sevenBitArray[5]; //An array of 7 bit * 5

    test3St() = default;

    static constexpr uint16_t _bitWidth = aRegSt::_bitWidth*5;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const test3St & rhs) const {
        bool ret = true;
        for(unsigned int i=0; i<5; i++) {
            ret = ret && (sevenBitArray[i] == rhs.sevenBitArray[i]);
        }
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const test3St & v, const std::string & NAME ) {
        for(unsigned int i=0; i<5; i++) {
            sc_trace(tf,v.sevenBitArray[i], NAME + ".sevenBitArray[i]");
        }
    }
    inline friend ostream& operator << ( ostream& os,  test3St const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("{}",
           structArrayPrt<aRegSt, 5>(sevenBitArray, "sevenBitArray", all)
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        for(unsigned int i=0; i<5; i++) {
            aRegSt::_packedSt _tmp{0};
            sevenBitArray[i].pack(_tmp);
            _ret |= (uint64_t)_tmp << (_pos & 63);
            _pos += aRegSt::_bitWidth;
        }
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        for(unsigned int i=0; i<5; i++) {
            uint16_t _bits = aRegSt::_bitWidth;
            uint16_t _consume;
            {
                uint64_t _tmp{0};
                _tmp = (_src >> _pos) & ((1ULL << (aRegSt::_bitWidth)) - 1);
                sevenBitArray[i].unpack((aRegSt::_packedSt)_tmp);
            }
            _pos += aRegSt::_bitWidth;
        }
    }
    inline sc_bv<test3St::_bitWidth> sc_pack(void) const
    {
        sc_bv<test3St::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "test3St", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<test3St::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit test3St(const sc_bv<test3St::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit test3St(
        aRegSt sevenBitArray_[5])
    {
        memcpy(&sevenBitArray, &sevenBitArray_, sizeof(sevenBitArray));
    }
    explicit test3St(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        static_assert(std::extent_v<decltype(sevenBitArray)> == std::extent_v<decltype(_s.sevenBitArray)>, "test3St::assignFrom: sevenBitArray has a different array extent on the source");
        for(unsigned int i=0; i<5; i++) {
            sevenBitArray[i].assignFrom(_s.sevenBitArray[i]);
        }
    }

};
struct test4St {
    aRegSt sevenBitArray; //An array of 7 bit

    test4St() = default;

    static constexpr uint16_t _bitWidth = aRegSt::_bitWidth;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const test4St & rhs) const {
        bool ret = true;
        ret = ret && (sevenBitArray == rhs.sevenBitArray);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const test4St & v, const std::string & NAME ) {
        sc_trace(tf,v.sevenBitArray, NAME + ".sevenBitArray");
    }
    inline friend ostream& operator << ( ostream& os,  test4St const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("sevenBitArray:<{}>",
           sevenBitArray.prt(all)
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        {
            aRegSt::_packedSt _tmp{0};
            sevenBitArray.pack(_tmp);
            _ret |= (uint8_t)_tmp << (0 & 7);
        }
    }
    inline void unpack(const _packedSt &_src)
    {
        {
            sevenBitArray.unpack((aRegSt::_packedSt)(_src));
        }
    }
    inline sc_bv<test4St::_bitWidth> sc_pack(void) const
    {
        sc_bv<test4St::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "test4St", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<test4St::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit test4St(const sc_bv<test4St::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit test4St(
        aRegSt sevenBitArray_) :
        sevenBitArray(sevenBitArray_)
    {}
    explicit test4St(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        sevenBitArray.assignFrom(_s.sevenBitArray);
    }

};
struct test5St {
    aRegSt sevenBitArray[10]; //An array of 7 bit * 10

    test5St() = default;

    static constexpr uint16_t _bitWidth = aRegSt::_bitWidth*10;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt[2];
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const test5St & rhs) const {
        bool ret = true;
        for(unsigned int i=0; i<10; i++) {
            ret = ret && (sevenBitArray[i] == rhs.sevenBitArray[i]);
        }
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const test5St & v, const std::string & NAME ) {
        for(unsigned int i=0; i<10; i++) {
            sc_trace(tf,v.sevenBitArray[i], NAME + ".sevenBitArray[i]");
        }
    }
    inline friend ostream& operator << ( ostream& os,  test5St const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("{}",
           structArrayPrt<aRegSt, 10>(sevenBitArray, "sevenBitArray", all)
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        for(unsigned int i=0; i<10; i++) {
            aRegSt::_packedSt _tmp{0};
            sevenBitArray[i].pack(_tmp);
            pack_bits((uint64_t *)&_ret, _pos, _tmp, aRegSt::_bitWidth);
            _pos += aRegSt::_bitWidth;
        }
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        for(unsigned int i=0; i<10; i++) {
            uint16_t _bits = aRegSt::_bitWidth;
            uint16_t _consume;
            {
                uint64_t _tmp{0};
                unpack_bits((uint64_t *)&_tmp, 0, (uint64_t *)&_src, _pos, aRegSt::_bitWidth);
                sevenBitArray[i].unpack((aRegSt::_packedSt)_tmp);
            }
            _pos += aRegSt::_bitWidth;
        }
    }
    inline sc_bv<test5St::_bitWidth> sc_pack(void) const
    {
        sc_bv<test5St::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)(_packed[i >> 1] >> ((i & 1) * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "test5St", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<test5St::_bitWidth> &packed_data)
    {
        _packedSt _words{};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _words[i >> 1] |= (uint64_t)packed_data.get_word(i) << ((i & 1) * 32);
        }
        unpack(_words);
    }
    explicit test5St(const sc_bv<test5St::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit test5St(
        aRegSt sevenBitArray_[10])
    {
        memcpy(&sevenBitArray, &sevenBitArray_, sizeof(sevenBitArray));
    }
    explicit test5St(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        static_assert(std::extent_v<decltype(sevenBitArray)> == std::extent_v<decltype(_s.sevenBitArray)>, "test5St::assignFrom: sevenBitArray has a different array extent on the source");
        for(unsigned int i=0; i<10; i++) {
            sevenBitArray[i].assignFrom(_s.sevenBitArray[i]);
        }
    }

};
struct test6St {
    test1St largeStruct; //An array of 70 bit

    test6St() = default;

    static constexpr uint16_t _bitWidth = test1St::_bitWidth;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt[2];
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const test6St & rhs) const {
        bool ret = true;
        ret = ret && (largeStruct == rhs.largeStruct);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const test6St & v, const std::string & NAME ) {
        sc_trace(tf,v.largeStruct, NAME + ".largeStruct");
    }
    inline friend ostream& operator << ( ostream& os,  test6St const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("largeStruct:<{}>",
           largeStruct.prt(all)
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        {
            largeStruct.pack(*(test1St::_packedSt*)&_ret[ 0 ]);
        }
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        {
            largeStruct.unpack(*(test1St::_packedSt*)&_src[ _pos >> 6 ]);
        }
    }
    inline sc_bv<test6St::_bitWidth> sc_pack(void) const
    {
        sc_bv<test6St::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)(_packed[i >> 1] >> ((i & 1) * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "test6St", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<test6St::_bitWidth> &packed_data)
    {
        _packedSt _words{};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _words[i >> 1] |= (uint64_t)packed_data.get_word(i) << ((i & 1) * 32);
        }
        unpack(_words);
    }
    explicit test6St(const sc_bv<test6St::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit test6St(
        test1St largeStruct_) :
        largeStruct(largeStruct_)
    {}
    explicit test6St(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        largeStruct.assignFrom(_s.largeStruct);
    }

};
struct test7St {
    test1St largeStruct[5]; //An array of 70 bit * 5

    test7St() = default;

    static constexpr uint16_t _bitWidth = test1St::_bitWidth*5;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt[6];
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const test7St & rhs) const {
        bool ret = true;
        for(unsigned int i=0; i<5; i++) {
            ret = ret && (largeStruct[i] == rhs.largeStruct[i]);
        }
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const test7St & v, const std::string & NAME ) {
        for(unsigned int i=0; i<5; i++) {
            sc_trace(tf,v.largeStruct[i], NAME + ".largeStruct[i]");
        }
    }
    inline friend ostream& operator << ( ostream& os,  test7St const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("{}",
           structArrayPrt<test1St, 5>(largeStruct, "largeStruct", all)
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        for(unsigned int i=0; i<5; i++) {
            test1St::_packedSt _tmp{0};
            largeStruct[i].pack(_tmp);
            pack_bits((uint64_t *)&_ret, _pos, (uint64_t *)&_tmp, test1St::_bitWidth);
            _pos += test1St::_bitWidth;
        }
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        for(unsigned int i=0; i<5; i++) {
            uint16_t _bits = test1St::_bitWidth;
            uint16_t _consume;
            {
                test1St::_packedSt _tmp{0};
                unpack_bits((uint64_t *)&_tmp, 0, (uint64_t *)&_src, _pos, test1St::_bitWidth);
                largeStruct[i].unpack(_tmp);
            }
            _pos += test1St::_bitWidth;
        }
    }
    inline sc_bv<test7St::_bitWidth> sc_pack(void) const
    {
        sc_bv<test7St::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)(_packed[i >> 1] >> ((i & 1) * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "test7St", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<test7St::_bitWidth> &packed_data)
    {
        _packedSt _words{};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _words[i >> 1] |= (uint64_t)packed_data.get_word(i) << ((i & 1) * 32);
        }
        unpack(_words);
    }
    explicit test7St(const sc_bv<test7St::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit test7St(
        test1St largeStruct_[5])
    {
        memcpy(&largeStruct, &largeStruct_, sizeof(largeStruct));
    }
    explicit test7St(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        static_assert(std::extent_v<decltype(largeStruct)> == std::extent_v<decltype(_s.largeStruct)>, "test7St::assignFrom: largeStruct has a different array extent on the source");
        for(unsigned int i=0; i<5; i++) {
            largeStruct[i].assignFrom(_s.largeStruct[i]);
        }
    }

};
struct test8St {
    wordT words[3]; //Aligned array of 3 words, each word is 16 bits

    test8St() = default;

    static constexpr uint16_t _bitWidth = 16*3;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const test8St & rhs) const {
        bool ret = true;
        for(unsigned int i=0; i<3; i++) {
            ret = ret && (words[i] == rhs.words[i]);
        }
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const test8St & v, const std::string & NAME ) {
        for(unsigned int i=0; i<3; i++) {
            sc_trace(tf,v.words[i], NAME + ".words[i]");
        }
    }
    inline friend ostream& operator << ( ostream& os,  test8St const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("words[0:2]: {}",
           staticArrayPrt<wordT, 3>(words, all)
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        for(unsigned int i=0; i<3; i++) {
            _ret |= (uint64_t)words[i] << (_pos & 63);
            _pos += 16;
        }
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        for(unsigned int i=0; i<3; i++) {
            uint16_t _bits = 16;
            uint16_t _consume;
            _consume = std::min(_bits, (uint16_t)(64-(_pos & 63)));
            words[i] = (wordT)((_src >> (_pos & 63)) & ((1ULL << 16) - 1));
            _pos += _consume;
            _bits -= _consume;
            if ((_bits > 0) && (_consume != 64)) {
                words[i] = (wordT)(words[i] | ((_src << _consume) & ((1ULL << 16) - 1)));
                _pos += _bits;
            }
        }
    }
    inline sc_bv<test8St::_bitWidth> sc_pack(void) const
    {
        sc_bv<test8St::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "test8St", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<test8St::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit test8St(const sc_bv<test8St::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit test8St(
        wordT words_[3])
    {
        memcpy(&words, &words_, sizeof(words));
    }
    explicit test8St(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        static_assert(std::extent_v<decltype(words)> == std::extent_v<decltype(_s.words)>, "test8St::assignFrom: words has a different array extent on the source");
        for(unsigned int i=0; i<3; i++) {
            assign_field_bits(words[i], _s.words[i], 16);
        }
    }

};
struct test9St {
    test8St wordArray[4]; //Array of 4 * 48 bits

    test9St() = default;

    static constexpr uint16_t _bitWidth = test8St::_bitWidth*4;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt[3];
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const test9St & rhs) const {
        bool ret = true;
        for(unsigned int i=0; i<4; i++) {
            ret = ret && (wordArray[i] == rhs.wordArray[i]);
        }
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const test9St & v, const std::string & NAME ) {
        for(unsigned int i=0; i<4; i++) {
            sc_trace(tf,v.wordArray[i], NAME + ".wordArray[i]");
        }
    }
    inline friend ostream& operator << ( ostream& os,  test9St const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("{}",
           structArrayPrt<test8St, 4>(wordArray, "wordArray", all)
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        for(unsigned int i=0; i<4; i++) {
            test8St::_packedSt _tmp{0};
            wordArray[i].pack(_tmp);
            pack_bits((uint64_t *)&_ret, _pos, _tmp, test8St::_bitWidth);
            _pos += test8St::_bitWidth;
        }
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        for(unsigned int i=0; i<4; i++) {
            uint16_t _bits = test8St::_bitWidth;
            uint16_t _consume;
            {
                test8St::_packedSt _tmp{0};
                unpack_bits((uint64_t *)&_tmp, 0, (uint64_t *)&_src, _pos, test8St::_bitWidth);
                wordArray[i].unpack(_tmp);
            }
            _pos += test8St::_bitWidth;
        }
    }
    inline sc_bv<test9St::_bitWidth> sc_pack(void) const
    {
        sc_bv<test9St::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)(_packed[i >> 1] >> ((i & 1) * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "test9St", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<test9St::_bitWidth> &packed_data)
    {
        _packedSt _words{};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _words[i >> 1] |= (uint64_t)packed_data.get_word(i) << ((i & 1) * 32);
        }
        unpack(_words);
    }
    explicit test9St(const sc_bv<test9St::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit test9St(
        test8St wordArray_[4])
    {
        memcpy(&wordArray, &wordArray_, sizeof(wordArray));
    }
    explicit test9St(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        static_assert(std::extent_v<decltype(wordArray)> == std::extent_v<decltype(_s.wordArray)>, "test9St::assignFrom: wordArray has a different array extent on the source");
        for(unsigned int i=0; i<4; i++) {
            wordArray[i].assignFrom(_s.wordArray[i]);
        }
    }

};
struct signedTestSt {
    twoBitT unsignedValue; //An unsigned two-bit value
    signedByte_t signedValue; //A signed byte value for testing

    signedTestSt() = default;

    static constexpr uint16_t _bitWidth = 2 + 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint16_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const signedTestSt & rhs) const {
        bool ret = true;
        ret = ret && (signedValue == rhs.signedValue);
        ret = ret && (unsignedValue == rhs.unsignedValue);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const signedTestSt & v, const std::string & NAME ) {
        sc_trace(tf,v.signedValue, NAME + ".signedValue");
        sc_trace(tf,v.unsignedValue, NAME + ".unsignedValue");
    }
    inline friend ostream& operator << ( ostream& os,  signedTestSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("signedValue:0x{:02x} unsignedValue:0x{:01x}",
           (uint64_t) signedValue,
           (uint64_t) unsignedValue
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = unsignedValue;
        _ret |= ((uint16_t)(signedValue & ((1ULL << (8)) - 1))) << (2 & 15);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        unsignedValue = (twoBitT)((_src >> (_pos & 15)) & ((1ULL << 2) - 1));
        _pos += 2;
        signedValue = (signedByte_t)((_src >> (_pos & 15)) & ((1ULL << 8) - 1));
        _pos += 8;
        // Sign extension for signed type
        if (signedValue & (1ULL << (8 - 1))) {
            signedValue = (signedByte_t)(signedValue | ~((1ULL << (8)) - 1));
        }
    }
    inline sc_bv<signedTestSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<signedTestSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "signedTestSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<signedTestSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit signedTestSt(const sc_bv<signedTestSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit signedTestSt(
        twoBitT unsignedValue_,
        signedByte_t signedValue_) :
        unsignedValue(unsignedValue_),
        signedValue(signedValue_)
    {}
    explicit signedTestSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(signedValue, _s.signedValue, 8);
        assign_field_bits(unsignedValue, _s.unsignedValue, 2);
    }

};
struct mixedSignedSt {
    fourBitT flags; //Status flags
    signedByte_t offset; //Calibration offset
    signedWord_t temp; //Temperature sensor value

    mixedSignedSt() = default;

    static constexpr uint16_t _bitWidth = 4 + 8 + 16;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const mixedSignedSt & rhs) const {
        bool ret = true;
        ret = ret && (temp == rhs.temp);
        ret = ret && (offset == rhs.offset);
        ret = ret && (flags == rhs.flags);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const mixedSignedSt & v, const std::string & NAME ) {
        sc_trace(tf,v.temp, NAME + ".temp");
        sc_trace(tf,v.offset, NAME + ".offset");
        sc_trace(tf,v.flags, NAME + ".flags");
    }
    inline friend ostream& operator << ( ostream& os,  mixedSignedSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("temp:0x{:04x} offset:0x{:02x} flags:0x{:01x}",
           (uint64_t) temp,
           (uint64_t) offset,
           (uint64_t) flags
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = flags;
        _ret |= ((uint32_t)(offset & ((1ULL << (8)) - 1))) << (4 & 31);
        _ret |= ((uint32_t)(temp & ((1ULL << (16)) - 1))) << (12 & 31);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        flags = (fourBitT)((_src >> (_pos & 31)) & ((1ULL << 4) - 1));
        _pos += 4;
        offset = (signedByte_t)((_src >> (_pos & 31)) & ((1ULL << 8) - 1));
        _pos += 8;
        // Sign extension for signed type
        if (offset & (1ULL << (8 - 1))) {
            offset = (signedByte_t)(offset | ~((1ULL << (8)) - 1));
        }
        temp = (signedWord_t)((_src >> (_pos & 31)) & ((1ULL << 16) - 1));
        _pos += 16;
        // Sign extension for signed type
        if (temp & (1ULL << (16 - 1))) {
            temp = (signedWord_t)(temp | ~((1ULL << (16)) - 1));
        }
    }
    inline sc_bv<mixedSignedSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<mixedSignedSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "mixedSignedSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<mixedSignedSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit mixedSignedSt(const sc_bv<mixedSignedSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit mixedSignedSt(
        fourBitT flags_,
        signedByte_t offset_,
        signedWord_t temp_) :
        flags(flags_),
        offset(offset_),
        temp(temp_)
    {}
    explicit mixedSignedSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(temp, _s.temp, 16);
        assign_field_bits(offset, _s.offset, 8);
        assign_field_bits(flags, _s.flags, 4);
    }

};
struct signedArraySt {
    signedNibble_t values[3]; //Array of three signed nibbles

    signedArraySt() = default;

    static constexpr uint16_t _bitWidth = 4*3;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint16_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const signedArraySt & rhs) const {
        bool ret = true;
        for(unsigned int i=0; i<3; i++) {
            ret = ret && (values[i] == rhs.values[i]);
        }
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const signedArraySt & v, const std::string & NAME ) {
        for(unsigned int i=0; i<3; i++) {
            sc_trace(tf,v.values[i], NAME + ".values[i]");
        }
    }
    inline friend ostream& operator << ( ostream& os,  signedArraySt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("values[0:2]: {}",
           staticArrayPrt<signedNibble_t, 3>(values, all)
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        for(unsigned int i=0; i<3; i++) {
            _ret |= ((uint16_t)(values[i] & ((1ULL << (4)) - 1))) << (_pos & 15);
            _pos += 4;
        }
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        for(unsigned int i=0; i<3; i++) {
            uint16_t _bits = 4;
            uint16_t _consume;
            _consume = std::min(_bits, (uint16_t)(16-(_pos & 15)));
            values[i] = (signedNibble_t)((_src >> (_pos & 15)) & ((1ULL << 4) - 1));
            _pos += _consume;
            _bits -= _consume;
            if ((_bits > 0) && (_consume != 16)) {
                values[i] = (signedNibble_t)(values[i] | ((_src << _consume) & ((1ULL << 4) - 1)));
                _pos += _bits;
            }
            // Sign extension for signed type
            if (values[i] & (1ULL << (4 - 1))) {
                values[i] = (signedNibble_t)(values[i] | ~((1ULL << (4)) - 1));
            }
        }
    }
    inline sc_bv<signedArraySt::_bitWidth> sc_pack(void) const
    {
        sc_bv<signedArraySt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "signedArraySt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<signedArraySt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit signedArraySt(const sc_bv<signedArraySt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit signedArraySt(
        signedNibble_t values_[3])
    {
        memcpy(&values, &values_, sizeof(values));
    }
    explicit signedArraySt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        static_assert(std::extent_v<decltype(values)> == std::extent_v<decltype(_s.values)>, "signedArraySt::assignFrom: values has a different array extent on the source");
        for(unsigned int i=0; i<3; i++) {
            assign_field_bits(values[i], _s.values[i], 4);
        }
    }

};
struct nonByteAlignedSignedSt {
    threeBitT field4; //3-bit unsigned at bit 13-15
    signed5bit_t field3; //5-bit signed at bit 8-12
    unsigned5bit_t field2; //5-bit unsigned at bit 3-7
    signed3bit_t field1; //3-bit signed at bit 0-2

    nonByteAlignedSignedSt() = default;

    static constexpr uint16_t _bitWidth = 3 + 5 + 5 + 3;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint16_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const nonByteAlignedSignedSt & rhs) const {
        bool ret = true;
        ret = ret && (field1 == rhs.field1);
        ret = ret && (field2 == rhs.field2);
        ret = ret && (field3 == rhs.field3);
        ret = ret && (field4 == rhs.field4);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const nonByteAlignedSignedSt & v, const std::string & NAME ) {
        sc_trace(tf,v.field1, NAME + ".field1");
        sc_trace(tf,v.field2, NAME + ".field2");
        sc_trace(tf,v.field3, NAME + ".field3");
        sc_trace(tf,v.field4, NAME + ".field4");
    }
    inline friend ostream& operator << ( ostream& os,  nonByteAlignedSignedSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("field1:0x{:01x} field2:0x{:02x} field3:0x{:02x} field4:0x{:01x}",
           (uint64_t) field1,
           (uint64_t) field2,
           (uint64_t) field3,
           (uint64_t) field4
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = field4;
        _ret |= ((uint16_t)(field3 & ((1ULL << (5)) - 1))) << (3 & 15);
        _ret |= (uint16_t)field2 << (8 & 15);
        _ret |= ((uint16_t)(field1 & ((1ULL << (3)) - 1))) << (13 & 15);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        field4 = (threeBitT)((_src >> (_pos & 15)) & ((1ULL << 3) - 1));
        _pos += 3;
        field3 = (signed5bit_t)((_src >> (_pos & 15)) & ((1ULL << 5) - 1));
        _pos += 5;
        // Sign extension for signed type
        if (field3 & (1ULL << (5 - 1))) {
            field3 = (signed5bit_t)(field3 | ~((1ULL << (5)) - 1));
        }
        field2 = (unsigned5bit_t)((_src >> (_pos & 15)) & ((1ULL << 5) - 1));
        _pos += 5;
        field1 = (signed3bit_t)((_src >> (_pos & 15)) & ((1ULL << 3) - 1));
        _pos += 3;
        // Sign extension for signed type
        if (field1 & (1ULL << (3 - 1))) {
            field1 = (signed3bit_t)(field1 | ~((1ULL << (3)) - 1));
        }
    }
    inline sc_bv<nonByteAlignedSignedSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<nonByteAlignedSignedSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "nonByteAlignedSignedSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<nonByteAlignedSignedSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit nonByteAlignedSignedSt(const sc_bv<nonByteAlignedSignedSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit nonByteAlignedSignedSt(
        threeBitT field4_,
        signed5bit_t field3_,
        unsigned5bit_t field2_,
        signed3bit_t field1_) :
        field4(field4_),
        field3(field3_),
        field2(field2_),
        field1(field1_)
    {}
    explicit nonByteAlignedSignedSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(field1, _s.field1, 3);
        assign_field_bits(field2, _s.field2, 5);
        assign_field_bits(field3, _s.field3, 5);
        assign_field_bits(field4, _s.field4, 3);
    }

};
struct complexMixedSt {
    signedByte_t signedE; //8-bit signed field to cross 32-bit boundary
    fourBitT unsignedD; //4-bit unsigned field
    signed11bit_t signedC; //11-bit signed field
    unsigned9bit_t unsignedB; //9-bit unsigned field
    signed7bit_t signedA; //7-bit signed field

    complexMixedSt() = default;

    static constexpr uint16_t _bitWidth = 8 + 4 + 11 + 9 + 7;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const complexMixedSt & rhs) const {
        bool ret = true;
        ret = ret && (signedA == rhs.signedA);
        ret = ret && (unsignedB == rhs.unsignedB);
        ret = ret && (signedC == rhs.signedC);
        ret = ret && (unsignedD == rhs.unsignedD);
        ret = ret && (signedE == rhs.signedE);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const complexMixedSt & v, const std::string & NAME ) {
        sc_trace(tf,v.signedA, NAME + ".signedA");
        sc_trace(tf,v.unsignedB, NAME + ".unsignedB");
        sc_trace(tf,v.signedC, NAME + ".signedC");
        sc_trace(tf,v.unsignedD, NAME + ".unsignedD");
        sc_trace(tf,v.signedE, NAME + ".signedE");
    }
    inline friend ostream& operator << ( ostream& os,  complexMixedSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("signedA:0x{:02x} unsignedB:0x{:03x} signedC:0x{:03x} unsignedD:0x{:01x} signedE:0x{:02x}",
           (uint64_t) signedA,
           (uint64_t) unsignedB,
           (uint64_t) signedC,
           (uint64_t) unsignedD,
           (uint64_t) signedE
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = signedE & ((1ULL << (8)) - 1);
        _ret |= (uint64_t)unsignedD << (8 & 63);
        _ret |= ((uint64_t)(signedC & ((1ULL << (11)) - 1))) << (12 & 63);
        _ret |= (uint64_t)unsignedB << (23 & 63);
        _ret |= ((uint64_t)(signedA & ((1ULL << (7)) - 1))) << (32 & 63);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        signedE = (signedByte_t)((_src >> (_pos & 63)) & ((1ULL << 8) - 1));
        _pos += 8;
        // Sign extension for signed type
        if (signedE & (1ULL << (8 - 1))) {
            signedE = (signedByte_t)(signedE | ~((1ULL << (8)) - 1));
        }
        unsignedD = (fourBitT)((_src >> (_pos & 63)) & ((1ULL << 4) - 1));
        _pos += 4;
        signedC = (signed11bit_t)((_src >> (_pos & 63)) & ((1ULL << 11) - 1));
        _pos += 11;
        // Sign extension for signed type
        if (signedC & (1ULL << (11 - 1))) {
            signedC = (signed11bit_t)(signedC | ~((1ULL << (11)) - 1));
        }
        unsignedB = (unsigned9bit_t)((_src >> (_pos & 63)) & ((1ULL << 9) - 1));
        _pos += 9;
        signedA = (signed7bit_t)((_src >> (_pos & 63)) & ((1ULL << 7) - 1));
        _pos += 7;
        // Sign extension for signed type
        if (signedA & (1ULL << (7 - 1))) {
            signedA = (signed7bit_t)(signedA | ~((1ULL << (7)) - 1));
        }
    }
    inline sc_bv<complexMixedSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<complexMixedSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "complexMixedSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<complexMixedSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit complexMixedSt(const sc_bv<complexMixedSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit complexMixedSt(
        signedByte_t signedE_,
        fourBitT unsignedD_,
        signed11bit_t signedC_,
        unsigned9bit_t unsignedB_,
        signed7bit_t signedA_) :
        signedE(signedE_),
        unsignedD(unsignedD_),
        signedC(signedC_),
        unsignedB(unsignedB_),
        signedA(signedA_)
    {}
    explicit complexMixedSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(signedA, _s.signedA, 7);
        assign_field_bits(unsignedB, _s.unsignedB, 9);
        assign_field_bits(signedC, _s.signedC, 11);
        assign_field_bits(unsignedD, _s.unsignedD, 4);
        assign_field_bits(signedE, _s.signedE, 8);
    }

};
struct edgeCaseSignedSt {
    signedWord_t largeVal; //Large signed value
    signed11bit_t mediumVal; //Medium signed value
    signedNibble_t smallVal; //Small signed value
    signed3bit_t tiny; //Very small signed value

    edgeCaseSignedSt() = default;

    static constexpr uint16_t _bitWidth = 16 + 11 + 4 + 3;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const edgeCaseSignedSt & rhs) const {
        bool ret = true;
        ret = ret && (tiny == rhs.tiny);
        ret = ret && (smallVal == rhs.smallVal);
        ret = ret && (mediumVal == rhs.mediumVal);
        ret = ret && (largeVal == rhs.largeVal);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const edgeCaseSignedSt & v, const std::string & NAME ) {
        sc_trace(tf,v.tiny, NAME + ".tiny");
        sc_trace(tf,v.smallVal, NAME + ".smallVal");
        sc_trace(tf,v.mediumVal, NAME + ".mediumVal");
        sc_trace(tf,v.largeVal, NAME + ".largeVal");
    }
    inline friend ostream& operator << ( ostream& os,  edgeCaseSignedSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("tiny:0x{:01x} smallVal:0x{:01x} mediumVal:0x{:03x} largeVal:0x{:04x}",
           (uint64_t) tiny,
           (uint64_t) smallVal,
           (uint64_t) mediumVal,
           (uint64_t) largeVal
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = largeVal & ((1ULL << (16)) - 1);
        _ret |= ((uint64_t)(mediumVal & ((1ULL << (11)) - 1))) << (16 & 63);
        _ret |= ((uint64_t)(smallVal & ((1ULL << (4)) - 1))) << (27 & 63);
        _ret |= ((uint64_t)(tiny & ((1ULL << (3)) - 1))) << (31 & 63);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        largeVal = (signedWord_t)((_src >> (_pos & 63)) & ((1ULL << 16) - 1));
        _pos += 16;
        // Sign extension for signed type
        if (largeVal & (1ULL << (16 - 1))) {
            largeVal = (signedWord_t)(largeVal | ~((1ULL << (16)) - 1));
        }
        mediumVal = (signed11bit_t)((_src >> (_pos & 63)) & ((1ULL << 11) - 1));
        _pos += 11;
        // Sign extension for signed type
        if (mediumVal & (1ULL << (11 - 1))) {
            mediumVal = (signed11bit_t)(mediumVal | ~((1ULL << (11)) - 1));
        }
        smallVal = (signedNibble_t)((_src >> (_pos & 63)) & ((1ULL << 4) - 1));
        _pos += 4;
        // Sign extension for signed type
        if (smallVal & (1ULL << (4 - 1))) {
            smallVal = (signedNibble_t)(smallVal | ~((1ULL << (4)) - 1));
        }
        tiny = (signed3bit_t)((_src >> (_pos & 63)) & ((1ULL << 3) - 1));
        _pos += 3;
        // Sign extension for signed type
        if (tiny & (1ULL << (3 - 1))) {
            tiny = (signed3bit_t)(tiny | ~((1ULL << (3)) - 1));
        }
    }
    inline sc_bv<edgeCaseSignedSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<edgeCaseSignedSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "edgeCaseSignedSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<edgeCaseSignedSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit edgeCaseSignedSt(const sc_bv<edgeCaseSignedSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit edgeCaseSignedSt(
        signedWord_t largeVal_,
        signed11bit_t mediumVal_,
        signedNibble_t smallVal_,
        signed3bit_t tiny_) :
        largeVal(largeVal_),
        mediumVal(mediumVal_),
        smallVal(smallVal_),
        tiny(tiny_)
    {}
    explicit edgeCaseSignedSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(tiny, _s.tiny, 3);
        assign_field_bits(smallVal, _s.smallVal, 4);
        assign_field_bits(mediumVal, _s.mediumVal, 11);
        assign_field_bits(largeVal, _s.largeVal, 16);
    }

};
struct mixedArraySignedSt {
    unsigned5bit_t unsignedVals[3]; //Array of 3 non-byte-aligned unsigned values
    signed5bit_t signedVals[4]; //Array of 4 non-byte-aligned signed values

    mixedArraySignedSt() = default;

    static constexpr uint16_t _bitWidth = 5*3 + 5*4;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const mixedArraySignedSt & rhs) const {
        bool ret = true;
        for(unsigned int i=0; i<4; i++) {
            ret = ret && (signedVals[i] == rhs.signedVals[i]);
        }
        for(unsigned int i=0; i<3; i++) {
            ret = ret && (unsignedVals[i] == rhs.unsignedVals[i]);
        }
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const mixedArraySignedSt & v, const std::string & NAME ) {
        for(unsigned int i=0; i<4; i++) {
            sc_trace(tf,v.signedVals[i], NAME + ".signedVals[i]");
        }
        for(unsigned int i=0; i<3; i++) {
            sc_trace(tf,v.unsignedVals[i], NAME + ".unsignedVals[i]");
        }
    }
    inline friend ostream& operator << ( ostream& os,  mixedArraySignedSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("signedVals[0:3]: {} unsignedVals[0:2]: {}",
           staticArrayPrt<signed5bit_t, 4>(signedVals, all),
           staticArrayPrt<unsigned5bit_t, 3>(unsignedVals, all)
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        uint16_t _pos{0};
        for(unsigned int i=0; i<3; i++) {
            _ret |= (uint64_t)unsignedVals[i] << (_pos & 63);
            _pos += 5;
        }
        for(unsigned int i=0; i<4; i++) {
            _ret |= ((uint64_t)(signedVals[i] & ((1ULL << (5)) - 1))) << (_pos & 63);
            _pos += 5;
        }
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        for(unsigned int i=0; i<3; i++) {
            uint16_t _bits = 5;
            uint16_t _consume;
            _consume = std::min(_bits, (uint16_t)(64-(_pos & 63)));
            unsignedVals[i] = (unsigned5bit_t)((_src >> (_pos & 63)) & ((1ULL << 5) - 1));
            _pos += _consume;
            _bits -= _consume;
            if ((_bits > 0) && (_consume != 64)) {
                unsignedVals[i] = (unsigned5bit_t)(unsignedVals[i] | ((_src << _consume) & ((1ULL << 5) - 1)));
                _pos += _bits;
            }
        }
        for(unsigned int i=0; i<4; i++) {
            uint16_t _bits = 5;
            uint16_t _consume;
            _consume = std::min(_bits, (uint16_t)(64-(_pos & 63)));
            signedVals[i] = (signed5bit_t)((_src >> (_pos & 63)) & ((1ULL << 5) - 1));
            _pos += _consume;
            _bits -= _consume;
            if ((_bits > 0) && (_consume != 64)) {
                signedVals[i] = (signed5bit_t)(signedVals[i] | ((_src << _consume) & ((1ULL << 5) - 1)));
                _pos += _bits;
            }
            // Sign extension for signed type
            if (signedVals[i] & (1ULL << (5 - 1))) {
                signedVals[i] = (signed5bit_t)(signedVals[i] | ~((1ULL << (5)) - 1));
            }
        }
    }
    inline sc_bv<mixedArraySignedSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<mixedArraySignedSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "mixedArraySignedSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<mixedArraySignedSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit mixedArraySignedSt(const sc_bv<mixedArraySignedSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit mixedArraySignedSt(
        unsigned5bit_t unsignedVals_[3],
        signed5bit_t signedVals_[4])
    {
        memcpy(&unsignedVals, &unsignedVals_, sizeof(unsignedVals));
        memcpy(&signedVals, &signedVals_, sizeof(signedVals));
    }
    explicit mixedArraySignedSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        static_assert(std::extent_v<decltype(signedVals)> == std::extent_v<decltype(_s.signedVals)>, "mixedArraySignedSt::assignFrom: signedVals has a different array extent on the source");
        for(unsigned int i=0; i<4; i++) {
            assign_field_bits(signedVals[i], _s.signedVals[i], 5);
        }
        static_assert(std::extent_v<decltype(unsignedVals)> == std::extent_v<decltype(_s.unsignedVals)>, "mixedArraySignedSt::assignFrom: unsignedVals has a different array extent on the source");
        for(unsigned int i=0; i<3; i++) {
            assign_field_bits(unsignedVals[i], _s.unsignedVals[i], 5);
        }
    }

};
struct test37BitRegSt {
    test37BitT value37; //

    test37BitRegSt() = default;

    static constexpr uint16_t _bitWidth = 37;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const test37BitRegSt & rhs) const {
        bool ret = true;
        ret = ret && (value37 == rhs.value37);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const test37BitRegSt & v, const std::string & NAME ) {
        sc_trace(tf,v.value37, NAME + ".value37");
    }
    inline friend ostream& operator << ( ostream& os,  test37BitRegSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("value37:0x{:010x}",
           (uint64_t) value37
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = value37;
    }
    inline void unpack(const _packedSt &_src)
    {
        value37 = (test37BitT)((_src) & ((1ULL << 37) - 1));
    }
    // register functions
    inline int _size(void) {return( (_bitWidth + 7) >> 4 ); }
    uint64_t _getValue(void)
    {
        uint64_t ret =
        (( value37 & ((1ULL<<37)-1) ) << 0);
        return( ret );
    }
    void _setValue(uint64_t packedValue)
    {
        value37 = ( test37BitT ) (( packedValue >> 0 ) & (( (uint64_t)1 << 37 ) - 1)) ;
        }
    inline sc_bv<test37BitRegSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<test37BitRegSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "test37BitRegSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<test37BitRegSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit test37BitRegSt(const sc_bv<test37BitRegSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit test37BitRegSt(
        test37BitT value37_) :
        value37(value37_)
    {}
    explicit test37BitRegSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(value37, _s.value37, 37);
    }

};
struct log2TestSt {
    signedLog2T signedCount; //Signed count field using widthLog2+isSigned
    bSizeIndexT index; //Index field using widthLog2minus1 type
    bSizeCountT count; //Count field using widthLog2 type

    log2TestSt() = default;

    static constexpr uint16_t _bitWidth = clog2(BSIZE+1)+1 + clog2(BSIZE) + clog2(BSIZE+1);
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint16_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const log2TestSt & rhs) const {
        bool ret = true;
        ret = ret && (count == rhs.count);
        ret = ret && (index == rhs.index);
        ret = ret && (signedCount == rhs.signedCount);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const log2TestSt & v, const std::string & NAME ) {
        sc_trace(tf,v.count, NAME + ".count");
        sc_trace(tf,v.index, NAME + ".index");
        sc_trace(tf,v.signedCount, NAME + ".signedCount");
    }
    inline friend ostream& operator << ( ostream& os,  log2TestSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("count:0x{:01x} index:0x{:01x} signedCount:0x{:02x}",
           (uint64_t) count,
           (uint64_t) index,
           (uint64_t) signedCount
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = signedCount & ((1ULL << (clog2(BSIZE+1)+1)) - 1);
        _ret |= (uint16_t)index << (5 & 15);
        _ret |= (uint16_t)count << (9 & 15);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        signedCount = (signedLog2T)((_src >> (_pos & 15)) & ((1ULL << 5) - 1));
        _pos += 5;
        // Sign extension for signed type
        if (signedCount & (1ULL << (clog2(BSIZE+1)+1 - 1))) {
            signedCount = (signedLog2T)(signedCount | ~((1ULL << (clog2(BSIZE+1)+1)) - 1));
        }
        index = (bSizeIndexT)((_src >> (_pos & 15)) & ((1ULL << 4) - 1));
        _pos += 4;
        count = (bSizeCountT)((_src >> (_pos & 15)) & ((1ULL << 4) - 1));
    }
    inline sc_bv<log2TestSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<log2TestSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "log2TestSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<log2TestSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit log2TestSt(const sc_bv<log2TestSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit log2TestSt(
        signedLog2T signedCount_,
        bSizeIndexT index_,
        bSizeCountT count_) :
        signedCount(signedCount_),
        index(index_),
        count(count_)
    {}
    explicit log2TestSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(count, _s.count, clog2(BSIZE+1));
        assign_field_bits(index, _s.index, clog2(BSIZE));
        assign_field_bits(signedCount, _s.signedCount, clog2(BSIZE+1)+1);
    }

};
struct nestedLog2St {
    log2TestSt log2Data; //Nested struct with widthLog2 fields
    threeBitT tag; //A plain 3-bit tag

    nestedLog2St() = default;

    static constexpr uint16_t _bitWidth = log2TestSt::_bitWidth + 3;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint16_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const nestedLog2St & rhs) const {
        bool ret = true;
        ret = ret && (tag == rhs.tag);
        ret = ret && (log2Data == rhs.log2Data);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const nestedLog2St & v, const std::string & NAME ) {
        sc_trace(tf,v.tag, NAME + ".tag");
        sc_trace(tf,v.log2Data, NAME + ".log2Data");
    }
    inline friend ostream& operator << ( ostream& os,  nestedLog2St const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("tag:0x{:01x} log2Data:<{}>",
           (uint64_t) tag,
           log2Data.prt(all)
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        {
            log2TestSt::_packedSt _tmp{0};
            log2Data.pack(_tmp);
            _ret |= (uint16_t)_tmp << (0 & 15);
        }
        _ret |= (uint16_t)tag << (13 & 15);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        {
            log2Data.unpack((log2TestSt::_packedSt)(_src));
        }
        _pos += log2TestSt::_bitWidth;
        tag = (threeBitT)((_src >> (_pos & 15)) & ((1ULL << 3) - 1));
    }
    inline sc_bv<nestedLog2St::_bitWidth> sc_pack(void) const
    {
        sc_bv<nestedLog2St::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "nestedLog2St", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<nestedLog2St::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit nestedLog2St(const sc_bv<nestedLog2St::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit nestedLog2St(
        log2TestSt log2Data_,
        threeBitT tag_) :
        log2Data(log2Data_),
        tag(tag_)
    {}
    explicit nestedLog2St(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(tag, _s.tag, 3);
        log2Data.assignFrom(_s.log2Data);
    }

};
struct wideLog2St {
    log2TestSt nested; //Nested log2 struct
    apbAddrT addr; //Address
    fourBitT flags; //Flags
    threeBitT tag; //Tag
    signedLog2T signedB; //Signed count B
    signedLog2T signedA; //Signed count A
    bSizeIndexT indexB; //Index field B
    bSizeIndexT indexA[ASIZE2]; //Index field A
    bSizeCountT countB; //Count field B
    bSizeCountT countA; //Count field A

    wideLog2St() = default;

    static constexpr uint16_t _bitWidth = log2TestSt::_bitWidth + DWORD + 4 + 3 + clog2(BSIZE+1)+1 + clog2(BSIZE+1)+1
                                          + clog2(BSIZE) + clog2(BSIZE)*ASIZE2 + clog2(BSIZE+1) + clog2(BSIZE+1);
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt[2];
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const wideLog2St & rhs) const {
        bool ret = true;
        ret = ret && (countA == rhs.countA);
        ret = ret && (countB == rhs.countB);
        for(unsigned int i=0; i<ASIZE2; i++) {
            ret = ret && (indexA[i] == rhs.indexA[i]);
        }
        ret = ret && (indexB == rhs.indexB);
        ret = ret && (signedA == rhs.signedA);
        ret = ret && (signedB == rhs.signedB);
        ret = ret && (tag == rhs.tag);
        ret = ret && (flags == rhs.flags);
        ret = ret && (addr == rhs.addr);
        ret = ret && (nested == rhs.nested);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const wideLog2St & v, const std::string & NAME ) {
        sc_trace(tf,v.countA, NAME + ".countA");
        sc_trace(tf,v.countB, NAME + ".countB");
        for(unsigned int i=0; i<ASIZE2; i++) {
            sc_trace(tf,v.indexA[i], NAME + ".indexA[i]");
        }
        sc_trace(tf,v.indexB, NAME + ".indexB");
        sc_trace(tf,v.signedA, NAME + ".signedA");
        sc_trace(tf,v.signedB, NAME + ".signedB");
        sc_trace(tf,v.tag, NAME + ".tag");
        sc_trace(tf,v.flags, NAME + ".flags");
        sc_trace(tf,v.addr, NAME + ".addr");
        sc_trace(tf,v.nested, NAME + ".nested");
    }
    inline friend ostream& operator << ( ostream& os,  wideLog2St const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("countA:0x{:01x} countB:0x{:01x} indexA[0:1]: {} indexB:0x{:01x} signedA:0x{:02x} signedB:0x{:02x} tag:0x{:01x} flags:0x{:01x} addr:0x{:08x} nested:<{}>",
           (uint64_t) countA,
           (uint64_t) countB,
           staticArrayPrt<bSizeIndexT, ASIZE2>(indexA, all),
           (uint64_t) indexB,
           (uint64_t) signedA,
           (uint64_t) signedB,
           (uint64_t) tag,
           (uint64_t) flags,
           (uint64_t) addr,
           nested.prt(all)
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        {
            log2TestSt::_packedSt _tmp{0};
            nested.pack(_tmp);
            _ret[ 0 ] |= (uint64_t)_tmp << 0;
        }
        _ret[ 0 ] |= (uint64_t)addr << (13 & 63);
        _ret[ 0 ] |= (uint64_t)flags << (45 & 63);
        _ret[ 0 ] |= (uint64_t)tag << (49 & 63);
        _ret[ 0 ] |= ((uint64_t)(signedB & ((1ULL << (clog2(BSIZE+1)+1)) - 1))) << (52 & 63);
        _ret[ 0 ] |= ((uint64_t)(signedA & ((1ULL << (clog2(BSIZE+1)+1)) - 1))) << (57 & 63);
        pack_bits((uint64_t *)&_ret, 62, indexB, clog2(BSIZE));
        uint16_t _pos{66};
        for(unsigned int i=0; i<ASIZE2; i++) {
            pack_bits((uint64_t *)&_ret, _pos, indexA[i], clog2(BSIZE));
            _pos += clog2(BSIZE);
        }
        pack_bits((uint64_t *)&_ret, 74, countB, clog2(BSIZE+1));
        pack_bits((uint64_t *)&_ret, 78, countA, clog2(BSIZE+1));
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        {
            nested.unpack((log2TestSt::_packedSt)(_src[ _pos >> 6 ]));
        }
        _pos += log2TestSt::_bitWidth;
        addr = (apbAddrT)((_src[ _pos >> 6 ] >> (_pos & 63)) & ((1ULL << 32) - 1));
        _pos += 32;
        flags = (fourBitT)((_src[ _pos >> 6 ] >> (_pos & 63)) & ((1ULL << 4) - 1));
        _pos += 4;
        tag = (threeBitT)((_src[ _pos >> 6 ] >> (_pos & 63)) & ((1ULL << 3) - 1));
        _pos += 3;
        signedB = (signedLog2T)((_src[ _pos >> 6 ] >> (_pos & 63)) & ((1ULL << 5) - 1));
        _pos += 5;
        // Sign extension for signed type
        if (signedB & (1ULL << (clog2(BSIZE+1)+1 - 1))) {
            signedB = (signedLog2T)(signedB | ~((1ULL << (clog2(BSIZE+1)+1)) - 1));
        }
        signedA = (signedLog2T)((_src[ _pos >> 6 ] >> (_pos & 63)) & ((1ULL << 5) - 1));
        _pos += 5;
        // Sign extension for signed type
        if (signedA & (1ULL << (clog2(BSIZE+1)+1 - 1))) {
            signedA = (signedLog2T)(signedA | ~((1ULL << (clog2(BSIZE+1)+1)) - 1));
        }
        indexB = (bSizeIndexT)((_src[ _pos >> 6 ] >> (_pos & 63)) & ((1ULL << 4) - 1));
        _pos += 2;
        indexB = (bSizeIndexT)(indexB | ((_src[ _pos >> 6 ] << 2) & ((1ULL << 4) - 1)));
        _pos += 2;
        for(unsigned int i=0; i<ASIZE2; i++) {
            uint16_t _bits = clog2(BSIZE);
            uint16_t _consume;
            _consume = std::min(_bits, (uint16_t)(64-(_pos & 63)));
            indexA[i] = (bSizeIndexT)((_src[ _pos >> 6 ] >> (_pos & 63)) & ((1ULL << 4) - 1));
            _pos += _consume;
            _bits -= _consume;
            if ((_bits > 0) && (_consume != 64)) {
                indexA[i] = (bSizeIndexT)(indexA[i] | ((_src[ _pos >> 6 ] << _consume) & ((1ULL << 4) - 1)));
                _pos += _bits;
            }
        }
        countB = (bSizeCountT)((_src[ _pos >> 6 ] >> (_pos & 63)) & ((1ULL << 4) - 1));
        _pos += 4;
        countA = (bSizeCountT)((_src[ _pos >> 6 ] >> (_pos & 63)) & ((1ULL << 4) - 1));
    }
    inline sc_bv<wideLog2St::_bitWidth> sc_pack(void) const
    {
        sc_bv<wideLog2St::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)(_packed[i >> 1] >> ((i & 1) * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "wideLog2St", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<wideLog2St::_bitWidth> &packed_data)
    {
        _packedSt _words{};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _words[i >> 1] |= (uint64_t)packed_data.get_word(i) << ((i & 1) * 32);
        }
        unpack(_words);
    }
    explicit wideLog2St(const sc_bv<wideLog2St::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit wideLog2St(
        log2TestSt nested_,
        apbAddrT addr_,
        fourBitT flags_,
        threeBitT tag_,
        signedLog2T signedB_,
        signedLog2T signedA_,
        bSizeIndexT indexB_,
        bSizeIndexT indexA_[ASIZE2],
        bSizeCountT countB_,
        bSizeCountT countA_) :
        nested(nested_),
        addr(addr_),
        flags(flags_),
        tag(tag_),
        signedB(signedB_),
        signedA(signedA_),
        indexB(indexB_),
        countB(countB_),
        countA(countA_)
    {
        memcpy(&indexA, &indexA_, sizeof(indexA));
    }
    explicit wideLog2St(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(countA, _s.countA, clog2(BSIZE+1));
        assign_field_bits(countB, _s.countB, clog2(BSIZE+1));
        static_assert(std::extent_v<decltype(indexA)> == std::extent_v<decltype(_s.indexA)>, "wideLog2St::assignFrom: indexA has a different array extent on the source");
        for(unsigned int i=0; i<ASIZE2; i++) {
            assign_field_bits(indexA[i], _s.indexA[i], clog2(BSIZE));
        }
        assign_field_bits(indexB, _s.indexB, clog2(BSIZE));
        assign_field_bits(signedA, _s.signedA, clog2(BSIZE+1)+1);
        assign_field_bits(signedB, _s.signedB, clog2(BSIZE+1)+1);
        assign_field_bits(tag, _s.tag, 3);
        assign_field_bits(flags, _s.flags, 4);
        assign_field_bits(addr, _s.addr, DWORD);
        nested.assignFrom(_s.nested);
    }

};
} // namespace mixed_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsHeader
export namespace mixed_ns {
inline sc_bv<aSt::_bitWidth> testRefPack(const aSt &x);
inline void testRefUnpack(aSt &x, const sc_bv<aSt::_bitWidth> &packed_data);
inline sc_bv<aASt::_bitWidth> testRefPack(const aASt &x);
inline void testRefUnpack(aASt &x, const sc_bv<aASt::_bitWidth> &packed_data);
inline sc_bv<aRegSt::_bitWidth> testRefPack(const aRegSt &x);
inline void testRefUnpack(aRegSt &x, const sc_bv<aRegSt::_bitWidth> &packed_data);
inline sc_bv<dRegSt::_bitWidth> testRefPack(const dRegSt &x);
inline void testRefUnpack(dRegSt &x, const sc_bv<dRegSt::_bitWidth> &packed_data);
inline sc_bv<dSt::_bitWidth> testRefPack(const dSt &x);
inline void testRefUnpack(dSt &x, const sc_bv<dSt::_bitWidth> &packed_data);
inline sc_bv<bigSt::_bitWidth> testRefPack(const bigSt &x);
inline void testRefUnpack(bigSt &x, const sc_bv<bigSt::_bitWidth> &packed_data);
inline sc_bv<nestedSt::_bitWidth> testRefPack(const nestedSt &x);
inline void testRefUnpack(nestedSt &x, const sc_bv<nestedSt::_bitWidth> &packed_data);
inline sc_bv<bSizeRegSt::_bitWidth> testRefPack(const bSizeRegSt &x);
inline void testRefUnpack(bSizeRegSt &x, const sc_bv<bSizeRegSt::_bitWidth> &packed_data);
inline sc_bv<bSizeSt::_bitWidth> testRefPack(const bSizeSt &x);
inline void testRefUnpack(bSizeSt &x, const sc_bv<bSizeSt::_bitWidth> &packed_data);
inline sc_bv<apbAddrSt::_bitWidth> testRefPack(const apbAddrSt &x);
inline void testRefUnpack(apbAddrSt &x, const sc_bv<apbAddrSt::_bitWidth> &packed_data);
inline sc_bv<apbDataSt::_bitWidth> testRefPack(const apbDataSt &x);
inline void testRefUnpack(apbDataSt &x, const sc_bv<apbDataSt::_bitWidth> &packed_data);
inline sc_bv<cSt::_bitWidth> testRefPack(const cSt &x);
inline void testRefUnpack(cSt &x, const sc_bv<cSt::_bitWidth> &packed_data);
inline sc_bv<test1St::_bitWidth> testRefPack(const test1St &x);
inline void testRefUnpack(test1St &x, const sc_bv<test1St::_bitWidth> &packed_data);
inline sc_bv<test2St::_bitWidth> testRefPack(const test2St &x);
inline void testRefUnpack(test2St &x, const sc_bv<test2St::_bitWidth> &packed_data);
inline sc_bv<test3St::_bitWidth> testRefPack(const test3St &x);
inline void testRefUnpack(test3St &x, const sc_bv<test3St::_bitWidth> &packed_data);
inline sc_bv<test4St::_bitWidth> testRefPack(const test4St &x);
inline void testRefUnpack(test4St &x, const sc_bv<test4St::_bitWidth> &packed_data);
inline sc_bv<test5St::_bitWidth> testRefPack(const test5St &x);
inline void testRefUnpack(test5St &x, const sc_bv<test5St::_bitWidth> &packed_data);
inline sc_bv<test6St::_bitWidth> testRefPack(const test6St &x);
inline void testRefUnpack(test6St &x, const sc_bv<test6St::_bitWidth> &packed_data);
inline sc_bv<test7St::_bitWidth> testRefPack(const test7St &x);
inline void testRefUnpack(test7St &x, const sc_bv<test7St::_bitWidth> &packed_data);
inline sc_bv<test8St::_bitWidth> testRefPack(const test8St &x);
inline void testRefUnpack(test8St &x, const sc_bv<test8St::_bitWidth> &packed_data);
inline sc_bv<test9St::_bitWidth> testRefPack(const test9St &x);
inline void testRefUnpack(test9St &x, const sc_bv<test9St::_bitWidth> &packed_data);
inline sc_bv<signedTestSt::_bitWidth> testRefPack(const signedTestSt &x);
inline void testRefUnpack(signedTestSt &x, const sc_bv<signedTestSt::_bitWidth> &packed_data);
inline sc_bv<mixedSignedSt::_bitWidth> testRefPack(const mixedSignedSt &x);
inline void testRefUnpack(mixedSignedSt &x, const sc_bv<mixedSignedSt::_bitWidth> &packed_data);
inline sc_bv<signedArraySt::_bitWidth> testRefPack(const signedArraySt &x);
inline void testRefUnpack(signedArraySt &x, const sc_bv<signedArraySt::_bitWidth> &packed_data);
inline sc_bv<nonByteAlignedSignedSt::_bitWidth> testRefPack(const nonByteAlignedSignedSt &x);
inline void testRefUnpack(nonByteAlignedSignedSt &x, const sc_bv<nonByteAlignedSignedSt::_bitWidth> &packed_data);
inline sc_bv<complexMixedSt::_bitWidth> testRefPack(const complexMixedSt &x);
inline void testRefUnpack(complexMixedSt &x, const sc_bv<complexMixedSt::_bitWidth> &packed_data);
inline sc_bv<edgeCaseSignedSt::_bitWidth> testRefPack(const edgeCaseSignedSt &x);
inline void testRefUnpack(edgeCaseSignedSt &x, const sc_bv<edgeCaseSignedSt::_bitWidth> &packed_data);
inline sc_bv<mixedArraySignedSt::_bitWidth> testRefPack(const mixedArraySignedSt &x);
inline void testRefUnpack(mixedArraySignedSt &x, const sc_bv<mixedArraySignedSt::_bitWidth> &packed_data);
inline sc_bv<test37BitRegSt::_bitWidth> testRefPack(const test37BitRegSt &x);
inline void testRefUnpack(test37BitRegSt &x, const sc_bv<test37BitRegSt::_bitWidth> &packed_data);
inline sc_bv<log2TestSt::_bitWidth> testRefPack(const log2TestSt &x);
inline void testRefUnpack(log2TestSt &x, const sc_bv<log2TestSt::_bitWidth> &packed_data);
inline sc_bv<nestedLog2St::_bitWidth> testRefPack(const nestedLog2St &x);
inline void testRefUnpack(nestedLog2St &x, const sc_bv<nestedLog2St::_bitWidth> &packed_data);
inline sc_bv<wideLog2St::_bitWidth> testRefPack(const wideLog2St &x);
inline void testRefUnpack(wideLog2St &x, const sc_bv<wideLog2St::_bitWidth> &packed_data);
inline sc_bv<aSt::_bitWidth> testRefPack(const aSt &x)
{
    sc_bv<aSt::_bitWidth> packed_data;
    packed_data.range(0+2-1, 0) = x.variablea2;
    for(unsigned int i=0; i<ASIZE2; i++) {
        packed_data.range(2+i*ASIZE+ASIZE-1, 2+i*ASIZE) = x.variablea[i];
    }
    return packed_data;
}
inline void testRefUnpack(aSt &x, const sc_bv<aSt::_bitWidth> &packed_data)
{
    x.variablea2 = (twoBitT) packed_data.range(0+2-1, 0).to_uint64();
    for(unsigned int i=0; i<ASIZE2; i++) {
        x.variablea[i] = (aSizeT) packed_data.range(2+i*ASIZE+ASIZE-1, 2+i*ASIZE).to_uint64();
    }
}
inline sc_bv<aASt::_bitWidth> testRefPack(const aASt &x)
{
    sc_bv<aASt::_bitWidth> packed_data;
    packed_data.range(0+ASIZE-1, 0) = x.variablea;
    return packed_data;
}
inline void testRefUnpack(aASt &x, const sc_bv<aASt::_bitWidth> &packed_data)
{
    x.variablea = (aSizeT) packed_data.range(0+ASIZE-1, 0).to_uint64();
}
inline sc_bv<aRegSt::_bitWidth> testRefPack(const aRegSt &x)
{
    sc_bv<aRegSt::_bitWidth> packed_data;
    packed_data.range(0+7-1, 0) = x.a;
    return packed_data;
}
inline void testRefUnpack(aRegSt &x, const sc_bv<aRegSt::_bitWidth> &packed_data)
{
    x.a = (sevenBitT) packed_data.range(0+7-1, 0).to_uint64();
}
inline sc_bv<dRegSt::_bitWidth> testRefPack(const dRegSt &x)
{
    sc_bv<dRegSt::_bitWidth> packed_data;
    packed_data.range(0+7-1, 0) = x.d;
    return packed_data;
}
inline void testRefUnpack(dRegSt &x, const sc_bv<dRegSt::_bitWidth> &packed_data)
{
    x.d = (sevenBitT) packed_data.range(0+7-1, 0).to_uint64();
}
inline sc_bv<dSt::_bitWidth> testRefPack(const dSt &x)
{
    sc_bv<dSt::_bitWidth> packed_data;
    packed_data.range(0+4-1, 0) = x.variabled2;
    packed_data.range(4+3-1, 4) = x.variabled;
    return packed_data;
}
inline void testRefUnpack(dSt &x, const sc_bv<dSt::_bitWidth> &packed_data)
{
    x.variabled2 = (fourBitT) packed_data.range(0+4-1, 0).to_uint64();
    x.variabled = (threeBitT) packed_data.range(4+3-1, 4).to_uint64();
}
inline sc_bv<bigSt::_bitWidth> testRefPack(const bigSt &x)
{
    sc_bv<bigSt::_bitWidth> packed_data;
    packed_data.range(0+64-1, 0) = x.big;
    return packed_data;
}
inline void testRefUnpack(bigSt &x, const sc_bv<bigSt::_bitWidth> &packed_data)
{
    x.big = (bigT) packed_data.range(0+64-1, 0).to_uint64();
}
inline sc_bv<nestedSt::_bitWidth> testRefPack(const nestedSt &x)
{
    sc_bv<nestedSt::_bitWidth> packed_data;
    for(unsigned int i=0; i<2; i++) {
        packed_data.range(0+i*seeSt::_bitWidth+seeSt::_bitWidth-1, 0+i*seeSt::_bitWidth) = testRefPack(x.joe[i]);
    }
    packed_data.range(10+dSt::_bitWidth-1, 10) = testRefPack(x.bob);
    packed_data.range(17+ASIZE-1, 17) = x.variablea;
    return packed_data;
}
inline void testRefUnpack(nestedSt &x, const sc_bv<nestedSt::_bitWidth> &packed_data)
{
    for(unsigned int i=0; i<2; i++) {
        testRefUnpack(x.joe[i], packed_data.range(0+i*seeSt::_bitWidth+seeSt::_bitWidth-1, 0+i*seeSt::_bitWidth));
    }
    testRefUnpack(x.bob, packed_data.range(10+dSt::_bitWidth-1, 10));
    x.variablea = (aSizeT) packed_data.range(17+ASIZE-1, 17).to_uint64();
}
inline sc_bv<bSizeRegSt::_bitWidth> testRefPack(const bSizeRegSt &x)
{
    sc_bv<bSizeRegSt::_bitWidth> packed_data;
    packed_data.range(0+BSIZE_LOG2-1, 0) = x.index;
    return packed_data;
}
inline void testRefUnpack(bSizeRegSt &x, const sc_bv<bSizeRegSt::_bitWidth> &packed_data)
{
    x.index = (bSizeT) packed_data.range(0+BSIZE_LOG2-1, 0).to_uint64();
}
inline sc_bv<bSizeSt::_bitWidth> testRefPack(const bSizeSt &x)
{
    sc_bv<bSizeSt::_bitWidth> packed_data;
    packed_data.range(0+BSIZE_LOG2-1, 0) = x.index;
    return packed_data;
}
inline void testRefUnpack(bSizeSt &x, const sc_bv<bSizeSt::_bitWidth> &packed_data)
{
    x.index = (bSizeT) packed_data.range(0+BSIZE_LOG2-1, 0).to_uint64();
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
inline sc_bv<cSt::_bitWidth> testRefPack(const cSt &x)
{
    sc_bv<cSt::_bitWidth> packed_data;
    for(unsigned int i=0; i<5; i++) {
        packed_data.range(0+i*7+7-1, 0+i*7) = x.sevenBitArray[i];
    }
    return packed_data;
}
inline void testRefUnpack(cSt &x, const sc_bv<cSt::_bitWidth> &packed_data)
{
    for(unsigned int i=0; i<5; i++) {
        x.sevenBitArray[i] = (sevenBitT) packed_data.range(0+i*7+7-1, 0+i*7).to_uint64();
    }
}
inline sc_bv<test1St::_bitWidth> testRefPack(const test1St &x)
{
    sc_bv<test1St::_bitWidth> packed_data;
    for(unsigned int i=0; i<5; i++) {
        packed_data.range(0+i*7+7-1, 0+i*7) = x.sevenBitArray2[i];
    }
    for(unsigned int i=0; i<5; i++) {
        packed_data.range(35+i*7+7-1, 35+i*7) = x.sevenBitArray[i];
    }
    return packed_data;
}
inline void testRefUnpack(test1St &x, const sc_bv<test1St::_bitWidth> &packed_data)
{
    for(unsigned int i=0; i<5; i++) {
        x.sevenBitArray2[i] = (sevenBitT) packed_data.range(0+i*7+7-1, 0+i*7).to_uint64();
    }
    for(unsigned int i=0; i<5; i++) {
        x.sevenBitArray[i] = (sevenBitT) packed_data.range(35+i*7+7-1, 35+i*7).to_uint64();
    }
}
inline sc_bv<test2St::_bitWidth> testRefPack(const test2St &x)
{
    sc_bv<test2St::_bitWidth> packed_data;
    for(unsigned int i=0; i<5; i++) {
        packed_data.range(0+i*cSt::_bitWidth+cSt::_bitWidth-1, 0+i*cSt::_bitWidth) = testRefPack(x.thirtyFiveBitArray[i]);
    }
    return packed_data;
}
inline void testRefUnpack(test2St &x, const sc_bv<test2St::_bitWidth> &packed_data)
{
    for(unsigned int i=0; i<5; i++) {
        testRefUnpack(x.thirtyFiveBitArray[i], packed_data.range(0+i*cSt::_bitWidth+cSt::_bitWidth-1, 0+i*cSt::_bitWidth));
    }
}
inline sc_bv<test3St::_bitWidth> testRefPack(const test3St &x)
{
    sc_bv<test3St::_bitWidth> packed_data;
    for(unsigned int i=0; i<5; i++) {
        packed_data.range(0+i*aRegSt::_bitWidth+aRegSt::_bitWidth-1, 0+i*aRegSt::_bitWidth) = testRefPack(x.sevenBitArray[i]);
    }
    return packed_data;
}
inline void testRefUnpack(test3St &x, const sc_bv<test3St::_bitWidth> &packed_data)
{
    for(unsigned int i=0; i<5; i++) {
        testRefUnpack(x.sevenBitArray[i], packed_data.range(0+i*aRegSt::_bitWidth+aRegSt::_bitWidth-1, 0+i*aRegSt::_bitWidth));
    }
}
inline sc_bv<test4St::_bitWidth> testRefPack(const test4St &x)
{
    sc_bv<test4St::_bitWidth> packed_data;
    packed_data.range(0+aRegSt::_bitWidth-1, 0) = testRefPack(x.sevenBitArray);
    return packed_data;
}
inline void testRefUnpack(test4St &x, const sc_bv<test4St::_bitWidth> &packed_data)
{
    testRefUnpack(x.sevenBitArray, packed_data.range(0+aRegSt::_bitWidth-1, 0));
}
inline sc_bv<test5St::_bitWidth> testRefPack(const test5St &x)
{
    sc_bv<test5St::_bitWidth> packed_data;
    for(unsigned int i=0; i<10; i++) {
        packed_data.range(0+i*aRegSt::_bitWidth+aRegSt::_bitWidth-1, 0+i*aRegSt::_bitWidth) = testRefPack(x.sevenBitArray[i]);
    }
    return packed_data;
}
inline void testRefUnpack(test5St &x, const sc_bv<test5St::_bitWidth> &packed_data)
{
    for(unsigned int i=0; i<10; i++) {
        testRefUnpack(x.sevenBitArray[i], packed_data.range(0+i*aRegSt::_bitWidth+aRegSt::_bitWidth-1, 0+i*aRegSt::_bitWidth));
    }
}
inline sc_bv<test6St::_bitWidth> testRefPack(const test6St &x)
{
    sc_bv<test6St::_bitWidth> packed_data;
    packed_data.range(0+test1St::_bitWidth-1, 0) = testRefPack(x.largeStruct);
    return packed_data;
}
inline void testRefUnpack(test6St &x, const sc_bv<test6St::_bitWidth> &packed_data)
{
    testRefUnpack(x.largeStruct, packed_data.range(0+test1St::_bitWidth-1, 0));
}
inline sc_bv<test7St::_bitWidth> testRefPack(const test7St &x)
{
    sc_bv<test7St::_bitWidth> packed_data;
    for(unsigned int i=0; i<5; i++) {
        packed_data.range(0+i*test1St::_bitWidth+test1St::_bitWidth-1, 0+i*test1St::_bitWidth) = testRefPack(x.largeStruct[i]);
    }
    return packed_data;
}
inline void testRefUnpack(test7St &x, const sc_bv<test7St::_bitWidth> &packed_data)
{
    for(unsigned int i=0; i<5; i++) {
        testRefUnpack(x.largeStruct[i], packed_data.range(0+i*test1St::_bitWidth+test1St::_bitWidth-1, 0+i*test1St::_bitWidth));
    }
}
inline sc_bv<test8St::_bitWidth> testRefPack(const test8St &x)
{
    sc_bv<test8St::_bitWidth> packed_data;
    for(unsigned int i=0; i<3; i++) {
        packed_data.range(0+i*16+16-1, 0+i*16) = x.words[i];
    }
    return packed_data;
}
inline void testRefUnpack(test8St &x, const sc_bv<test8St::_bitWidth> &packed_data)
{
    for(unsigned int i=0; i<3; i++) {
        x.words[i] = (wordT) packed_data.range(0+i*16+16-1, 0+i*16).to_uint64();
    }
}
inline sc_bv<test9St::_bitWidth> testRefPack(const test9St &x)
{
    sc_bv<test9St::_bitWidth> packed_data;
    for(unsigned int i=0; i<4; i++) {
        packed_data.range(0+i*test8St::_bitWidth+test8St::_bitWidth-1, 0+i*test8St::_bitWidth) = testRefPack(x.wordArray[i]);
    }
    return packed_data;
}
inline void testRefUnpack(test9St &x, const sc_bv<test9St::_bitWidth> &packed_data)
{
    for(unsigned int i=0; i<4; i++) {
        testRefUnpack(x.wordArray[i], packed_data.range(0+i*test8St::_bitWidth+test8St::_bitWidth-1, 0+i*test8St::_bitWidth));
    }
}
inline sc_bv<signedTestSt::_bitWidth> testRefPack(const signedTestSt &x)
{
    sc_bv<signedTestSt::_bitWidth> packed_data;
    packed_data.range(0+2-1, 0) = x.unsignedValue;
    packed_data.range(2+8-1, 2) = x.signedValue;
    return packed_data;
}
inline void testRefUnpack(signedTestSt &x, const sc_bv<signedTestSt::_bitWidth> &packed_data)
{
    x.unsignedValue = (twoBitT) packed_data.range(0+2-1, 0).to_uint64();
    x.signedValue = (signedByte_t) packed_data.range(2+8-1, 2).to_uint64();
    // Sign extension for signed type
    if (x.signedValue & (1ULL << (8 - 1))) {
        x.signedValue = (signedByte_t)(x.signedValue | ~((1ULL << (8)) - 1));
    }
}
inline sc_bv<mixedSignedSt::_bitWidth> testRefPack(const mixedSignedSt &x)
{
    sc_bv<mixedSignedSt::_bitWidth> packed_data;
    packed_data.range(0+4-1, 0) = x.flags;
    packed_data.range(4+8-1, 4) = x.offset;
    packed_data.range(12+16-1, 12) = x.temp;
    return packed_data;
}
inline void testRefUnpack(mixedSignedSt &x, const sc_bv<mixedSignedSt::_bitWidth> &packed_data)
{
    x.flags = (fourBitT) packed_data.range(0+4-1, 0).to_uint64();
    x.offset = (signedByte_t) packed_data.range(4+8-1, 4).to_uint64();
    // Sign extension for signed type
    if (x.offset & (1ULL << (8 - 1))) {
        x.offset = (signedByte_t)(x.offset | ~((1ULL << (8)) - 1));
    }
    x.temp = (signedWord_t) packed_data.range(12+16-1, 12).to_uint64();
    // Sign extension for signed type
    if (x.temp & (1ULL << (16 - 1))) {
        x.temp = (signedWord_t)(x.temp | ~((1ULL << (16)) - 1));
    }
}
inline sc_bv<signedArraySt::_bitWidth> testRefPack(const signedArraySt &x)
{
    sc_bv<signedArraySt::_bitWidth> packed_data;
    for(unsigned int i=0; i<3; i++) {
        packed_data.range(0+i*4+4-1, 0+i*4) = x.values[i];
    }
    return packed_data;
}
inline void testRefUnpack(signedArraySt &x, const sc_bv<signedArraySt::_bitWidth> &packed_data)
{
    for(unsigned int i=0; i<3; i++) {
        x.values[i] = (signedNibble_t) packed_data.range(0+i*4+4-1, 0+i*4).to_uint64();
        // Sign extension for signed type
        if (x.values[i] & (1ULL << (4 - 1))) {
            x.values[i] = (signedNibble_t)(x.values[i] | ~((1ULL << (4)) - 1));
        }
    }
}
inline sc_bv<nonByteAlignedSignedSt::_bitWidth> testRefPack(const nonByteAlignedSignedSt &x)
{
    sc_bv<nonByteAlignedSignedSt::_bitWidth> packed_data;
    packed_data.range(0+3-1, 0) = x.field4;
    packed_data.range(3+5-1, 3) = x.field3;
    packed_data.range(8+5-1, 8) = x.field2;
    packed_data.range(13+3-1, 13) = x.field1;
    return packed_data;
}
inline void testRefUnpack(nonByteAlignedSignedSt &x, const sc_bv<nonByteAlignedSignedSt::_bitWidth> &packed_data)
{
    x.field4 = (threeBitT) packed_data.range(0+3-1, 0).to_uint64();
    x.field3 = (signed5bit_t) packed_data.range(3+5-1, 3).to_uint64();
    // Sign extension for signed type
    if (x.field3 & (1ULL << (5 - 1))) {
        x.field3 = (signed5bit_t)(x.field3 | ~((1ULL << (5)) - 1));
    }
    x.field2 = (unsigned5bit_t) packed_data.range(8+5-1, 8).to_uint64();
    x.field1 = (signed3bit_t) packed_data.range(13+3-1, 13).to_uint64();
    // Sign extension for signed type
    if (x.field1 & (1ULL << (3 - 1))) {
        x.field1 = (signed3bit_t)(x.field1 | ~((1ULL << (3)) - 1));
    }
}
inline sc_bv<complexMixedSt::_bitWidth> testRefPack(const complexMixedSt &x)
{
    sc_bv<complexMixedSt::_bitWidth> packed_data;
    packed_data.range(0+8-1, 0) = x.signedE;
    packed_data.range(8+4-1, 8) = x.unsignedD;
    packed_data.range(12+11-1, 12) = x.signedC;
    packed_data.range(23+9-1, 23) = x.unsignedB;
    packed_data.range(32+7-1, 32) = x.signedA;
    return packed_data;
}
inline void testRefUnpack(complexMixedSt &x, const sc_bv<complexMixedSt::_bitWidth> &packed_data)
{
    x.signedE = (signedByte_t) packed_data.range(0+8-1, 0).to_uint64();
    // Sign extension for signed type
    if (x.signedE & (1ULL << (8 - 1))) {
        x.signedE = (signedByte_t)(x.signedE | ~((1ULL << (8)) - 1));
    }
    x.unsignedD = (fourBitT) packed_data.range(8+4-1, 8).to_uint64();
    x.signedC = (signed11bit_t) packed_data.range(12+11-1, 12).to_uint64();
    // Sign extension for signed type
    if (x.signedC & (1ULL << (11 - 1))) {
        x.signedC = (signed11bit_t)(x.signedC | ~((1ULL << (11)) - 1));
    }
    x.unsignedB = (unsigned9bit_t) packed_data.range(23+9-1, 23).to_uint64();
    x.signedA = (signed7bit_t) packed_data.range(32+7-1, 32).to_uint64();
    // Sign extension for signed type
    if (x.signedA & (1ULL << (7 - 1))) {
        x.signedA = (signed7bit_t)(x.signedA | ~((1ULL << (7)) - 1));
    }
}
inline sc_bv<edgeCaseSignedSt::_bitWidth> testRefPack(const edgeCaseSignedSt &x)
{
    sc_bv<edgeCaseSignedSt::_bitWidth> packed_data;
    packed_data.range(0+16-1, 0) = x.largeVal;
    packed_data.range(16+11-1, 16) = x.mediumVal;
    packed_data.range(27+4-1, 27) = x.smallVal;
    packed_data.range(31+3-1, 31) = x.tiny;
    return packed_data;
}
inline void testRefUnpack(edgeCaseSignedSt &x, const sc_bv<edgeCaseSignedSt::_bitWidth> &packed_data)
{
    x.largeVal = (signedWord_t) packed_data.range(0+16-1, 0).to_uint64();
    // Sign extension for signed type
    if (x.largeVal & (1ULL << (16 - 1))) {
        x.largeVal = (signedWord_t)(x.largeVal | ~((1ULL << (16)) - 1));
    }
    x.mediumVal = (signed11bit_t) packed_data.range(16+11-1, 16).to_uint64();
    // Sign extension for signed type
    if (x.mediumVal & (1ULL << (11 - 1))) {
        x.mediumVal = (signed11bit_t)(x.mediumVal | ~((1ULL << (11)) - 1));
    }
    x.smallVal = (signedNibble_t) packed_data.range(27+4-1, 27).to_uint64();
    // Sign extension for signed type
    if (x.smallVal & (1ULL << (4 - 1))) {
        x.smallVal = (signedNibble_t)(x.smallVal | ~((1ULL << (4)) - 1));
    }
    x.tiny = (signed3bit_t) packed_data.range(31+3-1, 31).to_uint64();
    // Sign extension for signed type
    if (x.tiny & (1ULL << (3 - 1))) {
        x.tiny = (signed3bit_t)(x.tiny | ~((1ULL << (3)) - 1));
    }
}
inline sc_bv<mixedArraySignedSt::_bitWidth> testRefPack(const mixedArraySignedSt &x)
{
    sc_bv<mixedArraySignedSt::_bitWidth> packed_data;
    for(unsigned int i=0; i<3; i++) {
        packed_data.range(0+i*5+5-1, 0+i*5) = x.unsignedVals[i];
    }
    for(unsigned int i=0; i<4; i++) {
        packed_data.range(15+i*5+5-1, 15+i*5) = x.signedVals[i];
    }
    return packed_data;
}
inline void testRefUnpack(mixedArraySignedSt &x, const sc_bv<mixedArraySignedSt::_bitWidth> &packed_data)
{
    for(unsigned int i=0; i<3; i++) {
        x.unsignedVals[i] = (unsigned5bit_t) packed_data.range(0+i*5+5-1, 0+i*5).to_uint64();
    }
    for(unsigned int i=0; i<4; i++) {
        x.signedVals[i] = (signed5bit_t) packed_data.range(15+i*5+5-1, 15+i*5).to_uint64();
        // Sign extension for signed type
        if (x.signedVals[i] & (1ULL << (5 - 1))) {
            x.signedVals[i] = (signed5bit_t)(x.signedVals[i] | ~((1ULL << (5)) - 1));
        }
    }
}
inline sc_bv<test37BitRegSt::_bitWidth> testRefPack(const test37BitRegSt &x)
{
    sc_bv<test37BitRegSt::_bitWidth> packed_data;
    packed_data.range(0+37-1, 0) = x.value37;
    return packed_data;
}
inline void testRefUnpack(test37BitRegSt &x, const sc_bv<test37BitRegSt::_bitWidth> &packed_data)
{
    x.value37 = (test37BitT) packed_data.range(0+37-1, 0).to_uint64();
}
inline sc_bv<log2TestSt::_bitWidth> testRefPack(const log2TestSt &x)
{
    sc_bv<log2TestSt::_bitWidth> packed_data;
    packed_data.range(0+clog2(BSIZE+1)+1-1, 0) = x.signedCount;
    packed_data.range(5+clog2(BSIZE)-1, 5) = x.index;
    packed_data.range(9+clog2(BSIZE+1)-1, 9) = x.count;
    return packed_data;
}
inline void testRefUnpack(log2TestSt &x, const sc_bv<log2TestSt::_bitWidth> &packed_data)
{
    x.signedCount = (signedLog2T) packed_data.range(0+clog2(BSIZE+1)+1-1, 0).to_uint64();
    // Sign extension for signed type
    if (x.signedCount & (1ULL << (clog2(BSIZE+1)+1 - 1))) {
        x.signedCount = (signedLog2T)(x.signedCount | ~((1ULL << (clog2(BSIZE+1)+1)) - 1));
    }
    x.index = (bSizeIndexT) packed_data.range(5+clog2(BSIZE)-1, 5).to_uint64();
    x.count = (bSizeCountT) packed_data.range(9+clog2(BSIZE+1)-1, 9).to_uint64();
}
inline sc_bv<nestedLog2St::_bitWidth> testRefPack(const nestedLog2St &x)
{
    sc_bv<nestedLog2St::_bitWidth> packed_data;
    packed_data.range(0+log2TestSt::_bitWidth-1, 0) = testRefPack(x.log2Data);
    packed_data.range(13+3-1, 13) = x.tag;
    return packed_data;
}
inline void testRefUnpack(nestedLog2St &x, const sc_bv<nestedLog2St::_bitWidth> &packed_data)
{
    testRefUnpack(x.log2Data, packed_data.range(0+log2TestSt::_bitWidth-1, 0));
    x.tag = (threeBitT) packed_data.range(13+3-1, 13).to_uint64();
}
inline sc_bv<wideLog2St::_bitWidth> testRefPack(const wideLog2St &x)
{
    sc_bv<wideLog2St::_bitWidth> packed_data;
    packed_data.range(0+log2TestSt::_bitWidth-1, 0) = testRefPack(x.nested);
    packed_data.range(13+DWORD-1, 13) = x.addr;
    packed_data.range(45+4-1, 45) = x.flags;
    packed_data.range(49+3-1, 49) = x.tag;
    packed_data.range(52+clog2(BSIZE+1)+1-1, 52) = x.signedB;
    packed_data.range(57+clog2(BSIZE+1)+1-1, 57) = x.signedA;
    packed_data.range(62+clog2(BSIZE)-1, 62) = x.indexB;
    for(unsigned int i=0; i<ASIZE2; i++) {
        packed_data.range(66+i*clog2(BSIZE)+clog2(BSIZE)-1, 66+i*clog2(BSIZE)) = x.indexA[i];
    }
    packed_data.range(74+clog2(BSIZE+1)-1, 74) = x.countB;
    packed_data.range(78+clog2(BSIZE+1)-1, 78) = x.countA;
    return packed_data;
}
inline void testRefUnpack(wideLog2St &x, const sc_bv<wideLog2St::_bitWidth> &packed_data)
{
    testRefUnpack(x.nested, packed_data.range(0+log2TestSt::_bitWidth-1, 0));
    x.addr = (apbAddrT) packed_data.range(13+DWORD-1, 13).to_uint64();
    x.flags = (fourBitT) packed_data.range(45+4-1, 45).to_uint64();
    x.tag = (threeBitT) packed_data.range(49+3-1, 49).to_uint64();
    x.signedB = (signedLog2T) packed_data.range(52+clog2(BSIZE+1)+1-1, 52).to_uint64();
    // Sign extension for signed type
    if (x.signedB & (1ULL << (clog2(BSIZE+1)+1 - 1))) {
        x.signedB = (signedLog2T)(x.signedB | ~((1ULL << (clog2(BSIZE+1)+1)) - 1));
    }
    x.signedA = (signedLog2T) packed_data.range(57+clog2(BSIZE+1)+1-1, 57).to_uint64();
    // Sign extension for signed type
    if (x.signedA & (1ULL << (clog2(BSIZE+1)+1 - 1))) {
        x.signedA = (signedLog2T)(x.signedA | ~((1ULL << (clog2(BSIZE+1)+1)) - 1));
    }
    x.indexB = (bSizeIndexT) packed_data.range(62+clog2(BSIZE)-1, 62).to_uint64();
    for(unsigned int i=0; i<ASIZE2; i++) {
        x.indexA[i] = (bSizeIndexT) packed_data.range(66+i*clog2(BSIZE)+clog2(BSIZE)-1, 66+i*clog2(BSIZE)).to_uint64();
    }
    x.countB = (bSizeCountT) packed_data.range(74+clog2(BSIZE+1)-1, 74).to_uint64();
    x.countA = (bSizeCountT) packed_data.range(78+clog2(BSIZE+1)-1, 78).to_uint64();
}
} // namespace mixed_ns
export namespace mixed_test_ns {
class test_mixed_structs {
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
} // namespace mixed_test_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsCPP
export namespace mixed_test_ns {
using namespace mixed_ns;
struct mixedTestConfigDefault {
    static constexpr uint32_t bob = 16;
    static constexpr uint32_t fred = 0;
};
struct mixedTestConfigMid {
    static constexpr uint32_t bob = 8;
    static constexpr uint32_t fred = 1;
};
struct mixedTestConfigMax {
    static constexpr uint32_t bob = 16;
    static constexpr uint32_t fred = 1;
};
std::string test_mixed_structs::name(void) { return "test_mixed_structs"; }
void test_mixed_structs::test(void) {
    std::vector<uint8_t> patterns{0x6a, 0xa6};
    std::vector<uint8_t> signedPatterns{0x00, 0x6a, 0xa6, 0x77, 0x88, 0x55, 0xAA, 0xFF};
    cout << "Running " << name() << endl;
    roundTrip<aSt>("aSt", patterns);
    roundTrip<aASt>("aASt", patterns);
    roundTrip<aRegSt>("aRegSt", patterns);
    roundTrip<dRegSt>("dRegSt", patterns);
    roundTrip<dSt>("dSt", patterns);
    roundTrip<bigSt>("bigSt", patterns);
    roundTrip<nestedSt>("nestedSt", patterns);
    roundTrip<bSizeRegSt>("bSizeRegSt", patterns);
    roundTrip<bSizeSt>("bSizeSt", patterns);
    roundTrip<apbAddrSt>("apbAddrSt", patterns);
    roundTrip<apbDataSt>("apbDataSt", patterns);
    roundTrip<cSt>("cSt", patterns);
    roundTrip<test1St>("test1St", patterns);
    roundTrip<test2St>("test2St", patterns);
    roundTrip<test3St>("test3St", patterns);
    roundTrip<test4St>("test4St", patterns);
    roundTrip<test5St>("test5St", patterns);
    roundTrip<test6St>("test6St", patterns);
    roundTrip<test7St>("test7St", patterns);
    roundTrip<test8St>("test8St", patterns);
    roundTrip<test9St>("test9St", patterns);
    roundTrip<signedTestSt>("signedTestSt", signedPatterns);
    roundTrip<mixedSignedSt>("mixedSignedSt", signedPatterns);
    roundTrip<signedArraySt>("signedArraySt", signedPatterns);
    roundTrip<nonByteAlignedSignedSt>("nonByteAlignedSignedSt", signedPatterns);
    roundTrip<complexMixedSt>("complexMixedSt", signedPatterns);
    roundTrip<edgeCaseSignedSt>("edgeCaseSignedSt", signedPatterns);
    roundTrip<mixedArraySignedSt>("mixedArraySignedSt", signedPatterns);
    roundTrip<test37BitRegSt>("test37BitRegSt", patterns);
    roundTrip<log2TestSt>("log2TestSt", signedPatterns);
    roundTrip<nestedLog2St>("nestedLog2St", signedPatterns);
    roundTrip<wideLog2St>("wideLog2St", signedPatterns);
}
} // namespace mixed_test_ns

// GENERATED_CODE_END
