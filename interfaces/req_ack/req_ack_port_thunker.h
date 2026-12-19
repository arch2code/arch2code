// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#ifndef REQ_ACK_PORT_THUNKER_H
#define REQ_ACK_PORT_THUNKER_H

#include "bitTwiddling.h"
#include "req_ack_channel.h"
#include <string>

// req_ack_port_thunker
//
// Held as a member of a generated container class. Bridges a parent-side
// req_ack endpoint carrying (UpR, UpA) to a child port carrying (DownR, DownA)
// whose payloads match field by field but differ in storage. DataCopy and
// RdataCopy are the copyPayload() modes for data_t and rdata_t.
//
// The child port binds to an adapter that implements the child's interface
// type and forwards each call to the parent-side interface in the caller's
// thread. The request is converted as it crosses and the acknowledge as it
// comes back. Up is the parent side whichever way data flows. A parent port
// is resolved on first use, once elaboration has bound it.
template <class UpR, class UpA, class DownR, class DownA, payloadCopy DataCopy, payloadCopy RdataCopy>
class req_ack_in_thunk_adapter : public req_ack_in_if<DownR, DownA>
{
public:
    req_ack_in_thunk_adapter(req_ack_in_if<UpR, UpA>* upIface, req_ack_in<UpR, UpA>* upPort)
      : m_up(upIface), m_up_port(upPort) {}

    void reqReceive( DownR& r ) override
    {
        UpR t;
        up()->reqReceive(t);
        static_assert( DataCopy != payloadCopy::direct || sizeof(DownR) == sizeof(UpR), "req_ack data_t direct copy requires equal payload size" );
        copyPayload<DataCopy>( r, t );
    }
    void ack( const DownA& a ) override
    {
        UpA t;
        static_assert( RdataCopy != payloadCopy::direct || sizeof(UpA) == sizeof(DownA), "req_ack rdata_t direct copy requires equal payload size" );
        copyPayload<RdataCopy>( t, a );
        up()->ack(t);
    }
    bool isActive() override { return up()->isActive(); }
    bool isNotActive() override { return up()->isNotActive(); }
    void setExternalEvent( sc_event* e ) override { up()->setExternalEvent(e); }
    void setTimedDelayPtr(std::shared_ptr<timedDelayBase> p) override { up()->setTimedDelayPtr(p); }
    void setMultiDriver(std::string n, std::function<std::string(const uint64_t&)> prt = nullptr) override { up()->setMultiDriver(n, prt); }
    std::shared_ptr<trackerBase> getTracker(void) override { return up()->getTracker(); }
    void setTeeBusy(bool b) override { up()->setTeeBusy(b); }
    void setTandem(void) override { up()->setTandem(); }
    void setLogging(verbosity_e v) override { up()->setLogging(v); }
    void setTimed(int nsec, timedDelayMode mode) override { up()->setTimed(nsec, mode); }
    void setCycleTransaction(portType t) override { up()->setCycleTransaction(t); }
    sc_core::sc_prim_channel* getChannel(void) override { return up()->getChannel(); }
    void setLogQueue(std::shared_ptr<stringPingPong> q) override { up()->setLogQueue(q); }

private:
    req_ack_in_if<UpR, UpA>* up()
    {
        if (m_up == nullptr) {
            m_up = m_up_port->operator->();
        }
        return m_up;
    }
    req_ack_in_if<UpR, UpA>* m_up;
    req_ack_in<UpR, UpA>* m_up_port;
};

template <class UpR, class UpA, class DownR, class DownA, payloadCopy DataCopy, payloadCopy RdataCopy>
class req_ack_out_thunk_adapter : public req_ack_out_if<DownR, DownA>
{
public:
    req_ack_out_thunk_adapter(req_ack_out_if<UpR, UpA>* upIface, req_ack_out<UpR, UpA>* upPort)
      : m_up(upIface), m_up_port(upPort) {}

    void req( const DownR& r, DownA& a, uint64_t userMagic = (uint64_t)-1 ) override
    {
        UpA t;
        up()->req(toUp(r), t, userMagic);
        toDown(a, t);
    }
    void reqNonBlocking( const DownR& r, uint64_t userMagic = (uint64_t)-1 ) override { up()->reqNonBlocking(toUp(r), userMagic); }
    void waitAck( DownA& a ) override
    {
        UpA t;
        up()->waitAck(t);
        toDown(a, t);
    }
    void setTimedDelayPtr(std::shared_ptr<timedDelayBase> p) override { up()->setTimedDelayPtr(p); }
    void setMultiDriver(std::string n, std::function<std::string(const uint64_t&)> prt = nullptr) override { up()->setMultiDriver(n, prt); }
    std::shared_ptr<trackerBase> getTracker(void) override { return up()->getTracker(); }
    void setTeeBusy(bool b) override { up()->setTeeBusy(b); }
    void setTandem(void) override { up()->setTandem(); }
    void setLogging(verbosity_e v) override { up()->setLogging(v); }
    void setTimed(int nsec, timedDelayMode mode) override { up()->setTimed(nsec, mode); }
    void setCycleTransaction(portType t) override { up()->setCycleTransaction(t); }
    sc_core::sc_prim_channel* getChannel(void) override { return up()->getChannel(); }
    void setLogQueue(std::shared_ptr<stringPingPong> q) override { up()->setLogQueue(q); }

private:
    static UpR toUp( const DownR& r )
    {
        UpR t;
        static_assert( DataCopy != payloadCopy::direct || sizeof(UpR) == sizeof(DownR), "req_ack data_t direct copy requires equal payload size" );
        copyPayload<DataCopy>( t, r );
        return t;
    }
    static void toDown( DownA& out, const UpA& in )
    {
        static_assert( RdataCopy != payloadCopy::direct || sizeof(DownA) == sizeof(UpA), "req_ack rdata_t direct copy requires equal payload size" );
        copyPayload<RdataCopy>( out, in );
    }
    req_ack_out_if<UpR, UpA>* up()
    {
        if (m_up == nullptr) {
            m_up = m_up_port->operator->();
        }
        return m_up;
    }
    req_ack_out_if<UpR, UpA>* m_up;
    req_ack_out<UpR, UpA>* m_up_port;
};

template <class UpR, class UpA, class DownR, class DownA,
          payloadCopy DataCopy = payloadCopy::packed, payloadCopy RdataCopy = payloadCopy::packed>
class req_ack_port_thunker
{
public:
    // connectionMap shape: parent port reference.
    req_ack_port_thunker( const char*, req_ack_in<UpR, UpA>& upPort, req_ack_in<DownR, DownA>& downPort, std::string )
      : m_in(nullptr, &upPort), m_out(nullptr, nullptr)
    {
        downPort( m_in );
    }

    // connections shape: parent-side channel bound by its interface base.
    req_ack_port_thunker( const char*, req_ack_in_if<UpR, UpA>& upInIface, req_ack_in<DownR, DownA>& downPort, std::string )
      : m_in(&upInIface, nullptr), m_out(nullptr, nullptr)
    {
        downPort( m_in );
    }

    // producer (out) shape: the child requester calls through to the
    // parent-side channel's req_ack_out_if<UpR, UpA>.
    req_ack_port_thunker( const char*, req_ack_out_if<UpR, UpA>& upOutIface, req_ack_out<DownR, DownA>& downPort, std::string )
      : m_in(nullptr, nullptr), m_out(&upOutIface, nullptr)
    {
        downPort( m_out );
    }

    // producer (out) port shape: the up side is an unbound parent OUT port.
    req_ack_port_thunker( const char*, req_ack_out<UpR, UpA>& upPort, req_ack_out<DownR, DownA>& downPort, std::string )
      : m_in(nullptr, nullptr), m_out(nullptr, &upPort)
    {
        downPort( m_out );
    }

private:
    req_ack_in_thunk_adapter<UpR, UpA, DownR, DownA, DataCopy, RdataCopy>  m_in;
    req_ack_out_thunk_adapter<UpR, UpA, DownR, DownA, DataCopy, RdataCopy> m_out;
};

#endif // REQ_ACK_PORT_THUNKER_H
