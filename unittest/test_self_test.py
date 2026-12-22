#!/usr/bin/env python3
"""Unit tests for selfTest.py, the checks behind `make -C builder selftest`.

- A project step runs as a top-level make. `make selftest` exports MAKEFLAGS,
  MFLAGS and MAKELEVEL, and a step that inherits them runs as a sub-make, which
  a2c-common.mk treats differently from the user's own make.
- The header row reads the header path from the compiler's -H output, whatever
  diagnostics come before it, and an output with no path is a failed row.
"""

import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import selfTest

PASS = 0
FAIL = 0


def check(cond, msg):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  PASS: {msg}")
    else:
        FAIL += 1
        print(f"  FAIL: {msg}")


def test_step_does_not_inherit_make_variables():
    print("test_step_does_not_inherit_make_variables")
    names = ('MAKEFLAGS', 'MFLAGS', 'MAKELEVEL')
    saved = {name: os.environ.get(name) for name in names}
    os.environ.update({'MAKEFLAGS': 'w -- A=1', 'MFLAGS': '-w', 'MAKELEVEL': '1'})
    try:
        with tempfile.TemporaryDirectory() as work:
            log = os.path.join(work, 'step.log')
            script = f"import os; print(sorted(n for n in {names!r} if n in os.environ))"
            ok = selfTest.runStep([sys.executable, '-c', script], work, log)
            with open(log) as f:
                seen = f.read().strip()
    finally:
        for name, value in saved.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value
    check(ok, "the step exits 0")
    check(seen == '[]', f"the step sees none of {', '.join(names)} (saw {seen})")


def _headerRows(stderr):
    """Rows checkHeader adds when the compiler prints stderr for its -H output."""
    def fakeRun(argv, **kwargs):
        return subprocess.CompletedProcess(argv, 0, stdout='#define V 7\n', stderr=stderr)
    real = selfTest.subprocess.run
    selfTest.subprocess.run = fakeRun
    rows = []
    try:
        selfTest.checkHeader(rows, 'X', 'c++', 'X_INCLUDE', 'x.h', lambda m: m['V'])
    except Exception as e:
        rows.append(('raised', False, f"{type(e).__name__}: {e}"))
    finally:
        selfTest.subprocess.run = real
    return rows


def test_header_path_skips_leading_diagnostics():
    print("test_header_path_skips_leading_diagnostics")
    rows = _headerRows("warning: unused flag '-isystem/opt'\n. /opt/inc/x.h\n.. /opt/inc/y.h\n")
    check(rows == [('tool: X', True, '7 (/opt/inc/x.h)')], f"the row names /opt/inc/x.h (got {rows})")


def test_header_path_missing_is_a_failed_row():
    print("test_header_path_missing_is_a_failed_row")
    rows = _headerRows("")
    check(len(rows) == 1 and rows[0][0] == 'tool: X' and rows[0][1] is False,
          f"empty -H output gives one failed row for X (got {rows})")


def main():
    test_step_does_not_inherit_make_variables()
    test_header_path_skips_leading_diagnostics()
    test_header_path_missing_is_a_failed_row()
    print(f"\nResult: {'PASS' if FAIL == 0 else 'FAIL'} "
          f"({PASS} checks, {FAIL} failures)")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
