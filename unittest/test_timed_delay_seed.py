#!/usr/bin/env python3
"""--seed sets the --delay random streams, and each delay mode draws as stated.

timedDelay seeds one random stream per channel from the global seed
(randFactory::setSeed, which --seed sets in simController.cpp) and the
channel's name. The probe builds a timedDelay for a channel name under a seed
and a mode, setTimed(25), and prints the delay each of 64 calls would take
(getNextDelay()). Checked:
- The same seed and channel give the same draws, in randInit and randFull.
- Two seeds give different randFull draws on the same channel, and different
  randInit draws on at least one of eight channels.
- randInit makes one draw at setTimed() and holds it for the run: every call
  takes the same delay.
- randFull makes a new draw per call: the 64 delays are not all equal, and
  each is within 0 to 25 ns.
The bench rows delay_seed1 and delay_seed2 (verif/bfmBench/rundir/mkregr.py)
check that the bench passes its run seed to --seed; delay_init and
delay_init2 check that randInit holds one draw for the run.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile

from test_watchdog_no_terminator import buildProbe

PROBE_SRC = r"""
#include "systemc.h"
#include "timedDelay.h"
#include <cstdio>
#include <cstdlib>
#include <string>

int sc_main(int argc, char *argv[])
{
    if (argc != 4) {
        std::printf("usage: probe <seed> <randInit|randFull> <channel>\n");
        return 2;
    }
    randFactory::setSeed(std::stoul(argv[1], nullptr, 0));
    const std::string mode = argv[2];
    timedDelay d(argv[3]);
    d.setTimed(25, mode == "randInit" ? TIMED_DELAY_RAND_INIT : TIMED_DELAY_RAND_FULL);
    std::string out;
    for (int i = 0; i < 64; i++) {
        out += (i ? "," : "") + std::to_string(static_cast<unsigned long long>(d.getNextDelay().value() / sc_time(1, SC_NS).value()));
    }
    std::printf("draws %s\n", out.c_str());
    return 0;
}
"""

CHANNELS = [f"tb.bench.uSnd.out{c}" for c in "ABCDEFGH"]
DELAY = 25
FAILURES = []


def check(condition, message):
    print(f"  {'PASS' if condition else 'FAIL'}: {message}")
    if not condition:
        FAILURES.append(message)


def draws(binPath, scLibdir, seed, mode, channel):
    run = subprocess.run([binPath, str(seed), mode, channel], capture_output=True, text=True,
                         timeout=60, env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
    m = re.search(r'^draws (\S+)$', run.stdout, re.M)
    if run.returncode != 0 or not m:
        check(False, f"probe seed {seed} {mode} {channel} prints its draws (status {run.returncode}): "
                     f"{run.stdout}{run.stderr}")
        return None
    return [int(v) for v in m.group(1).split(',')]


def test_timed_delay_seed():
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix='a2c_timed_delay_seed_')
    try:
        binPath = buildProbe(tmpdir, PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"probe must build and link: {binPath}")
            return
        got = {(s, m, c): draws(binPath, scLibdir, s, m, c)
               for s in (1, 2) for m in ('randInit', 'randFull') for c in CHANNELS}
        if None in got.values():
            return
        again = {(m, c): draws(binPath, scLibdir, 1, m, c) for m in ('randInit', 'randFull') for c in CHANNELS}
        for m in ('randInit', 'randFull'):
            check(all(again[(m, c)] == got[(1, m, c)] for c in CHANNELS),
                  f"{m}: seed 1 gives the same draws on every channel in a second run")
        check(all(got[(1, 'randFull', c)] != got[(2, 'randFull', c)] for c in CHANNELS),
              "randFull: seeds 1 and 2 give different draws on every channel")
        check(any(got[(1, 'randInit', c)][0] != got[(2, 'randInit', c)][0] for c in CHANNELS),
              "randInit: seeds 1 and 2 give a different draw on at least one of eight channels "
              f"({[got[(1, 'randInit', c)][0] for c in CHANNELS]} vs {[got[(2, 'randInit', c)][0] for c in CHANNELS]})")
        for s in (1, 2):
            check(all(len(set(got[(s, 'randInit', c)])) == 1 for c in CHANNELS),
                  f"randInit seed {s}: each channel holds one draw for all 64 calls")
            check(all(len(set(got[(s, 'randFull', c)])) > 1 for c in CHANNELS),
                  f"randFull seed {s}: each channel draws again per call (64 delays not all equal)")
            check(all(0 <= v <= DELAY for m in ('randInit', 'randFull') for c in CHANNELS for v in got[(s, m, c)]),
                  f"seed {s}: every draw is within 0 to {DELAY} ns")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    test_timed_delay_seed()
    if FAILURES:
        print(f"\n  SOME TESTS FAILED ({len(FAILURES)})")
        sys.exit(1)
    print("\n  ALL TESTS PASSED!")
    sys.exit(0)
