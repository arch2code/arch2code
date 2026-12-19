// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#ifndef RDY_VLD_PORT_THUNKER_H
#define RDY_VLD_PORT_THUNKER_H

#include "bitTwiddling.h"
#include "rdy_vld_channel.h"
#include "thunkRelayAdapter.h"
#include "sysc/kernel/sc_dynamic_processes.h"
#include <string>

// rdy_vld_port_thunker
//
// Connects a child rdy_vld port carrying DownT to a parent side carrying UpT
// when the two types have the same per-field _bitWidth but different storage.
// The child port binds to an adapter that implements the child's interface and
// forwards each call to the parent-side interface, converting the payload with
// copyPayload<DataCopy>(). No process or channel sits between them, so the child
// sees the parent channel's handshake directly.
//
// The adapter switches to relay mode (thunkRelayAdapter.h) when a BFM asks for
// its channel, or on first use when the parent channel is multicycle, because
// the child moves single beats. The relay moves each beat between the parent
// and a single-beat channel of DownT with readClocked()/writeClocked(), which
// split a multicycle parent's bursts into beats.
//
// DataCopy is the copyPayload() mode for data_t. The packed default is always
// correct and the slowest.
//
// Up is the parent side and Down the child side, whichever way data flows. The
// child is a consumer (rdy_vld_in) or a producer (rdy_vld_out). The parent side
// is a bound channel, given by its interface, or a parent port, which the
// adapter resolves on its first call because the port is bound only after
// elaboration.
template <class UpT, class DownT, payloadCopy DataCopy>
struct rdy_vld_thunk_copy
{
    template <class Out, class In>
    static void copy( Out& out, const In& in )
    {
        static_assert( DataCopy != payloadCopy::direct || sizeof(DownT) == sizeof(UpT), "rdy_vld data_t direct copy requires equal payload size" );
        copyPayload<DataCopy>( out, in );
    }
};

// Relay mode starts when a BFM asks for the channel, or on first use when the
// parent channel is multicycle.
template <class UpT, class DownT, class UpIf>
class rdy_vld_thunk_relay : public thunkRelay<UpIf, rdy_vld_channel<DownT>>
{
    using thunkRelay<UpIf, rdy_vld_channel<DownT>>::thunkRelay;

protected:
    void resolved() override
    {
        auto* ch = dynamic_cast<rdy_vld_channel<UpT>*>( this->m_up );
        if (ch != nullptr && ch->isMultiCycle()) {
            this->relayChannel();
        }
    }
};

template <class UpT, class DownT, payloadCopy DataCopy>
class rdy_vld_in_thunk_adapter : public rdy_vld_in_if<DownT>, public rdy_vld_thunk_relay<UpT, DownT, rdy_vld_in_if<UpT>>
{
    using cp = rdy_vld_thunk_copy<UpT, DownT, DataCopy>;
    using base = rdy_vld_thunk_relay<UpT, DownT, rdy_vld_in_if<UpT>>;
    using base::m_up;
    using base::m_own;
    using base::relaying;
    using base::target;
public:
    rdy_vld_in_thunk_adapter(rdy_vld_in_if<UpT>* upIface, rdy_vld_in<UpT>* upPort, rdy_vld_channel<DownT>* own)
      : base(upIface, upPort, own) {}

    void read( DownT& v ) override { if (relaying()) { m_own->read(v); } else { UpT t; m_up->read(t); cp::copy(v, t); } }
    DownT read() override { DownT v; read(v); return v; }
    void readClocked( DownT& v ) override { if (relaying()) { m_own->readClocked(v); } else { UpT t; m_up->readClocked(t); cp::copy(v, t); } }
    void peek( DownT& v ) override { if (relaying()) { m_own->peek(v); } else { UpT t; m_up->peek(t); cp::copy(v, t); } }
    uint8_t* getReadPtr(void) override { SC_REPORT_FATAL("rdy_vld_port_thunker", "a thunked rdy_vld port has no burst buffer"); return nullptr; }
    uint32_t getReadBufferSize(void) override { SC_REPORT_FATAL("rdy_vld_port_thunker", "a thunked rdy_vld port has no burst buffer"); return 0; }
    int getReadCycle(void) override { return relaying() ? m_own->getReadCycle() : m_up->getReadCycle(); }
    bool get_rdy() const override { auto* self = const_cast<rdy_vld_in_thunk_adapter*>(this); return self->relaying() ? m_own->get_rdy() : m_up->get_rdy(); }
    void push_context(uint32_t s) override { if (relaying()) { m_own->push_context(s); } else { m_up->push_context(s); } }
    uint32_t get_context(void) override { return relaying() ? m_own->get_context() : m_up->get_context(); }
    uint32_t get_max_size(void) override { return relaying() ? m_own->get_max_size() : m_up->get_max_size(); }
    bool isActive() override { return relaying() ? m_own->isActive() : m_up->isActive(); }
    bool isNotActive() override { return relaying() ? m_own->isNotActive() : m_up->isNotActive(); }
    void setExternalEvent( sc_event* e ) override { if (relaying()) { m_own->setExternalEvent(e); } else { m_up->setExternalEvent(e); } }
    const sc_event& default_event() const override { auto* self = const_cast<rdy_vld_in_thunk_adapter*>(this); return self->relaying() ? m_own->default_event() : m_up->default_event(); }
    void setTimedDelayPtr(std::shared_ptr<timedDelayBase> p) override { target()->setTimedDelayPtr(p); }
    void setMultiDriver(std::string n, std::function<std::string(const uint64_t&)> prt = nullptr) override { target()->setMultiDriver(n, prt); }
    std::shared_ptr<trackerBase> getTracker(void) override { return target()->getTracker(); }
    void setTeeBusy(bool b) override { target()->setTeeBusy(b); }
    void setTandem(void) override { target()->setTandem(); }
    void setLogging(verbosity_e v) override { target()->setLogging(v); }
    void setTimed(int nsec, timedDelayMode mode) override { target()->setTimed(nsec, mode); }
    void setCycleTransaction(portType t) override { target()->setCycleTransaction(t); }
    sc_core::sc_prim_channel* getChannel(void) override { return target()->getChannel(); }
    void setLogQueue(std::shared_ptr<stringPingPong> q) override { target()->setLogQueue(q); }

private:
    void relay() override
    {
        while (true) {
            UpT inVal;
            DownT outVal;
            m_up->readClocked( inVal );
            cp::copy( outVal, inVal );
            m_own->writeClocked( outVal );
        }
    }
};

template <class UpT, class DownT, payloadCopy DataCopy>
class rdy_vld_out_thunk_adapter : public rdy_vld_out_if<DownT>, public rdy_vld_thunk_relay<UpT, DownT, rdy_vld_out_if<UpT>>
{
    using cp = rdy_vld_thunk_copy<UpT, DownT, DataCopy>;
    using base = rdy_vld_thunk_relay<UpT, DownT, rdy_vld_out_if<UpT>>;
    using base::m_up;
    using base::m_own;
    using base::relaying;
    using base::target;
public:
    rdy_vld_out_thunk_adapter(rdy_vld_out_if<UpT>* upIface, rdy_vld_out<UpT>* upPort, rdy_vld_channel<DownT>* own)
      : base(upIface, upPort, own) {}

    void write( const DownT& v ) override { if (relaying()) { m_own->write(v); } else { UpT t; cp::copy(t, v); m_up->write(t); } }
    void write( const DownT& v, int s ) override { if (relaying()) { m_own->write(v, s); } else { UpT t; cp::copy(t, v); m_up->write(t, s); } }
    void writeClocked( const DownT& v ) override { if (relaying()) { m_own->writeClocked(v); } else { UpT t; cp::copy(t, v); m_up->writeClocked(t); } }
    int getWriteCycle(void) override { return relaying() ? m_own->getWriteCycle() : m_up->getWriteCycle(); }
    std::shared_ptr<trackerBase> getTracker(void) override { return target()->getTracker(); }
    uint8_t* getWritePtr(void) override { SC_REPORT_FATAL("rdy_vld_port_thunker", "a thunked rdy_vld port has no burst buffer"); return nullptr; }
    bool get_rdy() const override { auto* self = const_cast<rdy_vld_out_thunk_adapter*>(this); return self->relaying() ? m_own->get_rdy() : m_up->get_rdy(); }
    const sc_event& readEnteredEvent() const override { auto* self = const_cast<rdy_vld_out_thunk_adapter*>(this); return self->relaying() ? m_own->readEnteredEvent() : m_up->readEnteredEvent(); }
    void offer( const DownT& v ) override { if (relaying()) { m_own->offer(v); } else { UpT t; cp::copy(t, v); m_up->offer(t); } }
    void withdraw( void ) override { if (relaying()) { m_own->withdraw(); } else { m_up->withdraw(); } }
    void setTimedDelayPtr(std::shared_ptr<timedDelayBase> p) override { target()->setTimedDelayPtr(p); }
    void setMultiDriver(std::string n, std::function<std::string(const uint64_t&)> prt = nullptr) override { target()->setMultiDriver(n, prt); }
    void setTeeBusy(bool b) override { target()->setTeeBusy(b); }
    void setTandem(void) override { target()->setTandem(); }
    void setLogging(verbosity_e v) override { target()->setLogging(v); }
    void setTimed(int nsec, timedDelayMode mode) override { target()->setTimed(nsec, mode); }
    void setCycleTransaction(portType t) override { target()->setCycleTransaction(t); }
    sc_core::sc_prim_channel* getChannel(void) override { return target()->getChannel(); }
    void setLogQueue(std::shared_ptr<stringPingPong> q) override { target()->setLogQueue(q); }
    const sc_event& default_event() const override { auto* self = const_cast<rdy_vld_out_thunk_adapter*>(this); return self->relaying() ? m_own->default_event() : m_up->default_event(); }

private:
    void relay() override
    {
        while (true) {
            DownT inVal;
            UpT outVal;
            m_own->readClocked( inVal );
            cp::copy( outVal, inVal );
            m_up->writeClocked( outVal );
        }
    }
};

template <class UpT, class DownT, payloadCopy DataCopy = payloadCopy::packed>
class rdy_vld_port_thunker
{
public:
    // connectionMap shape: parent port reference.
    rdy_vld_port_thunker( const char* name_, rdy_vld_in<UpT>& upPort, rdy_vld_in<DownT>& downPort,
                          std::string block_, channelBackpressure backpressure_ )
      : m_own(ownName(name_).c_str(), block_, backpressure_), m_in(nullptr, &upPort, &m_own), m_out(nullptr, nullptr, &m_own)
    {
        downPort( m_in );
    }

    // connections shape: parent-side channel bound by its interface base.
    rdy_vld_port_thunker( const char* name_, rdy_vld_in_if<UpT>& upInIface, rdy_vld_in<DownT>& downPort,
                          std::string block_, channelBackpressure backpressure_ )
      : m_own(ownName(name_).c_str(), block_, backpressure_), m_in(&upInIface, nullptr, &m_own), m_out(nullptr, nullptr, &m_own)
    {
        downPort( m_in );
    }

    // producer (out) shape: the child producer port writes through to the
    // parent-side channel's rdy_vld_out_if<UpT>.
    rdy_vld_port_thunker( const char* name_, rdy_vld_out_if<UpT>& upOutIface, rdy_vld_out<DownT>& downPort,
                          std::string block_, channelBackpressure backpressure_ )
      : m_own(ownName(name_).c_str(), block_, backpressure_), m_in(nullptr, nullptr, &m_own), m_out(&upOutIface, nullptr, &m_own)
    {
        downPort( m_out );
    }

    // producer (out) port shape: the up side is an unbound parent OUT port,
    // resolved on first use once elaboration has bound it.
    rdy_vld_port_thunker( const char* name_, rdy_vld_out<UpT>& upPort, rdy_vld_out<DownT>& downPort,
                          std::string block_, channelBackpressure backpressure_ )
      : m_own(ownName(name_).c_str(), block_, backpressure_), m_in(nullptr, nullptr, &m_own), m_out(nullptr, &upPort, &m_own)
    {
        downPort( m_out );
    }

private:
    static std::string ownName( const char* name_ ) { return std::string(name_) + "_ch"; }

    rdy_vld_channel<DownT> m_own;
    rdy_vld_in_thunk_adapter<UpT, DownT, DataCopy>  m_in;
    rdy_vld_out_thunk_adapter<UpT, DownT, DataCopy> m_out;
};

#endif // RDY_VLD_PORT_THUNKER_H
