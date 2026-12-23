// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#ifndef AXI4_STREAM_PORT_THUNKER_H
#define AXI4_STREAM_PORT_THUNKER_H

#include "axi4_stream_channel.h"
#include "bitTwiddling.h"
#include "thunkRelayAdapter.h"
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
// axi4_stream_if.yaml lists three required struct parameters (tdata_t, tid_t,
// tdest_t) and one optional (tuser_t). Template argument order matches the
// generator (pysrc/intf_gen_utils.py _thunker_member_type): up-required,
// down-required, one payloadCopy mode per required pair, up-optional (tuser_t),
// down-optional (tuser_t); an unbound tuser_t is left to its std::monostate
// default. tstrb_t and tkeep_t are hdlparams rather than struct parameters and
// carry no mode of their own.
//
// The child port binds to an adapter that implements the child's interface
// type and forwards every call to the parent-side interface, converting the
// envelope with copyInfo(). Up is the parent side whichever way data flows.
// An up side given as an unbound parent port is resolved on first use, once
// elaboration has bound it. The adapter moves single beats: a parent channel
// with multiCycleMode stops the run as soon as the adapter reaches it. The
// burst calls (getReadPtr, getWritePtr, getReceiveBeatCount and the
// sendInfo() context overload) stop it when called; receiveInfoCycle and
// sendInfoCycle move one beat each. A BFM bound to the child port switches
// the adapter to relay mode (thunkRelayAdapter.h) through a single-beat
// channel of the child's type.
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

// A channel with multiCycleMode keeps isMultiCycle() until both of its ends go
// cycle-based, and the adapter's end makes only single-beat calls.
template <class UpIf, class TDATA, class TID, class TDEST, class TUSER>
void axi4StreamThunkCheckSingle( UpIf* up, const std::string& ctx )
{
    auto* ch = dynamic_cast<axi4_stream_channel<TDATA, TID, TDEST, TUSER>*>( up );
    Q_ASSERT_CTX( ch == nullptr || !ch->isMultiCycle(), ctx,
                  "axi4_stream thunker does not support a multicycle channel (multiCycleMode); it moves single beats" );
}

// Relay mode starts when a BFM asks for the channel.
template <class UpIf, class UpTDATA, class UpTID, class UpTDEST, class UpTUSER, class Own>
class axi4_stream_thunk_relay : public thunkRelay<UpIf, Own>
{
public:
    axi4_stream_thunk_relay( UpIf* upIface, sc_core::sc_port<UpIf>* upPort, Own* own, std::string ctx )
      : thunkRelay<UpIf, Own>( upIface, upPort, own ), m_ctx( ctx )
    {
        if (upIface != nullptr) {
            axi4StreamThunkCheckSingle<UpIf, UpTDATA, UpTID, UpTDEST, UpTUSER>( upIface, m_ctx );
        }
    }

protected:
    void resolved() override { axi4StreamThunkCheckSingle<UpIf, UpTDATA, UpTID, UpTDEST, UpTUSER>( this->m_up, m_ctx ); }
    static void noBurst() { SC_REPORT_FATAL("axi4_stream_port_thunker", "a thunked axi4_stream port moves single beats"); }

private:
    std::string m_ctx;
};

#define A2C_AXIS_THUNK_FWD_PORTBASE \
    void setMultiDriver(std::string n, std::function<std::string(const uint64_t&)> prt = nullptr) override { this->target()->setMultiDriver(n, prt); } \
    std::shared_ptr<trackerBase> getTracker(void) override { return this->target()->getTracker(); } \
    void setTeeBusy(bool b) override { this->target()->setTeeBusy(b); } \
    void setTandem(void) override { this->target()->setTandem(); } \
    void setLogging(verbosity_e v) override { this->target()->setLogging(v); } \
    void setTimed(int nsec, timedDelayMode mode) override { this->target()->setTimed(nsec, mode); } \
    void setCycleTransaction(portType t) override { this->target()->setCycleTransaction(t); } \
    void setTimedDelayPtr(std::shared_ptr<timedDelayBase> p) override { this->target()->setTimedDelayPtr(p); } \
    sc_core::sc_prim_channel* getChannel(void) override { return this->target()->getChannel(); } \
    void setLogQueue(std::shared_ptr<stringPingPong> q) override { this->target()->setLogQueue(q); }

template <class UpTDATA, class UpTID, class UpTDEST, class UpTUSER,
          class DownTDATA, class DownTID, class DownTDEST, class DownTUSER, class Copy>
class axi4_stream_in_thunk_adapter
  : public axi4_stream_in_if<DownTDATA, DownTID, DownTDEST, DownTUSER>,
    public axi4_stream_thunk_relay<axi4_stream_in_if<UpTDATA, UpTID, UpTDEST, UpTUSER>, UpTDATA, UpTID, UpTDEST, UpTUSER,
                                   axi4_stream_channel<DownTDATA, DownTID, DownTDEST, DownTUSER>>
{
    using UpIf = axi4_stream_in_if<UpTDATA, UpTID, UpTDEST, UpTUSER>;
    using Own = axi4_stream_channel<DownTDATA, DownTID, DownTDEST, DownTUSER>;
    using base = axi4_stream_thunk_relay<UpIf, UpTDATA, UpTID, UpTDEST, UpTUSER, Own>;
    using UpInfo = axi4StreamInfoSt<UpTDATA, UpTID, UpTDEST, UpTUSER>;
    using DownInfo = axi4StreamInfoSt<DownTDATA, DownTID, DownTDEST, DownTUSER>;
    using base::m_up;
    using base::m_own;
    using base::relaying;
    using base::noBurst;
public:
    using base::base;
    void receiveInfo( DownInfo& v ) override { if (relaying()) { m_own->receiveInfo(v); } else { UpInfo t; m_up->receiveInfo(t); Copy::copyInfo(v, t); } }
    void receiveInfoCycle( DownInfo& v ) override { if (relaying()) { m_own->receiveInfoCycle(v); } else { UpInfo t; m_up->receiveInfoCycle(t); Copy::copyInfo(v, t); } }
    uint8_t* getReadPtr( void ) override { noBurst(); return nullptr; }
    uint32_t getReceiveBeatCount( void ) override { noBurst(); return 0; }
    void push_context( uint32_t c ) override { if (relaying()) { m_own->push_context(c); } else { m_up->push_context(c); } }
    uint32_t get_context( void ) override { return relaying() ? m_own->get_context() : m_up->get_context(); }
    bool isActive() override { return relaying() ? m_own->isActive() : m_up->isActive(); }
    bool isNotActive() override { return relaying() ? m_own->isNotActive() : m_up->isNotActive(); }
    void setExternalEvent( sc_event* e ) override { if (relaying()) { m_own->setExternalEvent(e); } else { m_up->setExternalEvent(e); } }
    A2C_AXIS_THUNK_FWD_PORTBASE
private:
    // The channel's sendInfo() override has no default for its optional argument.
    void relay() override { for (;;) { UpInfo in; DownInfo out; m_up->receiveInfo(in); Copy::copyInfo(out, in); m_own->sendInfo(out, std::nullopt); } }
};

template <class UpTDATA, class UpTID, class UpTDEST, class UpTUSER,
          class DownTDATA, class DownTID, class DownTDEST, class DownTUSER, class Copy>
class axi4_stream_out_thunk_adapter
  : public axi4_stream_out_if<DownTDATA, DownTID, DownTDEST, DownTUSER>,
    public axi4_stream_thunk_relay<axi4_stream_out_if<UpTDATA, UpTID, UpTDEST, UpTUSER>, UpTDATA, UpTID, UpTDEST, UpTUSER,
                                   axi4_stream_channel<DownTDATA, DownTID, DownTDEST, DownTUSER>>
{
    using UpIf = axi4_stream_out_if<UpTDATA, UpTID, UpTDEST, UpTUSER>;
    using Own = axi4_stream_channel<DownTDATA, DownTID, DownTDEST, DownTUSER>;
    using base = axi4_stream_thunk_relay<UpIf, UpTDATA, UpTID, UpTDEST, UpTUSER, Own>;
    using UpInfo = axi4StreamInfoSt<UpTDATA, UpTID, UpTDEST, UpTUSER>;
    using DownInfo = axi4StreamInfoSt<DownTDATA, DownTID, DownTDEST, DownTUSER>;
    using base::m_up;
    using base::m_own;
    using base::relaying;
    using base::noBurst;
public:
    using base::base;
    void sendInfo( const DownInfo& v, std::optional<std::string> str = std::nullopt ) override
    { if (relaying()) { m_own->sendInfo(v, str); } else { UpInfo t; Copy::copyInfo(t, v); m_up->sendInfo(t, str); } }
    void sendInfo( const DownInfo&, int ) override { noBurst(); }
    void sendInfoCycle( const DownInfo& v ) override { if (relaying()) { m_own->sendInfoCycle(v); } else { UpInfo t; Copy::copyInfo(t, v); m_up->sendInfoCycle(t); } }
    uint8_t* getWritePtr( void ) override { noBurst(); return nullptr; }
    A2C_AXIS_THUNK_FWD_PORTBASE
private:
    void relay() override { for (;;) { DownInfo in; UpInfo out; m_own->receiveInfo(in); Copy::copyInfo(out, in); m_up->sendInfo(out, std::nullopt); } }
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
    axi4_stream_port_thunker( const char* name_, axi4_stream_in<UpTDATA, UpTID, UpTDEST, UpTUSER>& upPort,
                              axi4_stream_in<DownTDATA, DownTID, DownTDEST, DownTUSER>& downPort,
                              std::string block_, channelBackpressure backpressure_ )
      : m_own(ownName(name_).c_str(), block_, backpressure_),
        m_in(nullptr, &upPort, &m_own, hierName(name_)), m_out(nullptr, nullptr, &m_own, "") { downPort( m_in ); }

    axi4_stream_port_thunker( const char* name_, axi4_stream_in_if<UpTDATA, UpTID, UpTDEST, UpTUSER>& upInIface,
                              axi4_stream_in<DownTDATA, DownTID, DownTDEST, DownTUSER>& downPort,
                              std::string block_, channelBackpressure backpressure_ )
      : m_own(ownName(name_).c_str(), block_, backpressure_),
        m_in(&upInIface, nullptr, &m_own, hierName(name_)), m_out(nullptr, nullptr, &m_own, "") { downPort( m_in ); }

    axi4_stream_port_thunker( const char* name_, axi4_stream_out_if<UpTDATA, UpTID, UpTDEST, UpTUSER>& upOutIface,
                              axi4_stream_out<DownTDATA, DownTID, DownTDEST, DownTUSER>& downPort,
                              std::string block_, channelBackpressure backpressure_ )
      : m_own(ownName(name_).c_str(), block_, backpressure_),
        m_in(nullptr, nullptr, &m_own, ""), m_out(&upOutIface, nullptr, &m_own, hierName(name_)) { downPort( m_out ); }

    axi4_stream_port_thunker( const char* name_, axi4_stream_out<UpTDATA, UpTID, UpTDEST, UpTUSER>& upPort,
                              axi4_stream_out<DownTDATA, DownTID, DownTDEST, DownTUSER>& downPort,
                              std::string block_, channelBackpressure backpressure_ )
      : m_own(ownName(name_).c_str(), block_, backpressure_),
        m_in(nullptr, nullptr, &m_own, ""), m_out(nullptr, &upPort, &m_own, hierName(name_)) { downPort( m_out ); }

private:
    static std::string ownName( const char* name_ ) { return std::string( name_ ) + "_ch"; }
    static std::string hierName( const char* name_ )
    {
        sc_core::sc_object* parent = sc_core::sc_get_current_object();
        return parent != nullptr ? std::string( parent->name() ) + "." + name_ : std::string( name_ );
    }
    axi4_stream_channel<DownTDATA, DownTID, DownTDEST, DownTUSER> m_own;
    InAdapter  m_in;
    OutAdapter m_out;
};

#undef A2C_AXIS_THUNK_FWD_PORTBASE

#endif // AXI4_STREAM_PORT_THUNKER_H