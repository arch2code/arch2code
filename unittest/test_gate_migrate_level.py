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


def test_bad_values():
    # The YAML text after "migrateLevel: ": a bool, a string, an empty value
    # (null), a negative number and a float.
    for text in ('true', '"1"', '', '-1', '1.0'):
        rc, out = _build(text)
        check(rc != 0 and "must be a whole number" in out and "Traceback" not in out,
              f"migrateLevel: {text!r} stops with a clear error, not a TypeError ({out[-200:]})")
        rc, out = _build(text, '--migrating')
        check(rc != 0 and "must be a whole number" in out,
              f"--migrating does not let migrateLevel: {text!r} through")


def test_migrating_needs_yaml_format():
    project_path, arch_paths = make_project([('arch', ARCH_YAML)], yaml_format=None, migrate_level=None)
    db_path = tempfile.mktemp(suffix='.db', dir=test_dir)
    try:
        result = _arch2code(project_path, db_path, '--migrating')
        out = result.stdout + result.stderr
        check(result.returncode != 0 and "is not migrated to yamlFormat" in out,
              "--migrating with no yamlFormat: still stops at the yamlFormat gate")
    finally:
        cleanup([project_path, db_path] + arch_paths)


def _composition(tmp, childLevel, childFormat=True):
    os.makedirs(os.path.join(tmp, 'ip'))
    with open(os.path.join(tmp, 'ip', 'arch.yaml'), 'w') as f:
        f.write('constants:\n  C1: {value: 1, desc: "a constant"}\n')
    child = ["projectName: ipPrj"] + (["yamlFormat: 2"] if childFormat else [])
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
    with tempfile.TemporaryDirectory(dir=test_dir) as tmp:
        root = _composition(tmp, '"x"')
        result = _arch2code(root, os.path.join(tmp, 'c.db'))
        out = result.stdout + result.stderr
        check(result.returncode != 0 and "must be a whole number" in out and "Traceback" not in out,
              "a child's migrateLevel that is not a whole number stops with a clear error")


def test_child_without_yaml_format():
    """A child-only project file (no yamlFormat:) cannot run make migrate, so
    the message names the stamp command, and that command works."""
    with tempfile.TemporaryDirectory(dir=test_dir) as tmp:
        root = _composition(tmp, None, childFormat=False)
        childFile = os.path.join(tmp, 'ip', 'ipProject.yaml')
        result = _arch2code(root, os.path.join(tmp, 'c.db'))
        out = result.stdout + result.stderr
        command = f"{os.path.join(base_dir, 'migrateYaml.py')} --stamp-level {childFile}"
        check(result.returncode != 0 and "no yamlFormat: line" in out and command in out,
              f"the message names the stamp command for the child ({out[-400:]})")
        stamp = subprocess.run(command.split(), capture_output=True, text=True, timeout=60)
        with open(childFile) as f:
            text = f.read()
        check(stamp.returncode == 0 and text.startswith(f"migrateLevel: {CURRENT_MIGRATE_LEVEL}\n"),
              "the named command stamps the child's first line")
        result = _arch2code(root, os.path.join(tmp, 'c.db'))
        check(result.returncode == 0, "the build passes after the named command")


if __name__ == '__main__':
    test_levels()
    test_bad_values()
    test_migrating_needs_yaml_format()
    test_child_project()
    test_child_without_yaml_format()
    print(f"\n{len(FAILURES)} failure(s)" if FAILURES else "\nall migrateLevel gate checks passed")
    sys.exit(1 if FAILURES else 0)
