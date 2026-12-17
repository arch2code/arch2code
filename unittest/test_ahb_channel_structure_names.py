#!/usr/bin/env python3
"""make db rejects a structure named after an ahb_channel payload template.

ahb_channel.h declares ahbAddrSt, ahbRespSt and ahbXferSt for the channel
itself, so a user structure of one of those names collides with it in the
generated model and the build fails far from its cause. For each name, a copy
of `fixtures/uvm-blocks` renames ubAddrSt to it, and make db must fail with an
error that names the structure and the header. The unedited copy must pass.
"""

import os
import shutil
import subprocess
import sys
import tempfile

from _addrctl_helpers import base_dir, test_dir
from _tmp_helpers import remove_tree


FIXTURE = os.path.join(test_dir, 'fixtures', 'uvm-blocks')
ARCH = os.path.join('yaml', 'uvmBlocks.yaml')
PROJECT = os.path.join('prj', 'yaml', 'uvmBlocksProject.yaml')
NAMES = ('ahbAddrSt', 'ahbRespSt', 'ahbXferSt')

FAILURES = []


def check(condition, message):
    print(f"  {'PASS' if condition else 'FAIL'}: {message}")
    if not condition:
        FAILURES.append(message)


def make_db(project):
    env = os.environ.copy()
    env['NO_COLOR'] = '1'
    cmd = ['make', '-C', project, f'REPO_ROOT={project}', f'A2C_ROOT={base_dir}',
           f'A2C_PRJ_YAML={os.path.join(project, PROJECT)}', 'db']
    return subprocess.run(cmd, capture_output=True, text=True, timeout=600, env=env)


def run_case(tmp, name):
    project = os.path.join(tmp, name or 'unedited')
    shutil.copytree(FIXTURE, project)
    if name:
        path = os.path.join(project, ARCH)
        with open(path) as f:
            text = f.read()
        if text.count('ubAddrSt') != 2:
            raise RuntimeError("fixture no longer declares and uses ubAddrSt once each")
        with open(path, 'w') as f:
            f.write(text.replace('ubAddrSt', name))
    result = make_db(project)
    return result.returncode, result.stdout + result.stderr


def run_all_tests():
    tmp = tempfile.mkdtemp(prefix='ahb_channel_structure_names_', dir=test_dir)
    try:
        rc, output = run_case(tmp, None)
        check(rc == 0, f"make db accepts the unedited fixture (rc={rc})")
        if rc != 0:
            print(output)
        for name in NAMES:
            rc, output = run_case(tmp, name)
            wanted = f"structure '{name}' has the name of a payload template that ahb_channel.h declares"
            check(rc != 0 and wanted in output, f"make db rejects a structure named {name}, naming it and ahb_channel.h")
            if rc == 0 or wanted not in output:
                print(output[-2000:])
    finally:
        remove_tree(tmp)
    if FAILURES:
        print(f"\n  SOME TESTS FAILED ({len(FAILURES)})")
        return 1
    print("\n  ALL TESTS PASSED!")
    return 0


if __name__ == '__main__':
    sys.exit(run_all_tests())
