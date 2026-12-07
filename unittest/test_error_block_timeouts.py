#!/usr/bin/env python3
"""A block's `timeouts:` rows.

Each row is one a2cTimeout member of the block's model, or an sc_vector of
them. `make db` checks the design data: timeUnit is one of the listed units, a
wait counted in cycles names one of the block's clocks and only such a wait
names a clock, value and count resolve, and a block declares each name once.
The schema checks timeUnit, the YAML loader rejects a repeated name, and
`projectCreate.validateBlockTimeouts` (`pysrc/processYaml.py`) checks the
rest. An accepted project gives the model class one member per timeout row,
and the Verilator wrapper of a block with timeouts registers the RTL's locks.
"""

import os
import sys
import types

from _addrctl_helpers import build_database, cleanup, find_block, write_temp
from pysrc.processYaml import projectOpen
import pysrc.intf_gen_utils as intf_gen_utils
from templates.systemc import module_hdl_wrapper
from templates.systemc.classDecl import render_default


COMMON = """
constants:
    N_TO:  { value: 2, desc: "Timers" }
    TO_US: { value: 50, desc: "Bound" }
    ZERO:  { value: 0, desc: "Zero" }

ipParameters:
    constants:
        P_TO: { value: 7, maxValue: 15, desc: "Bound from the variant" }

types:
    modeT:
        desc: "Mode"
        enum:
            - { enumName: MODE_A, value: 2, desc: "A" }
"""


def arch_yaml(timeouts, extra_block_lines='', top_lines=''):
    # A block with params: needs a variant for its instance.
    variant = ', variant: v0' if extra_block_lines else ''
    parameters = 'parameters:\n    leaf:\n        v0: { P_TO: 7 }\n' if extra_block_lines else ''
    return COMMON + f"""
blocks:
    top:
        desc: "Top"
{top_lines}    leaf:
        desc: "Leaf with timeouts"
{extra_block_lines}        timeouts:
{timeouts}
{parameters}
instances:
    uTop:  {{ container: top, instanceType: top }}
    uLeaf: {{ container: top, instanceType: leaf{variant} }}
"""


def expect_rejected(label, timeouts, needles, extra_block_lines='', top_lines=''):
    print(label)
    try:
        db_path, project_path, arch_paths, completed = build_database(
            arch_yaml(timeouts, extra_block_lines, top_lines), expect_success=False)
    except RuntimeError as e:
        print(f"  FAIL: {e}")
        return False
    try:
        combined = completed.stdout + completed.stderr
        missing = [needle for needle in needles if needle not in combined]
        if missing:
            print(f"  FAIL: diagnostic missing {missing}:\n{combined}")
            return False
        print("  PASS")
        return True
    finally:
        cleanup([project_path, db_path] + arch_paths)


def test_rejected():
    cases = [
        ("an unknown timeUnit is rejected",
         "            waitTo: { value: 5, timeUnit: minutes }\n",
         ["section timeouts, key:waitTo field timeUnit, minutes is not in the allowed values"]),
        ("timeUnit: cycles without a clock is rejected",
         "            waitTo: { value: 5, timeUnit: cycles }\n",
         ["timeout 'waitTo' of block 'leaf'", "timeUnit: cycles but no clock"]),
        ("a clock that is not one of the block's clocks is rejected",
         "            waitTo: { value: 5, timeUnit: cycles, clock: clkFast }\n",
         ["timeout 'waitTo' of block 'leaf'", "clock: clkFast", "Its clocks are: clk"]),
        ("a clock on a wait not counted in cycles is rejected",
         "            waitTo: { value: 5, timeUnit: us, clock: clk }\n",
         ["timeout 'waitTo' of block 'leaf'", "clock: clk with timeUnit: us"]),
        ("a value that resolves to nothing is rejected",
         "            waitTo: { value: NO_SUCH_US }\n",
         ["timeout 'waitTo' of block 'leaf'", "value: NO_SUCH_US"]),
        ("a value of 0 is rejected",
         "            waitTo: { value: 0 }\n",
         ["timeout 'waitTo' of block 'leaf'", "value: 0", "positive integer"]),
        ("a negative value is rejected",
         "            waitTo: { value: -5 }\n",
         ["value: -5", "positive integer"]),
        ("a fractional value is rejected",
         "            waitTo: { value: 1.5 }\n",
         ["value: 1.5", "positive integer"]),
        ("a boolean value is rejected",
         "            waitTo: { value: true }\n",
         ["value: True", "positive integer"]),
        ("a quoted value is rejected",
         "            waitTo: { value: \"5\" }\n",
         ["value: 5, which resolves to '5'", "positive integer"]),
        ("a constant value of 0 is rejected",
         "            waitTo: { value: ZERO }\n",
         ["value: ZERO, which resolves to 0"]),
        ("an enum value is rejected",
         "            waitTo: { value: MODE_A }\n",
         ["value: MODE_A, an enum value"]),
        ("a count that resolves to nothing is rejected",
         "            waitTo: { count: NO_SUCH_N }\n",
         ["Constant or enum 'NO_SUCH_N' is not declared"]),
        ("a count below 1 is rejected",
         "            waitTo: { count: 0 }\n",
         ["timeout 'waitTo' of block 'leaf'", "count: 0", "remove count for one timer"]),
        ("a quoted count is rejected, as a quoted register count is",
         "            waitTo: { count: \"2\" }\n",
         ["count: 2, which resolves to '2'"]),
        ("an enum count is rejected",
         "            waitTo: { count: MODE_A }\n",
         ["timeout 'waitTo' of block 'leaf'", "count: MODE_A, an enum value"]),
        ("a count from a block parameter is rejected",
         "            waitTo: { count: P_TO }\n",
         ["timeout 'waitTo' of block 'leaf'", "count: P_TO, a parameter of block 'leaf'"],
         "        params: [P_TO]\n"),
        ("a name declared twice in one block is rejected",
         "            waitTo: { value: 5 }\n            waitTo: { value: 6 }\n",
         ['duplicate key "waitTo"', "in the mapping that starts at line", "rename or remove one of the two"]),
        ("the name of the generated locks member is rejected",
         "            timeoutLocks: { value: 5 }\n",
         ["timeout 'timeoutLocks' of block 'leaf'", "a2cTimeoutLocks member"]),
        ("the name of a clock of the block is rejected",
         "            clk: { value: 5 }\n",
         ["timeout 'clk' of block 'leaf'", "the block's clock 'clk'"]),
        ("the name of a child instance of the block is rejected",
         "            waitTo: { value: 5 }\n",
         ["timeout 'uLeaf' of block 'top'", "the block's child instance 'uLeaf'"],
         '', "        timeouts:\n            uLeaf: { value: 5 }\n"),
    ]
    ok = True
    for case in cases:
        ok = expect_rejected(*case) and ok
    return ok


GEN_BODY = """
include:
    - {include}

blocks:
    top:
        desc: "Top"
    leaf:
        desc: "Leaf with every count form"
        hasVl: true
        clocks:
            clk:     {{ default: true }}
            clkSlow: {{}}
        timeouts:
            omitTo:  {{ desc: "Line one\\n  line two" }}
            oneTo:   {{ count: 1 }}
            litTo:   {{ count: 3, value: 40, timeUnit: cycles, clock: clkSlow }}
            constTo: {{ count: N_TO, value: TO_US }}
            incTo:   {{ count: INC_N }}
    plain:
        desc: "Leaf without timeouts"
        hasVl: true
    pleaf:
        desc: "Leaf whose limit is a block parameter"
        params: [P_TO]
        timeouts:
            paramTo: {{ value: P_TO, timeUnit: ms }}

parameters:
    pleaf:
        v0: {{ P_TO: 7 }}

instances:
    uTop:   {{ container: top, instanceType: top }}
    uLeaf:  {{ container: top, instanceType: leaf, clocks: {{ clkSlow: clk }} }}
    uPlain: {{ container: top, instanceType: plain }}
    uPLeaf: {{ container: top, instanceType: pleaf, variant: v0 }}
"""

INCLUDE_YAML = """
constants:
    INC_N: { value: 3, desc: "Timers, from an included file" }
"""


def check(ok, label):
    print(f"  {'PASS' if ok else 'FAIL'}: {label}")
    return ok


def test_generated():
    print("timeouts generate the model members and the wrapper registration")
    include_path = write_temp(INCLUDE_YAML, suffix='.yaml', prefix='addrctl_inc_')
    try:
        db_path, project_path, arch_paths = build_database(
            COMMON + GEN_BODY.format(include=os.path.basename(include_path)))
    except RuntimeError as e:
        cleanup([include_path])
        print(f"  FAIL: {e}")
        return False
    try:
        prj = projectOpen(db_path)
        leaf = prj.getBlockData(find_block(prj, 'leaf')[0])
        rendered = render_default(types.SimpleNamespace(mode='module', section=None, noDestructor=False),
                                  prj, leaf).splitlines()
        lines = [line.strip() for line in rendered]
        lam = '[this](const char *n, size_t) { return new a2cTimeout(n, timeoutLocks); } };'
        want = [
            'a2cTimeoutLocks timeoutLocks{ *this, getAltName() };',
            'a2cTimeout omitTo{ "omitTo", timeoutLocks }; // Line one line two',
            'a2cTimeout oneTo{ "oneTo", timeoutLocks };',
            'sc_vector<a2cTimeout> litTo{ "litTo", 3, ' + lam,
            'sc_vector<a2cTimeout> constTo{ "constTo", N_TO, ' + lam,
            'sc_vector<a2cTimeout> incTo{ "incTo", INC_N, ' + lam,
        ]
        start = lines.index(want[0]) if want[0] in lines else -1
        ok = check(start >= 0 and lines[start:start + len(want)] == want,
                   "the locks, then each count form in declaration order:\n    "
                   + "\n    ".join(lines[start:start + len(want)] if start >= 0 else rendered))
        includes = [line for kind, line in intf_gen_utils.sc_class_dependency_includes(prj, leaf)]
        ok = check('#include "a2cTimeout.h"' in includes, "the model includes a2cTimeout.h") and ok
        incContext = next(row['_context'] for row in prj.data['constants'].values() if row['constant'] == 'INC_N')
        ok = check(incContext in leaf['classIncludeContext'],
                   "the context of a count constant from an included file is imported") and ok

        args = types.SimpleNamespace(section='hdl_sc_wrapper_class', hierarchy=False)
        wrapper = module_hdl_wrapper.render_sc(args, prj, leaf)
        ok = check('a2cTimeoutLocks::registerRtl(getAltName());' in wrapper
                   and '#include "a2cTimeout.h"' in wrapper,
                   "the wrapper of a block with timeouts registers the RTL's locks") and ok
        plain = prj.getBlockData(find_block(prj, 'plain')[0])
        plainWrapper = module_hdl_wrapper.render_sc(args, prj, plain)
        ok = check('registerRtl' not in plainWrapper and 'a2cTimeout' not in plainWrapper,
                   "the wrapper of a block without timeouts does not") and ok
        ok = check(plain['timeouts'] == [] and 'timeoutLocks' not in render_default(
                       types.SimpleNamespace(mode='module', section=None, noDestructor=False), prj, plain),
                   "a block without timeouts declares no locks") and ok

        pleaf = prj.getBlockData(find_block(prj, 'pleaf')[0])
        ok = check([(row['timeout'], row['value'], row['isArray']) for row in pleaf['timeouts']]
                   == [('paramTo', 'P_TO', False)],
                   "a value from a block parameter, backed only by ipParameters, is accepted") and ok
        return ok
    finally:
        cleanup([project_path, db_path, include_path] + arch_paths)


def run_all_tests():
    ok = test_rejected()
    ok = test_generated() and ok
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(run_all_tests())
