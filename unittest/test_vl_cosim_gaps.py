#!/usr/bin/env python3
"""Co-simulation of a status that changes with a beat.

`unittest/fixtures/vl-cosim-gaps` has one Verilated leaf between models:
- vcgLvl offers beat k and shows k on its status lvl from the same edge, and
  shows VCG_TAKEN from the edge that takes the beat. vcgSnk peeks at each
  beat, reads lvl, then takes the beat; lvl must be k. status_src_bfm takes
  the pins' value one step before the offer point of the clock in which they
  change, before any beat of that clock is offered. Sampled at the rising
  edge instead, lvl reaches the model a clock late and the peek sees
  VCG_TAKEN.

The fixture runs with the model alone and with the leaf as RTL (--vlInst),
also with --delay 10 and with A2C_BFM_POLL=1. Every run passes, and its VCG
lines, the levels seen, equal the model-only run's line for line.

usage: test_vl_cosim_gaps.py
"""

import os
import shutil
import subprocess
import sys
import tempfile

from _addrctl_helpers import base_dir, test_dir
from _make_helpers import shell_make_env
from _tmp_helpers import remove_tree


FIXTURE = os.path.join(test_dir, 'fixtures', 'vl-cosim-gaps')
BUILD_JOBS = os.environ.get('BUILD_JOBS', '8')
BEATS = 48
# The leaf runs as RTL alone, with --delay 10 and with the BFMs polling.
LEAVES = ('uLvl',)
RUNS = [('model', [], {})] + [
    (f'{leaf}{label}', ['--vlInst', f'tb.vcgTop.{leaf}'] + args, env)
    for leaf in LEAVES
    for label, args, env in (('', [], {}), (' --delay 10', ['--delay', '10'], {}),
                             (' A2C_BFM_POLL=1', [], {'A2C_BFM_POLL': '1'}))]


def make(project, *args, directory=None):
    cmd = ['make', '-C', directory or project, f'-j{BUILD_JOBS}',
           f'REPO_ROOT={project}', f'A2C_ROOT={base_dir}', *args]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=3600,
                          env=shell_make_env())


def require(result, what):
    if result.returncode != 0:
        raise RuntimeError(f"{what} failed (rc={result.returncode}):\n"
                           f"{result.stdout[-4000:]}\n{result.stderr[-4000:]}")
    return result.stdout + result.stderr


def build(tmp):
    """A copy of the fixture, generated and built with VL_DUT=1."""
    project = os.path.join(tmp, 'vcg')
    shutil.copytree(FIXTURE, project, ignore=shutil.ignore_patterns(
        '*.db', '*.db-*', '.gen', 'build', 'compile_commands.json'))
    for target in ('db', 'gen'):
        require(make(project, target), f"make {target}")
    require(make(project, 'all', 'VL_DUT=1', directory=os.path.join(project, 'rundir')), "make all VL_DUT=1")
    return project


def run(project, args, env):
    e = {k: v for k, v in os.environ.items() if k != 'A2C_BFM_POLL'}
    e.update(env)
    r = subprocess.run(['./run', 'vcgTop'] + args, capture_output=True, text=True, timeout=300,
                       cwd=os.path.join(project, 'rundir', 'build'), env=e)
    out = r.stdout + r.stderr
    # The text from the tag on, so log prefixes with times drop out.
    lines = [line[line.index('VCG '):] for line in r.stdout.splitlines() if 'VCG ' in line]
    errors = [line for line in out.splitlines() if 'VCG_ERROR' in line]
    return r.returncode, lines, errors, out[-3000:]


def first_difference(a, b):
    for i in range(max(len(a), len(b))):
        x = a[i] if i < len(a) else '<none>'
        y = b[i] if i < len(b) else '<none>'
        if x != y:
            return f"line {i}: {x!r} vs {y!r}"
    return 'none'


def main():
    failures = []

    def check(ok, message, detail=''):
        print(f"{'PASS' if ok else 'FAIL'}: {message}")
        if not ok:
            failures.append(message)
            if detail:
                print(detail)

    # Under TMPDIR, where a failing run leaves it.
    tmp = tempfile.mkdtemp(prefix='vl_cosim_gaps_')
    try:
        project = build(tmp)
        reference = None
        for label, args, env in RUNS:
            rc, lines, errors, tail = run(project, args, env)
            beats = [l for l in lines if l.startswith('VCG beat ')]
            check(rc == 0 and not errors and len(beats) == BEATS,
                  f"{label}: the run passes with {BEATS} beats, each peeked at with its own level",
                  f"rc={rc} beat={len(beats)}\n" + '\n'.join(errors[:5]) + f"\n{tail}")
            if reference is None:
                reference = lines
            else:
                check(lines == reference, f"{label}: the VCG lines equal the model-only run's",
                      f"first difference {first_difference(reference, lines)}")
    finally:
        if not failures:
            remove_tree(tmp)
        else:
            print(f"kept {tmp}")

    if failures:
        print(f"{len(failures)} check(s) failed")
        return 1
    print("all checks passed")
    return 0


if __name__ == '__main__':
    sys.exit(main())
