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
- the level vfsComb drives, clk & d[1], takes exactly the values of d[1],
  bit 1 of each sample vfsSrc sends in turn, each at the status BFM's sample
  point, half the high phase less one step after a rising edge. The BFM
  samples in the high phase, where the level equals d[1], so the level shows
  that sample point and the RTL's d. It does not show that eval ran at the
  falling edge: with that eval skipped the level would stay high through the
  low phase, where no sample falls. Fall eval on vfsComb is shown by the gate
  decision (no fall skip, clk not a pure clock) and by the beats, whose a (the
  counter on the latch-gated clock) and b (sel = clk ? d : ~d) depend on the
  low phase: the sink logs the same lines with the gate on, with
  A2C_VL_FALL_EVAL=1 and with no gate;
- two mutant gates, each dropping one clause, show the fixture detects each
  clause missing (vfsPos logs the same lines under both):
  - without the trigger-count clause, vfsNeg takes fall skip and its sink logs
    other lines: for fall skip, the count clause alone is the guard;
  - without the pure-clock clause, clk joins vfsComb's clocks and its sink
    logs other beats: the ico region is skipped on clock edges although clk
    feeds combinational logic. This tests the ico gate, not fall skip, and
    shows that the beats, not the level, carry the clock's combinational
    paths.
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
# vfsSrc's samples; vfsComb's d takes each in turn and its level is clk & d[1].
SAMPLES = [(k * 37 + 5) & 0xff for k in range(64)]
# The fixture clock: 10 ns, high for half of it, on a 1 ps resolution. The
# status BFM samples half the high phase less one step after a rising edge;
# the sink's read() of a beat returns at the rising edge that takes it.
PERIOD_PS = 10000
HIGH_PS = 5000
STEP_PS = 1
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


def picoseconds(text):
    """An sc_time string such as '2502499 ps' or '0 s', in ps."""
    value, unit = text.split()
    return round(float(value) * {'s': 1e12, 'ms': 1e9, 'us': 1e6, 'ns': 1e3, 'ps': 1}[unit])


def level_problems(lines):
    """What is wrong with vfsComb's level lines. The sink logs the channel's
    initial 0, the BFM's first sample (0, in reset; a first write always wakes
    a reader) and then each change of d[1], bit 1 of each sample in turn. The
    run ends at the edge where the sink takes its last beat, which can come
    before the sample point that would show the last change, so that change
    may be missing. Each value after the first must be seen at the status
    BFM's sample point; the rising edges are the times of the beats."""
    levels = [(int(l.split(' lvl ')[1].split()[0]), picoseconds(l.split(' at ')[1])) for l in lines if ' lvl ' in l]
    beats = [picoseconds(l.split(' at ')[1].split(' cnt ')[0]) for l in lines if ' beat ' in l]
    expected = [0, 0]
    for sample in SAMPLES:
        if (sample >> 1) & 1 != expected[-1]:
            expected.append((sample >> 1) & 1)
    problems = []
    values = [v for v, _ in levels]
    if values != expected[:len(values)] or len(values) < len(expected) - 1:
        problems.append(f"values {values}, expected {expected} (the last may be missing)")
    if beats:
        rise = beats[0] % PERIOD_PS
        late = [t for _, t in levels[1:] if (t - rise) % PERIOD_PS != HIGH_PS // 2 - STEP_PS]
        if late:
            problems.append(f"values not seen at the sample point (rise + {HIGH_PS // 2 - STEP_PS} ps): {late[:5]}")
    else:
        problems.append("no beats to find the rising edges from")
    return problems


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
        problems = level_problems(reference['uComb'])
        check(not problems, "uComb: the level clk & d[1] takes the values of d[1], each at the status BFM's "
              "sample point", '\n'.join(problems))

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
                # The level is sampled in the high phase, so the beats carry
                # what the clock's low phase does.
                check([l for l in lines if ' beat ' in l] != [l for l in reference[leaf] if ' beat ' in l],
                      "purity-clause mutant: uComb's beats differ, so the beats show the clock's combinational paths")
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
