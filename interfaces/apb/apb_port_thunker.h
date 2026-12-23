// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#ifndef APB_PORT_THUNKER_H
#define APB_PORT_THUNKER_H

#include "apb_channel.h"
#include "bitTwiddling.h"
#include "thunkRelayAdapter.h"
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
// elaboration has bound it. A BFM bound to the child port switches the adapter
// to relay mode (thunkRelayAdapter.h) through an apb_channel of the child's
// types.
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

#define A2C_APB_THUNK_FWD_PORTBASE \
    void setTimedDelayPtr(std::shared_ptr<timedDelayBase> p) override { this->target()->setTimedDelayPtr(p); } \
    void setMultiDriver(std::string n, std::function<std::string(const uint64_t&)> prt = nullptr) override { this->target()->setMultiDriver(n, prt); } \
    std::shared_ptr<trackerBase> getTracker(void) override { return this->target()->getTracker(); } \
    void setTeeBusy(bool b) override { this->target()->setTeeBusy(b); } \
    void setTandem(void) override { this->target()->setTandem(); } \
    void setLogging(verbosity_e v) override { this->target()->setLogging(v); } \
    void setTimed(int nsec, timedDelayMode mode) override { this->target()->setTimed(nsec, mode); } \
    void setCycleTransaction(portType t) override { this->target()->setCycleTransaction(t); } \
    sc_core::sc_prim_channel* getChannel(void) override { return this->target()->getChannel(); } \
    void setLogQueue(std::shared_ptr<stringPingPong> q) override { this->target()->setLogQueue(q); }

template <class UpA, class UpD, class DownA, class DownD, payloadCopy AddrCopy, payloadCopy DataCopy>
class apb_in_thunk_adapter : public apb_in_if<DownA, DownD>, public thunkRelay<apb_in_if<UpA, UpD>, apb_channel<DownA, DownD>>
{
    using cp = apb_thunk_copy<UpA, UpD, DownA, DownD, AddrCopy, DataCopy>;
    using base = thunkRelay<apb_in_if<UpA, UpD>, apb_channel<DownA, DownD>>;
    using base::m_up;
    using base::m_own;
    using base::relaying;
public:
    using base::base;

    void reqReceive( bool& isWrite, DownA& a, DownD& d ) override
    {
        if (relaying()) {
            m_own->reqReceive(isWrite, a, d);
            return;
        }
        UpA ta;
        UpD td;
        m_up->reqReceive(isWrite, ta, td);
        m_write = isWrite;
        cp::addr(a, ta);
        if (isWrite) {
            cp::data(d, td);
        }
    }
    // The channel ignores the data of a write's completion.
    void complete( const DownD& d, bool slverr = false ) override
    {
        if (relaying()) {
            m_own->complete(d, slverr);
            return;
        }
        UpD t;
        if (!m_write) {
            cp::data(t, d);
        }
        m_up->complete(t, slverr);
    }
    bool receivedWantsResponse() override { return relaying() ? m_own->receivedWantsResponse() : m_up->receivedWantsResponse(); }
    bool isActive() override { return relaying() ? m_own->isActive() : m_up->isActive(); }
    bool isNotActive() override { return relaying() ? m_own->isNotActive() : m_up->isNotActive(); }
    void setExternalEvent( sc_event* e ) override { if (relaying()) { m_own->setExternalEvent(e); } else { m_up->setExternalEvent(e); } }
    A2C_APB_THUNK_FWD_PORTBASE

private:
    // Forwards each request in the mode received, so a posted write stays posted.
    void relay() override
    {
        for (;;) {
            bool isWrite = false;
            UpA ta;
            UpD td;
            DownA a;
            DownD d;
            m_up->reqReceive(isWrite, ta, td);
            cp::addr(a, ta);
            if (isWrite) {
                cp::data(d, td);
            }
            bool slverr = false;
            if (m_up->receivedWantsResponse()) {
                slverr = m_own->requestWithResponse(isWrite, a, d);
            } else {
                m_own->request(isWrite, a, d);
            }
            if (!isWrite) {
                cp::data(td, d);
            }
            m_up->complete(td, slverr);
        }
    }
    bool m_write = false;
};

template <class UpA, class UpD, class DownA, class DownD, payloadCopy AddrCopy, payloadCopy DataCopy>
class apb_out_thunk_adapter : public apb_out_if<DownA, DownD>, public thunkRelay<apb_out_if<UpA, UpD>, apb_channel<DownA, DownD>>
{
    using cp = apb_thunk_copy<UpA, UpD, DownA, DownD, AddrCopy, DataCopy>;
    using base = thunkRelay<apb_out_if<UpA, UpD>, apb_channel<DownA, DownD>>;
    using base::m_up;
    using base::m_own;
    using base::relaying;
public:
    using base::base;

    void request( bool isWrite, const DownA& a, DownD& d ) override
    {
        if (relaying()) {
            m_own->request(isWrite, a, d);
            return;
        }
        UpA ta;
        UpD td;
        toUp(isWrite, a, d, ta, td);
        m_up->request(isWrite, ta, td);
        toDown(isWrite, d, td);
    }
    bool requestWithResponse( bool isWrite, const DownA& a, DownD& d ) override
    {
        if (relaying()) {
            return m_own->requestWithResponse(isWrite, a, d);
        }
        UpA ta;
        UpD td;
        toUp(isWrite, a, d, ta, td);
        const bool slverr = m_up->requestWithResponse(isWrite, ta, td);
        toDown(isWrite, d, td);
        return slverr;
    }
    // A tee's non-blocking pairs: the wait converts read data only.
    void requestNonBlocking( bool isWrite, const DownA& a, DownD& d ) override
    {
        if (relaying()) {
            m_own->requestNonBlocking(isWrite, a, d);
            return;
        }
        UpA ta;
        UpD td;
        toUp(isWrite, a, d, ta, td);
        m_nb_write = isWrite;
        m_up->requestNonBlocking(isWrite, ta, td);
    }
    void waitComplete( DownD& d ) override
    {
        if (relaying()) {
            m_own->waitComplete(d);
            return;
        }
        UpD td;
        m_up->waitComplete(td);
        toDown(m_nb_write, d, td);
    }
    void requestNonBlockingWithResponse( bool isWrite, const DownA& a, DownD& d ) override
    {
        if (relaying()) {
            m_own->requestNonBlockingWithResponse(isWrite, a, d);
            return;
        }
        UpA ta;
        UpD td;
        toUp(isWrite, a, d, ta, td);
        m_nb_write = isWrite;
        m_up->requestNonBlockingWithResponse(isWrite, ta, td);
    }
    bool waitCompleteWithResponse( DownD& d ) override
    {
        if (relaying()) {
            return m_own->waitCompleteWithResponse(d);
        }
        UpD td;
        const bool slverr = m_up->waitCompleteWithResponse(td);
        toDown(m_nb_write, d, td);
        return slverr;
    }
    A2C_APB_THUNK_FWD_PORTBASE

private:
    // Forwards each request in the mode received, so a posted write stays posted.
    void relay() override
    {
        for (;;) {
            bool isWrite = false;
            DownA a;
            DownD d;
            UpA ta;
            UpD td;
            m_own->reqReceive(isWrite, a, d);
            toUp(isWrite, a, d, ta, td);
            bool slverr = false;
            if (m_own->receivedWantsResponse()) {
                slverr = m_up->requestWithResponse(isWrite, ta, td);
            } else {
                m_up->request(isWrite, ta, td);
            }
            toDown(isWrite, d, td);
            m_own->complete(d, slverr);
        }
    }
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
};

#undef A2C_APB_THUNK_FWD_PORTBASE

template <class UpA, class UpD, class DownA, class DownD,
          payloadCopy AddrCopy = payloadCopy::packed, payloadCopy DataCopy = payloadCopy::packed>
class apb_port_thunker
{
public:
    // connectionMap shape: parent port reference.
    apb_port_thunker( const char* name_, apb_in<UpA, UpD>& upPort, apb_in<DownA, DownD>& downPort, std::string block_ )
      : m_own(ownName(name_).c_str(), block_), m_in(nullptr, &upPort, &m_own), m_out(nullptr, nullptr, &m_own)
    {
        downPort( m_in );
    }

    // connections shape: parent-side channel bound by its interface base.
    apb_port_thunker( const char* name_, apb_in_if<UpA, UpD>& upInIface, apb_in<DownA, DownD>& downPort, std::string block_ )
      : m_own(ownName(name_).c_str(), block_), m_in(&upInIface, nullptr, &m_own), m_out(nullptr, nullptr, &m_own)
    {
        downPort( m_in );
    }

    // producer (out) shape: the child requester calls through to the
    // parent-side channel's apb_out_if<UpA, UpD>.
    apb_port_thunker( const char* name_, apb_out_if<UpA, UpD>& upOutIface, apb_out<DownA, DownD>& downPort, std::string block_ )
      : m_own(ownName(name_).c_str(), block_), m_in(nullptr, nullptr, &m_own), m_out(&upOutIface, nullptr, &m_own)
    {
        downPort( m_out );
    }

    // producer (out) port shape: the up side is an unbound parent OUT port.
    apb_port_thunker( const char* name_, apb_out<UpA, UpD>& upPort, apb_out<DownA, DownD>& downPort, std::string block_ )
      : m_own(ownName(name_).c_str(), block_), m_in(nullptr, nullptr, &m_own), m_out(nullptr, &upPort, &m_own)
    {
        downPort( m_out );
    }

private:
    static std::string ownName( const char* name_ ) { return std::string( name_ ) + "_ch"; }

    apb_channel<DownA, DownD> m_own;
    apb_in_thunk_adapter<UpA, UpD, DownA, DownD, AddrCopy, DataCopy>  m_in;
    apb_out_thunk_adapter<UpA, UpD, DownA, DownD, AddrCopy, DataCopy> m_out;
};

#endif // APB_PORT_THUNKER_H
