#!/usr/bin/env python3
"""The CMSIS-SVD file holds the register map view exactly: every register,
address, field, reset value and access type of getRegisterMapView appears
once, in the SVD terms templates/svd/svd.py gives it.

For apbDecode, mixed, ip_test and a copy of uvmRegs (copy_fixture: one
register of each access type as test_register_access_types.py adds them, a
one-bit w1c register, an enum register array, a 34-bit and a 70-bit register
with an enum field across a word boundary, an array of two 64-bit
registers, an instance uMemOnly that holds only a memory, the wrapper uWrap
placed a second time as uWrap2, and hasUvm cleared, since a UVM register
holds at most 64 bits), the test builds the database, writes the SVD with
arch2code.py --svd, parses it and checks:

- One peripheral per instance window that holds registers, in window order,
  at the window base, and no two alike. Its name is the window's headerPath
  joined with _ in upper case, and equals the BASE_ADDR_ defines that the
  firmware header (templates/systemc/includes.py) writes for the window's
  baseDefines, with the prefix dropped and joined with _; those defines add
  up to the base. A window that holds only memories gets an XML comment and
  no peripheral. A window whose block and layouts repeat an earlier window
  derives from it, and the view gives the two the same registers and
  memories. In the uvmRegs copy, UWRAP2 derives from UWRAP.
- Each register of up to 32 bits is one 32-bit SVD register; a wider one is
  32-bit words <register>_0, <register>_1, ... at offset + 4 per word. Each
  has a resetMask of its whole size, and no SVD register is wider than 32
  bits. A register array is a dim list with the count and stride of the
  view. In apbDecode, roA and rwUn0A are split, with the reset of each word.
- Each field that is not Reserved covers its bits exactly once over those
  words and lies inside its word, with its description, and its enumerated
  values when it is not split. No other field or register appears.
- The register and its fields carry the access, modifiedWriteValues and
  readAction of the type's row in EXPECTED_ACCESS, the words together give
  the register's reset value (0 for w1p), and the register description is the
  YAML desc, followed for rc, rs, wrc, wrs and w1p by a line
  "<regType>: <behavior>." with the behavior from pysrc/regAccessTypes.py.
- Each memory and memory-decoded register is a buffer address block at its
  offset and size, and every register lies in a registers address block.

It also checks that svd.ACCESS gives every regType name but memory the SVD
terms in EXPECTED_ACCESS, the mapping the SVD export documents; that make db
rejects two register windows whose headerPath joins to one name in upper
case (uBridge.uDeep and an instance named uBridge_uDeep, or one named
UBridge_uDeep), in a project without hasUvm; and that --svd stops on twoClk,
whose only window holds only a memory.
"""

import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

from _addrctl_helpers import base_dir, projectOpen, run_arch2code
from test_register_access_types import PRJ_YAML, copy_example, register_rows

from pysrc.regAccessTypes import ACCESS_TYPES

PROJECTS = {
    'apbDecode': os.path.join(base_dir, 'examples', 'apbDecode', 'arch', 'yaml', 'project.yaml'),
    'mixed': os.path.join(base_dir, 'examples', 'mixed', 'arch', 'yaml', 'project.yaml'),
    'ip_test': os.path.join(base_dir, 'examples', 'ip_test', 'prj', 'yaml', 'ip_testProject.yaml'),
}


# Peripherals of windows behind a nested router, named by both instances.
NESTED_NAMES = {'ip_test': ['UBRIDGE_UBRIDGEIP0', 'UBRIDGE_UBRIDGEIP1'], 'uvmRegs': ['UBRIDGE_UDEEP']}
# The 32-bit words and their resets of registers wider than 32 bits, beyond
# what the view gives: apbDecode's 37-bit roA (reset 0) and 48-bit rwUn0A
# (defaultValue 0x1234abcdef), and the fixture's 34-bit svd_mid and 64-bit
# register array svd_arr64.
SPLIT_WORDS = {
    'apbDecode': {'roA_0': 0, 'roA_1': 0, 'rwUn0A_0': 0x34ABCDEF, 'rwUn0A_1': 0x12},
    'uvmRegs': {'svd_mid_0': 0x40000001, 'svd_mid_1': 0x2, 'svd_arr64%s_0': 0x3, 'svd_arr64%s_1': 0x5},
}

# regType: (access, modifiedWriteValues, readAction, reset is 0, description
# ends with "<regType>: <behavior>.")
EXPECTED_ACCESS = {
    'rw': ('read-write', None, None, False, False),
    'ro': ('read-only', None, None, False, False),
    'ext': ('read-write', None, None, False, False),
    'wo': ('write-only', None, None, False, False),
    'w1c': ('read-write', 'oneToClear', None, False, False),
    'w1s': ('read-write', 'oneToSet', None, False, False),
    'w1t': ('read-write', 'oneToToggle', None, False, False),
    'w0c': ('read-write', 'zeroToClear', None, False, False),
    'w0s': ('read-write', 'zeroToSet', None, False, False),
    'w0t': ('read-write', 'zeroToToggle', None, False, False),
    'wc': ('read-write', 'clear', None, False, False),
    'ws': ('read-write', 'set', None, False, False),
    'rc': ('read-only', None, 'clear', False, True),
    'rs': ('read-only', None, 'set', False, True),
    'wrc': ('read-write', None, 'clear', False, True),
    'wrs': ('read-write', None, 'set', False, True),
    'w1': ('read-writeOnce', None, None, False, False),
    'wo1': ('writeOnce', None, None, False, False),
    'w1p': ('write-only', None, None, True, True),
}

FIXTURE_TYPES = """    svdModeT:
        desc: "Operating mode"
        enum:
            - { enumName: SVD_MODE_OFF, value: 0, desc: "Off" }
            - { enumName: SVD_MODE_LOW, value: 1, desc: "Low" }
            - { enumName: SVD_MODE_HIGH, value: 2, desc: "High" }
    svdOpT:
        width: 4
        desc: "Opcode"
        enum:
            - { enumName: SVD_OP_NOP, value: 0, desc: "No operation" }
            - { enumName: SVD_OP_LOAD, value: 9, desc: "Load" }
    svdHiT: { width: 36, desc: "High part" }
    svdLoT: { width: 30, desc: "Low part" }
"""
# svdMidSt is 34 bits: op [33:30] across words 0 and 1, lo [29:0].
# svdWideEnumSt is 70 bits: hi [69:34], op [33:30] across words 0 and 1, lo [29:0].
FIXTURE_STRUCTURES = """    svdEnumSt:
        mode: { varType: svdModeT, desc: "Mode field" }
        flag: { varType: uvmRegsBitT, desc: "Flag" }
    svdMidSt:
        op: { varType: svdOpT, desc: "Opcode across a word boundary" }
        lo: { varType: svdLoT, desc: "Low part" }
    svdPairSt:
        hi: { varType: uvmRegsBusT, desc: "High word" }
        lo: { varType: uvmRegsBusT, desc: "Low word" }
    svdWideEnumSt:
        hi: { varType: svdHiT, desc: "High part" }
        op: { varType: svdOpT, desc: "Opcode across a word boundary" }
        lo: { varType: svdLoT, desc: "Low part" }
"""
FIXTURE_REGISTERS = (
    '    - { register: acc_w1cbit, regType: w1c, block: uvmRegsStat, structure: uvmRegsModeSt, '
    'desc: "One w1c bit" }\n'
    '    - { register: svd_enum_arr, regType: rw, block: uvmRegsStat, structure: svdEnumSt, count: 3, '
    'defaultValue: 2, desc: "Enum register array" }\n'
    '    - { register: svd_mid, regType: rw, block: uvmRegsStat, structure: svdMidSt, '
    'defaultValue: 0x240000001, desc: "Register of 34 bits" }\n'
    '    - { register: svd_mem, regType: memory, block: svdMemOnly, structure: uvmRegsWordSt, '
    'addressStruct: uvmRegsIdxSt, wordLines: UVM_REGS_TAB_ROWS, desc: "Table the block serves" }\n'
    '    - { register: svd_wide_enum, regType: rw, block: uvmRegsStat, structure: svdWideEnumSt, '
    'defaultValue: 0x2400000001, desc: "Register wider than 64 bits" }\n'
    '    - { register: svd_arr64, regType: rw, block: uvmRegsStat, structure: svdPairSt, count: 2, '
    'defaultValue: 0x500000003, desc: "Array of 64-bit registers" }\n')
SECOND_WRAP = '    uWrap2: { container: uvmRegs, instanceType: uvmRegsWrap, addressGroup: regs }\n'
MEMORY_ONLY_BLOCK = """    svdMemOnly:
        desc: "Holds only a memory"
        hasVl: false
        hasRtl: true
        hasMdl: true
        hasTb: false
"""
MEMORY_ONLY = '    uMemOnly: { container: uvmRegs, instanceType: svdMemOnly, addressGroup: regs }\n'


def add_fixture(text):
    # A UVM register model holds at most 64 bits, and svd_wide_enum has 70.
    assert text.count('        hasUvm: true\n') == 1
    text = text.replace('        hasUvm: true\n', '        hasUvm: false\n')
    for anchor, added in (('\nstructures:\n', FIXTURE_TYPES), ('\ninterfaces:\n', FIXTURE_STRUCTURES),
                          ('\ninstances:\n', MEMORY_ONLY_BLOCK)):
        assert text.count(anchor) == 1
        text = text.replace(anchor, '\n' + added + anchor.lstrip('\n'))
    anchor = '    uWrap: { container: uvmRegs, instanceType: uvmRegsWrap, addressGroup: regs }\n'
    assert text.count(anchor) == 1
    return text.replace(anchor, anchor + SECOND_WRAP + MEMORY_ONLY)


def copy_fixture(project):
    """Copy uvmRegs to project with the access-type registers and the fixture above."""
    copy_example(project, register_rows(None) + FIXTURE_REGISTERS, add_fixture)
    return os.path.join(project, PRJ_YAML)


def load_template(name, *path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(base_dir, 'templates', *path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


svd = load_template('svd', 'svd', 'svd.py')
includes = load_template('includes', 'systemc', 'includes.py')


def text(node, tag):
    child = node.find(tag)
    return None if child is None else child.text


def number(node, tag):
    value = text(node, tag)
    return None if value is None else int(value, 0)


def run_svd(project_yaml, tmp, name):
    """Build the database and run --svd: (database path, --svd result, output directory)."""
    db = os.path.join(tmp, f"{name}.db")
    result = run_arch2code(project_yaml, db, timeout=300)
    if result.returncode != 0:
        raise AssertionError(f"database build failed:\n{result.stdout}\n{result.stderr}")
    out = os.path.join(tmp, f"{name}_svd")
    result = subprocess.run([sys.executable, os.path.join(base_dir, 'arch2code.py'), '--db', db, '-r',
                             '--svd', '--svdOut', out],
                            capture_output=True, text=True, timeout=300, cwd=base_dir,
                            env=dict(os.environ, NO_COLOR='1'))
    return db, result, out


def write_svd(project_yaml, tmp, name):
    db, result, out = run_svd(project_yaml, tmp, name)
    if result.returncode != 0:
        raise AssertionError(f"--svd failed:\n{result.stdout}\n{result.stderr}")
    prj = projectOpen(db)
    view = prj.getRegisterMapView()
    with open(os.path.join(out, f"{view['project']}.svd")) as f:
        source = f.read()
    return prj, view, source, ET.fromstring(source)


def word_names(reg):
    """The SVD register names of a view register, with each word's lowest bit
    and size in bits."""
    name = reg['name'] + ('%s' if reg['count'] is not None else '')
    if reg['width'] <= 32:
        return {name: (0, 32)}
    return {f"{name}_{k}": (32 * k, 32) for k in range((reg['width'] + 31) // 32)}


def check_register(where, reg, svdRegs):
    errors = []
    access, modifiedWriteValues, readAction, resetZero, describe = EXPECTED_ACCESS[reg['accessType']]
    note = f"{reg['accessType']}: {ACCESS_TYPES[reg['accessType']].behavior}." if describe else ''
    description = '\n'.join(t for t in (reg['desc'], note) if t)
    words = word_names(reg)
    reset, fragments = 0, dict()
    for name, (lowBit, size) in words.items():
        found = svdRegs.pop(name, [])
        if len(found) != 1:
            errors.append(f"{where}: register {name} appears {len(found)} times, expected once")
            continue
        node = found[0]
        offset = reg['offset'] + lowBit // 8
        if number(node, 'addressOffset') != offset:
            errors.append(f"{where}: {name} at offset {text(node, 'addressOffset')}, expected {offset:#x}")
        if (number(node, 'dim'), number(node, 'dimIncrement')) != \
                ((reg['count'], reg['stride']) if reg['count'] is not None else (None, None)):
            errors.append(f"{where}: {name} has dim {text(node, 'dim')} increment {text(node, 'dimIncrement')}, "
                          f"expected count {reg['count']} stride {reg['stride']}")
        if (text(node, 'description') or '') != description:
            errors.append(f"{where}: {name} description {text(node, 'description')!r}, expected {description!r}")
        if number(node, 'size') != size:
            errors.append(f"{where}: {name} is {text(node, 'size')} bits, expected {size} for a {reg['width']}-bit "
                          f"register")
        if number(node, 'resetMask') != (1 << size) - 1:
            errors.append(f"{where}: {name} resetMask {text(node, 'resetMask')}, expected all {size} bits")
        if text(node, 'access') != access:
            errors.append(f"{where}: {name} access {text(node, 'access')}, expected {access} for "
                          f"{reg['accessType']}")
        reset |= number(node, 'resetValue') << lowBit
        names = [text(f, 'name') for f in node.iter('field')]
        if len(names) != len(set(names)):
            errors.append(f"{where}: {name} repeats a field name: {names}")
        for f in node.iter('field'):
            if number(f, 'bitOffset') + number(f, 'bitWidth') > size:
                errors.append(f"{where}: {name} field {text(f, 'name')} ends past bit {size - 1}")
            lsb = lowBit + number(f, 'bitOffset')
            bits = list(range(lsb, lsb + number(f, 'bitWidth')))
            enum = [(text(e, 'name'), number(e, 'value'), text(e, 'description') or '')
                    for e in f.iter('enumeratedValue')]
            fragments.setdefault(text(f, 'name'), []).append((bits, enum, text(f, 'description') or ''))
            for tag, value in (('access', access), ('modifiedWriteValues', modifiedWriteValues),
                               ('readAction', readAction)):
                if text(f, tag) != value:
                    errors.append(f"{where}: {name} field {text(f, 'name')} has {tag} {text(f, tag)}, expected "
                                  f"{value} for {reg['accessType']}")
    expectedReset = 0 if resetZero else reg['reset']
    if reset != expectedReset:
        errors.append(f"{where}: {reg['name']} resets to {reset:#x}, expected {expectedReset:#x}")
    for field in reg['fields']:
        if field['reserved']:
            continue
        name = svd.identifier(field['name'])
        parts = fragments.pop(name, [])
        bits = sorted(b for part, _, _ in parts for b in part)
        if bits != list(range(field['lsb'], field['msb'] + 1)):
            errors.append(f"{where}: {reg['name']} field {field['name']} covers bits {bits}, expected "
                          f"[{field['msb']}:{field['lsb']}] once")
        enum = [(e['name'], e['value'], e['desc']) for e in field['enum']] if len(parts) == 1 else []
        if parts and [part[1] for part in parts] != [enum] * len(parts):
            errors.append(f"{where}: {reg['name']} field {field['name']} has enumerated values "
                          f"{[part[1] for part in parts]}, expected {enum}")
        if any(not part[2].startswith(field['desc']) for part in parts):
            errors.append(f"{where}: {reg['name']} field {field['name']} descriptions {[p[2] for p in parts]} "
                          f"do not start with {field['desc']!r}")
    if fragments:
        errors.append(f"{where}: {reg['name']} has fields the view does not: {sorted(fragments)}")
    return errors


def check_peripheral(where, inst, node):
    errors = []
    svdRegs = dict()
    for r in node.iter('register'):
        svdRegs.setdefault(text(r, 'name'), []).append(r)
    for reg in inst['registers']:
        errors += check_register(where, reg, svdRegs)
    if svdRegs:
        errors.append(f"{where}: registers the view does not have: {sorted(svdRegs)}")
    blocks = [(number(b, 'offset'), number(b, 'size'), text(b, 'usage')) for b in node.iter('addressBlock')]
    for m in inst['memories']:
        count = blocks.count((m['offset'], m['size'], 'buffer'))
        if count != 1:
            errors.append(f"{where}: the memory at ({m['offset']:#x}, {m['size']:#x}) is {count} buffer "
                          f"address blocks, expected 1")
    for r in node.iter('register'):
        start = number(r, 'addressOffset')
        end = start + number(r, 'size') // 8 + ((number(r, 'dim') or 1) - 1) * (number(r, 'dimIncrement') or 0)
        if not any(o <= start and end <= o + s and u == 'registers' for o, s, u in blocks):
            errors.append(f"{where}: register {text(r, 'name')} [{start:#x}, {end:#x}) lies in no registers block")
    if len(blocks) != len(inst['memories']) + sum(1 for b in blocks if b[2] == 'registers'):
        errors.append(f"{where}: address blocks {blocks} hold a buffer that is not a memory")
    return errors


def header_defines(prj):
    """{define: value} of the BASE_ADDR_ defines the firmware header writes."""
    defines = dict()
    for line in includes.includeAddresses(None, prj, None).splitlines():
        if line.startswith('#define '):
            name, value = line.split()[1:3]
            defines[name] = int(value, 0)
    return defines


def check_project(label, project_yaml, tmp, derivations=None, words=None):
    """derivations: {peripheral: the peripheral it must derive from}.
    words: {SVD register: reset value} of split words, each 32 bits."""
    prj, view, source, root = write_svd(project_yaml, tmp, label)
    windows = prj.getRegSpecView()['windows']
    errors = []
    if [w['headerPath'] for w in windows] != [inst['headerPath'] for inst in view['instances']]:
        return [f"{label}: the register map view does not list the register specification windows in order"], 0
    defines = header_defines(prj)
    held = [(inst, w) for inst, w in zip(view['instances'], windows) if inst['registers']]
    peripherals = root.findall('./peripherals/peripheral')
    names = [text(p, 'name') for p in peripherals]
    expected = ['_'.join(inst['headerPath']).upper() for inst, _ in held]
    if names != expected:
        return [f"{label}: peripherals {names}, expected the upper-case headerPath names of the windows that "
                f"hold registers {expected}"], 0
    if len(set(names)) != len(names):
        return [f"{label}: two peripherals share a name: {names}"], 0
    absent = [name for name in NESTED_NAMES.get(label, []) if name not in names]
    if absent:
        errors.append(f"{label}: no peripheral {absent} for the windows behind a nested router")
    for (inst, w), name in zip(held, names):
        missing = [d for d in w['baseDefines'] if d not in defines]
        if missing:
            errors.append(f"{label} {name}: the firmware header has no {missing}")
        elif sum(defines[d] for d in w['baseDefines']) != inst['base']:
            errors.append(f"{label} {name}: {' + '.join(w['baseDefines'])} is not the base {inst['base']:#x}")
        if '_'.join(d.removeprefix('BASE_ADDR_') for d in w['baseDefines']) != name:
            errors.append(f"{label} {name}: the firmware header spells it with {w['baseDefines']}")
    for inst in view['instances']:
        if not inst['registers']:
            name = '_'.join(inst['headerPath']).upper()
            comment = f"<!-- {name} at 0x{inst['base']:X} holds only memories and has no peripheral;"
            if comment not in source:
                errors.append(f"{label}: no comment {comment!r} for the memory-only window {name}")
    wide = [text(r, 'name') for r in root.iter('register') if number(r, 'size') > 32]
    if wide:
        errors.append(f"{label}: registers wider than 32 bits: {wide}")
    svdWords = {text(r, 'name'): r for r in root.iter('register')}
    for name, reset in (words or {}).items():
        node = svdWords.get(name)
        if node is None or (number(node, 'size'), number(node, 'resetValue')) != (32, reset):
            errors.append(f"{label}: word {name} is " + ('missing' if node is None else
                          f"{text(node, 'size')} bits resetting to {text(node, 'resetValue')}") +
                          f", expected 32 bits resetting to {reset:#x}")
    derivedFrom = {name: p.get('derivedFrom') for name, p in zip(names, peripherals)}
    for name, base in (derivations or {}).items():
        if derivedFrom.get(name) != base:
            errors.append(f"{label}: {name} derives from {derivedFrom.get(name)}, expected {base}")
    registers = 0
    for (inst, _), node, name in zip(held, peripherals, names):
        where = f"{label} {name}"
        if number(node, 'baseAddress') != inst['base']:
            errors.append(f"{where}: base {text(node, 'baseAddress')}, expected {inst['base']:#x}")
        derived = node.get('derivedFrom')
        if inst['sameAs'] is None:
            if derived is not None:
                errors.append(f"{where}: derives from {derived}, but the view repeats no earlier window")
            errors += check_peripheral(where, inst, node)
            registers += len(inst['registers'])
            continue
        first = view['instances'][inst['sameAs']]
        firstName = '_'.join(first['headerPath']).upper()
        if derived != firstName:
            errors.append(f"{where}: derives from {derived}, expected {firstName}")
        if (first['block'], first['registers'], first['memories']) != \
                (inst['block'], inst['registers'], inst['memories']):
            errors.append(f"{where}: the view says it repeats {firstName}, but its registers differ")
        if node.find('registers') is not None:
            errors.append(f"{where}: a derived peripheral repeats its registers")
    return errors, registers


def check_access_table():
    expected = set(ACCESS_TYPES) - {'memory'}
    if set(svd.ACCESS) != expected or set(EXPECTED_ACCESS) != expected:
        return [f"templates/svd/svd.py ACCESS names {sorted(svd.ACCESS)} and EXPECTED_ACCESS names "
                f"{sorted(EXPECTED_ACCESS)}, but pysrc/regAccessTypes.py names {sorted(expected)} besides memory; "
                f"every register type needs its SVD terms in both"]
    return [f"svd.ACCESS gives {name} {tuple(svd.ACCESS[name])}, expected {row}"
            for name, row in EXPECTED_ACCESS.items() if tuple(svd.ACCESS[name]) != row]


def check_name_clash(tmp, instance):
    """make db rejects an instance named instance placed beside uBridge, whose
    window uBridge.uDeep joins to the same name in upper case."""
    project = os.path.join(tmp, f"uvmRegs_{instance}")

    def add_clash(text):
        anchor = '    uWrap: { container: uvmRegs, instanceType: uvmRegsWrap, addressGroup: regs }\n'
        assert text.count(anchor) == 1 and text.count('        hasUvm: true\n') == 1
        clash = f'    {instance}: {{ container: uvmRegs, instanceType: uvmRegsDeep, addressGroup: regs }}\n'
        return text.replace(anchor, anchor + clash).replace('        hasUvm: true\n', '        hasUvm: false\n')
    copy_example(project, '', add_clash)
    result = run_arch2code(os.path.join(project, PRJ_YAML), os.path.join(tmp, f"{instance}.db"), timeout=300)
    out = result.stdout + result.stderr
    expected = ("the register windows of instances uvmRegs_tb.u_uvmRegs.uBridge.uDeep and "
                f"uvmRegs_tb.u_uvmRegs.{instance} get the same name 'UBRIDGE_UDEEP'")
    if result.returncode == 0 or expected not in out or 'uvmRegs.yaml:' not in out:
        return [f"the database build returned {result.returncode}; expected an error naming the YAML line and "
                f"{expected!r}:\n{out}"]
    return []


def check_memory_only_design(tmp):
    """--svd stops on twoClk, whose only window holds only a memory."""
    project_yaml = os.path.join(base_dir, 'examples', 'twoClk', 'prj', 'yaml', 'project.yaml')
    _, result, out = run_svd(project_yaml, tmp, 'twoClk')
    output = result.stdout + result.stderr
    expected = "Design 'twoClk' has no firmware-visible register in its design tree, so there is no SVD file to write."
    if result.returncode == 0 or expected not in output or os.path.exists(out):
        return [f"--svd returned {result.returncode} and wrote {out}: {os.path.exists(out)}; expected it to stop "
                f"with {expected!r}:\n{output}"]
    return []


def run_case(label, check, *args):
    try:
        result = check(*args)
    except AssertionError as exc:
        result = [str(exc)]
    errors, count = result if isinstance(result, tuple) else (result, None)
    for error in errors:
        print(f"FAIL: {label}: {error}")
    if not errors:
        print(f"PASS: {label}" + (f" ({count} registers)" if count is not None else ""))
    return not errors


def run_all_tests():
    tmp = tempfile.mkdtemp(prefix='a2c_svd_')
    try:
        results = [run_case("svd.ACCESS gives every register type the documented SVD terms", check_access_table)]
        for label, project_yaml in PROJECTS.items():
            results.append(run_case(f"{label}: the SVD file holds the register map view", check_project,
                                    label, project_yaml, tmp, None, SPLIT_WORDS.get(label)))
        project_yaml = copy_fixture(os.path.join(tmp, 'uvmRegs'))
        results.append(run_case("uvmRegs with every access type, enums, a count, split registers, a memory-only "
                                "instance and uWrap placed twice: the SVD file holds the register map view",
                                check_project, 'uvmRegs', project_yaml, tmp, {'UWRAP2': 'UWRAP'},
                                SPLIT_WORDS['uvmRegs']))
        for instance in ('uBridge_uDeep', 'UBridge_uDeep'):
            results.append(run_case(f"make db rejects an instance {instance} beside the window uBridge.uDeep",
                                    check_name_clash, tmp, instance))
        results.append(run_case("--svd stops on a design whose windows hold only memories",
                                check_memory_only_design, tmp))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0 if all(results) else 1


if __name__ == '__main__':
    sys.exit(run_all_tests())
