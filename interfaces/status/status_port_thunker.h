// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#ifndef STATUS_PORT_THUNKER_H
#define STATUS_PORT_THUNKER_H

#include "bitTwiddling.h"
#include "status_channel.h"
#include <string>

// status_port_thunker
//
// Bridges a status port carrying DownT to a parent-side status interface
// carrying UpT, when the two payloads are per-field _bitWidth equivalent but
// differ in nested _packedSt width. The child port binds to an adapter that
// implements status_in_if<DownT> or status_out_if<DownT> and forwards every
// call to the parent side, converting the value with copyPayload<DataCopy>().
// The child therefore reads and writes the parent's value and notifications
// directly: it sees the parent's initial value, and the parent channel's
// repeat suppression applies to the child's writes.
//
// Up is the parent side and Down the child side. The parent end is either a
// bound channel interface, or an unbound parent port resolved on first use,
// once elaboration has bound it. The child port type (status_in or status_out)
// selects the constructor, so the generator emits the same call for both
// directions.
template <class UpT, class DownT, payloadCopy DataCopy>
class status_in_thunk_adapter : public status_in_if<DownT>
{
public:
    status_in_thunk_adapter(status_in_if<UpT>* upIface, status_in<UpT>* upPort)
      : m_up(upIface), m_up_port(upPort) {}

    void read( DownT& v ) override { UpT t; up()->read(t); copy(v, t); }
    DownT read() override { DownT v; read(v); return v; }
    void readNonBlocking( DownT& v ) override { copy(v, up()->readNonBlocking()); }
    DownT readNonBlocking() override { DownT v; readNonBlocking(v); return v; }
    void setExternalEvent( sc_event* e ) override { up()->setExternalEvent(e); }
    void setMultiDriver(std::string n, std::function<std::string(const uint64_t&)> prt = nullptr) override { up()->setMultiDriver(n, prt); }
    std::shared_ptr<trackerBase> getTracker(void) override { return up()->getTracker(); }
    void setTeeBusy(bool b) override { up()->setTeeBusy(b); }
    void setTandem(void) override { up()->setTandem(); }
    void setLogging(verbosity_e v) override { up()->setLogging(v); }
    void setTimed(int nsec, timedDelayMode mode) override { up()->setTimed(nsec, mode); }
    void setCycleTransaction(portType t) override { up()->setCycleTransaction(t); }
    void setTimedDelayPtr(std::shared_ptr<timedDelayBase> p) override { up()->setTimedDelayPtr(p); }
    sc_core::sc_prim_channel* getChannel(void) override { return up()->getChannel(); }
    void setLogQueue(std::shared_ptr<stringPingPong> q) override { up()->setLogQueue(q); }
    const sc_event& default_event() const override { return const_cast<status_in_thunk_adapter*>(this)->up()->default_event(); }

private:
    static void copy( DownT& out, const UpT& in )
    {
        static_assert( DataCopy != payloadCopy::direct || sizeof(DownT) == sizeof(UpT), "status data_t direct copy requires equal payload size" );
        copyPayload<DataCopy>( out, in );
    }
    status_in_if<UpT>* up()
    {
        if (m_up == nullptr) {
            m_up = m_up_port->operator->();
        }
        return m_up;
    }
    status_in_if<UpT>* m_up;
    status_in<UpT>* m_up_port;
};

template <class UpT, class DownT, payloadCopy DataCopy>
class status_out_thunk_adapter : public status_out_if<DownT>
{
public:
    status_out_thunk_adapter(status_out_if<UpT>* upIface, status_out<UpT>* upPort)
      : m_up(upIface), m_up_port(upPort) {}

    void write( const DownT& v ) override { UpT t; copy(t, v); up()->write(t); }
    void reg_write( const DownT& v ) override { UpT t; copy(t, v); up()->reg_write(t); }
    void reg_write_cmd( const DownT& v ) override { UpT t; copy(t, v); up()->reg_write_cmd(t); }
    void readNonBlocking( DownT& v ) override { copyPayload<DataCopy>(v, up()->readNonBlocking()); }
    DownT readNonBlocking() override { DownT v; readNonBlocking(v); return v; }
    void setMultiDriver(std::string n, std::function<std::string(const uint64_t&)> prt = nullptr) override { up()->setMultiDriver(n, prt); }
    std::shared_ptr<trackerBase> getTracker(void) override { return up()->getTracker(); }
    void setTeeBusy(bool b) override { up()->setTeeBusy(b); }
    void setTandem(void) override { up()->setTandem(); }
    void setLogging(verbosity_e v) override { up()->setLogging(v); }
    void setTimed(int nsec, timedDelayMode mode) override { up()->setTimed(nsec, mode); }
    void setCycleTransaction(portType t) override { up()->setCycleTransaction(t); }
    void setTimedDelayPtr(std::shared_ptr<timedDelayBase> p) override { up()->setTimedDelayPtr(p); }
    sc_core::sc_prim_channel* getChannel(void) override { return up()->getChannel(); }
    void setLogQueue(std::shared_ptr<stringPingPong> q) override { up()->setLogQueue(q); }
    const sc_event& default_event() const override { return const_cast<status_out_thunk_adapter*>(this)->up()->default_event(); }

private:
    static void copy( UpT& out, const DownT& in )
    {
        static_assert( DataCopy != payloadCopy::direct || sizeof(DownT) == sizeof(UpT), "status data_t direct copy requires equal payload size" );
        copyPayload<DataCopy>( out, in );
    }
    status_out_if<UpT>* up()
    {
        if (m_up == nullptr) {
            m_up = m_up_port->operator->();
        }
        return m_up;
    }
    status_out_if<UpT>* m_up;
    status_out<UpT>* m_up_port;
};

template <class UpT, class DownT, payloadCopy DataCopy = payloadCopy::packed>
class status_port_thunker
{
public:
    // connectionMap shape: parent port reference.
    status_port_thunker( const char*, status_in<UpT>& upPort, status_in<DownT>& downPort, std::string )
      : m_in(nullptr, &upPort), m_out(nullptr, nullptr)
    {
        downPort( m_in );
    }

    // connections shape: parent-side channel bound by its interface base.
    status_port_thunker( const char*, status_in_if<UpT>& upInIface, status_in<DownT>& downPort, std::string )
      : m_in(&upInIface, nullptr), m_out(nullptr, nullptr)
    {
        downPort( m_in );
    }

    // producer (out) shape: the child producer publishes through to the
    // parent-side channel's status_out_if<UpT>.
    status_port_thunker( const char*, status_out_if<UpT>& upOutIface, status_out<DownT>& downPort, std::string )
      : m_in(nullptr, nullptr), m_out(&upOutIface, nullptr)
    {
        downPort( m_out );
    }

    // producer (out) port shape: the up side is an unbound parent OUT port.
    status_port_thunker( const char*, status_out<UpT>& upPort, status_out<DownT>& downPort, std::string )
      : m_in(nullptr, nullptr), m_out(nullptr, &upPort)
    {
        downPort( m_out );
    }

private:
    status_in_thunk_adapter<UpT, DownT, DataCopy>  m_in;
    status_out_thunk_adapter<UpT, DownT, DataCopy> m_out;
};

#endif // STATUS_PORT_THUNKER_H
