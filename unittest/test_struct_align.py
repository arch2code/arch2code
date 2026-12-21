#!/usr/bin/env python3
"""align places a structure field, and Reserved fields fill the gaps.

`align: N` on a field puts its least-significant bit on a multiple of N,
counted from bit 0, which is the last field. make db inserts a padding field
directly below each field that needs one, named reserved0, reserved1 and so
on from bit 0 upward. A field already on its boundary gets none, so align on
the last field never pads, and the structure is not rounded up at the top. A
parameterizable field above an aligned one leaves its position fixed. A padding
field is at most 64 bits wide, so a wider gap takes several.

Every reserved field, padding or `{entryType: Reserved, width: N}`, is a
`logic [N-1:0]` member of the SV packed struct. It keeps a desc written on it
and is otherwise described as "Reserved". A specialStructures entry is a copy
of its padded base structure under its own name and is emitted like any other
structure, also from a file that declares no structures of its own.
"""

import os
import sys
from types import SimpleNamespace

from _addrctl_helpers import build_database, cleanup, write_temp
from _tmp_helpers import close_db

test_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.dirname(test_dir)
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

from pysrc.processYaml import projectOpen
from pysrc.systemVerilogGenerator import systemVerilogGenerator
from templates.systemVerilog import package


ARCH = """
ipParameters:
    constants:
        P_W: { value: 4, maxValue: 16, desc: "Parameterizable field width" }

types:
    u1T: { width: 1, desc: "one bit" }
    u2T: { width: 2, desc: "two bits" }
    u3T: { width: 3, desc: "three bits" }
    u4T: { width: 4, desc: "four bits" }
    u8T: { width: 8, desc: "eight bits" }
    pT:  { width: P_W, desc: "parameterizable width" }

structures:
    padSt:
        mode:  { varType: u3T, desc: "mode" }
        count: { varType: u8T, align: 8, desc: "count" }
        flag:  { varType: u1T, desc: "flag" }
    onBoundarySt:
        hi: { varType: u4T, align: 8, desc: "hi" }
        lo: { varType: u8T, desc: "lo" }
    severalSt:
        a: { varType: u4T, align: 16, desc: "a" }
        b: { varType: u4T, align: 8, desc: "b" }
        c: { varType: u2T, desc: "c" }
    lastSt:
        x: { varType: u8T, desc: "x" }
        y: { varType: u3T, align: 4, desc: "y" }
    explicitSt:
        hi:   { varType: u8T, desc: "hi" }
        rsvd: { entryType: Reserved, width: 4, desc: "Spare bits" }
        lo:   { varType: u4T, desc: "lo" }
    paramAboveSt:
        p: { varType: pT, desc: "p" }
        a: { varType: u8T, align: 8, desc: "a" }
        b: { varType: u3T, desc: "b" }
    plainSt:
        a: { varType: u8T, desc: "a" }
        b: { varType: u3T, desc: "b" }
    wideGapSt:
        a: { varType: u8T, align: 128, desc: "a" }
        b: { varType: u3T, desc: "b" }

specialStructures:
    padCopySt: { baseStruct: padSt }

blocks:
    top:
        desc: "top"

instances:
    uTop: { container: top, instanceType: top }
"""

# Per structure: (name, width) from the first-declared field down to bit 0, and
# the structure width.
EXPECTED = {
    'padSt': ([('mode', 3), ('count', 8), ('reserved0', 7), ('flag', 1)], 19),
    'onBoundarySt': ([('hi', 4), ('lo', 8)], 12),
    'severalSt': ([('a', 4), ('reserved1', 4), ('b', 4), ('reserved0', 6), ('c', 2)], 20),
    'lastSt': ([('x', 8), ('y', 3)], 11),
    'explicitSt': ([('hi', 8), ('rsvd', 4), ('lo', 4)], 16),
    'paramAboveSt': ([('p', 4), ('a', 8), ('reserved0', 5), ('b', 3)], 20),
    'plainSt': ([('a', 8), ('b', 3)], 11),
    'wideGapSt': ([('a', 8), ('reserved1', 61), ('reserved0', 64), ('b', 3)], 136),
    'padCopySt': ([('mode', 3), ('count', 8), ('reserved0', 7), ('flag', 1)], 19),
}

PAD_ST_SV = [
    "typedef struct packed {",
    "    u3T mode; //mode",
    "    u8T count; //count",
    "    logic [6:0] reserved0; //Reserved",
    "    u1T flag; //flag",
]

EXPLICIT_ST_SV = [
    "typedef struct packed {",
    "    u8T hi; //hi",
    "    logic [3:0] rsvd; //Spare bits",
    "    u4T lo; //lo",
    "} explicitSt;",
]

WIDE_GAP_ST_SV = [
    "typedef struct packed {",
    "    u8T a; //a",
    "    logic [60:0] reserved1; //Reserved",
    "    logic [63:0] reserved0; //Reserved",
    "    u3T b; //b",
    "} wideGapSt;",
]

PARAM_ABOVE_ST_SV = [
    "typedef struct packed {",
    "    pT p; //p",
    "    u8T a; //a",
    "    logic [4:0] reserved0; //Reserved",
    "    u3T b; //b",
    "} paramAboveSt;",
]


def _struct(prj, name):
    return next(row for row in prj.data['structures'].values() if row['structure'] == name)


def _check_layouts(prj):
    errors = []
    for name, (fields, width) in EXPECTED.items():
        row = _struct(prj, name)
        got = [(var, _fieldWidth(prj, varRow)) for var, varRow in row['vars'].items()]
        if got != fields or row['width'] != width:
            errors.append(f"{name}: fields {got} width {row['width']}, want {fields} width {width}")
        for var, varRow in row['vars'].items():
            want = 'Spare bits' if (name, var) == ('explicitSt', 'rsvd') else 'Reserved'
            if varRow['entryType'] == 'Reserved' and varRow['desc'] != want:
                errors.append(f"{name}.{var}: desc {varRow['desc']!r}, want {want!r}")
    row = _struct(prj, 'paramAboveSt')
    if not row['isParameterizable'] or row['maxBitwidth'] != 16 + 8 + 5 + 3:
        errors.append(f"paramAboveSt: isParameterizable {row['isParameterizable']} maxBitwidth "
                      f"{row['maxBitwidth']}, want True and {16 + 8 + 5 + 3}")
    return errors


def _fieldWidth(prj, varRow):
    if varRow['entryType'] == 'Reserved':
        return varRow['width']
    return prj.resolveTypeWidth(prj.data['types'][varRow['varTypeKey']])


def _render_package(prj):
    context = prj.data['blocks'][prj.getQualBlock('top')]['_context']
    data = prj.getContextData([context], systemVerilogGenerator.dataTypeMappings)
    # systemVerilogGenerator sets these two keys before it renders: the context
    # list and the user-supplied package imports, of which this fixture has none.
    data['context'] = [context]
    data['importPackages'] = None
    return package.render(SimpleNamespace(section='', fileMapKey=None), prj, data)


def _has_lines(text, lines):
    got = text.split('\n')
    return any(got[i:i + len(lines)] == lines for i in range(len(got)))


def _check_sv(prj):
    errors = []
    rendered = _render_package(prj)
    if not _has_lines(rendered, PAD_ST_SV + ["} padSt;"]):
        errors.append(f"padSt is not emitted as\n" + '\n'.join(PAD_ST_SV + ["} padSt;"]))
    if not _has_lines(rendered, PAD_ST_SV + ["} padCopySt;"]):
        errors.append(f"the specialStructures copy padCopySt is not emitted as\n"
                      + '\n'.join(PAD_ST_SV + ["} padCopySt;"]))
    if not _has_lines(rendered, EXPLICIT_ST_SV):
        errors.append(f"explicitSt is not emitted as\n" + '\n'.join(EXPLICIT_ST_SV))
    if not _has_lines(rendered, WIDE_GAP_ST_SV):
        errors.append(f"wideGapSt is not emitted as\n" + '\n'.join(WIDE_GAP_ST_SV))
    decl = {'declKind': 'structure', 'body': _struct(prj, 'paramAboveSt')}
    lines = [entry['line'] for entry in package.parameterizedDeclLines([decl], prj, [])]
    if lines != PARAM_ABOVE_ST_SV:
        errors.append(f"paramAboveSt module-scope declaration is {lines}, want {PARAM_ABOVE_ST_SV}")
    if errors:
        errors.append(f"rendered package:\n{rendered}")
    return errors


INCLUDED_BASE = """
types:
    u1T: { width: 1, desc: "one bit" }
    u3T: { width: 3, desc: "three bits" }
    u8T: { width: 8, desc: "eight bits" }

structures:
    padSt:
        mode:  { varType: u3T, desc: "mode" }
        count: { varType: u8T, align: 8, desc: "count" }
        flag:  { varType: u1T, desc: "flag" }
"""


def _copy_arch(base_name):
    return f"""include:
    - {base_name}

specialStructures:
    padCopySt: {{ baseStruct: padSt }}

blocks:
    top:
        desc: "top"

instances:
    uTop: {{ container: top, instanceType: top }}
"""


def _check_included_base():
    # The copy lives in a file with no structures: section of its own.
    base_path = write_temp(INCLUDED_BASE, suffix='.yaml', prefix='struct_align_base_')
    try:
        db_path, project_path, arch_paths = build_database(_copy_arch(os.path.basename(base_path)))
    except RuntimeError as exc:
        cleanup([base_path])
        return [f"make db with the base structure in an included file: {exc}"]
    try:
        prj = projectOpen(db_path)
        rendered = _render_package(prj)
        close_db()
    finally:
        cleanup([project_path, db_path, base_path] + arch_paths)
    if not _has_lines(rendered, PAD_ST_SV + ["} padCopySt;"]):
        return [f"padCopySt, copied from an included file, is not emitted as\n"
                + '\n'.join(PAD_ST_SV + ["} padCopySt;"]) + f"\nrendered package:\n{rendered}"]
    return []


def run_all_tests():
    try:
        db_path, project_path, arch_paths = build_database(ARCH)
    except RuntimeError as exc:
        print(f"FAIL: make db: {exc}")
        return 1
    try:
        prj = projectOpen(db_path)
        errors = _check_layouts(prj) + _check_sv(prj)
        close_db()
    finally:
        cleanup([project_path, db_path] + arch_paths)
    errors += _check_included_base()
    for error in errors:
        print(f"FAIL: {error}")
    if errors:
        return 1
    print(f"PASS: {len(EXPECTED)} structures pad as align places them, and the SV package declares "
          f"every reserved field as logic")
    return 0


if __name__ == '__main__':
    sys.exit(run_all_tests())
