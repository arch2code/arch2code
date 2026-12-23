#!/usr/bin/env python3
"""Coverage for gated output clocks (spec-clock-reset-requirements.md R27,
R28, V27).

Fixture G: container `dut` holds `uGen`, whose output `gclk` is declared
gated: true, and `uMid`, a container on `gclk` that passes its input down to
`uUseB` and exports `uGen2`'s gated output as its own output `gout`. `uUseA`
runs on the local net `gclk`, `uUseC` on `gout2` (driven by `uMid.gout`) and
`uUseD` on the testbench clock. The checks read the emitted SystemC:
  - each block clock that can reach a gate record has an a2cClock member in
    its Base class, a gated output one that owns its record;
  - each container binds exactly the clocks on a gated path, to the driver
    of the net: a sibling's output, its own input, or, for an export, the
    child's output; the free-running uUseD is not bound;
  - the generated RTL is the same with and without gated: (R27 is model
    only).

Fixture N is the same design with gated: removed: no generated SystemC file
mentions a2cClock (R28). A gated: input clock is rejected (V27).

Fixtures are written outside the repository working tree, as in
test_clock_local_nets.py.
"""

import os
import subprocess
import sys
import tempfile

test_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.dirname(test_dir)
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)
if test_dir not in sys.path:
    sys.path.insert(0, test_dir)

from _tmp_helpers import remove_tree

ARCH2CODE = os.path.join(base_dir, 'arch2code.py')


def _arch2code(*args, cwd):
    env = os.environ.copy()
    env['NO_COLOR'] = '1'
    return subprocess.run([sys.executable, ARCH2CODE, *args],
                          capture_output=True, text=True, timeout=120,
                          cwd=cwd, env=env)


PROJECT = """yamlFormat: 2
projectName: {name}
topInstance: top_tb

projectFiles:
    - ../../yaml/top.yaml

clocks:
    clkRef: {{ desc: "reference clock", default: true, period: 10, timeUnit: ns }}

resets:
    rstRef_n: {{ desc: "reference reset", default: true, clock: clkRef }}

dirs:
    root: ../..

instanceGroups:
    top:
        varType: inst_top
        enumPrefix: INST_TOP_

addressObjects:
    memories:  {{ alignment: memsize, sizeRoundUpPowerOf2: true, sortDescending: true }}
    registers: {{ alignment: 8, sortDescending: true }}

fileGeneration:
    layout: hierarchical
    template: $a2c/templates/fileGen/fileGen.py
"""

DESIGN = """blocks:
    top_tb:
        desc: "testbench container"
        hasRtl: false
        clocks:
            clkRef: {{ default: true }}
        resets:
            rstRef_n: {{ clock: clkRef }}
    dut:
        desc: "container"
        clocks:
            clkRef: {{ default: true }}
        resets:
            rstRef_n: {{ clock: clkRef }}
    gen:
        desc: "a gate"
        clocks:
            clk:  {{ {genClk} }}
            gclk: {{ direction: output{gated} }}
        resets: {{}}
    sink:
        desc: "a consumer"
        resets: {{}}
    mid:
        desc: "a container on a gated clock"
        clocks:
            clk:  {{ }}
            gout: {{ direction: output }}
        resets: {{}}

instances:
    top_tb: {{ container: top_tb, instanceType: top_tb, instGroup: top }}
    u_dut:  {{ container: top_tb, instanceType: dut, instGroup: top }}
    uGen:   {{ container: dut, instanceType: gen, instGroup: top, clocks: {{ clk: clkRef, gclk: gclk }} }}
    uUseA:  {{ container: dut, instanceType: sink, instGroup: top, clocks: {{ clk: gclk }} }}
    uMid:   {{ container: dut, instanceType: mid, instGroup: top, clocks: {{ clk: gclk, gout: gout2 }} }}
    uUseC:  {{ container: dut, instanceType: sink, instGroup: top, clocks: {{ clk: gout2 }} }}
    uUseD:  {{ container: dut, instanceType: sink, instGroup: top, clocks: {{ clk: clkRef }} }}
    uUseB:  {{ container: mid, instanceType: sink, instGroup: top, clocks: {{ clk: clk }} }}
    uGen2:  {{ container: mid, instanceType: gen, instGroup: top, clocks: {{ clk: clk, gclk: gout }} }}
"""

SYSTEMC = ['base/genBase.cppm', 'base/sinkBase.cppm', 'base/midBase.cppm', 'base/dutBase.cppm',
           'model/gen.cppm', 'model/sink.cppm', 'model/mid.cppm', 'model/dut.cppm']
RTL = ['rtl/gen.sv', 'rtl/sink.sv', 'rtl/mid.sv', 'rtl/dut.sv']


def _build(name, design, expect_success=True):
    """Write and build one fixture. Returns (fixture_dir, db_path, result)."""
    fixture = tempfile.mkdtemp(prefix='clockgated_')
    try:
        os.makedirs(os.path.join(fixture, 'prj', 'yaml'))
        os.makedirs(os.path.join(fixture, 'yaml'))
        with open(os.path.join(fixture, 'prj', 'yaml', 'project.yaml'), 'w') as f:
            f.write(PROJECT.format(name=name))
        with open(os.path.join(fixture, 'yaml', 'top.yaml'), 'w') as f:
            f.write(design)
        db = os.path.join(fixture, f"{name}.db")
        built = _arch2code('--yaml', os.path.join(fixture, 'prj', 'yaml', 'project.yaml'),
                           '--db', db, cwd=fixture)
        if expect_success and built.returncode != 0:
            raise AssertionError(f"database build failed:\n{built.stdout}\n{built.stderr}")
        return fixture, db, built
    except BaseException:
        remove_tree(fixture)
        raise


def _generate(name, gated):
    """Build the fixture and return {relative path: generated text}."""
    design = DESIGN.format(genClk='', gated=', gated: true' if gated else '')
    fixture, db, built = _build(name, design)
    try:
        made = _arch2code('--db', db, '-r', '--newmodule', cwd=fixture)
        if made.returncode != 0:
            raise AssertionError(f"newmodule failed:\n{made.stdout}\n{made.stderr}")
        texts = dict()
        for rel, mode in [(r, '--systemc') for r in SYSTEMC] + [(r, '--systemVerilog') for r in RTL]:
            gen = _arch2code('--db', db, '-r', mode, '--file', os.path.join(fixture, rel), cwd=fixture)
            if gen.returncode != 0:
                raise AssertionError(f"generating {rel} failed:\n{gen.stdout}\n{gen.stderr}")
            with open(os.path.join(fixture, rel)) as f:
                texts[rel] = f.read()
        return texts
    finally:
        remove_tree(fixture)


def _clock_lines(text):
    return [line.strip() for line in text.splitlines() if '_clock' in line]


def check_members(gated, plain):
    want = {
        'base/genBase.cppm': ['a2cClock clk_clock{ false };', 'a2cClock gclk_clock{ true };'],
        'base/sinkBase.cppm': ['a2cClock clk_clock{ false };'],
        'base/midBase.cppm': ['a2cClock clk_clock{ false };', 'a2cClock gout_clock{ false };'],
        'base/dutBase.cppm': [],
    }
    for rel, lines in want.items():
        got = _clock_lines(gated[rel])
        if got != lines:
            raise AssertionError(f"{rel}: a2cClock members {got}, want {lines}:\n{gated[rel]}")
        if bool(lines) != ('#include "a2cClockGate.h"' in gated[rel]):
            raise AssertionError(f"{rel}: the a2cClockGate.h include does not match its members:\n{gated[rel]}")
    return True


def check_binds(gated, plain):
    want = {
        'model/dut.cppm': ['uUseA->clk_clock.bind(uGen->gclk_clock);',
                           'uMid->clk_clock.bind(uGen->gclk_clock);',
                           'uUseC->clk_clock.bind(uMid->gout_clock);'],
        'model/mid.cppm': ['uUseB->clk_clock.bind(this->clk_clock);',
                           'uGen2->clk_clock.bind(this->clk_clock);',
                           'this->gout_clock.bind(uGen2->gclk_clock);'],
        'model/sink.cppm': [],
        'model/gen.cppm': [],
    }
    for rel, lines in want.items():
        got = _clock_lines(gated[rel])
        if got != lines:
            raise AssertionError(f"{rel}: gate binds {got}, want {lines}:\n{gated[rel]}")
    return True


def check_rtl_unchanged(gated, plain):
    for rel in RTL:
        if gated[rel] != plain[rel]:
            raise AssertionError(f"{rel} differs with gated: true:\n{gated[rel]}\n---- without:\n{plain[rel]}")
    return True


def check_no_gate_without_gated(gated, plain):
    for rel in SYSTEMC:
        if 'a2cClock' in plain[rel]:
            raise AssertionError(f"{rel} mentions a2cClock in a project with no gated clock:\n{plain[rel]}")
    return True


def check_rejects_gated_input():
    design = DESIGN.format(genClk='gated: true', gated=', gated: true')
    fixture, db, built = _build('clockGatedInput', design, expect_success=False)
    try:
        output = built.stdout + built.stderr
        expected = "Block 'gen' input clock 'clk' declares gated: true"
        if built.returncode == 0 or expected not in output:
            raise AssertionError(f"expected a failed build with {expected!r} (rc {built.returncode}):\n{output}")
    finally:
        remove_tree(fixture)
    return True


FIXTURE_CHECKS = [
    ("R27: a2cClock members on every clock that can reach a gate record", check_members),
    ("R27: containers bind each clock on a gated path to its net's driver", check_binds),
    ("R27: the generated RTL is the same with and without gated:", check_rtl_unchanged),
    ("R28: no a2cClock in a project with no gated clock", check_no_gate_without_gated),
]


def main():
    print("=" * 70)
    print("Gated clocks (R27, R28, V27)")
    print("=" * 70)
    results = []
    try:
        gated = _generate('clockGated', True)
        plain = _generate('clockPlain', False)
        for desc, fn in FIXTURE_CHECKS:
            try:
                results.append((desc, fn(gated, plain)))
            except AssertionError as e:
                print(f"FAIL: {desc}\n{e}")
                results.append((desc, False))
    except AssertionError as e:
        print(f"FAIL: fixture generation\n{e}")
        results.append(("fixture generation", False))
    try:
        results.append(("V27: gated: on an input clock is rejected", check_rejects_gated_input()))
    except AssertionError as e:
        print(f"FAIL: V27\n{e}")
        results.append(("V27: gated: on an input clock is rejected", False))
    print()
    for desc, ok in results:
        print(f"  {'PASS' if ok else 'FAIL'}: {desc}")
    passed = sum(1 for _, ok in results if ok)
    print(f"  Passed: {passed}/{len(results)}")
    return 0 if passed == len(results) else 1


if __name__ == '__main__':
    sys.exit(main())
