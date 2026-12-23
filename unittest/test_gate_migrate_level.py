#!/usr/bin/env python3
"""migrateLevel gate (projectCreate).

`make migrate` stamps a top-level `migrateLevel:` in project.yaml. projectCreate
stops a project whose level is below the builder's (a missing level counts as
0) and names `make migrate`, stops one above it with a newer-builder message,
and passes one at the level. `arch2code.py --migrating`, which only the make
migrate recipe passes, turns the below-level stop into a warning. A child
project not at the level stops the build, naming the child project file and
make migrate, with or without --migrating.
"""

import os
import subprocess
import sys
import tempfile

from _addrctl_helpers import (
    APB_PREAMBLE,
    base_dir,
    cleanup,
    make_project,
    render_leaf,
    render_router,
    test_dir,
)
from pysrc.processYaml import CURRENT_MIGRATE_LEVEL


ARCH_YAML = (
    APB_PREAMBLE
    + """
blocks:
    top:
        desc: "Top container"
        hasMdl: true
"""
    + render_router('apbDecode', 'top')
    + render_leaf('leaf')
    + """
instances:
    uTop:       { container: top, instanceType: top }
    uAPBDecode: { container: top, instanceType: apbDecode }
    uLeaf:      { container: top, instanceType: leaf, addressGroup: top }

registers:
    - { register: cfg, regType: rw, block: leaf, structure: cfgRegSt, desc: "Leaf config register" }
"""
)

FAILURES = []


def check(cond, msg):
    print(("PASS: " if cond else "FAIL: ") + msg)
    if not cond:
        FAILURES.append(msg)


def _arch2code(project_path, db_path, *extra):
    env = dict(os.environ, NO_COLOR='1')
    return subprocess.run(
        [sys.executable, os.path.join(base_dir, 'arch2code.py'),
         '--yaml', project_path, '--db', db_path, *extra],
        capture_output=True, text=True, timeout=120, cwd=base_dir, env=env)


def _build(level, *extra):
    """Build the same valid arch at migrateLevel: level (None omits it).
    Returns (returncode, output)."""
    project_path, arch_paths = make_project([('arch', ARCH_YAML)], migrate_level=level)
    db_path = tempfile.mktemp(suffix='.db', dir=test_dir)
    try:
        result = _arch2code(project_path, db_path, *extra)
        return result.returncode, result.stdout + result.stderr
    finally:
        cleanup([project_path, db_path] + arch_paths)


def test_levels():
    rc, out = _build(None)
    check(rc != 0 and "is at migrateLevel: 0" in out and "make migrate" in out
          and "make clean && make gen" in out,
          "a missing migrateLevel counts as 0 and stops naming make migrate")
    if CURRENT_MIGRATE_LEVEL > 0:
        rc, out = _build(CURRENT_MIGRATE_LEVEL - 1)
        check(rc != 0 and f"is at migrateLevel: {CURRENT_MIGRATE_LEVEL - 1}" in out
              and "make migrate" in out,
              "a level below the builder's stops naming make migrate")
    rc, out = _build(CURRENT_MIGRATE_LEVEL)
    check(rc == 0 and "migrateLevel" not in out, f"the builder's level passes silently ({out[-300:]})")
    rc, out = _build(CURRENT_MIGRATE_LEVEL + 1)
    check(rc != 0 and "needs a newer builder" in out and "make migrate" not in out,
          "a level above the builder's stops with the newer-builder message")
    rc, out = _build(CURRENT_MIGRATE_LEVEL + 1, '--migrating')
    check(rc != 0 and "needs a newer builder" in out,
          "--migrating does not let a level above the builder's through")
    rc, out = _build(None, '--migrating')
    check(rc == 0 and "is at migrateLevel: 0" in out and "Warning" in out,
          "--migrating turns the below-level stop into a warning")


def _composition(tmp, childLevel):
    os.makedirs(os.path.join(tmp, 'ip'))
    with open(os.path.join(tmp, 'ip', 'arch.yaml'), 'w') as f:
        f.write('constants:\n  C1: {value: 1, desc: "a constant"}\n')
    child = ["projectName: ipPrj", "yamlFormat: 2"]
    if childLevel is not None:
        child.append(f"migrateLevel: {childLevel}")
    child += ["dirs:", "  root: .", "fileGeneration:", "  template: none",
              "projectFiles:", "  - arch.yaml"]
    with open(os.path.join(tmp, 'ip', 'ipProject.yaml'), 'w') as f:
        f.write('\n'.join(child) + '\n')
    root = os.path.join(tmp, 'project.yaml')
    with open(root, 'w') as f:
        f.write('\n'.join(["projectName: rootPrj", "yamlFormat: 2",
                           f"migrateLevel: {CURRENT_MIGRATE_LEVEL}", "dirs:", "  root: .",
                           "projectFiles:", "  - ip/ipProject.yaml"]) + '\n')
    return root


def test_child_project():
    for extra in ((), ('--migrating',)):
        with tempfile.TemporaryDirectory(dir=test_dir) as tmp:
            root = _composition(tmp, None)
            result = _arch2code(root, os.path.join(tmp, 'c.db'), *extra)
            out = result.stdout + result.stderr
            check(result.returncode != 0 and "Child project 'ipPrj'" in out
                  and os.path.join(tmp, 'ip', 'ipProject.yaml') in out
                  and "migrateLevel: 0" in out and "make migrate" in out,
                  f"a child below the level stops the build, naming its file {extra} ({out[-300:]})")
    with tempfile.TemporaryDirectory(dir=test_dir) as tmp:
        root = _composition(tmp, CURRENT_MIGRATE_LEVEL + 1)
        result = _arch2code(root, os.path.join(tmp, 'c.db'))
        out = result.stdout + result.stderr
        check(result.returncode != 0 and "needs a newer builder" in out,
              "a child above the level stops with the newer-builder message")
    with tempfile.TemporaryDirectory(dir=test_dir) as tmp:
        root = _composition(tmp, CURRENT_MIGRATE_LEVEL)
        result = _arch2code(root, os.path.join(tmp, 'c.db'))
        out = result.stdout + result.stderr
        check(result.returncode == 0 and "Child project" not in out,
              "a child at the level draws no warning")


if __name__ == '__main__':
    test_levels()
    test_child_project()
    print(f"\n{len(FAILURES)} failure(s)" if FAILURES else "\nall migrateLevel gate checks passed")
    sys.exit(1 if FAILURES else 0)
