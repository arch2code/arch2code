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
from pysrc.migrateCycleTransactionSite import migrateFile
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
    _todo("in a free function", "void helper(port_t &out)\n{\n    out->setCycleTransaction(PORTTYPE_OUT);\n}\n",
          "not a member function")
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


# The model files arch2code#269 ported by hand, at the commit before it.
PRE_269 = "df03b1d2^1"
PORTED = ["examples/axiDemo/model/consumer.cppm", "examples/axiDemo/model/producer.cppm",
          "examples/axiSocketMaster/model/consumer.cppm", "examples/axiSocketSlave/model/producer.cppm",
          "examples/nested/model/consumer.cppm", "examples/nested/model/producer.cppm",
          "unittest/fixtures/clockgen-link-loss/model/producer.cppm"]


def _code(text):
    """Statement lines without comments, blank lines or the declaration order
    inside the class, for comparing the pass's output with a hand port."""
    lines = [re.sub(r"//.*", "", l).rstrip() for l in text.splitlines()]
    return sorted(l for l in lines if l.strip())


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
        check(new is not None and not todos and _code(new) == _code(ported),
              f"{path}: the pass gives the moves #269 made by hand ({len(applied)} moved, {todos})")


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


if __name__ == "__main__":
    test_leave()
    test_move()
    test_todo()
    test_pre_269_examples()
    test_repository_projects_are_clean()
    test_registry()
    print(f"\n{len(FAILURES)} failure(s)" if FAILURES else "\nall setCycleTransaction site checks passed")
    sys.exit(1 if FAILURES else 0)
