#ifndef A2C_RESET_H
#define A2C_RESET_H
// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#include "systemc.h"
#include <functional>
#include <list>
#include <memory>
#include <string>
#include <vector>

// Reset of the SystemC model during a run (spec-model-reset.md).
//
// A block has one a2cReset for each reset it declares in YAML, and one
// a2cBlockReset, the blockBase member `reset`. The generated containers bind
// each a2cReset to the one that drives its net. The author writes the state
// lambda:
//
//     reset.onAssert([this](const a2cResets &rst) {
//         count_ = 0;
//         if (rst.asserted(por_n)) history_ = {};
//     });
//
// Threads, channels, registers and locks need no code in the block.

class a2cBlockReset;

enum a2cResetDir { A2C_RESET_INPUT, A2C_RESET_OUTPUT };

// The model side of one reset of a block, or of one testbench reset.
class a2cReset
{
public:
    // Constructed in the constructor of the module that declares the reset.
    a2cReset(const char *name, a2cResetDir dir);
    ~a2cReset();
    a2cReset(const a2cReset &) = delete;
    a2cReset &operator=(const a2cReset &) = delete;

    // Generated container, wrapper and testbench code only, once per reset.
    void bind(a2cReset &driver);

    // For the block or testbench that drives the reset. From a thread the call
    // returns when the reset has taken effect. A thread of a block that this
    // resets does not return: it starts again from the top at the release.
    // From a method or a state lambda the call returns at once, and the reset
    // takes effect right after.
    //
    // Every reset is asserted at the start of the run, and released before the
    // first process runs. A driver that calls assertReset() before the run
    // starts keeps it asserted, and releases it itself.
    void assertReset();
    void releaseReset();

    // The level of the net. An output reset is also asserted while the block
    // that drives it is in reset.
    bool asserted() const;
    // Called with the new level after each change. For code outside the reset
    // blocks, such as a scoreboard or the adapter of another environment.
    void observe(std::function<void(bool asserted)> fn);

    const std::string &name() const { return name_; }
    // <module>.<reset>, the name a2cResetFactory::find() takes.
    std::string fullName() const;

private:
    friend class a2cResetFactory;
    friend class a2cResets;
    const a2cReset &root() const;

    std::string name_;
    a2cResetDir dir_;
    sc_core::sc_object *owner_;
    a2cReset *driver_ = nullptr;
    bool driven_ = false; // asserted by its driver
    bool level_ = false;
    std::vector<std::function<void(bool)>> observers_;
};

// Marks a block that declares `resets: {}`. Such a block is never reset, and
// the reset of its container does not reach it.
class a2cNoReset
{
public:
    a2cNoReset();
};

// The levels of a block's input resets, as the block's flops see them.
class a2cResets
{
public:
    bool asserted(const a2cReset &rst) const;
    // The module of the block, for a shared a2cResetClient.
    const sc_core::sc_object *block() const { return block_; }

private:
    friend class a2cResetFactory;
    explicit a2cResets(const sc_core::sc_object *block) : block_(block) {}
    const sc_core::sc_object *block_;
};

// What a block registers. A helper object inside the block that derives from
// blockBase registers through its own `reset`, for the block it is in.
class a2cBlockReset
{
public:
    a2cBlockReset();
    a2cBlockReset(const a2cBlockReset &) = delete;
    a2cBlockReset &operator=(const a2cBlockReset &) = delete;

    // The state lambda. It runs before the first process of the run, with
    // every reset asserted, and at each assert of one of the block's resets.
    // Registered in the constructor. It must not wait.
    void onAssert(std::function<void(const a2cResets &)> fn);
    void onAssert(std::function<void()> fn);
    // The block has threads and no state of its own to set, as a generated
    // router. It takes the place of an empty state lambda, and adds no process
    // to a design that has no other use for one.
    void noState();

    // The block at the other end of this port may reset with a transaction
    // open. The channel then clears everything it holds, and returns a call
    // that this block is blocked in, with no result. For a block that isolates
    // two reset domains. Called in the constructor, on the block's own port.
    void allowFarReset(const sc_core::sc_port_base &port);

    // For a generated wrapper that passes the reset on to something else, such
    // as RTL. The factory leaves the wrapper's processes alone, and calls fn
    // at each change of one of its resets. inReset is the state of the block.
    void handleReset(std::function<void(const a2cResets &, bool inReset)> fn);

private:
    void constructorOnly(const char *call) const;
    sc_core::sc_object *owner_;
};

// ---------------------------------------------------------------------------
// For library objects. A model author does not use these.

// For a library object that several blocks use, such as a tracker.
struct a2cResetShared
{
};

// A library object that belongs to one block, such as a register or a lock.
// It registers itself for the block whose constructor builds it. A shared one
// is called for each block that resets. It clears what that block holds, which
// it knows from a2cResetFactory::callerBlock() at the time of each call to it.
class a2cResetClient
{
public:
    // Return to the reset state, at an assert during the run. rst tells an
    // object that follows one reset, such as a register, whether that one is
    // asserted.
    virtual void resetClear(const a2cResets &rst) = 0;

protected:
    a2cResetClient();
    explicit a2cResetClient(a2cResetShared);
    virtual ~a2cResetClient();
    a2cResetClient(const a2cResetClient &) = delete;
    a2cResetClient &operator=(const a2cResetClient &) = delete;

private:
    std::shared_ptr<a2cResetClient *> self_; // nullptr inside once destroyed
};

enum a2cResetEnd { A2C_RESET_SRC, A2C_RESET_DST };

// Which ends of a channel are in reset.
struct a2cResetEnds
{
    bool src;
    bool dst;
};

// A channel. The factory decides whether a reset is allowed, and the channel
// clears itself.
class a2cResetChannel
{
public:
    // A port bound at that end. The channel calls it in register_port(). An end
    // with several ports, as a status has, is in reset while any of their
    // blocks is.
    void resetPort(a2cResetEnd end, const sc_core::sc_port_base &port) { ports_[end].push_back(&port); }
    // The transactions the dst end has taken and not completed, in words for
    // the error message. Empty when there is none.
    virtual std::string resetOpen() const = 0;
    // An end has entered reset. ends holds both levels after the change. Clear
    // what belongs to each end in reset: at src, what is offered or open; at
    // dst, its readiness and what is open. A request offered to a dst in reset
    // stays offered. An end that is not in reset can still answer a
    // transaction this call cleared, and the channel drops that answer.
    // With farAllowed, clear everything. The factory then returns the calls
    // that the other end is blocked in, so notify nothing for them.
    virtual void resetAssert(a2cResetEnds ends, bool farAllowed) = 0;
    // An end has left reset. ends holds both levels after the change.
    virtual void resetRelease(a2cResetEnds) {}

protected:
    a2cResetChannel();
    virtual ~a2cResetChannel();
    // Every interface call that can wait runs its body through this. When the
    // far block resets, and allowFarReset() is set on this end's port, the body
    // is left at its wait, as a reset leaves a thread, and the call returns
    // false. Without allowFarReset() it only runs the body. A call made inside
    // the body of another at the same end is part of that one.
    template <class F> bool resetCall(a2cResetEnd end, F &&body)
    {
        if (!returns_[end] || inCall(end)) {
            body();
            return true;
        }
        blocked here(calls_[end]);
        try {
            body();
        } catch (const farReset &reset) {
            if (reset.ch != this) throw; // a call on another channel, around this one
            return false;
        }
        return true;
    }
    a2cResetChannel(const a2cResetChannel &) = delete;
    a2cResetChannel &operator=(const a2cResetChannel &) = delete;

private:
    friend class a2cResetFactory;
    struct farReset
    {
        const a2cResetChannel *ch;
    };
    using callList = std::list<sc_core::sc_process_handle>;
    // One thread inside a call. It leaves the list however the call ends.
    struct blocked
    {
        callList &calls;
        callList::iterator me;
        explicit blocked(callList &c) : calls(c), me(c.insert(c.end(), sc_core::sc_get_current_process_handle())) {}
        ~blocked() { calls.erase(me); }
        blocked(const blocked &) = delete;
        blocked &operator=(const blocked &) = delete;
    };
    bool inCall(a2cResetEnd end) const;
    void returnCalls(a2cResetEnd end);
    std::vector<const sc_core::sc_port_base *> ports_[2];
    bool returns_[2] = { false, false };
    callList calls_[2];
};

// Moves transactions between channels in threads of its own, as a tee or
// an interface adapter does. A reset passes through it: a channel at one
// side has, at that end, the blocks at the far end of the other side. The
// threads stop while a block at either side is in reset, and then start again
// from the top. A request the relay has taken counts as open.
class a2cResetRelay
{
public:
    // Constructed with its module, on the relay's own ports at each side.
    a2cResetRelay(std::vector<const sc_core::sc_port_base *> a, std::vector<const sc_core::sc_port_base *> b);
    a2cResetRelay(const a2cResetRelay &) = delete;
    a2cResetRelay &operator=(const a2cResetRelay &) = delete;
    ~a2cResetRelay();
    void thread(const char *name, std::function<void()> body);
    // Clears what the relay holds between two calls. It must not wait.
    void onAssert(std::function<void()> fn) { clear_ = std::move(fn); }

private:
    friend class a2cResetFactory;
    std::vector<const sc_core::sc_port_base *> side_[2];
    std::vector<sc_core::sc_process_handle> threads_;
    std::function<void()> clear_;
};

// Knows what to reset, and carries out each assert and release.
class a2cResetFactory
{
public:
    // A reset by its full name, nullptr when there is none.
    static a2cReset *find(const std::string &fullName);
    // From now on a reset that reaches some blocks and not others stops the
    // run. For an environment that cannot follow one.
    static void refusePartial(const std::string &reason);
    // The module of the block whose process is running, nullptr when it is in
    // no block. Compare it with a2cResets::block().
    static const sc_core::sc_object *callerBlock();

private:
    friend class a2cReset;
    friend class a2cNoReset;
    friend class a2cResets;
    friend class a2cBlockReset;
    friend class a2cResetClient;
    friend class a2cResetChannel;
    friend class a2cResetRelay;
    struct state;
    struct process;
    static state &get();
    // The module under construction, nullptr outside elaboration.
    static sc_core::sc_object *scope();
    static void startRun();
    static void change(a2cReset &rst, bool level);
    static void apply();
};

#endif // A2C_RESET_H
