#ifndef HWREGISTER_H
#define HWREGISTER_H
#include <cstdint>
#include <format>
#include <functional>
#include <initializer_list>
#include <string>
#include <type_traits>
#include <utility>
#include <variant>
#include <vector>

#include "asyncEvent.h"
#include "addressBase.h"
#include "logging.h"

// A:64 D:32 CPU Register access bus
// N : size of CPU D-Bus aligned data entry, in bytes
// READ_ZERO : a CPU read returns 0 (wo, wo1)
// WRITE_ONCE : each field takes only its first CPU write after reset (w1, wo1)

class regBase : public addressBase
{
public:
    regBase() {};
    virtual void cpu_write(uint64_t address, uint32_t val) = 0;  //virtual methods to be overridden in template
    virtual uint32_t cpu_read(uint64_t address) = 0;
private:
};

// A field of a write-once register. It lies inside one 32-bit word.
struct writeOnceField
{
    std::string name;
    int msb;
    int lsb;
};

// The written flag of each field of a write-once register; the fields,
// Reserved ones included, cover every bit. A CPU write to a field written
// since reset keeps the field's old bits and is logged under the register's
// name.
template <int N>
class writeOnceFields
{
public:
    writeOnceFields() = default;
    writeOnceFields(std::string name, std::initializer_list<writeOnceField> fields)
        : m_name(std::move(name)), m_fields(fields), m_written(m_fields.size(), false) {}
    // next holds old with the word at byte offset address replaced by the CPU write.
    void keepWritten(uint64_t address, const sc_bv<N*8>& old, sc_bv<N*8>& next)
    {
        for (size_t i = 0; i < m_fields.size(); i++)
        {
            const writeOnceField& f = m_fields[i];
            if (f.lsb / 32 != (int)(address / 4))
            {
                continue;
            }
            if (m_written[i])
            {
                next.range(f.msb, f.lsb) = old.range(f.msb, f.lsb);
                logging::GetInstance().logDirect(std::format("{}: firmware write to field {} of a write-once register at offset 0x{:x} dropped", m_name, f.name, address), LOG_ALWAYS);
            }
            m_written[i] = true;
        }
    }
private:
    std::string m_name;
    std::vector<writeOnceField> m_fields;
    std::vector<bool> m_written;
};

template <class REG_DATA, int N=4, bool RO=false, bool READ_ZERO=false, bool WRITE_ONCE=false>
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
    hwRegister(const typename REG_DATA::_packedSt& val, std::string name, std::initializer_list<writeOnceField> fields)
        : m_writeOnce(std::move(name), fields) {
        static_assert(WRITE_ONCE, "only a write-once register takes a name and fields");
        m_val.unpack(val);
    };
    uint32_t cpu_read(uint64_t address) override
    {
        Q_ASSERT_CTX(address < N, "", "Address out of range");
        if constexpr (READ_ZERO)
        {
            return 0;
        }
        uint32_t val;
        m_val_sc = m_val.sc_pack();
        val = (uint32_t) m_val_sc.range(8*address+31, 8*address).to_uint64();
        return val;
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
        m_val_sc = m_val.sc_pack();
        m_val_sc.range(8*address+31, 8*address) = val;
        if constexpr (WRITE_ONCE)
        {
            m_writeOnce.keepWritten(address, m_val.sc_pack(), m_val_sc);
        }
        m_val.sc_unpack(m_val_sc);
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
private:
    sc_bv<N*8> m_val_sc;
    [[no_unique_address]] std::conditional_t<WRITE_ONCE, writeOnceFields<N>, std::monostate> m_writeOnce;
};

template <class REG_DATA, class PORT, int N, bool RO, bool READ_ZERO=false, bool WRITE_ONCE=false>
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
    hwRegisterIf(PORT *port_, const typename REG_DATA::_packedSt& val, std::string name, std::initializer_list<writeOnceField> fields)
        : m_port(port_), m_writeOnce(std::move(name), fields)
    {
        static_assert(WRITE_ONCE, "only a write-once register takes a name and fields");
        m_val.unpack(val);
    };
    uint32_t cpu_read(uint64_t address) override
    {
        Q_ASSERT_CTX(address < N, "", "Address out of range");
        if constexpr (READ_ZERO)
        {
            return 0;
        }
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
            if constexpr (WRITE_ONCE)
            {
                m_writeOnce.keepWritten(address, m_val.sc_pack(), m_val_sc);
            }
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
    [[no_unique_address]] std::conditional_t<WRITE_ONCE, writeOnceFields<N>, std::monostate> m_writeOnce;
};

#endif //(HWREGISTER_H)
