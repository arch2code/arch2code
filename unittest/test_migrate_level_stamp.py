#!/usr/bin/env python3
"""migrateLevel stamp (`make migrate`).

migrateYaml.stampMigrateLevel writes the single top-level migrateLevel: line:
it inserts it after yamlFormat: (first in a child-only file without one), or
replaces the value of the one already there, never lowers a higher one, and
changes nothing else. The make migrate recipe runs it last, with --db, and it
writes the stamp only when every level pass is clean (no TODO, no change still
to make); items of other steps fail the run but do not block the stamp. A run
that ends without it deletes the database it built with the gate relaxed. The recipe checks copy
examples/helloWorld into a scratch directory and run make migrate there; two
of them use a builder root whose migrateYaml.py swaps the level passes for a
stub pass.
"""

import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time

from _addrctl_helpers import base_dir, test_dir
from _tmp_helpers import remove_tree

import migrateYaml
from pysrc.processYaml import CURRENT_MIGRATE_LEVEL

L = CURRENT_MIGRATE_LEVEL
FAILURES = []


def check(cond, msg):
    print(("PASS: " if cond else "FAIL: ") + msg)
    if not cond:
        FAILURES.append(msg)


def _stamp(text):
    """(exit status, text after the stamp) for a project file holding text."""
    with tempfile.TemporaryDirectory(dir=test_dir) as tmp:
        path = os.path.join(tmp, 'project.yaml')
        with open(path, 'w') as f:
            f.write(text)
        rc = migrateYaml.stampMigrateLevel(path)
        with open(path) as f:
            return rc, f.read()


BODY = """# comment before the sentinel
yamlFormat: 2
projectName: p   # trailing comment
dirs:
    root: ..
somethingElse:
    migrateLevel: 9
"""


def test_stamp_text():
    rc, out = _stamp(BODY)
    check(rc == 0 and out == BODY.replace("yamlFormat: 2\n", f"yamlFormat: 2\nmigrateLevel: {L}\n"),
          "inserted after yamlFormat:, the nested migrateLevel: key and the rest untouched")
    rc2, out2 = _stamp(out)
    check(rc2 == 0 and out2 == out, "a second stamp changes nothing")
    old = BODY.replace("yamlFormat: 2\n", "yamlFormat: 2\nprojectFiles: []\nmigrateLevel: 0   # old\n")
    rc, out = _stamp(old)
    check(rc == 0 and out == old.replace("migrateLevel: 0   # old", f"migrateLevel: {L}   # old")
          and len(re.findall(r"^migrateLevel:", out, re.M)) == 1,
          "an existing value is replaced in place, not duplicated")
    rc, out = _stamp("projectName: p\n")
    check(rc == 0 and out == f"migrateLevel: {L}\nprojectName: p\n",
          "no yamlFormat: line (a child-only project file): inserted as the first line")
    rc, out = _stamp("---\nprojectName: p\n")
    check(rc == 0 and out == f"---\nmigrateLevel: {L}\nprojectName: p\n",
          "no yamlFormat: line: inserted after a leading document marker")
    high = f"yamlFormat: 2\nmigrateLevel: {L + 1}\n"
    rc, out = _stamp(high)
    check(rc != 0 and out == high, "a level above the builder's is not lowered")
    two = "yamlFormat: 2\nmigrateLevel: 0\nmigrateLevel: 0\n"
    rc, out = _stamp(two)
    check(rc != 0 and out == two, "two migrateLevel: lines: refused, file unchanged")
    rc, out = _stamp("projectName: p\nyamlFormat: 2")
    check(rc == 0 and out == f"projectName: p\nyamlFormat: 2\nmigrateLevel: {L}\n",
          "yamlFormat: as the last line without a newline")


class _Report:
    def __init__(self, applied=(), manual=()):
        self.projectName = "stub"
        self.applied = list(applied)
        self.manual = list(manual)

    @property
    def clean(self):
        return not self.manual


def test_read_only_change_blocks():
    """A read-only run whose pass would still change a file is unclean; the
    same report on a writing run is clean."""
    saved = migrateYaml.MIGRATE_LEVEL_PASSES
    try:
        for applied, manual, write, expect in (([], [], False, True), (["x"], [], False, False),
                                               (["x"], [], True, True), ([], ["t"], True, False)):
            migrateYaml.MIGRATE_LEVEL_PASSES = {
                1: [("stub", lambda prj, write=False: _Report(applied, manual), lambda r, w: "stub")]}
            failures = []
            got = migrateYaml._runLevelPasses(failures, None, "db", write)
            check(got == expect and not failures,
                  f"applied={applied} manual={manual} write={write}: clean is {expect}")
    finally:
        migrateYaml.MIGRATE_LEVEL_PASSES = saved


def _topLevelEnv(env=None):
    """The environment of a make typed at a shell: make unittest runs the
    suites under make, whose MAKELEVEL and MAKEFLAGS would make each make
    below a sub-make."""
    env = dict(os.environ if env is None else env, NO_COLOR='1')
    for name in ('MAKELEVEL', 'MAKEFLAGS', 'MFLAGS', 'MAKEOVERRIDES'):
        env.pop(name, None)
    return env


def _make(project, target, root=base_dir, env=None):
    """target may hold several words (goals and VAR=value)."""
    env = _topLevelEnv(env)
    return subprocess.run(['make', '-C', os.path.join(project, 'rundir'), f'REPO_ROOT={project}',
                           f'A2C_ROOT={root}', '-j8', *target.split()],
                          capture_output=True, text=True, timeout=600, env=env)


def _copyHelloWorld(tmp):
    project = os.path.join(tmp, 'helloWorld')
    shutil.copytree(os.path.join(base_dir, 'examples', 'helloWorld'), project,
                    ignore=shutil.ignore_patterns('*.db', '.*.db', '.gen', 'build'))
    return project, os.path.join(project, 'arch', 'yaml', 'project.yaml')


def _unstamp(prjFile, stamped):
    with open(prjFile, 'w') as f:
        f.write(stamped.replace(f"migrateLevel: {L}\n", ""))


def _gateStops(project, root=base_dir):
    """make db on the copy, with the builder root make migrate used, stops at
    the migrateLevel gate."""
    result = _make(project, 'db', root)
    return result.returncode != 0 and "is at migrateLevel: 0, but this builder" in result.stdout + result.stderr


THREAD_HEAD = "void consumer::consumerInRdyVld(void)\n{\n"
LOOP_CALL = ("    while (false) {\n"
             "        rdyVldIn->setCycleTransaction(PORTTYPE_IN);\n"
             "    }\n")


def test_recipe():
    tmp = tempfile.mkdtemp(prefix='migrate_level_stamp_', dir=test_dir)
    try:
        project = os.path.join(tmp, 'helloWorld')
        shutil.copytree(os.path.join(base_dir, 'examples', 'helloWorld'), project,
                        ignore=shutil.ignore_patterns('*.db', '.*.db', '.gen', 'build'))
        prjFile = os.path.join(project, 'arch', 'yaml', 'project.yaml')
        with open(prjFile) as f:
            stamped = f.read()
        check(f"\nmigrateLevel: {L}\n" in stamped, "the example is stamped")

        with open(prjFile, 'w') as f:
            f.write(stamped.replace(f"migrateLevel: {L}\n", ""))
        result = _make(project, 'migrate')
        with open(prjFile) as f:
            after = f.read()
        check("is at migrateLevel: 0; this make migrate run brings it" in result.stdout,
              "the recipe's make db on the level-0 project warns instead of stopping")
        check(result.returncode == 0 and after == stamped,
              f"a clean make migrate writes the stamp and nothing else ({result.stdout[-400:]})")

        with open(prjFile, 'w') as f:
            f.write(stamped.replace(f"migrateLevel: {L}\n", "migrateLevel: 0\n"))
        result = _make(project, 'migrate')
        with open(prjFile) as f:
            after = f.read()
        check(result.returncode == 0 and after == stamped, "a lower stamp is replaced, not duplicated")

        model = os.path.join(project, 'model', 'consumer.cppm')
        with open(model) as f:
            text = f.read()
        check(THREAD_HEAD in text, "the fixture thread is where the test expects it")
        with open(model, 'w') as f:
            f.write(text.replace(THREAD_HEAD, THREAD_HEAD + LOOP_CALL))
        with open(prjFile, 'w') as f:
            f.write(stamped.replace(f"migrateLevel: {L}\n", ""))
        result = _make(project, 'migrate')
        out = result.stdout + result.stderr
        with open(prjFile) as f:
            after = f.read()
        check(result.returncode != 0 and "TODO_CYCLE_DECL_SITE" in out and "migrateLevel" not in after,
              "a TODO left by the pass fails make migrate and writes no stamp")
        check(not os.path.exists(os.path.join(project, 'helloWorld.db')),
              "the failed make migrate deletes the database it built with the gate relaxed")
        check(_gateStops(project), "make db after the failed make migrate stops at the gate")

        env = dict(os.environ, A2C_MIGRATING='1')
        result = _make(project, 'db', env=env)
        check(result.returncode != 0 and "is at migrateLevel: 0, but this builder" in result.stdout,
              "A2C_MIGRATING=1 exported from the environment does not relax the gate")
        result = _make(project, 'db A2C_MIGRATING=1')
        check(result.returncode != 0 and "is at migrateLevel: 0, but this builder" in result.stdout,
              "make db A2C_MIGRATING=1 typed at the top level does not relax the gate")

        for value, relaxed in (('0', False), ('1', True)):
            # A sub-make of a recipe: MAKELEVEL above 0, the value on its
            # command line. Only 1 relaxes the gate.
            env = dict(_topLevelEnv(), MAKELEVEL='1')
            result = subprocess.run(['make', '-C', os.path.join(project, 'rundir'), f'REPO_ROOT={project}',
                                     f'A2C_ROOT={base_dir}', 'db', f'A2C_MIGRATING={value}'],
                                    capture_output=True, text=True, timeout=600, env=env)
            warned = result.returncode == 0 and "this make migrate run brings it" in result.stdout
            stopped = result.returncode != 0 and "is at migrateLevel: 0, but this builder" in result.stdout
            check(warned if relaxed else stopped,
                  f"a sub-make's db A2C_MIGRATING={value} {'relaxes' if relaxed else 'does not relax'} the gate")
            if os.path.exists(os.path.join(project, 'helloWorld.db')):
                os.remove(os.path.join(project, 'helloWorld.db'))

        result = _make(project, 'migrate run')
        out = result.stdout + result.stderr
        check(result.returncode != 0 and "make migrate must run on its own" in out
              and "migrateYaml.py" not in out and not os.path.exists(os.path.join(project, 'helloWorld.db')),
              "make migrate run stops before anything runs, asking for make migrate on its own")
    finally:
        remove_tree(tmp)


def test_recipe_other_todo():
    """An item of another migrate step (here TODO_UNMANIFESTED_SRC_DIR) still
    fails make migrate, but the level passes are clean, so it stamps, keeps
    the database, and make db passes the gate."""
    tmp = tempfile.mkdtemp(prefix='migrate_level_other_', dir=test_dir)
    try:
        project, prjFile = _copyHelloWorld(tmp)
        with open(prjFile) as f:
            stamped = f.read()
        _unstamp(prjFile, stamped)
        extra = os.path.join(project, 'model', 'extra')
        os.makedirs(extra)
        with open(os.path.join(extra, 'helper.cpp'), 'w') as f:
            f.write("int helper() { return 0; }\n")
        result = _make(project, 'migrate')
        out = result.stdout + result.stderr
        with open(prjFile) as f:
            after = f.read()
        check(result.returncode != 0 and "TODO_UNMANIFESTED_SRC_DIR" in out and after == stamped,
              f"another step's TODO fails make migrate, which still stamps ({out[-400:]})")
        check(os.path.exists(os.path.join(project, 'helloWorld.db')), "the stamped run keeps its database")
        result = _make(project, 'db')
        check(result.returncode == 0 and "migrateLevel" not in result.stdout + result.stderr,
              "make db after it passes the gate")

        model = os.path.join(project, 'model', 'consumer.cppm')
        with open(model) as f:
            text = f.read()
        with open(model, 'w') as f:
            f.write(text.replace(THREAD_HEAD, THREAD_HEAD + LOOP_CALL))
        _unstamp(prjFile, stamped)
        result = _make(project, 'migrate')
        out = result.stdout + result.stderr
        with open(prjFile) as f:
            after = f.read()
        check(result.returncode != 0 and "TODO_CYCLE_DECL_SITE" in out and "migrateLevel" not in after
              and "migrateLevel: not stamped" in out,
              "with a level-pass TODO as well, make migrate writes no stamp")
        check(not os.path.exists(os.path.join(project, 'helloWorld.db')), "and deletes the database")
    finally:
        remove_tree(tmp)


# A helper class whose member only end_of_elaboration() would call.
HELPER = ("struct ports_t\n{\n    void declarePorts()\n    {\n"
          "        rd->setCycleTransaction(PORTTYPE_IN);\n    }\n};\n")


def test_project_level_advisory():
    """Through moveCycleTransactionSites on a built database: a helper in a
    user .h that nothing reaches is an advisory and the stamp check passes;
    the same helper in a legacy block pair (the sweep's TODO_PORT files) is a
    TODO and the stamp check fails."""
    from pysrc.migrateCycleTransactionSite import moveCycleTransactionSites
    from pysrc.processYaml import projectOpen
    tmp = tempfile.mkdtemp(prefix='migrate_level_advisory_', dir=test_dir)
    try:
        project, prjFile = _copyHelloWorld(tmp)
        result = _make(project, 'db')
        db = os.path.join(project, 'helloWorld.db')
        check(result.returncode == 0 and os.path.exists(db), f"make db on the copy ({result.stdout[-300:]})")
        model = os.path.join(project, 'model')
        with open(os.path.join(model, 'ports.h'), 'w') as f:
            f.write("#pragma once\n" + HELPER)
        report = moveCycleTransactionSites(projectOpen(db))
        check(not report.manual and [a.location for a in report.advisories] == ["model/ports.h:6"]
              and report.clean,
              f"a user .h helper only end_of_elaboration() could call is an advisory ({report.manual} {report.advisories})")
        check(migrateYaml._levelPassesClean(db) == migrateYaml.RC_CLEAN, "and the stamp check passes")

        os.remove(os.path.join(model, 'ports.h'))
        for ext in ('h', 'cpp'):
            text = subprocess.run(['git', '-C', base_dir, 'show',
                                   f'{LEGACY_PAIR_COMMIT}:examples/helloWorld/model/consumer.{ext}'],
                                  capture_output=True, text=True, check=True).stdout
            if ext == 'h':
                text = HELPER + text
            with open(os.path.join(model, f'consumer.{ext}'), 'w') as f:
                f.write(text)
        report = moveCycleTransactionSites(projectOpen(db))
        check([m.location for m in report.manual] == ["model/consumer.h:5"] and not report.advisories,
              f"the same helper in a legacy block pair is a TODO ({report.manual} {report.advisories})")
        check(migrateYaml._levelPassesClean(db) == migrateYaml.RC_TODO, "and the stamp check fails")
    finally:
        remove_tree(tmp)


# Printed by the first sweep, which runs after the recipe set its traps.
TRAPPED = "=== setCycleTransaction() sites"


def test_recipe_interrupted():
    """Ctrl-C or SIGTERM to make migrate's process group, after its first
    sweep: the database goes, no stamp is written, and make db stops."""
    tmp = tempfile.mkdtemp(prefix='migrate_level_signal_', dir=test_dir)
    try:
        project, prjFile = _copyHelloWorld(tmp)
        with open(prjFile) as f:
            stamped = f.read()
        for sig in (signal.SIGINT, signal.SIGTERM):
            _unstamp(prjFile, stamped)
            log = os.path.join(tmp, f'migrate_{sig.name}.log')
            with open(log, 'w') as out:
                proc = subprocess.Popen(['make', '-C', os.path.join(project, 'rundir'),
                                         f'REPO_ROOT={project}', f'A2C_ROOT={base_dir}', 'migrate'],
                                        stdout=out, stderr=subprocess.STDOUT, start_new_session=True,
                                        env=_topLevelEnv())
                hit = False
                for _ in range(1200):
                    with open(log) as f:
                        if TRAPPED in f.read():
                            hit = True
                            break
                    if proc.poll() is not None:
                        break
                    time.sleep(0.05)
                if proc.poll() is None:
                    os.killpg(proc.pid, sig)
                rc = proc.wait(timeout=600)
            with open(log) as f:
                text = f.read()
            with open(prjFile) as f:
                after = f.read()
            check(hit and rc != 0 and "STAMPED" not in text and "migrateLevel" not in after,
                  f"{sig.name} during make migrate stops it with no stamp (rc {rc}, reached the sweep: {hit})")
            check(not os.path.exists(os.path.join(project, 'helloWorld.db')),
                  f"{sig.name}: the database is deleted")
            check(_gateStops(project), f"{sig.name}: make db then stops at the gate")
    finally:
        remove_tree(tmp)


# The block pair helloWorld's consumer had before it was ported to a .cppm.
LEGACY_PAIR_COMMIT = '14ce4c4d^'
LEGACY_CALL = "    test_rdy_vld->setCycleTransaction(PORTTYPE_IN);\n"


def test_recipe_ports_then_moves():
    """Class in consumer.h, its thread in consumer.cpp: the level pass cannot
    move the call before --port, so make migrate runs it again after --port,
    moves the call into the new .cppm and stamps, all in one run."""
    tmp = tempfile.mkdtemp(prefix='migrate_level_port_', dir=test_dir)
    try:
        project, prjFile = _copyHelloWorld(tmp)
        with open(prjFile) as f:
            stamped = f.read()
        _unstamp(prjFile, stamped)
        model = os.path.join(project, 'model')
        for ext in ('h', 'cpp'):
            text = subprocess.run(['git', '-C', base_dir, 'show',
                                   f'{LEGACY_PAIR_COMMIT}:examples/helloWorld/model/consumer.{ext}'],
                                  capture_output=True, text=True, check=True).stdout
            if ext == 'cpp':
                text = text.replace(THREAD_HEAD, THREAD_HEAD + LEGACY_CALL)
                check(LEGACY_CALL in text, "the legacy thread carries the call")
            with open(os.path.join(model, f'consumer.{ext}'), 'w') as f:
                f.write(text)
        os.remove(os.path.join(model, 'consumer.cppm'))
        result = _make(project, 'migrate')
        out = result.stdout + result.stderr
        with open(prjFile) as f:
            after = f.read()
        with open(os.path.join(model, 'consumer.cppm')) as f:
            cppm = f.read()
        eoe = cppm.find("void consumer::end_of_elaboration()\n{\n" + LEGACY_CALL)
        check("BLOCK_PORTED" in out and "CYCLE_DECL_MOVE" in out and eoe >= 0
              and (THREAD_HEAD + LEGACY_CALL) not in cppm,
              "the call the porter brought into consumer.cppm is moved into end_of_elaboration()")
        check(result.returncode == 0 and after == stamped,
              f"the same make migrate stamps ({out[-600:]})")
    finally:
        remove_tree(tmp)


# Stands in for migrateYaml.py: the real one with its level passes replaced by
# one stub pass. STUB_LEVEL_PASS=advisory renders an advisory item and is
# clean; STUB_LEVEL_PASS=raise raises (a phase failure).
STUB_MIGRATE = """#!/usr/bin/env python3
import os
import sys
sys.path.insert(0, {base!r})
import migrateYaml


class Report:
    projectName = "stub"
    applied = []
    manual = []
    clean = True


def run(prj, write=False):
    if os.environ.get("STUB_LEVEL_PASS") == "raise":
        raise RuntimeError("stub level pass failed")
    return Report()


def render(report, write):
    return "=== stub level pass ===\\n  advisory: STUB_ADVISORY a name the pass cannot classify"


migrateYaml.MIGRATE_LEVEL_PASSES = {{1: [("stub level pass", run, render)]}}
sys.exit(migrateYaml.main())
"""


def _stubRoot(root):
    os.makedirs(root)
    for name in os.listdir(base_dir):
        if name not in ('migrateYaml.py', '.git'):
            os.symlink(os.path.join(base_dir, name), os.path.join(root, name))
    stub = os.path.join(root, 'migrateYaml.py')
    with open(stub, 'w') as f:
        f.write(STUB_MIGRATE.format(base=base_dir))
    os.chmod(stub, 0o755)
    return root


def test_recipe_stub_pass():
    tmp = tempfile.mkdtemp(prefix='migrate_level_stub_', dir=test_dir)
    try:
        project, prjFile = _copyHelloWorld(tmp)
        root = _stubRoot(os.path.join(tmp, 'a2c'))
        with open(prjFile) as f:
            stamped = f.read()

        _unstamp(prjFile, stamped)
        result = _make(project, 'migrate', root, dict(os.environ, STUB_LEVEL_PASS='advisory'))
        out = result.stdout + result.stderr
        with open(prjFile) as f:
            after = f.read()
        check("STUB_ADVISORY" in out and result.returncode == 0 and after == stamped,
              f"an advisory-only level pass lets make migrate stamp ({out[-400:]})")

        _unstamp(prjFile, stamped)
        result = _make(project, 'migrate', root, dict(os.environ, STUB_LEVEL_PASS='raise'))
        out = result.stdout + result.stderr
        with open(prjFile) as f:
            after = f.read()
        check("TODO_PHASE_FAILED" in out and result.returncode != 0 and "migrateLevel" not in after,
              "a level pass that raises fails make migrate and writes no stamp")
        check(_gateStops(project, root), "make db after the phase failure stops at the gate")
    finally:
        remove_tree(tmp)


if __name__ == '__main__':
    test_stamp_text()
    test_read_only_change_blocks()
    test_recipe()
    test_recipe_other_todo()
    test_project_level_advisory()
    test_recipe_interrupted()
    test_recipe_ports_then_moves()
    test_recipe_stub_pass()
    print(f"\n{len(FAILURES)} failure(s)" if FAILURES else "\nall migrateLevel stamp checks passed")
    sys.exit(1 if FAILURES else 0)
