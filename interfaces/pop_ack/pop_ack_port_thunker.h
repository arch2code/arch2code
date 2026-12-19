// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#ifndef POP_ACK_PORT_THUNKER_H
#define POP_ACK_PORT_THUNKER_H

#include "bitTwiddling.h"
#include "pop_ack_channel.h"
#include <cstdint>
#include <string>

// pop_ack_port_thunker
//
// Held as a member of a generated container class. Bridges a parent-side
// pop_ack endpoint carrying UpT to a child port carrying DownT, two payload
// declarations whose fields match bit for bit. RdataCopy is the generator's
// copyPayload() mode for the one payload pair (rdata_t); the default,
// payloadCopy::packed, is always correct.
//
// The child port binds to an adapter that implements the child's interface
// type and forwards every call to the parent-side interface, converting the
// payload with copyPayload(). The handshake is the parent channel's own, with
// no extra channel or process. Up is the parent side whichever way data
// flows. An up side given as an unbound parent port is resolved on first use,
// once elaboration has bound it.
//
// pop_ack carries its payload on the acknowledge, so the adapter converts the
// completer's answer as it is given: at ack() in the consumer shape, and when
// pop() or waitAck() returns in the producer shape.
template <class UpT, class DownT, payloadCopy RdataCopy>
class pop_ack_in_thunk_adapter : public pop_ack_in_if<DownT>
{
public:
    pop_ack_in_thunk_adapter(pop_ack_in_if<UpT>* upIface, pop_ack_in<UpT>* upPort)
      : m_up(upIface), m_up_port(upPort) {}

    void popReceive( ) override { up()->popReceive(); }
    void ack( const DownT& v ) override { UpT t; copy(t, v); up()->ack(t); }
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
        static_assert( RdataCopy != payloadCopy::direct || sizeof(DownT) == sizeof(UpT), "pop_ack rdata_t direct copy requires equal payload size" );
        copyPayload<RdataCopy>( out, in );
    }
    pop_ack_in_if<UpT>* up()
    {
        if (m_up == nullptr) {
            m_up = m_up_port->operator->();
        }
        return m_up;
    }
    pop_ack_in_if<UpT>* m_up;
    pop_ack_in<UpT>* m_up_port;
};

template <class UpT, class DownT, payloadCopy RdataCopy>
class pop_ack_out_thunk_adapter : public pop_ack_out_if<DownT>
{
public:
    pop_ack_out_thunk_adapter(pop_ack_out_if<UpT>* upIface, pop_ack_out<UpT>* upPort)
      : m_up(upIface), m_up_port(upPort) {}

    void pop( DownT& v, int magicValue ) override { UpT t; up()->pop(t, magicValue); copy(v, t); }
    void popNonBlocking( void ) override { up()->popNonBlocking(); }
    void waitAck( DownT& v ) override { UpT t; up()->waitAck(t); copy(v, t); }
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
        static_assert( RdataCopy != payloadCopy::direct || sizeof(DownT) == sizeof(UpT), "pop_ack rdata_t direct copy requires equal payload size" );
        copyPayload<RdataCopy>( out, in );
    }
    pop_ack_out_if<UpT>* up()
    {
        if (m_up == nullptr) {
            m_up = m_up_port->operator->();
        }
        return m_up;
    }
    pop_ack_out_if<UpT>* m_up;
    pop_ack_out<UpT>* m_up_port;
};

template <class UpT, class DownT, payloadCopy RdataCopy = payloadCopy::packed>
class pop_ack_port_thunker
{
public:
    // connectionMap shape: parent port reference.
    pop_ack_port_thunker( const char*, pop_ack_in<UpT>& upPort, pop_ack_in<DownT>& downPort, std::string )
      : m_in(nullptr, &upPort), m_out(nullptr, nullptr)
    {
        downPort( m_in );
    }

    // connections shape: parent-side channel bound by its interface base.
    pop_ack_port_thunker( const char*, pop_ack_in_if<UpT>& upInIface, pop_ack_in<DownT>& downPort, std::string )
      : m_in(&upInIface, nullptr), m_out(nullptr, nullptr)
    {
        downPort( m_in );
    }

    // producer shape: the child producer drives the parent-side channel.
    pop_ack_port_thunker( const char*, pop_ack_out_if<UpT>& upOutIface, pop_ack_out<DownT>& downPort, std::string )
      : m_in(nullptr, nullptr), m_out(&upOutIface, nullptr)
    {
        downPort( m_out );
    }

    // producer port shape: the up side is an unbound parent OUT port.
    pop_ack_port_thunker( const char*, pop_ack_out<UpT>& upPort, pop_ack_out<DownT>& downPort, std::string )
      : m_in(nullptr, nullptr), m_out(nullptr, &upPort)
    {
        downPort( m_out );
    }

private:
    pop_ack_in_thunk_adapter<UpT, DownT, RdataCopy>  m_in;
    pop_ack_out_thunk_adapter<UpT, DownT, RdataCopy> m_out;
};

#endif // POP_ACK_PORT_THUNKER_H
