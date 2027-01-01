#!/usr/bin/env python3
"""The register specification gives every register and memory the address
the firmware header gives it, and the bits the SystemVerilog structure gives it.

For each example, builds the database, writes the register specification with
arch2code.py --regspec, and checks the block pages:

- Every address must equal the sum of the defines its firmware expression
  names, every array's stride and count its _STRIDE and _COUNT defines, every
  register and memory of every reachable instance must appear, and the
  register index must list the same addresses as the block pages.
- Every layout must give each instance it names the fields, bit positions,
  widths, types and per-field reset of the packed structure, as the SystemVerilog
  package declares it (first member at the most significant end, element N-1
  of an array above element 0), with the member widths and array sizes the
  create-time resolver gives at that instance's parameter values; a memory
  layout must give its rows and row width.

It then writes a copy of apbDecode whose description holds AsciiDoc and HTML
delimiters and whose register has a member array and a structure array, checks
that none of the delimiters reaches the page as markup and that the arrays
pack as the SV package declares them, and builds
the apbDecode site with Antora at warn level when antora is on PATH.
"""

import glob
import html
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

from _addrctl_helpers import base_dir, projectOpen, run_arch2code
from pysrc.regSpec import MONO_CHAR_PX

PROJECTS = {
    'apbDecode': os.path.join(base_dir, 'examples', 'apbDecode', 'arch', 'yaml', 'project.yaml'),
    'mixed': os.path.join(base_dir, 'examples', 'mixed', 'arch', 'yaml', 'project.yaml'),
    'ip_test': os.path.join(base_dir, 'examples', 'ip_test', 'prj', 'yaml', 'ip_testProject.yaml'),
}

# The parameter values of each window of a parameterized block, from the
# variants the YAML binds: ip/yaml/ipVariants.yaml (variant0) and
# bridge/yaml/ipBridge.yaml (variant1).
VARIANT0 = {'IP_DATA_WIDTH': 8, 'IP_MEM_DEPTH': 16, 'IP_NONCONST_DEPTH': 24}
VARIANT1 = {'IP_DATA_WIDTH': 70, 'IP_MEM_DEPTH': 8, 'IP_NONCONST_DEPTH': 12}
IP_TEST_VALUES = {
    'ip_top_tb.u_ip_top.uIp0': VARIANT0, 'ip_top_tb.u_ip_top.uBridge.uBridgeIp0': VARIANT0,
    'ip_top_tb.u_ip_top.uIp1': VARIANT1, 'ip_top_tb.u_ip_top.uBridge.uBridgeIp1': VARIANT1,
}
# mixed binds blockG's fred at gvariant0 (arch/yaml/mixed.yaml).
PROJECT_VALUES = {'ip_test': IP_TEST_VALUES, 'mixed': {'mixed_tb.u_mixed.uBlockG': {'fred': 0}}}

CHIP_RX = re.compile(r'<span class="rs-addr-chip" title="([^"]*): ([^"]*)">'
                     r'<span class="rs-addr-inst">[^<]*</span><code>(0x[0-9A-F_]+)</code></span>')
ADDR_RX = re.compile(r'<div class="rs-addr">(.*?)</div></(?:div|details)>', re.S)
ARRAY_RX = re.compile(r'at <code>\+ n × (0x[0-9A-F]+)</code>, n = 0 to (\d+).*? \+ n × ([A-Z0-9_]+)_STRIDE</code>')
INDEX_RX = re.compile(r'<tr><td class="rs-addr"><code>(0x[0-9A-F_]+)</code></td><td class="rs-name">'
                      r'<a href="[^"]+"><code>([^<\[]+)(?:\[\d+\])?</code></a></td>'
                      r'<td class="rs-acc-col">.*?</td><td class="rs-name"><code title="([^"]*)">[^<]*</code></td>'
                      r'<td class="rs-name"><a href="[^"]+"><code>([^<]+)</code></a></td>')
SECTION_RX = re.compile(r'<div class="rs-reg">(.*?)<div class="rs-addr">', re.S)
LAYOUT_RX = re.compile(r'<div class="rs-layout" data-name="([^"]*)" data-instances="([^"]*)">(.*?)'
                       r'(?=<div class="rs-layout" |<div class="rs-addr">)', re.S)
# A field row: the Bits cell carries the width after the bit range only above 1 bit.
FIELD_RX = re.compile(r'<tr>(?:<td class="rs-words"><code>[^<]*</code></td>)?<td class="rs-bits-col"><code>'
                      r'\[(\d+)(?::(\d+))?\]</code>(?:<span class="rs-size">([2-9]|\d{2,})b</span>)?</td>'
                      r'<td class="rs-name"><code(?: class="rs-reserved")?>([^<]+)</code></td>'
                      r'<td class="rs-type">(?:<code(?: class="rs-type-enum")?>((?:[^<]|<wbr>)*)</code>)?</td>'
                      r'<td class="rs-reset"><code>(0x(?:[0-9A-F_]|<wbr>)+)</code></td>')
RESERVED_RX = re.compile(r'<td class="rs-bits-col"><code>\[(\d+)(?::(\d+))?\]</code>'
                         r'(?:<span class="rs-size">(\d+)b</span>)?</td><td class="rs-name"><span class="rs-reserved">')
SEGMENT_RX = re.compile(r'<g class="rs-seg"><title>([^<]*)</title>'
                        r'<rect class="rs-fld [^"]*" x="[^"]*" y="[^"]*" width="([\d.]+)"[^>]*/>(.*?)</g>', re.S)
SEGMENT_TITLE_RX = re.compile(r'^(\S+) \[(\d+)(?::(\d+))?\]( \(bits [^)]*\))?, reset ')
SEGMENT_TEXT_RX = re.compile(r'<text class="([^"]+)"[^>]*>([^<]*)</text>')
ROWS_RX = re.compile(r'<span class="rs-mchip-k">Rows</span> (\d+)')
ROW_WIDTH_RX = re.compile(r'<span class="rs-mchip-k">(?:Row width|Width)</span> (\d+) bits')

INJECTION = r'byte 2\n++++\n== INJECTED\n++++\n<b>bold</b> {project} pass:[x] ]]'


def header_defines(prj):
    spec = importlib.util.spec_from_file_location(
        'includes', os.path.join(base_dir, 'templates', 'systemc', 'includes.py'))
    includes = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(includes)
    text = includes.includeAddresses(None, prj, None) + '\n' + includes.includeRegAddresses(None, prj, None)
    return {name: int(value, 0) for name, value in re.findall(r'#define (\w+)\s+(\S+)', text)}


def expected_count(prj):
    owned = dict()
    for row in prj.data['registers'].values():
        owned[row['blockKey']] = owned.get(row['blockKey'], 0) + 1
    for row in prj.data['memories'].values():
        if row['regAccess']:
            owned[row['blockKey']] = owned.get(row['blockKey'], 0) + 1
    return sum(owned.get(row['instanceTypeKey'], 0) for key, row in prj.data['instances'].items()
               if key in prj.reachableInstances)


def svLayouts(project_yaml, db, values):
    """Builds the database, then gives, per window of the stored address map
    (keyed by instance path) and per register or memory, the fields of its
    structure packed as the SV package declares it, its width and its rows.
    Widths and array sizes come from the create-time resolver at the
    parameter values the test states for the instance (values), not at the
    values the build stored. Runs in its own process, as projectCreate keeps
    state in class attributes."""
    from pysrc.processYaml import projectCreate
    from pysrc.valueResolver import ValueResolver
    creator = projectCreate(project_yaml, db)
    paramsByBlock, unusedChildren, unusedValues = creator.uvmInstanceTree()
    result = dict()
    for window in creator.config.getConfig('REGISTERSPEC')['windows']:
        path = '.'.join(window['path'])
        blockKey = window['blockKey']
        params = paramsByBlock.get(blockKey, [])
        if params and path not in values:
            raise SystemExit(f"{path} has parameters {[p['param'] for p in params]}; the test states no values for it")
        resolver = ValueResolver(creator, values={p['paramSourceKey']: values[path][p['param']] for p in params},
                                 context=creator.flatData['blocks'][blockKey]['_context'])

        def pack(structKey, msb, prefix):
            fields = []
            for name, var in creator.flatData['structures'][structKey]['vars'].items():
                count = resolver.arraySize(var)
                elem = resolver.varWidth(var) // count
                isArray = bool(var['arraySizeKey']) or var['arraySize'] not in (0, '0')
                for index in (range(count - 1, -1, -1) if isArray else [None]):
                    full = prefix + name + ('' if index is None else f"[{index}]")
                    if var['entryType'] == 'NamedStruct':
                        fields += pack(var['subStructKey'], msb, full + '.')
                    else:
                        typeName = creator.flatData['types'][var['varTypeKey']]['type'] if var['varTypeKey'] else ''
                        fields.append([full, msb, msb - elem + 1, typeName])
                    msb -= elem
            return fields

        objects = dict()
        for section, nameKey in (('registers', 'register'), ('memories', 'memory')):
            for key, row in creator.flatData[section].items():
                if row['blockKey'] != blockKey or (section == 'memories' and not row['regAccess']):
                    continue
                width = sum(w for unusedName, w, unusedOffset in resolver.structPackedFields(row['structureKey']))
                fields = pack(row['structureKey'], width - 1, '')
                assert fields[-1][2] == 0, f"{row['structureKey']} packs to bit {fields[-1][2]}"
                isMemory = section == 'memories' or row['regType'] == 'memory'
                objects[row[nameKey]] = {
                    'section': section, 'width': width, 'fields': fields,
                    'reset': row['defaultValue'] if section == 'registers' else 0,
                    'depth': resolver.value(row['wordLinesKey'] or row['wordLines']) if isMemory else None}
        result[path] = objects
    return result


def page_layouts(pages):
    """Per (instance path, register or memory) on the block pages: its
    width, rows (or None), fields as [name, msb, lsb, width, reset] and the
    type each field row names, in the same order. The
    width and rows chips are on the layout, or on the section's first line
    when it has one layout."""
    shown = dict()
    for page, text in pages.items():
        for section in SECTION_RX.findall(text):
            head = section.split('<div class="rs-layout" ')[0]
            for obj, paths, body in LAYOUT_RX.findall(section + '<div class="rs-addr">'):
                chips = body if ROW_WIDTH_RX.search(body) else head
                rows = ROWS_RX.search(chips)
                entry = {'page': page, 'width': int(ROW_WIDTH_RX.search(chips).group(1)),
                         'depth': int(rows.group(1)) if rows else None,
                         'fields': [[html.unescape(f), int(m), int(l or m), int(w or 1), int(r.replace('<wbr>', '').replace('_', ''), 16)]
                                    for m, l, w, f, unusedType, r in FIELD_RX.findall(body)],
                         'types': [html.unescape(t.replace('<wbr>', '')) for unusedM, unusedL, unusedW, unusedF, t, unusedR
                                   in FIELD_RX.findall(body)]}
                for path in html.unescape(paths).split():
                    shown[(path, html.unescape(obj))] = entry
    return shown


def check_layouts(prj, expected, pages):
    """The per-instance layouts on the block pages against the SV packing."""
    errors = []
    want = {(path, obj): spec for path, objects in expected.items() for obj, spec in objects.items()}
    shown = page_layouts(pages)
    for key, spec in want.items():
        if key not in shown:
            errors.append(f"no layout names {key[1]} at {key[0]}")
            continue
        entry = shown[key]
        where = f"{entry['page']}: {key[1]} at {key[0]}"
        if entry['width'] != spec['width']:
            errors.append(f"{where}: width {entry['width']}, structure packs {spec['width']}")
        if entry['depth'] != spec['depth']:
            errors.append(f"{where}: rows {entry['depth']}, wordLines {spec['depth']}")
        if spec['section'] == 'memories':
            continue
        reset = prj.getConst(spec['reset'], require_int=True)
        packed = [[f, m, l, m - l + 1, (reset >> l) & ((1 << (m - l + 1)) - 1)] for f, m, l, unusedType in spec['fields']]
        if entry['fields'] != packed:
            errors.append(f"{where}: fields {entry['fields']}, SV packing gives {packed}")
        types = [typeName for unusedF, unusedM, unusedL, typeName in spec['fields']]
        if entry['types'] != types:
            errors.append(f"{where}: types {entry['types']}, the structure declares {types}")
    extra = set(shown) - set(want)
    if extra:
        errors.append(f"layouts for objects the design does not hold: {sorted(extra)[:5]}")
    return errors, len(want)


def check_widths(pages):
    """The width after the bit range of each reserved row, shown only above
    1 bit, and the bit-field diagrams: a field box shows its width under the
    name only when the box holds the whole field and the field is wider than
    1 bit, it does show it then when the name sits in the box and the width
    fits by regSpec.py's rule, and no box shows a reset value. Returns the
    errors and the number of width labels drawn."""
    errors, labels = [], 0
    for page, text in pages.items():
        for m, l, w in RESERVED_RX.findall(text):
            bits = int(m) - int(l or m) + 1
            if (int(w) if w else 1) != bits or w == '1':
                errors.append(f"{page}: reserved [{m}:{l}] shows width {w or 'none'}, it spans {bits} bits")
        for title, boxWidth, body in SEGMENT_RX.findall(text):
            name, m, l, partial = SEGMENT_TITLE_RX.match(html.unescape(title)).groups()
            width = int(m) - int(l or m) + 1
            texts = SEGMENT_TEXT_RX.findall(body)
            if (not partial and width > 1 and texts == [('rs-fld-name', html.escape(name, quote=False))]
                    and len(f"{width}b") * MONO_CHAR_PX * 0.85 + 8 <= float(boxWidth)):
                errors.append(f"{page}: the box of {title!r} has room for its width {width}b and shows none")
            for cls, label in texts:
                if label.startswith('0x'):
                    errors.append(f"{page}: the box of {title!r} shows the value {label}")
                if cls == 'rs-fld-size':
                    labels += 1
                    if partial or width == 1 or label != f"{width}b":
                        errors.append(f"{page}: the box of {title!r} shows {label}")
    return errors, labels


def check_ip_test_hand(pages):
    """ip_test's parameterized widths and rows, worked out by hand from
    ip/yaml/ip.yaml (ipCfgSt is enable 1 + mode 2 + threshold W, ipDataSt
    marker 1 + data W, ipMemSt data W, ipFixedSt 8 bits) at the values of
    ip/yaml/ipVariants.yaml and bridge/yaml/ipBridge.yaml."""
    shown = page_layouts(pages)
    errors = []
    for path, v in IP_TEST_VALUES.items():
        w, d, n = v['IP_DATA_WIDTH'], v['IP_MEM_DEPTH'], v['IP_NONCONST_DEPTH']
        for obj, want in {'ipCfg': (3 + w, None), 'ipLastData': (1 + w, None), 'ipMem': (w, d),
                          'ipFixedMem': (8, d), 'ipNonConstMem': (8, n)}.items():
            entry = shown.get((path, obj))
            got = (entry['width'], entry['depth']) if entry else None
            if got != want:
                errors.append(f"{obj} at {path}: width and rows {got}, worked out {want}")
    return errors


def run(args, timeout=300):
    return subprocess.run([sys.executable] + args, capture_output=True, text=True, timeout=timeout, cwd=base_dir,
                          env=dict(os.environ, NO_COLOR='1'))


def build_regspec(name, project_yaml, tmp, values=None):
    db = os.path.join(tmp, f'{name}.db')
    result = run([os.path.abspath(__file__), '--svLayouts', project_yaml, db, json.dumps(values or {})])
    if result.returncode != 0:
        print(f"FAIL {name}: database build failed\n{result.stdout}\n{result.stderr}")
        return None
    expected = json.loads(result.stdout.splitlines()[-1])
    out = os.path.join(tmp, 'regspec')
    result = run([os.path.join(base_dir, 'arch2code.py'), '--db', db, '-r', '--regspec', '--regspecOut', out])
    if result.returncode != 0:
        print(f"FAIL {name}: --regspec failed\n{result.stdout}\n{result.stderr}")
        return None
    pages = {os.path.relpath(p, os.path.join(out, 'docs', 'modules', 'ROOT', 'pages')): open(p).read()
             for p in glob.glob(os.path.join(out, 'docs', 'modules', 'ROOT', 'pages', '**', '*.adoc'),
                                recursive=True)}
    return db, expected, out, pages


def check_project(name, project_yaml):
    tmp = tempfile.mkdtemp(prefix=f'regspec_{name}_')
    try:
        built = build_regspec(name, project_yaml, tmp, PROJECT_VALUES.get(name))
        if built is None:
            return False
        db, expected, unusedOut, pages = built
        prj = projectOpen(db)
        defines = header_defines(prj)
        errors = []
        chips = set()
        for page, text in pages.items():
            for block in ADDR_RX.findall(text):
                array = ARRAY_RX.search(block)
                if array:
                    stride, last, define = int(array.group(1), 16), int(array.group(2)), array.group(3)
                    if defines[define + '_STRIDE'] != stride or defines[define + '_COUNT'] != last + 1:
                        errors.append(f"{page}: {define} stride {stride:#x} count {last + 1}, header "
                                      f"{defines[define + '_STRIDE']:#x} {defines[define + '_COUNT']}")
                for path, expr, addr in CHIP_RX.findall(block):
                    address = int(addr.replace('_', ''), 16)
                    expected_addr = sum(defines[term] for term in html.unescape(expr).split(' + '))
                    if address != expected_addr:
                        errors.append(f"{page}: {path} {expr} shows {addr}, header gives {expected_addr:#x}")
                    chips.add((path, expr.split(' + ')[-1], address))
        if len(chips) != expected_count(prj):
            errors.append(f"{len(chips)} addresses on the block pages, {expected_count(prj)} registers and "
                          f"memories in reachable instances")
        index = {(path, prj.regAddrDefine(html.unescape(block), html.unescape(obj)),
                  int(addr.replace('_', ''), 16))
                 for addr, obj, path, block in INDEX_RX.findall(pages['register-index.adoc'])}
        if index != chips:
            errors.append(f"register index and block pages differ: {sorted(index ^ chips)[:5]}")
        layoutErrors, nLayouts = check_layouts(prj, expected, pages)
        errors += layoutErrors
        widthErrors, nLabels = check_widths(pages)
        errors += widthErrors
        if name == 'apbDecode':
            # roA's 37-bit field a spans both words, so neither box shows 37b.
            page = pages[os.path.join('blocks', 'blockA.adoc')]
            for want in ('<code>[63:37]</code><span class="rs-size">27b</span>',
                         '<code>[36:0]</code><span class="rs-size">37b</span>',
                         '<title>a [36:0] (bits [36:32]), reset ', '<title>a [36:0] (bits [31:0]), reset '):
                if want not in page:
                    errors.append(f"blockA has no {want!r}")
            if nLabels == 0:
                errors.append("no diagram shows a field width")
            # The align padding of rwAlign and the hand-written rsvd of roRsvd
            # are hatched in the diagram and muted in the table.
            page = pages[os.path.join('blocks', 'blockB.adoc')]
            for field in ('reserved0', 'reserved1', 'rsvd'):
                if f'<code class="rs-reserved">{field}</code>' not in page:
                    errors.append(f"blockB's {field} row is not styled reserved")
                if not re.search(rf'<title>{field} \[[^<]*</title><rect class="rs-fld rs-res" ', page):
                    errors.append(f"blockB's {field} box is not hatched")
        if name == 'ip_test':
            errors += check_ip_test_hand(pages)
        if name == 'composed':
            # apbDecode's 13 registers and memories, each once, under the root
            # project's top instance root_tb.
            outside = sorted(path for path, unusedDefine, unusedAddr in chips if not path.startswith('root_tb.'))
            if len(chips) != 13 or outside:
                errors.append(f"{len(chips)} addresses, 13 expected; outside root_tb: {outside[:5]}")
        for error in errors:
            print(f"FAIL {name}: {error}")
        if not errors:
            print(f"PASS {name}: {len(chips)} addresses match the firmware header, "
                  f"{nLayouts} instance layouts match the SV packing, {nLabels} diagram boxes show their field's width")
        return not errors
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


COMPOSED_ROOT_PROJECT = """yamlFormat: 2
migrateLevel: 1
projectName: rootProj

topInstance: root_tb

projectFiles:
    - ../../child/arch/yaml/project.yaml
    - rootArch.yaml

dirs:
    root: ..

fileGeneration:
    template: none

"""

COMPOSED_ROOT_ARCH = """include:
    - ../../child/arch/yaml/apbDecode.yaml

instances:
    root_tb: { container: top, instanceType: top }
"""


def check_composed():
    """A root project whose top instance reuses the testbench block of a
    composed child, apbDecode's top. That block also holds the child's own
    root declaration, a row of its own type, which is not part of the tree;
    the instances beside it are."""
    tmp = tempfile.mkdtemp(prefix='regspec_composed_')
    try:
        child = os.path.join(tmp, 'child', 'arch', 'yaml')
        shutil.copytree(os.path.join(base_dir, 'examples', 'apbDecode', 'arch', 'yaml'), child)
        childProject = open(os.path.join(child, 'project.yaml')).read()
        policy = childProject[childProject.index('instanceGroups:'):]
        with open(os.path.join(child, 'project.yaml'), 'w') as f:
            f.write(childProject.replace(policy, ''))
        os.makedirs(os.path.join(tmp, 'root', 'yaml'))
        with open(os.path.join(tmp, 'root', 'yaml', 'rootProject.yaml'), 'w') as f:
            f.write(COMPOSED_ROOT_PROJECT + policy)
        with open(os.path.join(tmp, 'root', 'yaml', 'rootArch.yaml'), 'w') as f:
            f.write(COMPOSED_ROOT_ARCH)
        return check_project('composed', os.path.join(tmp, 'root', 'yaml', 'rootProject.yaml'))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def check_fixture():
    """A description holding AsciiDoc delimiters, an attribute reference and
    HTML reaches the page as text; arrays of a member and of a structure pack
    as in SV."""
    tmp = tempfile.mkdtemp(prefix='regspec_fixture_')
    try:
        source = os.path.join(base_dir, 'examples', 'apbDecode', 'arch', 'yaml')
        yamlDir = os.path.join(tmp, 'arch', 'yaml')
        shutil.copytree(source, yamlDir)
        arch = os.path.join(yamlDir, 'apbDecode.yaml')
        text = open(arch).read()
        fields = 'fb: {varType: u16T, generator: register, desc: "[15:0] - bytes 0-1"}'
        assert text.count('desc: "[23:16] - byte 2"') == 1 and text.count(fields) == 1
        text = text.replace('desc: "[23:16] - byte 2"', 'desc: "' + INJECTION + '"')
        text = text.replace(fields, 'fb: {varType: u8T, arraySize: 2, generator: register}\n'
                                    '    fc: {subStruct: aRegSt, arraySize: 2}')
        with open(arch, 'w') as f:
            f.write(text)
        built = build_regspec('fixture', os.path.join(yamlDir, 'project.yaml'), tmp)
        if built is None:
            return False
        db, expected, out, pages = built
        errors, unusedCount = check_layouts(projectOpen(db), expected, pages)
        if not any('fc[1].a' in t for t in pages.values()):
            errors.append("the structure array is not on a block page")
        for page, text in pages.items():
            for line in text.splitlines():
                if 'INJECTED' in line and (line.startswith('=') or line == '++++'):
                    errors.append(f"{page}: the description starts an AsciiDoc line: {line!r}")
        if not any('++++<br>== INJECTED<br>++++<br>&lt;b&gt;bold&lt;/b&gt; {project}' in t
                   for t in pages.values()):
            errors.append("the description is not on a block page as escaped text")
        if shutil.which('antora'):
            errors += antora_errors(out, 'fixture')
            for path in glob.glob(os.path.join(out, 'site', '**', '*.html'), recursive=True):
                page = open(path).read()
                if re.search(r'<h\d[^>]*>[^<]*INJECTED', page) or '<b>bold</b>' in page:
                    errors.append(f"{os.path.relpath(path, out)}: the description became markup")
        for error in errors:
            print(f"FAIL fixture: {error}")
        if not errors:
            print("PASS fixture: the description is text on the page, the arrays pack as in SV" +
                  ("" if shutil.which('antora') else " (adoc source only)"))
        return not errors
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


ENUM_TYPE = """  gap31T:
    width: 31
    desc: "Fills all but bit 31"
  modeT:
    desc: "Operating mode"
    enum:
      - { enumName: MODE_OFF, value: 0, desc: "Off" }
      - { enumName: MODE_LOW, value: 1, desc: "Low power" }
      - { enumName: MODE_HIGH, value: 2, desc: "High performance" }
"""
ENUM_STRUCT = """  enumRegSt:
    m0: {varType: modeT, generator: register, desc: "First mode"}
    m1: {varType: modeT, generator: register, desc: "Second mode"}
  gapRegSt:
    g: {varType: gap31T, generator: register}
"""
# m1 packs at bit 0, so 0x6 resets m0 to 1 (MODE_LOW) and m1 to 2.
# gapReg leaves bit 31 alone reserved.
ENUM_REGISTER = ("  - {register: rwEnum, regType: rw, block: blockA, structure: enumRegSt, defaultValue: 0x6, desc: Two enumerated fields}\n"
                 "  - {register: gapReg, regType: rw, block: blockA, structure: gapRegSt, desc: A 31-bit register}\n")


def check_enums():
    """A field with enum values shows its type in the enum color and a
    values box with its reset value tagged; a second field of the same type
    points back to the first and names its own reset value. A 1-bit
    reserved row shows no width."""
    tmp = tempfile.mkdtemp(prefix='regspec_enum_')
    try:
        source = os.path.join(base_dir, 'examples', 'apbDecode', 'arch', 'yaml')
        yamlDir = os.path.join(tmp, 'arch', 'yaml')
        shutil.copytree(source, yamlDir)
        arch = os.path.join(yamlDir, 'apbDecode.yaml')
        text = open(arch).read()
        for section in ('types:\n', 'structures:\n', 'registers:\n'):
            assert text.count('\n' + section) == 1
        text = (text.replace('\ntypes:\n', '\ntypes:\n' + ENUM_TYPE)
                    .replace('\nstructures:\n', '\nstructures:\n' + ENUM_STRUCT)
                    .replace('\nregisters:\n', '\nregisters:\n' + ENUM_REGISTER))
        with open(arch, 'w') as f:
            f.write(text)
        built = build_regspec('enums', os.path.join(yamlDir, 'project.yaml'), tmp)
        if built is None:
            return False
        page = built[3][os.path.join('blocks', 'blockA.adoc')]
        errors = []
        expected = {
            'the enum type beside m0': '<td class="rs-name"><code>m0</code></td><td class="rs-type"><code class="rs-type-enum">mode<wbr>T</code></td>',
            'the enum type beside m1': '<td class="rs-name"><code>m1</code></td><td class="rs-type"><code class="rs-type-enum">mode<wbr>T</code></td>',
            'the Type column header': '<th class="rs-name">Field</th><th class="rs-type">Type</th>',
            'the values box': '<div class="rs-enum"><div class="rs-enum-k">Values</div>',
            'the reset tag on m0 = 1': '<code class="rs-enum-name">MODE_<wbr>LOW</code> <span class="rs-tag">reset</span>',
            'the line pointing m1 to m0 with its reset': '<div class="rs-enum rs-enum-ref">Same values as <code>m0</code>; '
                                                         'resets to <code>MODE_<wbr>HIGH</code></div>',
            'the 1-bit reserved row of gapReg': '<td class="rs-bits-col"><code>[31]</code></td>'
                                                '<td class="rs-name"><span class="rs-reserved">',
        }
        for what, markup in expected.items():
            if markup not in page:
                errors.append(f"blockA has no {what}: {markup!r}")
        if page.count('<span class="rs-tag">reset</span>') != 1:
            errors.append(f"blockA tags {page.count('<span class=\"rs-tag\">reset</span>')} reset values; "
                          f"expected one, MODE_LOW of m0 (m1 points to m0's table)")
        if page.count('<div class="rs-enum-k">') != 1:
            errors.append("blockA lists the modeT values more than once")
        errors += check_widths(built[3])[0]
        if shutil.which('antora'):
            errors += antora_errors(built[2], 'enums')
        for error in errors:
            print(f"FAIL enums: {error}")
        if not errors:
            print("PASS enums: the Type column, the enum type color, the values box, the reset tag, the repeated-type line and a 1-bit reserved row" +
                  ("" if shutil.which('antora') else " (adoc source only)"))
        return not errors
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def check_special_structures():
    """A register over a specialStructures entry carries the padding member
    the entry adds; its fields and those of the other registers are the ones
    test_uvm_register_view.py works out by hand for variant v0."""
    import test_uvm_register_view as uvmView
    tmp = tempfile.mkdtemp(prefix='regspec_uvm_')
    try:
        project = os.path.join(tmp, 'uvm-blocks')
        shutil.copytree(uvmView.FIXTURE, project)
        uvmView.edit_fixture(project)
        values = {'ubTb.uDut': {'UB_W': uvmView.UB_W['v0'], 'UB_D': uvmView.UB_D['v0']}}
        built = build_regspec('uvmBlocks', os.path.join(project, uvmView.PROJECT), tmp, values)
        if built is None:
            return False
        db, expected, unusedOut, pages = built
        errors, count = check_layouts(projectOpen(db), expected, pages)
        shown = page_layouts(pages)
        for reg in uvmView.expected_registers():
            entry = shown.get(('ubTb.uDut', reg['name']))
            got = [{'name': f, 'width': w, 'lsb': l, 'reset': r} for f, unusedMsb, l, w, r in entry['fields']] \
                if entry else None
            if got != reg['fields']['v0']:
                errors.append(f"{reg['name']}: fields {got}, worked out {reg['fields']['v0']}")
        for error in errors:
            print(f"FAIL specialStructures: {error}")
        if not errors:
            print(f"PASS specialStructures: {count} layouts match the SV packing and the hand-worked fields")
        return not errors
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def build_composed(root_arch, top_instance, compose_child):
    """The root and child projects of test_error_topinstance_not_root_owned.py
    in a temp tree, with the database built; returns (tmp, db, output)."""
    import test_error_topinstance_not_root_owned as topOwned
    tmp = tempfile.mkdtemp(prefix='regspec_composed_')
    os.makedirs(os.path.join(tmp, 'child', 'yaml'))
    os.makedirs(os.path.join(tmp, 'root', 'yaml'))
    project = topOwned.ROOT_PROJECT.format(topInstance=f"\ntopInstance: {top_instance}\n" if top_instance else "")
    if not compose_child:
        project = project.replace("    - ../../child/yaml/childProject.yaml\n", "")
    for path, text in ((('child', 'yaml', 'childProject.yaml'), topOwned.CHILD_PROJECT),
                       (('child', 'yaml', 'childArch.yaml'), topOwned.CHILD_ARCH),
                       (('root', 'yaml', 'rootProject.yaml'), project),
                       (('root', 'yaml', 'rootArch.yaml'), root_arch)):
        with open(os.path.join(tmp, *path), 'w') as f:
            f.write(text)
    db = os.path.join(tmp, 'root.db')
    result = run([os.path.join(base_dir, 'arch2code.py'), '--yaml',
                  os.path.join(tmp, 'root', 'yaml', 'rootProject.yaml'), '--db', db])
    return tmp, db, result


def check_refused(label, root_arch, top_instance, compose_child, message):
    """--regspec on a design it cannot draw ends with its own message."""
    import test_error_topinstance_not_root_owned as topOwned
    tmp, db, result = build_composed(getattr(topOwned, root_arch), top_instance, compose_child)
    try:
        errors = []
        if result.returncode != 0:
            errors.append(f"database build failed\n{result.stdout}{result.stderr}")
        else:
            result = run([os.path.join(base_dir, 'arch2code.py'), '--db', db, '-r', '--regspec',
                          '--regspecOut', os.path.join(tmp, 'regspec')])
            output = result.stdout + result.stderr
            if result.returncode == 0 or message not in output or 'Traceback' in output:
                errors.append(f"--regspec exit {result.returncode}, expected the message {message!r}\n{output}")
        for error in errors:
            print(f"FAIL {label}: {error}")
        if not errors:
            print(f"PASS {label}: --regspec stops with its message")
        return not errors
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def check_output_folder():
    """An --regspecOut that is a file or a dangling link, or a docs/ that is a
    link, is refused with a message and left as it is."""
    tmp = tempfile.mkdtemp(prefix='regspec_out_')
    try:
        built = build_regspec('apbDecode', PROJECTS['apbDecode'], tmp)
        if built is None:
            return False
        db, unusedExpected, out, unusedPages = built
        errors = []
        target = os.path.join(tmp, 'elsewhere')
        os.makedirs(target)
        with open(os.path.join(target, 'keep.txt'), 'w') as f:
            f.write('keep\n')
        shutil.rmtree(os.path.join(out, 'docs'))
        os.symlink(target, os.path.join(out, 'docs'))
        asFile = os.path.join(tmp, 'a-file')
        with open(asFile, 'w') as f:
            f.write('keep\n')
        dangling = os.path.join(tmp, 'dangling')
        os.symlink(os.path.join(tmp, 'no-such-folder'), dangling)
        for where, message in ((asFile, 'is a file'), (dangling, 'a link to no folder'), (out, 'is a link or a file')):
            result = run([os.path.join(base_dir, 'arch2code.py'), '--db', db, '-r', '--regspec', '--regspecOut', where])
            output = result.stdout + result.stderr
            if result.returncode == 0 or message not in output or 'Traceback' in output:
                errors.append(f"--regspecOut {os.path.basename(where)}: exit {result.returncode}, "
                              f"expected {message!r}\n{output}")
        if (not os.path.isfile(os.path.join(target, 'keep.txt')) or open(asFile).read() != 'keep\n'
                or os.path.exists(dangling)):
            errors.append("a refused run changed what it refused")
        for error in errors:
            print(f"FAIL output folder: {error}")
        if not errors:
            print("PASS output folder: a file, a dangling link or a linked docs/ is refused and left as it is")
        return not errors
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def antora_errors(out, name):
    subprocess.run(['git', 'init', '-q'], cwd=out, check=True)
    subprocess.run(['git', '-c', 'user.name=test', '-c', 'user.email=test@localhost', 'commit', '-q',
                    '--allow-empty', '-m', 'site'], cwd=out, check=True)
    result = subprocess.run(['antora', '--log-failure-level=warn', 'antora-playbook.yml'],
                            capture_output=True, text=True, timeout=300, cwd=out)
    if result.returncode != 0:
        return [f"antora at warn level failed on {name}:\n{result.stdout}\n{result.stderr}"]
    return []


def check_antora():
    if not shutil.which('antora'):
        print("SKIP antora: antora is not on PATH, so the apbDecode site is not built")
        return True
    tmp = tempfile.mkdtemp(prefix='regspec_antora_')
    try:
        built = build_regspec('apbDecode', PROJECTS['apbDecode'], tmp)
        if built is None:
            return False
        errors = antora_errors(built[2], 'apbDecode')
        for error in errors:
            print(f"FAIL antora: {error}")
        if not errors:
            print("PASS antora: the apbDecode site builds with no warning")
        return not errors
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def run_all_tests():
    results = [check_project(name, path) for name, path in PROJECTS.items()]
    results += [check_fixture(), check_enums(), check_special_structures(),
                check_composed(),
                check_refused('definitions-only', 'DEFS_ONLY_ARCH', None, False, 'has no topInstance'),
                check_output_folder(), check_antora()]
    return 0 if all(results) else 1


if __name__ == '__main__':
    if sys.argv[1:2] == ['--svLayouts']:
        layouts = svLayouts(sys.argv[2], sys.argv[3], json.loads(sys.argv[4]))
        print(json.dumps(layouts))
        sys.exit(0)
    sys.exit(run_all_tests())

