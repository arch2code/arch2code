// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#ifndef MEMORY_CHANNEL_H
#define MEMORY_CHANNEL_H

#include "sysc/communication/sc_communication_ids.h"
#include "sysc/communication/sc_prim_channel.h"
#include "sysc/communication/sc_interface.h"
#include "sysc/kernel/sc_event.h"
#include "sysc/kernel/sc_simcontext.h"
#include "sysc/tracing/sc_trace.h"
#include <functional>
#include <typeinfo>
#include <iostream>
#include "interfaceBase.h"
#include "trackerBase.h"
#include "portBase.h"
#include "bfmContractCheck.h"


// ----------------------------------------------------------------------------
//  CLASS : memory_in_if<A, D>
// ----------------------------------------------------------------------------

template <class A, class D>
class memory_in_if
: virtual public sc_interface, virtual public portBase
{
public:

    // blocking read/write
    virtual void reqReceive(bool &isWrite, A&, D& ) = 0;
    virtual void complete(const D&) = 0; // completion only on read
    virtual bool isActive() = 0;
    virtual bool isNotActive() = 0;
    virtual void setExternalEvent( sc_event *event ) = 0;
    // Called in the caller's thread as each request() or
    // requestNonBlocking() starts, so the completer sees the requester's
    // program order before it takes the request. For a request relayed by
    // an adapter, it runs in the original caller's thread instead, through
    // memory_out_if::observeRelayed().
    virtual void setRequestObserver( std::function<void(bool isWrite)> observer ) = 0;
    // Called by a memory BFM bound to this side, see memory_channel.
    virtual void setHdlPeer(void) {}

protected:
    // constructor
    memory_in_if() {}

private:
    // disabled
    memory_in_if( const memory_in_if<A, D>& );
    memory_in_if<A, D>& operator = ( const memory_in_if<A, D>& );
};

// ----------------------------------------------------------------------------
//  CLASS : memory_out_if<A, D>
// ----------------------------------------------------------------------------

template <class A, class D>
class memory_out_if
: virtual public sc_interface, virtual public portBase
{
public:
    // blocking req
    virtual void request(bool isWrite, const A&, D& ) = 0;
    virtual void requestNonBlocking(bool isWrite, const A&, D& data ) = 0; // non-blocking req for tee use only
    virtual void waitComplete(D&) = 0; // completion only on read
    // For an adapter that relays requests onto this channel: runs the request
    // observer in the caller's thread for the request the adapter relays
    // next, which the relay's own request() then does not observe again.
    virtual void observeRelayed(bool isWrite) = 0;
    // Called by a memory BFM bound to this side, see memory_channel.
    virtual void setHdlPeer(void) {}

protected:
    // constructor
    memory_out_if() {}

private:
    // disabled
    memory_out_if( const memory_out_if<A, D>& );
    memory_out_if<A, D>& operator = ( const memory_out_if<A, D>& );
};

// ----------------------------------------------------------------------------
//  CLASS : memory_channel<T>
//
//  The memory_channel<T> primitive channel class.
//
//  Protocol Waveforms (1-cycle latency):
//
//  1. Write Cycle
//           __    __    __
//  CLK   __|  |__|  |__|  |__
//           _____
//  EN    ___|     |__________
//           _____
//  WR    ___|     |__________
//        ________
//  ADDR  X__A0___X___________
//        ________
//  WDATA X__D0___X___________
//
//  2. Read Cycle
//           __    __    __
//  CLK   __|  |__|  |__|  |__
//           _____
//  EN    ___|     |__________
//
//  WR    ____________________
//        ________
//  ADDR  X__A1___X___________
//                    ________
//  RDATA XXXXXXXXXXXX__D1____X
// ----------------------------------------------------------------------------

template <class A, class D>
class memory_channel
: public memory_in_if<A, D>,
  public memory_out_if<A, D>,
  public sc_prim_channel
{
public:
    // constructor const char * module, std::string block
    explicit memory_channel( const char* name_, std::string block_, INTERFACE_AUTO_MODE autoModeReq=INTERFACE_AUTO_OFF, INTERFACE_AUTO_MODE autoModeData=INTERFACE_AUTO_OFF)
      : sc_prim_channel( name_ ),
        req_interfaceBase((std::string(name_) + "_req").c_str(), block_, autoModeReq, TIMED_DELAY_FIXED_TIMING),
        data_interfaceBase((std::string(name_) + "_data").c_str(), block_, autoModeData, TIMED_DELAY_FIXED_TIMING),
        m_channel_req_event( (std::string(name_) + "m_channel_req_event").c_str() ),
        m_channel_comp_event( (std::string(name_) + "m_channel_comp_event").c_str() ),
        m_reader(nullptr),
        m_writer(nullptr),
        m_value_written(false)
        {
            req_interfaceBase.setTracker(A::getValueType());
            data_interfaceBase.setTracker(D::getValueType());
            logging::GetInstance().registerInterfaceStatus(std::string(name_), [this](void){ status();});
        }

    // destructor
    virtual ~memory_channel() { }

    // interface methods
    virtual void register_port( sc_port_base&, const char* ) override;

    // requester interface
    virtual void request(bool isWrite, const A&, D& ) override;
    virtual void requestNonBlocking(bool isWrite, const A&, D& data ) override; // non-blocking req for tee use only
    virtual void waitComplete(D&) override; // completion only on read
    // completer interface
    virtual void reqReceive(bool &isWrite, A&, D& ) override;
    virtual void complete(const D&) override ;
    virtual bool isActive() override { a2c_mt::guard lk(m_mt_lock); return(m_req_pending); }
    virtual bool isNotActive() override { return(!isActive()); }
    virtual void setExternalEvent( sc_event *event ) override
    {
        m_external_event_ptr = event;
        m_external_arb = true;
    }
    virtual void setRequestObserver( std::function<void(bool isWrite)> observer ) override
    {
        m_request_observer = observer;
    }
    virtual void observeRelayed(bool isWrite) override
    {
        if (m_request_observer) {
            m_request_observer(isWrite);
            m_prestamped++;
        }
    }

    void trace( sc_trace_file* tf ) const override;

    virtual void print( ::std::ostream& = ::std::cout ) const override;
    virtual void dump( ::std::ostream& = ::std::cout ) const override;
    virtual void status(void);

    virtual const char* kind() const override
        { return "memory_channel"; }

    // portBase overrides
    void setMultiDriver(std::string name, std::function<std::string(const uint64_t &value)> prt = nullptr) override
    {
        req_interfaceBase.setMultiDriver(name, prt);
        data_interfaceBase.setMultiDriver(name, prt);
    }
    std::shared_ptr<trackerBase> getTracker(void) override { return (data_interfaceBase.tracker_);} // just return the data tracker
    virtual void setTeeBusy(bool busy) override { req_interfaceBase.teeBusy_ = busy; data_interfaceBase.teeBusy_ = busy;}
    virtual void setTandem(void) override { req_interfaceBase.setTandem(); data_interfaceBase.setTandem(); }
    virtual void setLogging(verbosity_e verbosity) override { req_interfaceBase.setLogging(verbosity); data_interfaceBase.setLogging(verbosity); }
    // Both bases ignore setTimed, so telling one logs the drop once per channel.
    virtual void setTimed(int nsec, timedDelayMode mode) override { req_interfaceBase.setTimed(nsec, mode); }
    virtual sc_prim_channel* getChannel(void) override { return this; }
    // The channel wakes a waiting model with immediate notifications. With a
    // BFM on the other side, that wake comes from a process at a clock edge,
    // so the model's next port call runs in the edge's own delta, paced by
    // the HDL rather than by a wait on the clock. The model thread records
    // such a wake for the clock-paced check.
    virtual void setHdlPeer(void) override { m_hdl_peer = true; }

protected:
    A   m_addr; // typically this is the address field plus any user defined fields
    D   m_data;     // read or write data
    // for apb we can have trackers on both sides so instead of inheritance we use composition
    interfaceBase req_interfaceBase; // for req
    interfaceBase data_interfaceBase; // for data

    sc_event m_channel_req_event;
    sc_event m_channel_comp_event;

    sc_port_base* m_reader; // used for static design rule checking
    sc_port_base* m_writer; // used for static design rule checking

    // Protocol state:
    // - m_req_pending models HW enable: 1 outstanding request at a time.
    // - m_req_is_write models HW wr_en for the outstanding request.
    // - m_resp_pending models HW read_data valid for read responses.
    //
    // Events are wakeups only; state lives in these flags and must be checked in
    // guarded wait loops to avoid missed notifications.
    bool m_req_pending = false;
    bool m_req_is_write = false;
    bool m_resp_pending = false;
    bool m_value_written = false; // does m_value contain data not this is seperated from the ready/valid for optimization of the task switches
    bool m_multi_writer = false;  //detect multiple writers
    bool m_external_arb = false;
    bool m_hdl_peer = false;
    sc_event* m_external_event_ptr = nullptr;
    std::function<void(bool isWrite)> m_request_observer;
    uint32_t m_prestamped = 0; // relayed requests already observed
    mutable a2c_mt::spinlock m_mt_lock;

private:
    // disabled
    memory_channel( const memory_channel<A, D>& );
    memory_channel& operator = ( const memory_channel<A, D>& );
};

template <class A, class D>
inline void memory_channel<A, D>::register_port( sc_port_base& port_,
                const char* if_typename_ )
{
    std::string nm( if_typename_ );
    if( nm == typeid( memory_in_if<A, D> ).name() )
    {
        // only one reader can be connected
        if( m_reader != 0 ) {
            SC_REPORT_ERROR( SC_ID_MORE_THAN_ONE_FIFO_READER_, 0 );
            // may continue, if suppressed
        }
        m_reader = &port_;
    } else if( nm == typeid( memory_out_if<A, D> ).name() )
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
                         "memory_channel<A, D> port not recognized" );
        // may continue, if suppressed
    }
}

// blocking request
template <class A, class D>
inline void memory_channel<A, D>::reqReceive(bool &isWrite, A &addr, D &data)
{
    bool waited = false;
    {
        a2c_mt::guard lk(m_mt_lock);
        while (!m_req_pending)
        {
            lk.unlock();
            sc_core::wait(m_channel_req_event);
            waited = true;
            lk.relock(m_mt_lock);
        }
        isWrite = m_req_is_write;
        addr = m_addr;
        if (isWrite) {
            data = m_data;
        }
    }
    if (waited && m_hdl_peer) {
        bfmClockPaced::hdlWokeModel();
    }

    if (isWrite)
    {
        // write: capture request payload and generate an ack (hwMemory does not call complete() on writes)
        uint64_t tag = addr.getStructValue();
        if (req_interfaceBase.log_.isMatch(LOG_NORMAL)) {
            req_interfaceBase.interfaceLog(std::string("write " ) + addr.prt(req_interfaceBase.isDebugLog), tag);
        }
        tag = data.getStructValue();
        if (data_interfaceBase.log_.isMatch(LOG_NORMAL)) {
            data_interfaceBase.interfaceLog(std::string("write " ) + data.prt(data_interfaceBase.isDebugLog), tag);
        }
        req_interfaceBase.delay();

        {
            a2c_mt::guard lk(m_mt_lock);
            m_value_written = false;
            m_req_pending = false;
            m_channel_comp_event.notify();
        }
        return;
    }

    // read: capture address; response will arrive later via complete()
    uint64_t tag = addr.getStructValue();
    if (req_interfaceBase.log_.isMatch(LOG_NORMAL)) {
        req_interfaceBase.interfaceLog(std::string("read " ) + addr.prt(req_interfaceBase.isDebugLog), tag);
    }
}


// blocking read completion
template <class A, class D>
inline void memory_channel<A, D>::complete(const D& data )
{
    A addr_copy;
    {
        a2c_mt::guard lk(m_mt_lock);
        Q_ASSERT(m_req_is_write==false && m_req_pending==true, "complete only valid on read");
        addr_copy = m_addr;
    }

    data_interfaceBase.delay();

    uint64_t tag = data.getStructValue();
    if (data_interfaceBase.log_.isMatch(LOG_NORMAL)) {
        std::ostringstream oss;
        oss << "read addr:" << addr_copy.prt(req_interfaceBase.isDebugLog)
            << " data:" << data.prt(data_interfaceBase.isDebugLog);
        data_interfaceBase.interfaceLog(oss.str(), tag);
    }

    {
        a2c_mt::guard lk(m_mt_lock);
        m_data = data;
        m_resp_pending = true;
        m_req_pending = false;
        m_channel_comp_event.notify();
    }
}


// blocking request

template <class A, class D>
inline void memory_channel<A, D>::request(bool isWrite, const A& address, D& data )
{
    Q_ASSERT(m_multi_writer==false, "multiple threads driving interface");
    m_multi_writer = true;
    if (m_prestamped > 0) {
        m_prestamped--;
    } else if (m_request_observer) {
        m_request_observer(isWrite);
    }

    // Single outstanding transaction per channel.
    bool waited = false;
    {
        a2c_mt::guard lk(m_mt_lock);
        if (m_req_pending) {
            Q_ASSERT(m_req_is_write==true, "read in progress!");
            while (m_req_pending) {
                lk.unlock();
                sc_core::wait(m_channel_comp_event);
                waited = true;
                lk.relock(m_mt_lock);
            }
        }
    }

    req_interfaceBase.delay();

    if (isWrite) {
        {
            a2c_mt::guard lk(m_mt_lock);
            m_req_pending = true;
            m_req_is_write = true;
            m_value_written = true;
            m_data = data;
            m_addr = address;
            m_channel_req_event.notify();
            if (m_external_arb) {
                m_external_event_ptr->notify(SC_ZERO_TIME);
            }
        }
        m_multi_writer = false;
        if (waited && m_hdl_peer) {
            bfmClockPaced::hdlWokeModel();
        }
        return;
    }

    // read
    {
        a2c_mt::guard lk(m_mt_lock);
        m_req_pending = true;
        m_req_is_write = false;
        m_resp_pending = false;
        m_addr = address;
        m_channel_req_event.notify();
        if (m_external_arb) {
            m_external_event_ptr->notify(SC_ZERO_TIME);
        }

        while (!m_resp_pending) {
            lk.unlock();
            sc_core::wait(m_channel_comp_event);
            lk.relock(m_mt_lock);
        }

        data = m_data;
        m_resp_pending = false;
    }
    m_multi_writer = false;
    if (m_hdl_peer) {
        bfmClockPaced::hdlWokeModel();
    }
}


template <class A, class D>
inline void memory_channel<A, D>::requestNonBlocking(bool isWrite, const A& address, D& data )
{
    Q_ASSERT(m_multi_writer==false, "multiple threads driving interface");
    m_multi_writer = true;
    if (m_prestamped > 0) {
        m_prestamped--;
    } else if (m_request_observer) {
        m_request_observer(isWrite);
    }

    {
        a2c_mt::guard lk(m_mt_lock);
        if (m_req_pending) {
            Q_ASSERT(m_req_is_write==true, "read in progress!");
            while (m_req_pending)
            {
                lk.unlock();
                sc_core::wait(m_channel_comp_event);
                lk.relock(m_mt_lock);
            }
        }
    }

    req_interfaceBase.delay();

    if (isWrite) {
        a2c_mt::guard lk(m_mt_lock);
        m_req_pending = true;
        m_req_is_write = true;
        m_value_written = true;
        m_data = data;
        m_addr = address;
        m_channel_req_event.notify();
        if (m_external_arb) {
            m_external_event_ptr->notify(SC_ZERO_TIME);
        }
        return;
    }

    // read
    {
        a2c_mt::guard lk(m_mt_lock);
        m_req_pending = true;
        m_req_is_write = false;
        m_resp_pending = false;
        m_addr = address;
        m_channel_req_event.notify();
        if (m_external_arb) {
            m_external_event_ptr->notify(SC_ZERO_TIME);
        }
    }
}


template <class A, class D>
inline void memory_channel<A, D>::waitComplete(D& data )
{
    // Complete the most recently issued non-blocking transaction.
    a2c_mt::guard lk(m_mt_lock);

    if (m_req_is_write) {
        while (m_req_pending) {
            lk.unlock();
            sc_core::wait(m_channel_comp_event);
            lk.relock(m_mt_lock);
        }
        lk.unlock();
        m_multi_writer = false;
        return;
    }

    while (!m_resp_pending) {
        lk.unlock();
        sc_core::wait(m_channel_comp_event);
        lk.relock(m_mt_lock);
    }

    data = m_data;
    lk.unlock();
    // Leave m_resp_pending asserted so a subsequent waitComplete() (used by some adapters)
    // can return immediately without deadlocking.
    m_multi_writer = false;
}



template <class A, class D>
inline void memory_channel<A, D>::status(void)
{
    if (m_req_pending || m_resp_pending) {
        req_interfaceBase.log_.logPrint(
            std::format(
                "{} has data/or no ack received req_pending:{} resp_pending:{} value_written:{} req_is_write:{} ",
                name(),
                (uint16_t)m_req_pending,
                (uint16_t)m_resp_pending,
                (uint16_t)m_value_written,
                (uint16_t)m_req_is_write),
            LOG_IMPORTANT);
        dump();
    }
    req_interfaceBase.teeStatus();
}


template <class A, class D>
inline void memory_channel<A, D>::trace( sc_trace_file* tf ) const
{
    (void) tf; /* ignore potentially unused parameter */
}


template <class A, class D>
inline void memory_channel<A, D>::print( ::std::ostream& os ) const
{
    os << m_addr.prt(req_interfaceBase.isDebugLog) << '\n';
}

template <class A, class D>
inline void memory_channel<A, D>::dump( ::std::ostream& os ) const
{
    if (m_value_written)
    {
        os << m_addr.prt(req_interfaceBase.isDebugLog) << '\n';
    } else {
        os << "no value" << '\n';
    }
}

template <class A, class D>
inline ::std::ostream& operator << ( ::std::ostream& os, const memory_channel<A, D>& a )
{
    a.print( os );
    return os;
}


template <class A, class D>
using memory_out = sc_port<memory_out_if<A, D> >;
template <class A, class D>
using memory_in = sc_port<memory_in_if<A, D> >;

#endif // MEMORY_CHANNEL_H
