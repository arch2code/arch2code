// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#ifndef AXI4_STREAM_CHANNEL_H
#define AXI4_STREAM_CHANNEL_H

#include "sysc/kernel/sc_dynamic_processes.h"
#include "sysc/communication/sc_communication_ids.h"
#include "sysc/communication/sc_prim_channel.h"
#include "rdy_vld_channel.h"
#include "sysc/kernel/sc_event.h"
#include "sysc/kernel/sc_simcontext.h"
#include "sysc/tracing/sc_trace.h"
#include <typeinfo>
#include <iostream>
#include "portBase.h"
#include "interfaceBase.h"
#include "pingPongBuffer.h"
#include <memory>
#include <vector>
#include <queue>
#include <format>
#include "simpleQueue.h"
#include "axiCommon.h"
#include "optionalPayload.h"

typedef enum { Q_FALSE = 0x00, Q_TRUE = 0xff } axi4StreamByteQual_e;

template <int W>
struct axi4StreamByteQualT
{
    static_assert(W%8==0, "Bit width must be a multiple of 8");

    static constexpr unsigned int _bitWidth = W;
    static constexpr unsigned int _byteWidth = (_bitWidth + 7) / 8;

    axi4StreamByteQualT() : Q{Q_FALSE} {}

    // Provide indexed access to the underlying qualifiers
    inline axi4StreamByteQual_e& operator[](unsigned int i) { return Q[i]; }
    inline const axi4StreamByteQual_e& operator[](unsigned int i) const { return Q[i]; }

    sc_bv<_byteWidth> sc_pack(void) const
    {
        sc_bv<_byteWidth> bv;
        for (unsigned int i = 0; i < _byteWidth; i++) {
            bv[i] = (Q[i] == Q_TRUE) ? 1 : 0;
        }
        return (bv);
    }

    void sc_unpack(const sc_bv<_byteWidth>& bv)
    {
        for (unsigned int i = 0; i < _byteWidth; i++) {
            Q[i] = (bv[i] == 1) ? Q_TRUE : Q_FALSE;
        }
    }

    private:
    axi4StreamByteQual_e Q[_byteWidth];

};

template <typename TDATA, typename TID, typename TDEST, typename TUSER = std::monostate>
struct axi4StreamInfoSt
{

    static constexpr unsigned int tdataWidth = TDATA::_bitWidth;
    static constexpr unsigned int tstrbWidth = TDATA::_bitWidth;
    static constexpr unsigned int tkeepWidth = TDATA::_bitWidth;
    static constexpr unsigned int tidWidth = TID::_bitWidth;
    static constexpr unsigned int tlastWidth = 1;
    static constexpr unsigned int tdestWidth = TDEST::_bitWidth;
    static constexpr unsigned int tuserWidth = optionalPayloadBitWidth<TUSER>();

    static constexpr unsigned int _bitWidth = tdataWidth + tstrbWidth + tkeepWidth + tidWidth + tlastWidth + tdestWidth + tuserWidth;
    static constexpr unsigned int _byteWidth = (_bitWidth + 7)>>3;
    static constexpr unsigned int _packedSize = (_byteWidth + 7)>>3;

    typedef uint64_t _packedSt[_packedSize];

    TDATA tdata;
    axi4StreamByteQualT<tstrbWidth> tstrb;
    axi4StreamByteQualT<tkeepWidth> tkeep;
    TID   tid;
    bool  tlast;
    TDEST tdest;
    // TUSER sideband, qualified by the stream handshake. Declared last so that
    // an empty TUSER occupies tail padding and leaves the offsets of every
    // other member untouched.
    [[no_unique_address]] TUSER tuser;

    axi4StreamInfoSt() {};

    std::string prt(bool all=false) const
    {
        std::stringstream ss;
        ss << std::format("tdata:{} tstrb:{} tkeep:{} tid:{} tlast:{} tdest:{}", tdata.prt(all), tstrb.sc_pack().to_string(), tkeep.sc_pack().to_string(), tid.prt(all), tlast, tdest.prt(all));
        if constexpr (hasOptionalPayload<TUSER>) { ss << std::format(" tuser:{}", tuser.prt(all)); }
        return(ss.str());
    }

    static const char * getValueType(void)
    {
        return( TDATA::getValueType() );
    }

    inline uint64_t getStructValue(void) const
    {
        return( tdata.getStructValue() );
    }

    inline friend ostream& operator << ( ostream& os,  axi4StreamInfoSt<TDATA, TID, TDEST, TUSER> const & v ) {
        os << v.tdata << " " << v.tid << " " << v.tlast << " " << v.tdest;
        if constexpr (hasOptionalPayload<TUSER>) { os << " " << v.tuser; }
        return os;
    }

    inline friend bool operator == ( axi4StreamInfoSt<TDATA, TID, TDEST, TUSER> const & a, axi4StreamInfoSt<TDATA, TID, TDEST, TUSER> const & b ) {
        if constexpr (hasOptionalPayload<TUSER>) {
            if (!(a.tuser == b.tuser)) { return false; }
        }
        return (a.tdata == b.tdata &&
                a.tstrb.sc_pack() == b.tstrb.sc_pack() &&
                a.tkeep.sc_pack() == b.tkeep.sc_pack() &&
                a.tid == b.tid &&
                a.tlast == b.tlast &&
                a.tdest == b.tdest);
    }

};

// sendInfo( T )
//          -------> receiveInfo( &T )


template <class TDATA, class TID, class TDEST, class TUSER = std::monostate>
class axi4_stream_in_if
: virtual public sc_interface, virtual public portBase
{
public:

    // receiver interfaces
    virtual void receiveInfo( axi4StreamInfoSt<TDATA, TID, TDEST, TUSER>& ) = 0;
    // One beat of a burst. On a multicycle channel the channel stops the run
    // when tlast is not 1 on the burst's last beat and 0 on the others.
    virtual void receiveInfoCycle( axi4StreamInfoSt<TDATA, TID, TDEST, TUSER>& ) = 0;
    virtual uint8_t * getReadPtr( void ) = 0;
    virtual uint32_t getReceiveBeatCount( void ) = 0;
    // A burst's beat count (api_list_size) or tracker tag (api_list_tracker),
    // queued before the burst arrives, and the one the last burst came with.
    virtual void push_context( uint32_t context ) = 0;
    virtual uint32_t get_context( void ) = 0;
    virtual bool isActive() = 0;
    virtual bool isNotActive() = 0;
    virtual void setExternalEvent( sc_event *event ) = 0;

protected:
    // constructor
    axi4_stream_in_if()
        {}

private:
    // disabled
    axi4_stream_in_if( const axi4_stream_in_if<TDATA, TID, TDEST, TUSER>& );
    axi4_stream_in_if<TDATA, TID, TDEST, TUSER>& operator = ( const axi4_stream_in_if<TDATA, TID, TDEST, TUSER>& );
};


template <class TDATA, class TID, class TDEST, class TUSER = std::monostate>
class axi4_stream_out_if
: virtual public sc_interface, virtual public portBase
{
public:
    // sender interfaces
    virtual void sendInfo( const axi4StreamInfoSt<TDATA, TID, TDEST, TUSER>&, std::optional<std::string> str=std::nullopt ) = 0;
    // A burst of the given beat count (api_list_size) or tracker tag
    // (api_list_tracker).
    virtual void sendInfo( const axi4StreamInfoSt<TDATA, TID, TDEST, TUSER>&, int context ) = 0;
    virtual void sendInfoCycle( const axi4StreamInfoSt<TDATA, TID, TDEST, TUSER>& ) = 0;
    virtual uint8_t * getWritePtr( void ) = 0;

protected:
    // constructor
    axi4_stream_out_if()
        {}

private:
    // disabled
    axi4_stream_out_if( const axi4_stream_out_if<TDATA, TID, TDEST, TUSER>& );
    axi4_stream_out_if<TDATA, TID, TDEST, TUSER>& operator = ( const axi4_stream_out_if<TDATA, TID, TDEST, TUSER>& );
};

class axi4_stream_transaction_counter {
public:
    inline static uint64_t transactionNo{0};
};

template <class TDATA, class TID, class TDEST, class TUSER = std::monostate>
class axi4_stream_channel
: public axi4_stream_in_if<TDATA, TID, TDEST, TUSER>,
  public axi4_stream_out_if<TDATA, TID, TDEST, TUSER>,
  public sc_prim_channel,
  public axi4_stream_transaction_counter
{
public:
    // constructor const char * module, std::string block
    explicit axi4_stream_channel( const char* name_, std::string block_, channelBackpressure backpressure_, INTERFACE_AUTO_MODE autoMode=INTERFACE_AUTO_OFF)
      : sc_prim_channel( name_ ),
        m_tx_channel((std::string(name_) + "tx").c_str(), block_, backpressure_),
        m_tx_out((std::string(name_) + "txOut").c_str()),
        m_tx_in((std::string(name_) + "txIn").c_str()),
        m_reader(nullptr),
        m_writer(nullptr),
        m_logQueue(std::make_shared<stringPingPong>())
        {
            m_tx_in( m_tx_channel );
            m_tx_out( m_tx_channel );
            m_tx_channel.setLogQueue(m_logQueue);
        }

    // A multicycle channel carries each packet as one burst. maxTransferSize
    // counts beats, as on AXI. On api_list_size a cycle-based sender's TLAST
    // ends each burst, and the beats up to it give its size, so the reader
    // queues no sizes.
    explicit axi4_stream_channel( const char* name_, std::string block_, channelBackpressure backpressure_, std::string multiCycleType_, int pingpong_size_, std::string trackerName_, INTERFACE_AUTO_MODE autoMode=INTERFACE_AUTO_OFF)
        : sc_prim_channel( name_ ),
        m_tx_channel((std::string(name_) + "tx").c_str(), block_, backpressure_, multiCycleType_, pingpong_size_ * sizeof(infoT), trackerName_),
        m_tx_out((std::string(name_) + "txOut").c_str()),
        m_tx_in((std::string(name_) + "txIn").c_str()),
        m_reader(nullptr),
        m_writer(nullptr),
        m_logQueue(std::make_shared<stringPingPong>()),
        m_context_is_tag(multiCycleType_ == "api_list_tracker"),
        m_list_size(multiCycleType_ == "api_list_size"),
        m_max_beats(uint32_t(pingpong_size_)),
        m_fixed_beats(multiCycleType_ == "fixed_size" ? uint32_t(pingpong_size_) : 0)
        {
            m_tx_in( m_tx_channel );
            m_tx_out( m_tx_channel );
            if (m_tx_channel.getTracker() == nullptr) {
                m_tx_channel.setLogQueue(m_logQueue);
            }
        }

    // destructor
    virtual ~axi4_stream_channel() { }

    void end_of_simulation() override
    {
        Q_ASSERT_NODUMP(m_packet_api_used || m_last_packet_beats <= 1, unreadPacketMessage("last"));
    }

    // out interface
    virtual void sendInfo(const axi4StreamInfoSt<TDATA, TID, TDEST, TUSER>&, std::optional<std::string> str ) override;
    virtual void sendInfo(const axi4StreamInfoSt<TDATA, TID, TDEST, TUSER>& info_, int context ) override
    {
        Q_ASSERT(isMultiCycle(), "sendInfo(info, context) needs a multicycle axi4_stream channel; use sendInfo(info)");
        if (!m_context_is_tag) {
            takeWrittenPacket();
        }
        m_tx_out->write(info_, toChannelContext(context));
    }
    virtual void sendInfoCycle( const axi4StreamInfoSt<TDATA, TID, TDEST, TUSER>& info_ ) override;
    virtual uint8_t * getWritePtr( void ) override
    {
        m_write_ptr_taken = true;
        return m_tx_out->getWritePtr();
    }
    // True while the channel keeps a burst buffer: it has multiCycleMode and
    // at least one end is transactional.
    bool isMultiCycle() const { return m_tx_channel.isMultiCycle(); }
    // True when TLAST from a cycle-based sender ends each burst.
    bool burstEndsAtTlast() const { return m_list_size && isMultiCycle(); }
    // The beats of every burst on fixed_size, else 0.
    uint32_t fixedBurstBeats() const { return isMultiCycle() ? m_fixed_beats : 0; }
    // Drops the beats a cycle-based sender has put in an api_list_size burst
    // with no TLAST yet. A src BFM calls it when reset asserts.
    void dropCycleBeats() { m_cycle_beats = 0; }

    // in interface
    virtual void receiveInfo( axi4StreamInfoSt<TDATA, TID, TDEST, TUSER>& ) override;
    virtual void receiveInfoCycle( axi4StreamInfoSt<TDATA, TID, TDEST, TUSER>& info_ ) override
    {
        m_tx_in->readClocked(info_);
        if (isMultiCycle()) {
            const bool last = m_tx_in->getReadCycle() == 0;
            Q_ASSERT(info_.tlast == last, std::format("the writer set TLAST {} on {} beat of a burst; TLAST must be 1 on "
                                                      "the last beat and 0 on the others", int(info_.tlast),
                                                      last ? "the last" : "a middle"));
        }
    }
    virtual uint8_t * getReadPtr( void ) override
    {
        m_packet_api_used = true;
        return m_tx_in->getReadPtr();
    }
    virtual uint32_t getReceiveBeatCount( void ) override
    {
        m_packet_api_used = true;
        return m_tx_channel.getReadBufferSize() / sizeof(infoT);
    }
    virtual void push_context( uint32_t context ) override
    {
        m_packet_api_used = true;
        Q_ASSERT(isMultiCycle(), "push_context() needs a multicycle axi4_stream channel");
        Q_ASSERT(m_fixed_beats == 0, "push_context() on a fixed_size axi4_stream channel; every burst has maxTransferSize beats");
        m_tx_in->push_context(toChannelContext(context));
    }
    virtual uint32_t get_context( void ) override
    {
        m_packet_api_used = true;
        const uint32_t context = m_tx_in->get_context();
        return m_context_is_tag ? context : context / sizeof(infoT);
    }
    virtual void setCycleTransaction(portType type_) override
    {
        // A late call fails the run and leaves the buffer as it is.
        if (!cycleTransactionDeclOpen()) {
            Q_ASSERT(false, cycleTransactionLateMsg(type_));
            return;
        }
        m_tx_channel.setCycleTransaction(type_);
    }
    virtual bool isActive() override { return m_tx_in->isActive(); }
    virtual bool isNotActive() override { return m_tx_in->isNotActive(); }
    virtual void setExternalEvent( sc_event *event ) override { m_tx_in->setExternalEvent(event); }

    void setMultiDriver(std::string name_, std::function<std::string(const uint64_t &value)> prt = nullptr) override
    {
        Q_ASSERT(false, std::format("multiple drivers on {} axiWr interface is invalid", name_ ));
    }
    std::shared_ptr<trackerBase> getTracker(void) override { return (m_tx_in->getTracker());}
    virtual void setTeeBusy(bool busy) override { m_tx_in->setTeeBusy(busy); }
    virtual void setTandem(void) override { m_tx_channel.setTandem(); }
    virtual void setLogging(verbosity_e verbosity) override { m_tx_channel.setLogging(verbosity); }
    virtual void setTimed(int nsec, timedDelayMode mode) override { m_tx_channel.setTimed(nsec, mode); }
    virtual sc_prim_channel* getChannel(void) override { return this; }

protected:
    using infoT = axi4StreamInfoSt<TDATA, TID, TDEST, TUSER>;
    rdy_vld_channel<axi4StreamInfoSt<TDATA, TID, TDEST, TUSER>> m_tx_channel;
public: // make these public for the tees/verif
    rdy_vld_out <axi4StreamInfoSt<TDATA, TID, TDEST, TUSER>> m_tx_out;
    rdy_vld_in <axi4StreamInfoSt<TDATA, TID, TDEST, TUSER>> m_tx_in;

protected:
    sc_port_base* m_reader; // used for static design rule checking
    sc_port_base* m_writer; // used for static design rule checking

private:
    // disabled
    axi4_stream_channel( const axi4_stream_channel<TDATA, TID, TDEST, TUSER>& );
    axi4_stream_channel& operator = ( const axi4_stream_channel<TDATA, TID, TDEST, TUSER>& );
    std::shared_ptr<stringPingPong> m_logQueue;
    // The beat channel takes a burst's size in bytes, or a tracker tag.
    bool m_context_is_tag = false;
    bool m_list_size = false;
    uint32_t m_max_beats = 0;
    uint32_t m_fixed_beats = 0;
    // Beats a cycle-based sender has put in the current api_list_size burst.
    uint32_t m_cycle_beats = 0;
    // Whether the sender called getWritePtr() since its last packet. On the
    // receive side, whether the receiver has ever called a packet call that
    // a receiver written for one beat per call never makes, and the beat
    // count of the last packet receiveInfo() took.
    bool m_write_ptr_taken = false;
    bool m_packet_api_used = false;
    uint32_t m_last_packet_beats = 0;
    uint32_t toChannelContext( uint32_t context ) const { return m_context_is_tag ? context : context * sizeof(infoT); }
    void takeWrittenPacket()
    {
        Q_ASSERT(m_write_ptr_taken, "on a channel with multiCycleMode, sendInfo() sends one whole packet from the "
                 "getWritePtr() buffer, and getWritePtr() was not called since the last packet, so the packet would "
                 "carry stale beats. Fill getWritePtr() with each packet and send it with one sendInfo(); or call "
                 "setCycleTransaction(PORTTYPE_OUT) and send one beat at a time with sendInfoCycle(), TLAST on the "
                 "last; or remove multiCycleMode from the interface to move one beat per sendInfo()");
        m_write_ptr_taken = false;
    }
    std::string unreadPacketMessage( const char *which ) const
    {
        return std::format("on a channel with multiCycleMode, receiveInfo() receives one whole packet and gives its "
                           "first beat. The {} packet had {} beats, and the receiver never called getReadPtr(), "
                           "getReceiveBeatCount(), get_context() or push_context(), so it lost every beat after the "
                           "first. Read each packet's beats through getReadPtr() and getReceiveBeatCount(), or on "
                           "api_list_tracker from the tracker tag; or call setCycleTransaction(PORTTYPE_IN) and read "
                           "one beat at a time with receiveInfoCycle(); or remove multiCycleMode from the interface "
                           "to move one beat per receiveInfo()", which, m_last_packet_beats);
    }
};

// blocking transactional read
template <class TDATA, class TID, class TDEST, class TUSER>
inline void axi4_stream_channel<TDATA, TID, TDEST, TUSER>::receiveInfo( axi4StreamInfoSt<TDATA, TID, TDEST, TUSER> &info_ )
{
    if (!isMultiCycle()) {
        m_tx_in->read(info_);
        return;
    }
    Q_ASSERT(m_packet_api_used || m_last_packet_beats <= 1, unreadPacketMessage("previous"));
    m_tx_in->read(info_);
    m_last_packet_beats = m_context_is_tag
        ? uint32_t((m_tx_in->getTracker()->getLen(m_tx_in->get_context()) + sizeof(infoT) - 1) / sizeof(infoT))
        : m_tx_channel.getReadBufferSize() / sizeof(infoT);
}

// One beat from a cycle-based sender. On api_list_size the beats collect in
// the write buffer and the TLAST beat writes them as one burst of their
// count; otherwise the channel's burst size ends the burst.
template <class TDATA, class TID, class TDEST, class TUSER>
inline void axi4_stream_channel<TDATA, TID, TDEST, TUSER>::sendInfoCycle(const axi4StreamInfoSt<TDATA, TID, TDEST, TUSER> &info_)
{
    if (!burstEndsAtTlast()) {
        m_tx_out->writeClocked(info_);
        return;
    }
    Q_ASSERT(m_cycle_beats < m_max_beats, std::format("a packet has more than maxTransferSize {} beats with no TLAST",
                                                      m_max_beats));
    memcpy(m_tx_out->getWritePtr() + m_cycle_beats * sizeof(infoT), &info_, sizeof(infoT));
    m_cycle_beats++;
    wait(SC_ZERO_TIME); // one beat per delta, as writeClocked()
    if (info_.tlast) {
        const uint32_t beats = m_cycle_beats;
        m_cycle_beats = 0;
        infoT first;
        memcpy(&first, m_tx_out->getWritePtr(), sizeof(infoT));
        m_tx_out->write(first, int(beats * sizeof(infoT)));
    }
}

// blocking transactional write
template <class TDATA, class TID, class TDEST, class TUSER>
inline void axi4_stream_channel<TDATA, TID, TDEST, TUSER>::sendInfo(const axi4StreamInfoSt<TDATA, TID, TDEST, TUSER> &info_, std::optional<std::string> str )
{
    if (isMultiCycle()) {
        Q_ASSERT(!m_context_is_tag, "on an api_list_tracker channel, sendInfo(info) has no tracker tag for the packet. "
                 "Send each whole packet with sendInfo(first, tag) from the tag's tracker buffer; or call "
                 "setCycleTransaction(PORTTYPE_OUT) and send one beat at a time with sendInfoCycle(), TLAST on the "
                 "last; or remove multiCycleMode from the interface to move one beat per sendInfo()");
        takeWrittenPacket();
    }
    m_tx_out->write(info_);
}

template <class TDATA, class TID, class TDEST, class TUSER = std::monostate>
using axi4_stream_out = sc_port<axi4_stream_out_if<TDATA, TID, TDEST, TUSER> >;
template <class TDATA, class TID, class TDEST, class TUSER = std::monostate>
using axi4_stream_in = sc_port<axi4_stream_in_if<TDATA, TID, TDEST, TUSER> >;

#endif // AXI4_STREAM_CHANNEL_H
