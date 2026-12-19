// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#ifndef AXI4_STREAM_PORT_THUNKER_H
#define AXI4_STREAM_PORT_THUNKER_H

#include "axi4_stream_channel.h"
#include "bitTwiddling.h"
#include "sysc/kernel/sc_dynamic_processes.h"
#include <optional>
#include <string>

// axi4_stream_port_thunker
//
// Header-only forwarding adapter held as a member of a generated container
// class. Bridges an upstream axi4_stream consumer-side endpoint carrying
// axi4StreamInfoSt<UpTDATA, UpTID, UpTDEST, UpTUSER> to a downstream
// axi4_stream consumer port carrying
// axi4StreamInfoSt<DownTDATA, DownTID, DownTDEST, DownTUSER>, when the
// corresponding payload structures are per-field _bitWidth equivalent but
// differ in nested _packedSt width. Per-field equivalence is validated
// elsewhere; this class performs the runtime payload bridge via copyPayload()
// and preserves the stream handshake at both ends.
//
// TdataCopy, TidCopy and TdestCopy are the generator's choices of copyPayload()
// mode for the three required payload pairs this protocol carries (tdata_t,
// tid_t and tdest_t, in that order). All three default to payloadCopy::packed,
// which is always correct and the slowest, so a hand-written instantiation need
// not supply them. tuser_t is optional and carries no mode: it is bridged
// packed when both sides bind it, and dropped (the receiving envelope keeps its
// default) when only one side does.
//
// The envelope is bridged member by member, unlike axi_read / axi_write which
// hand their whole envelope to copyPayload(). Two properties of
// axi4StreamInfoSt force that:
//   * it declares _packedSt and _bitWidth but no pack() / unpack(), so it
//     cannot take copyPayload()'s packed arm at all; and
//   * its tstrb and tkeep members are axi4StreamByteQualT byte qualifiers
//     whose extent is sized from tdata_t::_bitWidth, which is a property of
//     the payload's declared WIDTH and not of its member storage. No payload
//     copy mode covers them: two tdata_t declarations may emit identical storage
//     (a uint64_t word array, say) at different declared widths, and then the
//     two envelopes' qualifier arrays have different extents and are not
//     interchangeable. copyInfo()'s unconditional static_assert names that
//     condition. It does not create the restriction — the qualifier assignment
//     is already ill-formed at differing widths, the two member types being
//     different — it converts an opaque template error into a stated one. It
//     holds for any junction the layout check accepted, since equal packed
//     field sequences imply equal total width.
// tlast is a plain bool on both sides and is assigned directly.
//
// Up always denotes the parent side and Down the owned child channel; this
// is a topological position, not a data-flow direction (the producer shape
// below flows Down -> Up).
//
// axi4_stream_if.yaml lists three required struct parameters (tdata_t, tid_t,
// tdest_t) and one optional (tuser_t). Template argument order matches the
// generator (pysrc/intf_gen_utils.py _thunker_member_type): up-required,
// down-required, one payloadCopy mode per required pair, up-optional (tuser_t),
// down-optional (tuser_t); an unbound tuser_t is left to its std::monostate
// default. tstrb_t and tkeep_t are hdlparams rather than struct parameters and
// carry no mode of their own.
//
// Four construction shapes are supported, spanning a 2x2 family: the child
// (down) end is either a consumer (axi4_stream_in<Down...>&) or a producer
// (axi4_stream_out<Down...>&), and the parent (up) end is either a fully-bound
// channel interface base (captured eagerly) or an unbound parent port
// (resolved lazily on the spawned thread's first iteration, since the port's
// interface is not available until SystemC elaboration completes):
//   * connectionMap shape (consumer child, up port) — up is a parent port
//     axi4_stream_in<Up...>&, resolved lazily in thunkIn().
//   * connections shape (consumer child, up channel) — up is the parent-side
//     channel bound directly by its axi4_stream_in_if<Up...> interface base,
//     captured immediately.
//   * producer (out) shape (producer child, up channel) — the child producer
//     port axi4_stream_out<Down...>& sends into the owned channel; the thunker
//     receives from it and sends the bridged envelope onto the parent-side
//     channel's axi4_stream_out_if<Up...>, captured immediately. Data flows
//     child -> parent, the reverse of the consumer shapes.
//   * producer (out) port shape (producer child, up port) — as the producer
//     shape, but the up side is an unbound parent port
//     axi4_stream_out<Up...>& (e.g. a testbench External's inherited
//     <DUT>Inverted boundary port), resolved lazily in thunkOut(). Used when a
//     parameterized producer instance feeds a non-parameterized boundary at an
//     excluded-instance (tb/DUT) boundary.
//
// Single-beat semantics only: the forwarding loop pulls one stream beat per
// iteration and forwards tlast unchanged, so a multi-beat packet crosses the
// adapter as its individual beats.
//
// In every shape the child-side port bind to the owned channel must occur
// during SystemC elaboration; that bind is performed in the constructor
// body (which is only reached when the thunker is held as a container
// member). The overloaded constructors are disambiguated by the child
// end's port type (axi4_stream_in vs axi4_stream_out), so the container
// generator emits identical wiring for both directions.
// Thread-free bridge, as rdy_vld_port_thunker: the child port binds to an
// adapter that converts each envelope and forwards the call to the parent-side
// interface, so a beat crosses one channel and no extra process.
template <class UpTDATA, class UpTID, class UpTDEST, class UpTUSER,
          class DownTDATA, class DownTID, class DownTDEST, class DownTUSER,
          payloadCopy TdataCopy, payloadCopy TidCopy, payloadCopy TdestCopy>
struct axi4_stream_thunk_copy
{
    template <class ToTDATA, class ToTID, class ToTDEST, class ToTUSER,
              class FromTDATA, class FromTID, class FromTDEST, class FromTUSER>
    static void copyInfo( axi4StreamInfoSt<ToTDATA, ToTID, ToTDEST, ToTUSER>& out,
                          const axi4StreamInfoSt<FromTDATA, FromTID, FromTDEST, FromTUSER>& in )
    {
        static_assert( ToTDATA::_bitWidth == FromTDATA::_bitWidth,
                       "axi4_stream tstrb/tkeep are sized from tdata_t::_bitWidth; the two sides' tdata_t must declare equal width" );
        static_assert( TdataCopy != payloadCopy::direct || sizeof(ToTDATA) == sizeof(FromTDATA), "axi4_stream tdata_t direct copy requires equal payload size" );
        copyPayload<TdataCopy>( out.tdata, in.tdata );
        out.tstrb = in.tstrb;
        out.tkeep = in.tkeep;
        static_assert( TidCopy != payloadCopy::direct || sizeof(ToTID) == sizeof(FromTID), "axi4_stream tid_t direct copy requires equal payload size" );
        copyPayload<TidCopy>( out.tid, in.tid );
        out.tlast = in.tlast;
        static_assert( TdestCopy != payloadCopy::direct || sizeof(ToTDEST) == sizeof(FromTDEST), "axi4_stream tdest_t direct copy requires equal payload size" );
        copyPayload<TdestCopy>( out.tdest, in.tdest );
        if constexpr (hasOptionalPayload<ToTUSER> && hasOptionalPayload<FromTUSER>) {
            copyPayload<payloadCopy::packed>( out.tuser, in.tuser );
        }
    }
};

#define A2C_AXIS_THUNK_FWD_PORTBASE \
    void setMultiDriver(std::string n, std::function<std::string(const uint64_t&)> prt = nullptr) override { up()->setMultiDriver(n, prt); } \
    std::shared_ptr<trackerBase> getTracker(void) override { return up()->getTracker(); } \
    void setTeeBusy(bool b) override { up()->setTeeBusy(b); } \
    void setTandem(void) override { up()->setTandem(); } \
    void setLogging(verbosity_e v) override { up()->setLogging(v); } \
    void setTimed(int nsec, timedDelayMode mode) override { up()->setTimed(nsec, mode); } \
    void setCycleTransaction(portType t) override { up()->setCycleTransaction(t); } \
    void setTimedDelayPtr(std::shared_ptr<timedDelayBase> p) override { up()->setTimedDelayPtr(p); } \
    sc_core::sc_prim_channel* getChannel(void) override { return up()->getChannel(); } \
    void setLogQueue(std::shared_ptr<stringPingPong> q) override { up()->setLogQueue(q); }

template <class UpTDATA, class UpTID, class UpTDEST, class UpTUSER,
          class DownTDATA, class DownTID, class DownTDEST, class DownTUSER, class Copy>
class axi4_stream_in_thunk_adapter : public axi4_stream_in_if<DownTDATA, DownTID, DownTDEST, DownTUSER>
{
    using UpIf = axi4_stream_in_if<UpTDATA, UpTID, UpTDEST, UpTUSER>;
public:
    axi4_stream_in_thunk_adapter(UpIf* upIface, axi4_stream_in<UpTDATA, UpTID, UpTDEST, UpTUSER>* upPort)
      : m_up(upIface), m_up_port(upPort) {}
    void receiveInfo( axi4StreamInfoSt<DownTDATA, DownTID, DownTDEST, DownTUSER>& v ) override
    { axi4StreamInfoSt<UpTDATA, UpTID, UpTDEST, UpTUSER> t; up()->receiveInfo(t); Copy::copyInfo(v, t); }
    void receiveInfoCycle( axi4StreamInfoSt<DownTDATA, DownTID, DownTDEST, DownTUSER>& ) override { noBurst(); }
    uint8_t* getReadPtr( void ) override { noBurst(); return nullptr; }
    uint32_t getReceiveBeatCount( void ) override { noBurst(); return 0; }
    void push_context( uint32_t c ) override { up()->push_context(c); }
    uint32_t get_context( void ) override { return up()->get_context(); }
    bool isActive() override { return up()->isActive(); }
    bool isNotActive() override { return up()->isNotActive(); }
    void setExternalEvent( sc_event* e ) override { up()->setExternalEvent(e); }
    A2C_AXIS_THUNK_FWD_PORTBASE
private:
    static void noBurst() { SC_REPORT_FATAL("axi4_stream_port_thunker", "a thunked axi4_stream port moves single beats"); }
    UpIf* up()
    {
        if (m_up == nullptr) {
            m_up = m_up_port->operator->();
            auto* ch = dynamic_cast<axi4_stream_channel<UpTDATA, UpTID, UpTDEST, UpTUSER>*>( m_up );
            if (ch != nullptr && ch->isMultiCycle()) { noBurst(); }
        }
        return m_up;
    }
    UpIf* m_up;
    axi4_stream_in<UpTDATA, UpTID, UpTDEST, UpTUSER>* m_up_port;
};

template <class UpTDATA, class UpTID, class UpTDEST, class UpTUSER,
          class DownTDATA, class DownTID, class DownTDEST, class DownTUSER, class Copy>
class axi4_stream_out_thunk_adapter : public axi4_stream_out_if<DownTDATA, DownTID, DownTDEST, DownTUSER>
{
    using UpIf = axi4_stream_out_if<UpTDATA, UpTID, UpTDEST, UpTUSER>;
public:
    axi4_stream_out_thunk_adapter(UpIf* upIface, axi4_stream_out<UpTDATA, UpTID, UpTDEST, UpTUSER>* upPort)
      : m_up(upIface), m_up_port(upPort) {}
    void sendInfo( const axi4StreamInfoSt<DownTDATA, DownTID, DownTDEST, DownTUSER>& v, std::optional<std::string> str = std::nullopt ) override
    { axi4StreamInfoSt<UpTDATA, UpTID, UpTDEST, UpTUSER> t; Copy::copyInfo(t, v); up()->sendInfo(t, str); }
    void sendInfo( const axi4StreamInfoSt<DownTDATA, DownTID, DownTDEST, DownTUSER>&, int ) override { noBurst(); }
    void sendInfoCycle( const axi4StreamInfoSt<DownTDATA, DownTID, DownTDEST, DownTUSER>& ) override { noBurst(); }
    uint8_t* getWritePtr( void ) override { noBurst(); return nullptr; }
    A2C_AXIS_THUNK_FWD_PORTBASE
private:
    static void noBurst() { SC_REPORT_FATAL("axi4_stream_port_thunker", "a thunked axi4_stream port moves single beats"); }
    UpIf* up()
    {
        if (m_up == nullptr) {
            m_up = m_up_port->operator->();
            auto* ch = dynamic_cast<axi4_stream_channel<UpTDATA, UpTID, UpTDEST, UpTUSER>*>( m_up );
            if (ch != nullptr && ch->isMultiCycle()) { noBurst(); }
        }
        return m_up;
    }
    UpIf* m_up;
    axi4_stream_out<UpTDATA, UpTID, UpTDEST, UpTUSER>* m_up_port;
};

template <class UpTDATA, class UpTID, class UpTDEST,
          class DownTDATA, class DownTID, class DownTDEST,
          payloadCopy TdataCopy = payloadCopy::packed, payloadCopy TidCopy = payloadCopy::packed, payloadCopy TdestCopy = payloadCopy::packed,
          class UpTUSER = std::monostate, class DownTUSER = std::monostate>
class axi4_stream_port_thunker
{
    using Copy = axi4_stream_thunk_copy<UpTDATA, UpTID, UpTDEST, UpTUSER, DownTDATA, DownTID, DownTDEST, DownTUSER,
                                        TdataCopy, TidCopy, TdestCopy>;
    using InAdapter = axi4_stream_in_thunk_adapter<UpTDATA, UpTID, UpTDEST, UpTUSER, DownTDATA, DownTID, DownTDEST, DownTUSER, Copy>;
    using OutAdapter = axi4_stream_out_thunk_adapter<UpTDATA, UpTID, UpTDEST, UpTUSER, DownTDATA, DownTID, DownTDEST, DownTUSER, Copy>;
public:
    axi4_stream_port_thunker( const char*, axi4_stream_in<UpTDATA, UpTID, UpTDEST, UpTUSER>& upPort,
                              axi4_stream_in<DownTDATA, DownTID, DownTDEST, DownTUSER>& downPort,
                              std::string, channelBackpressure )
      : m_in(nullptr, &upPort), m_out(nullptr, nullptr) { downPort( m_in ); }

    axi4_stream_port_thunker( const char*, axi4_stream_in_if<UpTDATA, UpTID, UpTDEST, UpTUSER>& upInIface,
                              axi4_stream_in<DownTDATA, DownTID, DownTDEST, DownTUSER>& downPort,
                              std::string, channelBackpressure )
      : m_in(&upInIface, nullptr), m_out(nullptr, nullptr) { downPort( m_in ); }

    axi4_stream_port_thunker( const char*, axi4_stream_out_if<UpTDATA, UpTID, UpTDEST, UpTUSER>& upOutIface,
                              axi4_stream_out<DownTDATA, DownTID, DownTDEST, DownTUSER>& downPort,
                              std::string, channelBackpressure )
      : m_in(nullptr, nullptr), m_out(&upOutIface, nullptr) { downPort( m_out ); }

    axi4_stream_port_thunker( const char*, axi4_stream_out<UpTDATA, UpTID, UpTDEST, UpTUSER>& upPort,
                              axi4_stream_out<DownTDATA, DownTID, DownTDEST, DownTUSER>& downPort,
                              std::string, channelBackpressure )
      : m_in(nullptr, nullptr), m_out(nullptr, &upPort) { downPort( m_out ); }

private:
    InAdapter  m_in;
    OutAdapter m_out;
};

#undef A2C_AXIS_THUNK_FWD_PORTBASE

#endif // AXI4_STREAM_PORT_THUNKER_H
