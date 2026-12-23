#!/usr/bin/env python3
"""setCycleTransaction() site pass, end to end on a built model.

examples/nested at the commit before arch2code#269 declares two ports per beat
at the start of SC_THREAD bodies. The test copies the example, puts those two
model files back, and:

1. builds and runs it with the pass not run (negative control): the channel
   asserts that setCycleTransaction() was called after elaboration;
2. drops migrateLevel: and runs make migrate: the pass moves the calls, the run
   ends clean and stamps migrateLevel:, and the rebuilt model runs with no
   assert.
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


def main():
    if subprocess.run(["git", "-C", base_dir, "cat-file", "-e", PRE_269]).returncode != 0:
        print(f"SKIP: {PRE_269} is not in this clone")
        return
    tmp = tempfile.mkdtemp(prefix='cycle_site_build_', dir=test_dir)
    try:
        project = os.path.join(tmp, 'nested')
        shutil.copytree(os.path.join(base_dir, 'examples', 'nested'), project,
                        ignore=shutil.ignore_patterns('*.db', '.*.db', '.gen', 'build'))
        for m in MODELS:
            pre = subprocess.run(["git", "-C", base_dir, "show", f"{PRE_269}:examples/nested/model/{m}.cppm"],
                                 capture_output=True, text=True, check=True).stdout
            with open(os.path.join(project, 'model', f'{m}.cppm'), 'w') as f:
                f.write(pre)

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
    finally:
        remove_tree(tmp)


if __name__ == '__main__':
    main()
    print(f"\n{len(FAILURES)} failure(s)" if FAILURES else "\nall checks passed")
    sys.exit(1 if FAILURES else 0)
