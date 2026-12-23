// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#ifndef MEMORY_PORT_THUNKER_H
#define MEMORY_PORT_THUNKER_H

#include "memory_channel.h"
#include "bitTwiddling.h"
#include <string>

// memory_port_thunker
//
// Held as a member of a generated container class. Bridges a parent-side
// memory endpoint carrying (UpA, UpD) to a child port carrying (DownA, DownD)
// whose payloads match field by field but differ in storage. AddrCopy and
// DataCopy are the copyPayload() modes for addr_t and data_t.
//
// The child port binds to an adapter that implements the child's interface
// type and forwards each call to the parent-side interface in the caller's
// thread. The address and write data are converted as the request crosses,
// and read data as the completion comes back; a read's data argument is never
// converted before the completer fills it. The request observer runs in the
// requester's own thread, as on a direct connection. Up is the parent side
// whichever way data flows. A parent port is resolved on first use, once
// elaboration has bound it.
template <class UpA, class UpD, class DownA, class DownD, payloadCopy AddrCopy, payloadCopy DataCopy>
struct memory_thunk_copy
{
    template <class OutA, class InA>
    static void addr( OutA& out, const InA& in )
    {
        static_assert( AddrCopy != payloadCopy::direct || sizeof(UpA) == sizeof(DownA), "memory addr_t direct copy requires equal payload size" );
        copyPayload<AddrCopy>( out, in );
    }
    template <class OutD, class InD>
    static void data( OutD& out, const InD& in )
    {
        static_assert( DataCopy != payloadCopy::direct || sizeof(UpD) == sizeof(DownD), "memory data_t direct copy requires equal payload size" );
        copyPayload<DataCopy>( out, in );
    }
};

template <class UpA, class UpD, class DownA, class DownD, payloadCopy AddrCopy, payloadCopy DataCopy>
class memory_in_thunk_adapter : public memory_in_if<DownA, DownD>
{
    using cp = memory_thunk_copy<UpA, UpD, DownA, DownD, AddrCopy, DataCopy>;
public:
    memory_in_thunk_adapter(memory_in_if<UpA, UpD>* upIface, memory_in<UpA, UpD>* upPort)
      : m_up(upIface), m_up_port(upPort) {}

    void reqReceive( bool& isWrite, DownA& a, DownD& d ) override
    {
        UpA ta;
        UpD td;
        up()->reqReceive(isWrite, ta, td);
        cp::addr(a, ta);
        if (isWrite) {
            cp::data(d, td);
        }
    }
    void complete( const DownD& d ) override
    {
        UpD t;
        cp::data(t, d);
        up()->complete(t);
    }
    bool isActive() override { return up()->isActive(); }
    bool isNotActive() override { return up()->isNotActive(); }
    void setExternalEvent( sc_event* e ) override { up()->setExternalEvent(e); }
    void setRequestObserver( std::function<void(bool isWrite)> observer ) override { up()->setRequestObserver(observer); }
    void setHdlPeer(void) override { up()->setHdlPeer(); }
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
    memory_in_if<UpA, UpD>* up()
    {
        if (m_up == nullptr) {
            m_up = m_up_port->operator->();
        }
        return m_up;
    }
    memory_in_if<UpA, UpD>* m_up;
    memory_in<UpA, UpD>* m_up_port;
};

template <class UpA, class UpD, class DownA, class DownD, payloadCopy AddrCopy, payloadCopy DataCopy>
class memory_out_thunk_adapter : public memory_out_if<DownA, DownD>
{
    using cp = memory_thunk_copy<UpA, UpD, DownA, DownD, AddrCopy, DataCopy>;
public:
    memory_out_thunk_adapter(memory_out_if<UpA, UpD>* upIface, memory_out<UpA, UpD>* upPort)
      : m_up(upIface), m_up_port(upPort) {}

    void request( bool isWrite, const DownA& a, DownD& d ) override
    {
        UpA ta;
        UpD td;
        cp::addr(ta, a);
        if (isWrite) {
            cp::data(td, d);
        }
        up()->request(isWrite, ta, td);
        if (!isWrite) {
            cp::data(d, td);
        }
    }
    // A tee's non-blocking pair: waitComplete() converts read data only.
    void requestNonBlocking( bool isWrite, const DownA& a, DownD& d ) override
    {
        UpA ta;
        UpD td;
        cp::addr(ta, a);
        if (isWrite) {
            cp::data(td, d);
        }
        m_nb_write = isWrite;
        up()->requestNonBlocking(isWrite, ta, td);
    }
    void waitComplete( DownD& d ) override
    {
        UpD td;
        up()->waitComplete(td);
        if (!m_nb_write) {
            cp::data(d, td);
        }
    }
    void observeRelayed( bool isWrite ) override { up()->observeRelayed(isWrite); }
    void setHdlPeer(void) override { up()->setHdlPeer(); }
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
    bool m_nb_write = false;
    memory_out_if<UpA, UpD>* up()
    {
        if (m_up == nullptr) {
            m_up = m_up_port->operator->();
        }
        return m_up;
    }
    memory_out_if<UpA, UpD>* m_up;
    memory_out<UpA, UpD>* m_up_port;
};

template <class UpA, class UpD, class DownA, class DownD,
          payloadCopy AddrCopy = payloadCopy::packed, payloadCopy DataCopy = payloadCopy::packed>
class memory_port_thunker
{
public:
    // connectionMap shape: parent port reference.
    memory_port_thunker( const char*, memory_in<UpA, UpD>& upPort, memory_in<DownA, DownD>& downPort, std::string )
      : m_in(nullptr, &upPort), m_out(nullptr, nullptr)
    {
        downPort( m_in );
    }

    // connections shape: parent-side channel bound by its interface base.
    memory_port_thunker( const char*, memory_in_if<UpA, UpD>& upInIface, memory_in<DownA, DownD>& downPort, std::string )
      : m_in(&upInIface, nullptr), m_out(nullptr, nullptr)
    {
        downPort( m_in );
    }

    // producer (out) shape: the child requester calls through to the
    // parent-side channel's memory_out_if<UpA, UpD>.
    memory_port_thunker( const char*, memory_out_if<UpA, UpD>& upOutIface, memory_out<DownA, DownD>& downPort, std::string )
      : m_in(nullptr, nullptr), m_out(&upOutIface, nullptr)
    {
        downPort( m_out );
    }

    // producer (out) port shape: the up side is an unbound parent OUT port.
    memory_port_thunker( const char*, memory_out<UpA, UpD>& upPort, memory_out<DownA, DownD>& downPort, std::string )
      : m_in(nullptr, nullptr), m_out(nullptr, &upPort)
    {
        downPort( m_out );
    }

private:
    memory_in_thunk_adapter<UpA, UpD, DownA, DownD, AddrCopy, DataCopy>  m_in;
    memory_out_thunk_adapter<UpA, UpD, DownA, DownD, AddrCopy, DataCopy> m_out;
};

#endif // MEMORY_PORT_THUNKER_H
