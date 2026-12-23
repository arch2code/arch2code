#!/usr/bin/env python3
"""BFM idle waits against the polling loop, and the rdy_vld_channel direct rendezvous.

  idle   a rdy_vld write or an APB read whose ready rises at the offer point, after the BFM
         went idle waiting for it, returns where the polling loop returns: at the last
         sample point, not at the offer point the polling loop already passed
  order  get_rdy(), isActive() and a first peek() in the delta of a direct rendezvous give
         the same answer whichever process the kernel runs first

The idle cases run the generated wrapper's clock (clock_step() from
templates/systemc/module_hdl_wrapper.py, through _hdl_clock_gen.py), which gives the BFMs
shared clock timing, and compare each run with one under A2C_BFM_POLL=1.
usage: test_bfm_idle_rendezvous.py [--only idle,order]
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

FIXTURE = os.path.join(test_dir, 'fixtures', 'bfm-idle-rendezvous')


def build(work):
    d = os.path.join(work, 'probe')
    os.makedirs(d)
    shutil.copy(os.path.join(test_dir, 'fixtures', 'bfm-edge-findings', 'apb_types.h'), d)
    write_clock_header(os.path.join(d, 'a2c_gen_clock.h'), 'a2cGenClock', [('clk', 10, 'ns')])
    with open(os.path.join(FIXTURE, 'bfm_idle_probe.cpp')) as f:
        exe = buildProbe(d, f.read())
    return (exe, '') if os.path.exists(exe) else (None, exe)


def run(exe, args, env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('A2C_')}
    e.update(env)
    r = subprocess.run([exe] + [str(a) for a in args], capture_output=True, text=True, timeout=120, env=e)
    return r.returncode, r.stdout + r.stderr


def seen(text):
    return [m.group(0) for m in re.finditer(r'^(?:WRITE|APB).*$', text, re.M)]


def compare(exe, name, args):
    """The event-driven run must show what the polling run shows."""
    rc, text = run(exe, args, {})
    rc_p, text_p = run(exe, args, {'A2C_BFM_POLL': '1'})
    ref = seen(text_p)
    return [(rc == 0 and rc_p == 0 and bool(ref) and seen(text) == ref, f'{name}: as with A2C_BFM_POLL=1',
             f'--- default rc={rc}\n{text}\n--- A2C_BFM_POLL=1 rc={rc_p}\n{text_p}')]


def case_idle(exe):
    return (compare(exe, 'idle rv: write idle at 15 ns, rdy rises at 21 ns', ['rv', 21000, 11000])
            + compare(exe, 'idle rv: rdy rises at the offer point of the clock at 20 ns', ['rv', 22500, 11000])
            + compare(exe, 'idle rv: rdy rises at the offer point of the clock at 50 ns', ['rv', 52500, 1000])
            + compare(exe, 'idle apb: PREADY rises at the offer point of the clock at 50 ns', ['apb', 52500, 1000]))


def case_order(exe):
    want = {'rdy': 'ORDER rdy same_delta=1 next_delta=0', 'vld': 'ORDER vld same_delta=1 next_delta=0',
            'peek': 'ORDER peek at=1.000 value=0x55'}
    out = []
    for kind, line in want.items():
        for first in (0, 1):
            rc, text = run(exe, ['order', kind, first], {})
            out.append((rc == 0 and line in text,
                        f'order {kind}, {"observer" if first else "other side"} first: {line}', text))
    return out


CASES = {'idle': case_idle, 'order': case_order}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', default='', help='comma-separated cases: ' + ','.join(CASES))
    names = [n for n in ap.parse_args().only.split(',') if n] or list(CASES)
    failures = []
    with tempfile.TemporaryDirectory(prefix='bfm_idle_rendezvous_') as work:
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
