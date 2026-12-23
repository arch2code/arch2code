// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#ifndef PUSH_ACK_PORT_THUNKER_H
#define PUSH_ACK_PORT_THUNKER_H

#include "bitTwiddling.h"
#include "push_ack_channel.h"
#include <cstdint>
#include <string>

// push_ack_port_thunker
//
// Held as a member of a generated container class. Bridges a parent-side
// push_ack endpoint carrying UpT to a child port carrying DownT, two payload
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
class push_ack_in_thunk_adapter : public push_ack_in_if<DownT>
{
public:
    push_ack_in_thunk_adapter(push_ack_in_if<UpT>* upIface, push_ack_in<UpT>* upPort)
      : m_up(upIface), m_up_port(upPort) {}

    void pushReceive( DownT& v ) override { UpT t; up()->pushReceive(t); copy(v, t); }
    DownT pushReceive() override { DownT v; pushReceive(v); return v; }
    void ack() override { up()->ack(); }
    bool isActive() override { return up()->isActive(); }
    bool isNotActive() override { return up()->isNotActive(); }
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
        static_assert( DataCopy != payloadCopy::direct || sizeof(DownT) == sizeof(UpT), "push_ack data_t direct copy requires equal payload size" );
        copyPayload<DataCopy>( out, in );
    }
    push_ack_in_if<UpT>* up()
    {
        if (m_up == nullptr) {
            m_up = m_up_port->operator->();
        }
        return m_up;
    }
    push_ack_in_if<UpT>* m_up;
    push_ack_in<UpT>* m_up_port;
};

template <class UpT, class DownT, payloadCopy DataCopy>
class push_ack_out_thunk_adapter : public push_ack_out_if<DownT>
{
public:
    push_ack_out_thunk_adapter(push_ack_out_if<UpT>* upIface, push_ack_out<UpT>* upPort)
      : m_up(upIface), m_up_port(upPort) {}

    void push( const DownT& v, uint64_t userMagic ) override { UpT t; copy(t, v); up()->push(t, userMagic); }
    void pushNonBlocking( const DownT& v, uint64_t userMagic ) override { UpT t; copy(t, v); up()->pushNonBlocking(t, userMagic); }
    void waitAck( void ) override { up()->waitAck(); }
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
        static_assert( DataCopy != payloadCopy::direct || sizeof(DownT) == sizeof(UpT), "push_ack data_t direct copy requires equal payload size" );
        copyPayload<DataCopy>( out, in );
    }
    push_ack_out_if<UpT>* up()
    {
        if (m_up == nullptr) {
            m_up = m_up_port->operator->();
        }
        return m_up;
    }
    push_ack_out_if<UpT>* m_up;
    push_ack_out<UpT>* m_up_port;
};

template <class UpT, class DownT, payloadCopy DataCopy = payloadCopy::packed>
class push_ack_port_thunker
{
public:
    // connectionMap shape: parent port reference.
    push_ack_port_thunker( const char*, push_ack_in<UpT>& upPort, push_ack_in<DownT>& downPort, std::string )
      : m_in(nullptr, &upPort), m_out(nullptr, nullptr)
    {
        downPort( m_in );
    }

    // connections shape: parent-side channel bound by its interface base.
    push_ack_port_thunker( const char*, push_ack_in_if<UpT>& upInIface, push_ack_in<DownT>& downPort, std::string )
      : m_in(&upInIface, nullptr), m_out(nullptr, nullptr)
    {
        downPort( m_in );
    }

    // producer shape: the child producer drives the parent-side channel.
    push_ack_port_thunker( const char*, push_ack_out_if<UpT>& upOutIface, push_ack_out<DownT>& downPort, std::string )
      : m_in(nullptr, nullptr), m_out(&upOutIface, nullptr)
    {
        downPort( m_out );
    }

    // producer port shape: the up side is an unbound parent OUT port.
    push_ack_port_thunker( const char*, push_ack_out<UpT>& upPort, push_ack_out<DownT>& downPort, std::string )
      : m_in(nullptr, nullptr), m_out(nullptr, &upPort)
    {
        downPort( m_out );
    }

private:
    push_ack_in_thunk_adapter<UpT, DownT, DataCopy>  m_in;
    push_ack_out_thunk_adapter<UpT, DownT, DataCopy> m_out;
};

#endif // PUSH_ACK_PORT_THUNKER_H
