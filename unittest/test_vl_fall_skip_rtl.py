#!/usr/bin/env python3
"""vl_ico_gate's fall skip is exact on Verilated leaves whose clock reaches
more than rising-edge flops.

`unittest/fixtures/vl-fall-skip` has three Verilated leaves, each between a
model source and a model sink that logs every beat and every level it receives
with its time:
- vfsPos, the control: clk is a pure rising-edge trigger;
- vfsComb: clk feeds a clock-gating latch and the gated clock of a counter,
  a clock-selected mux sampled into the beat, and the output level
  clk & d[1], which falls at every falling edge;
- vfsNeg: a falling-edge flop drives the beat and the output level.

Each leaf runs as RTL (--vlInst) with the gate on, with A2C_VL_FALL_EVAL=1
(eval kept on both clock edges), with A2C_BFM_POLL=1, and from a build with
VL_A2C_FAST=0 (no gate at all). Checks:
- the gate takes fall skip on vfsPos only, and gives its reasons for the
  others: vfsComb's clk is not a pure clock (absent from clocks=), and
  vfsNeg's clk has a falling-edge trigger besides the rising one ("trigger 1
  uses 4 prev 3");
- for each leaf, the sink's log is the same line for line, times included,
  in all four runs;
- the level vfsComb drives is 0 at every sample: the BFM samples it before
  each rising edge, after the falling edge has cleared it;
- two mutant gates, each dropping one clause, show the fixture detects each
  clause missing (vfsPos logs the same lines under both):
  - without the trigger-count clause, vfsNeg takes fall skip and its sink logs
    other lines: for fall skip, the count clause alone is the guard;
  - without the pure-clock clause, clk joins vfsComb's clocks and its sink
    logs other lines: the ico region is skipped on clock edges although clk
    feeds combinational logic. This tests the ico gate, not fall skip.
"""

import os
import shutil
import subprocess
import sys
import tempfile

from _addrctl_helpers import base_dir, test_dir
from _make_helpers import shell_make_env
from _tmp_helpers import remove_tree


FIXTURE = os.path.join(test_dir, 'fixtures', 'vl-fall-skip')
GATE = os.path.join(base_dir, 'common', 'verilator', 'vl_ico_gate.py')
BUILD_JOBS = '8'
# Leaf instance -> its sink.
LEAVES = {'uPos': 'uSnkP', 'uComb': 'uSnkC', 'uNeg': 'uSnkN'}
TOPS = {'uPos': 'vfsPos_hdl_sv_wrapper', 'uComb': 'vfsComb_hdl_sv_wrapper', 'uNeg': 'vfsNeg_hdl_sv_wrapper'}
# The clause each mutant gate drops; each must appear exactly once.
COUNT_CLAUSE = ("        if len(trig) == 1 and uses == 3 and prevuses == 2 and tb:\n", "        if tb:\n")
PURITY_CLAUSE = ("        if any(len(re.findall(r'\\b' + var + r'\\b', ico)) != 1 for _, var in copies[p]): continue\n", "")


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


def build(tmp, name, *args):
    """A copy of the fixture, generated and built with VL_DUT=1 and args.
    Returns the project path and the vl_ico_gate decision of each top."""
    project = os.path.join(tmp, name)
    shutil.copytree(FIXTURE, project, ignore=shutil.ignore_patterns(
        '*.db', '*.db-*', '.gen', 'build', 'compile_commands.json'))
    for target in ('db', 'gen'):
        require(make(project, target), f"{name}: make {target}")
    out = require(make(project, 'all', 'VL_DUT=1', *args, directory=os.path.join(project, 'rundir')),
                  f"{name}: make all VL_DUT=1")
    gate = {}
    for line in out.splitlines():
        if 'vl_ico_gate: ' in line:
            words = line[line.index('vl_ico_gate: '):].split(' ', 2)
            gate[words[1]] = words[2]
    return project, gate


def run(project, leaf, **env):
    e = {k: v for k, v in os.environ.items() if k not in ('A2C_BFM_POLL', 'A2C_VL_FALL_EVAL')}
    e.update(env)
    r = subprocess.run(['./run', 'vfsTop', '--vlInst', f'tb.vfsTop.{leaf}'], capture_output=True,
                       text=True, timeout=300, cwd=os.path.join(project, 'rundir', 'build'), env=e)
    tag = f'VFS tb.vfsTop.{LEAVES[leaf]} '
    lines = [line[line.index(tag):] for line in r.stdout.splitlines() if tag in line]
    return r.returncode, lines, r.stdout[-3000:] + r.stderr[-3000:]


def clock_list(decision):
    """The clocks= names of a vl_ico_gate decision."""
    k = decision.find('clocks=')
    return decision[k + 7:].split(' ', 1)[0].rstrip(',').split(',') if k >= 0 else []


def build_mutant(tmp, name, clause):
    """build() with a copy of vl_ico_gate.py that lacks one clause."""
    old, new = clause
    text = open(GATE).read()
    if text.count(old) != 1:
        raise RuntimeError(f"vl_ico_gate.py no longer holds {old.strip()!r} once; update {name}")
    mutant = os.path.join(tmp, f'vl_ico_gate_{name}.py')
    with open(mutant, 'w') as f:
        f.write(text.replace(old, new))
    return build(tmp, name, f'VL_TOP_MAKE={sys.executable} {mutant} --make')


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

    tmp = tempfile.mkdtemp(prefix='vl_fall_skip_', dir=test_dir)
    try:
        on, gate = build(tmp, 'on')
        for leaf, top in TOPS.items():
            decision = gate.get(top, '<no decision>')
            if leaf == 'uPos':
                check('fall skip on clk' in decision, f"the gate takes fall skip on {top}", decision)
            else:
                check(decision.startswith('patched') and 'fall skip on' not in decision,
                      f"the gate patches {top} and keeps eval on both edges of clk", decision)
        check('clk' not in clock_list(gate.get(TOPS['uComb'], '')),
              "vfsComb: clk is not a pure clock (absent from clocks=)", gate.get(TOPS['uComb']))
        check('trigger 1 uses 4 prev 3' in gate.get(TOPS['uNeg'], ''),
              "vfsNeg: fall skip refused on the trigger count (trigger 1 uses 4 prev 3)", gate.get(TOPS['uNeg']))

        reference = {}
        for leaf in LEAVES:
            rc, lines, tail = run(on, leaf)
            check(rc == 0 and len([l for l in lines if ' beat ' in l]) == 64,
                  f"{leaf} as RTL, gate on: the run passes and the sink takes 64 beats", tail)
            reference[leaf] = lines
            for label, env in (('A2C_VL_FALL_EVAL=1', {'A2C_VL_FALL_EVAL': '1'}),
                               ('A2C_BFM_POLL=1', {'A2C_BFM_POLL': '1'})):
                rc, other, tail = run(on, leaf, **env)
                check(rc == 0 and other == lines,
                      f"{leaf} as RTL, {label}: the sink logs the same lines as with the gate on",
                      f"rc={rc} first difference {first_difference(lines, other)}\n{tail}")
        levels = [l for l in reference['uComb'] if ' lvl ' in l]
        check(levels and all(' lvl 0 ' in l for l in levels),
              "uComb: the level clk & d[1] is 0 at every sample before a rising edge", '\n'.join(levels))

        off, gate = build(tmp, 'off', 'VL_A2C_FAST=0')
        check(not gate, "VL_A2C_FAST=0 builds every top without the gate", str(gate))
        for leaf in LEAVES:
            rc, lines, tail = run(off, leaf)
            check(rc == 0 and lines == reference[leaf],
                  f"{leaf} as RTL, gate off: the sink logs the same lines as with the gate on",
                  f"rc={rc} first difference {first_difference(reference[leaf], lines)}\n{tail}")

        # Without the count clause: fall skip on vfsNeg, whose clk is pure.
        mut, gate = build_mutant(tmp, 'mutant_count', COUNT_CLAUSE)
        for leaf in ('uNeg', 'uPos'):
            decision = gate.get(TOPS[leaf], '<no decision>')
            rc, lines, tail = run(mut, leaf)
            if leaf == 'uNeg':
                check('fall skip on clk' in decision and lines != reference[leaf],
                      "count-clause mutant: uNeg takes fall skip and its sink logs other lines",
                      f"{decision}\nfirst difference {first_difference(reference[leaf], lines)}")
            elif leaf == 'uPos':
                check(rc == 0 and lines == reference[leaf],
                      "count-clause mutant: uPos still logs the same lines", first_difference(reference[leaf], lines))

        # Without the purity clause: clk becomes a clock of vfsComb and the ico
        # region is skipped on its edges.
        mut, gate = build_mutant(tmp, 'mutant_purity', PURITY_CLAUSE)
        for leaf in ('uComb', 'uPos'):
            decision = gate.get(TOPS[leaf], '<no decision>')
            rc, lines, tail = run(mut, leaf)
            if leaf == 'uComb':
                check('clk' in clock_list(decision) and lines != reference[leaf],
                      "purity-clause mutant: clk is a clock of uComb and its sink logs other lines",
                      f"{decision}\nfirst difference {first_difference(reference[leaf], lines)}")
            elif leaf == 'uPos':
                check(rc == 0 and lines == reference[leaf],
                      "purity-clause mutant: uPos still logs the same lines", first_difference(reference[leaf], lines))
    finally:
        remove_tree(tmp)

    if failures:
        print(f"\n{len(failures)} check(s) failed")
        print("SOME TESTS FAILED")
        return 1
    print("\nALL TESTS PASSED")
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
