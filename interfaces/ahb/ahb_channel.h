// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#ifndef AHB_CHANNEL_H
#define AHB_CHANNEL_H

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
#include "bitTwiddling.h"
#include <memory>
#include <queue>
#include <format>
#include "ahbCommon.h"

// sendAddr( A, D )
//          -------> receiveAddr( &A, &D )
//                   sendResp( R )
// receiveResp( &R ) <-------
//
// A write carries its data in the address call, because an AHB manager cannot
// stall its own data phase and so has the data when it issues the address. D is
// ignored on a read. The address and the response run on separate sub-channels,
// so a manager with one thread for each can issue the address of transfer N+1
// while transfer N is in its data phase. Data phases complete in address order.
//
// HMASTLOCK is protocol state that spans transfers and the cycles between them,
// so it is not a field of the address. The manager brackets a locked sequence
// with hmastLock() and hmastUnlock(), and each transfer carries the lock that
// held when its sendAddr() was called. The subordinate gets that bit from
// receiveAddr(), and the level, which a manager's release drops, from
// hmastLocked() and hmastUnlockEvent().
//
// ahb is also a register bus. The register-bus calls apb has, request(),
// requestWithResponse(), reqReceive(), complete() and receivedWantsResponse(),
// are built on the calls above, so the generated register code, the tee and
// the thunker serve both. Each register-bus transfer is one SINGLE NONSEQ of a
// whole data word with HPROT AHB_REG_HPROT. One sent between hmastLock() and
// hmastUnlock() is locked like any other transfer. Every AHB transfer has a
// response, so a write that request() posts still waits for it.

template <typename A>
struct ahbAddrSt
{
    A           haddr;     // Transfer address
    _ahbTransT  htrans;    // Transfer type, NONSEQ or SEQ for a transfer the subordinate acts on
    bool        hwrite;    // One write, zero read
    _ahbSizeT   hsize;     // Bytes in transfer, encoded as log2
    _ahbBurstT  hburst;    // Burst type and length
    _ahbProtT   hprot;     // Protection control

    static constexpr unsigned int addrWidth = A::_bitWidth; // number of bits in haddr
    static constexpr unsigned int transWidth = AHB_TRANS_WIDTH; // number of bits in htrans
    static constexpr unsigned int writeWidth = 1; // number of bits in hwrite
    static constexpr unsigned int sizeWidth = AHB_SIZE_WIDTH; // number of bits in hsize
    static constexpr unsigned int burstWidth = AHB_BURST_WIDTH; // number of bits in hburst
    static constexpr unsigned int protWidth = AHB_PROT_WIDTH; // number of bits in hprot

    static constexpr unsigned int _bitWidth = addrWidth + transWidth + writeWidth + sizeWidth + burstWidth + protWidth;
    static constexpr unsigned int _byteWidth = (_bitWidth + 7)>>3;
    static constexpr unsigned int _packedSize = (_byteWidth + 7)>>3;

    typedef uint64_t _packedSt[_packedSize];

    ahbAddrSt() : htrans(AHBTRANS_NONSEQ), hwrite(false), hsize(0), hburst(AHBBURST_SINGLE), hprot(0) {}

    inline bool operator == (const ahbAddrSt< A > & rhs) const {
        return (
            rhs.haddr == haddr &&
            rhs.htrans == htrans &&
            rhs.hwrite == hwrite &&
            rhs.hsize == hsize &&
            rhs.hburst == hburst &&
            rhs.hprot == hprot
        );
    }
    inline friend void sc_trace(sc_trace_file *tf, const ahbAddrSt< A > & v, const std::string & NAME ) {
        sc_trace(tf,v.haddr, NAME + ".haddr");
        sc_trace(tf,v.htrans, NAME + ".htrans");
        sc_trace(tf,v.hwrite, NAME + ".hwrite");
        sc_trace(tf,v.hsize, NAME + ".hsize");
        sc_trace(tf,v.hburst, NAME + ".hburst");
        sc_trace(tf,v.hprot, NAME + ".hprot");
    }
    inline friend ostream& operator << ( ostream& os, ahbAddrSt< A > const & v ) {
        os << "("
           << v.haddr.prt() << ", "
           << _ahbTransT_prt(v.htrans) << ", "
           << (int)v.hwrite << ", "
           << (int)v.hsize << ", "
           << _ahbBurstT_prt(v.hburst) << ", "
           << (int)v.hprot << ");";
        return os;
    }
    std::string prt(bool all=false) const
    {
        std::stringstream ss;
        ss << "haddr:" << haddr.prt()
           << " htrans:" << _ahbTransT_prt(htrans)
           << " hwrite:0x" << std::hex << std::setw(1) << (int)hwrite
           << " hsize:0x" << std::hex << std::setw(1) << (int)hsize
           << " hburst:" << _ahbBurstT_prt(hburst)
           << " hprot:0x" << std::hex << std::setw(1) << (int)hprot;
        return(ss.str());
    }
    static const char * getValueType(void)
    {
        return( A::getValueType() );
    }
    inline uint64_t getStructValue(void) const
    {
        return( haddr.getStructValue() );
    }
    inline void pack(_packedSt &_ret) const
    {
        uint16_t _pos{0};
        memset(&_ret, 0, ahbAddrSt::_byteWidth);
        pack_payload_bits((uint64_t *)&_ret, _pos, haddr, addrWidth);
        _pos += addrWidth;
        pack_bits((uint64_t *)&_ret, _pos, htrans, transWidth);
        _pos += transWidth;
        pack_bits((uint64_t *)&_ret, _pos, hwrite, writeWidth);
        _pos += writeWidth;
        pack_bits((uint64_t *)&_ret, _pos, hsize, sizeWidth);
        _pos += sizeWidth;
        pack_bits((uint64_t *)&_ret, _pos, hburst, burstWidth);
        _pos += burstWidth;
        pack_bits((uint64_t *)&_ret, _pos, hprot, protWidth);
        _pos += protWidth;
    }
    inline void unpack(_packedSt &_src)
    {
        uint16_t _pos{0};
        unpack_payload_bits(haddr, _src, _pos, addrWidth);
        _pos += addrWidth;
        unpack_scalar_bits(htrans, _src, _pos, transWidth);
        _pos += transWidth;
        unpack_scalar_bits(hwrite, _src, _pos, writeWidth);
        _pos += writeWidth;
        unpack_scalar_bits(hsize, _src, _pos, sizeWidth);
        _pos += sizeWidth;
        unpack_scalar_bits(hburst, _src, _pos, burstWidth);
        _pos += burstWidth;
        unpack_scalar_bits(hprot, _src, _pos, protWidth);
        _pos += protWidth;
    }

};

template <typename D>
struct ahbRespSt
{
    D       hrdata; // Read data, unused on a write
    bool    hresp;  // One ERROR, zero OKAY

    static constexpr unsigned int dataWidth = D::_bitWidth; // number of bits in hrdata
    static constexpr unsigned int respWidth = 1; // number of bits in hresp

    static constexpr unsigned int _bitWidth = dataWidth + respWidth;
    static constexpr unsigned int _byteWidth = (_bitWidth + 7)>>3;
    static constexpr unsigned int _packedSize = (_byteWidth + 7)>>3;

    typedef uint64_t _packedSt[_packedSize];

    // A generated payload's constructor leaves its fields unset, and a write
    // response carries no read data, so hrdata starts at zero.
    ahbRespSt() : hresp(false)
    {
        typename D::_packedSt zero{};
        hrdata.unpack(zero);
    }

    inline bool operator == (const ahbRespSt< D > & rhs) const {
        return (
            rhs.hrdata == hrdata &&
            rhs.hresp == hresp
        );
    }
    inline friend void sc_trace(sc_trace_file *tf, const ahbRespSt< D > & v, const std::string & NAME ) {
        sc_trace(tf,v.hrdata, NAME + ".hrdata");
        sc_trace(tf,v.hresp, NAME + ".hresp");
    }
    inline friend ostream& operator << ( ostream& os, ahbRespSt< D > const & v ) {
        os << "("
           << v.hrdata.prt() << ", "
           << (v.hresp ? "ERROR" : "OKAY") << ");";
        return os;
    }
    std::string prt(bool all=false) const
    {
        std::stringstream ss;
        ss << "hrdata:" << hrdata.prt()
           << " hresp:" << (hresp ? "ERROR" : "OKAY");
        return(ss.str());
    }
    static const char * getValueType(void)
    {
        return( D::getValueType() );
    }
    inline uint64_t getStructValue(void) const
    {
        return( hrdata.getStructValue() );
    }
    inline void pack(_packedSt &_ret) const
    {
        uint16_t _pos{0};
        memset(&_ret, 0, ahbRespSt::_byteWidth);
        pack_payload_bits((uint64_t *)&_ret, _pos, hrdata, dataWidth);
        _pos += dataWidth;
        pack_bits((uint64_t *)&_ret, _pos, hresp, respWidth);
        _pos += respWidth;
    }
    inline void unpack(_packedSt &_src)
    {
        uint16_t _pos{0};
        unpack_payload_bits(hrdata, _src, _pos, dataWidth);
        _pos += dataWidth;
        unpack_scalar_bits(hresp, _src, _pos, respWidth);
        _pos += respWidth;
    }

};

// The address sub-channel's value: an address phase and, on a write, its data.
template <typename A, typename D>
struct ahbXferSt
{
    ahbAddrSt<A> addr;
    D            wdata;
    bool         hmastlock = false;

    std::string prt(bool all=false) const
    {
        const std::string lock = std::format(" hmastlock:0x{:x}", int(hmastlock));
        return addr.hwrite ? addr.prt(all) + lock + " hwdata:" + wdata.prt(all) : addr.prt(all) + lock;
    }
    static const char * getValueType(void)
    {
        return( A::getValueType() );
    }
    inline uint64_t getStructValue(void) const
    {
        return( addr.getStructValue() );
    }
};

// HPROT of a register-bus transfer: data access, privileged, the AHB default.
constexpr _ahbProtT AHB_REG_HPROT = 0b0011;

// HSIZE of a register-bus transfer, the whole data word.
template <class D>
constexpr _ahbSizeT ahbWordSize()
{
    _ahbSizeT size = 0;
    while ((1u << size) < D::_byteWidth) {
        size++;
    }
    return size;
}

template <class A, class D>
class ahb_in_if
: virtual public sc_interface, virtual public portBase
{
public:

    // register-bus completer. Every transfer needs complete(), a write too.
    void reqReceive( bool &isWrite, A &addr_, D &data_ )
    {
        ahbAddrSt<A> addr;
        receiveAddr(addr, data_);
        // The register-bus calls carry whole words, so a narrower transfer
        // stops the run rather than reach the registers as a word.
        Q_ASSERT_CTX(addr.hsize == ahbWordSize<D>(), sc_get_current_process_handle().name(), std::format("ahb reqReceive needs a whole-word transfer, got hsize {}", int(addr.hsize)));
        isWrite = addr.hwrite;
        addr_ = addr.haddr;
        m_regWrite = addr.hwrite;
    }
    void complete( const D &data_, bool error = false )
    {
        ahbRespSt<D> resp;
        if (!m_regWrite) {
            resp.hrdata = data_;
        }
        resp.hresp = error;
        sendResp(resp);
    }
    bool receivedWantsResponse() { return true; }

    // subordinate interfaces
    // D is the write data, meaningless on a read. hmastlock is HMASTLOCK as
    // sampled with this transfer's address phase.
    virtual void receiveAddr( ahbAddrSt<A>&, D&, bool& hmastlock ) = 0;
    // For a subordinate that ignores HMASTLOCK, as RTL may.
    void receiveAddr( ahbAddrSt<A>& addr_, D& wdata_ )
    {
        bool hmastlock;
        receiveAddr(addr_, wdata_, hmastlock);
    }
    virtual void sendResp( const ahbRespSt<D>& ) = 0; // completes the oldest data phase
    // Whether the manager's lock is held now. It rises as the subordinate takes
    // a locked transfer and falls as the manager releases the lock. A lock
    // always arrives with a transfer, so the event fires only on release, and
    // before any later transfer of that manager reaches the subordinate. Test
    // the level before waiting on the event, since the release can come before
    // the wait.
    virtual bool hmastLocked() = 0;
    virtual const sc_event& hmastUnlockEvent() = 0;
    // arbitration: reflects the address sub-channel, since the arbitration
    // decision on the dst side is made at the address phase
    virtual bool isActive() = 0;
    virtual bool isNotActive() = 0;
    virtual void setExternalEvent( sc_event *event ) = 0;

protected:
    // constructor
    ahb_in_if()
        {}

private:
    bool m_regWrite = false; // the transfer reqReceive() returned is a write
    // disabled
    ahb_in_if( const ahb_in_if<A, D>& );
    ahb_in_if<A, D>& operator = ( const ahb_in_if<A, D>& );
};


template <class A, class D>
class ahb_out_if
: virtual public sc_interface, virtual public portBase
{
public:
    // manager interfaces
    virtual void sendAddr( const ahbAddrSt<A>&, const D&, std::optional<std::string> str=std::nullopt ) = 0; // D is ignored on a read
    virtual void receiveResp( ahbRespSt<D>& ) = 0; // response of the oldest data phase
    // Transfers sent after hmastLock() are locked, so HMASTLOCK rises with the
    // first of them and not before. After hmastUnlock() they are unlocked, and
    // the lock is released once every transfer sent before the call has been
    // taken. hmastUnlock() with no lock held does nothing.
    virtual void hmastLock() = 0;
    virtual void hmastUnlock() = 0;

    // register-bus requester. Both return once the transfer's response
    // arrives; requestWithResponse() returns HRESP ERROR, and request() drops it.
    void request( bool isWrite, const A &addr_, D &data_ ) { regTransfer(isWrite, addr_, data_); }
    bool requestWithResponse( bool isWrite, const A &addr_, D &data_ ) { return regTransfer(isWrite, addr_, data_); }

protected:
    // constructor
    ahb_out_if()
        {}

private:
    bool regTransfer( bool isWrite, const A &addr_, D &data_ )
    {
        ahbAddrSt<A> addr;
        addr.haddr = addr_;
        addr.htrans = AHBTRANS_NONSEQ;
        addr.hwrite = isWrite;
        addr.hsize = ahbWordSize<D>();
        addr.hburst = AHBBURST_SINGLE;
        addr.hprot = AHB_REG_HPROT;
        sendAddr(addr, data_);
        ahbRespSt<D> resp;
        receiveResp(resp);
        if (!isWrite) {
            data_ = resp.hrdata;
        }
        return resp.hresp;
    }
    // disabled
    ahb_out_if( const ahb_out_if<A, D>& );
    ahb_out_if<A, D>& operator = ( const ahb_out_if<A, D>& );
};

class ahb_transaction_counter {
public:
    inline static uint64_t transactionNo{0};
};

template <class A, class D>
class ahb_channel
: public ahb_in_if<A, D>,
  public ahb_out_if<A, D>,
  public sc_prim_channel,
  public ahb_transaction_counter
{
public:
    // constructor const char * module, std::string block
    explicit ahb_channel( const char* name_, std::string block_, INTERFACE_AUTO_MODE autoMode=INTERFACE_AUTO_OFF)
      : sc_prim_channel( name_ ),
        m_addr_channel((std::string(name_) + "addr").c_str(), block_, BACKPRESSURE_ALLOWED),
        m_resp_channel((std::string(name_) + "resp").c_str(), block_, BACKPRESSURE_ALLOWED),
        m_addr_out((std::string(name_) + "addrOut").c_str()),
        m_resp_out((std::string(name_) + "respOut").c_str()),
        m_addr_in((std::string(name_) + "addrIn").c_str()),
        m_resp_in((std::string(name_) + "respIn").c_str()),
        m_reader(nullptr),
        m_writer(nullptr),
        m_logQueueAddr(std::make_shared<stringPingPong>()),
        m_logQueueResp(std::make_shared<stringPingPong>())
        {
            m_addr_in( m_addr_channel );
            m_addr_out( m_addr_channel );
            m_resp_in( m_resp_channel );
            m_resp_out( m_resp_channel );
            m_addr_channel.setLogQueue(m_logQueueAddr);
            m_resp_channel.setLogQueue(m_logQueueResp);
            logging::GetInstance().registerInterfaceStatus(std::string(name_), [this](void){ status();});
        }

    // destructor
    virtual ~ahb_channel() { }

    // interface methods
    virtual void register_port( sc_port_base&, const char* ) override;

    // out interfaces
    virtual void sendAddr( const ahbAddrSt<A>&, const D&, std::optional<std::string> str ) override;
    virtual void receiveResp( ahbRespSt<D>& ) override;
    virtual void hmastLock() override { a2c_mt::guard lk(m_mt_lock); m_lock_req = true; }
    virtual void hmastUnlock() override;

    // in interfaces
    using ahb_in_if<A, D>::receiveAddr;
    virtual void receiveAddr( ahbAddrSt<A>&, D&, bool& hmastlock ) override;
    virtual void sendResp( const ahbRespSt<D>& ) override;
    virtual bool hmastLocked() override { a2c_mt::guard lk(m_mt_lock); return m_locked; }
    virtual const sc_event& hmastUnlockEvent() override { return m_unlock_event; }
    virtual bool isActive() override { return m_addr_in->isActive(); }
    virtual bool isNotActive() override { return m_addr_in->isNotActive(); }
    virtual void setExternalEvent( sc_event *event ) override { m_addr_in->setExternalEvent(event); }
    // The transfer the manager offers and the subordinate has not taken. Its
    // sendAddr() still blocks, so a BFM can drive it on the pins and take it
    // with receiveAddr() only when the HDL does.
    bool offered( ahbAddrSt<A> &addr_, D &wdata_, bool &hmastlock_ ) const
    {
        ahbXferSt<A, D> xfer;
        if (!m_addr_channel.offered(xfer)) {
            return false;
        }
        addr_ = xfer.addr;
        wdata_ = xfer.wdata;
        hmastlock_ = xfer.hmastlock;
        return true;
    }
    // receiveResp() calls counted and notified as each starts, so a BFM can
    // tell whether the manager was waiting for a response.
    uint64_t respEntered() const { a2c_mt::guard lk(m_mt_lock); return m_resp_entered; }
    const sc_event &respEnteredEvent() const { return m_resp_entered_event; }
    // sendAddr() calls counted as each starts, before its timed delay, and
    // transfers counted, stamped and notified as receiveAddr() takes each, so
    // a BFM can tell whether the manager has a sendAddr() outstanding.
    uint64_t addrEntered() const { a2c_mt::guard lk(m_mt_lock); return m_addr_entered; }
    uint64_t addrTaken() const { a2c_mt::guard lk(m_mt_lock); return m_addr_taken; }
    const sc_time &addrTakenTime() const { return m_addr_taken_time; }
    const sc_event &addrTakenEvent() const { return m_addr_taken_event; }
    // A BFM sends each response only after the RTL has ended its data phase,
    // and a manager cannot refuse or slow one, so --delay no longer applies
    // to the responses.
    void setRespHdlWriter() { m_resp_channel.setHdlCompletes(); }

    // other methods
    void trace( sc_trace_file* tf ) const override;

    virtual void print( ::std::ostream& = ::std::cout ) const override;
    virtual void dump( ::std::ostream& = ::std::cout ) const override;
    virtual void status(void);

    virtual const char* kind() const override
        { return "ahb_channel"; }

    // portBase overrides
    void setMultiDriver(std::string name_, std::function<std::string(const uint64_t &value)> prt = nullptr) override
    {
        Q_ASSERT(false, std::format("multiple drivers on {} ahb interface is invalid", name_ ));
    }
    // every transfer, read or write, ends on the response sub-channel
    std::shared_ptr<trackerBase> getTracker(void) override { return (m_resp_in->getTracker());}
    virtual void setTeeBusy(bool busy) override { m_resp_in->setTeeBusy(busy); }
    virtual void setTandem(void) override { m_addr_channel.setTandem(); m_resp_channel.setTandem(); }
    virtual void setLogging(verbosity_e verbosity) override { m_addr_channel.setLogging(verbosity); m_resp_channel.setLogging(verbosity); }
    virtual void setTimed(int nsec, timedDelayMode mode) override { m_addr_channel.setTimed(nsec, mode); m_resp_channel.setTimed(nsec, mode); }
    virtual sc_prim_channel* getChannel(void) override { return this; }
protected:
    rdy_vld_channel<ahbXferSt<A, D>> m_addr_channel;
    rdy_vld_channel<ahbRespSt<D>> m_resp_channel;
public: // make these public for the tees/verif
    rdy_vld_out <ahbXferSt<A, D>> m_addr_out; // for sending address and write data (ahb_out)
    rdy_vld_out <ahbRespSt<D>> m_resp_out; // for sending response (ahb_in)
    rdy_vld_in <ahbXferSt<A, D>> m_addr_in; // for receiving address and write data (ahb_in)
    rdy_vld_in <ahbRespSt<D>> m_resp_in; // for receiving response (ahb_out)

protected:
    sc_port_base* m_reader; // used for static design rule checking
    sc_port_base* m_writer; // used for static design rule checking

private:
    std::queue<_ahb_transfer_st> m_resp_transfers; // transfers waiting for sendResp, in address order
    uint64_t m_resp_entered = 0;
    sc_event m_resp_entered_event;
    uint64_t m_addr_entered = 0;
    uint64_t m_addr_taken = 0;
    sc_time m_addr_taken_time;
    sc_event m_addr_taken_event;
    bool m_lock_req = false; // between the manager's hmastLock() and hmastUnlock()
    bool m_locked = false;   // the level the subordinate sees
    // For each hmastUnlock() still waiting, the number of transfers sent
    // before it, which must all be taken before the release.
    std::queue<uint64_t> m_release_after;
    sc_event m_unlock_event;
    mutable a2c_mt::spinlock m_mt_lock;
    void releaseTaken();
    // disabled
    ahb_channel( const ahb_channel<A, D>& );
    ahb_channel& operator = ( const ahb_channel<A, D>& );
    std::shared_ptr<stringPingPong> m_logQueueAddr;
    std::shared_ptr<stringPingPong> m_logQueueResp;
    void pushTransactionLog(interfaceBase &ifb, std::shared_ptr<stringPingPong> &queue, const _ahb_transfer_st &txn);
};

template <class A, class D>
inline void ahb_channel<A, D>::register_port( sc_port_base& port_,
                const char* if_typename_ )
{
    std::string nm( if_typename_ );
    if( nm == typeid( ahb_in_if<A, D> ).name() )
    {
        // only one reader can be connected
        if( m_reader != 0 ) {
            SC_REPORT_ERROR( SC_ID_MORE_THAN_ONE_FIFO_READER_, 0 );
            // may continue, if suppressed
        }
        m_reader = &port_;
    } else if( nm == typeid( ahb_out_if<A, D> ).name() )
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
                         "ahb_channel<A, D> port not recognized" );
        // may continue, if suppressed
    }
}

template <class A, class D>
inline void ahb_channel<A, D>::pushTransactionLog(interfaceBase &ifb, std::shared_ptr<stringPingPong> &queue, const _ahb_transfer_st &txn)
{
    if (ifb.log_.isMatch(LOG_NORMAL)) {
        if (txn.transactionStr) {
            queue->push(*txn.transactionStr);
        } else {
            queue->push(std::format("HTX#{:x} ", txn.transactionNo));
        }
    }
}

template <class A, class D>
inline void ahb_channel<A, D>::sendAddr( const ahbAddrSt<A>& addr_, const D& wdata_, std::optional<std::string> str )
{
    // IDLE and BUSY carry no transfer, so they stay on the pins.
    Q_ASSERT(addr_.htrans == AHBTRANS_NONSEQ || addr_.htrans == AHBTRANS_SEQ, "ahb sendAddr htrans must be NONSEQ or SEQ");
    _ahb_transfer_st txn{a2c_mt::next_counter(transactionNo), std::move(str)};
    pushTransactionLog(m_addr_channel, m_logQueueAddr, txn);
    bool lock_req;
    {
        a2c_mt::guard lk(m_mt_lock);
        m_addr_entered++;
        lock_req = m_lock_req;
        m_resp_transfers.push(std::move(txn));
    }
    m_addr_out->write(ahbXferSt<A, D>{addr_, wdata_, lock_req});
}

template <class A, class D>
inline void ahb_channel<A, D>::hmastUnlock()
{
    a2c_mt::guard lk(m_mt_lock);
    if (!m_lock_req) {
        return;
    }
    m_lock_req = false;
    m_release_after.push(m_addr_entered);
    releaseTaken();
}

// The event is notified immediately, so a process waiting on it runs in the
// release's delta. A later transfer reaches the subordinate a delta after the
// release at the earliest, because the manager sends it after hmastUnlock() and
// a read returns a delta after the write it takes.
template <class A, class D>
inline void ahb_channel<A, D>::releaseTaken()
{
    while (!m_release_after.empty() && m_addr_taken >= m_release_after.front()) {
        m_release_after.pop();
        if (m_locked) {
            m_locked = false;
            m_addr_channel.log_.logPrint("hmastlock released");
            m_unlock_event.notify();
        }
    }
}

template <class A, class D>
inline void ahb_channel<A, D>::receiveResp( ahbRespSt<D>& resp_ )
{
    {
        a2c_mt::guard lk(m_mt_lock);
        m_resp_entered++;
        m_resp_entered_event.notify();
    }
    m_resp_in->read(resp_);
}

template <class A, class D>
inline void ahb_channel<A, D>::receiveAddr( ahbAddrSt<A> &addr_, D &wdata_, bool &hmastlock_ )
{
    ahbXferSt<A, D> xfer;
    m_addr_in->read(xfer);
    {
        a2c_mt::guard lk(m_mt_lock);
        m_addr_taken++;
        m_addr_taken_time = sc_time_stamp();
        m_addr_taken_event.notify();
        if (xfer.hmastlock) {
            m_locked = true;
        }
        releaseTaken();
    }
    addr_ = xfer.addr;
    wdata_ = xfer.wdata;
    hmastlock_ = xfer.hmastlock;
}

template <class A, class D>
inline void ahb_channel<A, D>::sendResp( const ahbRespSt<D>& resp_ )
{
    _ahb_transfer_st txn{0, std::nullopt};
    {
        a2c_mt::guard lk(m_mt_lock);
        if (m_resp_transfers.empty()) {
            lk.unlock();
            m_resp_channel.log_.logPrint(std::format("response without an address: {}", resp_.prt()));
            Q_ASSERT(false, "ahb sendResp without an address");
        }
        txn = std::move(m_resp_transfers.front());
        m_resp_transfers.pop();
    }
    pushTransactionLog(m_resp_channel, m_logQueueResp, txn);
    m_resp_out->write(resp_);
}

template <class A, class D>
void ahb_channel<A, D>::status(void)
{
    if (!m_resp_transfers.empty()) {
        m_resp_channel.log_.logPrint(
            std::format("{} has {} transfers without a response", name(), m_resp_transfers.size()),
            LOG_IMPORTANT);
    }
    if (m_locked || m_lock_req || !m_release_after.empty()) {
        m_addr_channel.log_.logPrint(
            std::format("{} hmastlock level:{} requested:{} pending releases:{}", name(), int(m_locked),
                        int(m_lock_req), m_release_after.size()),
            LOG_IMPORTANT);
    }
}

template <class A, class D>
inline void ahb_channel<A, D>::trace( sc_trace_file* tf ) const
{
    (void) tf; /* ignore potentially unused parameter */
}


template <class A, class D>
inline void ahb_channel<A, D>::print( ::std::ostream& os ) const
{
    m_addr_channel.print(os);
    m_resp_channel.print(os);
}

template <class A, class D>
inline void ahb_channel<A, D>::dump( ::std::ostream& os ) const
{

}

template <class A, class D>
inline ::std::ostream& operator << ( ::std::ostream& os, const ahb_channel<A, D>& a )
{
    a.print( os );
    return os;
}

template <class A, class D>
using ahb_out = sc_port<ahb_out_if<A, D> >;
template <class A, class D>
using ahb_in = sc_port<ahb_in_if<A, D> >;

#endif // AHB_CHANNEL_H
