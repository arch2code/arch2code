
// GENERATED_CODE_PARAM --project=vlFallSkip --context=../../yaml/vfs.yaml --mode=module
//

// GENERATED_CODE_BEGIN --template=moduleScaffold --section=moduleHeader
module;
#include "systemc.h"
#include "logging.h"
#include <algorithm>
#include "bitTwiddling.h"
#include "q_assert.h"

export module vlFallSkip_vfs;
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=headers

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=constants
export namespace vlFallSkip_vfs_ns {
//constants
inline constexpr uint32_t VFS_BEATS = 64;  // Beats each source sends and each sink takes

} // namespace vlFallSkip_vfs_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=types
export namespace vlFallSkip_vfs_ns {
// types
typedef uint8_t vfsByteT; // [8] Data byte
typedef uint8_t vfsBitT; // [1] One-bit level

} // namespace vlFallSkip_vfs_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=enums
export namespace vlFallSkip_vfs_ns {
// enums

} // namespace vlFallSkip_vfs_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures
export namespace vlFallSkip_vfs_ns {
// structures
struct vfsInSt {
    vfsByteT val; //Sample the source sends

    vfsInSt() {}

    static constexpr uint16_t _bitWidth = 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    inline bool operator == (const vfsInSt & rhs) const {
        bool ret = true;
        ret = ret && (val == rhs.val);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const vfsInSt & v, const std::string & NAME ) {
        sc_trace(tf,v.val, NAME + ".val");
    }
    inline friend ostream& operator << ( ostream& os,  vfsInSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("val:0x{:02x}",
           (uint64_t) val
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = val;
    }
    inline void unpack(const _packedSt &_src)
    {
        val = (vfsByteT)((_src));
    }
    inline sc_bv<vfsInSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<vfsInSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "vfsInSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<vfsInSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit vfsInSt(const sc_bv<vfsInSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit vfsInSt(
        vfsByteT val_) :
        val(val_)
    {}
    explicit vfsInSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(val, _s.val, 8);
    }

};
struct vfsOutSt {
    vfsByteT b; //Second clock-dependent value the leaf samples
    vfsByteT a; //First clock-dependent value the leaf samples
    vfsByteT cnt; //Beats the leaf has sent before this one

    vfsOutSt() {}

    static constexpr uint16_t _bitWidth = 8 + 8 + 8;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    inline bool operator == (const vfsOutSt & rhs) const {
        bool ret = true;
        ret = ret && (cnt == rhs.cnt);
        ret = ret && (a == rhs.a);
        ret = ret && (b == rhs.b);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const vfsOutSt & v, const std::string & NAME ) {
        sc_trace(tf,v.cnt, NAME + ".cnt");
        sc_trace(tf,v.a, NAME + ".a");
        sc_trace(tf,v.b, NAME + ".b");
    }
    inline friend ostream& operator << ( ostream& os,  vfsOutSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("cnt:0x{:02x} a:0x{:02x} b:0x{:02x}",
           (uint64_t) cnt,
           (uint64_t) a,
           (uint64_t) b
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = b;
        _ret |= (uint32_t)a << (8 & 31);
        _ret |= (uint32_t)cnt << (16 & 31);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        b = (vfsByteT)((_src >> (_pos & 31)) & ((1ULL << 8) - 1));
        _pos += 8;
        a = (vfsByteT)((_src >> (_pos & 31)) & ((1ULL << 8) - 1));
        _pos += 8;
        cnt = (vfsByteT)((_src >> (_pos & 31)) & ((1ULL << 8) - 1));
    }
    inline sc_bv<vfsOutSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<vfsOutSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "vfsOutSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<vfsOutSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit vfsOutSt(const sc_bv<vfsOutSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit vfsOutSt(
        vfsByteT b_,
        vfsByteT a_,
        vfsByteT cnt_) :
        b(b_),
        a(a_),
        cnt(cnt_)
    {}
    explicit vfsOutSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(cnt, _s.cnt, 8);
        assign_field_bits(a, _s.a, 8);
        assign_field_bits(b, _s.b, 8);
    }

};
struct vfsLvlSt {
    vfsBitT lvl; //Level the leaf drives from its clock logic

    vfsLvlSt() {}

    static constexpr uint16_t _bitWidth = 1;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    inline bool operator == (const vfsLvlSt & rhs) const {
        bool ret = true;
        ret = ret && (lvl == rhs.lvl);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const vfsLvlSt & v, const std::string & NAME ) {
        sc_trace(tf,v.lvl, NAME + ".lvl");
    }
    inline friend ostream& operator << ( ostream& os,  vfsLvlSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("lvl:0x{:01x}",
           (uint64_t) lvl
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = lvl;
    }
    inline void unpack(const _packedSt &_src)
    {
        lvl = (vfsBitT)((_src) & 1);
    }
    inline bool sc_pack(void) const
    {
        bool packed_data;
        packed_data = (bool) lvl;
        return packed_data;
    }
    inline void sc_unpack(bool packed_data)
    {
        lvl = (vfsBitT) packed_data;
    }
    inline void sc_unpack(const sc_bv<vfsLvlSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit vfsLvlSt(bool packed_data) { sc_unpack(packed_data); }
    explicit vfsLvlSt(
        vfsBitT lvl_) :
        lvl(lvl_)
    {}
    explicit vfsLvlSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(lvl, _s.lvl, 1);
    }

};
} // namespace vlFallSkip_vfs_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsHeader
export namespace vlFallSkip_vfs_ns {
inline sc_bv<vfsInSt::_bitWidth> testRefPack(const vfsInSt &x);
inline void testRefUnpack(vfsInSt &x, const sc_bv<vfsInSt::_bitWidth> &packed_data);
inline sc_bv<vfsOutSt::_bitWidth> testRefPack(const vfsOutSt &x);
inline void testRefUnpack(vfsOutSt &x, const sc_bv<vfsOutSt::_bitWidth> &packed_data);
inline sc_bv<vfsLvlSt::_bitWidth> testRefPack(const vfsLvlSt &x);
inline void testRefUnpack(vfsLvlSt &x, const sc_bv<vfsLvlSt::_bitWidth> &packed_data);
inline sc_bv<vfsInSt::_bitWidth> testRefPack(const vfsInSt &x)
{
    sc_bv<vfsInSt::_bitWidth> packed_data;
    packed_data.range(0+8-1, 0) = x.val;
    return packed_data;
}
inline void testRefUnpack(vfsInSt &x, const sc_bv<vfsInSt::_bitWidth> &packed_data)
{
    x.val = (vfsByteT) packed_data.range(0+8-1, 0).to_uint64();
}
inline sc_bv<vfsOutSt::_bitWidth> testRefPack(const vfsOutSt &x)
{
    sc_bv<vfsOutSt::_bitWidth> packed_data;
    packed_data.range(0+8-1, 0) = x.b;
    packed_data.range(8+8-1, 8) = x.a;
    packed_data.range(16+8-1, 16) = x.cnt;
    return packed_data;
}
inline void testRefUnpack(vfsOutSt &x, const sc_bv<vfsOutSt::_bitWidth> &packed_data)
{
    x.b = (vfsByteT) packed_data.range(0+8-1, 0).to_uint64();
    x.a = (vfsByteT) packed_data.range(8+8-1, 8).to_uint64();
    x.cnt = (vfsByteT) packed_data.range(16+8-1, 16).to_uint64();
}
inline sc_bv<vfsLvlSt::_bitWidth> testRefPack(const vfsLvlSt &x)
{
    sc_bv<vfsLvlSt::_bitWidth> packed_data;
    packed_data.range(0+1-1, 0) = x.lvl;
    return packed_data;
}
inline void testRefUnpack(vfsLvlSt &x, const sc_bv<vfsLvlSt::_bitWidth> &packed_data)
{
    x.lvl = (vfsBitT) packed_data.range(0+1-1, 0).to_uint64();
}
} // namespace vlFallSkip_vfs_ns
export namespace vlFallSkip_vfs_test_ns {
class test_vfs_structs {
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
} // namespace vlFallSkip_vfs_test_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsCPP
export namespace vlFallSkip_vfs_test_ns {
using namespace vlFallSkip_vfs_ns;
std::string test_vfs_structs::name(void) { return "test_vfs_structs"; }
void test_vfs_structs::test(void) {
    std::vector<uint8_t> patterns{0x6a, 0xa6};
    std::vector<uint8_t> signedPatterns{0x00, 0x6a, 0xa6, 0x77, 0x88, 0x55, 0xAA, 0xFF};
    cout << "Running " << name() << endl;
    roundTrip<vfsInSt>("vfsInSt", patterns);
    roundTrip<vfsOutSt>("vfsOutSt", patterns);
    roundTrip<vfsLvlSt>("vfsLvlSt", patterns);
}
} // namespace vlFallSkip_vfs_test_ns

// GENERATED_CODE_END
