
// GENERATED_CODE_PARAM --project=clkGate --context=../../yaml/clkGate.yaml --mode=module
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_BEGIN --template=moduleScaffold --section=moduleHeader
module;
#include "systemc.h"
#include "logging.h"
#include <algorithm>
#include "bitTwiddling.h"
#include "q_assert.h"

export module clkGate;
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=headers

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=constants
export namespace clkGate_ns {
//constants
inline constexpr uint32_t CLK_GATE_EDGE_BITS = 32;  // Width of an edge index

} // namespace clkGate_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=types
export namespace clkGate_ns {
// types
typedef uint32_t clkGateEdgeT; // [32] An edge index of a gated clock's free-running grid
typedef uint8_t clkGateOnT; // [1] 1: the clock runs from the edge on

} // namespace clkGate_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=enums
export namespace clkGate_ns {
// enums

} // namespace clkGate_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures
export namespace clkGate_ns {
// structures
struct clkGateEnSt {
    clkGateOnT on; //1: runs, 0: stopped
    clkGateEdgeT edge; //First edge the change applies to

    clkGateEnSt() {}

    static constexpr uint16_t _bitWidth = 1 + CLK_GATE_EDGE_BITS;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    inline bool operator == (const clkGateEnSt & rhs) const {
        bool ret = true;
        ret = ret && (edge == rhs.edge);
        ret = ret && (on == rhs.on);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const clkGateEnSt & v, const std::string & NAME ) {
        sc_trace(tf,v.edge, NAME + ".edge");
        sc_trace(tf,v.on, NAME + ".on");
    }
    inline friend ostream& operator << ( ostream& os,  clkGateEnSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("edge:0x{:08x} on:0x{:01x}",
           (uint64_t) edge,
           (uint64_t) on
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = on;
        _ret |= (uint64_t)edge << (1 & 63);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        on = (clkGateOnT)((_src >> (_pos & 63)) & 1);
        _pos += 1;
        edge = (clkGateEdgeT)((_src >> (_pos & 63)) & ((1ULL << 32) - 1));
    }
    inline sc_bv<clkGateEnSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<clkGateEnSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "clkGateEnSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<clkGateEnSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit clkGateEnSt(const sc_bv<clkGateEnSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit clkGateEnSt(
        clkGateOnT on_,
        clkGateEdgeT edge_) :
        on(on_),
        edge(edge_)
    {}
    explicit clkGateEnSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }

};
struct clkGateRangeSt {
    clkGateEdgeT last; //Last edge of the range
    clkGateEdgeT first; //First edge of the range

    clkGateRangeSt() {}

    static constexpr uint16_t _bitWidth = CLK_GATE_EDGE_BITS + CLK_GATE_EDGE_BITS;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint64_t _packedSt;
    inline bool operator == (const clkGateRangeSt & rhs) const {
        bool ret = true;
        ret = ret && (first == rhs.first);
        ret = ret && (last == rhs.last);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const clkGateRangeSt & v, const std::string & NAME ) {
        sc_trace(tf,v.first, NAME + ".first");
        sc_trace(tf,v.last, NAME + ".last");
    }
    inline friend ostream& operator << ( ostream& os,  clkGateRangeSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("first:0x{:08x} last:0x{:08x}",
           (uint64_t) first,
           (uint64_t) last
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = last;
        _ret |= (uint64_t)first << (32 & 63);
    }
    inline void unpack(const _packedSt &_src)
    {
        uint16_t _pos{0};
        last = (clkGateEdgeT)((_src >> (_pos & 63)) & ((1ULL << 32) - 1));
        _pos += 32;
        first = (clkGateEdgeT)((_src >> (_pos & 63)) & ((1ULL << 32) - 1));
    }
    inline sc_bv<clkGateRangeSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<clkGateRangeSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "clkGateRangeSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<clkGateRangeSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit clkGateRangeSt(const sc_bv<clkGateRangeSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit clkGateRangeSt(
        clkGateEdgeT last_,
        clkGateEdgeT first_) :
        last(last_),
        first(first_)
    {}
    explicit clkGateRangeSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }

};
struct clkGateCountSt {
    clkGateEdgeT count; //Running edges in the range

    clkGateCountSt() {}

    static constexpr uint16_t _bitWidth = CLK_GATE_EDGE_BITS;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint32_t _packedSt;
    inline bool operator == (const clkGateCountSt & rhs) const {
        bool ret = true;
        ret = ret && (count == rhs.count);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const clkGateCountSt & v, const std::string & NAME ) {
        sc_trace(tf,v.count, NAME + ".count");
    }
    inline friend ostream& operator << ( ostream& os,  clkGateCountSt const & v ) {
        os << v.prt();
        return os;
    }
    std::string prt(bool all=false) const
    {
        return (std::format("count:0x{:08x}",
           (uint64_t) count
        ));
    }
    static const char* getValueType(void) { return( "" );}
    inline uint64_t getStructValue(void) const { return( -1 );}
    inline void pack(_packedSt &_ret) const
    {
        memset(&_ret, 0, sizeof(_ret));
        _ret = count;
    }
    inline void unpack(const _packedSt &_src)
    {
        count = (clkGateEdgeT)((_src));
    }
    inline sc_bv<clkGateCountSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<clkGateCountSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "clkGateCountSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<clkGateCountSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit clkGateCountSt(const sc_bv<clkGateCountSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit clkGateCountSt(
        clkGateEdgeT count_) :
        count(count_)
    {}
    explicit clkGateCountSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }

};
} // namespace clkGate_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsHeader
export namespace clkGate_ns {
inline sc_bv<clkGateEnSt::_bitWidth> testRefPack(const clkGateEnSt &x);
inline void testRefUnpack(clkGateEnSt &x, const sc_bv<clkGateEnSt::_bitWidth> &packed_data);
inline sc_bv<clkGateRangeSt::_bitWidth> testRefPack(const clkGateRangeSt &x);
inline void testRefUnpack(clkGateRangeSt &x, const sc_bv<clkGateRangeSt::_bitWidth> &packed_data);
inline sc_bv<clkGateCountSt::_bitWidth> testRefPack(const clkGateCountSt &x);
inline void testRefUnpack(clkGateCountSt &x, const sc_bv<clkGateCountSt::_bitWidth> &packed_data);
inline sc_bv<clkGateEnSt::_bitWidth> testRefPack(const clkGateEnSt &x)
{
    sc_bv<clkGateEnSt::_bitWidth> packed_data;
    packed_data.range(0+1-1, 0) = x.on;
    packed_data.range(1+CLK_GATE_EDGE_BITS-1, 1) = x.edge;
    return packed_data;
}
inline void testRefUnpack(clkGateEnSt &x, const sc_bv<clkGateEnSt::_bitWidth> &packed_data)
{
    x.on = (clkGateOnT) packed_data.range(0+1-1, 0).to_uint64();
    x.edge = (clkGateEdgeT) packed_data.range(1+CLK_GATE_EDGE_BITS-1, 1).to_uint64();
}
inline sc_bv<clkGateRangeSt::_bitWidth> testRefPack(const clkGateRangeSt &x)
{
    sc_bv<clkGateRangeSt::_bitWidth> packed_data;
    packed_data.range(0+CLK_GATE_EDGE_BITS-1, 0) = x.last;
    packed_data.range(32+CLK_GATE_EDGE_BITS-1, 32) = x.first;
    return packed_data;
}
inline void testRefUnpack(clkGateRangeSt &x, const sc_bv<clkGateRangeSt::_bitWidth> &packed_data)
{
    x.last = (clkGateEdgeT) packed_data.range(0+CLK_GATE_EDGE_BITS-1, 0).to_uint64();
    x.first = (clkGateEdgeT) packed_data.range(32+CLK_GATE_EDGE_BITS-1, 32).to_uint64();
}
inline sc_bv<clkGateCountSt::_bitWidth> testRefPack(const clkGateCountSt &x)
{
    sc_bv<clkGateCountSt::_bitWidth> packed_data;
    packed_data.range(0+CLK_GATE_EDGE_BITS-1, 0) = x.count;
    return packed_data;
}
inline void testRefUnpack(clkGateCountSt &x, const sc_bv<clkGateCountSt::_bitWidth> &packed_data)
{
    x.count = (clkGateEdgeT) packed_data.range(0+CLK_GATE_EDGE_BITS-1, 0).to_uint64();
}
} // namespace clkGate_ns
export namespace clkGate_test_ns {
class test_clkGate_structs {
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
} // namespace clkGate_test_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsCPP
export namespace clkGate_test_ns {
using namespace clkGate_ns;
std::string test_clkGate_structs::name(void) { return "test_clkGate_structs"; }
void test_clkGate_structs::test(void) {
    std::vector<uint8_t> patterns{0x6a, 0xa6};
    std::vector<uint8_t> signedPatterns{0x00, 0x6a, 0xa6, 0x77, 0x88, 0x55, 0xAA, 0xFF};
    cout << "Running " << name() << endl;
    roundTrip<clkGateEnSt>("clkGateEnSt", patterns);
    roundTrip<clkGateRangeSt>("clkGateRangeSt", patterns);
    roundTrip<clkGateCountSt>("clkGateCountSt", patterns);
}
} // namespace clkGate_test_ns

// GENERATED_CODE_END
