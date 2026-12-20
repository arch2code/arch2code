#!/usr/bin/env python3
"""The HDL wrapper's clock members stay distinct for clock names that share a prefix.

For wrapper clocks clk and clk_m the template emits, per clock, a gated
clock_gen_<clock> thread and a free-running clock_gen_<clock>__m method, with
their state members. A suffix that one clock's name can produce from another
(clock_gen_clk_m from clk plus "_m") declared one member twice. Every emitted
member name must be distinct, and every process the constructor registers must
name a member defined exactly once. Clock names that would give two clocks
one member (clk and clk__m give clock_gen_clk__m; clk and clk_started_ give
clock_gen_clk_started_) are refused at generation with an error naming both.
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


def main():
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
    for other, member in (('clk__m', 'clock_gen_clk__m'), ('clk_started_', 'clock_gen_clk_started_')):
        clash = {'blockName': 'w', 'wrapperClocks': [{'clock': 'clk', 'direction': 'input'},
                                                     {'clock': other, 'direction': 'input'}]}
        try:
            mhw.sec_clock_gens(None, None, clash)
            error = ''
        except ValueError as e:
            error = str(e)
        ok = f"'clk' and '{other}'" in error and f"'{member}'" in error
        print(f"{'PASS' if ok else 'FAIL'}: clocks clk and {other} are refused, naming both and {member}"
              + ('' if ok else f' (got: {error!r})'))
        failures += not ok
    for ok, message in (
        (bool(names) and not dup, f'the {len(names)} clock members are distinct' + (f' (duplicated: {dup})' if dup else '')),
        (len(procs) == 4 and not missing, f'each of the {len(procs)} registered clock processes names one member'
                                         + (f' (not defined once: {missing})' if missing else ''))):
        print(f"{'PASS' if ok else 'FAIL'}: {message}")
        failures += not ok
    if failures:
        print(members)
        print(ctor)
        print('SOME TESTS FAILED')
        return 1
    print('ALL TESTS PASSED')
    return 0


if __name__ == '__main__':
    sys.exit(main())
