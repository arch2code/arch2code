#!/usr/bin/env python3
"""The makefiles `--newmodule` scaffolds find the project and the builder from
the git top level, wherever the project sits in its repository.

Each case builds a temporary git repository holding a copy of the builder and
a small project, runs the copied builder's `--newmodule`, and compares the four
scaffolded makefiles with the expected text:
- a project at the git top level, builder at builder/, gets the same files the
  scaffold has always written;
- a project in sub/proj, builder at builder/, gets REPO_ROOT and A2C_ROOT below
  the git top level, and `make db` through those makefiles writes the build
  manifest under the project;
- a project in verif/bench with the builder at the git top level, the layout of
  base's own examples and verif benches, gets A2C_ROOT at the git top level;
- a project whose builder is outside its repository keeps the builder/ guess
  and a comment telling the user to check it.
"""

import os
import shutil
import subprocess
import sys
import tempfile

test_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.dirname(test_dir)
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

from _tmp_helpers import remove_tree

BUILDER_PARTS = ('arch2code.py', 'pysrc', 'templates', 'config', 'interfaces', 'include')

PROJECT_YAML = """\
yamlFormat: 2
migrateLevel: 1
projectName: scaf
projectFiles:
    - scaf.yaml
topInstance: scaf_tb
dirs:
    root: ../..
instanceGroups:
    top:
        varType: inst_top
        enumPrefix: INST_TOP_
"""

DESIGN_YAML = """\
blocks:
    scaf_tb:
        desc: "tb container"
        hasRtl: false
        hasMdl: false
    leaf:
        desc: "leaf"
        hasRtl: false
instances:
    scaf_tb:
        container: scaf_tb
        instanceType: scaf_tb
        instGroup: top
    uLeaf:
        container: scaf_tb
        instanceType: leaf
        instGroup: top
"""

GIT_TOP = '$(shell git rev-parse --show-toplevel)'

TOP_MAKEFILE = """\
{repoRoot}

include $(REPO_ROOT)/include/make/shared.mk

.PHONY : clean

clean::
\trm -rf $(A2C_SQLDB_DOTFILE) $(A2C_SQLDB_FILE) $(GEN_BUILD_DIR)
"""

SHARED_MK = """\
{repoRoot}
{a2cRoot}

# Project identity. TB_TOP_MODULE is the testbench top passed to the run
# binary and HDL_TOP_MODULE is the verilated DUT top; both are best-effort
# defaults derived from the design's top block -- verify and edit them to
# match your project.
PROJECTNAME = scaf
TB_TOP_MODULE = scaf_tb
HDL_TOP_MODULE = scaf_tb

# User-hosted generated-region files: arch2code injects generated sections
# into user-authored hosts it does not scaffold (e.g. address defines,
# encoder units). List them here, above the a2c-common.mk include, so they
# stamp for regeneration and compile with the scaffolded set. Split by host
# language; empty by default, uncomment as needed.
# EXTRA_SC_GEN_FILES =
# EXTRA_SV_GEN_FILES =

-include $(A2C_ROOT)/pro/include/make/a2cPro.mk
include $(A2C_ROOT)/include/make/a2c-common.mk
"""

RUNDIR_MAKEFILE = """\
{repoRoot}
include $(REPO_ROOT)/include/make/shared.mk

EXTRA_CPP_SRC      +=
EXTRA_CPP_INCLUDES +=
EXTRA_LD_FLAGS     +=

include $(A2C_ROOT)/include/make/a2c-systemc.mk

REGR_JOBS ?= 8

.PHONY : run regr

run: $(BIN_DIR)/$(BIN)
ifndef VL_DUT
\t$(BIN_DIR)/$(BIN) $(TB_TOP_MODULE)
else
\t$(BIN_DIR)/$(BIN) $(TB_TOP_MODULE) --vlInst $(HDL_TOP_MODULE)
endif

regr:
\t$(A2C_ROOT)/regrLauncher.py --build -j$(REGR_JOBS) regr_scaf.json $(REGR_USER_OPTS)
"""

RTL_MAKEFILE = """\
{repoRoot}
include $(REPO_ROOT)/include/make/shared.mk

include $(A2C_ROOT)/include/make/a2c-rtl.mk
"""

MAKEFILES = {
    'Makefile': TOP_MAKEFILE,
    'include/make/shared.mk': SHARED_MK,
    'rundir/Makefile': RUNDIR_MAKEFILE,
    'rtl/Makefile': RTL_MAKEFILE,
}


def run(cmd, cwd):
    env = os.environ.copy()
    env['NO_COLOR'] = '1'
    return subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=300)


def scaffold(repo, builder, projectSubdir):
    """Write the project under repo/projectSubdir, build its database with the
    builder at `builder`, scaffold it, and return the project root."""
    root = os.path.join(repo, projectSubdir)
    yamlDir = os.path.join(root, 'arch', 'yaml')
    os.makedirs(yamlDir)
    with open(os.path.join(yamlDir, 'project.yaml'), 'w') as f:
        f.write(PROJECT_YAML)
    with open(os.path.join(yamlDir, 'scaf.yaml'), 'w') as f:
        f.write(DESIGN_YAML)
    arch2code = os.path.join(builder, 'arch2code.py')
    db = os.path.join(root, 'scaf.db')
    for args in (['-y', os.path.join(yamlDir, 'project.yaml'), '--db', db],
                 ['--db', db, '-r', '--newmodule']):
        done = run([sys.executable, arch2code, *args], root)
        if done.returncode != 0:
            raise AssertionError(f"arch2code {' '.join(args)} failed:\n{done.stdout}\n{done.stderr}")
    return root


def new_repo(work, builderSubdir):
    """git init work/repo and copy the builder into it at builderSubdir.
    Returns (repo, builder); builderSubdir None leaves the repo empty and
    returns this tree's builder, which is outside it."""
    repo = os.path.join(work, 'repo')
    os.makedirs(repo)
    done = run(['git', 'init', '-q', repo], work)
    if done.returncode != 0:
        raise AssertionError(f"git init failed:\n{done.stderr}")
    if builderSubdir is None:
        return repo, base_dir
    builder = os.path.join(repo, builderSubdir)
    os.makedirs(builder, exist_ok=True)
    for part in BUILDER_PARTS:
        src = os.path.join(base_dir, part)
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(builder, part),
                            ignore=shutil.ignore_patterns('__pycache__'))
        else:
            shutil.copy2(src, builder)
    return repo, builder


def check_makefiles(root, repoRoot, a2cRoot):
    failures = []
    for rel, template in MAKEFILES.items():
        expected = template.format(repoRoot=repoRoot, a2cRoot=a2cRoot)
        with open(os.path.join(root, rel)) as f:
            actual = f.read()
        if actual != expected:
            failures.append(f"{rel} differs.\n--- expected\n{expected}--- actual\n{actual}")
    return failures


def case(name, builderSubdir, projectSubdir, repoRoot, a2cRoot, makeDb=False):
    work = tempfile.mkdtemp(prefix='scaffold_git_subdir_')
    try:
        repo, builder = new_repo(work, builderSubdir)
        root = scaffold(repo, builder, projectSubdir)
        failures = check_makefiles(root, repoRoot, a2cRoot)
        if makeDb and not failures:
            os.remove(os.path.join(root, 'scaf.db'))
            done = run(['make', 'db'], root)
            if done.returncode != 0:
                failures.append(f"make db failed:\n{done.stdout}\n{done.stderr}")
            elif not os.path.exists(os.path.join(root, '.gen', 'build.mk')):
                failures.append("make db wrote no .gen/build.mk under the project root:\n"
                                f"{done.stdout}\n{done.stderr}")
    finally:
        remove_tree(work)
    status = 'PASS' if not failures else 'FAIL'
    print(f"  {status}: {name}")
    for failure in failures:
        print(f"    {failure}")
    return not failures


def main():
    results = [
        case('project at the git top level keeps the original makefiles',
             'builder', '.',
             f'REPO_ROOT = {GIT_TOP}',
             'A2C_ROOT = $(REPO_ROOT)/builder'),
        case('nested project reaches itself and builder/ from the git top level',
             'builder', os.path.join('sub', 'proj'),
             f'REPO_ROOT = {GIT_TOP}/sub/proj',
             f'A2C_ROOT = {GIT_TOP}/builder',
             makeDb=True),
        case('nested project in a builder tree gets A2C_ROOT at the git top level',
             '.', os.path.join('verif', 'bench'),
             f'REPO_ROOT = {GIT_TOP}/verif/bench',
             f'A2C_ROOT = {GIT_TOP}',
             makeDb=True),
        case('builder outside the repository keeps builder/ and says to check it',
             None, '.',
             f'REPO_ROOT = {GIT_TOP}',
             "# newmodule found no git repository holding both this project and\n"
             "# the builder. Check that A2C_ROOT names the builder directory.\n"
             'A2C_ROOT = $(REPO_ROOT)/builder'),
    ]
    if all(results):
        print(f"All {len(results)} scaffold git-subdirectory tests passed")
        return 0
    print(f"{results.count(False)} of {len(results)} scaffold git-subdirectory tests failed")
    return 1


if __name__ == '__main__':
    sys.exit(main())
