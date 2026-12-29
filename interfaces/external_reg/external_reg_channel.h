// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#ifndef EXTERNAL_REG_CHANNEL_H
#define EXTERNAL_REG_CHANNEL_H

#include "sysc/communication/sc_communication_ids.h"
#include "sysc/communication/sc_prim_channel.h"
#include "sysc/kernel/sc_event.h"
#include "sysc/kernel/sc_simcontext.h"
#include "sysc/tracing/sc_trace.h"
#include <functional>
#include <typeinfo>
#include <iostream>
#include "portBase.h"
#include "interfaceBase.h"
#include "synchLock.h"



// write(T)
// |        ---T---> reg_read(T) where transaction is change of value event
//
//                   reg_write_cmd(T)
// read(T) <---T---|
//
// APB readNonBlocking() returns m_mirror (architectural image).
// CPU writes use reg_write_cmd (command mailbox only).
// Only the register owner (the in_if side: engine/BFM) publishes architectural
// values, with update_mirror or reg_write; the driver has no mirror write.
//
// A command is the bus write's request and the owner's next read() is its
// response. The command stays pending until the owner's read() takes it,
// and reg_write_cmd() returns only when the owner calls read() again, so the
// value the owner published for the command is in the mirror by then. One
// command is open at a time.
template <class T>
class external_reg_in_if
: virtual public sc_interface, virtual public portBase
{
public:

    // blocking read
    virtual void read( T& ) = 0;
    // non-blocking variant
    virtual void readNonBlocking( T& ) = 0;
    virtual T readNonBlocking() = 0;
    virtual void setExternalEvent( sc_event *event ) = 0;
    // non-blocking
    virtual void write( const T& val_ ) = 0;
    virtual void reg_write( const T& val_ ) = 0; // publish: update mirror + notify readers
    // CPU write command: wakes read() without changing APB read mirror, and
    // returns when the owner completes it.
    virtual void reg_write_cmd( const T& val_ ) = 0;
    // Update read mirror without notifying read() waiters (engine/BFM rdata publish).
    virtual void update_mirror( const T& val_ ) = 0;
    // Block until the architectural mirror is updated (tandem return path).
    virtual void wait_mirror(void) = 0;
    // Only a Tandem tee sets this; user models do not. Each command calls the
    // hook with its value, in the caller's process and delta, after it
    // notifies read()'s event. The hook must not wait.
    virtual void setCommandHook( std::function<void(const T&)> hook ) = 0;
    // Only a Tandem tee calls this, for a command it took through the command
    // hook in place of read(). It completes the open command.
    virtual void complete_cmd(void) = 0;

protected:
    // constructor
    external_reg_in_if() {}

private:
    // disabled
    external_reg_in_if( const external_reg_in_if<T>& );
    external_reg_in_if<T>& operator = ( const external_reg_in_if<T>& );
};

template <class T>
class external_reg_out_if
: virtual public sc_interface, virtual public portBase
{
public:
    // blocking read
    virtual void reg_read( T& ) = 0;             // waits on event
    virtual T reg_read() = 0;
    // non-blocking variant
    virtual void readNonBlocking( T& ) = 0;
    virtual T readNonBlocking() = 0;
    // blocking write
    virtual void write( const T& val_ ) = 0;
    // Firmware write: returns when the owner completes the command.
    virtual void reg_write_cmd( const T& val_ ) = 0;
    // Only a Tandem tee calls this, from a hook. It opens a command as
    // reg_write_cmd() does and returns at once.
    virtual void post_cmd( const T& val_ ) = 0;
    virtual void wait_mirror(void) = 0;
    // Only a Tandem tee sets this; user models do not. Each mirror change, by
    // update_mirror() or reg_write(), calls the hook with the new value, in
    // the caller's process and delta, after it notifies the mirror event. The
    // hook must not wait.
    virtual void setMirrorHook( std::function<void(const T&)> hook ) = 0;
    // Only a Tandem tee sets this; user models do not. Each command's
    // completion calls the hook, in the completing process and delta, after
    // it notifies the waiting writer. The hook must not wait.
    virtual void setDoneHook( std::function<void(void)> hook ) = 0;

protected:
    // constructor
    external_reg_out_if() {}

private:
    // disabled
    external_reg_out_if( const external_reg_out_if<T>& );
    external_reg_out_if<T>& operator = ( const external_reg_out_if<T>& );
};

template <class T>
class external_reg_channel
: public external_reg_in_if<T>,
  public external_reg_out_if<T>,
  public sc_prim_channel,
  public interfaceBase
{
public:
    // constructor const char * module, std::string block
    explicit external_reg_channel( const char* name_, std::string block_,
                                   INTERFACE_AUTO_MODE autoMode,
                                   const typename T::_packedSt& initialValue = typename T::_packedSt(0))
      : sc_prim_channel( name_ ),
        interfaceBase(name_, block_, autoMode, TIMED_DELAY_FIXED_TIMING),
        m_channel_update_event( (std::string(name_) + "m_channel_update_event").c_str() ),
        m_channel_update_event_ptr(&m_channel_update_event),
        m_reg_write_event( (std::string(name_) + "m_reg_write_event").c_str() ),
        m_mirror_event( (std::string(name_) + "m_mirror_event").c_str() ),
        m_cmd_done_event( (std::string(name_) + "m_cmd_done_event").c_str() ),
        m_reader(nullptr),
        m_writer(nullptr)
        {
            setTracker(T::getValueType());
            logging::GetInstance().registerInterfaceStatus(std::string(name_), [this](void){ status();});
            m_write_data.unpack(initialValue);
            m_mirror.unpack(initialValue);
        }
    explicit external_reg_channel( const char* name_, std::string block_,
                                   const typename T::_packedSt& initialValue = typename T::_packedSt(0))
      : external_reg_channel(name_, block_, INTERFACE_AUTO_OFF, initialValue)
        {
        }

    // destructor
    virtual ~external_reg_channel() {}

    // interface methods
    virtual void register_port( sc_port_base&, const char* ) override;

    // blocking push
    virtual void read( T& ) override;
    // non-blocking variant
    virtual void readNonBlocking( T& ) override;
    virtual T readNonBlocking() override;
    virtual void setExternalEvent( sc_event *event ) override
    {
        m_channel_update_event_ptr = event;
        m_external_arb = true;
    }
    // non-blocking
    virtual void write( const T& val_ ) override;
    // blocking read
    virtual void reg_read( T& ) override;             // waits on event
    virtual T reg_read() override;             // waits on event
    // blocking write
    virtual void reg_write( const T& val_ ) override; // publish: mirror + notify
    virtual void reg_write_cmd( const T& val_ ) override; // CPU cmd: waits for the owner
    virtual void post_cmd( const T& val_ ) override;
    virtual void complete_cmd(void) override;
    virtual void update_mirror( const T& val_ ) override;
    virtual void wait_mirror(void) override;
    virtual void setCommandHook( std::function<void(const T&)> hook ) override { m_command_hook = std::move(hook); }
    virtual void setMirrorHook( std::function<void(const T&)> hook ) override { m_mirror_hook = std::move(hook); }
    virtual void setDoneHook( std::function<void(void)> hook ) override { m_done_hook = std::move(hook); }
    // other methods
    operator T ()
        { return read(); }

    external_reg_channel<T>& operator = ( const T& a )
        { write( a ); return *this; }

    void trace( sc_trace_file* tf ) const override;

    virtual void print( ::std::ostream& = ::std::cout ) const override;
    virtual void dump( ::std::ostream& = ::std::cout ) const override;
    virtual void status(void);

    virtual const char* kind() const override
        { return "status_channel"; }

    // portBase overrides
    void setMultiDriver(std::string name, std::function<std::string(const uint64_t &value)> prt = nullptr) override
    {
        interfaceBase::setMultiDriver(name, prt);
    }
    std::shared_ptr<trackerBase> getTracker(void) override { return (tracker_);}
    virtual void setTeeBusy(bool busy) override { teeBusy_ = busy; }
    virtual void setTandem(void) override { interfaceBase::setTandem(); }
    virtual void setLogging(verbosity_e verbosity) override { interfaceBase::setLogging(verbosity); }
    virtual void setTimed(int nsec, timedDelayMode mode) override { interfaceBase::setTimed(nsec, mode); }
    virtual sc_prim_channel* getChannel(void) override { return this; }

protected:
    T    m_status_value;           // write()/reg_read path
    T    m_write_data;             // last cmd payload for read() waiters
    T    m_mirror;                 // APB readNonBlocking() value

    sc_event m_channel_update_event;
    sc_event* m_channel_update_event_ptr;
    sc_event m_reg_write_event;
    sc_event m_mirror_event;
    sc_event m_cmd_done_event;
    std::function<void(const T&)> m_command_hook;
    std::function<void(const T&)> m_mirror_hook;
    std::function<void(void)> m_done_hook;

    sc_port_base* m_reader; // used for static design rule checking
    sc_port_base* m_writer; // used for static design rule checking

    bool m_status_value_written = false; // m_value contain valid data when true
    bool m_external_arb = false;
    bool m_mirror_valid = false;
    bool m_cmd_pending = false; // m_write_data holds a command read() has not taken
    bool m_cmd_open = false;    // a command is posted and not yet completed
    mutable a2c_mt::spinlock m_mt_lock;

    void cmd_done(void);

private:
    // disabled
    external_reg_channel( const external_reg_channel<T>& );
    external_reg_channel& operator = ( const external_reg_channel<T>& );
};

template <class T>
inline void external_reg_channel<T>::register_port( sc_port_base& port_,
                const char* if_typename_ )
{
    std::string nm( if_typename_ );
    if( nm == typeid( external_reg_in_if<T> ).name() )
    {
        // multiple readers can be connected
        if( m_reader == 0 ) {
            m_reader = &port_;
	}
    } else if( nm == typeid( external_reg_out_if<T> ).name() )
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
                         "external_reg_channel<T> port not recognized" );
        // may continue, if suppressed
    }
}

// blocking read
template <class T>
inline void external_reg_channel<T>::reg_read( T& val_ )
{
    wait(*m_channel_update_event_ptr);
    a2c_mt::guard lk(m_mt_lock);
    val_ = m_status_value;
}


template <class T>
inline T external_reg_channel<T>::reg_read()
{
    wait(*m_channel_update_event_ptr);
    a2c_mt::guard lk(m_mt_lock);
    return m_status_value;
}

// non-blocking write for status interface
template <class T>
inline void external_reg_channel<T>::write( const T& val_ )
{
    {
        a2c_mt::guard lk(m_mt_lock);
        if (m_status_value_written && val_ == m_status_value ) {
            return;
        }
        m_status_value_written = true;
    }
    interfaceBase::delay(false);
    {
        a2c_mt::guard lk(m_mt_lock);
        m_status_value = val_;
        m_channel_update_event_ptr->notify(SC_ZERO_TIME);
    }
}

template <class T>
inline void external_reg_channel<T>::reg_write( const T& val_ )
{
    bool mirror_changed;
    {
        a2c_mt::guard lk(m_mt_lock);
        Q_ASSERT_CTX(!m_cmd_open, name(), "external_reg reg_write() while a firmware write is open: both use the one "
                     "command slot, so the owner publishes with update_mirror()");
        m_write_data = val_;
        m_cmd_pending = true;
        mirror_changed = !m_mirror_valid || !(m_mirror == val_);
        m_mirror = val_;
        m_mirror_valid = true;
    }
    interfaceBase::delay(false);
    {
        a2c_mt::guard lk(m_mt_lock);
        m_reg_write_event.notify(SC_ZERO_TIME);
        if (mirror_changed) {
            m_mirror_event.notify(SC_ZERO_TIME);
        }
    }
    if (mirror_changed && m_mirror_hook) {
        m_mirror_hook(val_);
    }
}

template <class T>
inline void external_reg_channel<T>::reg_write_cmd( const T& val_ )
{
    post_cmd(val_);
    a2c_mt::guard lk(m_mt_lock);
    while (m_cmd_open) {
        lk.unlock();
        wait(m_cmd_done_event);
        lk.relock(m_mt_lock);
    }
}

template <class T>
inline void external_reg_channel<T>::post_cmd( const T& val_ )
{
    {
        a2c_mt::guard lk(m_mt_lock);
        Q_ASSERT_CTX(!m_cmd_open, name(), "external_reg command issued before the owner completed the previous one");
        m_write_data = val_;
        m_cmd_pending = true;
        m_cmd_open = true;
    }
    interfaceBase::delay(false);
    {
        a2c_mt::guard lk(m_mt_lock);
        m_reg_write_event.notify(SC_ZERO_TIME);
    }
    if (m_command_hook) {
        m_command_hook(val_);
    }
}

template <class T>
inline void external_reg_channel<T>::complete_cmd(void)
{
    {
        a2c_mt::guard lk(m_mt_lock);
        Q_ASSERT_CTX(m_cmd_open, name(), "external_reg complete_cmd() with no command open");
        m_cmd_pending = false;
        m_cmd_open = false;
        m_cmd_done_event.notify(SC_ZERO_TIME);
    }
    if (m_done_hook) {
        m_done_hook();
    }
}

template <class T>
inline void external_reg_channel<T>::cmd_done(void)
{
    {
        a2c_mt::guard lk(m_mt_lock);
        m_cmd_open = false;
        m_cmd_done_event.notify(SC_ZERO_TIME);
    }
    if (m_done_hook) {
        m_done_hook();
    }
}

template <class T>
inline void external_reg_channel<T>::update_mirror( const T& val_ )
{
    {
        a2c_mt::guard lk(m_mt_lock);
        if (m_mirror_valid && m_mirror == val_) {
            return;
        }
        m_mirror = val_;
        m_mirror_valid = true;
        m_mirror_event.notify(SC_ZERO_TIME);
    }
    if (m_mirror_hook) {
        m_mirror_hook(val_);
    }
}

template <class T>
inline void external_reg_channel<T>::wait_mirror(void)
{
    wait(m_mirror_event);
}

// Returning to read() completes the command the owner took last.
template <class T>
inline void external_reg_channel<T>::read( T& val_ )
{
    bool call_done_hook = false;
    {
        a2c_mt::guard lk(m_mt_lock);
        if (m_cmd_open && !m_cmd_pending) {
            m_cmd_open = false;
            m_cmd_done_event.notify(SC_ZERO_TIME);
            call_done_hook = (bool)m_done_hook;
        }
    }
    if (call_done_hook) {
        m_done_hook();
    }
    a2c_mt::guard lk(m_mt_lock);
    while (!m_cmd_pending) {
        lk.unlock();
        wait(m_reg_write_event);
        lk.relock(m_mt_lock);
    }
    m_cmd_pending = false;
    val_ = m_write_data;
}

// non-blocking read
template <class T>
inline void external_reg_channel<T>::readNonBlocking( T& val_ )
{
    a2c_mt::guard lk(m_mt_lock);
    val_ = m_mirror;
}

template <class T>
inline T external_reg_channel<T>::readNonBlocking( )
{
    a2c_mt::guard lk(m_mt_lock);
    return m_mirror;
}

template <class T>
void external_reg_channel<T>::status(void)
{
    const std::string value = m_write_data.prt(isDebugLog);
    if (m_cmd_open && m_command_hook) {
        log_.logPrint(std::format("{} has firmware write {} open, waiting for the Tandem tee to complete it", name(), value), LOG_IMPORTANT);
    } else if (m_cmd_open && m_cmd_pending) {
        log_.logPrint(std::format("{} has firmware write {} waiting for the owner's read() to take it{}", name(), value,
                                  m_done_hook ? ", and the Tandem tee waits for it" : ""), LOG_IMPORTANT);
    } else if (m_cmd_open) {
        log_.logPrint(std::format("{} has firmware write {} taken by the owner, which has not returned to read(){}", name(), value,
                                  m_done_hook ? ", and the Tandem tee waits for it" : ""), LOG_IMPORTANT);
    } else if (m_cmd_pending) {
        log_.logPrint(std::format("{} has reg_write() value {} waiting for the owner's read() to take it", name(), value), LOG_IMPORTANT);
    }
    teeStatus();
}

template <class T>
inline void external_reg_channel<T>::trace( sc_trace_file* tf ) const
{
    (void) tf; /* ignore potentially unused parameter */
}


template <class T>
inline void external_reg_channel<T>::print( ::std::ostream& os ) const
{
    os << m_status_value.prt(isDebugLog) << '\n';
}

template <class T>
inline void external_reg_channel<T>::dump( ::std::ostream& os ) const
{
    if (m_status_value_written)
    {
        os << m_status_value.prt(isDebugLog) << '\n';
    } else {
        os << "no value" << '\n';
    }
}

template <class T>
inline ::std::ostream& operator << ( ::std::ostream& os, const external_reg_channel<T>& a )
{
    a.print( os );
    return os;
}


template <class T>
using external_reg_out = sc_port<external_reg_out_if< T > >;
template <class T>
using external_reg_in = sc_port<external_reg_in_if< T > >;

#endif // EXTERNAL_REG_CHANNEL_H
