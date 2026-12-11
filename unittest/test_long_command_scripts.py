#!/usr/bin/env python3
"""Simulator commands longer than one shell argument run from a script.

make hands each recipe line to `/bin/sh -c` as one argument, and Linux caps one
argument at 128 KiB (MAX_ARG_STRLEN): past that the recipe fails with "execvp:
/bin/sh: Argument list too long". The VCS `vlogan -sc_model` sequence, the VCS
link, the Xcelium snapshot command and the Questa sccom -link grow with the
number of tops and objects, so each recipe writes its command to a script with
$(file) and runs `/bin/sh <script>`.

On a private copy of examples/simple_ip whose shared.mk adds 1,400 empty C++
sources with long names to EXTRA_CPP_SRC, so that the object list alone passes
128 KiB, a dry run under USE_VCS=1, USE_XCELIUM=1 and USE_QUESTA=1, with the
simulator programs replaced by /bin/true, checks for the VCS link, the Xcelium
snapshot and the Questa sccom -link, the commands that name every object, that:
  - the recipe runs `/bin/sh <script>`, and the script holds the whole command;
  - the script runs (rc 0);
  - the same command given to `/bin/sh -c` fails with "Argument list too long".
"""

import errno
import os
import re
import subprocess
import sys

from test_file_prefix import copy_simple_ip, make, point_repo_root, run
from _tmp_helpers import remove_tree

# Sources whose objects make the command one argument above MAX_ARG_STRLEN once
# joined into a recipe line, while the script's own exec stays below ARG_MAX.
PAD_SOURCES = 1400
PAD_STEM = 'long_command_pad_' + 'x' * 60
MAX_ARG_STRLEN = 128 * 1024
VCS_ARGS = ['USE_VCS=1', 'VCS_HOME=/hook/vcs', 'VLOGAN=/bin/true', 'VCS=/bin/true']
XRUN_ARGS = ['USE_XCELIUM=1', 'XCELIUM_TOOLS=/hook/xcelium', 'XRUN_GCC_VERS=hook',
             'XRUN=/bin/true']
QUESTA_ARGS = ['USE_QUESTA=1', 'QUESTA_HOME=/hook/questa', 'VLIB=/bin/true', 'SCCOM=/bin/true']
COMMANDS = (('vcs link', VCS_ARGS, r'\.link\.sh'),
            ('xrun snapshot', XRUN_ARGS, r'snapshot\.sh'),
            ('sccom -link', QUESTA_ARGS, r'sclink\.sh'))


def check(rundir, label, args, scriptPattern):
    result = run(['make', '-C', rundir, '--no-print-directory', '-n', *args, 'all'])
    if result.returncode != 0:
        return [f"{label}: make -n all failed:\n{result.stdout}\n{result.stderr}"]
    scripts = [m.group(1) for m in re.finditer(rf'^/bin/sh (\S*{scriptPattern})$',
                                               result.stdout, re.M)]
    if len(scripts) != 1 or not os.path.isfile(scripts[0]):
        return [f"{label}: expected one `/bin/sh <script>` recipe line, found {scripts}"]
    with open(scripts[0]) as f:
        command = f.read()
    failures = []
    objects = len(re.findall(rf'{PAD_STEM}_\d+\.o\b', command))
    if objects != PAD_SOURCES or len(command) <= MAX_ARG_STRLEN:
        failures.append(f"{label}: {scripts[0]} ({len(command)} bytes) names {objects} of the "
                        f"{PAD_SOURCES} padding objects")
    # The recipe's `cd` target exists in a real build; a dry run makes no directory.
    for directory in re.findall(r'^cd (\S+)', command, re.M):
        os.makedirs(directory, exist_ok=True)
    ran = subprocess.run(['/bin/sh', scripts[0]], capture_output=True, text=True, timeout=600)
    if ran.returncode != 0:
        failures.append(f"{label}: /bin/sh {scripts[0]} failed (rc={ran.returncode}):\n"
                        f"{ran.stderr[-2000:]}")
    try:
        subprocess.run(['/bin/sh', '-c', command], capture_output=True, timeout=600)
        failures.append(f"{label}: /bin/sh -c ran a {len(command)}-byte command; the test "
                        f"no longer exceeds MAX_ARG_STRLEN")
    except OSError as error:
        if error.errno != errno.E2BIG:
            failures.append(f"{label}: /bin/sh -c failed with {error}, not E2BIG")
    if not failures:
        print(f"PASS: {label}: {len(command)} bytes run from {os.path.basename(scripts[0])}; "
              f"as one /bin/sh -c argument: Argument list too long")
    return failures


def main():
    os.environ.pop('USE_GCC', None)
    work = copy_simple_ip()
    try:
        padDir = os.path.join(work, 'padSrc')
        os.makedirs(padDir)
        sources = [os.path.join(padDir, f'{PAD_STEM}_{i:04d}.cpp') for i in range(PAD_SOURCES)]
        for source in sources:
            open(source, 'w').close()
        with open(os.path.join(work, 'include', 'make', 'shared.mk'), 'a') as f:
            f.write(f'EXTRA_CPP_SRC += {" ".join(sources)}\n')
        make(work, 'db')
        # newmodule scaffolds a rundir Makefile that keeps shared.mk's EXTRA_CPP_SRC.
        os.remove(os.path.join(work, 'rundir', 'Makefile'))
        make(work, 'newmodule')
        point_repo_root(work)
        rundir = os.path.join(work, 'rundir')
        failures = []
        for label, args, pattern in COMMANDS:
            failures += check(rundir, label, args, pattern)
    finally:
        remove_tree(work)
    if failures:
        for failure in failures:
            print(f"FAIL: {failure}")
        print("SOME TESTS FAILED")
        return 1
    print("ALL TESTS PASSED")
    return 0


if __name__ == '__main__':
    sys.exit(main())
