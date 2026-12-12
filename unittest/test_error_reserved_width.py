#!/usr/bin/env python3
"""make db rejects a structure field it cannot size or place.

A Reserved field takes its size from width alone, an integer from 1 to 64, and
never from align, varType, subStruct or arraySize. width sizes a Reserved field
only. align cannot place a field above one
whose width is parameterizable, because that field's position would change with
the variant. A padding field may not reuse a declared field's name. Each
diagnostic names the structure field and says what to write instead.
"""

import os
import sys

from _addrctl_helpers import build_database, cleanup


def _arch(fields):
    """fields is the body of structure badSt as YAML."""
    return f"""ipParameters:
    constants:
        P_W: {{ value: 4, maxValue: 16, desc: "Parameterizable field width" }}

types:
    u3T: {{ width: 3, desc: "three bits" }}
    u8T: {{ width: 8, desc: "eight bits" }}
    pT:  {{ width: P_W, desc: "parameterizable width" }}

structures:
    okSt:
        x: {{ varType: u3T }}
    badSt:
{fields}
blocks:
    top:
        desc: "top"

instances:
    uTop: {{ container: top, instanceType: top }}
"""


CASES = [
    ("Reserved field without width",
     "        a: { varType: u8T }\n"
     "        rsvd: { entryType: Reserved }\n",
     ["structure 'badSt' field 'rsvd'", "needs width", "{entryType: Reserved, width: 4}"]),
    ("Reserved field with width 0",
     "        a: { varType: u8T }\n"
     "        rsvd: { entryType: Reserved, width: 0 }\n",
     ["structure 'badSt' field 'rsvd'", "needs width, a positive integer"]),
    ("Reserved field sized with align",
     "        a: { varType: u8T }\n"
     "        rsvd: { entryType: Reserved, align: 4 }\n",
     ["structure 'badSt' field 'rsvd'", "takes its size from width alone, not align", "Remove align"]),
    ("Reserved field with varType",
     "        a: { varType: u8T }\n"
     "        rsvd: { entryType: Reserved, varType: u8T, width: 8 }\n",
     ["structure 'badSt' field 'rsvd'", "not varType", "Remove varType and give the bit count in width"]),
    ("Reserved field with subStruct",
     "        a: { varType: u8T }\n"
     "        rsvd: { entryType: Reserved, subStruct: okSt, width: 8 }\n",
     ["structure 'badSt' field 'rsvd'", "not subStruct", "Remove subStruct"]),
    ("Reserved field with arraySize",
     "        a: { varType: u8T }\n"
     "        rsvd: { entryType: Reserved, width: 4, arraySize: 2 }\n",
     ["structure 'badSt' field 'rsvd'", "not arraySize", "Remove arraySize"]),
    ("Reserved field with a quoted width",
     "        a: { varType: u8T }\n"
     "        rsvd: { entryType: Reserved, width: \"4\" }\n",
     ["structure 'badSt' field 'rsvd'", "needs width, a positive integer"]),
    ("Reserved field wider than 64 bits",
     "        a: { varType: u8T }\n"
     "        rsvd: { entryType: Reserved, width: 65 }\n",
     ["structure 'badSt' field 'rsvd'", "Reserved width 65 is over 64 bits", "Split it into several Reserved fields"]),
    ("width on a typed field",
     "        a: { varType: u8T, width: 4 }\n",
     ["structure 'badSt' field 'a'", "width sizes a Reserved field only", "place it with align"]),
    ("align above a parameterizable field",
     "        a: { varType: u8T, align: 8 }\n"
     "        p: { varType: pT }\n",
     ["structure 'badSt' field 'a'", "align 8 cannot place this field", "parameterizable width"]),
    ("padding name already declared",
     "        a: { varType: u8T, align: 8 }\n"
     "        reserved0: { varType: u3T }\n",
     ["structure 'badSt' field 'a'", "padding field 'reserved0'", "Rename the declared field"]),
    ("align that is not an integer",
     "        a: { varType: u8T, align: eight }\n",
     ["structure 'badSt' field 'a'", "align 'eight' must be a non-negative integer"]),
]


def _rejected(label, fields, needles):
    label = f"{label} is rejected at make db"
    try:
        db_path, project_path, arch_paths, result = build_database(_arch(fields), expect_success=False)
    except RuntimeError as exc:
        print(f"FAIL: {label}: {exc}")
        return False
    try:
        combined = result.stdout + result.stderr
        missing = [n for n in [os.path.basename(arch_paths[0])] + needles if n not in combined]
        if missing:
            print(f"FAIL: {label}: diagnostic lacks {missing}\n{combined}")
            return False
        print(f"PASS: {label}")
        return True
    finally:
        cleanup([project_path, db_path] + arch_paths)


def run_all_tests():
    results = [_rejected(*case) for case in CASES]
    return 0 if all(results) else 1


if __name__ == '__main__':
    sys.exit(run_all_tests())
