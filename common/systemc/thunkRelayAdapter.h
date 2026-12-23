// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#ifndef THUNKRELAYADAPTER_H
#define THUNKRELAYADAPTER_H

#include "systemc.h"
#include "portBase.h"
#include "sysc/kernel/sc_dynamic_processes.h"

// A port thunker binds the child port to an adapter that forwards each call to
// the parent channel and converts the payload. A BFM bound to the child port
// needs a channel of its own payload type, which the adapter is not.
// relayChannel() switches the thunker to relay mode: the adapter forwards the
// child's calls to a channel of the child's type that the thunker owns, and a
// relay process moves each transaction between that channel and the parent.
// It returns the owned channel, and later calls return the same one.
class thunkRelayAdapter
{
public:
    virtual sc_core::sc_interface* relayChannel() = 0;

protected:
    ~thunkRelayAdapter() = default;
};

// The parent-side resolution and the relay-mode switch of a thunk adapter. UpIf
// is the parent interface and Own the thunker's channel of the child's type.
// The parent side is a bound interface, or a parent port the adapter resolves
// on its first call, once elaboration has bound it.
//
// The thunker builds Own in its constructor, because SystemC adds no primitive
// channel once elaboration is done. Own stays idle until relay mode starts;
// sc_spawn() is legal from a BFM's end_of_elaboration(), where relay mode
// usually starts.
template <class UpIf, class Own>
class thunkRelay : public thunkRelayAdapter
{
public:
    thunkRelay( UpIf* upIface, sc_core::sc_port<UpIf>* upPort, Own* own ) : m_up( upIface ), m_up_port( upPort ), m_own( own ) {}

    sc_core::sc_interface* relayChannel() final
    {
        if (!m_relay) {
            m_relay = true;
            sc_core::sc_spawn( [this]() { relaying(); relay(); } );
        }
        return m_own;
    }

protected:
    ~thunkRelay() = default;
    // Moves transactions between m_own and m_up, forever.
    virtual void relay() = 0;
    // Runs once, when the parent side is resolved and before any call reaches it.
    virtual void resolved() {}
    // Resolves the parent side on the first call and reports relay mode.
    bool relaying()
    {
        if (!m_resolved) {
            m_resolved = true;
            if (m_up == nullptr) {
                m_up = m_up_port->operator->();
            }
            resolved();
        }
        return m_relay;
    }
    // Where a portBase call goes: the owned channel in relay mode, else the parent.
    portBase* target() { return relaying() ? static_cast<portBase*>( m_own ) : static_cast<portBase*>( m_up ); }

    UpIf* m_up;
    sc_core::sc_port<UpIf>* m_up_port;
    Own* m_own;

private:
    bool m_resolved = false;
    bool m_relay = false;
};

#endif // THUNKRELAYADAPTER_H
