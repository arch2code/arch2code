#!/usr/bin/env python3
"""A composing build Verilates only the child-project blocks it places.

The fixture's child project, vtChild, declares two Verilated blocks, and the
root project places only vtPlaced. specs/spec-project-composition.md gives an
unplaced child block no compiled RTL, so the root manifest's A2C_VL_TOPS must
list vtPlaced's wrapper and not vtUnplaced's, which the build would otherwise
try to Verilate.
"""

import os
import shutil
import subprocess
import sys
import tempfile

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXTURE = os.path.join(BASE_DIR, 'unittest', 'fixtures', 'vl-tops-reach')


def vl_tops():
    """The root manifest's A2C_VL_TOPS after make db on a copy of the fixture,
    or None when the db build fails."""
    tmp = tempfile.mkdtemp(prefix='vl_tops_reach_')
    try:
        project = os.path.join(tmp, 'vt')
        shutil.copytree(FIXTURE, project)
        env = dict(os.environ, NO_COLOR='1')
        r = subprocess.run(['make', '-C', project, f'REPO_ROOT={project}', f'A2C_ROOT={BASE_DIR}',
                            f'A2C_PRJ_YAML={os.path.join(project, "prj", "yaml", "vtRootProject.yaml")}', 'db'],
                           capture_output=True, text=True, env=env)
        if r.returncode != 0:
            print(r.stdout + r.stderr)
            return None
        with open(os.path.join(project, '.gen', 'build.mk')) as f:
            for line in f:
                if line.startswith('A2C_VL_TOPS :='):
                    return line.split(':=', 1)[1].split()
        return []
    finally:
        shutil.rmtree(tmp)


def main():
    tops = vl_tops()
    if tops is None:
        print('FAIL: make db failed on the vl-tops-reach fixture')
        return 1
    failures = []
    if 'vtPlaced_hdl_sv_wrapper' not in tops:
        failures.append(f'A2C_VL_TOPS lacks the placed child block vtPlaced (got {tops})')
    if 'vtUnplaced_hdl_sv_wrapper' in tops:
        failures.append(f'A2C_VL_TOPS lists the unplaced child block vtUnplaced (got {tops})')
    for f in failures:
        print(f'  FAIL: {f}')
    if failures:
        print(f'\n  SOME TESTS FAILED ({len(failures)})')
        return 1
    print(f'  PASS: A2C_VL_TOPS is {tops}')
    print('\n  ALL TESTS PASSED!')
    return 0


if __name__ == '__main__':
    sys.exit(main())
