#!/usr/bin/env python3
"""setCycleTransaction() site pass (pysrc/migrateCycleTransactionSite.py, migrate
level 1).

One fixture per row of the pass's table: calls it leaves, thread-start calls it
moves into end_of_elaboration() (creating the override, or appending to one
that exists), and calls it reports as TODO_CYCLE_DECL_SITE. Every moved file
is run a second time to show the pass changes nothing more. Two real-code
checks: the pass on the pre-#269 versions of the examples #269 hand-ported
gives the same moves, and the pass over every stamped example and fixture
project in this repository reports nothing and changes nothing.
"""

import os
import re
import subprocess
import sys

from _addrctl_helpers import base_dir

import migrateYaml
from pysrc.migrateCommon import isSkippedDir
from pysrc.migrateCycleTransactionSite import (_File, classifyFile, migrateFile,
                                              renderCycleDeclSiteReport, CycleDeclSiteReport,
                                              ReportItem, ADVISORY_CYCLE_DECL_SITE)
from pysrc.processYaml import CURRENT_MIGRATE_LEVEL

FAILURES = []


def check(cond, msg):
    print(("PASS: " if cond else "FAIL: ") + msg)
    if not cond:
        FAILURES.append(msg)


CLASS = """// GENERATED_CODE_BEGIN --template=classDecl
SC_MODULE(blk), public blockBase
{
public:
    blk(sc_module_name n);
    // GENERATED_CODE_END
    void run(void);
};

blk::blk(sc_module_name n) : sc_module(n), blockBase("blk", name())
{
    SC_THREAD(run);
}
"""


def _leaves(name, text):
    new, applied, todos = migrateFile(text)
    check(new is None and not applied and not todos, f"leave: {name} ({applied} {todos})")


def _todo(name, text, reason):
    new, applied, todos = migrateFile(text)
    check(new is None and not applied and len(todos) == 1 and reason in todos[0][2],
          f"TODO: {name} ({todos})")


def _moves(name, text, expected):
    new, applied, todos = migrateFile(text)
    check(new == expected and applied and not todos, f"move: {name} ({applied} {todos})")
    if new != expected and new is not None:
        print(new)
    if new is not None:
        again = migrateFile(new)
        check(again == (None, [], []), f"idempotent: a second run on {name} changes nothing")


def test_leave():
    _leaves("constructor", CLASS.replace("    SC_THREAD(run);\n",
                                         "    SC_THREAD(run);\n    out->setCycleTransaction(PORTTYPE_OUT);\n"))
    for fn in ("before_end_of_elaboration", "end_of_elaboration"):
        _leaves(fn + "()", CLASS + f"void blk::{fn}()\n{{\n    if (cfg) {{\n"
                                   f"        out->setCycleTransaction(PORTTYPE_OUT);\n    }}\n}}\n")
    _leaves("inline end_of_elaboration()", CLASS.replace(
        "    void run(void);\n",
        "    void end_of_elaboration() override { out->setCycleTransaction( PORTTYPE_OUT ); }\n    void run(void);\n"))
    _leaves("a forwarding override", "struct thunk : portBase {\n"
            "    void setCycleTransaction(portType t) override { m_up->setCycleTransaction(t); }\n};\n")


THREAD = CLASS + """
// the thread's comment
void blk::run(void)
{
    out->setCycleTransaction(PORTTYPE_OUT);
    in->setCycleTransaction();   // both sides
    while (true) {
        wait();
    }
}
"""

THREAD_MOVED = CLASS.replace("    // GENERATED_CODE_END\n", "    // GENERATED_CODE_END\n    void end_of_elaboration() override;\n") + """
// The per-beat ports declare it before the run starts, as the channel asserts.
void blk::end_of_elaboration()
{
    out->setCycleTransaction(PORTTYPE_OUT);
    in->setCycleTransaction();   // both sides
}

// the thread's comment
void blk::run(void)
{
    while (true) {
        wait();
    }
}
"""


def test_move():
    _moves("thread start, override created (declaration and definition)", THREAD, THREAD_MOVED)

    inline = ("SC_MODULE(blk)\n{\n    SC_CTOR(blk) { SC_THREAD(run); }\n"
              "    void run(void)\n    {\n        this->out->setCycleTransaction(PORTTYPE_OUT);\n"
              "        wait();\n    }\n};\n")
    inlineMoved = ("SC_MODULE(blk)\n{\n    SC_CTOR(blk) { SC_THREAD(run); }\n"
                   "    // The per-beat ports declare it before the run starts, as the channel asserts.\n"
                   "    void end_of_elaboration() override\n    {\n"
                   "        this->out->setCycleTransaction(PORTTYPE_OUT);\n    }\n\n"
                   "    void run(void)\n    {\n        wait();\n    }\n};\n")
    _moves("in-class thread, inline override created", inline, inlineMoved)

    existing = THREAD.replace("    void run(void);\n", "    void run(void);\n    void end_of_elaboration() override;\n") + \
        "void blk::end_of_elaboration()\n{\n    a->setCycleTransaction(PORTTYPE_IN);\n}\n"
    existingMoved = existing.replace(
        "void blk::run(void)\n{\n    out->setCycleTransaction(PORTTYPE_OUT);\n    in->setCycleTransaction();   // both sides\n",
        "void blk::run(void)\n{\n").replace(
        "    a->setCycleTransaction(PORTTYPE_IN);\n}\n",
        "    a->setCycleTransaction(PORTTYPE_IN);\n    out->setCycleTransaction(PORTTYPE_OUT);\n"
        "    in->setCycleTransaction();   // both sides\n}\n")
    _moves("existing override gets the calls appended", existing, existingMoved)

    oneLine = CLASS.replace("    void run(void);\n",
                            "    void end_of_elaboration() override { a->setCycleTransaction(PORTTYPE_IN); }\n    void run(void);\n") + \
        "void blk::run(void)\n{\n    out->setCycleTransaction(PORTTYPE_OUT);\n    wait();\n}\n"
    oneLineMoved = oneLine.replace(
        "{ a->setCycleTransaction(PORTTYPE_IN); }",
        "{ a->setCycleTransaction(PORTTYPE_IN); out->setCycleTransaction(PORTTYPE_OUT); }").replace(
        "{\n    out->setCycleTransaction(PORTTYPE_OUT);\n    wait();", "{\n    wait();")
    _moves("one-line existing override gets the call appended", oneLine, oneLineMoved)

    helper = CLASS.replace("    void run(void);\n", "    void run(void);\n    void init(void);\n") + \
        "void blk::init(void)\n{\n    out->setCycleTransaction(PORTTYPE_OUT);\n}\n\n" \
        "void blk::run(void)\n{\n    init();\n    wait();\n}\n"
    new, applied, todos = migrateFile(helper)
    check(new is not None and not todos and applied and applied[0][2] == "blk::init"
          and "void blk::init(void)\n{\n}\n" in new and "    init();\n    wait();" in new,
          f"move: a helper called only at the start of a thread ({applied} {todos})")


def test_todo():
    body = lambda stmts: CLASS + "void blk::run(void)\n{\n" + stmts + "}\n"
    _todo("start_of_simulation()", CLASS + "void blk::start_of_simulation()\n{\n    out->setCycleTransaction(PORTTYPE_OUT);\n}\n",
          "start_of_simulation")
    _todo("after a wait", body("    wait();\n    out->setCycleTransaction(PORTTYPE_OUT);\n"), "not at the start")
    _todo("inside a condition", body("    if (x) {\n        out->setCycleTransaction(PORTTYPE_OUT);\n    }\n"),
          "condition or loop")
    _todo("inside a loop", body("    for (int i = 0; i < 2; i++) {\n        out->setCycleTransaction(PORTTYPE_OUT);\n    }\n"),
          "condition or loop")
    _todo("after another port call", body("    in->read(d);\n    out->setCycleTransaction(PORTTYPE_OUT);\n"),
          "not at the start")
    _todo("in a helper called twice", CLASS + "void blk::init(void)\n{\n    out->setCycleTransaction(PORTTYPE_OUT);\n}\n"
          "void blk::run(void)\n{\n    init();\n    init();\n}\n", "helper init()")
    _todo("in a helper called after a wait", CLASS + "void blk::init(void)\n{\n    out->setCycleTransaction(PORTTYPE_OUT);\n}\n"
          "void blk::run(void)\n{\n    wait();\n    init();\n}\n", "not called at the start of a thread")
    _todo("in a free function a thread calls", CLASS + "void helper(port_t &out)\n{\n    out->setCycleTransaction(PORTTYPE_OUT);\n}\n"
          "void blk::run(void)\n{\n    helper(o);\n}\n", "not a member function")
    _todo("in a lambda", body("    auto f = [this]() {\n        out->setCycleTransaction(PORTTYPE_OUT);\n    };\n"),
          "lambda")
    _todo("in a GENERATED_CODE region", body("    // GENERATED_CODE_BEGIN --template=x\n"
                                             "    out->setCycleTransaction(PORTTYPE_OUT);\n    // GENERATED_CODE_END\n"),
          "GENERATED_CODE region")
    _todo("a port expression", body("    rd(0)->setCycleTransaction(PORTTYPE_OUT);\n"), "an expression")
    _todo("a non-literal argument", body("    out->setCycleTransaction(side);\n"), "argument 'side'")
    _todo("a statement sharing its line", body("    out->setCycleTransaction(PORTTYPE_OUT); wait();\n"),
          "shares its line")
    new, applied, todos = migrateFile(CLASS + "void blk::run(void)\n{\n    out->setCycleTransaction(PORTTYPE_OUT);\n")
    check(new is None and not applied and len(todos) == 1 and todos[0][0] == 0
          and "cannot be parsed" in todos[0][2], f"TODO: a file it cannot parse is reported whole ({todos})")
    eoeElsewhere = THREAD.replace("    void run(void);\n", "    void run(void);\n    void end_of_elaboration() override;\n")
    new, applied, todos = migrateFile(eoeElsewhere)
    check(new is None and len(todos) == 2 and "defined in another file" in todos[0][2],
          "TODO: end_of_elaboration() declared but defined in another file")


INLINE = """SC_MODULE(blk)
{
    SC_CTOR(blk)
    {
        SC_THREAD(run);
    }
    void run(void)
    {
        out->setCycleTransaction(PORTTYPE_OUT);
        wait();
    }
};
"""
INLINE_MOVED = """SC_MODULE(blk)
{
    SC_CTOR(blk)
    {
        SC_THREAD(run);
    }
    // The per-beat ports declare it before the run starts, as the channel asserts.
    void end_of_elaboration() override
    {
        out->setCycleTransaction(PORTTYPE_OUT);
    }

    void run(void)
    {
        wait();
    }
};
"""


def test_thread_rule():
    """A call moves only from a thread its own class's constructor registers,
    unconditionally, with no preprocessor line before it and no
    dont_initialize() (the module docstring's rule)."""
    _moves("positive control for the variants below", INLINE, INLINE_MOVED)
    ctor = "        SC_THREAD(run);\n"
    _todo("registered by another class only",
          "SC_MODULE(a)\n{\n    SC_CTOR(a) { SC_THREAD(run); }\n    void run(void) { wait(); }\n};\n"
          + INLINE.replace(ctor, "        SC_METHOD(tick);\n"),
          "not registered as a thread in the constructor of blk")
    _todo("registered inside an if", INLINE.replace(ctor, "        if (en) {\n    " + ctor + "        }\n"),
          "registered inside a condition")
    _todo("registered inside a loop", INLINE.replace(ctor, "        for (int i = 0; i < 1; i++) {\n    " + ctor + "        }\n"),
          "registered inside a condition")
    _todo("registered inside a lambda", INLINE.replace(ctor, "        auto f = [this]() {\n    " + ctor + "        };\n        f();\n"),
          "registered inside a condition")
    _todo("a preprocessor line before the registration",
          INLINE.replace(ctor, "#ifdef WITH_RUN\n" + ctor + "#endif\n"), "preprocessor line")
    _todo("an unrelated #define before the registration",
          INLINE.replace(ctor, "#define X 1\n" + ctor), "preprocessor line")
    _todo("dont_initialize() after the registration",
          INLINE.replace(ctor, ctor + "        sensitive << ev;\n        dont_initialize();\n"), "dont_initialize")
    check(migrateFile(INLINE.replace(ctor, ctor + "        SC_METHOD(tick);\n        dont_initialize();\n"))[1] != [],
          "a dont_initialize() that belongs to the next process does not stop the move")
    _todo("two constructors", INLINE.replace("    SC_CTOR(blk)\n", "    blk(int x) : sc_module(\"b\") {}\n    SC_CTOR(blk)\n"),
          "more than one constructor")
    elsewhere = ("SC_MODULE(blk)\n{\n    blk(sc_module_name n);\n    void run(void)\n    {\n"
                 "        out->setCycleTransaction(PORTTYPE_OUT);\n    }\n};\n")
    new, applied, todos, advisories = classifyFile(elsewhere, {"run"})
    check(new is None and not applied and not advisories and len(todos) == 1
          and "neither registered as a thread nor called" in todos[0][2],
          f"TODO: constructor not in this file, and another project file registers run() ({todos} {advisories})")
    _todo("registered twice", INLINE.replace(ctor, ctor + ctor), "registered more than once")
    early = "can return, throw or jump before it registers run()"
    _todo("an early return before the registration", INLINE.replace(ctor, "        if (!en) return;\n" + ctor), early)
    _todo("an early return in braces before the registration",
          INLINE.replace(ctor, "        if (!en) {\n            return;\n        }\n" + ctor), early)
    _todo("a throw before the registration", INLINE.replace(ctor, "        if (!en) throw 1;\n" + ctor), early)
    _todo("a goto before the registration", INLINE.replace(ctor, "        if (!en) goto done;\n" + ctor + "    done:;\n"), early)
    check(migrateFile(INLINE.replace(ctor, ctor + "        if (!en) return;\n"))[1] != [],
          "a return after the registration does not stop the move")


def test_preprocessor_and_ports():
    _todo("#if 0 around the thread", INLINE.replace("    void run(void)\n", "#if 0\n    void run(void)\n")
          .replace("        wait();\n    }\n", "        wait();\n    }\n#endif\n"), "#if, #ifdef or #ifndef region")
    _todo("#ifdef around the call", INLINE.replace("        out->setCycleTransaction(PORTTYPE_OUT);\n",
                                                   "#ifdef A\n        out->setCycleTransaction(PORTTYPE_OUT);\n#endif\n"),
          "#if, #ifdef or #ifndef region")
    guarded = "#ifndef BLK_H\n#define BLK_H\n" + INLINE + "#endif\n"
    _moves("an include guard is not a region", guarded,
           "#ifndef BLK_H\n#define BLK_H\n" + INLINE_MOVED + "#endif\n")
    ptr = INLINE.replace("    void run(void)\n", "    portBase *p = nullptr;\n"
                         "    void start_of_simulation() override { p = &out; }\n    void run(void)\n")
    _todo("a member pointer start_of_simulation() assigns",
          ptr.replace("out->setCycleTransaction", "p->setCycleTransaction"), "pointer or is assigned")
    _todo("a member assigned in code", INLINE.replace("    void run(void)\n",
                                                      "    void bind() { q = other; }\n    void run(void)\n")
          .replace("out->setCycleTransaction", "q->setCycleTransaction"), "pointer or is assigned")
    _todo("reached through another object", INLINE.replace("out->setCycleTransaction", "obj->out->setCycleTransaction"),
          "reached through another object")


def test_bases():
    """The created override does not chain, so it is created only over
    sc_module, blockBase and the generated <class>Base."""
    derived = INLINE.replace("SC_MODULE(blk)\n", "class blk : public base\n").replace("    SC_CTOR(blk)\n", "public:\n    blk(sc_module_name n) : base(n)\n")
    _todo("a user base class", derived, "derives from base")
    _todo("a template base", INLINE.replace("SC_MODULE(blk)\n", "SC_MODULE(blk), public helper<int>\n"), "derives from helper<int>")
    allowed = INLINE.replace("SC_MODULE(blk)\n", "SC_MODULE(blk), public blockBase, public blkBase\n")
    _moves("sc_module, blockBase and blkBase", allowed,
           INLINE_MOVED.replace("SC_MODULE(blk)\n", "SC_MODULE(blk), public blockBase, public blkBase\n"))
    param = "template<typename CFG>\n" + INLINE.replace("SC_MODULE(blk)\n", "SC_MODULE(blk), public blockBase, public blkBase<CFG>\n")
    _moves("the generated parameterized base blkBase<CFG>", param,
           "template<typename CFG>\n" + INLINE_MOVED.replace("SC_MODULE(blk)\n", "SC_MODULE(blk), public blockBase, public blkBase<CFG>\n"))
    _todo("another template base named like it", INLINE.replace("SC_MODULE(blk)\n", "SC_MODULE(blk), public blkBaseX<int>\n"),
          "derives from blkBaseX<int>")
    plain = INLINE.replace("SC_MODULE(blk)\n", "class blk : public sc_core::sc_module\n").replace("    SC_CTOR(blk)\n", "public:\n    SC_CTOR(blk)\n")
    _moves("a qualified sc_module base", plain,
           INLINE_MOVED.replace("SC_MODULE(blk)\n", "class blk : public sc_core::sc_module\n").replace("    SC_CTOR(blk)\n", "public:\n    SC_CTOR(blk)\n"))
    withEoe = derived.replace("    void run(void)\n", "    void end_of_elaboration() override\n    {\n        base::end_of_elaboration();\n    }\n    void run(void)\n")
    new, applied, todos = migrateFile(withEoe)
    check(new is not None and applied and not todos and
          "        base::end_of_elaboration();\n        out->setCycleTransaction(PORTTYPE_OUT);\n" in new,
          f"an existing override in a derived class gets the call appended ({todos})")


def _eoeBody(text):
    f = _File(text)
    (o, c), = [(o, c) for o, c in f.blocks if f.heads[o].kind == "function"
               and f.heads[o].name.rsplit("::", 1)[-1] == "end_of_elaboration"]
    return _statements(text[o + 1:c].splitlines())


def test_order():
    """Moved calls land in the order they run: threads in registration order,
    then each thread's statements and helper calls in order."""
    helperFirst = ("SC_MODULE(blk)\n{\n    SC_CTOR(blk) { SC_THREAD(run); }\n"
                   "    void init(void)\n    {\n        p->setCycleTransaction(PORTTYPE_OUT);\n    }\n"
                   "    void run(void)\n    {\n        q->setCycleTransaction(PORTTYPE_IN);\n"
                   "        init();\n        wait();\n    }\n};\n")
    new, applied, todos = migrateFile(helperFirst)
    check(new is not None and not todos and _eoeBody(new) == [
        "q->setCycleTransaction(PORTTYPE_IN);", "p->setCycleTransaction(PORTTYPE_OUT);"],
          f"a helper defined above its thread: the thread's call, then the helper's ({applied})")
    twoThreads = ("SC_MODULE(blk)\n{\n    SC_CTOR(blk) { SC_THREAD(b); SC_THREAD(a); }\n"
                  "    void a(void)\n    {\n        x->setCycleTransaction(PORTTYPE_IN);\n        wait();\n    }\n"
                  "    void b(void)\n    {\n        y->setCycleTransaction(PORTTYPE_OUT);\n        wait();\n    }\n};\n")
    new, applied, todos = migrateFile(twoThreads)
    check(new is not None and not todos and _eoeBody(new) == [
        "y->setCycleTransaction(PORTTYPE_OUT);", "x->setCycleTransaction(PORTTYPE_IN);"],
          f"SC_THREAD(b); SC_THREAD(a); with a defined first: b's call, then a's ({applied})")
    check(migrateFile(new) == (None, [], []), "idempotent: the reordered file changes nothing more")
    staysFirst = helperFirst.replace("        q->setCycleTransaction(PORTTYPE_IN);\n",
                                     "        q->setCycleTransaction(PORTTYPE_IN);\n").replace(
        "    void init(void)\n", "    void bind() { q = other; }\n    void init(void)\n")
    new, applied, todos = migrateFile(staysFirst)
    check(new is None and not applied and len(todos) == 2 and "runs before it cannot be moved" in todos[0][2] + todos[1][2],
          f"a helper's call that runs after a call that stays in the thread is not moved ({todos})")


def test_more_todo_reasons():
    body = lambda stmts: CLASS + "void blk::run(void)\n{\n" + stmts + "}\n"
    call = "    out->setCycleTransaction(PORTTYPE_OUT);\n"
    _todo("class not defined in this file",
          "blk::blk(sc_module_name n) : sc_module(n)\n{\n    SC_THREAD(run);\n}\n"
          "void blk::run(void)\n{\n" + call + "}\n", "class blk is not defined in this file")
    eoeDef = "void blk::end_of_elaboration()\n{\n    a->setCycleTransaction(PORTTYPE_IN);\n}\n"
    new, applied, todos = migrateFile(body(call) + eoeDef + eoeDef)
    check(new is None and not applied and len(todos) == 1 and "defined more than once" in todos[0][2],
          f"TODO: end_of_elaboration() defined twice ({todos})")
    _todo("end_of_elaboration() in a generated region",
          body(call) + "// GENERATED_CODE_BEGIN --template=x\n" + eoeDef + "// GENERATED_CODE_END\n",
          "end_of_elaboration() is in a GENERATED_CODE region")
    _todo("end_of_elaboration() with return",
          body(call) + "void blk::end_of_elaboration()\n{\n    if (x) return;\n}\n", "returns early")
    _todo("no user region", INLINE.replace("    void run(void)\n",
                                           "    // GENERATED_CODE_BEGIN --template=x\n    void run(void)\n    // GENERATED_CODE_END\n"),
          "no user region")
    _todo("helper defined twice", CLASS + "void blk::init(void)\n{\n" + call + "}\n"
          "void blk::init(int x)\n{\n}\nvoid blk::run(void)\n{\n    init();\n}\n", "defined more than once")
    _todo("a trailing /* comment", body("    out->setCycleTransaction(PORTTYPE_OUT); /* declare\n       early */\n    wait();\n"),
          "/* */ comment")
    _todo("a closed /* */ comment on the line", body("    out->setCycleTransaction(PORTTYPE_OUT); /* x */\n"), "/* */ comment")
    _todo("braceless for", body("    for (int i = 0; i < 2; i++)\n    " + call), "braceless")
    _todo("braceless if", body("    if (x)\n    " + call), "braceless")
    _todo("braceless else", body("    if (x) wait();\n    else\n    " + call), "braceless")
    _todo("a helper called from a braceless if", CLASS + "void blk::init(void)\n{\n" + call + "}\n"
          "void blk::run(void)\n{\n    if (x)\n        init();\n}\n", "condition, loop or block")
    new, applied, todos = migrateFile(body("    a->setCycleTransaction(\n        PORTTYPE_IN);\n" + call + "    wait();\n"))
    check(new is None and not applied and len(todos) == 2 and "spans lines" in todos[0][2]
          and "not at the start" in todos[1][2], f"TODO: a call after one that stays is not moved ({todos})")
    new, applied, todos = migrateFile(body("    out->setCycleTransaction(PORTTYPE_OUT); /* x */\n"
                                           "    in->setCycleTransaction(PORTTYPE_IN);\n"))
    check(new is None and not applied and len(todos) == 2 and "runs before it cannot be moved" in todos[1][2],
          f"TODO: a movable call after a TODO in the same function stays, keeping their order ({todos})")
    _leaves("a call in an SC_CTOR body",
            "SC_MODULE(blk)\n{\n    SC_CTOR(blk)\n    {\n        chan->setCycleTransaction(PORTTYPE_OUT);\n"
            "        SC_THREAD(run);\n    }\n    void run(void) { wait(); }\n};\n")


CTHREAD = INLINE.replace("        SC_THREAD(run);\n", "        SC_CTHREAD(run, clk.pos());\n")


def test_cthread():
    """SC_CTHREAD(fn, clock) registers a thread like SC_THREAD(fn)."""
    _moves("thread registered with SC_CTHREAD", CTHREAD,
           INLINE_MOVED.replace("        SC_THREAD(run);\n", "        SC_CTHREAD(run, clk.pos());\n"))
    _todo("SC_CTHREAD with dont_initialize()",
          CTHREAD.replace("        SC_CTHREAD(run, clk.pos());\n",
                          "        SC_CTHREAD(run, clk.pos());\n        dont_initialize();\n"), "dont_initialize")
    helper = ("SC_MODULE(blk)\n{\n    SC_CTOR(blk) { SC_CTHREAD(run, clk.pos()); }\n"
              "    void init(void)\n    {\n        p->setCycleTransaction(PORTTYPE_OUT);\n    }\n"
              "    void run(void)\n    {\n        init();\n        wait();\n    }\n};\n")
    new, applied, todos = migrateFile(helper)
    check(new is not None and not todos and applied and applied[0][2] == "blk::init",
          f"move: a helper called at the start of an SC_CTHREAD thread ({applied} {todos})")


# The review example: a helper class whose declarePorts() only a module's
# end_of_elaboration() calls.
HELPER_CLASS = """struct ports_t
{
    void declarePorts()
    {
%s    }
};

SC_MODULE(blk)
{
    ports_t ports_;
    SC_CTOR(blk) { SC_THREAD(run); }
    void end_of_elaboration() override { ports_.declarePorts(); }
    void run(void)
    {
        wait();
    }
};
"""


def _advisory(name, text, count, reason=""):
    new, applied, todos, advisories = classifyFile(text)
    check(new is None and not applied and not todos and len(advisories) == count
          and all(reason in a[2] for a in advisories),
          f"advisory: {name} ({todos} {advisories})")


def test_advisory():
    """A call that stays in a function no process reaches in its file is an
    advisory; one a thread, method or start_of_simulation() reaches stays a
    TODO."""
    oneEach = "        rd->setCycleTransaction(PORTTYPE_IN);\n        wr->setCycleTransaction(PORTTYPE_IN);\n"
    _advisory("a helper only end_of_elaboration() calls, one call per line", HELPER_CLASS % oneEach, 2,
              "it is in declarePorts(), which no thread")
    _advisory("two calls sharing a line",
              HELPER_CLASS % "        rd->setCycleTransaction(PORTTYPE_IN); wr->setCycleTransaction(PORTTYPE_IN);\n",
              2, "shares its line")
    _advisory("a port expression", HELPER_CLASS % "        rd(0)->setCycleTransaction(PORTTYPE_IN);\n", 1,
              "an expression")
    _advisory("a helper's helper", HELPER_CLASS.replace("    void declarePorts()\n", "    void more()\n    {\n"
              "        x->setCycleTransaction(PORTTYPE_IN);\n    }\n    void declarePorts()\n")
              % "        more();\n", 1, "it is in more(), which no thread")
    fromThread = (HELPER_CLASS % oneEach).replace("        wait();\n", "        ports_.declarePorts();\n        wait();\n")
    new, applied, todos, advisories = classifyFile(fromThread)
    check(new is None and len(todos) == 2 and not advisories,
          f"TODO: the same helper also called from a thread ({todos} {advisories})")
    inLambda = (HELPER_CLASS % oneEach).replace("        wait();\n", "        auto f = [this]() { ports_.declarePorts(); };\n        wait();\n")
    check(len(classifyFile(inLambda)[2]) == 2, "TODO: the helper called from a lambda inside a thread")
    for kind, reg in (("SC_METHOD", "SC_METHOD(run);"), ("sc_spawn", "sc_core::sc_spawn(sc_bind(&blk::run, this));")):
        spawned = (HELPER_CLASS % oneEach).replace("SC_THREAD(run);", reg).replace(
            "        wait();\n", "        ports_.declarePorts();\n")
        check(len(classifyFile(spawned)[2]) == 2, f"TODO: the helper called from a process registered with {kind}")
    sos = (HELPER_CLASS % oneEach).replace("    void run(void)\n",
                                           "    void start_of_simulation() override { ports_.declarePorts(); }\n    void run(void)\n")
    check(len(classifyFile(sos)[2]) == 2, "TODO: the helper called from start_of_simulation()")
    new, applied, todos, advisories = classifyFile(HELPER_CLASS % oneEach, {"declarePorts"})
    check(len(todos) == 2 and not advisories, "TODO: another project file registers the function as a process")
    report = CycleDeclSiteReport(projectName="p", advisories=[ReportItem(ADVISORY_CYCLE_DECL_SITE, "m.cppm:5", "x")])
    text = renderCycleDeclSiteReport(report, False)
    check(report.clean and "  advisory:\n    m.cppm:5  ADVISORY_CYCLE_DECL_SITE  x" in text,
          "an advisory is rendered and keeps the report clean")


def _stays(name, text, processes=(), advisory=True, reason=""):
    new, applied, todos, advisories = classifyFile(text, processes, advisory)
    check(new is None and not applied and todos and not advisories and all(reason in t[2] for t in todos),
          f"TODO, not advisory: {name} ({todos} {advisories})")


def test_lambda():
    """A call inside a lambda is a TODO wherever the lambda sits: it may be
    spawned or stored and run after elaboration."""
    _stays("sc_spawn lambda in a constructor",
           "SC_MODULE(blk)\n{\n    SC_CTOR(blk)\n    {\n        sc_core::sc_spawn([this]() {\n"
           "            p->setCycleTransaction(PORTTYPE_IN);\n            wait();\n        });\n    }\n};\n",
           reason="inside a lambda")
    _stays("sc_spawn lambda in end_of_elaboration()",
           "SC_MODULE(blk)\n{\n    SC_CTOR(blk) {}\n    void end_of_elaboration() override\n    {\n"
           "        sc_core::sc_spawn([this]() {\n            p->setCycleTransaction(PORTTYPE_IN);\n        });\n    }\n};\n",
           reason="inside a lambda")
    _stays("lambda in a helper only end_of_elaboration() calls",
           HELPER_CLASS % "        auto f = [this]() {\n            rd->setCycleTransaction(PORTTYPE_IN);\n        };\n",
           reason="inside a lambda")


DECLARE = "    void declare()\n    {\n        p->setCycleTransaction(PORTTYPE_IN);\n    }\n"


def test_indirect():
    """A function that may run through an indirect call counts as reached, so
    its calls stay TODOs."""
    mod = lambda ctor, extra="": ("SC_MODULE(blk)\n{\n" + extra + "    SC_CTOR(blk) { " + ctor + " }\n"
                                  + DECLARE + "    void run(void)\n    {\n        wait();\n    }\n};\n")
    _advisory("control: declare() that nothing reaches", mod("SC_THREAD(run);"), 1, "it is in declare()")
    _stays("called from a lambda stored in a std::function",
           mod("cb_ = [this]() { declare(); }; SC_THREAD(run);", "    std::function<void()> cb_;\n"))
    _stays("its address taken as &blk::declare", mod("cb_ = &blk::declare; SC_THREAD(run);", "    void (blk::*cb_)();\n"))
    _stays("passed to std::bind", mod("regs.onWrite(std::bind(&blk::declare, this));"))
    _stays("passed as an argument without a call", mod("onWrite(declare); SC_THREAD(run);"))
    _stays("a #define that registers a thread",
           "#define REG_THREAD(f) SC_THREAD(f)\n" + mod("REG_THREAD(run);"))
    _stays("a multi-line #define that spawns",
           "#define SPAWN(f) \\\n    sc_core::sc_spawn(f)\n" + mod("SC_THREAD(run);"))
    splitH = ("SC_MODULE(blk), public blockBase\n{\npublic:\n    blk(sc_module_name n);\n    void run(void);\n"
              "    void init(void)\n    {\n        p->setCycleTransaction(PORTTYPE_OUT);\n    }\n};\n")
    _stays("a legacy .h (advisories only in a .cppm)", splitH, {"run"}, advisory=False)
    _stays("an unported pair's .cpp", HELPER_CLASS % "        rd->setCycleTransaction(PORTTYPE_IN);\n", advisory=False)
    new, applied, todos, advisories = classifyFile(
        "struct ports_t\n{\n    void declarePorts()\n    {\n        rd->setCycleTransaction(PORTTYPE_IN);\n    }\n};\n",
        {"run", "start_of_simulation"})
    check(not todos and len(advisories) == 1,
          "not detected (documented): a helper a thread in another file calls is still an advisory")


DERIVED = "\nstruct blk2 : public blk\n{\n    void end_of_elaboration() override { other(); }\n};\n"


def test_derived():
    """A class another class in the file derives from keeps its calls: the
    derived class's end_of_elaboration() would hide the one the pass writes."""
    _todo("a derived class defines end_of_elaboration() without the base's", INLINE + DERIVED, "class blk2 in this file derives from blk")
    _todo("a derived class without end_of_elaboration()", INLINE + "\nclass blk2 : public blk {};\n", "derives from blk")
    _todo("a derived SC_MODULE", INLINE + "\nSC_MODULE(blk2), public blk\n{\n};\n", "derives from blk")
    existing = INLINE.replace("    void run(void)\n", "    void end_of_elaboration() override\n    {\n    }\n    void run(void)\n")
    _todo("a derived class, the base has end_of_elaboration()", existing + DERIVED, "derives from blk")
    _todo("an export macro before the derived class's name",
          INLINE + "\nclass A2C_API blk2 : public blk\n{\n    void end_of_elaboration() override {}\n};\n",
          "class blk2 in this file derives from blk")
    _todo("a base list the pass cannot read that names the class",
          INLINE + "\ntemplate <>\nstruct wrap<blk>\n{\n};\n", "cannot be read and name blk")
    for name, other in (("an alignas struct", "struct alignas(16) buf_t\n{\n    int x;\n};\n"),
                        ("an export-macro class without bases", "class A2C_API util_t\n{\n};\n"),
                        ("an attribute", "struct [[nodiscard]] res_t\n{\n};\n"),
                        ("a template specialization", "template <>\nstruct std::hash<cfg_t>\n{\n"
                                                      "    size_t operator()(const cfg_t&) const { return 0; }\n};\n")):
        _moves(f"an unrelated class does not stop the move: {name}", other + INLINE, other + INLINE_MOVED)
    names = [_File(s).heads[min(_File(s).blocks)[0]].name for s in (
        "struct alignas(16) buf_t\n{\n};\n", "class A2C_API util_t\n{\n};\n",
        "struct [[nodiscard]] res_t final : public x\n{\n};\n")]
    check(names == ["buf_t", "util_t", "res_t"], f"the class name is read past attributes and export macros ({names})")
    _todo("a base that names the class in a template argument",
          INLINE + "\nstruct blk2 : public std::conditional<true, blk, int>::type\n{\n};\n", "derives from blk")
    _moves("a class whose name only starts with the base's", INLINE + "\nstruct blk2 : public blkX\n{\n};\n",
           INLINE_MOVED + "\nstruct blk2 : public blkX\n{\n};\n")


# The model files arch2code#269 ported by hand, at the commit before it.
PRE_269 = "df03b1d2^1"
PORTED = ["examples/axiDemo/model/consumer.cppm", "examples/axiDemo/model/producer.cppm",
          "examples/axiSocketMaster/model/consumer.cppm", "examples/axiSocketSlave/model/producer.cppm",
          "examples/nested/model/consumer.cppm", "examples/nested/model/producer.cppm",
          "unittest/fixtures/clockgen-link-loss/model/producer.cppm"]


def _statements(lines):
    """Code lines in order, comments and blank lines dropped, for comparing the
    pass's output with a hand port."""
    out = [re.sub(r"//.*", "", l).strip() for l in lines]
    return [l for l in out if l]


def _split(text):
    """(end_of_elaboration() body statements in order, the rest of the file's
    statements in order with the override's declaration and definition
    removed)."""
    f = _File(text)
    eoe = [(o, c) for o, c in f.blocks if f.heads[o].kind == "function"
           and f.heads[o].name.rsplit("::", 1)[-1] == "end_of_elaboration"]
    assert len(eoe) == 1, f"{len(eoe)} end_of_elaboration() definitions"
    o, c = eoe[0]
    body = _statements(text[o + 1:c].splitlines())
    first, last = f.lineOf(f.heads[o].namePos), f.lineOf(c)
    rest = [l for i, l in enumerate(f.lines) if not first <= i <= last
            and not re.fullmatch(r"\s*void end_of_elaboration\(\) override;\s*", l)]
    return body, _statements(rest)


def test_pre_269_examples():
    old = subprocess.run(["git", "-C", base_dir, "cat-file", "-e", PRE_269], capture_output=True)
    if old.returncode != 0:
        print(f"SKIP: {PRE_269} is not in this clone")
        return
    for path in PORTED:
        pre = subprocess.run(["git", "-C", base_dir, "show", f"{PRE_269}:{path}"],
                             capture_output=True, text=True, check=True).stdout
        new, applied, todos = migrateFile(pre)
        with open(os.path.join(base_dir, path)) as f:
            ported = f.read()
        ok = new is not None and not todos
        if ok:
            newBody, newRest = _split(new)
            portedBody, portedRest = _split(ported)
        check(ok and newBody == portedBody,
              f"{path}: end_of_elaboration() holds the calls #269 moved by hand, in its order "
              f"({len(applied)} moved, {todos})")
        check(ok and newRest == portedRest,
              f"{path}: the rest of the file matches #269's hand port line for line")


def _tracked():
    """Paths git tracks, so scratch copies other suites make are not scanned."""
    out = subprocess.run(["git", "-C", base_dir, "ls-files", "examples", "verif", "unittest"],
                         capture_output=True, text=True, check=True).stdout
    return [os.path.join(base_dir, p) for p in out.splitlines()]


def test_repository_projects_are_clean():
    tracked = _tracked()
    roots = set()
    for path in tracked:
        if not path.endswith(".yaml"):
            continue
        with open(path, errors="replace") as f:
            text = f.read()
        m = re.search(r"^dirs:\s*\n\s+root:\s*(\S+)", text, re.M)
        if re.search(r"^yamlFormat:", text, re.M) and m:
            roots.add(os.path.realpath(os.path.join(os.path.dirname(path), m.group(1))))
    files = {p for p in tracked if p.endswith((".cppm", ".cpp", ".h"))
             and any(os.path.realpath(p).startswith(r + os.sep) for r in roots)
             and not any(isSkippedDir(d) for d in os.path.relpath(p, base_dir).split(os.sep)[:-1])}
    hits = 0
    for path in sorted(files):
        with open(path, errors="surrogateescape") as f:
            text = f.read()
        if "setCycleTransaction" not in text:
            continue
        hits += 1
        new, applied, todos = migrateFile(text)
        check(new is None and not applied and not todos,
              f"{os.path.relpath(path, base_dir)}: nothing to move or report ({applied} {todos})")
    check(hits > 0, f"the scan reached files that call setCycleTransaction ({hits})")


def test_registry():
    check(sorted(migrateYaml.MIGRATE_LEVEL_PASSES) == list(range(1, CURRENT_MIGRATE_LEVEL + 1)),
          "MIGRATE_LEVEL_PASSES lists every level up to CURRENT_MIGRATE_LEVEL")
    check([p[0] for p in migrateYaml.MIGRATE_LEVEL_PASSES[1]] == ["setCycleTransaction sites"],
          "level 1 holds exactly its released pass; a later pass goes in a new level")


if __name__ == "__main__":
    test_leave()
    test_move()
    test_todo()
    test_thread_rule()
    test_preprocessor_and_ports()
    test_bases()
    test_order()
    test_more_todo_reasons()
    test_cthread()
    test_advisory()
    test_derived()
    test_lambda()
    test_indirect()
    test_pre_269_examples()
    test_repository_projects_are_clean()
    test_registry()
    print(f"\n{len(FAILURES)} failure(s)" if FAILURES else "\nall setCycleTransaction site checks passed")
    sys.exit(1 if FAILURES else 0)
