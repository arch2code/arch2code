#!/usr/bin/env python3
"""The event-driven BFM idle paths give the polling paths' results.

Probes built against the framework sources (buildProbe) drive a real BFM from
a hand-written RTL stand-in and check what the HDL and the model see. Each runs
with the default event-driven idle and with A2C_BFM_POLL=1 (the polling
loops); both must give the same, correct result.

- apb reset: apb_dst_bfm's first access phase is cut by a reset, the BFM
  redrives it, and PREADY stays low for p3 rising edges of the redriven access
  phase, then rises between two edges. The completion reports wait_cycles = p3:
  the edges counted before the reset are not carried over.
- apb delta: PREADY rises at delta p2 of an edge's timestep after p1 edges with
  it low, PRDATA one delta later. The read returns 0xbeef with wait_cycles = p1,
  completing at 37.5 + 10 * p1 ns, for every p1 in 0..4 and p2 in 0..4.
- rdy_vld: the clock is low and reset released from time 0; the model enters
  read() p1 ps after the first rising edge and the HDL raises vld p2 ps after
  it, before the BFM has measured the clock. The handshake takes place at the
  2nd rising edge, in the default and the polling path: a read() that starts
  in the first high phase, before its falling edge, raises ready then.
- edge start: a clock written high during construction, as the HDL wrapper
  does under Verilator. A rising-edge callback registered with bfmEdgeHub in a
  constructor is called once at that start and once per later rise.

usage: test_bfm_edge_findings.py [--only apb_reset,apb_delta,rdy_vld,edge_start]
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

from _addrctl_helpers import test_dir
from test_watchdog_no_terminator import buildProbe

FIXTURE = os.path.join(test_dir, 'fixtures', 'bfm-edge-findings')
MODES = (('default', {}), ('A2C_BFM_POLL=1', {'A2C_BFM_POLL': '1'}))


def probe(work, name):
    d = os.path.join(work, name)
    os.makedirs(d)
    shutil.copy(os.path.join(FIXTURE, 'apb_types.h'), d)
    with open(os.path.join(FIXTURE, name + '.cpp')) as f:
        exe = buildProbe(d, f.read())
    return (exe, '') if os.path.exists(exe) else (None, exe)


def run(exe, args, env):
    e = {k: v for k, v in os.environ.items() if k != 'A2C_BFM_POLL'}
    e.update(env)
    r = subprocess.run([exe] + [str(a) for a in args], capture_output=True, text=True, timeout=120, env=e)
    return r.returncode, r.stdout + r.stderr


def case_apb_reset(work):
    exe, diag = probe(work, 'apb_probe')
    if not exe:
        return [(False, 'apb reset: probe build', diag)]
    out = []
    for label, env in MODES:
        for p1, p2, p3 in ((3, 5, 3), (3, 5, 1), (1, 5, 2), (3, 5, 4)):
            rc, text = run(exe, ['reset', p1, p2, p3], env)
            m = re.search(r'wait_cycles=(\d+)', text)
            out.append((rc == 0 and m is not None and int(m.group(1)) == p3,
                        f'apb reset, {label}: reset {p1} ns into the access phase, PREADY low for {p3} edges '
                        f'of the redrive gives wait_cycles={p3}', text))
    return out


def case_apb_delta(work):
    exe, diag = probe(work, 'apb_probe')
    if not exe:
        return [(False, 'apb delta: probe build', diag)]
    out = []
    for label, env in MODES:
        bad = []
        for p1 in range(5):
            for p2 in range(5):
                rc, text = run(exe, ['delta', p1, p2, 0], env)
                done = re.search(r'RESULT test=delta done_ns=([\d.]+) rdata=0x([0-9a-f]+)', text)
                wc = re.search(r'READ addr=0x10 data=0xbeef wait_cycles=(\d+) pslverr=0', text)
                if not (rc == 0 and done and wc and float(done.group(1)) == 37.5 + 10 * p1 and
                        int(done.group(2), 16) == 0xbeef and int(wc.group(1)) == p1):
                    bad.append((p1, p2, text))
        out.append((not bad, f'apb delta, {label}: PREADY at delta 0..4 after 0..4 low edges reads 0xbeef '
                    f'with wait_cycles = edges low, done at 37.5 + 10 * edges ns',
                    bad and 'first mismatch p1=%d p2=%d\n%s' % bad[0]))
    return out


def case_rdy_vld(work):
    exe, diag = probe(work, 'rv_probe')
    if not exe:
        return [(False, 'rdy_vld: probe build', diag)]
    out = []
    for label, env in MODES:
        for p1, p2, edge in ((1, 2000, 2), (1, 100, 2), (1, 4000, 2), (1, 4900, 2), (1, 1, 2), (0, 2000, 2)):
            rc, text = run(exe, [p1, p2], env)
            m = re.search(r'hs_edge=(-?\d+)', text)
            out.append((rc == 0 and m is not None and int(m.group(1)) == edge,
                        f'rdy_vld, {label}: reader at +{p1} ps, vld at +{p2} ps hands over at rising edge {edge}', text))
    return out


def case_edge_start(work):
    exe, diag = probe(work, 'edge_start_probe')
    if not exe:
        return [(False, 'edge start: probe build', diag)]
    rc, text = run(exe, [], {})
    return [(rc == 0 and 'CALLS_AT_START=1' in text and 'CALLS_AFTER_RISE=2' in text,
             'edge start: a callback registered in a constructor is called for a clock that starts high, '
             'then once per rise', text)]


CASES = {'apb_reset': case_apb_reset, 'apb_delta': case_apb_delta, 'rdy_vld': case_rdy_vld,
         'edge_start': case_edge_start}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', default='', help='comma-separated cases: ' + ','.join(CASES))
    names = [n for n in ap.parse_args().only.split(',') if n] or list(CASES)
    failures = []
    with tempfile.TemporaryDirectory(prefix='bfm_edge_findings_') as work:
        for name in names:
            sub = os.path.join(work, name)
            os.makedirs(sub)
            for ok, message, detail in CASES[name](sub):
                print(f"{'PASS' if ok else 'FAIL'}: {message}")
                if not ok:
                    if detail:
                        print(detail)
                    failures.append(message)
    if failures:
        print('SOME TESTS FAILED')
        return 1
    print('ALL TESTS PASSED')
    return 0


if __name__ == '__main__':
    sys.exit(main())
