// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#ifndef RDY_VLD_PORT_THUNKER_H
#define RDY_VLD_PORT_THUNKER_H

#include "bitTwiddling.h"
#include "rdy_vld_channel.h"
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
// DataCopy is the copyPayload() mode for data_t. The packed default is always
// correct and the slowest.
//
// Up is the parent side and Down the child side, whichever way data flows. The
// child is a consumer (rdy_vld_in) or a producer (rdy_vld_out). The parent side
// is a bound channel, given by its interface, or a parent port, which the
// adapter resolves on its first call because the port is bound only after
// elaboration.
template <class UpT, class DownT, payloadCopy DataCopy>
class rdy_vld_in_thunk_adapter : public rdy_vld_in_if<DownT>
{
public:
    rdy_vld_in_thunk_adapter(rdy_vld_in_if<UpT>* upIface, rdy_vld_in<UpT>* upPort)
      : m_up(upIface), m_up_port(upPort) {}

    void read( DownT& v ) override { UpT t; up()->read(t); copy(v, t); }
    DownT read() override { DownT v; read(v); return v; }
    void readClocked( DownT& v ) override { UpT t; up()->readClocked(t); copy(v, t); }
    void peek( DownT& v ) override { UpT t; up()->peek(t); copy(v, t); }
    uint8_t* getReadPtr(void) override { SC_REPORT_FATAL("rdy_vld_port_thunker", "a thunked rdy_vld port has no burst buffer"); return nullptr; }
    uint32_t getReadBufferSize(void) override { SC_REPORT_FATAL("rdy_vld_port_thunker", "a thunked rdy_vld port has no burst buffer"); return 0; }
    int getReadCycle(void) override { return up()->getReadCycle(); }
    bool get_rdy() const override { return const_cast<rdy_vld_in_thunk_adapter*>(this)->up()->get_rdy(); }
    void push_context(uint32_t s) override { up()->push_context(s); }
    uint32_t get_context(void) override { return up()->get_context(); }
    uint32_t get_max_size(void) override { return up()->get_max_size(); }
    void setTimedDelayPtr(std::shared_ptr<timedDelayBase> p) override { up()->setTimedDelayPtr(p); }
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
    sc_core::sc_prim_channel* getChannel(void) override { return up()->getChannel(); }
    void setLogQueue(std::shared_ptr<stringPingPong> q) override { up()->setLogQueue(q); }
    const sc_event& default_event() const override { return const_cast<rdy_vld_in_thunk_adapter*>(this)->up()->default_event(); }

private:
    static void copy( DownT& out, const UpT& in )
    {
        static_assert( DataCopy != payloadCopy::direct || sizeof(DownT) == sizeof(UpT), "rdy_vld data_t direct copy requires equal payload size" );
        copyPayload<DataCopy>( out, in );
    }
    rdy_vld_in_if<UpT>* up()
    {
        if (m_up == nullptr) {
            m_up = m_up_port->operator->();
        }
        return m_up;
    }
    rdy_vld_in_if<UpT>* m_up;
    rdy_vld_in<UpT>* m_up_port;
};

template <class UpT, class DownT, payloadCopy DataCopy>
class rdy_vld_out_thunk_adapter : public rdy_vld_out_if<DownT>
{
public:
    rdy_vld_out_thunk_adapter(rdy_vld_out_if<UpT>* upIface, rdy_vld_out<UpT>* upPort)
      : m_up(upIface), m_up_port(upPort) {}

    void write( const DownT& v ) override { UpT t; copy(t, v); up()->write(t); }
    void write( const DownT& v, int s ) override { UpT t; copy(t, v); up()->write(t, s); }
    void writeClocked( const DownT& v ) override { UpT t; copy(t, v); up()->writeClocked(t); }
    int getWriteCycle(void) override { return up()->getWriteCycle(); }
    std::shared_ptr<trackerBase> getTracker(void) override { return up()->getTracker(); }
    uint8_t* getWritePtr(void) override { SC_REPORT_FATAL("rdy_vld_port_thunker", "a thunked rdy_vld port has no burst buffer"); return nullptr; }
    bool get_rdy() const override { return const_cast<rdy_vld_out_thunk_adapter*>(this)->up()->get_rdy(); }
    const sc_event& readEnteredEvent() const override { return const_cast<rdy_vld_out_thunk_adapter*>(this)->up()->readEnteredEvent(); }
    void offer( const DownT& v ) override { UpT t; copy(t, v); up()->offer(t); }
    void withdraw( void ) override { up()->withdraw(); }
    void setTimedDelayPtr(std::shared_ptr<timedDelayBase> p) override { up()->setTimedDelayPtr(p); }
    void setMultiDriver(std::string n, std::function<std::string(const uint64_t&)> prt = nullptr) override { up()->setMultiDriver(n, prt); }
    void setTeeBusy(bool b) override { up()->setTeeBusy(b); }
    void setTandem(void) override { up()->setTandem(); }
    void setLogging(verbosity_e v) override { up()->setLogging(v); }
    void setTimed(int nsec, timedDelayMode mode) override { up()->setTimed(nsec, mode); }
    void setCycleTransaction(portType t) override { up()->setCycleTransaction(t); }
    sc_core::sc_prim_channel* getChannel(void) override { return up()->getChannel(); }
    void setLogQueue(std::shared_ptr<stringPingPong> q) override { up()->setLogQueue(q); }
    const sc_event& default_event() const override { return const_cast<rdy_vld_out_thunk_adapter*>(this)->up()->default_event(); }

private:
    static void copy( UpT& out, const DownT& in )
    {
        static_assert( DataCopy != payloadCopy::direct || sizeof(DownT) == sizeof(UpT), "rdy_vld data_t direct copy requires equal payload size" );
        copyPayload<DataCopy>( out, in );
    }
    rdy_vld_out_if<UpT>* up()
    {
        if (m_up == nullptr) {
            m_up = m_up_port->operator->();
        }
        return m_up;
    }
    rdy_vld_out_if<UpT>* m_up;
    rdy_vld_out<UpT>* m_up_port;
};

template <class UpT, class DownT, payloadCopy DataCopy = payloadCopy::packed>
class rdy_vld_port_thunker
{
public:
    // connectionMap shape: parent port reference.
    rdy_vld_port_thunker( const char*, rdy_vld_in<UpT>& upPort, rdy_vld_in<DownT>& downPort,
                          std::string, channelBackpressure )
      : m_in(nullptr, &upPort), m_out(nullptr, nullptr)
    {
        downPort( m_in );
    }

    // connections shape: parent-side channel bound by its interface base.
    rdy_vld_port_thunker( const char*, rdy_vld_in_if<UpT>& upInIface, rdy_vld_in<DownT>& downPort,
                          std::string, channelBackpressure )
      : m_in(&upInIface, nullptr), m_out(nullptr, nullptr)
    {
        downPort( m_in );
    }

    // producer (out) shape: the child producer port writes through to the
    // parent-side channel's rdy_vld_out_if<UpT>.
    rdy_vld_port_thunker( const char*, rdy_vld_out_if<UpT>& upOutIface, rdy_vld_out<DownT>& downPort,
                          std::string, channelBackpressure )
      : m_in(nullptr, nullptr), m_out(&upOutIface, nullptr)
    {
        downPort( m_out );
    }

    // producer (out) port shape: the up side is an unbound parent OUT port,
    // resolved on first use once elaboration has bound it.
    rdy_vld_port_thunker( const char*, rdy_vld_out<UpT>& upPort, rdy_vld_out<DownT>& downPort,
                          std::string, channelBackpressure )
      : m_in(nullptr, nullptr), m_out(nullptr, &upPort)
    {
        downPort( m_out );
    }

private:
    rdy_vld_in_thunk_adapter<UpT, DownT, DataCopy>  m_in;
    rdy_vld_out_thunk_adapter<UpT, DownT, DataCopy> m_out;
};

#endif // RDY_VLD_PORT_THUNKER_H
