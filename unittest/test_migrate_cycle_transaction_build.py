#!/usr/bin/env python3
"""setCycleTransaction() site pass, end to end on a built model.

examples/nested at the commit before arch2code#269 declares two ports per beat
at the start of SC_THREAD bodies. The test copies the example, puts those two
model files back, and:

1. builds and runs it with the pass not run (negative control): the channel
   asserts that setCycleTransaction() was called after elaboration;
2. drops migrateLevel: and runs make migrate: the pass moves the calls, the run
   ends clean and stamps migrateLevel:, and the rebuilt model runs with no
   assert;
3. on a second copy, registers one consumer thread with SC_CTHREAD(fn,
   clk.pos()) instead (a text change: the model is not built) and runs make
   migrate: the pass still moves the four calls and stamps;
4. on a copy of the current example, adds to end_of_elaboration() an
   sc_spawn() lambda that calls setCycleTransaction() (it asserts at run time
   once spawned): make migrate reports it as a TODO, fails and writes no stamp.
"""

import os
import shutil
import subprocess
import sys
import tempfile

from _addrctl_helpers import base_dir, test_dir
from _tmp_helpers import remove_tree
from pysrc.processYaml import CURRENT_MIGRATE_LEVEL

PRE_269 = "df03b1d2^1"
MODELS = ("consumer", "producer")
LATE = "called after elaboration"
FAILURES = []


def check(cond, msg):
    print(("PASS: " if cond else "FAIL: ") + msg)
    if not cond:
        FAILURES.append(msg)


def make(project, target):
    env = dict(os.environ, NO_COLOR='1')
    return subprocess.run(['make', '-C', os.path.join(project, 'rundir'), f'REPO_ROOT={project}',
                           f'A2C_ROOT={base_dir}', '-j8', target],
                          capture_output=True, text=True, timeout=1200, env=env)


CTHREAD_FROM = "SC_THREAD(consumerInRdyVldSizeNonTransactional);"
CTHREAD_TO = "SC_CTHREAD(consumerInRdyVldSizeNonTransactional, clk.pos());"


SPAWN_AFTER = "    src_trans_dest_clock_rv_tracker->setCycleTransaction();\n"
SPAWN = ("    sc_core::sc_spawn([this]() {\n"
         "        src_trans_dest_clock_rv_size->setCycleTransaction();\n"
         "    });\n")


def _copyPre269(project):
    """examples/nested with its two model files from before #269."""
    shutil.copytree(os.path.join(base_dir, 'examples', 'nested'), project,
                    ignore=shutil.ignore_patterns('*.db', '.*.db', '.gen', 'build'))
    for m in MODELS:
        pre = subprocess.run(["git", "-C", base_dir, "show", f"{PRE_269}:examples/nested/model/{m}.cppm"],
                             capture_output=True, text=True, check=True).stdout
        with open(os.path.join(project, 'model', f'{m}.cppm'), 'w') as f:
            f.write(pre)


def main():
    if subprocess.run(["git", "-C", base_dir, "cat-file", "-e", PRE_269]).returncode != 0:
        # The runner has no skipped state, so a clone without the commit
        # fails the suite rather than passing it unrun (CI fetches the full
        # history).
        check(False, f"{PRE_269} is not in this clone: fetch the full history to run this suite")
        return
    tmp = tempfile.mkdtemp(prefix='cycle_site_build_', dir=test_dir)
    try:
        project = os.path.join(tmp, 'nested')
        _copyPre269(project)

        built = make(project, 'all')
        check(built.returncode == 0, f"the pre-#269 model builds ({built.stdout[-300:]})")
        run = make(project, 'run')
        out = run.stdout + run.stderr
        check(run.returncode != 0 and LATE in out,
              "negative control: without the pass the thread-start declaration asserts")

        prjFile = os.path.join(project, 'prj', 'yaml', 'nestedProject.yaml')
        with open(prjFile) as f:
            text = f.read()
        with open(prjFile, 'w') as f:
            f.write(text.replace(f"migrateLevel: {CURRENT_MIGRATE_LEVEL}\n", ""))
        migrated = make(project, 'migrate')
        out = migrated.stdout + migrated.stderr
        with open(prjFile) as f:
            after = f.read()
        check(migrated.returncode == 0 and out.count("CYCLE_DECL_MOVE") == 4 and after == text,
              f"make migrate moves the four calls and stamps migrateLevel: ({out[-400:]})")

        built = make(project, 'all')
        run = make(project, 'run')
        out = run.stdout + run.stderr
        check(built.returncode == 0 and run.returncode == 0 and LATE not in out,
              f"the migrated model runs with no late declaration ({out[-300:]})")

        cthread = os.path.join(tmp, 'nestedCthread')
        _copyPre269(cthread)
        consumer = os.path.join(cthread, 'model', 'consumer.cppm')
        with open(consumer) as f:
            text = f.read()
        check(CTHREAD_FROM in text, "the pre-#269 consumer registers the thread the test changes")
        with open(consumer, 'w') as f:
            f.write(text.replace(CTHREAD_FROM, CTHREAD_TO))
        prjFile = os.path.join(cthread, 'prj', 'yaml', 'nestedProject.yaml')
        with open(prjFile) as f:
            text = f.read()
        with open(prjFile, 'w') as f:
            f.write(text.replace(f"migrateLevel: {CURRENT_MIGRATE_LEVEL}\n", ""))
        migrated = make(cthread, 'migrate')
        out = migrated.stdout + migrated.stderr
        with open(prjFile) as f:
            after = f.read()
        with open(consumer) as f:
            moved = f.read()
        check(migrated.returncode == 0 and out.count("CYCLE_DECL_MOVE") == 4 and after == text
              and CTHREAD_TO in moved,
              f"SC_CTHREAD: make migrate moves the four calls and stamps migrateLevel: ({out[-400:]})")

        spawned = os.path.join(tmp, 'nestedSpawn')
        shutil.copytree(os.path.join(base_dir, 'examples', 'nested'), spawned,
                        ignore=shutil.ignore_patterns('*.db', '.*.db', '.gen', 'build'))
        consumer = os.path.join(spawned, 'model', 'consumer.cppm')
        with open(consumer) as f:
            text = f.read()
        check(text.count(SPAWN_AFTER) == 1, "the consumer's end_of_elaboration() has the call the spawn goes after")
        with open(consumer, 'w') as f:
            f.write(text.replace(SPAWN_AFTER, SPAWN_AFTER + SPAWN))
        prjFile = os.path.join(spawned, 'prj', 'yaml', 'nestedProject.yaml')
        with open(prjFile) as f:
            text = f.read()
        with open(prjFile, 'w') as f:
            f.write(text.replace(f"migrateLevel: {CURRENT_MIGRATE_LEVEL}\n", ""))
        migrated = make(spawned, 'migrate')
        out = migrated.stdout + migrated.stderr
        with open(prjFile) as f:
            after = f.read()
        check(migrated.returncode != 0 and "TODO_CYCLE_DECL_SITE" in out and "inside a lambda" in out
              and "ADVISORY_CYCLE_DECL_SITE" not in out and "migrateLevel" not in after,
              f"a spawned lambda's call is a TODO that blocks the stamp ({out[-400:]})")
    finally:
        remove_tree(tmp)


if __name__ == '__main__':
    main()
    print(f"\n{len(FAILURES)} failure(s)" if FAILURES else "\nall checks passed")
    sys.exit(1 if FAILURES else 0)
