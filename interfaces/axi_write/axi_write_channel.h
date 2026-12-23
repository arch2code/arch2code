// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#ifndef AXI_WRITE_CHANNEL_H
#define AXI_WRITE_CHANNEL_H

#include "sysc/kernel/sc_dynamic_processes.h"
#include "sysc/communication/sc_communication_ids.h"
#include "sysc/communication/sc_prim_channel.h"
#include "rdy_vld_channel.h"
#include "sysc/kernel/sc_event.h"
#include "sysc/kernel/sc_simcontext.h"
#include "sysc/tracing/sc_trace.h"
#include <typeinfo>
#include <iostream>
#include "portBase.h"
#include "interfaceBase.h"
#include "pingPongBuffer.h"
#include <memory>
#include <vector>
#include <queue>
#include <format>
#include "simpleQueue.h"
#include "axiCommon.h"
#include "optionalPayload.h"
#include "bitTwiddling.h"

// sendAddr( A )
//          -------> receiveAddr( &A )
// sendData( D )
//          -------> receiveData( &D )
//
//                   sendResp( S )
// receiveResp( &S ) <-------

// id_t is optional, so its payload type ID and its bit width IDW sit last in
// the template argument list, after the USER sidebands (AWU, WU, BU): ID
// defaults to _axiIdT and IDW to 4, the width the companion SV interface and
// C++ templates already default an unbound id_t to. AWQ, the AWQOS payload
// (awqos_t), follows IDW in the port and channel templates.
template <typename D, typename S, typename U = std::monostate, typename ID = _axiIdT, unsigned IDW = 4>
struct axiWriteDataSt
{
    ID wid; // Write ID tag. This signal is the identification tag for the write data group of signals
    D wdata;     // Write data
    S wstrb;     // Write strobes. This signal indicates which byte lanes hold valid data
    bool wlast;  // Write last. This signal indicates the last transfer in a write burst transaction
    // WUSER sideband, qualified by the write data channel handshake. Declared
    // last so that an empty U occupies tail padding and leaves the offsets of
    // every other member untouched.
    [[no_unique_address]] U user;

    static constexpr unsigned int idWidth = IDW; // number of bits in wid
    static constexpr unsigned int dataWidth = D::_bitWidth; // number of bits in data
    static constexpr unsigned int strbWidth = S::_bitWidth; // number of bits in wstrb
    static constexpr unsigned int lastWidth = 1; // number of bits in wlast
    static constexpr unsigned int userWidth = optionalPayloadBitWidth<U>(); // number of bits in user

    static constexpr unsigned int _bitWidth = idWidth + dataWidth + strbWidth + lastWidth + userWidth;
    static constexpr unsigned int _byteWidth = (_bitWidth + 7)>>3;
    static constexpr unsigned int _packedSize = (_byteWidth + 7)>>3;

    typedef uint64_t _packedSt[_packedSize];

    axiWriteDataSt() {};

    static int getBurstSize(void) { return(sizeof(D));} // returns datapath width in bytes

    inline D * getDataPtr(void) {return &wdata;} // returns pointer to internal data element. Note this is unrelated to any backdoor

    inline bool operator == (const axiWriteDataSt< D, S, U, ID, IDW > & rhs) const {
        if constexpr (hasOptionalPayload<U>) {
            if (!(rhs.user == user)) { return false; }
        }
        return (
            rhs.wid == wid &&
            rhs.wdata == wdata &&
            rhs.wstrb == wstrb &&
            rhs.wlast == wlast
        );
    }
    inline friend void sc_trace(sc_trace_file *tf, const axiWriteDataSt< D, S, U, ID, IDW > & v, const std::string & NAME ) {
        sc_trace(tf,v.wid, NAME + ".wid");
        sc_trace(tf,v.wdata, NAME + ".wdata");
        sc_trace(tf,v.wstrb, NAME + ".rresp");
        sc_trace(tf,v.wlast, NAME + ".rlast");
        if constexpr (hasOptionalPayload<U>) { sc_trace(tf,v.user, NAME + ".wuser"); }
    }
    inline friend ostream& operator << ( ostream& os,  axiWriteDataSt< D, S, U, ID, IDW > const & v ) {
        os << "("
           << std::hex << std::setw(1) << (int)v.wid << ", "
           << v.wdata.prt() << ", "
           << v.wstrb.prt() << ", "
           << std::hex << std::setw(1) << (int)v.wlast << ");";
        return os;
    }
    std::string prt(bool all=false) const
    {
        std::stringstream ss;
        ss << "wid:0x" << std::hex << std::setw(1) << (int)wid
           << " wdata:" << wdata.prt()
           << " wstrb:" << wstrb.prt()
           << " wlast:0x" << std::hex << std::setw(1) << (int)wlast;
        return(ss.str());
    }
    static const char * getValueType(void)
    {
        return( D::getValueType() );
    }
    inline uint64_t getStructValue(void) const
    {
        return( wdata.getStructValue() );
    }

    inline void pack(_packedSt &_ret) const
    {
        uint16_t _pos{0};
        memset(&_ret, 0, axiWriteDataSt::_byteWidth);
        pack_bits((uint64_t *)&_ret, _pos, wid, idWidth);
        _pos += idWidth;
        pack_payload_bits((uint64_t *)&_ret, _pos, wdata, dataWidth);
        _pos += dataWidth;
        pack_payload_bits((uint64_t *)&_ret, _pos, wstrb, strbWidth);
        _pos += strbWidth;
        pack_bits((uint64_t *)&_ret, _pos, wlast, lastWidth);
        _pos += lastWidth;
        if constexpr (hasOptionalPayload<U>) {
            pack_payload_bits((uint64_t *)&_ret, _pos, user, userWidth);
            _pos += userWidth;
        }
    }

    inline void unpack(_packedSt &_src)
    {
        uint16_t _pos{0};
        unpack_scalar_bits(wid, _src, _pos, idWidth);
        _pos += idWidth;
        unpack_payload_bits(wdata, _src, _pos, dataWidth);
        _pos += dataWidth;
        unpack_payload_bits(wstrb, _src, _pos, strbWidth);
        _pos += strbWidth;
        unpack_scalar_bits(wlast, _src, _pos, lastWidth);
        _pos += lastWidth;
        if constexpr (hasOptionalPayload<U>) {
            unpack_payload_bits(user, _src, _pos, userWidth);
            _pos += userWidth;
        }
    }

};

// Q is the AWQOS payload (awqos_t), absent unless the interface binds it.
template <typename A, typename U = std::monostate, typename ID = _axiIdT, unsigned IDW = 4, typename Q = std::monostate>
struct axiWriteAddressSt
{
    ID          awid;    // Write address ID. This signal is the identification tag for the write address group of signals
    A           awaddr;  // Write address. The write address gives the address of the first transfer in a write burst transaction
    uint8_t     awlen;   // Burst length. This signal indicates the exact number of transfers in a burst.
    _axiSizeT   awsize;  // Burst size. This signal indicates the size of each transfer in the burst.
    _axiBurstT  awburst; // Master Burst type. The burst type and the size information determine how the address for each transfer within the burst is calculated
    // AWUSER sideband, qualified by the write address channel handshake.
    // Declared last so that an empty U occupies tail padding and leaves the
    // offsets of every other member untouched.
    [[no_unique_address]] U user;
    // AWQOS, qualified by the write address channel handshake. Declared after
    // user for the same reason.
    [[no_unique_address]] Q qos;

    static constexpr unsigned int idWidth = IDW; // number of bits in awid
    static constexpr unsigned int addrWidth = A::_bitWidth; // number of bits in awaddr
    static constexpr unsigned int lenWidth = 8; // number of bits in awlen
    static constexpr unsigned int sizeWidth = 3; // number of bits in awsize
    static constexpr unsigned int burstWidth = 2; // number of bits in awburst
    static constexpr unsigned int userWidth = optionalPayloadBitWidth<U>(); // number of bits in user
    static constexpr unsigned int qosWidth = optionalPayloadBitWidth<Q>(); // number of bits in qos
    static_assert(!hasOptionalPayload<Q> || qosWidth == 4, "AWQOS is 4 bits (AMBA AXI IHI 0022 Issue L A4.8.1, Table A4.17): bind awqos_t to a 4-bit structure");

    static constexpr unsigned int _bitWidth = idWidth + addrWidth + lenWidth + sizeWidth + burstWidth + userWidth + qosWidth;
    static constexpr unsigned int _byteWidth = (_bitWidth + 7)>>3;
    static constexpr unsigned int _packedSize = (_byteWidth + 7)>>3;

    typedef uint64_t _packedSt[_packedSize];

    // AWQOS defaults to 0x0 (AMBA AXI Table A4.17), so a requester that never sets it sends 0;
    // a generated structure's constructor leaves its members unset.
    axiWriteAddressSt() { if constexpr (hasOptionalPayload<Q>) { qos.unpack(0); } };

    inline bool operator == (const axiWriteAddressSt< A, U, ID, IDW, Q > & rhs) const {
        if constexpr (hasOptionalPayload<U>) {
            if (!(rhs.user == user)) { return false; }
        }
        if constexpr (hasOptionalPayload<Q>) {
            if (!(rhs.qos == qos)) { return false; }
        }
        return (
            rhs.awid == awid &&
            rhs.awaddr == awaddr &&
            rhs.awlen == awlen &&
            rhs.awsize == awsize &&
            rhs.awburst == awburst
        );
    }
    inline friend void sc_trace(sc_trace_file *tf, const axiWriteAddressSt< A, U, ID, IDW, Q > & v, const std::string & NAME ) {
        sc_trace(tf,v.awid, NAME + ".awid");
        sc_trace(tf,v.awaddr, NAME + ".awaddr");
        sc_trace(tf,v.awlen, NAME + ".awlen");
        sc_trace(tf,v.awsize, NAME + ".awsize");
        sc_trace(tf,v.awburst, NAME + ".awburst");
        if constexpr (hasOptionalPayload<U>) { sc_trace(tf,v.user, NAME + ".awuser"); }
        if constexpr (hasOptionalPayload<Q>) { sc_trace(tf,v.qos, NAME + ".awqos"); }
    }
    inline friend ostream& operator << ( ostream& os, axiWriteAddressSt< A, U, ID, IDW, Q > const & v ) {
        os << "("
           << (int)v.awid << ", "
           << v.awaddr.prt() << ", "
           << (int)v.awlen << ", "
           << (int)v.awsize << ", "
           << _axiBurstT_prt(v.awburst) << ");";
        return os;
    }
    std::string prt(bool all=false) const
    {
        std::stringstream ss;
        ss << "awid:0x" << std::hex << std::setw(1) << (int)awid
           << " awaddr:" << awaddr.prt()
           << " awlen:0x" << std::hex << std::setw(2) << std::setfill('0') << (int)awlen
           << " awsize:0x" << std::hex << std::setw(1) << (int)awsize
           << " awburst:" << _axiBurstT_prt(awburst);
        if constexpr (hasOptionalPayload<Q>) { ss << " awqos:" << qos.prt(); }
        return(ss.str());
    }
    static const char * getValueType(void)
    {
        return( A::getValueType() );
    }
    inline uint64_t getStructValue(void) const
    {
        return( awaddr.getStructValue() );
    }
    inline void pack(_packedSt &_ret) const
    {
        uint16_t _pos{0};
        memset(&_ret, 0, axiWriteAddressSt::_byteWidth);
        pack_bits((uint64_t *)&_ret, _pos, awid, idWidth);
        _pos += idWidth;
        pack_payload_bits((uint64_t *)&_ret, _pos, awaddr, addrWidth);
        _pos += addrWidth;
        pack_bits((uint64_t *)&_ret, _pos, awlen, lenWidth);
        _pos += lenWidth;
        pack_bits((uint64_t *)&_ret, _pos, awsize, sizeWidth);
        _pos += sizeWidth;
        pack_bits((uint64_t *)&_ret, _pos, awburst, burstWidth);
        _pos += burstWidth;
        if constexpr (hasOptionalPayload<U>) {
            pack_payload_bits((uint64_t *)&_ret, _pos, user, userWidth);
            _pos += userWidth;
        }
        if constexpr (hasOptionalPayload<Q>) {
            pack_payload_bits((uint64_t *)&_ret, _pos, qos, qosWidth);
            _pos += qosWidth;
        }
    }
    inline void unpack(_packedSt &_src)
    {
        uint16_t _pos{0};
        unpack_scalar_bits(awid, _src, _pos, idWidth);
        _pos += idWidth;
        unpack_payload_bits(awaddr, _src, _pos, addrWidth);
        _pos += addrWidth;
        unpack_scalar_bits(awlen, _src, _pos, lenWidth);
        _pos += lenWidth;
        unpack_scalar_bits(awsize, _src, _pos, sizeWidth);
        _pos += sizeWidth;
        unpack_scalar_bits(awburst, _src, _pos, burstWidth);
        _pos += burstWidth;
        if constexpr (hasOptionalPayload<U>) {
            unpack_payload_bits(user, _src, _pos, userWidth);
            _pos += userWidth;
        }
        if constexpr (hasOptionalPayload<Q>) {
            unpack_payload_bits(qos, _src, _pos, qosWidth);
            _pos += qosWidth;
        }
    }

};

template <typename U = std::monostate, typename ID = _axiIdT, unsigned IDW = 4>
struct axiWriteRespSt
{
    ID          bid;    // Write address ID. This signal is the identification tag for the write address group of signals
    _axiResponseT bresp; // Write response. This signal indicates the status of the write transaction
    // BUSER sideband, qualified by the write response channel handshake.
    // Declared last so that an empty U occupies tail padding and leaves the
    // offsets of every other member untouched.
    [[no_unique_address]] U user;

    static constexpr unsigned int idWidth = IDW; // number of bits in bid
    static constexpr unsigned int respWidth = 2; // number of bits in bresp
    static constexpr unsigned int userWidth = optionalPayloadBitWidth<U>(); // number of bits in user

    static constexpr unsigned int _bitWidth = idWidth + respWidth + userWidth;
    static constexpr unsigned int _byteWidth = (_bitWidth + 7)>>3;
    static constexpr unsigned int _packedSize = (_byteWidth + 7)>>3;

    typedef uint64_t _packedSt[_packedSize];

    axiWriteRespSt() {};

    inline bool operator == (const axiWriteRespSt< U, ID, IDW > & rhs) const {
        if constexpr (hasOptionalPayload<U>) {
            if (!(rhs.user == user)) { return false; }
        }
        return (
            rhs.bid == bid &&
            rhs.bresp == bresp
        );
    }
    inline friend void sc_trace(sc_trace_file *tf, const axiWriteRespSt< U, ID, IDW > & v, const std::string & NAME ) {
        sc_trace(tf,v.bid, NAME + ".bid");
        sc_trace(tf,v.bresp, NAME + ".bresp");
        if constexpr (hasOptionalPayload<U>) { sc_trace(tf,v.user, NAME + ".buser"); }
    }
    inline friend ostream& operator << ( ostream& os, axiWriteRespSt< U, ID, IDW > const & v ) {
        os << "("
           << (int)v.bid << ", "
           << _axiResponseT_prt(v.bresp) << ");";
        return os;
    }
    std::string prt(bool all=false) const
    {
        std::stringstream ss;
        ss << "bid:0x" << std::hex << std::setw(1) << (int)bid
           << " bresp:" << _axiResponseT_prt(bresp);
        return(ss.str());
    }
    static const char * getValueType(void)
    {
        return( "" );
    }
    inline uint64_t getStructValue(void) const
    {
        return( -1 );
    }
    inline void pack(_packedSt &_ret) const
    {
        uint16_t _pos{0};
        memset(&_ret, 0, axiWriteRespSt::_byteWidth);
        pack_bits((uint64_t *)&_ret, _pos, bid, idWidth);
        _pos += idWidth;
        pack_bits((uint64_t *)&_ret, _pos, bresp, respWidth);
        _pos += respWidth;
        if constexpr (hasOptionalPayload<U>) {
            pack_payload_bits((uint64_t *)&_ret, _pos, user, userWidth);
            _pos += userWidth;
        }
    }
    inline void unpack(_packedSt &_src)
    {
        uint16_t _pos{0};
        unpack_scalar_bits(bid, _src, _pos, idWidth);
        _pos += idWidth;
        unpack_scalar_bits(bresp, _src, _pos, respWidth);
        _pos += respWidth;
        if constexpr (hasOptionalPayload<U>) {
            unpack_payload_bits(user, _src, _pos, userWidth);
            _pos += userWidth;
        }
    }

};

// The default instantiation must stay bit and size identical to the
// pre-USER, non-template axiWriteRespSt.
static_assert(axiWriteRespSt<>::userWidth == 0, "empty BUSER must contribute no packed bits");
static_assert(axiWriteRespSt<>::_bitWidth == axiWriteRespSt<>::idWidth + axiWriteRespSt<>::respWidth,
              "axiWriteRespSt<> packed width changed");
static_assert(sizeof(axiWriteRespSt<>) == 8, "axiWriteRespSt<> storage size changed");

template <class A, class D, class S, class AWU = std::monostate, class WU = std::monostate, class BU = std::monostate, class ID = _axiIdT, unsigned IDW = 4, class AWQ = std::monostate>
class axi_write_in_if
: virtual public sc_interface, virtual public portBase
{
public:

    // receiver interfaces
    virtual void receiveAddr( axiWriteAddressSt<A, AWU, ID, IDW, AWQ>& ) = 0;
    virtual void receiveData( axiWriteDataSt<D, S, WU, ID, IDW>& ) = 0;
    virtual void receiveDataCycle(  axiWriteDataSt<D, S, WU, ID, IDW>& ) = 0;  // for multi cycle channels, gets one burst
    virtual void sendResp( const axiWriteRespSt<BU, ID, IDW>& ) = 0;
    virtual void sendRespCycle( const axiWriteRespSt<BU, ID, IDW>& ) = 0;
    virtual void push_burst(uint32_t burstCount) = 0; // push number of burst
    virtual uint8_t * getReceiveDataPtr(void) = 0;
    // Complete beats in the current received buffer; same lifetime as its pointer.
    virtual uint32_t getReceiveBeatCount(void) = 0;
    // arbitration: reflects the address sub-channel, since the arbitration
    // decision on the dst side is made at the address phase
    virtual bool isActive() = 0;
    virtual bool isNotActive() = 0;
    virtual void setExternalEvent( sc_event *event ) = 0;

protected:
    // constructor
    axi_write_in_if()
        {}

private:
    // disabled
    axi_write_in_if( const axi_write_in_if<A, D, S, AWU, WU, BU, ID, IDW, AWQ>& );
    axi_write_in_if<A, D, S, AWU, WU, BU, ID, IDW, AWQ>& operator = ( const axi_write_in_if<A, D, S, AWU, WU, BU, ID, IDW, AWQ>& );
};


template <class A, class D, class S, class AWU = std::monostate, class WU = std::monostate, class BU = std::monostate, class ID = _axiIdT, unsigned IDW = 4, class AWQ = std::monostate>
class axi_write_out_if
: virtual public sc_interface, virtual public portBase
{
public:
    // sender interfaces
    virtual void sendAddr( const axiWriteAddressSt<A, AWU, ID, IDW, AWQ>&, std::optional<std::string> str=std::nullopt ) = 0;
    virtual void sendData( const axiWriteDataSt<D, S, WU, ID, IDW>& ) = 0;
    virtual void sendData( const axiWriteDataSt<D, S, WU, ID, IDW>&, int burstCount ) = 0;
    virtual void sendDataCycle( const axiWriteDataSt<D, S, WU, ID, IDW>& ) = 0;
    virtual void receiveResp( axiWriteRespSt<BU, ID, IDW>& ) = 0;
    virtual void receiveRespCycle( axiWriteRespSt<BU, ID, IDW>& ) = 0;
    virtual uint8_t * getSendDataPtr(void) = 0;
    // Capacity in beats, used by buffered sendData(data) without an explicit count.
    // Zero for channels without a burst buffer.
    virtual uint32_t getSendBufferCapacity(void) = 0;

protected:
    // constructor
    axi_write_out_if()
        {}

private:
    // disabled
    axi_write_out_if( const axi_write_out_if<A, D, S, AWU, WU, BU, ID, IDW, AWQ>& );
    axi_write_out_if<A, D, S, AWU, WU, BU, ID, IDW, AWQ>& operator = ( const axi_write_out_if<A, D, S, AWU, WU, BU, ID, IDW, AWQ>& );
};

class axi_write_transaction_counter {
public:
    inline static uint64_t transactionNo{0};
};


template <class A, class D, class S, class AWU = std::monostate, class WU = std::monostate, class BU = std::monostate, class ID = _axiIdT, unsigned IDW = 4, class AWQ = std::monostate>
class axi_write_channel
: public axi_write_in_if<A, D, S, AWU, WU, BU, ID, IDW, AWQ>,
  public axi_write_out_if<A, D, S, AWU, WU, BU, ID, IDW, AWQ>,
  public sc_prim_channel,
  public axi_write_transaction_counter
{
public:
    // Each AXI channel allocates several vectors of transactionIdMax entries,
    // so its footprint grows as 2^IDW; ID must be wide enough to hold IDW
    // bits, since the id is stored in it directly rather than packed.
    static_assert(IDW >= 1 && IDW <= 16 && IDW <= 8 * sizeof(ID), "IDW must be >= 1 and <= 16, otherwise the per-channel transaction-tracking vectors (sized 2^IDW) become impractically large, and must fit in ID");
    static constexpr unsigned int transactionIdMax = 1u << IDW;

    // constructor const char * module, std::string block
    explicit axi_write_channel( const char* name_, std::string block_, INTERFACE_AUTO_MODE autoMode=INTERFACE_AUTO_OFF)
      : sc_prim_channel( name_ ),
        m_addr_channel((std::string(name_) + "addr").c_str(), block_, BACKPRESSURE_ALLOWED),
        m_data_channel((std::string(name_) + "data").c_str(), block_, BACKPRESSURE_ALLOWED),
        m_resp_channel((std::string(name_) + "resp").c_str(), block_, BACKPRESSURE_ALLOWED),
        m_addr_out((std::string(name_) + "addrOut").c_str()),
        m_data_out((std::string(name_) + "dataOut").c_str()),
        m_resp_out((std::string(name_) + "respOut").c_str()),
        m_addr_in((std::string(name_) + "addrIn").c_str()),
        m_data_in((std::string(name_) + "dataIn").c_str()),
        m_resp_in((std::string(name_) + "respIn").c_str()),
        m_reader(nullptr),
        m_writer(nullptr),
        m_resp_transactions(transactionIdMax),
        m_logQueueAddr(std::make_shared<stringPingPong>()),
        m_logQueueData(std::make_shared<stringPingPong>()),
        m_logQueueResp(std::make_shared<stringPingPong>())
        {
            m_addr_in( m_addr_channel );
            m_addr_out( m_addr_channel );
            m_data_in( m_data_channel );
            m_data_out( m_data_channel );
            m_resp_in( m_resp_channel );
            m_resp_out( m_resp_channel );
            m_addr_channel.setLogQueue(m_logQueueAddr);
            m_data_channel.setLogQueue(m_logQueueData);
            m_resp_channel.setLogQueue(m_logQueueResp);
        }

    explicit axi_write_channel( const char* name_, std::string block_, std::string multiCycleType_, int pingpong_size_, std::string trackerName_, INTERFACE_AUTO_MODE autoMode=INTERFACE_AUTO_OFF)
      : sc_prim_channel( name_ ),
        m_addr_channel((std::string(name_) + "addr").c_str(), block_, BACKPRESSURE_ALLOWED),
        m_data_channel((std::string(name_) + "data").c_str(), block_, BACKPRESSURE_ALLOWED, multiCycleType_, pingpong_size_*sizeof(axiWriteDataSt<D, S, WU, ID, IDW>), trackerName_),
        m_resp_channel((std::string(name_) + "resp").c_str(), block_, BACKPRESSURE_ALLOWED),
        m_addr_out((std::string(name_) + "addrOut").c_str()),
        m_data_out((std::string(name_) + "dataOut").c_str()),
        m_resp_out((std::string(name_) + "respOut").c_str()),
        m_addr_in((std::string(name_) + "addrIn").c_str()),
        m_data_in((std::string(name_) + "dataIn").c_str()),
        m_resp_in((std::string(name_) + "respIn").c_str()),
        m_reader(nullptr),
        m_writer(nullptr),
        m_resp_transactions(transactionIdMax),
        m_logQueueAddr(std::make_shared<stringPingPong>()),
        m_logQueueData(std::make_shared<stringPingPong>()),
        m_logQueueResp(std::make_shared<stringPingPong>())
        {
            m_addr_in( m_addr_channel );
            m_addr_out( m_addr_channel );
            m_data_in( m_data_channel );
            m_data_out( m_data_channel );
            m_resp_in( m_resp_channel );
            m_resp_out( m_resp_channel );
            Q_ASSERT(multiCycleType_ =="" || multiCycleType_ == "api_list_size" || multiCycleType_ == "fixed_size", "multiCycleType must be api_list_size or fixed_size");
            m_addr_channel.setLogQueue(m_logQueueAddr);
            m_data_channel.setLogQueue(m_logQueueData);
            m_resp_channel.setLogQueue(m_logQueueResp);
        }

    // destructor
    virtual ~axi_write_channel() { }

    // interface methods
    virtual void register_port( sc_port_base&, const char* ) override;

    // out interfaces
    virtual void sendAddr( const axiWriteAddressSt<A, AWU, ID, IDW, AWQ>&, std::optional<std::string> str ) override;
    virtual void sendData( const axiWriteDataSt<D, S, WU, ID, IDW>& ) override;
    virtual void sendData( const axiWriteDataSt<D, S, WU, ID, IDW>&, int burstCount ) override;
    virtual void sendDataCycle( const axiWriteDataSt<D, S, WU, ID, IDW>& ) override;
    virtual void receiveResp( axiWriteRespSt<BU, ID, IDW>& ) override;
    virtual void receiveRespCycle( axiWriteRespSt<BU, ID, IDW>& ) override;
    virtual uint8_t * getSendDataPtr( void ) override    { return m_data_out->getWritePtr();}
    virtual uint32_t getSendBufferCapacity(void) override
    {
        return m_data_channel.get_max_size() / sizeof(axiWriteDataSt<D, S, WU, ID, IDW>);
    }

    // in interfaces
    virtual void receiveAddr( axiWriteAddressSt<A, AWU, ID, IDW, AWQ>& ) override;
    virtual void receiveData( axiWriteDataSt<D, S, WU, ID, IDW>& ) override;
    virtual void receiveDataCycle( axiWriteDataSt<D, S, WU, ID, IDW>& ) override;
    virtual void sendResp( const axiWriteRespSt<BU, ID, IDW>& ) override;
    virtual void sendRespCycle( const axiWriteRespSt<BU, ID, IDW>& ) override;
    // sendAddr() queues the count itself when the W sender is cycle based,
    // so this call then queues nothing. It stays for models written before.
    virtual void push_burst(uint32_t burstCount) override
    {
        if (!(m_sender_cycle_transaction && !m_receiver_cycle_transaction)) {
            m_data_in->push_context(burstCount * sizeof(axiWriteDataSt<D, S, WU, ID, IDW>));
        }
    }
    virtual uint8_t * getReceiveDataPtr(void) override { return m_data_in->getReadPtr(); }
    virtual uint32_t getReceiveBeatCount(void) override
    {
        return m_data_channel.getReadBufferSize() / sizeof(axiWriteDataSt<D, S, WU, ID, IDW>);
    }
    virtual bool isActive() override { return m_addr_in->isActive(); }
    virtual bool isNotActive() override { return m_addr_in->isNotActive(); }
    // True when sendDataCycle would block until the next sendAddr: the
    // receiver is transactional, so it needs a burst's address before its
    // data, and a new burst would start with no address queued.
    bool sendDataCycleWaitsForAddr() const
    {
        return !m_receiver_cycle_transaction && m_data_sender_new_transaction && m_send_transactions.empty();
    }
    virtual void setExternalEvent( sc_event *event ) override { m_addr_in->setExternalEvent(event); }

    // other methods
    void trace( sc_trace_file* tf ) const override;

    virtual void print( ::std::ostream& = ::std::cout ) const override;
    virtual void dump( ::std::ostream& = ::std::cout ) const override;
    virtual void status(void);

    virtual const char* kind() const override
        { return "axi_write_channel"; }

    // portBase overrides
    void setMultiDriver(std::string name_, std::function<std::string(const uint64_t &value)> prt = nullptr) override
    {
        Q_ASSERT(false, std::format("multiple drivers on {} axiWr interface is invalid", name_ ));
    }
    std::shared_ptr<trackerBase> getTracker(void) override { return (m_data_in->getTracker());}
    virtual void setTeeBusy(bool busy) override { m_data_in->setTeeBusy(busy); }
    virtual void setTandem(void) override { m_addr_channel.setTandem(); m_data_channel.setTandem(); m_resp_channel.setTandem(); }
    virtual void setLogging(verbosity_e verbosity) override { m_addr_channel.setLogging(verbosity); m_data_channel.setLogging(verbosity); m_resp_channel.setLogging(verbosity); }
    virtual void setTimed(int nsec, timedDelayMode mode) override { m_addr_channel.setTimed(nsec, mode); m_data_channel.setTimed(nsec, mode); m_resp_channel.setTimed(nsec, mode);}
    virtual sc_prim_channel* getChannel(void) override { return this; }
    virtual void setCycleTransaction(portType type_) override
    {
        // A late call fails the run and leaves the buffer as it is.
        if (!cycleTransactionDeclOpen()) {
            Q_ASSERT(false, cycleTransactionLateMsg(type_));
            return;
        }
        Q_ASSERT(type_ != PORTTYPE_ANY, "For AXI read, PORTTYPE_IN or PORTTYPE_OUT must be specified");
        // axi in = axi_resp = data out
        if (type_ == PORTTYPE_IN) {
            m_receiver_cycle_transaction = true;
            m_data_out->setCycleTransaction();
        }
        // axi out = axi_req = data in
        if (type_ == PORTTYPE_OUT) {
            m_sender_cycle_transaction = true;
            m_data_in->setCycleTransaction();
         }
    }
protected:
    rdy_vld_channel<axiWriteAddressSt<A, AWU, ID, IDW, AWQ>> m_addr_channel;
    rdy_vld_channel<axiWriteDataSt<D, S, WU, ID, IDW>> m_data_channel;
    rdy_vld_channel<axiWriteRespSt<BU, ID, IDW>> m_resp_channel;
public: // make these public for the tees/verif
    rdy_vld_out <axiWriteAddressSt<A, AWU, ID, IDW, AWQ>> m_addr_out; // for sending address (axi_out)
    rdy_vld_out <axiWriteDataSt<D, S, WU, ID, IDW>> m_data_out; // for sending data (axi_out)
    rdy_vld_out <axiWriteRespSt<BU, ID, IDW>> m_resp_out; // for sending response (axi_in)
    rdy_vld_in <axiWriteAddressSt<A, AWU, ID, IDW, AWQ>> m_addr_in; // for receiving address (axi_in)
    rdy_vld_in <axiWriteDataSt<D, S, WU, ID, IDW>> m_data_in; // for receiving data (axi_in)
    rdy_vld_in <axiWriteRespSt<BU, ID, IDW>> m_resp_in; // for receiving response (axi_out)

protected:
    sc_port_base* m_reader; // used for static design rule checking
    sc_port_base* m_writer; // used for static design rule checking

private:
    sc_event m_address_synch_event;
    std::queue<_axi_transaction_st> m_send_transactions; // queue of transactions by transaction id per axi
    bool m_send_transaction_are_addr = true;
    std::vector<std::queue<_axi_transaction_st>> m_resp_transactions; // queue of transactions by transaction id per axi
    _axi_transaction_st m_current_send_data_transaction;
    _axi_transaction_st m_current_send_resp_transaction;
    bool m_sender_cycle_transaction = false;
    bool m_receiver_cycle_transaction = false;
    bool m_data_sender_new_transaction = true;
    // disabled
    axi_write_channel( const axi_write_channel<A, D, S, AWU, WU, BU, ID, IDW, AWQ>& );
    axi_write_channel& operator = ( const axi_write_channel<A, D, S, AWU, WU, BU, ID, IDW, AWQ>& );
    std::shared_ptr<stringPingPong> m_logQueueAddr;
    std::shared_ptr<stringPingPong> m_logQueueData;
    std::shared_ptr<stringPingPong> m_logQueueResp;
    void manageSendDataTransaction(const axiWriteDataSt<D, S, WU, ID, IDW> & data_);
    void handleSendTransactionLog(void);
    void manageSendRespTransaction(const axiWriteRespSt<BU, ID, IDW> & data_);
    void handleSendRespTransactionLog(void);
};

template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW, class AWQ>
inline void axi_write_channel<A, D, S, AWU, WU, BU, ID, IDW, AWQ>::register_port( sc_port_base& port_,
                const char* if_typename_ )
{
    std::string nm( if_typename_ );
    if( nm == typeid( axi_write_in_if<A, D, S, AWU, WU, BU, ID, IDW, AWQ> ).name() )
    {
        // only one reader can be connected
        if( m_reader != 0 ) {
            SC_REPORT_ERROR( SC_ID_MORE_THAN_ONE_FIFO_READER_, 0 );
            // may continue, if suppressed
        }
        m_reader = &port_;
    } else if( nm == typeid( axi_write_out_if<A, D, S, AWU, WU, BU, ID, IDW, AWQ> ).name() )
    {
        // only one writer can be connected
        if( m_writer != 0 ) {
            SC_REPORT_ERROR( SC_ID_MORE_THAN_ONE_FIFO_WRITER_, 0 );
            // may continue, if suppressed
        }
        m_writer = &port_;
    }
    else
    {
        SC_REPORT_ERROR( SC_ID_BIND_IF_TO_PORT_,
                         "axi_write_channel<A, D, S> port not recognized" );
        // may continue, if suppressed
    }
}
template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW, class AWQ>
inline void axi_write_channel<A, D, S, AWU, WU, BU, ID, IDW, AWQ>::manageSendDataTransaction(const axiWriteDataSt<D, S, WU, ID, IDW> & data_)
{
    if (m_send_transactions.empty() || !m_send_transaction_are_addr) {
        // if there are no transactions in the queue, then data is first so create a new transaction
        m_current_send_data_transaction = _axi_transaction_st(0, 0, 0, transactionNo++, std::nullopt);
        m_send_transactions.emplace(m_current_send_data_transaction);
        m_send_transaction_are_addr = false;
    } else {
        // addr is first so use the transaction from the queue and push to the response queue
        m_current_send_data_transaction = m_send_transactions.front();
        Q_ASSERT(m_current_send_data_transaction.id == data_.wid, "W burst id does not match the id of its AW");
        m_send_transactions.pop();
        m_resp_transactions[m_current_send_data_transaction.id].emplace(m_current_send_data_transaction);
    }
}
template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW, class AWQ>
inline void axi_write_channel<A, D, S, AWU, WU, BU, ID, IDW, AWQ>::handleSendTransactionLog(void)
{
    if (m_data_channel.log_.isMatch(LOG_NORMAL)) {
        if (m_current_send_data_transaction.transactionStr) {
            m_logQueueData->push(*m_current_send_data_transaction.transactionStr);
        } else {
            m_logQueueData->push(std::format("WTX#{:x} ",m_current_send_data_transaction.transactionNo));
        }
    }

}
template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW, class AWQ>
inline void axi_write_channel<A, D, S, AWU, WU, BU, ID, IDW, AWQ>::manageSendRespTransaction(const axiWriteRespSt<BU, ID, IDW> & resp_)
{
    if (m_resp_transactions[resp_.bid].empty()) {
        m_resp_channel.log_.logPrint(std::format("transaction id not valid: {}", resp_.prt()));
        Q_ASSERT(false, "B id matches no write burst waiting for a response");
    }
    m_current_send_resp_transaction = m_resp_transactions[resp_.bid].front();
    m_resp_transactions[resp_.bid].pop();
}
template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW, class AWQ>
inline void axi_write_channel<A, D, S, AWU, WU, BU, ID, IDW, AWQ>::handleSendRespTransactionLog(void)
{
    if (m_resp_channel.log_.isMatch(LOG_NORMAL)) {
        if (m_current_send_resp_transaction.transactionStr) {
            m_logQueueResp->push(*m_current_send_resp_transaction.transactionStr);
        } else {
            m_logQueueResp->push(std::format("WTX#{:x} ",m_current_send_resp_transaction.transactionNo));
        }
    }
}

// blocking transactional read
template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW, class AWQ>
inline void axi_write_channel<A, D, S, AWU, WU, BU, ID, IDW, AWQ>::receiveAddr( axiWriteAddressSt<A, AWU, ID, IDW, AWQ> &addr_ )
{
    m_addr_in->read(addr_);
}

template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW, class AWQ>
inline void axi_write_channel<A, D, S, AWU, WU, BU, ID, IDW, AWQ>::receiveData( axiWriteDataSt<D, S, WU, ID, IDW> &data_ )
{
    m_data_in->read(data_);
}


template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW, class AWQ>
void axi_write_channel<A, D, S, AWU, WU, BU, ID, IDW, AWQ>::receiveDataCycle(  axiWriteDataSt<D, S, WU, ID, IDW> & data_)
{
    m_data_in->readClocked(data_);
}

template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW, class AWQ>
inline void axi_write_channel<A, D, S, AWU, WU, BU, ID, IDW, AWQ>::sendAddr( const axiWriteAddressSt<A, AWU, ID, IDW, AWQ>& addr_, std::optional<std::string> str )
{
    uint64_t txn;
    if (m_send_transactions.empty() || m_send_transaction_are_addr) {
        // if there are no transactions in the queue, then address is first so create a new transaction
        txn = transactionNo++;
        m_send_transactions.emplace(addr_.awid, addr_.awlen, addr_.awsize, txn, std::move(str));
        m_send_transaction_are_addr = true;
    } else {
        // data is first so use the transaction from the queue and push to the response queue
        txn = m_send_transactions.front().transactionNo; // data only fills the transaction number
        m_send_transactions.pop();
        m_resp_transactions[addr_.awid].emplace(addr_.awid, addr_.awlen, addr_.awsize, txn, std::move(str));
    }
    if (m_addr_channel.log_.isMatch(LOG_NORMAL)) {
        if (str) {
            m_logQueueAddr->push(*str);
        } else {
            m_logQueueAddr->push(std::format("WTX#{:x} ",txn));
        }
    }
    if (m_sender_cycle_transaction && !m_receiver_cycle_transaction) {
        // as the sender is cycle based we need to pretend that the reader is providing the context for the multicycle data transfer
        m_data_in->push_context((addr_.awlen + 1) * sizeof(axiWriteDataSt<D, S, WU, ID, IDW>));
        m_address_synch_event.notify(); // incase the sender is waiting for the address
    }
    m_addr_out->write(addr_);
}

template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW, class AWQ>
void axi_write_channel<A, D, S, AWU, WU, BU, ID, IDW, AWQ>::sendData( const axiWriteDataSt<D, S, WU, ID, IDW>& data_ )
{
    manageSendDataTransaction(data_);
    handleSendTransactionLog();
    m_data_out->write(data_);
}
template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW, class AWQ>
void axi_write_channel<A, D, S, AWU, WU, BU, ID, IDW, AWQ>::sendData( const axiWriteDataSt<D, S, WU, ID, IDW>& data_, int burstCount )
{
    manageSendDataTransaction(data_);
    handleSendTransactionLog();
    m_data_out->write(data_, burstCount * sizeof(axiWriteDataSt<D, S, WU, ID, IDW>));
}


template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW, class AWQ>
inline void axi_write_channel<A, D, S, AWU, WU, BU, ID, IDW, AWQ>::sendDataCycle( const axiWriteDataSt<D, S, WU, ID, IDW>& data_)
{
    if (sendDataCycleWaitsForAddr()) {
        // A transactional receiver takes its size context from the address.
        wait(m_address_synch_event);
    }
    if (m_data_sender_new_transaction) {
        manageSendDataTransaction(data_);
        m_data_sender_new_transaction = false;
    }

    if (data_.wlast) {
        // next cycle will be a new transaction
        m_data_sender_new_transaction = true;
    }

    handleSendTransactionLog();
    m_data_out->writeClocked(data_);
}

template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW, class AWQ>
void axi_write_channel<A, D, S, AWU, WU, BU, ID, IDW, AWQ>::sendResp( const axiWriteRespSt<BU, ID, IDW>& resp_ )
{
    manageSendRespTransaction(resp_);
    handleSendRespTransactionLog();
    m_resp_out->write(resp_);
}


template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW, class AWQ>
void axi_write_channel<A, D, S, AWU, WU, BU, ID, IDW, AWQ>::sendRespCycle( const axiWriteRespSt<BU, ID, IDW>& resp_)
{
    sendResp(resp_);
}

template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW, class AWQ>
void axi_write_channel<A, D, S, AWU, WU, BU, ID, IDW, AWQ>::receiveResp( axiWriteRespSt<BU, ID, IDW>& resp_)
{
    m_resp_in->read(resp_);
}

template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW, class AWQ>
void axi_write_channel<A, D, S, AWU, WU, BU, ID, IDW, AWQ>::receiveRespCycle( axiWriteRespSt<BU, ID, IDW>& resp_)
{
    receiveResp(resp_);
}


template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW, class AWQ>
void axi_write_channel<A, D, S, AWU, WU, BU, ID, IDW, AWQ>::status(void)
{
    // nothing useful yet, as internal interfaces will give their own status
    //teeStatus();
}

template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW, class AWQ>
inline void axi_write_channel<A, D, S, AWU, WU, BU, ID, IDW, AWQ>::trace( sc_trace_file* tf ) const
{
    (void) tf; /* ignore potentially unused parameter */
}


template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW, class AWQ>
inline void axi_write_channel<A, D, S, AWU, WU, BU, ID, IDW, AWQ>::print( ::std::ostream& os ) const
{
    m_addr_channel.print(os);
    m_data_channel.print(os);
}

template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW, class AWQ>
inline void axi_write_channel<A, D, S, AWU, WU, BU, ID, IDW, AWQ>::dump( ::std::ostream& os ) const
{

}

template <class A, class D, class S, class AWU, class WU, class BU, class ID, unsigned IDW, class AWQ>
inline ::std::ostream& operator << ( ::std::ostream& os, const axi_write_channel<A, D, S, AWU, WU, BU, ID, IDW, AWQ>& a )
{
    a.print( os );
    return os;
}

template <class A, class D, class S, class AWU = std::monostate, class WU = std::monostate, class BU = std::monostate, class ID = _axiIdT, unsigned IDW = 4, class AWQ = std::monostate>
using axi_write_out = sc_port<axi_write_out_if<A, D, S, AWU, WU, BU, ID, IDW, AWQ> >;
template <class A, class D, class S, class AWU = std::monostate, class WU = std::monostate, class BU = std::monostate, class ID = _axiIdT, unsigned IDW = 4, class AWQ = std::monostate>
using axi_write_in = sc_port<axi_write_in_if<A, D, S, AWU, WU, BU, ID, IDW, AWQ> >;

#endif // AXI_WRITE_CHANNEL_H
