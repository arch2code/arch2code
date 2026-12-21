#ifndef ADDRESSMAP_H
#define ADDRESSMAP_H
#include <algorithm>
#include <cstdint>
#include <string>
#include <memory>
#include <functional>
#include "systemc.h"
#include "logging.h"
#include <format>
#include "addressBase.h"
#include "q_assert.h"



enum addressElementType {REG, MEM};

struct addressElement {
    addressElement(uint64_t _address, uint64_t _size, addressElementType _type,std::string _name, addressBase *_ptr, std::function<void(bool, uint64_t, uint32_t&)> _accessFunc):
        m_address(_address), m_size(_size), m_type(_type), m_name(_name), m_ptr(_ptr), m_accessFunc(_accessFunc) {}
    uint64_t m_address;
    uint64_t m_size;
    addressElementType m_type;
    std::string m_name;
    addressBase *m_ptr;
    std::function<void(bool, uint64_t, uint32_t&)> m_accessFunc; // function for memory access
};

class addressMap
{
public:
    addressMap(logBlock &log) : log_(log)  {}
    uint64_t getLastWriteAddress(void)
    {
        return m_lastWriteAddress;
    }
    void addRegister(uint64_t address, uint64_t size, std::string name, addressBase *ptr)
    {
        Q_ASSERT_CTX(m_addressMap.size()==0 || (address >= m_addressMap.back().m_address + m_addressMap.back().m_size), name, "Address overlap");
        m_addressMap.emplace_back(addressElement(address, size, addressElementType::REG, name, ptr, nullptr));
    }
    void addMemory(uint64_t address, uint64_t size, std::string name, addressBase *ptr)
    {
        Q_ASSERT_CTX(m_addressMap.size()==0 || (address >= m_addressMap.back().m_address + m_addressMap.back().m_size), name, "Address overlap");
        m_addressMap.emplace_back(addressElement(address, size, addressElementType::MEM, name, ptr, nullptr));
    }
    void addMemory(uint64_t address, uint64_t size, std::string name)
    {
        Q_ASSERT_CTX(m_addressMap.size()==0 || (address >= m_addressMap.back().m_address + m_addressMap.back().m_size), name, "Address overlap");
        m_addressMap.emplace_back(addressElement(address, size, addressElementType::MEM, name, nullptr, nullptr));
    }
    // Overload that takes structure byte width and word lines, calculates size internally
    void addMemory(uint64_t address, uint16_t structByteWidth, uint64_t wordLines, std::string name, addressBase *ptr)
    {
        uint64_t size = nextPowerOf2min4(structByteWidth) * wordLines;
        Q_ASSERT_CTX(m_addressMap.size()==0 || (address >= m_addressMap.back().m_address + m_addressMap.back().m_size), name, "Address overlap");
        m_addressMap.emplace_back(addressElement(address, size, addressElementType::MEM, name, ptr, nullptr));
    }
    void addMemory(uint64_t address, uint16_t structByteWidth, uint64_t wordLines, std::string name)
    {
        uint64_t size = nextPowerOf2min4(structByteWidth) * wordLines;
        Q_ASSERT_CTX(m_addressMap.size()==0 || (address >= m_addressMap.back().m_address + m_addressMap.back().m_size), name, "Address overlap");
        m_addressMap.emplace_back(addressElement(address, size, addressElementType::MEM, name, nullptr, nullptr));
    }
    void cpu_write(uint64_t address, uint32_t val) {
        (void)cpu_write_with_error(address, val);
    }
    bool cpu_write_with_error(uint64_t address, uint32_t val) {
        return writeElement(find(address), address, val);
    }
    bool writeElement(addressElement *it, uint64_t address, uint32_t val) {
        m_lastWriteAddress = address;
        if (it->m_type == addressElementType::REG) {
            if (log_.isMatch(LOG_NORMAL)) {
                log_.logPrint(std::format("Reg {} Write Addr:0x{:x} Val:0x{:x}", it->m_name, address, val));
            }
        } else {
            if (it->m_accessFunc) {
                it->m_accessFunc(true, address, val);
                return false;
            }
            if (log_.isMatch(LOG_NORMAL)) {
                log_.logPrint(std::format("Mem {} Write Addr:0x{:x} Val:0x{:x}", it->m_name, address, val));
            }
        }
        return it->m_ptr->cpu_write_with_error((address - it->m_address), val);
    }
    uint32_t cpu_read(uint64_t address) {
        return readElement(find(address), address);
    }
    uint32_t readElement(addressElement *it, uint64_t address) {
        uint32_t val = 0;
        if (it->m_accessFunc) {
            it->m_accessFunc(false, address, val);
            return val;
        }
        val = it->m_ptr->cpu_read((address - it->m_address));
        if (log_.isMatch(LOG_NORMAL)) {
            if (it->m_type == addressElementType::REG) {
                log_.logPrint(std::format("Reg {} Read Addr:0x{:x} Val:0x{:x}", it->m_name, address, val));
            } else {
                log_.logPrint(std::format("Mem {} Read Addr:0x{:x} Val:0x{:x}", it->m_name, address, val));
            }
        }
        return val;
    }
    // Binary search on strictly-sorted m_addressMap (invariant enforced in addRegister/addMemory).
    addressElement *tryFind(uint64_t address) {
        auto it = std::upper_bound(m_addressMap.begin(), m_addressMap.end(), address,
            [](uint64_t addr, const addressElement &el) { return addr < el.m_address; });
        if (it != m_addressMap.begin()) {
            --it;
            if (maps(*it, address)) {
                return &(*it);
            }
        }
        return nullptr;
    }
    const addressElement *tryFind(uint64_t address) const {
        auto it = std::upper_bound(m_addressMap.begin(), m_addressMap.end(), address,
            [](uint64_t addr, const addressElement &el) { return addr < el.m_address; });
        if (it != m_addressMap.begin()) {
            --it;
            if (maps(*it, address)) {
                return &(*it);
            }
        }
        return nullptr;
    }
    addressElement *find(uint64_t address) {
        if (auto *el = tryFind(address)) {
            return el;
        }
        Q_ASSERT_CTX(false, "", std::format("Invalid address 0x{:x}", address));
        return nullptr;
    }
    bool contains(uint64_t address) const {
        return tryFind(address) != nullptr;
    }
private:
    // A register answers only at the offset of each of its 32-bit words, as the
    // generated RTL decodes it. Any other offset inside it is unmapped.
    static bool maps(const addressElement &it, uint64_t address)
    {
        return address >= it.m_address && address < it.m_address + it.m_size
            && (it.m_type == addressElementType::MEM || (address - it.m_address) % 4 == 0);
    }
    std::vector<addressElement> m_addressMap;
    uint64_t m_lastWriteAddress=0;
    logBlock &log_;  // parents logging reference
};


// Serves a register bus of any protocol whose completer interface BUS_IN_IF
// provides reqReceive(isWrite, addr, data) and complete(data, error).
// errorResponses: an unmapped access, and a write a register's write-error
// handler refuses, complete with the bus error response. Otherwise every
// access completes without it.
template <class ADDR, class DATA, template <class, class> class BUS_IN_IF>
void registerHandler(addressMap &regs, sc_port< BUS_IN_IF< ADDR, DATA > > &busIn, uint64_t addressMask, bool errorResponses = false)
{
    ADDR addr;
    DATA data;
    bool isWrite;
    while(true)
    {
        busIn->reqReceive(isWrite, addr, data);
        uint64_t address = addr._getAddress() & (addressMask);
        // An address that decodes to no register word or memory drops the write and reads 0xBADDC0DE,
        // as an empty decoder slot and the generated RTL do
        addressElement *el = regs.tryFind(address);
        if (el == nullptr)
        {
            if (isWrite)
            {
                logging::GetInstance().logDirect(std::format("{}: firmware write to unmapped address 0x{:x} dropped",
                                                             busIn.get_parent_object()->name(), addr._getAddress()), LOG_ALWAYS);
            } else {
                logging::GetInstance().logDirect(std::format("{}: firmware read of unmapped address 0x{:x} returns 0xBADDC0DE",
                                                             busIn.get_parent_object()->name(), addr._getAddress()), LOG_ALWAYS);
                // truncated to a data bus narrower than 32 bits
                constexpr uint64_t dataMask = DATA::_bitWidth >= 32 ? 0xFFFFFFFFull : (1ull << DATA::_bitWidth) - 1;
                data._setData(0xBADDC0DEull & dataMask);
            }
            busIn->complete(data, errorResponses);
            continue;
        }
        if (isWrite)
        {
            const bool slverr = regs.writeElement(el, address, data._getData());
            busIn->complete(data, errorResponses && slverr);
        } else {
            data._setData(regs.readElement(el, address));
            busIn->complete(data, false);
        }
    }
}

#endif //(ADDRESSMAP_H)
