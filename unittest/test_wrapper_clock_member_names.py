#!/usr/bin/env python3
"""The HDL wrapper's clock and reset members stay distinct.

For wrapper clocks clk and clk_m the template emits, per clock, a gated
clock_gen_<clock> thread and a free-running clock_gen_<clock>__m method, with
their state members. Every emitted member name must be distinct, and every
process the constructor registers must name a member defined exactly once.

Clock and reset names are free text, so projectCreate refuses a hasVl block
whose names would give the wrapper one member twice, naming the clock or
reset and the member:
- clocks clk and clk__m both give clock_gen_clk__m;
- clocks clk and clk_started_ both give clock_gen_clk_started_;
- a clock gatable gives clock_gen_gatable, the wrapper's own helper;
- a reset clock_step takes the name of the wrapper's own clock_step();
- a reset clk_half_ takes the half-period member of clock clk.
The same block with clocks clk and clk_m builds.
"""

import importlib.util
import os
import re
import sys

from _addrctl_helpers import base_dir

sys.path[:0] = [os.path.join(base_dir, 'templates', 'systemc'), os.path.join(base_dir, 'pysrc')]
spec = importlib.util.spec_from_file_location(
    'module_hdl_wrapper', os.path.join(base_dir, 'templates', 'systemc', 'module_hdl_wrapper.py'))
mhw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mhw)

import test_clock_domains as cd


def wrapped_block(clocks, resets):
    """A hasVl leaf no instance uses, with the given clocks: and resets:
    entries, for the fixture's extraBlocks."""
    lines = ['    vw:', '        desc: "a Verilated leaf"', '        hasVl: true', '        hasMdl: false',
             '        hasTb: false', '        hasRtl: false', '        clocks:']
    lines += [f'            {c}: {{ {"default: true, " if i == 0 else ""}period: 1, timeUnit: ns }}'
              for i, c in enumerate(clocks)]
    lines += ['        resets:'] + [f'            {r}: {{ clock: {clocks[0]} }}' for r in resets]
    return '\n'.join(lines) + '\n'


def render_case():
    data = {'blockName': 'w', 'wrapperClocks': [{'clock': 'clk', 'direction': 'input'},
                                                {'clock': 'clk_m', 'direction': 'input'}]}
    members = mhw.sec_clock_gens(None, None, data)
    ctor = mhw.sec_clock_threads(None, None, data)
    names = [a or b or c for a, b, c in re.findall(
        r'^\s*(?:void\s+(\w+)\(|bool\s+(\w+)\s*=|\w+(?:::\w+)*\s*\*\s*(\w+)\s*=)', members, re.M)]
    dup = sorted({n for n in names if names.count(n) > 1})
    procs = re.findall(r'SC_(?:THREAD|METHOD)\((\w+)\)', ctor)
    missing = [p for p in procs if names.count(p) != 1]
    failures = 0
    for ok, message in (
        (bool(names) and not dup, f'the {len(names)} clock members are distinct' + (f' (duplicated: {dup})' if dup else '')),
        (len(procs) == 4 and not missing, f'each of the {len(procs)} registered clock processes names one member'
                                         + (f' (not defined once: {missing})' if missing else ''))):
        print(f"{'PASS' if ok else 'FAIL'}: {message}")
        failures += not ok
    if failures:
        print(members)
        print(ctor)
    return failures


def main():
    failures = render_case()
    for clocks, resets, needles in (
            (['clk', 'clk__m'], ['rst_n'], ("clock 'clk__m'", "clock 'clk'", "'clock_gen_clk__m'")),
            (['clk', 'clk_started_'], ['rst_n'], ("clock 'clk_started_'", "clock 'clk'", "'clock_gen_clk_started_'")),
            (['clk', 'gatable'], ['rst_n'], ("clock 'gatable'", "'clock_gen_gatable'", 'the wrapper itself')),
            (['clk'], ['clock_step'], ("reset 'clock_step'", "'clock_step'", 'the wrapper itself')),
            (['clk'], ['clk_half_'], ("reset 'clk_half_'", "'clk_half_'", "clock 'clk'"))):
        failures += not cd._expect_diagnostic(
            f"clocks {', '.join(clocks)} and resets {', '.join(resets)} are refused by projectCreate",
            ('vw',) + needles, extraBlocks=wrapped_block(clocks, resets))
    failures += not cd._expect_builds("clocks clk and clk_m with reset rst_n build",
                                      extraBlocks=wrapped_block(['clk', 'clk_m'], ['rst_n']))
    if failures:
        print('SOME TESTS FAILED')
        return 1
    print('ALL TESTS PASSED')
    return 0


if __name__ == '__main__':
    sys.exit(main())
