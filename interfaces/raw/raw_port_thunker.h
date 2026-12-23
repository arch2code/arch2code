// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#ifndef RAW_PORT_THUNKER_H
#define RAW_PORT_THUNKER_H

#include "bitTwiddling.h"
#include "raw_channel.h"
#include <cstdint>
#include <string>

// raw_port_thunker
//
// Held as a member of a generated container class. Bridges a parent-side
// raw endpoint carrying UpT to a child port carrying DownT, two payload
// declarations whose fields match bit for bit. DataCopy is the generator's
// copyPayload() mode for the one payload pair (data_t); the default,
// payloadCopy::packed, is always correct.
//
// The child port binds to an adapter that implements the child's interface
// type and forwards every call to the parent-side interface, converting the
// payload with copyPayload(). The handshake is the parent channel's own, with
// no extra channel or process. Up is the parent side whichever way data
// flows. An up side given as an unbound parent port is resolved on first use,
// once elaboration has bound it.
template <class UpT, class DownT, payloadCopy DataCopy>
class raw_in_thunk_adapter : public raw_in_if<DownT>
{
public:
    raw_in_thunk_adapter(raw_in_if<UpT>* upIface, raw_in<UpT>* upPort)
      : m_up(upIface), m_up_port(upPort) {}

    void read( DownT& v ) override { UpT t; up()->read(t); copy(v, t); }
    DownT read() override { DownT v; read(v); return v; }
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

private:
    template <class To, class From>
    static void copy( To& out, const From& in )
    {
        static_assert( DataCopy != payloadCopy::direct || sizeof(DownT) == sizeof(UpT), "raw data_t direct copy requires equal payload size" );
        copyPayload<DataCopy>( out, in );
    }
    raw_in_if<UpT>* up()
    {
        if (m_up == nullptr) {
            m_up = m_up_port->operator->();
        }
        return m_up;
    }
    raw_in_if<UpT>* m_up;
    raw_in<UpT>* m_up_port;
};

template <class UpT, class DownT, payloadCopy DataCopy>
class raw_out_thunk_adapter : public raw_out_if<DownT>
{
public:
    raw_out_thunk_adapter(raw_out_if<UpT>* upIface, raw_out<UpT>* upPort)
      : m_up(upIface), m_up_port(upPort) {}

    void write( const DownT& v, uint64_t userMagic ) override { UpT t; copy(t, v); up()->write(t, userMagic); }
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

private:
    template <class To, class From>
    static void copy( To& out, const From& in )
    {
        static_assert( DataCopy != payloadCopy::direct || sizeof(DownT) == sizeof(UpT), "raw data_t direct copy requires equal payload size" );
        copyPayload<DataCopy>( out, in );
    }
    raw_out_if<UpT>* up()
    {
        if (m_up == nullptr) {
            m_up = m_up_port->operator->();
        }
        return m_up;
    }
    raw_out_if<UpT>* m_up;
    raw_out<UpT>* m_up_port;
};

template <class UpT, class DownT, payloadCopy DataCopy = payloadCopy::packed>
class raw_port_thunker
{
public:
    // connectionMap shape: parent port reference.
    raw_port_thunker( const char*, raw_in<UpT>& upPort, raw_in<DownT>& downPort, std::string )
      : m_in(nullptr, &upPort), m_out(nullptr, nullptr)
    {
        downPort( m_in );
    }

    // connections shape: parent-side channel bound by its interface base.
    raw_port_thunker( const char*, raw_in_if<UpT>& upInIface, raw_in<DownT>& downPort, std::string )
      : m_in(&upInIface, nullptr), m_out(nullptr, nullptr)
    {
        downPort( m_in );
    }

    // producer shape: the child producer drives the parent-side channel.
    raw_port_thunker( const char*, raw_out_if<UpT>& upOutIface, raw_out<DownT>& downPort, std::string )
      : m_in(nullptr, nullptr), m_out(&upOutIface, nullptr)
    {
        downPort( m_out );
    }

    // producer port shape: the up side is an unbound parent OUT port.
    raw_port_thunker( const char*, raw_out<UpT>& upPort, raw_out<DownT>& downPort, std::string )
      : m_in(nullptr, nullptr), m_out(nullptr, &upPort)
    {
        downPort( m_out );
    }

private:
    raw_in_thunk_adapter<UpT, DownT, DataCopy>  m_in;
    raw_out_thunk_adapter<UpT, DownT, DataCopy> m_out;
};

#endif // RAW_PORT_THUNKER_H
