// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#ifndef RDY_VLD_CHANNEL_H
#define RDY_VLD_CHANNEL_H

#include "sysc/communication/sc_communication_ids.h"
#include "sysc/communication/sc_prim_channel.h"
#include "sysc/kernel/sc_dynamic_processes.h"
#include "sysc/kernel/sc_event.h"
#include "sysc/kernel/sc_simcontext.h"
#include "sysc/tracing/sc_trace.h"
#include <typeinfo>
#include <iostream>
#include "portBase.h"
#include "interfaceBase.h"
#include "multiCycleBase.h"
#include "pingPongBuffer.h"
#include "synchLock.h"
#include "bfmContractCheck.h"
#include <format>


// write( T )
//          ----T---> read( &T )

template <class T>
class rdy_vld_in_if
: virtual public sc_interface, virtual public portBase
{
public:

    // blocking read
    virtual void read( T& ) = 0;
    virtual T read() = 0;
    virtual void readClocked( T& ) = 0;  // for multi cycle channels, gets one burst
    // Blocks until a beat is offered and copies it without taking it. A later
    // read() or readClocked() takes it. A model calls this to look at a request
    // before it accepts it.
    virtual void peek( T& ) = 0;
    virtual uint8_t * getReadPtr(void) = 0;
    // The size in bytes of the burst read() last returned (fixed_size and
    // api_list_size).
    virtual uint32_t getReadBufferSize(void) = 0;
    virtual int getReadCycle(void) = 0;
    virtual bool get_rdy() const = 0;
    virtual void push_context(uint32_t) = 0;
    virtual uint32_t get_context(void) = 0;
    virtual uint32_t get_max_size(void) = 0;
    virtual void setTimedDelayPtr(std::shared_ptr<timedDelayBase> pTimedDelay) = 0;
    virtual bool isActive() = 0;
    virtual bool isNotActive() = 0;
    virtual void setExternalEvent( sc_event *event ) = 0;

protected:
    // constructor
    rdy_vld_in_if()
        {}

private:
    // disabled
    rdy_vld_in_if( const rdy_vld_in_if<T>& );
    rdy_vld_in_if<T>& operator = ( const rdy_vld_in_if<T>& );
};


template <class T>
class rdy_vld_out_if
: virtual public sc_interface, virtual public portBase
{
public:
    // blocking write
    virtual void write( const T& ) = 0;
    virtual void write( const T&, int buffer_size ) = 0;
    virtual void writeClocked( const T& ) = 0;
    virtual int getWriteCycle(void) = 0;
    virtual std::shared_ptr<trackerBase> getTracker(void) = 0;
    virtual uint8_t * getWritePtr(void) = 0;
    virtual bool get_rdy() const = 0;
    // Notified as each read() sets ready, so a BFM can raise rdy in that
    // timestep. Under setDelayBeforeReady() that is after the read's timed
    // delay.
    virtual const sc_event& readEnteredEvent() const = 0;
    // A BFM shows a beat the RTL holds. isActive() becomes true, but read()
    // returns only on the write() that follows.
    virtual void offer( const T& ) = 0;
    // A BFM takes back an offered beat the RTL dropped, as at reset.
    virtual void withdraw( void ) = 0;
    virtual void setTimedDelayPtr(std::shared_ptr<timedDelayBase> pTimedDelay) = 0;

protected:
    // constructor
    rdy_vld_out_if()
        {}

private:
    // disabled
    rdy_vld_out_if( const rdy_vld_out_if<T>& );
    rdy_vld_out_if<T>& operator = ( const rdy_vld_out_if<T>& );
};

template <class T>
class rdy_vld_channel
: public rdy_vld_in_if<T>,
  public rdy_vld_out_if<T>,
  public sc_prim_channel,
  public interfaceBase
{
public:
    // constructor const char * module, std::string block
    explicit rdy_vld_channel( const char* name_, std::string block_, channelBackpressure backpressure_, INTERFACE_AUTO_MODE autoMode=INTERFACE_AUTO_OFF)
      : sc_prim_channel( name_ ),
        interfaceBase(name_, block_, autoMode, backpressure_ == BACKPRESSURE_NONE ? TIMED_DELAY_NO_BACKPRESSURE : TIMED_DELAY_APPLIES),
        m_channel_sync_event( (std::string(name_) + "m_channel_sync_event").c_str() ),
        m_reader(nullptr),
        m_writer(nullptr),
        m_burst_size(sizeof(T)),
        m_pingpong_size(0)
        {
            setTracker(T::getValueType());
            logging::GetInstance().registerInterfaceStatus(std::string(name_), [this](void){ status();});
        }

    explicit rdy_vld_channel( const char* name_, std::string block_, channelBackpressure backpressure_, std::string multiCycleType_, int pingpong_size_, std::string trackerName_, INTERFACE_AUTO_MODE autoMode=INTERFACE_AUTO_OFF)
      : sc_prim_channel( name_ ),
        interfaceBase(name_, block_, autoMode, backpressure_ == BACKPRESSURE_NONE ? TIMED_DELAY_NO_BACKPRESSURE : TIMED_DELAY_APPLIES),
        m_channel_sync_event( (std::string(name_) + "m_channel_sync_event").c_str() ),
        m_reader(nullptr),
        m_writer(nullptr),
        m_burst_size(sizeof(T)),
        m_pingpong_size(pingpong_size_),
        // A header_tracker interface with no trackerType keeps its bursts in
        // the tracker its beat structure's tracker field names.
        m_multicycle(multiCycleFactory::createMultiCycle(std::string(name_), multiCycleType_, sizeof(T), pingpong_size_,
                                                         multiCycleType_ == "header_tracker" && trackerName_.empty()
                                                             ? std::string(T::getValueType()) : trackerName_))
        {
            std::string trackerString(T::getValueType());
            if (trackerString == "") {
                trackerString = trackerName_;
            }
            setTracker(trackerString.c_str());
            logging::GetInstance().registerInterfaceStatus(std::string(name_), [this](void){ status();});
            if (multiCycleType_ == "api_list_tracker" ) {
                m_get_struct_value = false; // we are using a tracker but the value comes from api/list
            }
            if (multiCycleType_ == "api_list_tracker" || multiCycleType_ == "api_list_size" ) {
                m_tee_handle_context = true;
            }
            if (multiCycleType_ == "fixed_size" || multiCycleType_ == "api_list_size" ) {
                // ping pong cases
                m_tee_handle_copy = true;
            }
        }

    // destructor
    virtual ~rdy_vld_channel() { }

    // interface methods
    virtual void register_port( sc_port_base&, const char* ) override;

    // blocking read
    virtual void read( T& ) override;
    virtual T read() override;
    virtual void readClocked( T& ) override;
    virtual int getReadCycle(void) override
    {
        if (m_multicycle == nullptr) {
            return 0;
        }
        return m_multicycle->getReadCycle();
    }
    virtual uint8_t * getReadPtr( void ) override;
    virtual uint32_t getReadBufferSize(void) override
    {
        Q_ASSERT(m_multicycle != nullptr, "getReadBufferSize requires a burst buffer");
        Q_ASSERT(tracker_==nullptr, "getReadBufferSize not supported with tracker");
        return m_multicycle->getReadBufferSize(0);
    }
    virtual void push_context(uint32_t size) override
    {
        Q_ASSERT(m_multicycle != nullptr, "push_context requires a burst buffer");
        m_multicycle->push_context(size);
    }
    virtual uint32_t get_context(void) override
    {
        if (m_tee_handle_context) {
            return m_read_context;
        } else {
            Q_ASSERT(false, "get_context not supported");
            return (uint32_t)-1;
        }
    }
    virtual uint32_t get_max_size(void) override
    {
        return (uint32_t)m_pingpong_size;
    }

    // blocking write
    virtual void write( const T& ) override;
    void writeCore( const T& );
    virtual void write( const T&, int buffer_size ) override;
    virtual void writeClocked( const T& ) override;
    virtual int getWriteCycle(void) override
    {
        if (m_multicycle == nullptr) {
            return 0;
        }
        return m_multicycle->getWriteCycle();
    }
    virtual uint8_t * getWritePtr(void) override;

    virtual void peek( T& ) override;
    virtual bool get_rdy() const override
    { a2c_mt::guard lk(m_mt_lock); return m_ready || directThisDelta(); }
    virtual const sc_event& readEnteredEvent() const override { a2c_mt::guard lk(m_mt_lock); m_bfm_watched = true; return m_read_entered_event; }
    // Notified one delta after a transfer lowers get_rdy(), its only fall,
    // once a BFM has asked for it here: the BFM takes the event before it
    // arms its wait, so a channel nobody watches skips the notify.
    const sc_event& readyFellEvent() const { a2c_mt::guard lk(m_mt_lock); m_ready_fell_watched = true; m_bfm_watched = true; return m_ready_fell_event; }
    void setBfmWatched() const { a2c_mt::guard lk(m_mt_lock); m_bfm_watched = true; }
    virtual void offer( const T& ) override;
    virtual void withdraw( void ) override;

    virtual bool isActive() override { a2c_mt::guard lk(m_mt_lock); return m_valid || directThisDelta(); }
    virtual bool isNotActive() override { return !isActive(); }
    // The value a writer offers and no reader has taken yet. Its write still
    // blocks, so a BFM can show the value on the HDL pins and take it with
    // read() on the edge the HDL transfers it. A multicycle channel carries
    // bursts, not single values, so it has none to offer.
    bool offered( T& val_ ) const
    {
        Q_ASSERT(m_multicycle == nullptr, "offered() is for single-value channels, not bursts");
        a2c_mt::guard lk(m_mt_lock);
        m_bfm_watched = true;
        if (m_valid) {
            val_ = m_value;
        }
        return m_valid;
    }
    bool isMultiCycle() const { return m_multicycle != nullptr; }
    // A src BFM writes only a beat the RTL hands over at a handshake, so the
    // timed delay runs in read(), before ready rises, where the RTL sees it as
    // ready held low, and write() takes no delay. Set at elaboration.
    void setDelayBeforeReady() { m_delay_before_ready = true; }
    // A write that completes in the timestep where its own timed delay ended
    // can bring the writer back in a clock edge's first deltas, as a wait on
    // the clock would. The clock-paced check does not count the writer's
    // next calls there, unless an edge came after the write returned. Called
    // as each write returns, on the fast path too.
    void noteDelayedWriteReturn() {
        if (m_value_delayed && sc_time_stamp() == m_value_delay_end) {
            bfmClockPaced::delayedWriteReturned();
        }
    }
    // When the reader last called read() and the writer last called write(),
    // as time, kernel delta count and calling process, so a BFM can tell how
    // a model came back to its port. Each is stamped before its timed delay.
    const sc_time &readEnteredTime() const { return m_read_entered_time; }
    sc_dt::uint64 readEnteredDelta() const { return m_read_entered_delta; }
    const sc_object *readEnteredProcess() const { return m_read_entered_process; }
    const sc_time &writeEnteredTime() const { return m_write_entered_time; }
    sc_dt::uint64 writeEnteredDelta() const { return m_write_entered_delta; }
    const sc_object *writeEnteredProcess() const { return m_write_entered_process; }
    virtual void setExternalEvent( sc_event *event ) override
    {
        m_external_event_ptr = event;
        m_external_arb = true;
    }

    // other methods
    operator T ()
    { return read(); }

    rdy_vld_channel<T>& operator = ( const T& a )
        { write( a ); return *this; }

    // compatability with sc_fifo
    int num_available(void) { return (int)isActive(); }

    void trace( sc_trace_file* tf ) const override;

    virtual void print( ::std::ostream& = ::std::cout ) const override;
    virtual void dump( ::std::ostream& = ::std::cout ) const override;
    virtual void status(void);

    virtual const char* kind() const override
        { return "rdy_vld_channel"; }

    // portBase overrides
    void setMultiDriver(std::string name_, std::function<std::string(const uint64_t &value)> prt = nullptr) override
    {
        Q_ASSERT(false, std::format("multiple drivers on {} rdyVld interface is invalid", name_));
    }
    std::shared_ptr<trackerBase> getTracker(void) override { return (tracker_);}
    virtual void setTeeBusy(bool busy) override { teeBusy_ = busy; }
    virtual void setTandem(void) override { interfaceBase::setTandem(); }
    virtual void setLogging(verbosity_e verbosity) override { interfaceBase::setLogging(verbosity); }
    virtual void setTimed(int nsec, timedDelayMode mode) override { interfaceBase::setTimed(nsec, mode); }
    virtual sc_prim_channel* getChannel(void) override { return this; }
    virtual void setCycleTransaction(portType type_) override
    {
        // A late call fails the run and leaves the buffer as it is.
        if (!cycleTransactionDeclOpen()) {
            Q_ASSERT(false, cycleTransactionLateMsg(type_));
            return;
        }
        cycleTransactionCount++;
        if (cycleTransactionCount > 1) {
            m_multicycle = nullptr;
            tracker_ = nullptr;
        }
    }
    virtual void setTimedDelayPtr(std::shared_ptr<timedDelayBase> pTimedDelay) override { interfaceBase::setTimedDelayPtr(pTimedDelay); }
    virtual void setLogQueue(std::shared_ptr<stringPingPong> logQueue) override { interfaceBase::setLogQueue(logQueue); }

protected:
    T    m_value;           // the data
    T    m_transferred;     // the beat update() moved to the reader
    T    m_read_value;      // post transaction read value during clocking
    T    m_write_value;     // pre transaction write value during clocking

    sc_event m_channel_sync_event;
    sc_event m_read_entered_event;
    sc_event m_ready_fell_event;
    mutable bool m_ready_fell_watched = false;
    mutable bool m_bfm_watched = false;
    bool m_peek_watched = false;

    sc_port_base* m_reader; // used for static design rule checking
    sc_port_base* m_writer; // used for static design rule checking
    bool m_ready = false;   // can we write the value
    bool m_valid = false;   // can we read the value
    // The delta whose evaluation a direct rendezvous moved a beat in. The
    // full path clears ready and valid in update(), after that evaluation, so
    // until then the channel still shows both high and the beat to peek().
    sc_dt::uint64 m_direct_delta = ~sc_dt::uint64(0);
    uint64_t m_transfer_seq = 0;
    bool directThisDelta() const { return m_direct_delta == sc_delta_count(); }
    bool useFast1T() const noexcept {
        return a2c_mt::fast_1t_enabled() && !m_bfm_watched && !m_peek_watched && !m_delay_before_ready && bfmClocks::all().empty();
    }
    sc_event m_valid_event; // m_valid rose, for peek()
    bool m_value_written = false; // does m_value contain data not this is seperated from the ready/valid for optimization of the task switches
    bool m_offered = false; // m_value is a beat the RTL holds, and no write() has sent it yet
    bool m_wait_event = false;
    bool m_multi_writer = false;
    bool m_get_struct_value = true;
    bool m_tee_handle_context = false;
    bool m_tee_handle_copy = false;
    bool m_writer_waiting = false;
    bool m_external_arb = false;
    bool m_delay_before_ready = false;
    sc_event* m_external_event_ptr = nullptr;
    int64_t m_write_context = -1;
    int64_t m_read_context = -1;
    sc_time m_read_entered_time;
    sc_dt::uint64 m_read_entered_delta = 0;
    const sc_object *m_read_entered_process = nullptr;
    sc_time m_write_entered_time;
    sc_dt::uint64 m_write_entered_delta = 0;
    const sc_object *m_write_entered_process = nullptr;
    // Whether the last write's timed delay took time, and when it ended; and
    // whether the beat update() moved to the reader ended such a delay in the
    // timestep of the move.
    bool m_value_delayed = false;
    sc_time m_value_delay_end;
    bool m_transferred_on_delay_end = false;
    const int m_burst_size;
    const int m_pingpong_size;
    int cycleTransactionCount = 0;
    std::unique_ptr<multiCycleBase> m_multicycle;
    mutable a2c_mt::spinlock m_mt_lock;

    // Primary channel override base class implementation
    void update() override {
        a2c_mt::guard lk(m_mt_lock);
        if (m_ready && m_valid && !m_offered) {
            // The writer and the reader wake on the same event, in either
            // order. A BFM writer may offer its next beat before the reader
            // runs, so read() returns this copy, not m_value.
            m_transferred = m_value;
            m_transferred_on_delay_end = m_value_delayed && m_value_delay_end == sc_time_stamp();
            m_valid = false;
            m_ready = false;
            m_transfer_seq++;
            m_channel_sync_event.notify(SC_ZERO_TIME);
            if (m_ready_fell_watched) m_ready_fell_event.notify(SC_ZERO_TIME);
            if (m_multicycle != nullptr) {
                m_multicycle->update(); // perform implimentation specific actions eg flip the pingpong buffer
                m_read_context = m_write_context;
                m_write_context = -1;
            }
        }
    }

private:
    // disabled
    rdy_vld_channel( const rdy_vld_channel<T>& );
    rdy_vld_channel& operator = ( const rdy_vld_channel<T>& );
};

template <class T>
inline void rdy_vld_channel<T>::register_port( sc_port_base& port_,
                const char* if_typename_ )
{
    std::string nm( if_typename_ );
    if( nm == typeid( rdy_vld_in_if<T> ).name() ) {
        // only one reader can be connected
        if( m_reader != 0 ) {
            SC_REPORT_ERROR( SC_ID_MORE_THAN_ONE_FIFO_READER_, 0 );
            // may continue, if suppressed
        }
        m_reader = &port_;
    } else if( nm == typeid( rdy_vld_out_if<T> ).name() ) {
        // only one writer can be connected
        if( m_writer != 0 ) {
            SC_REPORT_ERROR( SC_ID_MORE_THAN_ONE_FIFO_WRITER_, 0 );
            // may continue, if suppressed
        }
        m_writer = &port_;
    } else {
        SC_REPORT_ERROR( SC_ID_BIND_IF_TO_PORT_,
                         "rdy_vld_channel<T> port not recognized" );
        // may continue, if suppressed
    }
}

// blocking read
template <class T>
inline void rdy_vld_channel<T>::read( T& val_ )
{
    // The direct rendezvous runs on any channel with no BFM, external arbiter
    // or peek observer. It keeps the delta +1 rendezvous and assigns val_
    // after the sync, as the full path does, without sc_prim_channel::update().
    {
        a2c_mt::guard lk(m_mt_lock);
        const bool fast1t = useFast1T();
        if (!m_bfm_watched && !m_peek_watched && (!m_external_arb || fast1t)) {
            const bool is_mc = (m_multicycle != nullptr);
            if (m_valid && !m_offered) {
                if (fast1t && !m_value_delayed) {
                    val_ = m_value;
                    m_transferred = val_;
                    if (!m_external_arb) {
                        m_direct_delta = sc_delta_count();
                    }
                    m_valid = false;
                    m_transfer_seq++;
                    if (!is_mc) {
                        m_value_written = false;
                        m_channel_sync_event.notify();
                        lk.unlock();
                        if (log_.isMatch(LOG_NORMAL)) {
                            int64_t tag = m_get_struct_value ? val_.getStructValue() : m_read_context;
                            interfaceLog(val_.prt(isDebugLog), tag);
                        }
                        return;
                    }
                    m_multicycle->update();
                    m_read_context = m_write_context;
                    m_write_context = -1;
                    int64_t read_ctx = m_read_context;
                    lk.unlock();
                    int64_t tag = m_get_struct_value ? val_.getStructValue() : read_ctx;
                    m_multicycle->copyReadData(tag, (uint8_t *)&val_);
                    if (log_.isMatch(LOG_NORMAL)) {
                        int buffer_size = m_multicycle->getReadBufferSize(tag);
                        interfaceLog(std::format("{} transferSize:0x{:0x}", val_.prt(isDebugLog), buffer_size), tag);
                    }
                    m_value_written = false;
                    m_channel_sync_event.notify();
                    return;
                }
                T local_val = m_value;
                m_transferred = local_val;
                const bool on_delay_end = m_value_delayed && !bfmClocks::all().empty() && m_value_delay_end == sc_time_stamp();
                m_transferred_on_delay_end = on_delay_end;
                m_direct_delta = sc_delta_count();
                m_valid = false;
                m_transfer_seq++;
                if (is_mc) {
                    m_multicycle->update();
                    m_read_context = m_write_context;
                    m_write_context = -1;
                } else {
                    m_value_written = false;
                }
                m_channel_sync_event.notify(SC_ZERO_TIME);
                lk.unlock();
                if (a2c_mt::enabled()) {
                    sc_core::wait(SC_ZERO_TIME);
                } else {
                    sc_core::wait(m_channel_sync_event);
                }
                val_ = local_val;
                if (on_delay_end) {
                    bfmClockPaced::hdlWokeModel();
                }
            } else {
                const uint64_t target_seq = m_transfer_seq + 1;
                m_ready = true;
                while (m_transfer_seq < target_seq) {
                    lk.unlock();
                    sc_core::wait(m_channel_sync_event);
                    lk.relock(m_mt_lock);
                }
                val_ = m_transferred;
                const bool on_delay_end = m_transferred_on_delay_end;
                lk.unlock();
                if (on_delay_end && !bfmClocks::all().empty()) {
                    bfmClockPaced::hdlWokeModel();
                }
            }
            if (!is_mc) {
                if (log_.isMatch(LOG_NORMAL)) {
                    int64_t tag = m_get_struct_value ? val_.getStructValue() : m_read_context;
                    interfaceLog(val_.prt(isDebugLog), tag);
                }
                return;
            }
            int64_t read_ctx;
            {
                a2c_mt::guard lk2(m_mt_lock);
                read_ctx = m_read_context;
            }
            int64_t tag = m_get_struct_value ? val_.getStructValue() : read_ctx;
            m_multicycle->copyReadData(tag, (uint8_t *)&val_);
            if (log_.isMatch(LOG_NORMAL)) {
                int buffer_size = m_multicycle->getReadBufferSize(tag);
                interfaceLog(std::format("{} transferSize:0x{:0x}", val_.prt(isDebugLog), buffer_size), tag);
            }
            bool wake_writer = false;
            {
                a2c_mt::guard lk2(m_mt_lock);
                if (!m_valid) {
                    m_value_written = false;
                }
                if (m_writer_waiting) {
                    if (fast1t) {
                        m_channel_sync_event.notify();
                    } else {
                        m_channel_sync_event.notify(SC_ZERO_TIME);
                        wake_writer = true;
                    }
                }
            }
            if (wake_writer) {
                wait(SC_ZERO_TIME);
            }
            return;
        }
        if (m_bfm_watched) {
            m_read_entered_time = sc_time_stamp();
            m_read_entered_delta = sc_delta_count();
            m_read_entered_process = sc_get_current_process_handle().get_process_object();
        }
    }
    if (m_delay_before_ready) {
        interfaceBase::delay();
    }
    bool transferred_on_delay_end;
    int64_t read_ctx;
    {
        a2c_mt::guard lk(m_mt_lock);
        const uint64_t target_seq = m_transfer_seq + 1;
        m_ready = true;
        if (m_bfm_watched) {
            m_read_entered_event.notify();
        }
        {
            a2c_mt::guard ulk(a2c_mt::update_registry_lock());
            sc_prim_channel::request_update();
        }
        while (m_transfer_seq < target_seq) {
            lk.unlock();
            sc_core::wait(m_channel_sync_event);
            lk.relock(m_mt_lock);
        }
        transferred_on_delay_end = m_transferred_on_delay_end;
        val_ = m_transferred;
        read_ctx = m_read_context;
    }
    // A writer's timed delay that ended on a clock edge brings the reader
    // back in that edge's first deltas, as a wait on the clock would. The
    // clock-paced check does not count the reader's next calls there.
    if (transferred_on_delay_end && !bfmClocks::all().empty()) {
        bfmClockPaced::hdlWokeModel();
    }
    int64_t tag;
    if (m_get_struct_value) {
        tag = val_.getStructValue();
    } else {
        tag = read_ctx;
    }
    if (m_multicycle == nullptr) {
        if (log_.isMatch(LOG_NORMAL)) {
            interfaceLog(val_.prt(isDebugLog), tag);
        }
    } else {
        // just get the first cycle to output to the log
        m_multicycle->copyReadData(tag, (uint8_t *)&val_);
        int buffer_size = m_multicycle->getReadBufferSize(tag);
        if (log_.isMatch(LOG_NORMAL)) {
            interfaceLog( std::format("{} transferSize:0x{:0x}", val_.prt(isDebugLog), buffer_size) , tag);
        }
    }
    bool wake_writer = false;
    {
        a2c_mt::guard lk(m_mt_lock);
        if (!m_valid) {
            m_value_written = false;
        }
        if (m_writer_waiting) {
            // the next write is already waiting so we need to notify it
            m_channel_sync_event.notify(SC_ZERO_TIME);
            wake_writer = true;
        }
    }
    if (wake_writer) {
        wait(SC_ZERO_TIME);
    }
}

template <class T>
inline T rdy_vld_channel<T>::read()
{
    T tmp;
    read( tmp );
    return tmp;
}

// blocking write

template <class T>
inline void rdy_vld_channel<T>::write( const T& val_ )
{
    // if we are reentering the write before the reader has had time to read the previous entry we need to block on the read event
    if (isLocking()) { synchLock_->lock(val_.getStructValue()); }
    Q_ASSERT(m_multi_writer==false, "multiple threads driving interface, did you set multiwrite?");
    writeCore(val_);
    if (isLocking()) { synchLock_->unlock(); }
}

template <class T>
inline void rdy_vld_channel<T>::writeCore( const T& val_ )
{
    // The direct rendezvous runs on a single-beat channel with no BFM,
    // external arbiter or peek observer. A write checks again after its timed
    // delay, so an observer that subscribed during the delay gets the full
    // update() path.
    bool try_direct;
    {
        a2c_mt::guard lk(m_mt_lock);
        try_direct = (!m_bfm_watched && !m_peek_watched && (!m_external_arb || useFast1T()));
    }
    if (try_direct) {
        m_multi_writer = true;
        bool value_delayed = false;
        sc_time value_delay_end;
        if (hasActiveDelay()) {
            const sc_time enterTime = sc_time_stamp();
            bool vw;
            {
                a2c_mt::guard lk(m_mt_lock);
                vw = m_value_written;
            }
            interfaceBase::delay(vw == true);
            value_delay_end = sc_time_stamp();
            value_delayed = value_delay_end > enterTime;
        }
        {
            a2c_mt::guard lk(m_mt_lock);
            m_value_delayed = value_delayed;
            if (value_delayed) {
                m_value_delay_end = value_delay_end;
            }
            const bool fast1t = useFast1T();
            if (!m_bfm_watched && !m_peek_watched && (!m_external_arb || fast1t)) {
                if (m_ready) {
                    if (fast1t && !m_value_delayed) {
                        m_transferred = val_;
                        m_transferred_on_delay_end = false;
                        if (!m_external_arb) {
                            m_direct_delta = sc_delta_count();
                        }
                        m_ready = false;
                        m_transfer_seq++;
                        if (m_multicycle != nullptr) {
                            m_value_written = true;
                            m_multicycle->update();
                            m_read_context = m_write_context;
                            m_write_context = -1;
                        } else {
                            m_value_written = false;
                        }
                        m_channel_sync_event.notify();
                        lk.unlock();
                        m_multi_writer = false;
                        return;
                    }
                    m_transferred = val_;
                    m_transferred_on_delay_end = m_value_delayed && m_value_delay_end == sc_time_stamp();
                    m_direct_delta = sc_delta_count();
                    m_ready = false;
                    m_transfer_seq++;
                    if (m_multicycle != nullptr) {
                        m_value_written = true;
                        m_multicycle->update();
                        m_read_context = m_write_context;
                        m_write_context = -1;
                    } else {
                        m_value_written = false;
                    }
                    m_channel_sync_event.notify(SC_ZERO_TIME);
                    lk.unlock();
                    if (a2c_mt::enabled()) {
                        sc_core::wait(SC_ZERO_TIME);
                    } else {
                        sc_core::wait(m_channel_sync_event);
                    }
                    m_multi_writer = false;
                    noteDelayedWriteReturn();
                    return;
                }
                const uint64_t target_seq = m_transfer_seq + 1;
                m_value_written = true;
                m_value = val_;
                m_valid = true;
                m_offered = false;
                if (m_external_arb) {
                    m_external_event_ptr->notify();
                }
                while (m_transfer_seq < target_seq) {
                    lk.unlock();
                    sc_core::wait(m_channel_sync_event);
                    lk.relock(m_mt_lock);
                }
                lk.unlock();
                m_multi_writer = false;
                noteDelayedWriteReturn();
                return;
            }
            // Observer appeared during delay(): complete via update() path.
            const uint64_t target_seq = m_transfer_seq + 1;
            m_value_written = true;
            m_value = val_;
            m_valid = true;
            m_offered = false;
            if (m_peek_watched) {
                m_valid_event.notify();
            }
            if (m_external_arb) {
                m_external_event_ptr->notify(SC_ZERO_TIME);
            }
            {
                a2c_mt::guard ulk(a2c_mt::update_registry_lock());
                sc_prim_channel::request_update();
            }
            while (m_transfer_seq < target_seq) {
                lk.unlock();
                sc_core::wait(m_channel_sync_event);
                lk.relock(m_mt_lock);
            }
        }
        m_multi_writer = false;
        noteDelayedWriteReturn();
        return;
    }

     // if we are reentering the write before the reader has had time to read the previous entry we need to block on the read event
    bool vw;
    {
        a2c_mt::guard lk(m_mt_lock);
        if (m_bfm_watched) {
            m_write_entered_time = sc_time_stamp();
            m_write_entered_delta = sc_delta_count();
            m_write_entered_process = sc_get_current_process_handle().get_process_object();
        }
        vw = m_value_written;
    }
    m_multi_writer = true;
    // Under setDelayBeforeReady() the delay ran in read(), before ready rose.
    const bool writeDelay = !m_delay_before_ready && hasActiveDelay();
    const sc_time preDelayTime = writeDelay ? sc_time_stamp() : SC_ZERO_TIME;
    if (!m_delay_before_ready) {
        interfaceBase::delay(vw == true);
    } else if (vw) {
        wait(SC_ZERO_TIME);
    }
    sc_time delay_end;
    bool delayed = false;
    if (writeDelay) {
        delay_end = sc_time_stamp();
        delayed = delay_end > preDelayTime;
    }
    {
        a2c_mt::guard lk(m_mt_lock);
        m_value_delayed = delayed;
        if (delayed) {
            m_value_delay_end = delay_end;
        }
        m_value_written = true;
        m_value = val_;
        m_valid = true;
        m_offered = false;
        if (m_peek_watched) {
            m_valid_event.notify();
        }
        // for external arb case, the reader is scanning isActive() rather than
        // waiting on m_channel_sync_event, so it must be notified separately
        if (m_external_arb) {
            m_external_event_ptr->notify(SC_ZERO_TIME);
        }
        const uint64_t target_seq = m_transfer_seq + 1;
        {
            a2c_mt::guard ulk(a2c_mt::update_registry_lock());
            sc_prim_channel::request_update();
        }
        while (m_transfer_seq < target_seq) {
            lk.unlock();
            sc_core::wait(m_channel_sync_event);
            lk.relock(m_mt_lock);
        }
    }
    m_multi_writer = false;
    noteDelayedWriteReturn();
}

// blocking write with buffer size. This function should be used only for pingpong buffer case with variable size
//  Transactional
template <class T>
inline void rdy_vld_channel<T>::write( const T& val_ , int context)
{
    if (isLocking()) { synchLock_->lock(val_.getStructValue()); }
    Q_ASSERT(m_multi_writer==false, "multiple threads driving interface, did you set multiwrite?");
    m_multicycle->setSourceTransactional();   // TODO A2C-154
    {
        a2c_mt::guard lk(m_mt_lock);
        while ( m_value_written == true) {
            m_writer_waiting = true;
            lk.unlock();
            sc_core::wait(m_channel_sync_event);
            lk.relock(m_mt_lock);
            m_writer_waiting = false;
        }
    }
    m_multicycle->set_write_context(context); // note we have to delay calling this api until after m_value_written is cleared
                                              // context could be tag or length depending on use case
    m_write_context = context; // save the context from the write so that read can use
    writeCore(val_); // go ahead and handle the rest of the write
    if (isLocking()) { synchLock_->unlock(); }
}

// return getReadPtr based on current read buffer index
template <class T>
inline uint8_t * rdy_vld_channel<T>::getReadPtr()
{
    Q_ASSERT(tracker_==nullptr, "getReadPtr not supported with tracker");
    Q_ASSERT(m_multicycle != nullptr, "getReadPtr requires a burst buffer");
    return m_multicycle->getReadPtr(0);
}

// return getWritePtr based on current write buffer index
template <class T>
inline uint8_t * rdy_vld_channel<T>::getWritePtr()
{
    Q_ASSERT(tracker_==nullptr, "getWritePtr not supported with tracker");
    Q_ASSERT(m_multicycle != nullptr, "getWritePtr requires a burst buffer");
    return m_multicycle->getWritePtr(0);
}

// non-transactional write
// note usage of clocked vs transactional interface shall not be mixed
template <class T>
void rdy_vld_channel<T>::writeClocked( const T& val_ )
{
    // if this is not a multicycle interface then just write the value
    if (m_multicycle == nullptr) {
        write(val_);
        return;
    }
    uint32_t tag = val_.getStructValue();
    // detect if we need to perform a transaction
    if (m_multicycle->isNewWriteTransaction()) {
        m_multicycle->initWrite(tag); // initialise the multicycle write
        tag = m_multicycle->get_write_context(); // get the context as it might be coming from list etc
        m_write_context = tag; // save the context from the write so that read can use
        m_write_value = val_; // preserve the header for duration of the transaction
    }
    wait(SC_ZERO_TIME); // ensure one read burst per 'clock' - maybe modify later to set time outside..
    m_multicycle->copyWriteData(tag, (uint8_t *)&val_); // copy the data

    // move to next cycle. Returns true if its on a transaction boarder
    if (m_multicycle->nextWriteCycle()) {
        write(m_write_value); // perform the transaction
    }
}
// note usage of clocked vs transactional interface shall not be mixed
template <class T>
void rdy_vld_channel<T>::readClocked( T& val_)
{
    // if this is not a multicycle interface then just write the value
    if (m_multicycle == nullptr) {
        return read(val_);
    }

    int64_t tag;
    // detect if we need to perform a transaction
    if (m_multicycle->isNewReadTransaction()) {
        read(m_read_value); // perform transaction
        {
            a2c_mt::guard lk(m_mt_lock);
            m_value_written = true; //override the transactional read setting of value being valid to ensure writer waits
        }
        if (m_get_struct_value) {
            tag = m_read_value.getStructValue();
        } else {
            tag = m_read_context;
        }
        m_multicycle->initRead(tag); // initialise the multicycle read
    } else {
        if (m_get_struct_value) {
            tag = m_read_value.getStructValue();
        } else {
            tag = m_read_context;
        }
    }
    wait(SC_ZERO_TIME); // ensure one read burst per 'clock' - maybe modify later to set time outside..
    val_ = m_read_value; // ensure header always correct
    m_multicycle->copyReadData(tag, (uint8_t *)&val_);
    // move to next cycle. Returns true if its a new burst
    if (m_multicycle->nextReadCycle()) {
        // new burst
        bool wake_writer = false;
        {
            a2c_mt::guard lk(m_mt_lock);
            m_value_written = false; // ensure the write can now continue to next transaction
            if (m_writer_waiting) {
                m_channel_sync_event.notify(SC_ZERO_TIME); // notify the write that the read is complete
                wake_writer = true;
            }
        }
        if (wake_writer) {
            wait(SC_ZERO_TIME);
        }
    }
}

// A burst beat after the first is already in the read buffer, so it returns
// at once. Otherwise peek waits for a writer or a BFM's offer. The first beat
// of a written burst comes from the writer's buffer. A src BFM offers a
// burst's first beat as the RTL holds it, before it writes any beat, so the
// writer's buffer is not set up yet and the offered value is that beat.
template <class T>
void rdy_vld_channel<T>::peek( T& val_ )
{
    a2c_mt::guard lk(m_mt_lock);
    m_peek_watched = true;
    if (m_multicycle == nullptr) {
        while (!m_valid && !directThisDelta()) {
            lk.unlock();
            sc_core::wait(m_valid_event);
            lk.relock(m_mt_lock);
        }
        val_ = m_valid ? m_value : m_transferred;
        return;
    }
    if (!m_multicycle->isNewReadTransaction()) {
        val_ = m_read_value;
        m_multicycle->copyReadData(m_get_struct_value ? m_read_value.getStructValue() : m_read_context, (uint8_t *)&val_);
        return;
    }
    while (!m_valid) {
        lk.unlock();
        sc_core::wait(m_valid_event);
        lk.relock(m_mt_lock);
    }
    val_ = m_value;
    if (m_offered) {
        return;
    }
    int64_t tag = m_get_struct_value ? m_value.getStructValue() : m_write_context;
    memcpy((uint8_t *)&val_, m_multicycle->getWritePtr(tag), sizeof(T));
}

template <class T>
void rdy_vld_channel<T>::offer( const T& val_ )
{
    a2c_mt::guard lk(m_mt_lock);
    m_bfm_watched = true;
    m_value = val_;
    m_valid = true;
    m_offered = true;
    if (m_peek_watched) {
        m_valid_event.notify();
    }
    if (m_external_arb) {
        m_external_event_ptr->notify(SC_ZERO_TIME);
    }
}

template <class T>
void rdy_vld_channel<T>::withdraw( void )
{
    a2c_mt::guard lk(m_mt_lock);
    m_bfm_watched = true;
    if (m_offered) {
        m_valid = false;
        m_offered = false;
    }
}

template <class T>
void rdy_vld_channel<T>::status(void)
{
    if (m_ready && m_writer_waiting) {
        log_.logPrint(std::format("{} has deadlock bug", name()), LOG_IMPORTANT);
    }
    int available = num_available();
    if (available > 0) {
        log_.logPrint(std::format("{} has data", name()  ), LOG_IMPORTANT );
        dump();
    }
    teeStatus();
}

template <class T>
inline void rdy_vld_channel<T>::trace( sc_trace_file* tf ) const
{
    (void) tf; /* ignore potentially unused parameter */
}


template <class T>
inline void rdy_vld_channel<T>::print( ::std::ostream& os ) const
{
    os << m_value.prt(isDebugLog) << '\n';
}

template <class T>
inline void rdy_vld_channel<T>::dump( ::std::ostream& os ) const
{
    if (m_value_written) {
        os << m_value.prt(isDebugLog) << '\n';
    } else {
        os << "no value" << '\n';
    }
}
template <>
inline void rdy_vld_channel<bool>::dump( ::std::ostream& os ) const
{
    if (m_value_written) {
        os << m_value << '\n';
    } else {
        os << "no value" << '\n';
    }
}

template <class T>
inline ::std::ostream& operator << ( ::std::ostream& os, const rdy_vld_channel<T>& a )
{
    a.print( os );
    return os;
}


template <class T>
using rdy_vld_out = sc_port<rdy_vld_out_if< T > >;
template <class T>
using rdy_vld_in = sc_port<rdy_vld_in_if< T > >;

#endif // RDY_VLD_CHANNEL_H
