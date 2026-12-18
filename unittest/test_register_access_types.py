#!/usr/bin/env python3
"""Register access types: every regType name the schema accepts is generated
as the type pysrc/regAccessTypes.py names, and only the register
specification shows the authored name.

- The schema's regType values and the regAccessTypes table name the same types.
- A copy of examples/uvmRegs with one register of each type the generators
  build as ext, a w1c array of two, an rc register whose structure is
  parameterizable, and the firmware header file map added, is generated with
  make db, newmodule and gen. The same copy with each of those registers
  declared regType: ext must generate byte-identical files: the model, the
  RTL, the UVM package, the address header model/regAddresses.h, the context
  header fw/uvmRegsIncludesFW.h and .gen. The address header, the model, the
  RTL handler and the UVM package must name every one of the registers.
- The database row keeps the authored name in accessType and the implemented
  type in regType.
- The register specification shows each authored name on its badge and in the
  legend, with the behavior text, and builds with Antora at warn level when
  antora is on PATH.
- make db stops on a regType outside the table, listing every accepted name;
  on a row that writes accessType; and on a w1c register wider than the bus,
  naming w1c and the type it is built as. A bad regAccess lists true and
  false in lower case.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile

from ruamel.yaml import YAML

from _addrctl_helpers import base_dir, projectOpen
from test_regspec import antora_errors

sys.path.insert(0, base_dir)
from pysrc.regAccessTypes import ACCESS_TYPES  # noqa: E402

EXAMPLE = os.path.join(base_dir, 'examples', 'uvmRegs')
PRJ_YAML = os.path.join('prj', 'yaml', 'uvmRegsProject.yaml')
DESIGN_YAML = os.path.join('yaml', 'uvmRegs.yaml')
NEW_TYPES = [name for name, accessType in ACCESS_TYPES.items() if accessType.regType != name]

FILE_MAP = """    fileMap:
        includeFW: { name: "IncludesFW", ext: {hdr: "h", src: "cpp"}, cond: {smartInclude: true}, mode: context, basePath: fwInc, langDomain: fw, desc: "yaml based fw include file" }
        regAddresses: { name: "regAddresses", ext: {hdr: "h"}, mode: project, basePath: model, langDomain: sc, desc: "Per-project instance and register address defines" }
"""


# Registers beyond one scalar per type: an array, and a register on a
# parameterized block whose structure is parameterizable.
EXTRA_REGISTERS = {'acc_arr': 'w1c', 'acc_param': 'rc'}


def register_rows(regType):
    """One uvmRegsStat register per new type, plus EXTRA_REGISTERS; regType None keeps each written type."""
    rows = ''.join(f'    - {{ register: acc_{name}, regType: {regType or name}, block: uvmRegsStat, '
                   f'structure: uvmRegsScratchSt, desc: "Register declared {name}" }}\n' for name in NEW_TYPES)
    rows += (f'    - {{ register: acc_arr, regType: {regType or EXTRA_REGISTERS["acc_arr"]}, block: uvmRegsStat, '
             f'structure: uvmRegsScratchSt, count: 2, desc: "Array of two" }}\n')
    rows += (f'    - {{ register: acc_param, regType: {regType or EXTRA_REGISTERS["acc_param"]}, block: uvmRegsScale, '
             f'structure: uvmRegsScaleSt, desc: "Parameterizable structure" }}\n')
    return rows


def written_types():
    """Every added register and the type it is written with."""
    return {f'acc_{name}': name for name in NEW_TYPES} | EXTRA_REGISTERS


def make(project, target):
    env = dict(os.environ, NO_COLOR='1')
    cmd = ['make', '-j8', '-C', project, f'REPO_ROOT={project}', f'A2C_ROOT={base_dir}',
           f'A2C_PRJ_YAML={os.path.join(project, PRJ_YAML)}', target]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=600, env=env)


def copy_example(project, rows, edit=None):
    """Copy uvmRegs to project with the firmware header file map and the extra registers."""
    shutil.copytree(EXAMPLE, project, ignore=shutil.ignore_patterns('build', 'build_xrun', 'regr', '*.db', '.gen'))
    prj = os.path.join(project, PRJ_YAML)
    with open(prj) as f:
        text = f.read()
    anchor = 'fileGeneration:\n'
    assert text.count(anchor) == 1 and text.count('    root: ../..\n') == 1
    text = text.replace(anchor, anchor + FILE_MAP).replace('    root: ../..\n',
                                                         '    root: ../..\n    fwInc: $root/fw/include\n')
    with open(prj, 'w') as f:
        f.write(text)
    design = os.path.join(project, DESIGN_YAML)
    with open(design) as f:
        text = f.read()
    anchor = '\nmemories:\n'
    assert text.count(anchor) == 1
    text = text.replace(anchor, rows + anchor)
    if edit:
        text = edit(text)
    with open(design, 'w') as f:
        f.write(text)


def generate(project, rows):
    """Generate a fresh copy; returns {relative path: bytes} of every file but the database."""
    copy_example(project, rows)
    for target in ('db', 'newmodule', 'gen'):
        result = make(project, target)
        if result.returncode != 0:
            raise AssertionError(f"make {target} failed:\n{result.stdout}\n{result.stderr}")
    files = dict()
    for root, _, names in os.walk(project):
        for name in names:
            if name.endswith('.db'):
                continue
            path = os.path.join(root, name)
            with open(path, 'rb') as f:
                files[os.path.relpath(path, project)] = f.read()
    return files


def check_table():
    with open(os.path.join(base_dir, 'config', 'schema.yaml')) as f:
        schema = YAML(typ='safe').load(f)
    values = schema['registers']['regType']['_validate']['values']
    if sorted(values) != sorted(ACCESS_TYPES):
        return [f"config/schema.yaml accepts regType {sorted(values)}, but pysrc/regAccessTypes.py names "
                f"{sorted(ACCESS_TYPES)}; every accepted name needs a row that says how it is built and shown"]
    with open(os.path.join(base_dir, 'templates', 'doc', 'regspec', 'supplemental-ui', 'css', 'regspec.css')) as f:
        styled = set(re.findall(r'\.rs-acc-(\w+)\b', f.read()))
    unstyled = sorted(set(ACCESS_TYPES) - styled)
    if unstyled:
        return [f"regspec.css has no .rs-acc-<name> rule for {unstyled}; the register specification colors each "
                f"badge by its access type, so give each name a color"]
    return []


def check_database(db):
    errors = []
    rows = {row['register']: row for row in projectOpen(db).data['registers'].values()}
    for register, name in written_types().items():
        row = rows[register]
        if (row['accessType'], row['regType']) != (name, 'ext'):
            errors.append(f"register {register}: accessType {row['accessType']!r}, regType {row['regType']!r}; "
                          f"expected {name!r} and 'ext'")
    for name in ('offset', 'count', 'scratch', 'tab'):
        if rows[name]['accessType'] != rows[name]['regType']:
            errors.append(f"register {name}: accessType {rows[name]['accessType']!r} differs from regType "
                          f"{rows[name]['regType']!r}")
    return errors


def check_site(project, db, tmp):
    out = os.path.join(tmp, 'regspec')
    result = subprocess.run([sys.executable, os.path.join(base_dir, 'arch2code.py'), '--db', db, '-r',
                             '--regspec', '--regspecOut', out],
                            capture_output=True, text=True, timeout=300, cwd=project, env=dict(os.environ, NO_COLOR='1'))
    if result.returncode != 0:
        return [f"--regspec failed:\n{result.stdout}\n{result.stderr}"]
    pages = os.path.join(out, 'docs', 'modules', 'ROOT', 'pages')
    with open(os.path.join(pages, 'index.adoc')) as f:
        overview = f.read()
    with open(os.path.join(pages, 'register-index.adoc')) as f:
        index = f.read()
    with open(os.path.join(pages, 'blocks', 'uvmRegsStat.adoc')) as f:
        block = f.read()
    errors = []
    for name in NEW_TYPES:
        badge = f'<span class="rs-acc rs-acc-{name}">{name.upper()}</span>'
        note = ("Reads do not reach the owning block yet, so the clear or set on read does not happen; "
                "the block implements the rest as ext") if name in ('rc', 'rs', 'wrc', 'wrs') else \
            "The owning block implements it as ext until the generators support it natively"
        legend = f'<dt>{badge}</dt><dd>{ACCESS_TYPES[name].behavior}. {note}</dd>'
        if legend not in overview:
            errors.append(f"the legend has no row {legend!r}")
        if not re.search(rf'<code>acc_{name}</code></a></td><td class="rs-acc-col">{re.escape(badge)}</td>', index):
            errors.append(f"the register index does not show acc_{name} as {name.upper()}")
        if not re.search(rf'<code>acc_{name}</code></a></td><td class="rs-acc-col">{re.escape(badge)}</td>', block):
            errors.append(f"the uvmRegsStat register summary does not show acc_{name} as {name.upper()}")
    legendTypes = re.findall(r'<dt><span class="rs-acc rs-acc-\w+">(\w+)</span></dt>', overview)
    expected = ['RW', 'RO', 'EXT', 'MEM'] + [name.upper() for name in NEW_TYPES]
    if legendTypes != expected:
        errors.append(f"the legend lists {legendTypes}, expected the types uvmRegs uses: {expected}")
    if shutil.which('antora'):
        errors += antora_errors(out, 'uvmRegs with every access type')
    return errors


def check_generation(tmp):
    project = os.path.join(tmp, 'uvmRegs')
    authored = generate(project, register_rows(None))
    db = os.path.join(tmp, 'authored.db')
    shutil.copy(os.path.join(project, 'uvmRegs.db'), db)
    errors = check_database(db) + check_site(project, db, tmp)
    shutil.rmtree(project)
    asExt = generate(project, register_rows('ext'))
    yamlFiles = {PRJ_YAML, DESIGN_YAML}
    if authored.keys() != asExt.keys():
        errors.append(f"the file sets differ: only with the authored types {sorted(authored.keys() - asExt.keys())}, "
                      f"only with ext {sorted(asExt.keys() - authored.keys())}")
    differ = sorted(rel for rel in authored.keys() & asExt.keys() - yamlFiles if authored[rel] != asExt[rel])
    if differ:
        errors.append(f"generated files differ between the authored types and ext: {differ}")
    # The comparison proves something only if every generator wrote the registers.
    owners = {name: 'uvmRegsScale' if name == 'acc_param' else 'uvmRegsStat' for name in written_types()}
    for name, block in owners.items():
        for rel in (os.path.join('model', 'regAddresses.h'), os.path.join('uvm', 'uvmRegs_uvm_pkg.sv'),
                    os.path.join('model', f'{block}.cppm'), os.path.join('rtl', f'{block}_regs.sv')):
            if name.encode() not in authored.get(rel, b'').lower():
                errors.append(f"{rel} does not name register {name}")
    return errors, len(authored)


REJECTED = (
    ('an unknown regType',
     '    - { register: accBad, regType: w2c, block: uvmRegsStat, structure: uvmRegsScratchSt, desc: "Not a type" }\n',
     None, ['field regType, w2c is not in the allowed values: ']),
    ('a written accessType',
     '    - { register: accSet, regType: w1c, accessType: w1c, block: uvmRegsStat, structure: uvmRegsScratchSt, '
     'desc: "Sets accessType" }\n',
     None, ["register 'accSet' sets accessType. accessType is derived from regType and must not be written"]),
    ('a w1c register wider than the bus',
     '    - { register: accWide, regType: w1c, block: uvmRegsStat, structure: uvmRegsTabSt, desc: "Up to 40 bits" }\n',
     None, ["w1c register 'accWide' of block 'uvmRegsStat' can be up to 40 bits wide",
            "The generators build w1c registers as ext."]),
    ('a bad regAccess', '', lambda text: text.replace('regAccess: ro,', 'regAccess: rx,'),
     ['field regAccess, rx is not in the allowed values: true, false, rw, ro, wo']),
)


def check_rejected(tmp):
    errors = []
    for i, (label, rows, edit, expected) in enumerate(REJECTED):
        project = os.path.join(tmp, f'rejected{i}')
        copy_example(project, rows, edit)
        result = make(project, 'db')
        out = result.stdout + result.stderr
        if result.returncode == 0 or not all(text in out for text in expected):
            errors.append(f"make db with {label} returned {result.returncode}; expected an error with {expected}:\n{out}")
            continue
        if label == 'an unknown regType':
            listed = re.search(r'field regType, w2c is not in the allowed values: ([\w, ]+)', out).group(1)
            if sorted(listed.split(', ')) != sorted(ACCESS_TYPES):
                errors.append(f"the error lists {listed}, expected every name in {sorted(ACCESS_TYPES)}")
    return errors


def run_case(label, check, *args):
    try:
        result = check(*args)
    except AssertionError as exc:
        result = [str(exc)]
    errors = result[0] if isinstance(result, tuple) else result
    for error in errors:
        print(f"FAIL: {label}: {error}")
    if not errors:
        print(f"PASS: {label}" + (f" ({result[1]} files)" if isinstance(result, tuple) else ""))
    return not errors


def run_all_tests():
    tmp = tempfile.mkdtemp(prefix='a2c_access_types_')
    try:
        results = [
            run_case("the schema, pysrc/regAccessTypes.py and regspec.css name the same regType values", check_table),
            run_case("each new type keeps its name in accessType, is generated as ext and shows its name "
                     "on the register specification" + ("" if shutil.which('antora') else " (adoc source only)"),
                     check_generation, tmp),
            run_case("make db stops on an unknown regType, a written accessType and a w1c register wider than the "
                     "bus, naming the type as written", check_rejected, tmp),
        ]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0 if all(results) else 1


if __name__ == '__main__':
    sys.exit(run_all_tests())
