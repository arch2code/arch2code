// Forced into Verilated model objects (-include). Replaces Verilator's
// SystemC output-pin macros:
// - a write does not build, allocate and free a temporary sc_bv each time:
//   one temporary per call site is reused, with every word set before use;
// - a write of the value the signal already holds as its next value is
//   skipped. The Verilated model is the only writer of its output signals,
//   so one cache slot per output port, shared by every site that writes it,
//   holds exactly the signal's next value, and sc_signal::write() would
//   change nothing for an equal value.
#ifndef A2C_VL_PINS_H_
#define A2C_VL_PINS_H_
#include "verilated.h"
#include <cstdint>
#include <unordered_map>

template <int W>
struct a2cPinSlot {
    uint32_t w[W];
    bool valid = false;
};
template <int W>
inline a2cPinSlot<W> *a2cPinSlotFor(const void *port) {
    static std::unordered_map<const void *, a2cPinSlot<W> *> slots;
    a2cPinSlot<W> *&s = slots[port];
    if (s == nullptr) {
        s = new a2cPinSlot<W>;
    }
    return s;
}
#define A2C_PIN_SLOT(W, svar) \
    static const void *_a2cPort = nullptr; \
    static a2cPinSlot<W> *_a2cSlot = nullptr; \
    if (_a2cPort != static_cast<const void *>(&(svar))) { \
        _a2cPort = &(svar); \
        _a2cSlot = a2cPinSlotFor<W>(&(svar)); \
    }

#undef VL_ASSIGN_SII
#define VL_ASSIGN_SII(obits, svar, vvar) \
    { \
        const auto _a2cV = (vvar); \
        A2C_PIN_SLOT(1, svar) \
        if (!_a2cSlot->valid || _a2cSlot->w[0] != static_cast<uint32_t>(_a2cV)) { \
            _a2cSlot->valid = true; \
            _a2cSlot->w[0] = static_cast<uint32_t>(_a2cV); \
            (svar).write(_a2cV); \
        } \
    }
#undef VL_ASSIGN_SWI
#define VL_ASSIGN_SWI(obits, svar, rd) \
    { \
        const IData _a2cV = (rd); \
        A2C_PIN_SLOT(1, svar) \
        if (!_a2cSlot->valid || _a2cSlot->w[0] != _a2cV) { \
            _a2cSlot->valid = true; \
            _a2cSlot->w[0] = _a2cV; \
            static sc_dt::sc_bv<(obits)> _bvtemp; \
            _bvtemp.set_word(0, _a2cV); \
            (svar).write(_bvtemp); \
        } \
    }
#undef VL_ASSIGN_SWQ
#define VL_ASSIGN_SWQ(obits, svar, rd) \
    { \
        const QData _a2cV = (rd); \
        const uint32_t _a2cLo = static_cast<IData>(_a2cV); \
        const uint32_t _a2cHi = static_cast<IData>(_a2cV >> VL_IDATASIZE); \
        A2C_PIN_SLOT(2, svar) \
        if (!_a2cSlot->valid || _a2cSlot->w[0] != _a2cLo || _a2cSlot->w[1] != _a2cHi) { \
            _a2cSlot->valid = true; \
            _a2cSlot->w[0] = _a2cLo; \
            _a2cSlot->w[1] = _a2cHi; \
            static sc_dt::sc_bv<(obits)> _bvtemp; \
            _bvtemp.set_word(0, _a2cLo); \
            _bvtemp.set_word(1, _a2cHi); \
            (svar).write(_bvtemp); \
        } \
    }
#undef VL_ASSIGN_SWW
#define VL_ASSIGN_SWW(obits, svar, rwp) \
    { \
        static sc_dt::sc_bv<(obits)> _bvtemp; \
        for (int i = 0; i < VL_WORDS_I(obits); ++i) _bvtemp.set_word(i, (rwp)[i]); \
        (svar).write(_bvtemp); \
    }

// Input pins: a port's read() returns the bound signal's current value, which
// stays at one address for the whole run, so each call site keeps a pointer
// to it (looked up again when the site serves another port) instead of two
// virtual calls per read.
#include <type_traits>
#define A2C_IN_REF(svar) \
    using _a2cInT = std::remove_cv_t<std::remove_reference_t<decltype((svar).read())>>; \
    static const void *_a2cInPort = nullptr; \
    static const _a2cInT *_a2cInVal = nullptr; \
    if (_a2cInPort != static_cast<const void *>(&(svar))) { \
        _a2cInPort = &(svar); \
        _a2cInVal = &(svar).read(); \
    }
#undef VL_ASSIGN_ISI
#define VL_ASSIGN_ISI(obits, vvar, svar) \
    { \
        A2C_IN_REF(svar) \
        (vvar) = VL_CLEAN_II((obits), (obits), *_a2cInVal); \
    }
#undef VL_ASSIGN_ISW
#define VL_ASSIGN_ISW(obits, od, svar) \
    { \
        A2C_IN_REF(svar) \
        (od) = (_a2cInVal->get_word(0)) & VL_MASK_I(obits); \
    }
#undef VL_ASSIGN_QSW
#define VL_ASSIGN_QSW(obits, od, svar) \
    { \
        A2C_IN_REF(svar) \
        (od) = ((static_cast<QData>(_a2cInVal->get_word(1))) << VL_IDATASIZE | _a2cInVal->get_word(0)) \
               & VL_MASK_Q(obits); \
    }
#endif
