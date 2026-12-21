#!/usr/bin/env python3
"""Another simulator release reruns every build step that uses it (#216).

The C++ objects compile against the release's SystemC headers, and the run
scripts name its tools by path. Each step reruns when its parse-time record
changes, so the release must be in the records:
- Questa: the build flavour holds QUESTA_HOME, which recompiles the C++; the
  vlog, sccom -link, vopt and run-script records hold the tools their step
  runs (VLIB and VLOG, SCCOM, VOPT, VSIM);
- Xcelium: the build flavour holds XCELIUM_TOOLS, and the snapshot and
  run-script records hold XRUN.

Dry runs in a private copy of examples/simple_ip, with placeholder installs.
A first dry run writes the records for release A. A second one with A leaves
every record untouched, so the release itself reruns nothing. A third with
release B must rewrite every record and name B in it.
"""

import os
import subprocess
import sys
import time

from test_file_prefix import copy_simple_ip, make
from _tmp_helpers import remove_tree

BOOST = 'BOOST_LIBS=-lboost_program_options -L/hook/boost'


def env():
    e = os.environ.copy()
    e['NO_COLOR'] = '1'
    e['BOOST_INCLUDE'] = '/hook/boost/include'
    for name in ('USE_GCC', 'USE_VCS', 'USE_XCELIUM', 'USE_QUESTA', 'QUESTA_HOME', 'XCELIUM_TOOLS', 'XRUN',
                 'XRUN_GCC_VERS', 'VL_DUT', 'LD_BOOST', 'BOOST_LIBS', 'QUESTA_PTRARRAY_COPY'):
        e.pop(name, None)
    return e


def dryRun(rundir, *args):
    return subprocess.run(['make', '-C', rundir, '--no-print-directory', '-n', 'all', BOOST, *args],
                          capture_output=True, text=True, timeout=3600, env=env())


def records(buildDir, names):
    found = {}
    for d, _, files in os.walk(buildDir):
        for f in files:
            if f in names:
                p = os.path.join(d, f)
                found[os.path.relpath(p, buildDir)] = (os.stat(p).st_mtime_ns, open(p).read())
    return found


def checkRelease(rundir, flow, buildDir, names, argsFor, homeA, homeB):
    """Dry runs with release A, A again and B; returns the problems."""
    problems = []
    first = dryRun(rundir, *argsFor(homeA))
    if first.returncode != 0:
        return [f"{flow}: dry run with release A failed:\n{first.stderr}"]
    a = records(buildDir, names)
    if sorted(os.path.basename(k) for k in a) != sorted(names):
        return [f"{flow}: records {sorted(a)} are not {sorted(names)}"]
    time.sleep(1.1)
    same = dryRun(rundir, *argsFor(homeA))
    again = records(buildDir, names)
    if same.returncode != 0 or again != a:
        problems.append(f"{flow}: the same release rewrites {[k for k in a if again.get(k) != a[k]]}")
    time.sleep(1.1)
    other = dryRun(rundir, *argsFor(homeB))
    b = records(buildDir, names)
    if other.returncode != 0:
        return problems + [f"{flow}: dry run with release B failed:\n{other.stderr}"]
    for k in sorted(a):
        if k not in b or b[k] == a[k] or homeB not in b[k][1]:
            problems.append(f"{flow}: release B leaves the record {k} as {a[k][1].strip()[:200]!r}, "
                            f"so its step does not rerun")
    return problems


def main():
    work = copy_simple_ip()
    try:
        rundir = os.path.join(work, 'rundir')
        make(work, 'db')
        failures = []

        def questa(home):
            return ['USE_QUESTA=1', f'QUESTA_HOME={home}']
        failures += checkRelease(rundir, 'Questa', os.path.join(rundir, 'build_questa'),
                                 ['.build_flavor', 'vlog_opts', 'sclink_opts', 'opts', 'r_opts'], questa,
                                 '/hook/questa-2026.2', '/hook/questa-2026.3')

        def xcelium(tools):
            return ['USE_XCELIUM=1', f'XCELIUM_TOOLS={tools}', f'XRUN={tools}/bin/xrun', 'XRUN_GCC_VERS=hook']
        failures += checkRelease(rundir, 'Xcelium', os.path.join(rundir, 'build_xrun'),
                                 ['.build_flavor', 'opts', 'r_opts'], xcelium,
                                 '/hook/xcelium-25.09', '/hook/xcelium-26.03')

        if failures:
            for failure in failures:
                print(f"FAIL: {failure}")
            print("SOME TESTS FAILED")
            return 1
        print("PASS: another Questa or Xcelium release rewrites the build flavour and every step's record; "
              "the same release rewrites none")
        print("ALL TESTS PASSED")
        return 0
    finally:
        remove_tree(work)


if __name__ == '__main__':
    sys.exit(main())
