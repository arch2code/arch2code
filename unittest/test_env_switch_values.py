#!/usr/bin/env python3
"""An A2C_* on/off switch is on only for 1, true or yes.

The run-time switches (A2C_BFM_POLL, A2C_VL_FALL_EVAL) are read through
a2cEnvOn() in common/systemc/a2cEnv.h. A read that tests only whether the
variable is set turns the switch on for A2C_X=0. The test:
- compiles a2cEnvOn() and checks it for set and unset values;
- scans the framework sources (common, interfaces, templates, include, and pro/
  where present) for a getenv("A2C_...") whose result is used only as a
  pointer test.
"""

import os
import re
import subprocess
import sys
import tempfile

from _addrctl_helpers import base_dir

VALUES = (('1', True), ('true', True), ('yes', True), ('0', False), ('', False),
          ('false', False), ('no', False), ('2', False), (None, False))
PROGRAM = r'''
#include "a2cEnv.h"
#include <cstdio>
int main() { std::printf("%d\n", a2cEnvOn("A2C_TEST_SWITCH") ? 1 : 0); return 0; }
'''
PRESENCE = re.compile(r'getenv\("(A2C_\w+)"\)\s*(?:!=\s*nullptr\b|\))')


def main():
    failures = []

    def check(ok, message, detail=''):
        print(f"{'PASS' if ok else 'FAIL'}: {message}")
        if not ok:
            if detail:
                print(detail)
            failures.append(message)

    with tempfile.TemporaryDirectory(prefix='env_switch_') as work:
        src = os.path.join(work, 'switch.cpp')
        exe = os.path.join(work, 'switch')
        with open(src, 'w') as f:
            f.write(PROGRAM)
        b = subprocess.run([os.environ.get('CXX', 'clang++'), '-std=c++17', '-I',
                            os.path.join(base_dir, 'common', 'systemc'), src, '-o', exe],
                           capture_output=True, text=True)
        check(b.returncode == 0, 'a2cEnv.h compiles on its own', b.stderr)
        if b.returncode == 0:
            for value, on in VALUES:
                env = {k: v for k, v in os.environ.items() if k != 'A2C_TEST_SWITCH'}
                if value is not None:
                    env['A2C_TEST_SWITCH'] = value
                r = subprocess.run([exe], capture_output=True, text=True, env=env)
                shown = 'unset' if value is None else repr(value)
                check(r.stdout.strip() == ('1' if on else '0'),
                      f"a2cEnvOn is {'on' if on else 'off'} for {shown}", r.stdout)

    bad = []
    for sub in ('common', 'interfaces', 'templates', 'include',
                os.path.join('pro', 'common'), os.path.join('pro', 'interfaces'), os.path.join('pro', 'templates')):
        for dp, _, fn in os.walk(os.path.join(base_dir, sub)):
            for f in fn:
                if not f.endswith(('.h', '.cpp', '.cppm', '.py', '.mk', '.sv')):
                    continue
                p = os.path.join(dp, f)
                with open(p, errors='replace') as fh:
                    for i, line in enumerate(fh, 1):
                        m = PRESENCE.search(line)
                        if m and not re.search(r'strcmp|atoi|\[0\]|"0"|==\s*0', line):
                            bad.append(f'{os.path.relpath(p, base_dir)}:{i} {m.group(1)}')
    check(not bad, 'no framework source turns an A2C_* switch on because it is set' +
          (f': {"; ".join(bad[:6])}' if bad else ''))

    if failures:
        print('SOME TESTS FAILED')
        return 1
    print('ALL TESTS PASSED')
    return 0


if __name__ == '__main__':
    sys.exit(main())
