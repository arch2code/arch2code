
// GENERATED_CODE_PARAM --project=bfmBench --context=../yaml/multicycle.yaml --mode=module
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_BEGIN --template=moduleScaffold --section=moduleHeader
module;
#include "systemc.h"
#include "logging.h"
#include <algorithm>
#include "bitTwiddling.h"
#include "q_assert.h"

export module bfmBench_multicycle;
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=headers
import bfmBenchCommon_bfmBenchTypes;
import bfmBench_axiTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
using namespace bfmBench_axiTypes_ns;

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=constants
export namespace bfmBench_multicycle_ns {
//constants
inline constexpr uint32_t MC_LANE_RL = 0;  // Lane RL, rdy_vld api_list_size
inline constexpr uint32_t MC_LANE_RK = 1;  // Lane RK, rdy_vld api_list_tracker
inline constexpr uint32_t MC_LANE_SF = 2;  // Lane SF, axi4_stream fixed_size
inline constexpr uint32_t MC_LANE_SL = 3;  // Lane SL, axi4_stream api_list_size
inline constexpr uint32_t MC_LANE_AF = 4;  // Lane AF, axi_read fixed_size
inline constexpr uint32_t MC_LANE_AL = 5;  // Lane AL, axi_read api_list_size
inline constexpr uint32_t MC_LANE_WF = 6;  // Lane WF, axi_write fixed_size
inline constexpr uint32_t MC_LANE_WL = 7;  // Lane WL, axi_write api_list_size
inline constexpr uint32_t MC_LANE_SK = 8;  // Lane SK, axi4_stream api_list_tracker
inline constexpr uint32_t MC_LANES = 9;  // Lanes in each multicycle chain
inline constexpr uint32_t MC_RV_BYTES = 32;  // Largest rdy_vld burst in bytes, four 8-byte beats
inline constexpr uint32_t MC_AS_BEATS = 4;  // Largest axi4_stream burst in beats, and every fixed_size burst
inline constexpr uint32_t MC_AX_BEATS = 4;  // Beats in every burst of an AXI fixed_size lane
inline constexpr uint32_t MC_AX_MAX_BEATS = 256;  // Largest burst of an AXI api_list_size lane
inline constexpr uint32_t MC_ID_BITS = 4;  // TID and TDEST width
inline constexpr uint32_t MC_AS_FIXED = 1;  // MC parameter of an RTL axi4_stream lane whose bursts are all MC_AS_BEATS beats, AS_MC_FIXED in rtl/axi4StreamLanes.sv
inline constexpr uint32_t MC_AS_CYCLE = 2;  // MC parameter of an RTL axi4_stream lane whose bursts follow the cycle 3, 1, 4, 2, AS_MC_CYCLE in rtl/axi4StreamLanes.sv
inline constexpr uint32_t MC_TAGS = 256;  // Tags in the mcTag tracker, room for 8 per tracker lane of every model
inline constexpr uint32_t MC_TAG_BYTES = 1024;  // Bytes each mcTag tag holds

} // namespace bfmBench_multicycle_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=types
export namespace bfmBench_multicycle_ns {
// types
typedef uint8_t mcBit4T; // [4] TID or TDEST field

} // namespace bfmBench_multicycle_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=enums
export namespace bfmBench_multicycle_ns {
// enums

} // namespace bfmBench_multicycle_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures
export namespace bfmBench_multicycle_ns {
// structures
struct mcIdSt {
    mcBit4T id; //TID

    mcIdSt() = default;

    static constexpr uint16_t _bitWidth = MC_ID_BITS;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const mcIdSt & rhs) const {
        bool ret = true;
        ret = ret && (id == rhs.id);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const mcIdSt & v, const std::string & NAME ) {
        sc_trace(tf,v.id, NAME + ".id");
    }
    inline friend ostream& operator << ( ostream& os,  mcIdSt const & v ) {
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
        id = (mcBit4T)((_src) & ((1ULL << 4) - 1));
    }
    inline sc_bv<mcIdSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<mcIdSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "mcIdSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<mcIdSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit mcIdSt(const sc_bv<mcIdSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit mcIdSt(
        mcBit4T id_) :
        id(id_)
    {}
    explicit mcIdSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(id, _s.id, MC_ID_BITS);
    }

};
struct mcDestSt {
    mcBit4T dest; //TDEST

    mcDestSt() = default;

    static constexpr uint16_t _bitWidth = MC_ID_BITS;
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3;
    typedef uint8_t _packedSt;
    static constexpr bool _scPackUsesPackedSt = true;
    inline bool operator == (const mcDestSt & rhs) const {
        bool ret = true;
        ret = ret && (dest == rhs.dest);
        return ( ret );
        }
    inline friend void sc_trace(sc_trace_file *tf, const mcDestSt & v, const std::string & NAME ) {
        sc_trace(tf,v.dest, NAME + ".dest");
    }
    inline friend ostream& operator << ( ostream& os,  mcDestSt const & v ) {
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
        dest = (mcBit4T)((_src) & ((1ULL << 4) - 1));
    }
    inline sc_bv<mcDestSt::_bitWidth> sc_pack(void) const
    {
        sc_bv<mcDestSt::_bitWidth> packed_data;
        _packedSt _packed;
        pack(_packed);
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            packed_data.set_word(i, (sc_digit)((uint64_t)_packed >> (i * 32)));
        }
        constexpr int _last = (_bitWidth + 31) / 32 - 1;
        Q_ASSERT_CTX((packed_data.get_word(_last) & (sc_digit)(~0ULL << (_bitWidth - _last * 32))) == 0,
                     "mcDestSt", "a field holds more bits than its type");
        return packed_data;
    }
    inline void sc_unpack(const sc_bv<mcDestSt::_bitWidth> &packed_data)
    {
        uint64_t _word{0};
        for (int i = 0; i < (_bitWidth + 31) / 32; i++) {
            _word |= (uint64_t)packed_data.get_word(i) << (i * 32);
        }
        unpack((_packedSt)_word);
    }
    explicit mcDestSt(const sc_bv<mcDestSt::_bitWidth> &packed_data) { sc_unpack(packed_data); }
    explicit mcDestSt(
        mcBit4T dest_) :
        dest(dest_)
    {}
    explicit mcDestSt(const _packedSt &packed_data) { unpack(const_cast<_packedSt&>(packed_data)); }
    template <class _S>
    inline void assignFrom(const _S &_s)
    {
        assign_field_bits(dest, _s.dest, MC_ID_BITS);
    }

};
} // namespace bfmBench_multicycle_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsHeader
export namespace bfmBench_multicycle_ns {
inline sc_bv<mcIdSt::_bitWidth> testRefPack(const mcIdSt &x);
inline void testRefUnpack(mcIdSt &x, const sc_bv<mcIdSt::_bitWidth> &packed_data);
inline sc_bv<mcDestSt::_bitWidth> testRefPack(const mcDestSt &x);
inline void testRefUnpack(mcDestSt &x, const sc_bv<mcDestSt::_bitWidth> &packed_data);
inline sc_bv<mcIdSt::_bitWidth> testRefPack(const mcIdSt &x)
{
    sc_bv<mcIdSt::_bitWidth> packed_data;
    packed_data.range(0+MC_ID_BITS-1, 0) = x.id;
    return packed_data;
}
inline void testRefUnpack(mcIdSt &x, const sc_bv<mcIdSt::_bitWidth> &packed_data)
{
    x.id = (mcBit4T) packed_data.range(0+MC_ID_BITS-1, 0).to_uint64();
}
inline sc_bv<mcDestSt::_bitWidth> testRefPack(const mcDestSt &x)
{
    sc_bv<mcDestSt::_bitWidth> packed_data;
    packed_data.range(0+MC_ID_BITS-1, 0) = x.dest;
    return packed_data;
}
inline void testRefUnpack(mcDestSt &x, const sc_bv<mcDestSt::_bitWidth> &packed_data)
{
    x.dest = (mcBit4T) packed_data.range(0+MC_ID_BITS-1, 0).to_uint64();
}
} // namespace bfmBench_multicycle_ns
export namespace bfmBench_multicycle_test_ns {
class test_multicycle_structs {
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
} // namespace bfmBench_multicycle_test_ns

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsCPP
export namespace bfmBench_multicycle_test_ns {
using namespace bfmBench_multicycle_ns;
std::string test_multicycle_structs::name(void) { return "test_multicycle_structs"; }
void test_multicycle_structs::test(void) {
    std::vector<uint8_t> patterns{0x6a, 0xa6};
    std::vector<uint8_t> signedPatterns{0x00, 0x6a, 0xa6, 0x77, 0x88, 0x55, 0xAA, 0xFF};
    cout << "Running " << name() << endl;
    roundTrip<mcIdSt>("mcIdSt", patterns);
    roundTrip<mcDestSt>("mcDestSt", patterns);
}
} // namespace bfmBench_multicycle_test_ns

// GENERATED_CODE_END
