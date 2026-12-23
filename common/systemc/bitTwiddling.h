#ifndef BITTWIDDLING_H
#define BITTWIDDLING_H
// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#include <algorithm>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstring>
#include <type_traits>
#include "clog2.h"
// https://www.techiedelight.com/round-next-highest-power-2/
// Least power of two >= `n`. Domain is n <= 2^63; 2^64 is not representable, so
// a larger input asserts rather than wrapping to 0. In a constant expression
// that assert is a compile error.
constexpr uint64_t findNextPowerOf2Constexpr(uint64_t n) {
    assert(n <= (1ULL << 63));
    if (n == 0) return 1;
    n--;
    n |= n >> 1;
    n |= n >> 2;
    n |= n >> 4;
    n |= n >> 8;
    n |= n >> 16;
    n |= n >> 32;
    return n + 1;
}
// Runtime form of findNextPowerOf2Constexpr above; same contract and domain.
extern uint64_t findNextPowerOf2(uint64_t n);
// Index of the single set bit; asserts unless `n` is a power of two.
extern uint16_t log2ofPowerOf2(uint64_t n);
// ANDs each of `rowCount` rows of `rowSize` bytes at `rows` with the `rowSize` bytes of `mask`.
extern void applyRowMask(void *rows, size_t rowCount, size_t rowSize, const uint8_t *mask);
// pack_bits and unpack_bits are internal generated-code support: user model code
// moves typed structures through the generated channels, ports, pack()/unpack()
// and register/memory APIs, and should not call them directly. Their masking
// difference is deliberate and part of the SystemC/RTL equivalence contract;
// read STRUCTURES_AND_DATA_TYPES_REFERENCE.md before changing it.

// pack_bits — OR `bits` bits from src@srcPos into dest@destPos. Caller must
// pre-clear the destination. Source words are NOT masked, so any bits set above
// the width being consumed OR into the destination alongside it.
// This is a deliberate fast-fail mechanism. A model that sets bits outside a
// field's declared range, or outside the interface, corrupts the neighbouring
// field and fails quickly instead of being silently truncated. Do not add
// masking to pack_bits or to any pack path built on it.
// By pointer, any alignment.
inline void pack_bits(uint64_t* dest, uint16_t destPos, uint64_t* src, uint16_t srcPos, uint16_t bits)
{
    while (bits > 0) {
        uint16_t left_shift = destPos & 63; // Bit offset within destination word (0-63)
        uint16_t right_shift = srcPos & 63; // Bit offset within source word (0-63)
        uint16_t consume = std::min(bits, (uint16_t)(64-(left_shift))); // How many bits to consume from src without overflowing dest
        consume = std::min(consume, (uint16_t)(64-(right_shift))); // How many bits to consume from src without overflowing src word
        if (left_shift > right_shift) {
            dest[ destPos >> 6 ] |= src[srcPos >> 6] << (left_shift - right_shift);
        } else {
            dest[ destPos >> 6 ] |= src[srcPos >> 6] >> (right_shift - left_shift);
        }
        destPos += consume;
        srcPos += consume;
        bits -= consume;
    }
}
// By pointer, source aligned to bit 0 of src.
inline void pack_bits(uint64_t* dest, uint16_t destPos, uint64_t* src, uint16_t bits)
{
    uint16_t srcPos = 0;
    while (bits > 0) {
        uint16_t left_shift = destPos & 63;
        uint16_t right_shift = srcPos & 63;
        uint16_t consume = std::min(bits, (uint16_t)(64-(left_shift)));
        consume = std::min(consume, (uint16_t)(64-(right_shift)));
        if (left_shift > right_shift) {
            dest[ destPos >> 6 ] |= src[srcPos >> 6] << (left_shift - right_shift);
        } else {
            dest[ destPos >> 6 ] |= src[srcPos >> 6] >> (right_shift - left_shift);
        }
        destPos += consume;
        srcPos += consume;
        bits -= consume;
    }
}
// By value.
inline void pack_bits(uint64_t* dest, uint16_t destPos, uint64_t src, uint16_t bits)
{
    uint16_t srcPos = 0;
    while (bits > 0) {
        uint16_t left_shift = destPos & 63;
        uint16_t right_shift = srcPos & 63;
        uint16_t consume = std::min(bits, (uint16_t)(64-(left_shift)));
        consume = std::min(consume, (uint16_t)(64-(right_shift)));
        if (left_shift > right_shift) {
            dest[ destPos >> 6 ] |= src << (left_shift - right_shift);
        } else {
            dest[ destPos >> 6 ] |= src >> (right_shift - left_shift);
        }
        destPos += consume;
        srcPos += consume;
        bits -= consume;
    }
}

// unpack_bits — the reverse; caller must pre-clear the destination. Each source
// word IS masked to the width being consumed, so adjacent fields in a packed
// form are dropped rather than propagated into the destination.
inline void unpack_bits(uint64_t* dest, uint16_t destPos, const uint64_t* src, uint16_t srcPos, uint16_t bits)
{
    while (bits > 0) {
        uint16_t left_shift  = destPos & 63;
        uint16_t right_shift = srcPos  & 63;
        uint16_t consume = std::min(bits, (uint16_t)(64 - left_shift));
        consume = std::min(consume, (uint16_t)(64 - right_shift));
        uint64_t mask = (consume >= 64) ? ~0ULL : ((1ULL << consume) - 1);
        uint64_t bits_to_write = (src[srcPos >> 6] >> right_shift) & mask;
        dest[destPos >> 6] |= bits_to_write << left_shift;
        destPos += consume;
        srcPos  += consume;
        bits    -= consume;
    }
}

template <typename OutPacked, typename InPacked>
inline void copy_packed_bits(OutPacked& out, const InPacked& in, uint16_t bits)
{
    using Out = std::remove_reference_t<OutPacked>;
    using In = std::remove_reference_t<InPacked>;

    if constexpr (!std::is_array_v<Out> && !std::is_array_v<In>) {
        out = static_cast<Out>(in);
    } else if constexpr (std::is_array_v<Out>) {
        for (auto& word : out) {
            word = 0;
        }
        if constexpr (std::is_array_v<In>) {
            uint64_t* src = const_cast<uint64_t*>(reinterpret_cast<const uint64_t*>(&in));
            pack_bits(reinterpret_cast<uint64_t*>(&out), 0, src, 0, bits);
        } else {
            uint64_t src = static_cast<uint64_t>(in);
            pack_bits(reinterpret_cast<uint64_t*>(&out), 0, src, bits);
        }
    } else {
        uint64_t tmp = 0;
        uint64_t* src = const_cast<uint64_t*>(reinterpret_cast<const uint64_t*>(&in));
        pack_bits(&tmp, 0, src, 0, bits);
        out = static_cast<Out>(tmp);
    }
}

// pack_payload_bits / unpack_payload_bits — a nested payload in and out of an
// enclosing packed form. A scalar _packedSt (uint8_t, uint32_t) is staged through
// a uint64_t because pack_bits/unpack_bits access whole uint64_t words and would
// run past the end of it. Pack stays unmasked (fast fail, see pack_bits).
template <typename T>
inline void pack_payload_bits(uint64_t* dest, uint16_t destPos, const T& payload, uint16_t bits)
{
    typename T::_packedSt packed{0};
    payload.pack(packed);
    if constexpr (std::is_array_v<typename T::_packedSt>) {
        pack_bits(dest, destPos, reinterpret_cast<uint64_t*>(&packed), bits);
    } else {
        pack_bits(dest, destPos, static_cast<uint64_t>(packed), bits);
    }
}

template <typename T>
inline void unpack_payload_bits(T& payload, const uint64_t* src, uint16_t srcPos, uint16_t bits)
{
    using Packed = typename T::_packedSt;
    if constexpr (std::is_array_v<Packed>) {
        Packed packed{0};
        unpack_bits(reinterpret_cast<uint64_t*>(&packed), 0, src, srcPos, bits);
        payload.unpack(packed);
    } else {
        uint64_t wide = 0;
        unpack_bits(&wide, 0, src, srcPos, bits);
        Packed packed = static_cast<Packed>(wide);
        payload.unpack(packed);
    }
}

template <typename T>
inline void unpack_scalar_bits(T& field, const uint64_t* src, uint16_t srcPos, uint16_t bits)
{
    uint64_t wide = 0;
    unpack_bits(&wide, 0, src, srcPos, bits);
    field = static_cast<T>(wide);
}

// One field of a generated assignFrom(): the destination field becomes what
// unpack() would make of the source field's packed bits. The value is masked to
// `bits` and a signed destination is sign-extended from bit `bits` - 1. A field
// stored as a word[] array, a type wider than 64 bits or a parameterizable type
// whose maximum is, takes the low `bits` bits through unpack_bits. Either side
// may be a scalar or a word[] array, because equal widths can still pick
// different storage on the two sides.
template <typename T, typename S>
inline void assign_field_bits(T& out, const S& in, uint16_t bits)
{
    constexpr bool scalarIn = std::is_arithmetic_v<S> || std::is_enum_v<S>;
    if constexpr (std::is_arithmetic_v<T> || std::is_enum_v<T>) {
        uint64_t v;
        if constexpr (scalarIn) {
            v = static_cast<uint64_t>(in);
        } else {
            v = in.word[0];
        }
        const uint64_t mask = ~0ULL >> (64 - bits);
        v &= mask;
        if constexpr (std::is_signed_v<T>) {
            if (bits < 64 && ((v >> (bits - 1)) & 1)) {
                v |= ~mask;
            }
        }
        out = static_cast<T>(v);
    } else {
        std::memset(&out, 0, sizeof(out));
        if constexpr (scalarIn) {
            const uint64_t v = static_cast<uint64_t>(in);
            unpack_bits(out.word, 0, &v, 0, bits);
        } else {
            unpack_bits(out.word, 0, in.word, 0, bits);
        }
    }
}

// How copyPayload() converts a payload onto the differently-declared payload
// on the other side of a cross-interface adapter. C++ cannot compare two
// unrelated class types' declarations, so the generator picks the mode for each
// payload pair and the adapter's class template carries it.
//   packed  packs the source, copies _bitWidth bits and unpacks. It is correct
//           for any two bit-equivalent declarations, and the slowest.
//   fields  calls the destination's generated assignFrom(), which assigns each
//           field from the source field of the same name. The generator
//           selects it only for structures with the same field names, nesting
//           and array extents.
//   direct  bit_casts the whole object. The generator selects it when the two
//           declarations emit identical member storage.
// Two identical types are assigned whatever the mode.
//
// The mode covers the payload alone, not the protocol envelope around it.
// Sideband members sized from the payload's declared width (axi4_stream's
// tstrb/tkeep) are not compared.
//
// std::bit_cast does not check the mode. Equal-sized types with different
// member layout satisfy it, so a wrong direct verdict compiles and silently
// reinterprets one layout as the other. The sizeof static_assert at each call
// site only catches a wrong verdict that also changes size.
//
// The modes diverge on a field holding a value wider than it declares. packed
// and fields mask each field to its declared width, as unpack does, while
// direct and the identical-type assign transfer the storage as it stands. The
// masking hides an out-of-range value that pack_bits would expose. That is an
// accepted thunker limitation, so do not add a check here to restore the fast
// fail.
enum class payloadCopy { packed, fields, direct };

template <payloadCopy Copy, typename To, typename From>
inline void copyPayload(To& out, const From& in)
{
    if constexpr (std::is_same_v<To, From>) {
        out = in;
    } else if constexpr (Copy == payloadCopy::direct) {
        out = std::bit_cast<To>(in);
    } else if constexpr (Copy == payloadCopy::fields) {
        out.assignFrom( in );
    } else {
        typename From::_packedSt inPacked;
        typename To::_packedSt outPacked;
        in.pack( inPacked );
        copy_packed_bits( outPacked, inPacked, To::_bitWidth );
        out.unpack( outPacked );
    }
}

// pack()/unpack() move every field of T through _packedSt. A struct with a
// datapath field has them too, but its packed form holds a host pointer, so
// sc_pack()/sc_unpack() move it instead.
template <typename T>
concept packsThroughPackedSt = !requires { T::_hasDatapath; } &&
    requires(const T &cs, T &ms, typename T::_packedSt &p) {
        cs.pack(p);
        ms.unpack(p);
    };

#endif //BITTWIDDLING_H
