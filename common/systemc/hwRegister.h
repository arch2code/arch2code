#ifndef HWREGISTER_H
#define HWREGISTER_H
#include <algorithm>
#include <bit>
#include <cstdint>
#include <cstring>
#include <functional>
#include <type_traits>
#include <utility>

#include "asyncEvent.h"
#include "addressBase.h"

// A:64 D:32 CPU Register access bus
// N : size of CPU D-Bus aligned data entry, in bytes

class regBase : public addressBase
{
public:
    regBase() {};
    virtual void cpu_write(uint64_t address, uint32_t val) = 0;  //virtual methods to be overridden in template
    virtual uint32_t cpu_read(uint64_t address) = 0;
private:
};

template <class REG_DATA, int N=4, bool RO=false>
class hwRegister : public regBase
{
public:
    hwRegister()
    {
        memset(&m_val, 0, sizeof(m_val));
    }
    hwRegister(const typename REG_DATA::_packedSt& val) {
        m_val.unpack(val);
    };
    uint32_t cpu_read(uint64_t address) override
    {
        Q_ASSERT_CTX(address < N, "", "Address out of range");
        if constexpr (requires(const REG_DATA &cs, typename REG_DATA::_packedSt &p) {
            requires REG_DATA::_scPackUsesPackedSt;
            cs.pack(p);
        }) {
            using packed_t = typename REG_DATA::_packedSt;
            packed_t p{};
            m_val.pack(p);
            if constexpr (std::is_integral_v<packed_t>) {
                const uint64_t raw = static_cast<uint64_t>(p);
                if constexpr (REG_DATA::_bitWidth < 64) {
                    Q_ASSERT_CTX((raw & (~0ULL << REG_DATA::_bitWidth)) == 0,
                                 "hwRegister", "a field holds more bits than its type");
                }
                const unsigned shift = static_cast<unsigned>(8 * address);
                return shift < 64 ? static_cast<uint32_t>(raw >> shift) : 0u;
            } else {
                constexpr unsigned rem = REG_DATA::_bitWidth & 63;
                if constexpr (rem != 0) {
                    Q_ASSERT_CTX((p[(REG_DATA::_bitWidth - 1) >> 6] & (~0ULL << rem)) == 0,
                                 "hwRegister", "a field holds more bits than its type");
                }
                if constexpr (std::endian::native == std::endian::little) {
                    uint32_t val = 0;
                    if (address < sizeof(p)) {
                        const size_t n = std::min<size_t>(4, sizeof(p) - address);
                        std::memcpy(&val, reinterpret_cast<const uint8_t *>(p) + address, n);
                    }
                    return val;
                } else {
                    const size_t wIdx = static_cast<size_t>(address >> 3);
                    const unsigned bitOff = static_cast<unsigned>((address & 7) << 3);
                    if (wIdx >= sizeof(p) / sizeof(uint64_t)) {
                        return 0u;
                    }
                    uint64_t lo = p[wIdx] >> bitOff;
                    if (bitOff > 32 && wIdx + 1 < sizeof(p) / sizeof(uint64_t)) {
                        lo |= p[wIdx + 1] << (64 - bitOff);
                    }
                    return static_cast<uint32_t>(lo);
                }
            }
        } else {
            sc_bv<REG_DATA::_bitWidth> packed = m_val.sc_pack();
            uint32_t val = 0;
            int low = static_cast<int>(8 * address);
            if (low < REG_DATA::_bitWidth) {
                int high = std::min(low + 31, REG_DATA::_bitWidth - 1);
                val = packed.range(high, low).to_uint();
            }
            return val;
        }
    }
    void cpu_write(uint64_t address, uint32_t val) override
    {
        Q_ASSERT_CTX(address < N, "", "Address out of range");
        if constexpr (RO)
        {
            // Matches the generated RTL: a CPU write to an RO register is
            // acknowledged and leaves the hardware-owned value unchanged.
            return;
        }
        if constexpr (requires(const REG_DATA &cs, REG_DATA &ms, typename REG_DATA::_packedSt &p) {
            requires REG_DATA::_scPackUsesPackedSt;
            cs.pack(p);
            ms.unpack(p);
        }) {
            using packed_t = typename REG_DATA::_packedSt;
            packed_t p{};
            m_val.pack(p);
            if constexpr (std::is_integral_v<packed_t>) {
                uint64_t raw = static_cast<uint64_t>(p);
                if constexpr (REG_DATA::_bitWidth < 64) {
                    Q_ASSERT_CTX((raw & (~0ULL << REG_DATA::_bitWidth)) == 0,
                                 "hwRegister", "a field holds more bits than its type");
                }
                const unsigned shift = static_cast<unsigned>(8 * address);
                if (shift < 64) {
                    const uint64_t mask = 0xFFFFFFFFULL << shift;
                    raw = (raw & ~mask) | (static_cast<uint64_t>(val) << shift);
                    if constexpr (REG_DATA::_bitWidth < 64) {
                        raw &= (1ULL << REG_DATA::_bitWidth) - 1ULL;
                    }
                    m_val.unpack(static_cast<packed_t>(raw));
                }
            } else {
                constexpr unsigned rem = REG_DATA::_bitWidth & 63;
                if constexpr (rem != 0) {
                    Q_ASSERT_CTX((p[(REG_DATA::_bitWidth - 1) >> 6] & (~0ULL << rem)) == 0,
                                 "hwRegister", "a field holds more bits than its type");
                }
                if (address < sizeof(p)) {
                    if constexpr (std::endian::native == std::endian::little) {
                        const size_t n = std::min<size_t>(4, sizeof(p) - address);
                        std::memcpy(reinterpret_cast<uint8_t *>(p) + address, &val, n);
                    } else {
                        const size_t wIdx = static_cast<size_t>(address >> 3);
                        const unsigned bitOff = static_cast<unsigned>((address & 7) << 3);
                        const uint64_t loMask = 0xFFFFFFFFULL << bitOff;
                        p[wIdx] = (p[wIdx] & ~loMask) | (static_cast<uint64_t>(val) << bitOff);
                        if (bitOff > 32 && wIdx + 1 < sizeof(p) / sizeof(uint64_t)) {
                            const unsigned hiBits = bitOff - 32;
                            const uint64_t hiMask = (1ULL << hiBits) - 1ULL;
                            p[wIdx + 1] = (p[wIdx + 1] & ~hiMask) | (static_cast<uint64_t>(val) >> (64 - bitOff));
                        }
                    }
                    if constexpr (rem != 0) {
                        p[(REG_DATA::_bitWidth - 1) >> 6] &= (1ULL << rem) - 1ULL;
                    }
                    m_val.unpack(p);
                }
            }
        } else {
            sc_bv<REG_DATA::_bitWidth> packed = m_val.sc_pack();
            int low = static_cast<int>(8 * address);
            if (low < REG_DATA::_bitWidth) {
                int high = std::min(low + 31, REG_DATA::_bitWidth - 1);
                packed.range(high, low) = val;
                m_val.sc_unpack(packed);
            }
        }
        // Each 32-bit word takes effect on its own write, as in the generated RTL.
        if (m_event != nullptr)
        {
            m_event->notify();
        }
    }
    bool cpu_write_with_error(uint64_t address, uint32_t val) override
    {
        cpu_write(address, val);
        return m_writeErrorHandler ? m_writeErrorHandler(address, val) : false;
    }
    void setWriteErrorHandler(std::function<bool(uint64_t, uint32_t)> handler)
    {
        m_writeErrorHandler = std::move(handler);
    }
    REG_DATA read(void)
    {
        return m_val;
    }
    void write(REG_DATA val)
    {
        m_val = val;
        if (m_event != nullptr)
        {
            m_event->notify();
        }
    }
    void copy(REG_DATA& to)
    {
        to = *this;
    }
    void registerEvent(sc_event *event)
    {
        m_event = event;
    }
    REG_DATA m_val;
    sc_event *m_event=nullptr;
private:
    std::function<bool(uint64_t, uint32_t)> m_writeErrorHandler;
};

template <class REG_DATA, class PORT, int N, bool RO>
class hwRegisterIf : public regBase
{
public:
    hwRegisterIf(PORT *port_) : m_port(port_)
    {
       memset(&m_val, 0, sizeof(m_val));
    }
    hwRegisterIf(PORT *port_, const typename REG_DATA::_packedSt& val) : m_port(port_)
    {
        m_val.unpack(val);
    };
    uint32_t cpu_read(uint64_t address) override
    {
        Q_ASSERT_CTX(address < N, "", "Address out of range");
        uint32_t val;
        m_val = (*m_port)->readNonBlocking();
        m_val_sc = m_val.sc_pack();
        val = (uint32_t) m_val_sc.range(8*address+31, 8*address).to_uint64();
        return val;
    }
    void cpu_write(uint64_t address, uint32_t val) override
    {
        if constexpr (RO)
        {
            // Match typical APB regs RTL: writes to RO registers are ignored
            // (ACK with no state change). Do not abort the simulation.
            (void)address;
            (void)val;
            return;
        } else {
            Q_ASSERT_CTX(address < N, "", "Address out of range");
            // Each 32-bit word takes effect on its own write, as in the generated RTL.
            m_val_sc = m_val.sc_pack();
            m_val_sc.range(8*address+31, 8*address) = val;
            m_val.sc_unpack(m_val_sc);
            // Command only: do not clobber the APB read mirror (busy-lock / W1C).
            (*m_port)->reg_write_cmd(m_val);
        }
    }
    bool cpu_write_with_error(uint64_t address, uint32_t val) override
    {
        cpu_write(address, val);
        return m_writeErrorHandler ? m_writeErrorHandler(address, val) : false;
    }
    void setWriteErrorHandler(std::function<bool(uint64_t, uint32_t)> handler)
    {
        m_writeErrorHandler = std::move(handler);
    }
    void copy(REG_DATA& to)
    {
        to = *this;
    }
    REG_DATA m_val;
private:
    sc_bv<N*8> m_val_sc;
    PORT *m_port;
    std::function<bool(uint64_t, uint32_t)> m_writeErrorHandler;
};

#endif //(HWREGISTER_H)
