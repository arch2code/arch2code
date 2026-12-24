// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#include "a2cReset.h"
#include "logging.h"
#include "q_assert.h"
#include <algorithm>
#include <deque>
#include <format>
#include <map>
#include <memory>
#include <set>
#include <utility>

using namespace sc_core;

namespace {

constexpr const char *CTX = "a2cReset";

struct request
{
    a2cReset *rst;
    bool level;
    bool done = false;
};

// Processes that stop and start together.
struct processes
{
    std::vector<sc_process_handle> fixed; // those that exist at the start of the run
    bool stopped = false;

    void suspend()
    {
        stopped = true;
        for (sc_process_handle &h : fixed) h.suspend();
    }
    // now is every process there is. A thread created during the run ends. Its
    // creator starts again.
    void stop(std::vector<sc_process_handle> &now)
    {
        for (sc_process_handle &h : fixed)
            Q_ASSERT_CTX_NODUMP(!h.terminated(), h.name(),
                                "this thread has returned, so a reset cannot start it again; end it with wait() in place of a return");
        suspend();
        for (sc_process_handle &h : now)
            if (std::find(fixed.begin(), fixed.end(), h) == fixed.end() && !h.terminated()) h.kill();
    }
    void restart()
    {
        if (!stopped) return;
        stopped = false;
        for (sc_process_handle &h : fixed) {
            // A method keeps its sensitivity, and has no place to start from.
            if (h.proc_kind() != SC_METHOD_PROC_) h.reset();
            h.resume();
        }
    }
    // Undoes suspend() before the run.
    void unhold()
    {
        if (!stopped) return;
        stopped = false;
        for (sc_process_handle &h : fixed) h.resume();
    }
};

struct block
{
    sc_object *module = nullptr;
    std::vector<a2cReset *> inputs;
    std::vector<a2cReset *> outputs; // that the block drives itself
    std::vector<std::function<void(const a2cResets &)>> lambdas;
    std::vector<std::function<void(const a2cResets &, bool)>> handlers;
    std::vector<std::shared_ptr<a2cResetClient *>> clients;
    bool inReset = false;
    processes run;
};

bool anyInReset(const std::vector<block *> &blocks)
{
    return std::any_of(blocks.begin(), blocks.end(), [](const block *b) { return b->inReset; });
}

// The blocks at one end of a channel. There is one, or none, or behind a relay
// one for each port of its other side.
struct channelEnd
{
    std::vector<block *> blocks;
    bool farAllowed = false; // each of them allows the other end to reset
    bool inReset = false;

    bool level() const { return anyInReset(blocks); }
    std::string name() const { return blocks.empty() ? "the other end" : blocks.front()->module->name(); }
};

struct relay
{
    a2cResetRelay *r;
    std::vector<block *> blocks; // at both sides
    bool inReset = false;
    processes run;

    bool level() const { return anyInReset(blocks); }
};

struct channel
{
    a2cResetChannel *ch = nullptr;
    channelEnd end[2];
    std::string open;                      // what the first end to reset cut off, until the other end resets
};

std::string channelName(a2cResetChannel *ch)
{
    sc_object *obj = dynamic_cast<sc_object *>(ch);
    return obj ? obj->name() : "a channel";
}

// Searches from the end, because objects are destroyed last built first.
template <class T> void drop(std::vector<T *> &from, const T *what)
{
    auto it = std::find(from.rbegin(), from.rend(), what);
    if (it != from.rend()) from.erase(std::next(it).base());
}

} // namespace

// Carries out the requests, so that a block can reset itself.
struct a2cResetFactory::process : public sc_module
{
    sc_event asked;
    sc_event done;
    SC_HAS_PROCESS(process);
    explicit process(sc_module_name n) : sc_module(n) { SC_THREAD(run); }
    void start_of_simulation() override { startRun(); }
    void run()
    {
        while (true) {
            apply();
            done.notify(SC_ZERO_TIME);
            wait(asked);
        }
    }
};

struct a2cResetFactory::state
{
    // As registered, by the module whose constructor registers. The block of
    // each is found at the start of the run.
    std::vector<a2cReset *> resets;
    std::vector<a2cResetChannel *> channels;
    std::vector<std::pair<sc_object *, std::shared_ptr<a2cResetClient *>>> clients;
    std::vector<std::shared_ptr<a2cResetClient *>> shared;
    std::vector<std::pair<sc_object *, std::function<void(const a2cResets &)>>> lambdas;
    std::vector<std::pair<sc_object *, std::function<void(const a2cResets &, bool)>>> handlers;
    std::set<const sc_port_base *> farPorts;
    std::vector<a2cResetRelay *> relayed;

    // Every module that declares its resets, in construction order.
    std::vector<std::unique_ptr<block>> blocks;
    std::map<const sc_object *, block *> blockOf;
    std::vector<channel> links;
    std::vector<relay> relays;
    std::set<const sc_object *> relayThreads;

    std::deque<std::shared_ptr<request>> requests;
    std::string refuse;
    std::set<const block *> reached; // by a reset, since no block was in reset
    bool applying = false;
    process *proc = nullptr;
    bool started = false;  // blocks, channels and processes are known
    bool starting = false; // the state lambdas set the starting values
    logBlock log{ CTX };

    block *addBlock(sc_object *module)
    {
        block *&b = blockOf[module];
        if (b == nullptr) {
            blocks.push_back(std::make_unique<block>());
            b = blocks.back().get();
            b->module = module;
        }
        return b;
    }
    // The nearest enclosing module that declares its resets.
    block *enclosing(const sc_object *obj) const
    {
        for (; obj != nullptr; obj = obj->get_parent_object()) {
            auto it = blockOf.find(obj);
            if (it != blockOf.end()) return it->second;
        }
        return nullptr;
    }
    void needProcess()
    {
        if (proc == nullptr) proc = new process(sc_gen_unique_name("a2cReset"));
    }
    // The processes of the block and of the helper modules inside it.
    void collect(const sc_object *obj, std::vector<sc_process_handle> &out) const
    {
        for (sc_object *child : obj->get_child_objects()) {
            if (child == proc || blockOf.count(child) || relayThreads.count(child)) continue;
            sc_process_handle h(child);
            if (h.valid()) out.push_back(h);
            collect(child, out);
        }
    }
    using acrossMap = std::map<const sc_port_base *, std::vector<const sc_port_base *>>;
    channelEnd endAt(const sc_port_base *port, acrossMap &across);
    channelEnd endAt(const std::vector<const sc_port_base *> &ports, acrossMap &across);
    void link();
    void levels();
    void enter(block &b);
    void setState(block &b);
    std::vector<std::pair<a2cResetChannel *, a2cResetEnd>> assertChannels();
    void hold();
    bool step();
};

a2cResetFactory::state &a2cResetFactory::get()
{
    // Never destroyed: blocks and channels unregister at exit in any order.
    static state *s = new state;
    return *s;
}

sc_object *a2cResetFactory::scope()
{
    // An object built now is a child of the module under construction.
    struct probe : public sc_object
    {
        probe() : sc_object("a2c_scope") {}
    };
    return sc_is_running() ? nullptr : probe().get_parent_object();
}

// The blocks at the ports of one end of a channel, seen through relays. across
// gives, for each port, the ports at the other end of its channel.
channelEnd a2cResetFactory::state::endAt(const std::vector<const sc_port_base *> &ports, acrossMap &across)
{
    channelEnd e;
    e.farAllowed = !ports.empty();
    for (const sc_port_base *p : ports) {
        channelEnd one = endAt(p, across);
        e.blocks.insert(e.blocks.end(), one.blocks.begin(), one.blocks.end());
        e.farAllowed &= one.farAllowed;
    }
    return e;
}

channelEnd a2cResetFactory::state::endAt(const sc_port_base *port, acrossMap &across)
{
    channelEnd e;
    for (a2cResetRelay *r : relayed)
        for (int side : { 0, 1 }) {
            const auto &mine = r->side_[side];
            if (std::find(mine.begin(), mine.end(), port) == mine.end()) continue;
            e.farAllowed = true;
            for (const sc_port_base *p : r->side_[1 - side]) {
                channelEnd beyond = endAt(across[p], across);
                e.blocks.insert(e.blocks.end(), beyond.blocks.begin(), beyond.blocks.end());
                e.farAllowed &= beyond.farAllowed;
            }
            return e;
        }
    if (block *b = enclosing(port->get_parent_object())) {
        e.blocks.push_back(b);
        // What a wrapper wraps, such as RTL, decides for itself.
        e.farAllowed = farPorts.count(port) || !b->handlers.empty();
    }
    return e;
}

// Resolves what was registered into blocks and channel ends.
void a2cResetFactory::state::link()
{
    auto need = [this](sc_object *owner, const char *what) {
        block *b = enclosing(owner);
        Q_ASSERT_CTX_NODUMP(b != nullptr, CTX, std::format("{} registered by {}, which is not in a block with resets", what, owner ? owner->name() : "no module"));
        return b;
    };
    for (a2cReset *r : resets)
        if (r->dir_ == A2C_RESET_INPUT) blockOf.at(r->owner_)->inputs.push_back(r);
        else if (block *b = enclosing(r->owner_); b != nullptr && r->driver_ == nullptr) b->outputs.push_back(r);
    for (auto &[owner, fn] : lambdas)
        if (block *b = need(owner, "a state lambda")) b->lambdas.push_back(fn);
    for (auto &[owner, fn] : handlers)
        if (block *b = need(owner, "a reset handler")) b->handlers.push_back(fn);
    for (auto &[owner, client] : clients)
        if (block *b = enclosing(owner)) b->clients.push_back(client);
    acrossMap across;
    for (a2cResetChannel *ch : channels)
        for (int e : { 0, 1 })
            for (const sc_port_base *p : ch->ports_[e]) across[p] = ch->ports_[1 - e];
    for (const sc_port_base *p : farPorts)
        Q_ASSERT_CTX_NODUMP(across.count(p), p->name(), "allowFarReset() on a port whose channel does not support reset");
    for (a2cResetRelay *r : relayed)
        for (sc_process_handle &h : r->threads_) relayThreads.insert(h.get_process_object());
    for (a2cResetChannel *ch : channels) {
        channel c;
        c.ch = ch;
        for (int e : { 0, 1 }) {
            c.end[e] = endAt(ch->ports_[e], across);
            // A relay's own thread starts again, so its calls do not return.
            const bool own = std::none_of(relayed.begin(), relayed.end(), [&](const a2cResetRelay *r) {
                return std::any_of(ch->ports_[e].begin(), ch->ports_[e].end(), [&](const sc_port_base *p) {
                    return std::count(r->side_[0].begin(), r->side_[0].end(), p) || std::count(r->side_[1].begin(), r->side_[1].end(), p);
                });
            });
            ch->returns_[e] = own && c.end[e].farAllowed;
        }
        links.push_back(c);
    }
    for (a2cResetRelay *r : relayed) {
        relay x{ r, {}, false, {} };
        x.run.fixed = r->threads_;
        for (int side : { 0, 1 })
            for (const sc_port_base *p : r->side_[side]) {
                channelEnd beyond = endAt(across[p], across);
                x.blocks.insert(x.blocks.end(), beyond.blocks.begin(), beyond.blocks.end());
            }
        relays.push_back(x);
    }
    for (auto &b : blocks) collect(b->module, b->run.fixed);
}

// Works out the level of every reset, and which blocks are in reset, from the
// resets that are driven. An output reset follows its block, so this repeats
// until nothing changes.
void a2cResetFactory::state::levels()
{
    for (auto &b : blocks) b->inReset = false;
    auto level = [this](const a2cReset &root) {
        if (root.driven_) return true;
        if (root.dir_ == A2C_RESET_INPUT) return false;
        const block *b = enclosing(root.owner_);
        return b != nullptr && b->inReset;
    };
    for (bool changed = true; changed;) {
        changed = false;
        for (auto &b : blocks) {
            if (b->inReset) continue;
            for (const a2cReset *r : b->inputs)
                if (level(r->root())) b->inReset = changed = true;
        }
    }
    for (a2cReset *r : resets) r->level_ = level(r->root());
}

void a2cResetFactory::state::enter(block &b)
{
    if (!b.handlers.empty()) return;
    std::vector<sc_process_handle> now;
    collect(b.module, now);
    Q_ASSERT_CTX_NODUMP(!b.lambdas.empty() || (now.empty() && b.run.fixed.empty()), b.module->name(),
                        "a reset reached this block during the run, and it has registered no state lambda; call reset.onAssert() or reset.noState() in its constructor");
    b.run.stop(now);
}

void a2cResetFactory::state::setState(block &b)
{
    a2cResets rst(b.module);
    // At the start, an object is as its constructor left it.
    if (!starting)
        for (auto *list : { &b.clients, &shared })
            for (auto &c : *list)
                if (*c) (*c)->resetClear(rst);
    for (auto &fn : b.lambdas) fn(rst);
}

// Returns the channel ends whose blocked calls end with this reset.
std::vector<std::pair<a2cResetChannel *, a2cResetEnd>> a2cResetFactory::state::assertChannels()
{
    std::vector<std::pair<a2cResetChannel *, a2cResetEnd>> cut;
    for (channel &c : links) {
        const bool src = c.end[A2C_RESET_SRC].level(), dst = c.end[A2C_RESET_DST].level();
        const bool enters = (src && !c.end[A2C_RESET_SRC].inReset) || (dst && !c.end[A2C_RESET_DST].inReset);
        if (!enters) continue;
        const bool both = src && dst;
        const a2cResetEnd other = src ? A2C_RESET_DST : A2C_RESET_SRC;
        const bool far = !both && c.end[other].farAllowed;
        std::string open = c.ch->resetOpen();
        if (!open.empty()) c.open = open;
        c.ch->resetAssert({ src, dst }, far);
        if (both && !c.open.empty())
            log.logPrint(std::format("{}: open transaction cleared, both ends reset: {}", channelName(c.ch), c.open), LOG_IMPORTANT);
        if (both || far) c.open.clear();
        if (far) cut.emplace_back(c.ch, other);
    }
    return cut;
}

// Carries out the change from the levels before to the levels now. Returns true
// when that changed what a block drives, so that there may be more to do.
bool a2cResetFactory::state::step()
{
    std::map<a2cReset *, bool> was;
    std::map<block *, bool> wasIn;
    for (a2cReset *r : resets) was[r] = r->level_;
    for (auto &b : blocks) wasIn[b.get()] = b->inReset;
    levels();

    std::vector<block *> asserting, leaving, handled;
    std::set<block *> entering;
    for (auto &b : blocks) {
        bool rise = false, changed = false;
        for (a2cReset *r : b->inputs) {
            rise |= r->level_ && !was[r];
            changed |= r->level_ != was[r];
        }
        if (rise) asserting.push_back(b.get());
        if (b->inReset && !wasIn[b.get()]) entering.insert(b.get());
        if (!b->inReset && wasIn[b.get()]) leaving.push_back(b.get());
        if (changed && !b->handlers.empty()) handled.push_back(b.get());
    }

    reached.insert(entering.begin(), entering.end());
    if (!leaving.empty() && !refuse.empty())
        for (auto &b : blocks)
            Q_ASSERT_CTX_NODUMP(reached.count(b.get()) || b->inputs.empty(), CTX,
                                std::format("a reset reached {} and not {}, and {}", leaving.front()->module->name(), b->module->name(), refuse));
    if (std::none_of(blocks.begin(), blocks.end(), [](const auto &b) { return b->inReset; })) reached.clear();

    // A block that resets no longer drives what it drove. Its lambda can drive
    // it again. What a wrapper wraps, such as RTL, still drives its outputs.
    bool more = false;
    for (block *b : asserting)
        if (b->handlers.empty())
            for (a2cReset *r : b->outputs) more |= std::exchange(r->driven_, false);

    for (auto &b : blocks)
        if (entering.count(b.get())) enter(*b);
    for (relay &x : relays) {
        if (!x.level() || x.inReset) continue;
        std::vector<sc_process_handle> now;
        for (sc_process_handle &h : x.run.fixed) collect(h.get_process_object(), now);
        x.run.stop(now);
    }
    auto cut = assertChannels();
    for (block *b : asserting) setState(*b);
    for (relay &x : relays)
        if (x.level() && !x.inReset && x.r->clear_) x.r->clear_();
    // These threads run at once, so every block is in its reset state first.
    for (auto &[ch, end] : cut) ch->returnCalls(end);

    for (channel &c : links) {
        const bool now[2] = { c.end[0].level(), c.end[1].level() };
        for (int e : { 0, 1 }) {
            if (now[e] || !c.end[e].inReset) continue;
            Q_ASSERT_CTX_NODUMP(c.open.empty(), channelName(c.ch),
                                std::format("{} was reset with a transaction open, and {} was not: {}", c.end[e].name(), c.end[1 - e].name(), c.open));
            c.ch->resetRelease({ now[0], now[1] });
            break;
        }
        for (int e : { 0, 1 }) c.end[e].inReset = now[e];
    }
    for (block *b : handled)
        for (auto &fn : b->handlers) fn(a2cResets(b->module), b->inReset);
    for (a2cReset *r : resets)
        if (r->level_ != was[r])
            for (auto &fn : r->observers_) fn(r->level_);
    // A block with no state lambda ran through a reset held at the start, and
    // is not started again.
    for (block *b : leaving) b->run.restart();
    for (relay &x : relays) {
        const bool now = x.level();
        if (!now && x.inReset) x.run.restart();
        x.inReset = now;
    }
    return more;
}

// Takes the levels the run starts with. Again when a driver changes one after
// the factory has set up the run and before the first process runs.
void a2cResetFactory::state::hold()
{
    levels();
    for (auto &b : blocks)
        if (!b->inputs.empty()) reached.insert(b.get());
    if (std::none_of(blocks.begin(), blocks.end(), [](const auto &b) { return b->inReset; })) reached.clear();
    for (auto &b : blocks) {
        for (auto &fn : b->handlers) fn(a2cResets(b->module), b->inReset);
        // A block with no lambda starts with the run.
        if (b->lambdas.empty() || !b->handlers.empty()) continue;
        if (b->inReset) b->run.suspend();
        else b->run.unhold();
    }
    for (channel &c : links)
        for (channelEnd &e : c.end) e.inReset = e.level();
    for (relay &x : relays) {
        x.inReset = x.level();
        if (x.inReset) x.run.suspend();
        else x.run.unhold();
    }
}

void a2cResetFactory::startRun()
{
    state &s = get();
    if (s.started) return;
    s.started = s.starting = true;
    s.link();
    // Every reset is asserted. The state lambdas set the starting values
    // before the first process runs, as a constructor would.
    for (a2cReset *r : s.resets) r->level_ = true;
    for (auto &b : s.blocks) b->inReset = !b->inputs.empty();
    for (auto &b : s.blocks)
        if (!b->lambdas.empty()) s.setState(*b);
    s.starting = false;
    s.hold();
}

void a2cResetFactory::apply()
{
    state &s = get();
    s.applying = true;
    while (!s.requests.empty()) {
        std::shared_ptr<request> r = s.requests.front();
        s.requests.pop_front();
        s.log.logPrint(std::format("{} {}", r->rst->fullName(), r->level ? "asserted" : "released"), LOG_IMPORTANT);
        r->rst->driven_ = r->level;
        while (s.step()) {}
        r->done = true;
    }
    s.applying = false;
}

void a2cResetFactory::change(a2cReset &rst, bool level)
{
    state &s = get();
    Q_ASSERT_CTX_NODUMP(rst.driver_ == nullptr && rst.dir_ == A2C_RESET_OUTPUT, rst.fullName(),
                        "only the block or testbench that drives a reset can assert or release it");
    if (s.starting || !sc_is_running()) {
        // Before the run: this sets the level the reset starts at.
        rst.driven_ = level;
        if (s.started && !s.starting) s.hold();
        return;
    }
    auto r = std::make_shared<request>(request{ &rst, level });
    s.requests.push_back(r);
    if (s.applying && s.proc == nullptr) return; // an observer asks, and the loop goes on
    if (s.proc == nullptr) {
        // No block has registered anything, so there is no process to stop.
        if (!s.started) {
            s.started = true;
            s.link();
            s.levels();
        }
        apply();
        return;
    }
    s.proc->asked.notify(SC_ZERO_TIME);
    sc_process_handle self = sc_get_current_process_handle();
    if (!self.valid() || self.proc_kind() == SC_METHOD_PROC_ || self.get_parent_object() == s.proc) return;
    while (!r->done) wait(s.proc->done);
}

a2cReset *a2cResetFactory::find(const std::string &fullName)
{
    for (a2cReset *r : get().resets)
        if (r->fullName() == fullName) return r;
    return nullptr;
}

void a2cResetFactory::refusePartial(const std::string &reason) { get().refuse = reason; }

const sc_object *a2cResetFactory::callerBlock()
{
    const block *b = get().enclosing(sc_get_current_process_handle().get_process_object());
    return b ? b->module : nullptr;
}

// ---------------------------------------------------------------------------

a2cReset::a2cReset(const char *name, a2cResetDir dir) : name_(name), dir_(dir), owner_(a2cResetFactory::scope())
{
    Q_ASSERT_CTX_NODUMP(owner_ != nullptr || dir == A2C_RESET_OUTPUT, name_, "an input reset is a member of the module of its block");
    a2cResetFactory::state &s = a2cResetFactory::get();
    s.resets.push_back(this);
    if (owner_ != nullptr) s.addBlock(owner_);
}

a2cReset::~a2cReset() { drop<a2cReset>(a2cResetFactory::get().resets, this); }

void a2cReset::bind(a2cReset &driver)
{
    Q_ASSERT_CTX_NODUMP(driver_ == nullptr, fullName(), "a reset is bound twice");
    driver_ = &driver;
}

const a2cReset &a2cReset::root() const { return driver_ ? driver_->root() : *this; }

void a2cReset::assertReset() { a2cResetFactory::change(*this, true); }

void a2cReset::releaseReset() { a2cResetFactory::change(*this, false); }

bool a2cReset::asserted() const { return level_; }

void a2cReset::observe(std::function<void(bool)> fn) { observers_.push_back(std::move(fn)); }

std::string a2cReset::fullName() const { return owner_ ? std::string(owner_->name()) + "." + name_ : name_; }

a2cNoReset::a2cNoReset()
{
    if (sc_object *owner = a2cResetFactory::scope()) a2cResetFactory::get().addBlock(owner);
}

bool a2cResets::asserted(const a2cReset &rst) const
{
    Q_ASSERT_CTX_NODUMP(rst.owner_ == block_ && rst.dir_ == A2C_RESET_INPUT, rst.fullName(), "not an input reset of this block");
    return rst.level_;
}

a2cBlockReset::a2cBlockReset() : owner_(a2cResetFactory::scope()) {}

void a2cBlockReset::onAssert(std::function<void(const a2cResets &)> fn)
{
    a2cResetFactory::state &s = a2cResetFactory::get();
    constructorOnly("onAssert()");
    s.lambdas.emplace_back(owner_, std::move(fn));
    s.needProcess();
}

void a2cBlockReset::onAssert(std::function<void()> fn)
{
    onAssert([fn = std::move(fn)](const a2cResets &) { fn(); });
}

void a2cBlockReset::constructorOnly(const char *call) const
{
    Q_ASSERT_CTX_NODUMP(!sc_is_running() && !a2cResetFactory::get().started, owner_ ? owner_->name() : CTX, std::format("reset.{} is called in the constructor", call));
}

void a2cBlockReset::noState()
{
    constructorOnly("noState()");
    a2cResetFactory::get().lambdas.emplace_back(owner_, [](const a2cResets &) {});
}

void a2cBlockReset::allowFarReset(const sc_port_base &port)
{
    constructorOnly("allowFarReset()");
    a2cResetFactory::get().farPorts.insert(&port);
}

void a2cBlockReset::handleReset(std::function<void(const a2cResets &, bool)> fn)
{
    constructorOnly("handleReset()");
    a2cResetFactory::state &s = a2cResetFactory::get();
    s.handlers.emplace_back(owner_, std::move(fn));
    s.needProcess();
}

a2cResetClient::a2cResetClient() : self_(std::make_shared<a2cResetClient *>(this))
{
    a2cResetFactory::get().clients.emplace_back(a2cResetFactory::scope(), self_);
}

a2cResetClient::a2cResetClient(a2cResetShared) : self_(std::make_shared<a2cResetClient *>(this))
{
    a2cResetFactory::get().shared.push_back(self_);
}

a2cResetClient::~a2cResetClient() { *self_ = nullptr; }

a2cResetRelay::a2cResetRelay(std::vector<const sc_port_base *> a, std::vector<const sc_port_base *> b) : side_{ std::move(a), std::move(b) }
{
    a2cResetFactory::get().relayed.push_back(this);
}

a2cResetRelay::~a2cResetRelay() { drop<a2cResetRelay>(a2cResetFactory::get().relayed, this); }

void a2cResetRelay::thread(const char *name, std::function<void()> body) { threads_.push_back(sc_spawn(std::move(body), name)); }

a2cResetChannel::a2cResetChannel() { a2cResetFactory::get().channels.push_back(this); }

a2cResetChannel::~a2cResetChannel() { drop<a2cResetChannel>(a2cResetFactory::get().channels, this); }

bool a2cResetChannel::inCall(a2cResetEnd end) const
{
    const auto &calls = calls_[end];
    return std::find(calls.begin(), calls.end(), sc_get_current_process_handle()) != calls.end();
}

void a2cResetChannel::returnCalls(a2cResetEnd end)
{
    // A copy, because each thread leaves the list, and can enter a new call.
    for (sc_process_handle h : callList(calls_[end])) h.throw_it(farReset{ this });
}
