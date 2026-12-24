#!/usr/bin/env python3
"""The reset factory stops, clears, sets and restarts the blocks a reset reaches.

spec-model-reset.md gives the rules. One program is built against the library
in common/systemc, and each scenario is a run of it. The blocks declare and
bind their resets by hand, as the generated code does. The channel is a
req_ack_channel that implements a2cResetChannel here, so the test covers what
the factory decides, not how a library channel clears itself.
"""

import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

from test_watchdog_no_terminator import buildProbe

PROBE_SRC = r"""
#include "systemc.h"
#include "logging.h"
#include "q_assert.h"
#include "blockBase.h"
#include "a2cReset.h"
#include "req_ack_channel.h"
#include <format>
#include <iostream>
#include <map>
#include <string>

struct word {
    using _packedSt = uint32_t;
    static constexpr int _byteWidth = 4;
    static const char *getValueType() { return ""; }
    uint64_t getStructValue() const { return v; }
    void pack(_packedSt &p) const { p = v; }
    std::string prt(bool = false) const { return std::format("v:{}", v); }
    uint32_t v = 0;
};

static int failures = 0;
static void check(bool ok, const std::string &what)
{
    std::cout << (ok ? "PASS: " : "FAIL: ") << sc_time_stamp() << " " << what << std::endl;
    if (!ok) ++failures;
}
template <class A, class B> void same(const A &got, const B &want, const std::string &what)
{
    check(got == want, std::format("{} (got {}, want {})", what, got, want));
}

struct unit : public blockBase
{
    unit(const char *type, const char *hier) : blockBase(type, hier, BLOCKBASEMODE_NOFACTORY) {}
    void setTimed(int, timedDelayMode) override {}
    void setLogging(verbosity_e) override {}
};

struct channel : public req_ack_channel<word, word>, public a2cResetChannel
{
    bool taken = false;
    bool nested = false;
    explicit channel(const char *n) : req_ack_channel<word, word>(n, "tb") {}
    void req(const word &r, word &a, uint64_t m = (uint64_t)-1) override
    {
        resetCall(A2C_RESET_SRC, [&] {
            if (nested) resetCall(A2C_RESET_SRC, [&] { req_ack_channel::req(r, a, m); });
            else req_ack_channel::req(r, a, m);
        });
    }
    void reqReceive(word &r) override
    {
        if (resetCall(A2C_RESET_DST, [&] { req_ack_channel::reqReceive(r); })) taken = true;
    }
    void ack(const word &a) override
    {
        if (!taken) return; // the answer to a request that a reset cleared
        taken = false;
        req_ack_channel::ack(a);
    }
    void register_port(sc_port_base &port, const char *type) override
    {
        req_ack_channel::register_port(port, type);
        resetPort(&port == m_writer ? A2C_RESET_SRC : A2C_RESET_DST, port);
    }
    std::string resetOpen() const override { return taken ? m_req_data.prt() : ""; }
    void resetAssert(a2cResetEnds ends, bool farAllowed) override
    {
        if (ends.src || farAllowed || taken) { m_active = false; m_value_written = false; taken = false; }
        if (ends.src || farAllowed) m_multi_writer = false;
        if (ends.dst || farAllowed) m_waiting = false;
    }
};

struct helper : public sc_module, public unit
{
    int starts = 0, sets = 0;
    SC_HAS_PROCESS(helper);
    explicit helper(sc_module_name n) : sc_module(n), unit("helper", name())
    {
        SC_THREAD(run);
        reset.onAssert([this] { ++sets; });
    }
    void run() { ++starts; while (true) wait(7, SC_NS); }
};

struct client : public a2cResetClient
{
    a2cReset *rst;
    int value = 5;
    explicit client(a2cReset *r) : rst(r) {}
    void resetClear(const a2cResets &r) override { if (r.asserted(*rst)) value = 0; }
};

// Two resets, every kind of process, and an output reset.
struct leaf : public sc_module, public unit
{
    a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };
    a2cReset por_n{ "por_n", A2C_RESET_INPUT };
    a2cReset out_n{ "out_n", A2C_RESET_OUTPUT };
    helper h{ "h" };
    client warmReg{ &rst_n }, porReg{ &por_n };
    int starts = 0, spawned = 0, spawnedAlive = 0, methods = 0;
    int count = -1, history = -1, lambdas = 0, countAtStart = -2;
    sc_event kick, self;
    SC_HAS_PROCESS(leaf);
    explicit leaf(sc_module_name n) : sc_module(n), unit("leaf", name())
    {
        SC_THREAD(work);
        SC_THREAD(selfReset);
        SC_METHOD(onKick);
        sensitive << kick;
        dont_initialize();
        reset.onAssert([this](const a2cResets &rst) {
            ++lambdas;
            count = 0;
            if (rst.asserted(por_n)) history = 0;
        });
    }
    struct alive { int &n; explicit alive(int &x) : n(x) { ++n; } ~alive() { --n; } };
    void work()
    {
        ++starts;
        countAtStart = count;
        sc_spawn([this] { alive a(spawnedAlive); ++spawned; while (true) wait(3, SC_NS); });
        while (true) { wait(10, SC_NS); ++count; ++history; }
    }
    a2cReset *ownReset = nullptr;
    int returned = 0;
    void selfReset() { wait(self); ownReset->assertReset(); ++returned; wait(); }
    void onKick() { ++methods; }
};

struct plain : public sc_module, public unit // a block with no state lambda
{
    a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };
    int starts = 0;
    SC_HAS_PROCESS(plain);
    explicit plain(sc_module_name n) : sc_module(n), unit("plain", name()) { SC_THREAD(run); }
    void run() { ++starts; wait(); }
};

struct stateless : public plain
{
    explicit stateless(sc_module_name n) : plain(n) { reset.noState(); }
};

struct free_ : public sc_module, public unit // resets: {}
{
    a2cNoReset none;
    int starts = 0;
    SC_HAS_PROCESS(free_);
    explicit free_(sc_module_name n) : sc_module(n), unit("free", name()) { SC_THREAD(run); }
    void run() { ++starts; wait(); }
};

struct box : public sc_module, public unit // a container: no process, no lambda
{
    a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };
    a2cReset por_n{ "por_n", A2C_RESET_INPUT };
    leaf a{ "a" }, b{ "b" };
    leaf c{ "c" };
    free_ f{ "f" };
    explicit box(sc_module_name n) : sc_module(n), unit("box", name())
    {
        a.rst_n.bind(rst_n); a.por_n.bind(por_n);
        b.rst_n.bind(por_n); b.por_n.bind(por_n);
        c.rst_n.bind(a.out_n); c.por_n.bind(por_n); // on the reset that a drives
    }
};

struct tbBase : public sc_module
{
    a2cReset rst_n{ "rst_n", A2C_RESET_OUTPUT };
    a2cReset por_n{ "por_n", A2C_RESET_OUTPUT };
    SC_HAS_PROCESS(tbBase);
    explicit tbBase(sc_module_name n) : sc_module(n) { SC_THREAD(test); }
    virtual void run() = 0;
    void test() { run(); check(true, "the test ran to its end"); sc_stop(); }
};

struct tbCore : public tbBase
{
    box x{ "x" };
    bool hold;
    explicit tbCore(sc_module_name n, bool h) : tbBase(n), hold(h)
    {
        x.rst_n.bind(rst_n);
        x.por_n.bind(por_n);
        x.a.ownReset = &rst_n;
        if (hold) rst_n.assertReset();
    }
    void run() override
    {
        if (hold) {
            wait(20, SC_NS);
            same(x.a.starts, 0, "a held reset keeps its block stopped");
            same(x.a.lambdas, 1, "the lambda ran once before the run");
            same(x.b.starts, 1, "a block on another reset runs");
            same(x.c.starts, 0, "a block on an output reset of a stopped block is stopped");
            rst_n.releaseReset();
            wait(1, SC_NS);
            same(x.a.starts, 1, "the block starts at the release");
            same(x.c.starts, 1, "and so does the block on its output reset");
            return;
        }
        check(a2cResetFactory::find("tb.x.a.rst_n") == &x.a.rst_n, "find() takes the full name");
        wait(35, SC_NS);
        leaf &a = x.a, &b = x.b, &c = x.c;
        same(a.countAtStart, 0, "the lambda ran before the first thread");
        same(a.starts, 1, "one start with no reset");
        same(a.count, 3, "count runs");
        same(a.warmReg.value, 5, "an object keeps its constructed value at the start");
        a.warmReg.value = a.porReg.value = 5;
        std::vector<bool> seen;
        a.rst_n.observe([&](bool l) { seen.push_back(l); });

        rst_n.assertReset();
        check(a.rst_n.asserted() && !a.por_n.asserted(), "the level is set when assertReset() returns");
        check(a.out_n.asserted(), "an output reset follows its block");
        same(a.count, 0, "the lambda ran at the assert");
        same(a.history, 3, "state of the other reset survives");
        same(a.warmReg.value, 0, "a client on this reset clears");
        same(a.porReg.value, 5, "a client on the other reset does not");
        same(a.h.sets, 2, "the lambda of a helper module runs");
        same(a.spawnedAlive, 0, "a thread created during the run has ended");
        same(b.count, 3, "a block on another reset is not touched");
        same(c.count, 0, "a block on the output reset is reset");
        wait(20, SC_NS);
        same(a.starts, 1, "nothing runs during the reset");
        same(a.count, 0, "nothing counts during the reset");
        a.kick.notify();
        wait(1, SC_NS);
        same(a.methods, 0, "a method does not run during the reset");

        por_n.assertReset();
        same(a.lambdas, 3, "the lambda runs again for the second reset");
        same(a.history, 0, "with both resets asserted");
        rst_n.releaseReset();
        wait(5, SC_NS);
        same(a.starts, 1, "still in reset while one is asserted");
        por_n.releaseReset();
        same(a.methods, 1, "the method runs once at the release, for its event during the reset");
        wait(1, SC_NS);
        same(a.starts, 2, "started from the top at the last release");
        same(a.h.starts, 2, "so did the helper's thread");
        same(a.spawned, 2, "and its thread was created again");
        same(a.spawnedAlive, 1, "one of them is alive");
        same(x.f.starts, 1, "a block with resets: {} runs on");
        wait(20, SC_NS);
        same(a.count, 2, "count runs from the reset value");
        const int m = a.methods;
        a.kick.notify();
        wait(1, SC_NS);
        same(a.methods, m + 1, "a method runs after the reset");
        check(seen == std::vector<bool>{ true, false }, "an observer sees each change");

        a.self.notify();
        wait(5, SC_NS);
        check(a.rst_n.asserted(), "a block can ask for its own reset");
        same(a.returned, 0, "and its thread does not return from the call");
        const int n = a.methods;
        rst_n.releaseReset();
        wait(1, SC_NS);
        same(a.starts, 3, "it starts again");
        same(a.methods, n, "a method with no event does not run at the release");
    }
};

struct src : public sc_module, public unit
{
    a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };
    req_ack_out<word, word> out{ "out" };
    bool stay;
    int sent = 0, answered = 0, cut = 0;
    bool pause = false;
    sc_event go;
    uint32_t last = 0;
    SC_HAS_PROCESS(src);
    src(sc_module_name n, bool far) : sc_module(n), unit("src", name()), stay(far)
    {
        SC_THREAD(run);
        reset.onAssert([this] { sent = answered = 0; });
        if (far) reset.allowFarReset(out);
    }
    void run()
    {
        while (true) {
            word r, a;
            r.v = ++sent;
            out->req(r, a);
            if (stay && a.v == 0) { ++cut; wait(10, SC_NS); continue; }
            check(a.v == r.v + 100, std::format("answer {} belongs to request {}", a.v, r.v));
            last = a.v;
            ++answered;
            if (pause) wait(go);
        }
    }
};

struct dst : public sc_module, public unit
{
    a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };
    req_ack_in<word, word> in{ "in" };
    int idle;
    SC_HAS_PROCESS(dst);
    dst(sc_module_name n, int idle_) : sc_module(n), unit("dst", name()), idle(idle_)
    {
        SC_THREAD(run);
        reset.onAssert([] {});
    }
    void run()
    {
        while (true) {
            word r, a;
            if (idle) wait(idle, SC_NS);
            in->reqReceive(r);
            wait(10, SC_NS);
            a.v = r.v + 100;
            in->ack(a);
        }
    }
};

struct tbChannel : public tbBase
{
    std::string mode;
    channel ch{ "ch" };
    src s;
    dst d;
    tbChannel(sc_module_name n, const std::string &m)
        : tbBase(n), mode(m), s("s", m.starts_with("far")), d("d", m.starts_with("offered") ? 40 : 0)
    {
        ch.nested = m == "farNested";
        s.out(ch);
        d.in(ch);
        s.rst_n.bind(rst_n);
        d.rst_n.bind(por_n);
    }
    void run() override
    {
        wait(15, SC_NS); // request 2 is taken and not answered
        if (mode == "both") {
            // One end after the other, as with two reset synchronisers.
            rst_n.assertReset();
            wait(12, SC_NS); // d answers a request that no longer exists
            por_n.assertReset();
            wait(5, SC_NS);
            por_n.releaseReset();
            rst_n.releaseReset();
            wait(15, SC_NS);
            same(s.answered, 1, "traffic runs again from the start");
        } else if (mode == "offered") {
            check(ch.isActive(), "a request is offered and not taken");
            rst_n.assertReset();
            check(!ch.isActive(), "it is withdrawn when its sender resets");
            rst_n.releaseReset();
            wait(1, SC_NS);
            por_n.assertReset();
            check(ch.isActive(), "it is kept when the receiver resets");
            por_n.releaseReset();
            wait(60, SC_NS);
            same(s.answered, 1, "and is taken after the release");
        } else if (mode.starts_with("far")) {
            por_n.assertReset();
            wait(1, SC_NS);
            same(s.cut, 1, "the blocked call returned with no result");
            por_n.releaseReset();
            wait(40, SC_NS);
            check(s.answered >= 3, "traffic goes on with the restarted block");
        } else if (mode == "srcOnly" || mode == "dstOnly") {
            a2cReset &r = mode == "srcOnly" ? rst_n : por_n;
            r.assertReset();
            wait(5, SC_NS);
            r.releaseReset();
            wait(30, SC_NS);
        } else if (mode == "partial") {
            a2cResetFactory::refusePartial("this run cannot follow a partial reset");
            rst_n.assertReset();
            wait(5, SC_NS);
            rst_n.releaseReset();
            wait(30, SC_NS);
        } else if (mode == "whole") {
            a2cResetFactory::refusePartial("this run cannot follow a partial reset");
            por_n.assertReset();
            wait(2, SC_NS);
            rst_n.assertReset();
            rst_n.releaseReset();
            por_n.releaseReset();
            wait(15, SC_NS);
            same(s.answered, 1, "a reset of every block, one net after the other, is accepted");
        } else if (mode == "idle") {
            // d is answering, and s waits. Bring both to where nothing is offered.
            s.pause = true;
            wait(10, SC_NS);
            check(!ch.isActive(), "nothing is offered");
            por_n.assertReset();
            s.pause = false;
            s.go.notify();
            wait(20, SC_NS);
            check(ch.isActive(), "a request made while the receiver is in reset waits");
            const int before = s.answered;
            por_n.releaseReset();
            wait(15, SC_NS);
            same(s.answered, before + 1, "and is answered after the release");
        } else if (mode == "offeredBoth") {
            check(ch.isActive(), "a request is offered and not taken");
            rst_n.assertReset();
            por_n.assertReset();
            check(!ch.isActive(), "it is cleared when both ends reset");
            rst_n.releaseReset();
            por_n.releaseReset();
            wait(60, SC_NS);
            same(s.answered, 1, "traffic runs again from the start");
        }
    }
};

// Two copies of src behind a tee.
struct pair_ : public sc_module, public unit
{
    a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };
    req_ack_out<word, word> out{ "out" };
    src pri, sec;
    channel priCh{ "priCh" }, secCh{ "secCh" };
    req_ack_in<word, word> priIn{ "priIn" }, secIn{ "secIn" };
    a2cResetRelay tee{ { &priIn, &secIn }, { &out } };
    int starts = 0, clears = 0;
    pair_(sc_module_name n, bool priFar, bool secFar) : sc_module(n), unit("pair", name()), pri("pri", priFar), sec("sec", secFar)
    {
        pri.rst_n.bind(rst_n);
        sec.rst_n.bind(rst_n);
        pri.out(priCh);
        priIn(priCh);
        sec.out(secCh);
        secIn(secCh);
        tee.thread("outTee", [this] { run(); });
        tee.onAssert([this] { ++clears; });
    }
    void run()
    {
        ++starts;
        while (true) {
            word a, b, r;
            priIn->reqReceive(a);
            secIn->reqReceive(b);
            check(a.v == b.v, std::format("both copies ask {}", a.v));
            out->req(a, r);
            priIn->ack(r);
            secIn->ack(r);
        }
    }
};

struct tbTee : public tbBase
{
    std::string mode;
    channel ch{ "ch" };
    pair_ p;
    dst d;
    tbTee(sc_module_name n, const std::string &m) : tbBase(n), mode(m), p("p", m != "teeNoFar", m != "teeNoFar" && m != "teeOneFar"), d("d", 0)
    {
        p.out(ch);
        d.in(ch);
        p.rst_n.bind(rst_n);
        d.rst_n.bind(por_n);
        if (m == "teeHeld") por_n.assertReset();
    }
    void run() override
    {
        wait(15, SC_NS); // request 2 has passed through the tee and is open
        if (mode == "teeHeld") {
            same(p.starts, 0, "a tee is stopped while a block at one side is held in reset");
            por_n.releaseReset();
            wait(15, SC_NS);
            same(p.pri.answered, 1, "and starts with it");
        } else if (mode == "teeBoth") {
            rst_n.assertReset();
            por_n.assertReset();
            wait(5, SC_NS);
            rst_n.releaseReset();
            wait(5, SC_NS);
            same(p.starts, 1, "the tee waits for the block at the other side");
            por_n.releaseReset();
            wait(15, SC_NS);
            same(p.starts, 2, "and then starts again");
            same(p.pri.answered, 1, "traffic runs again from the start");
        } else {
            por_n.assertReset();
            wait(5, SC_NS);
            same(p.pri.cut, 1, "the call of the first copy returned");
            same(p.sec.cut, 1, "the call of the second copy returned");
            same(p.clears, 1, "the tee cleared what it held");
            por_n.releaseReset();
            wait(60, SC_NS);
            check(p.pri.answered >= 3, "traffic goes on through the tee");
            same(p.pri.answered, p.sec.answered, "in both copies");
        }
    }
};

struct tbPlain : public tbBase
{
    std::string mode;
    plain p{ "p" };
    struct once : public sc_module, public unit
    {
        a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };
        SC_HAS_PROCESS(once);
        explicit once(sc_module_name n) : sc_module(n), unit("once", name()) { SC_THREAD(run); reset.onAssert([] {}); }
        void run() {}
    } o{ "o" };
    tbPlain(sc_module_name n, const std::string &m) : tbBase(n), mode(m)
    {
        p.rst_n.bind(rst_n);
        o.rst_n.bind(por_n);
        if (m == "heldNoLambda") rst_n.assertReset();
    }
    void run() override
    {
        wait(5, SC_NS);
        same(p.starts, 1, "a block with no lambda starts with the run");
        if (mode == "heldNoLambda") {
            rst_n.releaseReset();
            wait(5, SC_NS);
            same(p.starts, 1, "and the release does not start it again");
        } else if (mode == "noLambda") {
            rst_n.assertReset();
            wait(30, SC_NS);
        } else if (mode == "returned") {
            por_n.assertReset();
            wait(30, SC_NS);
        } else if (mode == "lateLambda") {
            p.reset.onAssert([] {});
            wait(30, SC_NS);
        } else if (mode == "notDriver") {
            p.rst_n.assertReset();
            wait(30, SC_NS);
        }
    }
};

// No state lambda anywhere, so the library adds no process to the design.
template <class T> struct tbNone : public tbBase
{
    T p{ "p" };
    explicit tbNone(sc_module_name n) : tbBase(n) { p.rst_n.bind(rst_n); }
    static int modules(const std::vector<sc_object *> &objs)
    {
        int n = 0;
        for (sc_object *o : objs)
            if (dynamic_cast<sc_module *>(o)) n += 1 + modules(o->get_child_objects());
        return n;
    }
    void run() override
    {
        same(modules(sc_get_top_level_objects()), 2, "no module is added");
        wait(1, SC_NS);
        rst_n.assertReset();
        wait(30, SC_NS);
        rst_n.releaseReset();
        wait(1, SC_NS);
        same(p.starts, 2, "a block with noState() starts again");
    }
};

// The parts of a block that act at an assert, in the order they act.
struct ordered : public sc_module, public unit
{
    a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };
    a2cReset out_n{ "out_n", A2C_RESET_OUTPUT };
    std::string &trace;
    bool holdOut = false;
    int starts = 0;
    struct cleared : public a2cResetClient
    {
        std::string &trace;
        explicit cleared(std::string &t) : trace(t) {}
        void resetClear(const a2cResets &) override { trace += "client "; }
    } obj{ trace };
    SC_HAS_PROCESS(ordered);
    ordered(sc_module_name n, std::string &t) : sc_module(n), unit("ordered", name()), trace(t)
    {
        SC_THREAD(run);
        reset.onAssert([this] { trace += "lambda "; if (holdOut) out_n.assertReset(); });
        rst_n.observe([this](bool l) { trace += l ? "observer " : "released "; });
    }
    void run() { ++starts; while (true) wait(5, SC_NS); }
};

struct wrapper : public sc_module, public unit
{
    a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };
    int starts = 0;
    std::string seen;
    SC_HAS_PROCESS(wrapper);
    explicit wrapper(sc_module_name n) : sc_module(n), unit("wrapper", name())
    {
        SC_THREAD(run);
        reset.handleReset([this](const a2cResets &rst, bool inReset) { seen += rst.asserted(rst_n) && inReset ? '1' : '0'; });
    }
    void run() { ++starts; while (true) wait(5, SC_NS); }
};

// Used by several blocks. It holds a count for each.
struct pool : public a2cResetClient
{
    std::map<const sc_object *, int> held;
    pool() : a2cResetClient(a2cResetShared{}) {}
    void take() { ++held[a2cResetFactory::callerBlock()]; }
    void resetClear(const a2cResets &rst) override { held.erase(rst.block()); }
};

struct user : public sc_module, public unit
{
    a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };
    pool &p;
    SC_HAS_PROCESS(user);
    user(sc_module_name n, pool &p_) : sc_module(n), unit("user", name()), p(p_) { SC_THREAD(run); reset.onAssert([] {}); }
    void run() { p.take(); wait(); }
};

struct late : public sc_module // drives a reset from the last callback before the run
{
    a2cReset &rst;
    late(sc_module_name n, a2cReset &r) : sc_module(n), rst(r) {}
    void start_of_simulation() override { rst.assertReset(); }
};

struct tbParts : public tbBase
{
    std::string trace;
    pool shared;
    ordered o{ "o", trace }, below{ "below", trace };
    wrapper w{ "w" };
    user u1{ "u1", shared }, u2{ "u2", shared };
    late l{ "l", por_n };
    explicit tbParts(sc_module_name n) : tbBase(n)
    {
        o.rst_n.bind(rst_n);
        below.rst_n.bind(o.out_n);
        w.rst_n.bind(rst_n);
        u1.rst_n.bind(rst_n);
        u2.rst_n.bind(por_n);
    }
    void run() override
    {
        wait(2, SC_NS);
        same(shared.held.size(), 1u, "assertReset() in start_of_simulation() holds the block");
        por_n.releaseReset();
        wait(2, SC_NS);
        same(shared.held.size(), 2u, "until the release");
        trace.clear();
        w.seen.clear();
        rst_n.assertReset();
        same(trace, "client lambda client lambda observer observer ", "in each block its objects clear and its lambda runs, then observers");
        same(shared.held.size(), 1u, "a shared object clears what this block held");
        check(shared.held.count(&u2), "and keeps the rest");
        rst_n.releaseReset();
        same(w.seen, "10", "a handler sees each change");
        same(w.starts, 1, "its processes are left alone");

        o.out_n.assertReset();
        check(below.rst_n.asserted(), "a block drives its output");
        rst_n.assertReset();
        rst_n.releaseReset();
        check(!below.rst_n.asserted(), "and does not once it has been reset");
        o.holdOut = true;
        rst_n.assertReset();
        rst_n.releaseReset();
        check(below.rst_n.asserted() && !o.rst_n.asserted(), "unless its lambda drives it again");
        o.out_n.releaseReset();
        check(!below.rst_n.asserted(), "until it releases it");
    }
};

struct tbLoop : public tbBase // a block on its own output reset
{
    std::string trace;
    ordered o{ "o", trace };
    explicit tbLoop(sc_module_name n) : tbBase(n) { o.rst_n.bind(o.out_n); }
    void run() override
    {
        wait(2, SC_NS);
        o.out_n.assertReset();
        wait(2, SC_NS);
        check(!o.rst_n.asserted(), "a block that resets itself comes out of reset");
        same(o.starts, 2, "and starts again");
    }
};

int sc_main(int argc, char **argv)
{
    logging::GetInstance().setDefaultVerbosity(VERBOSITY_MEDIUM);
    const std::string mode = argc > 1 ? argv[1] : "core";
    std::unique_ptr<tbBase> tb;
    if (mode == "core" || mode == "hold") tb = std::make_unique<tbCore>("tb", mode == "hold");
    else if (mode == "none") tb = std::make_unique<tbNone<plain>>("tb");
    else if (mode == "noState") tb = std::make_unique<tbNone<stateless>>("tb");
    else if (mode == "noLambda" || mode == "heldNoLambda" || mode == "returned" || mode == "lateLambda" || mode == "notDriver") tb = std::make_unique<tbPlain>("tb", mode);
    else if (mode.starts_with("tee")) tb = std::make_unique<tbTee>("tb", mode);
    else if (mode == "parts") tb = std::make_unique<tbParts>("tb");
    else if (mode == "loop") tb = std::make_unique<tbLoop>("tb");
    else tb = std::make_unique<tbChannel>("tb", mode);
    sc_start(1, SC_US);
    std::cout << "failures " << failures << " exit " << errorCode::getExitCode() << std::endl;
    return failures != 0 || errorCode::getExitCode() > 0;
}
"""

# Scenario to the text its run must print. A scenario with an error text must
# also fail.
PASSING = {
    'core': None,
    'hold': None,
    'heldNoLambda': None,
    'both': 'tb.ch: open transaction cleared, both ends reset: v:2',
    'offered': None,
    'far': None,
    'teeFar': None,
    'teeBoth': 'tb.ch: open transaction cleared, both ends reset: v:2',
    'teeHeld': None,
    'noState': None,
    'farNested': None,
    'idle': None,
    'offeredBoth': None,
    'whole': 'tb.ch: open transaction cleared, both ends reset: v:2',
    'parts': None,
    'loop': None,
}
FAILING = {
    'noLambda': '[tb.p] a reset reached this block during the run, and it has registered no state lambda',
    'none': '[tb.p] a reset reached this block during the run, and it has registered no state lambda',
    'returned': '[tb.o.run] this thread has returned, so a reset cannot start it again',
    'lateLambda': '[tb.p] reset.onAssert() is called in the constructor',
    'notDriver': '[tb.p.rst_n] only the block or testbench that drives a reset can assert or release it',
    'srcOnly': '[tb.ch] tb.s was reset with a transaction open, and tb.d was not: v:2',
    'dstOnly': '[tb.ch] tb.d was reset with a transaction open, and tb.s was not: v:2',
    'teeNoFar': 'tb.d was reset with a transaction open, and tb.p.pri was not: v:2',
    'teeOneFar': 'tb.d was reset with a transaction open, and tb.p.pri was not: v:2',
    'partial': 'a reset reached tb.s and not tb.d, and this run cannot follow a partial reset',
}


def main():
    with tempfile.TemporaryDirectory() as tmpdir:
        probe = buildProbe(tmpdir, PROBE_SRC)
        if not os.path.exists(probe):
            print(f"FAIL: probe did not build: {probe}")
            return 1

        def run(mode):
            env = dict(os.environ, LD_LIBRARY_PATH=os.environ.get('SYSTEMC_LIBDIR', ''))
            try:
                return subprocess.run([probe, mode], capture_output=True, text=True, timeout=60, env=env)
            except subprocess.TimeoutExpired:
                return subprocess.CompletedProcess(mode, 0, '', 'did not end within 60 s')

        failed = 0
        with ThreadPoolExecutor() as pool:
            results = dict(zip([*PASSING, *FAILING], pool.map(run, [*PASSING, *FAILING])))
        for mode, result in results.items():
            text = {**PASSING, **FAILING}[mode]
            ok = (result.returncode != 0) == (mode in FAILING) and result.stdout != ''
            ok = ok and (text is None or text in result.stdout)
            ok = ok and (mode in FAILING or 'PASS: ' in result.stdout and 'the test ran to its end' in result.stdout)
            print(f"{'PASS' if ok else 'FAIL'}: {mode}")
            if not ok:
                failed = 1
                print(result.stdout[-4000:], result.stderr[-1000:])
        return failed


if __name__ == '__main__':
    sys.exit(main())
