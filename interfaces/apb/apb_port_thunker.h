// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#ifndef APB_PORT_THUNKER_H
#define APB_PORT_THUNKER_H

#include "apb_channel.h"
#include "bitTwiddling.h"
#include <string>

// apb_port_thunker
//
// Held as a member of a generated container class. Bridges a parent-side APB
// endpoint carrying (UpA, UpD) to a child port carrying (DownA, DownD) whose
// payloads match field by field but differ in storage. AddrCopy and DataCopy
// are the copyPayload() modes for addr_t and data_t.
//
// The child port binds to an adapter that implements the child's interface
// type and forwards each call to the parent-side interface in the caller's
// thread, so a posted write stays posted and a response-aware request returns
// PSLVERR from the far end. The address and write data are converted as the
// request crosses, and read data as the completion comes back; a read's data
// argument is never converted before the completer fills it. Up is the parent
// side whichever way data flows. A parent port is resolved on first use, once
// elaboration has bound it.
template <class UpA, class UpD, class DownA, class DownD, payloadCopy AddrCopy, payloadCopy DataCopy>
struct apb_thunk_copy
{
    template <class OutA, class InA>
    static void addr( OutA& out, const InA& in )
    {
        static_assert( AddrCopy != payloadCopy::direct || sizeof(UpA) == sizeof(DownA), "apb addr_t direct copy requires equal payload size" );
        copyPayload<AddrCopy>( out, in );
    }
    template <class OutD, class InD>
    static void data( OutD& out, const InD& in )
    {
        static_assert( DataCopy != payloadCopy::direct || sizeof(UpD) == sizeof(DownD), "apb data_t direct copy requires equal payload size" );
        copyPayload<DataCopy>( out, in );
    }
};

template <class UpA, class UpD, class DownA, class DownD, payloadCopy AddrCopy, payloadCopy DataCopy>
class apb_in_thunk_adapter : public apb_in_if<DownA, DownD>
{
    using cp = apb_thunk_copy<UpA, UpD, DownA, DownD, AddrCopy, DataCopy>;
public:
    apb_in_thunk_adapter(apb_in_if<UpA, UpD>* upIface, apb_in<UpA, UpD>* upPort)
      : m_up(upIface), m_up_port(upPort) {}

    void reqReceive( bool& isWrite, DownA& a, DownD& d ) override
    {
        UpA ta;
        UpD td;
        up()->reqReceive(isWrite, ta, td);
        m_write = isWrite;
        cp::addr(a, ta);
        if (isWrite) {
            cp::data(d, td);
        }
    }
    // The channel ignores the data of a write's completion.
    void complete( const DownD& d, bool slverr = false ) override
    {
        UpD t;
        if (!m_write) {
            cp::data(t, d);
        }
        up()->complete(t, slverr);
    }
    bool receivedWantsResponse() override { return up()->receivedWantsResponse(); }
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
    bool m_write = false;
    apb_in_if<UpA, UpD>* up()
    {
        if (m_up == nullptr) {
            m_up = m_up_port->operator->();
        }
        return m_up;
    }
    apb_in_if<UpA, UpD>* m_up;
    apb_in<UpA, UpD>* m_up_port;
};

template <class UpA, class UpD, class DownA, class DownD, payloadCopy AddrCopy, payloadCopy DataCopy>
class apb_out_thunk_adapter : public apb_out_if<DownA, DownD>
{
    using cp = apb_thunk_copy<UpA, UpD, DownA, DownD, AddrCopy, DataCopy>;
public:
    apb_out_thunk_adapter(apb_out_if<UpA, UpD>* upIface, apb_out<UpA, UpD>* upPort)
      : m_up(upIface), m_up_port(upPort) {}

    void request( bool isWrite, const DownA& a, DownD& d ) override
    {
        UpA ta;
        UpD td;
        toUp(isWrite, a, d, ta, td);
        up()->request(isWrite, ta, td);
        toDown(isWrite, d, td);
    }
    bool requestWithResponse( bool isWrite, const DownA& a, DownD& d ) override
    {
        UpA ta;
        UpD td;
        toUp(isWrite, a, d, ta, td);
        const bool slverr = up()->requestWithResponse(isWrite, ta, td);
        toDown(isWrite, d, td);
        return slverr;
    }
    // A tee's non-blocking pairs: the wait converts read data only.
    void requestNonBlocking( bool isWrite, const DownA& a, DownD& d ) override
    {
        UpA ta;
        UpD td;
        toUp(isWrite, a, d, ta, td);
        m_nb_write = isWrite;
        up()->requestNonBlocking(isWrite, ta, td);
    }
    void waitComplete( DownD& d ) override
    {
        UpD td;
        up()->waitComplete(td);
        toDown(m_nb_write, d, td);
    }
    void requestNonBlockingWithResponse( bool isWrite, const DownA& a, DownD& d ) override
    {
        UpA ta;
        UpD td;
        toUp(isWrite, a, d, ta, td);
        m_nb_write = isWrite;
        up()->requestNonBlockingWithResponse(isWrite, ta, td);
    }
    bool waitCompleteWithResponse( DownD& d ) override
    {
        UpD td;
        const bool slverr = up()->waitCompleteWithResponse(td);
        toDown(m_nb_write, d, td);
        return slverr;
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
    static void toUp( bool isWrite, const DownA& a, const DownD& d, UpA& ta, UpD& td )
    {
        cp::addr(ta, a);
        if (isWrite) {
            cp::data(td, d);
        }
    }
    static void toDown( bool isWrite, DownD& d, const UpD& td )
    {
        if (!isWrite) {
            cp::data(d, td);
        }
    }
    bool m_nb_write = false;
    apb_out_if<UpA, UpD>* up()
    {
        if (m_up == nullptr) {
            m_up = m_up_port->operator->();
        }
        return m_up;
    }
    apb_out_if<UpA, UpD>* m_up;
    apb_out<UpA, UpD>* m_up_port;
};

template <class UpA, class UpD, class DownA, class DownD,
          payloadCopy AddrCopy = payloadCopy::packed, payloadCopy DataCopy = payloadCopy::packed>
class apb_port_thunker
{
public:
    // connectionMap shape: parent port reference.
    apb_port_thunker( const char*, apb_in<UpA, UpD>& upPort, apb_in<DownA, DownD>& downPort, std::string )
      : m_in(nullptr, &upPort), m_out(nullptr, nullptr)
    {
        downPort( m_in );
    }

    // connections shape: parent-side channel bound by its interface base.
    apb_port_thunker( const char*, apb_in_if<UpA, UpD>& upInIface, apb_in<DownA, DownD>& downPort, std::string )
      : m_in(&upInIface, nullptr), m_out(nullptr, nullptr)
    {
        downPort( m_in );
    }

    // producer (out) shape: the child requester calls through to the
    // parent-side channel's apb_out_if<UpA, UpD>.
    apb_port_thunker( const char*, apb_out_if<UpA, UpD>& upOutIface, apb_out<DownA, DownD>& downPort, std::string )
      : m_in(nullptr, nullptr), m_out(&upOutIface, nullptr)
    {
        downPort( m_out );
    }

    // producer (out) port shape: the up side is an unbound parent OUT port.
    apb_port_thunker( const char*, apb_out<UpA, UpD>& upPort, apb_out<DownA, DownD>& downPort, std::string )
      : m_in(nullptr, nullptr), m_out(nullptr, &upPort)
    {
        downPort( m_out );
    }

private:
    apb_in_thunk_adapter<UpA, UpD, DownA, DownD, AddrCopy, DataCopy>  m_in;
    apb_out_thunk_adapter<UpA, UpD, DownA, DownD, AddrCopy, DataCopy> m_out;
};

#endif // APB_PORT_THUNKER_H
