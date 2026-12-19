// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#ifndef RDY_VLD_PORT_THUNKER_H
#define RDY_VLD_PORT_THUNKER_H

#include "bitTwiddling.h"
#include "rdy_vld_channel.h"
#include "sysc/kernel/sc_dynamic_processes.h"
#include <string>

// rdy_vld_port_thunker
//
// Header-only forwarding adapter held as a member of a generated container
// class. Bridges an upstream rdy_vld consumer-side endpoint carrying UpT to
// a downstream rdy_vld consumer port carrying DownT, when the two types are
// per-field _bitWidth equivalent but differ in nested _packedSt width. The
// per-field equivalence is validated elsewhere; this class performs the
// runtime payload bridge via copyPayload().
//
// DataCopy is the generator's choice of copyPayload() mode for the one payload
// pair this protocol carries (data_t). It defaults to payloadCopy::packed,
// which is always correct and the slowest, so a hand-written instantiation need
// not supply it.
//
// Up always denotes the parent side and Down the owned child channel; this
// is a topological position, not a data-flow direction (the producer shape
// below flows Down -> Up).
//
// Four construction shapes are supported, spanning a 2x2 family: the child
// (down) end is either a consumer (rdy_vld_in<DownT>&) or a producer
// (rdy_vld_out<DownT>&), and the parent (up) end is either a fully-bound
// channel interface base (captured eagerly) or an unbound parent port
// (resolved lazily on the spawned thread's first iteration, since the port's
// interface is not available until SystemC elaboration completes):
//   * connectionMap shape (consumer child, up port) — up is a parent port
//     rdy_vld_in<UpT>&, resolved lazily in thunkIn().
//   * connections shape (consumer child, up channel) — up is the parent-side
//     channel bound directly by its rdy_vld_in_if<UpT> interface base,
//     captured immediately.
//   * producer (out) shape (producer child, up channel) — the child producer
//     port rdy_vld_out<DownT>& writes into the owned channel; the thunker
//     reads from it and writes the bridged payload onto the parent-side
//     channel's rdy_vld_out_if<UpT>, captured immediately. Data flows
//     child -> parent, the reverse of the consumer shapes.
//   * producer (out) port shape (producer child, up port) — as the producer
//     shape, but the up side is an unbound parent port rdy_vld_out<UpT>&
//     (e.g. a testbench External's inherited <DUT>Inverted boundary port),
//     resolved lazily in thunkOut(). Used when a parameterized producer
//     instance feeds a non-parameterized boundary at an excluded-instance
//     (tb/DUT) boundary.
//
// In every shape the child-side port bind to the owned channel must occur
// during SystemC elaboration; that bind is performed in the constructor
// body (which is only reached when the thunker is held as a container
// member).
// Thread-free bridge. The child port binds to an adapter that implements the
// child's interface type and forwards every call to the parent-side interface,
// converting the payload with copyPayload(). Each beat crosses one channel and
// no extra process, so a child connected through a thunker sees the parent
// channel's handshake directly.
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
