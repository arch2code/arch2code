// Forced into Verilated model objects (-include). Replaces Verilator's
// SystemC pin macros and wide bit-field insert helpers:
// - output writes skip unchanged values via a per-port cache slot, and move
//   cache initialization + sc_bv writes into out-of-line helpers so hot eval
//   functions have no __cxa_guard / _Unwind_Resume / sc_abort code bloat;
// - input reads cache the bound signal's value pointer with an out-of-line
//   cold initializer (no virtual calls or inline sc_port_base::report_error);
// - VL_ASSIGNSEL_WQ / VL_ASSIGNSEL_WI always-inline constant-folded word ops.
#ifndef A2C_VL_PINS_H_
#define A2C_VL_PINS_H_
#include "verilated.h"
#include <cstdint>
#include <cstring>
#include <type_traits>
#include <typeinfo>
#include <unordered_map>
#if __has_include("bfmClockEdge.h")
#include "bfmClockEdge.h"
#define A2C_VL_PINS_HAS_CLOCK_SIGNAL 1
#endif

template <int W>
struct a2cPinSlot {
    uint32_t w[W];
    bool valid = false;
};

template <int W>
VL_ATTR_NOINLINE inline a2cPinSlot<W> *a2cPinSlotFor(const void *port) {
    static std::unordered_map<const void *, a2cPinSlot<W> *> slots;
    a2cPinSlot<W> *&s = slots[port];
    if (s == nullptr) {
        s = new a2cPinSlot<W>;
    }
    return s;
}

template <int W>
VL_ATTR_NOINLINE inline void a2cPinSlotInit(const void *port, const void *&cachedPort, a2cPinSlot<W> *&cachedSlot) {
    cachedPort = port;
    cachedSlot = a2cPinSlotFor<W>(port);
}

#define A2C_PIN_SLOT(W, svar) \
    static const void *_a2cPort = nullptr; \
    static a2cPinSlot<W> *_a2cSlot = nullptr; \
    if (VL_UNLIKELY(_a2cPort != static_cast<const void *>(&(svar)))) { \
        a2cPinSlotInit<W>(&(svar), _a2cPort, _a2cSlot); \
    }

template <typename PORT_T, typename VAL_T>
VL_ATTR_NOINLINE inline void a2cWriteSii(PORT_T &svar, a2cPinSlot<1> *slot, VAL_T v) {
    slot->valid = true;
    slot->w[0] = static_cast<uint32_t>(v);
    svar.write(v);
}

template <int OBITS, typename PORT_T>
VL_ATTR_NOINLINE inline void a2cWriteSwi(PORT_T &svar, a2cPinSlot<1> *slot, IData v) {
    slot->valid = true;
    slot->w[0] = v;
    thread_local sc_dt::sc_bv<OBITS> bv;
    bv.set_word(0, v);
    svar.write(bv);
}

template <int OBITS, typename PORT_T>
VL_ATTR_NOINLINE inline void a2cWriteSwq(PORT_T &svar, a2cPinSlot<2> *slot, uint32_t lo, uint32_t hi) {
    slot->valid = true;
    slot->w[0] = lo;
    slot->w[1] = hi;
    thread_local sc_dt::sc_bv<OBITS> bv;
    bv.set_word(0, lo);
    bv.set_word(1, hi);
    svar.write(bv);
}

template <int OBITS, typename PORT_T>
VL_ATTR_NOINLINE inline void a2cWriteSww(PORT_T &svar, a2cPinSlot<VL_WORDS_I(OBITS)> *slot, WDataInP rwp) {
    constexpr int W = VL_WORDS_I(OBITS);
    slot->valid = true;
    thread_local sc_dt::sc_bv<OBITS> bv;
    for (int i = 0; i < W; ++i) {
        const uint32_t w = rwp[i];
        slot->w[i] = w;
        bv.set_word(i, w);
    }
    svar.write(bv);
}

#undef VL_ASSIGN_SII
#define VL_ASSIGN_SII(obits, svar, vvar) \
    { \
        const auto _a2cV = (vvar); \
        A2C_PIN_SLOT(1, svar) \
        if (VL_UNLIKELY(!_a2cSlot->valid || _a2cSlot->w[0] != static_cast<uint32_t>(_a2cV))) { \
            a2cWriteSii((svar), _a2cSlot, _a2cV); \
        } \
    }

#undef VL_ASSIGN_SWI
#define VL_ASSIGN_SWI(obits, svar, rd) \
    { \
        const IData _a2cV = (rd); \
        A2C_PIN_SLOT(1, svar) \
        if (VL_UNLIKELY(!_a2cSlot->valid || _a2cSlot->w[0] != _a2cV)) { \
            a2cWriteSwi<(obits)>((svar), _a2cSlot, _a2cV); \
        } \
    }

#undef VL_ASSIGN_SWQ
#define VL_ASSIGN_SWQ(obits, svar, rd) \
    { \
        const QData _a2cV = (rd); \
        const uint32_t _a2cLo = static_cast<IData>(_a2cV); \
        const uint32_t _a2cHi = static_cast<IData>(_a2cV >> VL_IDATASIZE); \
        A2C_PIN_SLOT(2, svar) \
        if (VL_UNLIKELY(!_a2cSlot->valid || _a2cSlot->w[0] != _a2cLo || _a2cSlot->w[1] != _a2cHi)) { \
            a2cWriteSwq<(obits)>((svar), _a2cSlot, _a2cLo, _a2cHi); \
        } \
    }

#undef VL_ASSIGN_SWW
#define VL_ASSIGN_SWW(obits, svar, rwp) \
    { \
        constexpr int _a2cW = VL_WORDS_I(obits); \
        A2C_PIN_SLOT(_a2cW, svar) \
        bool _a2cChg = !_a2cSlot->valid; \
        if (!_a2cChg) { \
            for (int _i = 0; _i < _a2cW; ++_i) { \
                if (_a2cSlot->w[_i] != (rwp)[_i]) { _a2cChg = true; break; } \
            } \
        } \
        if (VL_UNLIKELY(_a2cChg)) { \
            a2cWriteSww<(obits)>((svar), _a2cSlot, (rwp)); \
        } \
    }

// Input pins: when bound to an exact sc_core::sc_signal<T>, read() returns a
// stable reference for the whole run. A final a2c_clock_signal gives the same
// through pinValue(), the pin level, which stays low while the clock sleeps.
// Cache initialization is out-of-line so hot eval functions do not inline
// sc_port_base::report_error / sc_abort; custom sc_signal_in_if channels or
// sc_signal subclasses fall back to svar.read().
template <typename PORT_T, typename VAL_T>
VL_ATTR_NOINLINE inline const VAL_T &a2cInRefInit(const PORT_T &svar, const void *&cachedPort, const VAL_T *&cachedVal) {
    const VAL_T &ref = svar.read();
    const auto *iface = svar.get_interface();
    bool exactStable = (iface != nullptr) && (typeid(*iface) == typeid(sc_core::sc_signal<VAL_T>));
#ifdef A2C_VL_PINS_HAS_CLOCK_SIGNAL
    if constexpr (std::is_same_v<VAL_T, bool>) {
        if (!exactStable && iface != nullptr && typeid(*iface) == typeid(a2c_clock_signal)) {
            const bool &pin = dynamic_cast<const a2c_clock_signal *>(iface)->pinValue();
            cachedPort = static_cast<const void *>(&svar);
            cachedVal = &pin;
            return pin;
        }
    }
#endif
    if (exactStable) {
        cachedPort = static_cast<const void *>(&svar);
        cachedVal = &ref;
    } else {
        cachedPort = nullptr;
        cachedVal = nullptr;
    }
    return ref;
}

#define A2C_IN_REF(svar) \
    using _a2cInT = std::remove_cv_t<std::remove_reference_t<decltype((svar).read())>>; \
    static const void *_a2cInPort = nullptr; \
    static const _a2cInT *_a2cInVal = nullptr; \
    const _a2cInT *_a2cCurVal = VL_LIKELY(_a2cInPort == static_cast<const void *>(&(svar))) \
        ? _a2cInVal \
        : &a2cInRefInit((svar), _a2cInPort, _a2cInVal);

#undef VL_ASSIGN_ISI
#define VL_ASSIGN_ISI(obits, vvar, svar) \
    { \
        A2C_IN_REF(svar) \
        (vvar) = VL_CLEAN_II((obits), (obits), *_a2cCurVal); \
    }

#undef VL_ASSIGN_ISW
#define VL_ASSIGN_ISW(obits, od, svar) \
    { \
        A2C_IN_REF(svar) \
        (od) = (_a2cCurVal->get_word(0)) & VL_MASK_I(obits); \
    }

#undef VL_ASSIGN_QSW
#define VL_ASSIGN_QSW(obits, od, svar) \
    { \
        A2C_IN_REF(svar) \
        (od) = ((static_cast<QData>(_a2cCurVal->get_word(1))) << VL_IDATASIZE | _a2cCurVal->get_word(0)) \
               & VL_MASK_Q(obits); \
    }

#undef VL_ASSIGN_WSW
#define VL_ASSIGN_WSW(obits, owp, svar) \
    { \
        A2C_IN_REF(svar) \
        constexpr int _a2cW = VL_WORDS_I(obits); \
        for (int _i = 0; _i < _a2cW; ++_i) (owp)[_i] = _a2cCurVal->get_word(_i); \
        (owp)[_a2cW - 1] &= VL_MASK_E(obits); \
    }

// Fast always-inline bit-field insert into VlWide with overflow-safe bounds
// clamping: writes strictly within [0, rbits - 1] and never accesses OOB words.
VL_ATTR_ALWINLINE void a2cAssignSelWQ(int rbits, int obits, int lsb, WDataOutP iowp, QData rhs) VL_MT_SAFE {
    if (VL_UNLIKELY(obits <= 0 || rbits <= 0)) {
        return;
    }
    int64_t lsb64 = lsb;
    int64_t obits64 = obits;
    const int64_t rbits64 = rbits;
    if (VL_UNLIKELY(lsb64 < 0)) {
        if (lsb64 + obits64 <= 0) return;
        const int64_t shift = -lsb64;
        if (shift >= 64) return;
        rhs >>= static_cast<unsigned>(shift);
        obits64 -= shift;
        lsb64 = 0;
    }
    if (VL_UNLIKELY(lsb64 >= rbits64)) return;
    if (VL_UNLIKELY(obits64 > rbits64 - lsb64)) {
        obits64 = rbits64 - lsb64;
    }
    if (VL_UNLIKELY(obits64 > 64)) {
        obits64 = 64;
    }
    lsb = static_cast<int>(lsb64);
    obits = static_cast<int>(obits64);
    const int hbit = lsb + obits - 1;
    const int lbit = lsb;
    const int hoffset = VL_BITBIT_E(hbit);
    const int loffset = VL_BITBIT_E(lbit);
    const int roffset = VL_BITBIT_E(rbits);
    const int lword = VL_BITWORD_E(lbit);
    const int hword = VL_BITWORD_E(hbit);
    const int rword = VL_BITWORD_E(rbits);
    const int words = VL_WORDS_I(obits);
    const EData cleanmask = (hword == rword) ? VL_MASK_E(roffset) : VL_MASK_E(0);
    const EData lw0 = static_cast<EData>(rhs);
    const EData lw1 = static_cast<EData>(rhs >> VL_EDATASIZE);
    if (hoffset == VL_SIZEBITS_E && loffset == 0) {
        if (words == 1) {
            iowp[hword] = lw0 & cleanmask;
        } else {
            iowp[lword] = lw0;
            iowp[hword] = lw1 & cleanmask;
        }
    } else if (loffset == 0) {
        const EData hinsmask = VL_MASK_E(hoffset + 1);
        if (words == 1) {
            iowp[hword] = (iowp[hword] & ~hinsmask) | (lw0 & (hinsmask & cleanmask));
        } else {
            iowp[lword] = lw0;
            iowp[hword] = (iowp[hword] & ~hinsmask) | (lw1 & (hinsmask & cleanmask));
        }
    } else {
        const EData hinsmask = VL_MASK_E(hoffset + 1);
        const EData linsmask = VL_MASK_E(VL_EDATASIZE - loffset) << loffset;
        const int nbitsonright = VL_EDATASIZE - loffset;
        {
            const EData od = (iowp[lword] & ~linsmask) | ((lw0 << loffset) & linsmask);
            iowp[lword] = (lword == hword)
                ? ((iowp[lword] & ~hinsmask) | (od & (hinsmask & cleanmask)))
                : od;
            const int u0 = lword + 1;
            if (u0 <= hword) {
                const EData od2 = ((lw0 >> nbitsonright) & ~linsmask) | (iowp[u0] & linsmask);
                iowp[u0] = (u0 == hword)
                    ? ((iowp[u0] & ~hinsmask) | (od2 & (hinsmask & cleanmask)))
                    : od2;
            }
        }
        if (words == 2) {
            const int w1 = lword + 1;
            const EData od = (iowp[w1] & ~linsmask) | ((lw1 << loffset) & linsmask);
            iowp[w1] = (w1 == hword)
                ? ((iowp[w1] & ~hinsmask) | (od & (hinsmask & cleanmask)))
                : od;
            const int u1 = lword + 2;
            if (u1 <= hword) {
                const EData od2 = ((lw1 >> nbitsonright) & ~linsmask) | (iowp[u1] & linsmask);
                iowp[u1] = (u1 == hword)
                    ? ((iowp[u1] & ~hinsmask) | (od2 & (hinsmask & cleanmask)))
                    : od2;
            }
        }
    }
}
#define VL_ASSIGNSEL_WQ(rbits, obits, lsb, iowp, rhs) a2cAssignSelWQ((rbits), (obits), (lsb), (iowp), (rhs))

VL_ATTR_ALWINLINE void a2cAssignSelWI(int rbits, int obits, int lsb, WDataOutP iowp, IData rhs) VL_MT_SAFE {
    if (VL_UNLIKELY(obits <= 0 || rbits <= 0)) {
        return;
    }
    if (VL_UNLIKELY(obits > 32)) {
        obits = 32;
    }
    a2cAssignSelWQ(rbits, obits, lsb, iowp, static_cast<QData>(rhs));
}
#define VL_ASSIGNSEL_WI(rbits, obits, lsb, iowp, rhs) a2cAssignSelWI((rbits), (obits), (lsb), (iowp), (rhs))

#endif
