// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#ifndef EXTERNAL_REG_PORT_THUNKER_H
#define EXTERNAL_REG_PORT_THUNKER_H

#include "bitTwiddling.h"
#include "external_reg_channel.h"
#include <functional>
#include <string>

// external_reg_port_thunker
//
// Bridges an external_reg port carrying DownT to a parent-side external_reg
// interface carrying UpT, when the two payloads are per-field _bitWidth
// equivalent but differ in nested _packedSt width. The child port binds to an
// adapter that implements external_reg_in_if<DownT> or external_reg_out_if<DownT>
// and forwards every call to the parent side, converting each value with
// copyPayload<DataCopy>() in the direction it travels. A command, its
// completion, the read-back and the mirror all use the parent channel, so a
// firmware write through a thunker completes when the owner returns to read(),
// as on a direct connection.
//
// When the child is the register owner (the in shapes) the adapter also keeps
// the owner's own copy of the mirror, in DownT. The owner's readNonBlocking()
// and wait_mirror() see only its own publications, unconverted; before the
// first one, readNonBlocking() returns the parent's mirror.
//
// Up is the parent side and Down the child side. The parent end is either a
// bound channel interface, or an unbound parent port resolved on first use,
// once elaboration has bound it. The child port type (external_reg_in or
// external_reg_out) selects the constructor, so the generator emits the same
// call for both directions.
template <class UpT, class DownT, payloadCopy DataCopy>
struct external_reg_thunk_copy
{
    static_assert( DataCopy != payloadCopy::direct || sizeof(DownT) == sizeof(UpT), "external_reg data_t direct copy requires equal payload size" );
    static UpT toUp( const DownT& in ) { UpT out; copyPayload<DataCopy>( out, in ); return out; }
    static DownT toDown( const UpT& in ) { DownT out; copyPayload<DataCopy>( out, in ); return out; }
};

template <class UpT, class DownT, payloadCopy DataCopy>
class external_reg_in_thunk_adapter : public external_reg_in_if<DownT>
{
    using cp = external_reg_thunk_copy<UpT, DownT, DataCopy>;
public:
    external_reg_in_thunk_adapter(external_reg_in_if<UpT>* upIface, external_reg_in<UpT>* upPort)
      : m_up(upIface), m_up_port(upPort) {}

    void read( DownT& v ) override { UpT t; up()->read(t); v = cp::toDown(t); }
    void readNonBlocking( DownT& v ) override { v = readNonBlocking(); }
    DownT readNonBlocking() override { return m_mirror_valid ? m_mirror : cp::toDown(up()->readNonBlocking()); }
    void setExternalEvent( sc_event* e ) override { up()->setExternalEvent(e); }
    void write( const DownT& v ) override { up()->write(cp::toUp(v)); }
    void reg_write( const DownT& v ) override { publish(v); up()->reg_write(cp::toUp(v)); }
    void reg_write_cmd( const DownT& v ) override { up()->reg_write_cmd(cp::toUp(v)); }
    void update_mirror( const DownT& v ) override
    {
        if (m_mirror_valid && m_mirror == v) {
            return;
        }
        publish(v);
        up()->update_mirror(cp::toUp(v));
    }
    void wait_mirror(void) override { sc_core::wait(m_mirror_event); }
    void setCommandHook( std::function<void(const DownT&)> hook ) override
    {
        if (!hook) {
            up()->setCommandHook(nullptr);
            return;
        }
        up()->setCommandHook([hook](const UpT& t) { hook(cp::toDown(t)); });
    }
    void complete_cmd(void) override { up()->complete_cmd(); }
    void setMultiDriver(std::string n, std::function<std::string(const uint64_t&)> prt = nullptr) override { up()->setMultiDriver(n, prt); }
    std::shared_ptr<trackerBase> getTracker(void) override { return up()->getTracker(); }
    void setTeeBusy(bool b) override { up()->setTeeBusy(b); }
    void setTandem(void) override { up()->setTandem(); }
    void setLogging(verbosity_e v) override { up()->setLogging(v); }
    void setTimed(int nsec, timedDelayMode mode) override { up()->setTimed(nsec, mode); }
    void setCycleTransaction(portType t) override { up()->setCycleTransaction(t); }
    void setTimedDelayPtr(std::shared_ptr<timedDelayBase> p) override { up()->setTimedDelayPtr(p); }
    sc_core::sc_prim_channel* getChannel(void) override { return up()->getChannel(); }
    void setLogQueue(std::shared_ptr<stringPingPong> q) override { up()->setLogQueue(q); }
    const sc_event& default_event() const override { return const_cast<external_reg_in_thunk_adapter*>(this)->up()->default_event(); }

private:
    void publish( const DownT& v )
    {
        const bool changed = !m_mirror_valid || !(m_mirror == v);
        m_mirror = v;
        m_mirror_valid = true;
        if (changed) {
            m_mirror_event.notify(sc_core::SC_ZERO_TIME);
        }
    }
    external_reg_in_if<UpT>* up()
    {
        if (m_up == nullptr) {
            m_up = m_up_port->operator->();
        }
        return m_up;
    }
    external_reg_in_if<UpT>* m_up;
    external_reg_in<UpT>* m_up_port;
    DownT m_mirror{};
    bool m_mirror_valid = false;
    sc_core::sc_event m_mirror_event;
};

template <class UpT, class DownT, payloadCopy DataCopy>
class external_reg_out_thunk_adapter : public external_reg_out_if<DownT>
{
    using cp = external_reg_thunk_copy<UpT, DownT, DataCopy>;
public:
    external_reg_out_thunk_adapter(external_reg_out_if<UpT>* upIface, external_reg_out<UpT>* upPort)
      : m_up(upIface), m_up_port(upPort) {}

    void reg_read( DownT& v ) override { UpT t; up()->reg_read(t); v = cp::toDown(t); }
    DownT reg_read() override { DownT v; reg_read(v); return v; }
    void readNonBlocking( DownT& v ) override { v = readNonBlocking(); }
    DownT readNonBlocking() override { return cp::toDown(up()->readNonBlocking()); }
    void write( const DownT& v ) override { up()->write(cp::toUp(v)); }
    void reg_write_cmd( const DownT& v ) override { up()->reg_write_cmd(cp::toUp(v)); }
    void post_cmd( const DownT& v ) override { up()->post_cmd(cp::toUp(v)); }
    void wait_mirror(void) override { up()->wait_mirror(); }
    void setMirrorHook( std::function<void(const DownT&)> hook ) override
    {
        if (!hook) {
            up()->setMirrorHook(nullptr);
            return;
        }
        up()->setMirrorHook([hook](const UpT& t) { hook(cp::toDown(t)); });
    }
    void setDoneHook( std::function<void(void)> hook ) override { up()->setDoneHook(std::move(hook)); }
    void setMultiDriver(std::string n, std::function<std::string(const uint64_t&)> prt = nullptr) override { up()->setMultiDriver(n, prt); }
    std::shared_ptr<trackerBase> getTracker(void) override { return up()->getTracker(); }
    void setTeeBusy(bool b) override { up()->setTeeBusy(b); }
    void setTandem(void) override { up()->setTandem(); }
    void setLogging(verbosity_e v) override { up()->setLogging(v); }
    void setTimed(int nsec, timedDelayMode mode) override { up()->setTimed(nsec, mode); }
    void setCycleTransaction(portType t) override { up()->setCycleTransaction(t); }
    void setTimedDelayPtr(std::shared_ptr<timedDelayBase> p) override { up()->setTimedDelayPtr(p); }
    sc_core::sc_prim_channel* getChannel(void) override { return up()->getChannel(); }
    void setLogQueue(std::shared_ptr<stringPingPong> q) override { up()->setLogQueue(q); }
    const sc_event& default_event() const override { return const_cast<external_reg_out_thunk_adapter*>(this)->up()->default_event(); }

private:
    external_reg_out_if<UpT>* up()
    {
        if (m_up == nullptr) {
            m_up = m_up_port->operator->();
        }
        return m_up;
    }
    external_reg_out_if<UpT>* m_up;
    external_reg_out<UpT>* m_up_port;
};

template <class UpT, class DownT, payloadCopy DataCopy = payloadCopy::packed>
class external_reg_port_thunker
{
public:
    // connectionMap shape: parent port reference.
    external_reg_port_thunker( const char*, external_reg_in<UpT>& upPort, external_reg_in<DownT>& downPort, std::string )
      : m_in(nullptr, &upPort), m_out(nullptr, nullptr)
    {
        downPort( m_in );
    }

    // connections shape: parent-side channel bound by its interface base.
    external_reg_port_thunker( const char*, external_reg_in_if<UpT>& upInIface, external_reg_in<DownT>& downPort, std::string )
      : m_in(&upInIface, nullptr), m_out(nullptr, nullptr)
    {
        downPort( m_in );
    }

    // producer (out) shape: the child is the register driver and drives the
    // parent-side channel's external_reg_out_if<UpT>.
    external_reg_port_thunker( const char*, external_reg_out_if<UpT>& upOutIface, external_reg_out<DownT>& downPort, std::string )
      : m_in(nullptr, nullptr), m_out(&upOutIface, nullptr)
    {
        downPort( m_out );
    }

    // producer (out) port shape: the up side is an unbound parent OUT port.
    external_reg_port_thunker( const char*, external_reg_out<UpT>& upPort, external_reg_out<DownT>& downPort, std::string )
      : m_in(nullptr, nullptr), m_out(nullptr, &upPort)
    {
        downPort( m_out );
    }

private:
    external_reg_in_thunk_adapter<UpT, DownT, DataCopy>  m_in;
    external_reg_out_thunk_adapter<UpT, DownT, DataCopy> m_out;
};

#endif // EXTERNAL_REG_PORT_THUNKER_H
