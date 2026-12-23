#!/usr/bin/env python3
"""migrateLevel stamp (`make migrate`).

migrateYaml.stampMigrateLevel writes the single top-level migrateLevel: line:
it inserts it after yamlFormat:, or replaces the value of the one already
there, and changes nothing else. The make migrate recipe runs it last, only
when no step left a TODO. The recipe checks copy examples/helloWorld into a
scratch directory and run make migrate there.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile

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
    check(rc != 0 and out == "projectName: p\n", "no yamlFormat: line: refused, file unchanged")
    two = "yamlFormat: 2\nmigrateLevel: 0\nmigrateLevel: 0\n"
    rc, out = _stamp(two)
    check(rc != 0 and out == two, "two migrateLevel: lines: refused, file unchanged")
    rc, out = _stamp("projectName: p\nyamlFormat: 2")
    check(rc == 0 and out == f"projectName: p\nyamlFormat: 2\nmigrateLevel: {L}\n",
          "yamlFormat: as the last line without a newline")


def _make(project, target):
    env = dict(os.environ, NO_COLOR='1')
    return subprocess.run(['make', '-C', os.path.join(project, 'rundir'), f'REPO_ROOT={project}',
                           f'A2C_ROOT={base_dir}', '-j8', target],
                          capture_output=True, text=True, timeout=600, env=env)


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
    finally:
        remove_tree(tmp)


if __name__ == '__main__':
    test_stamp_text()
    test_recipe()
    print(f"\n{len(FAILURES)} failure(s)" if FAILURES else "\nall migrateLevel stamp checks passed")
    sys.exit(1 if FAILURES else 0)
