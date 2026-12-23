#!/usr/bin/env python3
"""Reproducers for review findings 5 to 8 against clock sleep, the BFM idle path and the
rdy_vld_channel direct rendezvous.

  5 obs, read    a clock asleep in a nominal high phase reads low, and a negedge or
                 value-change observer that finds it at run time gets its fall a clock late
  6 rises, rv6   the rise count rebuilt at a wake leaves out the time-0 rise of a clock that
                 starts high, so a rdy_vld write woken one clock after it idled returns a
                 clock late
  7 rv7, apb7    after an idle wake at the offer point a write or an APB read returns at the
                 offer point, where the polling loop returns at the last sample point
  8 order        a direct rendezvous clears ready or valid during evaluation, so get_rdy(),
                 isActive() and a first peek() depend on the order the kernel runs processes

The clock cases run the generated wrapper's clock (clock_step() from
templates/systemc/module_hdl_wrapper.py, through _hdl_clock_gen.py) on a DUT stand-in with no
clock observer, check that the clock slept, and compare what the model and the observers see
with a run under A2C_NO_CLK_SLEEP=1 and, for the BFM cases, A2C_BFM_POLL=1.
usage: test_bfm_sleep_review2.py [--only 5,6,7,8]
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

from _addrctl_helpers import test_dir
from _hdl_clock_gen import write_clock_header
from test_watchdog_no_terminator import buildProbe

FIXTURE = os.path.join(test_dir, 'fixtures', 'bfm-sleep-review2')
MODES = (('sleep', {}), ('A2C_NO_CLK_SLEEP=1', {'A2C_NO_CLK_SLEEP': '1'}), ('A2C_BFM_POLL=1', {'A2C_BFM_POLL': '1'}))


def build(work):
    d = os.path.join(work, 'probe')
    os.makedirs(d)
    shutil.copy(os.path.join(test_dir, 'fixtures', 'bfm-edge-findings', 'apb_types.h'), d)
    write_clock_header(os.path.join(d, 'a2c_gen_clock.h'), 'a2cGenClock', [('clk', 10, 'ns')])
    with open(os.path.join(FIXTURE, 'bfm_sleep_probe.cpp')) as f:
        exe = buildProbe(d, f.read())
    return (exe, '') if os.path.exists(exe) else (None, exe)


def run(exe, args, env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('A2C_')}
    e.update(env)
    r = subprocess.run([exe] + [str(a) for a in args], capture_output=True, text=True, timeout=120, env=e)
    return r.returncode, r.stdout + r.stderr


def seen(text):
    return [m.group(0) for m in re.finditer(r'^(?:OBS|CHG|READ|WRITE|APB).*$', text, re.M)]


def compare(exe, name, args, modes):
    """The sleep run must sleep and show what each reference run shows."""
    runs = {label: run(exe, args, env) for label, env in modes}
    detail = '\n'.join(f'--- {k} rc={rc}\n{t}' for k, (rc, t) in runs.items())
    rc, text = runs['sleep']
    out = [(rc == 0 and 'SLEPT 1' in text, f'{name}: precondition, the clock sleeps', detail)]
    ref = seen(text)
    for label, (rc_r, text_r) in runs.items():
        if label != 'sleep':
            out.append((rc_r == 0 and bool(ref) and ref == seen(text_r), f'{name}: the sleep run sees what {label} sees', detail))
    return out


def case_5(exe):
    both = MODES[:2]
    return (compare(exe, '5 obs: negedge and value-change observers found at 22 and 32 ns', ['obs'], both)
            + compare(exe, '5 read: read() at 22..44 ns gives the free-running level', ['read'], both))


def case_6(exe):
    out = []
    for label, env in MODES[:2]:
        rc, text = run(exe, ['rises'], env)
        n = [int(x) for x in re.findall(r'RISES at=\S+ n=(\d+)', text)]
        out.append((rc == 0 and n == [6, 21] and ('SLEPT 1' in text) == (label == 'sleep'),
                    f'6 rises, {label}: 6 rises (time 0 to 50 ns) at a wake at 57 ns, 21 at 203 ns (got {n})', text))
    out += compare(exe, '6 rv: write idle at 15 ns, rdy rises at 21 ns', ['rv', 21000, 11000], MODES)
    return out


def case_7(exe):
    return (compare(exe, '7 rv: rdy rises at the offer point of the clock at 20 ns', ['rv', 22500, 11000], MODES)
            + compare(exe, '7 rv: rdy rises at the offer point of the clock at 50 ns', ['rv', 52500, 1000], MODES)
            + compare(exe, '7 apb: PREADY rises at the offer point of the clock at 50 ns', ['apb', 52500, 1000], MODES))


def case_8(exe):
    want = {'rdy': 'ORDER rdy same_delta=1 next_delta=0', 'vld': 'ORDER vld same_delta=1 next_delta=0',
            'peek': 'ORDER peek at=1.000 value=0x55'}
    out = []
    for kind, line in want.items():
        for first in (0, 1):
            rc, text = run(exe, ['order', kind, first], {})
            out.append((rc == 0 and line in text,
                        f'8 {kind}, {"observer" if first else "other side"} first: {line}', text))
    return out


CASES = {'5': case_5, '6': case_6, '7': case_7, '8': case_8}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', default='', help='comma-separated findings: ' + ','.join(CASES))
    names = [n for n in ap.parse_args().only.split(',') if n] or list(CASES)
    failures = []
    with tempfile.TemporaryDirectory(prefix='bfm_sleep_review2_') as work:
        exe, diag = build(work)
        if not exe:
            print(f'FAIL: probe build\n{diag}')
            return 1
        for name in names:
            for ok, message, detail in CASES[name](exe):
                print(f"{'PASS' if ok else 'FAIL'}: {message}")
                if not ok:
                    print(detail)
                    failures.append(message)
    if failures:
        print(f'SOME TESTS FAILED ({len(failures)})')
        return 1
    print('ALL TESTS PASSED')
    return 0


if __name__ == '__main__':
    sys.exit(main())
