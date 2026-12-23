#!/usr/bin/env python3
"""Data contracts every shipped interface definition must satisfy.

Every rule here is a property of the interface library, which is
developer-authored, so they are checked here rather than on any execution path:
a malformed definition can only be introduced by editing the library, and this
suite catches it at that moment at zero cost per generator run. No rule needs to
see an interface that uses the definition, so none belongs in projectCreate.

Rule 1 - optional parameters are declared last.

An interface's parameters, struct- or type-typed alike, are spelled as
positional C++ template arguments. Some hand-written templates splice another
argument group into that list: a BFM inserts its whole Verilated bridge group,
a thunker inserts the other side of a cross-interface bind. The generator
produces those signatures by splitting the declared parameter list at its first
optional parameter (`sc_split_payload_params` in pysrc/intf_gen_utils.py),
which is only a split - and not a reorder of what the author declared - while
every optional parameter is declared after every required one.

Rule 2 - an isEval hdlparam evaluates a required struct parameter.

An `hdlparams:` entry with `isEval` supplies the width of a signal the interface
always declares, and the generator has no way to omit that signal. An optional
parameter may be left unbound by any interface, and an unbound parameter carries
no structure and therefore no width, so evaluating one is unusable no matter
which interface binds what. Requiring the referenced parameter to be a required
one removes the case entirely, statically.

The parameter must also be a `struct` parameter. When its payload is
parameterizable, the SystemC bridge spells the signal's width as the payload's
`S<Config>::_byteWidth` (`sc_hdl_bridge_type` in pysrc/intf_gen_utils.py), and
only a generated structure declares `_byteWidth`.

Rule 3 - every modport lists every declared signal.

The generator decides a blasted boundary port's direction by asking whether the
signal is in that modport's `inputs` group and calling it an output otherwise
(`sv_gen_modport_signal_blast` in pysrc/intf_gen_utils.py). A signal no group of
a modport mentions therefore still gets a direction, from that fallback rather
than from the definition, and on the modport where it should have been an input
the emitted wrapper declares an output and drives the assignment backwards.
Generation succeeds, so nothing but this rule reports it.

Rule 4 - an isEval hdlparam value has exactly one '.' separator.

The generator evaluates an isEval `value:` with each struct parameter name bound
to a receiver that measures that parameter's payload (`getIntfSignals` in
pysrc/processYaml.py), so the value must call one method on one parameter. Any
other shape aborts generation with a bare Python error naming neither the
interface nor its file.

Rule 5 - every parameter declares `datatype: struct` or `datatype: type`.

`struct` and `type` are the only parameter datatypes the generator recognises,
naming a payload bound to a `structures` row or a `types` row respectively
(`typeStruct` resolution in pysrc/processYaml.py). Unlike the other rules here,
this one is a schema `_validate: values:` constraint (config/schema.yaml), so a
project that misdeclares it never builds a database at all; there is nothing
left for a test over already-loaded `interface_defs` rows to find. It is
recorded here as a rule of the library anyway: the negative case below proves
the constraint still exists and reads as an interface-definition-authoring
error, not a bare schema failure.

Rule 6 - defaultWidth other than 1 is declared only on an optional parameter.

`defaultWidth` names the width the signals a parameter types fall back to when
the parameter is left unbound (`getIntfParamBindings` in pysrc/processYaml.py,
consumed by `sc_hdl_bridge_type` and the boundary blast in
pysrc/intf_gen_utils.py). A required parameter is always bound by every
declaring interface and so is never in that isNull state, so a `defaultWidth`
on one is never read and misleads a reader into thinking it matters.

Rule 7 - every signalType is bool, a parameter, an isEval hdlparam, or a type.

The SV boundary port and the simulator boundary pin take a signal's width from
its signalType (`sv_gen_modport_signal_blast` in pysrc/intf_gen_utils.py,
`getVlTopBoundaryPins` in pysrc/processYaml.py). Any other name is resolved by
`projectOpen.signalTypeWidth` as a type in the scope of the interface
definition, then `_a2csystem`. A literal SV spelling such as 'bit [7:0]' names
no type, so it carries no width.

Rule 8 - every isEval hdlparam types at least one signal.

The Verilated bridge takes one positional type per isEval hdlparam, and the
generator reads that type from the signal the hdlparam types
(`sc_gen_modport_signal_blast` in pysrc/intf_gen_utils.py). An isEval hdlparam
no signal names has no such row, so generation stops with a bare KeyError that
names neither the interface nor its file.

Rule 9 - backpressure is declared exactly when timing is elastic.

`timing: fixed` means the receiver reads each value in a set cycle and cannot
wait. Such an interface type has no handshake to stall, its channel class
ignores setTimed, and nothing reads a backpressure group, so a group there
misleads the reader. The block view reads `backpressure.default` of an elastic
interface type for every channel and port of that type (`_channelBackpressure`
in pysrc/processYaml.py), so an elastic definition without the group stops
generation with a bare TypeError at the first channel or port of that type,
and the error names neither the interface nor its file.
The schema makes `timing` required and both group fields required when the
group is present. The pairing is the part it cannot express.

Rule 10 - an addressBus definition names its SV register-bus front end.

The generated router and register handler RTL take every protocol signal from
the module `svRegBusFrontEnd:` names under templates/systemVerilog/regBus/
(`sv_reg_bus_front_end` in pysrc/intf_gen_utils.py). An addressBus definition
without one stops generation with a bare import error at the first router or
handler, naming neither the interface nor its file. Any other definition is
never a register bus, so a front end there misleads the reader.

Interface definition files are discovered by walking the interface trees, so a
newly authored interface is validated without anyone adding it to a list.
"""

import importlib.util
import inspect
import os
import shutil
import subprocess
import sys
import tempfile

import yaml as _pyyaml


test_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.dirname(test_dir)
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

from pysrc.processYaml import projectOpen
import pysrc.yamlReadCache as yamlReadCache
from _tmp_helpers import remove_tree
from test_boundary_signals import BYTE_MASK_ARCH


# The shipped interface libraries. `pro` is a separate repository and is absent
# from a base-only checkout, so it is validated when present.
INTERFACE_ROOTS = (
    os.path.join(base_dir, 'interfaces'),
    os.path.join(os.path.dirname(base_dir), 'pro', 'interfaces'),
)


# A fixture project outside builder/base merges the pro project config, so its
# database carries every interface definition both libraries ship as system
# files. A project inside builder/base is deliberately base-only (see
# processYaml.mergeProjectConfig), which would leave the pro interfaces
# unvalidated.
ARCH_YAML = """blocks:
  top: {desc: "Top block"}

instances:
  uTop: {container: top, instanceType: top}
"""

# A definition that breaks the rule: the required struct parameter p_b is
# declared after the optional p_opt.
BAD_ARCH_YAML = """interface_defs:
  bad_order:
    timing: elastic
    backpressure: {default: true, overridable: false}
    parameters:
      p_a: {datatype: struct}
      p_opt: {datatype: struct, optional: true}
      p_b: {datatype: struct}
    signals:
      valid: bool
      ready: bool
      sig_a: p_a
    modports:
      src:
        inputs: ['ready']
        outputs: ['valid', 'sig_a']
      dst:
        inputs: ['valid', 'sig_a']
        outputs: ['ready']
    sc_channel:
      type: 'bad_order'
      multicycle_types: []

""" + ARCH_YAML

# A definition that breaks the hdlparam rule: the isEval hdlparam p_ustrb
# evaluates p_u, which is declared optional and so may be left unbound.
BAD_HDLPARAM_ARCH_YAML = """interface_defs:
  bad_hdlparam:
    timing: elastic
    backpressure: {default: true, overridable: false}
    parameters:
      p_a: {datatype: struct}
      p_u: {datatype: struct, optional: true}
    hdlparams:
      p_ustrb: {isEval: True, datatype: integer, value: 'p_u.to_bytes()'}
    signals:
      valid: bool
      ready: bool
      sig_a: p_a
      sig_ustrb: p_ustrb
    modports:
      src:
        inputs: ['ready']
        outputs: ['valid', 'sig_a', 'sig_ustrb']
      dst:
        inputs: ['valid', 'sig_a', 'sig_ustrb']
        outputs: ['ready']
    sc_channel:
      type: 'bad_hdlparam'
      multicycle_types: []

""" + ARCH_YAML

# A definition that breaks the hdlparam rule the other way: the isEval
# hdlparam reads a required parameter, but a type-typed one, which has no
# _byteWidth for the SystemC bridge to name.
BAD_TYPE_HDLPARAM_ARCH_YAML = (BAD_HDLPARAM_ARCH_YAML
    .replace('bad_hdlparam', 'bad_type_hdlparam')
    .replace("p_a: {datatype: struct}\n      p_u: {datatype: struct, optional: true}",
             "p_a: {datatype: struct}\n      p_t: {datatype: type}")
    .replace("p_ustrb: {isEval: True, datatype: integer, value: 'p_u.to_bytes()'}",
             "p_tstrb: {isEval: True, datatype: integer, value: 'p_t.to_bytes()'}")
    .replace('sig_ustrb: p_ustrb', 'sig_t: p_t\n      sig_tstrb: p_tstrb')
    .replace("outputs: ['valid', 'sig_a', 'sig_ustrb']", "outputs: ['valid', 'sig_a', 'sig_t', 'sig_tstrb']")
    .replace("inputs: ['valid', 'sig_a', 'sig_ustrb']", "inputs: ['valid', 'sig_a', 'sig_t', 'sig_tstrb']"))

# A definition that breaks the modport rule: sig_a is declared, but modport dst
# lists it in neither group, so its direction comes from the generator's
# output fallback instead of from the definition.
BAD_MODPORT_ARCH_YAML = """interface_defs:
  bad_modport:
    timing: elastic
    backpressure: {default: true, overridable: false}
    parameters:
      p_a: {datatype: struct}
    signals:
      valid: bool
      ready: bool
      sig_a: p_a
    modports:
      src:
        inputs: ['ready']
        outputs: ['valid', 'sig_a']
      dst:
        inputs: ['valid']
        outputs: ['ready']
    sc_channel:
      type: 'bad_modport'
      multicycle_types: []

""" + ARCH_YAML

# A definition that breaks the hdlparam value rule: the isEval value names a
# parameter but calls no method on it, so it carries no '.'.
BAD_HDLPARAM_VALUE_ARCH_YAML = """interface_defs:
  bad_hdlparam_value:
    timing: elastic
    backpressure: {default: true, overridable: false}
    parameters:
      p_a: {datatype: struct}
    hdlparams:
      p_astrb: {isEval: True, datatype: integer, value: 'p_a'}
    signals:
      valid: bool
      ready: bool
      sig_a: p_a
      sig_astrb: p_astrb
    modports:
      src:
        inputs: ['ready']
        outputs: ['valid', 'sig_a', 'sig_astrb']
      dst:
        inputs: ['valid', 'sig_a', 'sig_astrb']
        outputs: ['ready']
    sc_channel:
      type: 'bad_hdlparam_value'
      multicycle_types: []

""" + ARCH_YAML

# A definition that breaks the datatype rule: p_b is misspelled as a non-struct
# datatype, so it is dropped from the payload bindings entirely.
BAD_DATATYPE_ARCH_YAML = """interface_defs:
  bad_datatype:
    timing: elastic
    backpressure: {default: true, overridable: false}
    parameters:
      p_a: {datatype: struct}
      p_b: {datatype: strcut}
    signals:
      valid: bool
      ready: bool
      sig_a: p_a
      sig_b: p_b
    modports:
      src:
        inputs: ['ready']
        outputs: ['valid', 'sig_a', 'sig_b']
      dst:
        inputs: ['valid', 'sig_a', 'sig_b']
        outputs: ['ready']
    sc_channel:
      type: 'bad_datatype'
      multicycle_types: []

""" + ARCH_YAML

# A definition that breaks the defaultWidth rule: p_a is a required parameter
# but declares a defaultWidth other than 1, which the generator never reads
# because a required parameter is never isNull.
BAD_DEFAULT_WIDTH_ARCH_YAML = """interface_defs:
  bad_default_width:
    timing: elastic
    backpressure: {default: true, overridable: false}
    parameters:
      p_a: {datatype: struct, defaultWidth: 4}
    signals:
      valid: bool
      ready: bool
      sig_a: p_a
    modports:
      src:
        inputs: ['ready']
        outputs: ['valid', 'sig_a']
      dst:
        inputs: ['valid', 'sig_a']
        outputs: ['ready']
    sc_channel:
      type: 'bad_default_width'
      multicycle_types: []

""" + ARCH_YAML

# A definition that breaks both presentWhenBound rules: the required p_a sets
# it, and the optional p_b follows the presentWhenBound p_c. It also sets
# defaultType on the struct parameter p_c, which only a type parameter spells.
BAD_PRESENT_WHEN_BOUND_ARCH_YAML = """interface_defs:
  bad_present:
    timing: elastic
    backpressure: {default: true, overridable: false}
    parameters:
      p_a: {datatype: struct, presentWhenBound: true}
      p_c: {datatype: struct, optional: true, presentWhenBound: true, defaultType: someT}
      p_b: {datatype: struct, optional: true}
    signals:
      valid: bool
      ready: bool
      sig_a: p_a
      sig_b: p_b
      sig_c: p_c
    modports:
      src:
        inputs: ['ready']
        outputs: ['valid', 'sig_a', 'sig_b', 'sig_c']
      dst:
        inputs: ['valid', 'sig_a', 'sig_b', 'sig_c']
        outputs: ['ready']
    sc_channel:
      type: 'bad_present'
      multicycle_types: []

""" + ARCH_YAML

# A definition that breaks the signalType rule: sig_w is spelled as a literal SV
# type, which names no type and so carries no width.
BAD_SIGNAL_TYPE_ARCH_YAML = """interface_defs:
  bad_signal_type:
    timing: elastic
    backpressure: {default: true, overridable: false}
    parameters:
      p_a: {datatype: struct}
    signals:
      valid: bool
      sig_a: p_a
      sig_w: 'bit [1:0]'
    modports:
      src:
        inputs: []
        outputs: ['valid', 'sig_a', 'sig_w']
      dst:
        inputs: ['valid', 'sig_a', 'sig_w']
        outputs: []
    sc_channel:
      type: 'bad_signal_type'
      multicycle_types: []

""" + ARCH_YAML

# A definition that breaks the hdlparam usage rule: p_astrb is an isEval
# hdlparam, but no signal names it as its signalType.
BAD_UNUSED_HDLPARAM_ARCH_YAML = """interface_defs:
  bad_unused_hdlparam:
    timing: elastic
    backpressure: {default: true, overridable: false}
    parameters:
      p_a: {datatype: struct}
    hdlparams:
      p_astrb: {isEval: True, datatype: integer, value: 'p_a.to_bytes()'}
    signals:
      valid: bool
      ready: bool
      sig_a: p_a
    modports:
      src:
        inputs: ['ready']
        outputs: ['valid', 'sig_a']
      dst:
        inputs: ['valid', 'sig_a']
        outputs: ['ready']
    sc_channel:
      type: 'bad_unused_hdlparam'
      multicycle_types: []

""" + ARCH_YAML

# A fixed-timing definition that declares a backpressure group.
BAD_FIXED_BACKPRESSURE_ARCH_YAML = """interface_defs:
  bad_fixed_backpressure:
    timing: fixed
    backpressure: {default: true, overridable: false}
    parameters:
      p_a: {datatype: struct}
    signals:
      sig_a: p_a
    modports:
      src:
        inputs: []
        outputs: ['sig_a']
      dst:
        inputs: ['sig_a']
        outputs: []
    sc_channel:
      type: 'bad_fixed_backpressure'
      multicycle_types: []

""" + ARCH_YAML

# An elastic definition with no backpressure group.
BAD_ELASTIC_NO_BACKPRESSURE_ARCH_YAML = (BAD_FIXED_BACKPRESSURE_ARCH_YAML
    .replace('bad_fixed_backpressure', 'bad_elastic_no_backpressure')
    .replace('    timing: fixed\n    backpressure: {default: true, overridable: false}\n',
             '    timing: elastic\n'))

# A register bus whose front end does not exist.
BAD_REG_BUS_FRONT_END_ARCH_YAML = (BAD_FIXED_BACKPRESSURE_ARCH_YAML
    .replace('bad_fixed_backpressure', 'bad_reg_bus_front_end')
    .replace('    backpressure: {default: true, overridable: false}\n',
             '    addressBus: true\n    svRegBusFrontEnd: no_such_front_end\n'))

# A definition with no timing at all, which the schema rejects.
BAD_NO_TIMING_ARCH_YAML = (BAD_FIXED_BACKPRESSURE_ARCH_YAML
    .replace('bad_fixed_backpressure', 'bad_no_timing')
    .replace('    timing: fixed\n    backpressure: {default: true, overridable: false}\n', ''))

PROJECT_YAML = """projectName: {name}
yamlFormat: 2
topInstance: uTop

dirs:
  root: ..

projectFiles:
  - arch.yaml
"""


FAILURES = []


def check(condition, message):
    if condition:
        print(f"  PASS: {message}")
    else:
        print(f"  FAIL: {message}")
        FAILURES.append(message)


def discover_interface_defs():
    """Map interface_type -> defining YAML file, walking the interface trees.

    Discovery rather than a list: an interface authored tomorrow is validated
    without this file being edited.
    """
    found = {}
    for root in INTERFACE_ROOTS:
        if not os.path.isdir(root):
            continue
        for dirpath, _dirs, files in os.walk(root):
            for name in sorted(files):
                if not name.endswith('.yaml'):
                    continue
                path = os.path.join(dirpath, name)
                doc = _pyyaml.load(yamlReadCache.read(path),
                                   Loader=_pyyaml.CSafeLoader) or {}
                for interfaceType in (doc.get('interface_defs') or {}):
                    found[interfaceType] = path
    return found


def build_database(archText, name):
    """Build a fixture database outside builder/base. Returns (db, tmpdir)."""
    tmpdir = tempfile.mkdtemp(prefix='intf_def_contract_')
    try:
        projDir = os.path.join(tmpdir, 'proj')
        os.makedirs(projDir)
        with open(os.path.join(projDir, 'arch.yaml'), 'w') as f:
            f.write(archText)
        projectPath = os.path.join(projDir, f'{name}Project.yaml')
        with open(projectPath, 'w') as f:
            f.write(PROJECT_YAML.format(name=name))
        dbPath = os.path.join(tmpdir, f'{name}.db')
        env = os.environ.copy()
        env['NO_COLOR'] = '1'
        result = subprocess.run(
            [sys.executable, os.path.join(base_dir, 'arch2code.py'),
             '--yaml', projectPath, '--db', dbPath],
            capture_output=True, text=True, timeout=300, cwd=base_dir, env=env)
        if result.returncode != 0:
            raise RuntimeError(f"failed to build fixture database:\n"
                               f"STDOUT: {result.stdout}\nSTDERR: {result.stderr}")
        return dbPath, tmpdir
    except BaseException:
        remove_tree(tmpdir)
        raise


def order_error(sourceFile, interfaceType, requiredParam, optionalParam):
    """The message an author sees. It has to be enough on its own.

    It names the file to edit, the parameter that is misplaced, the parameter it
    must move ahead of, and why the order is load bearing.
    """
    return (
        f"{sourceFile}: interface_defs '{interfaceType}' declares required "
        f"parameter '{requiredParam}' after optional parameter "
        f"'{optionalParam}'. Every optional parameter must be declared "
        f"last, after every required one. An interface's parameters are "
        f"emitted as positional C++ template arguments, and the generator builds "
        f"the BFM and thunker signatures by splitting that list at its first "
        f"optional parameter, so a required parameter declared after an optional "
        f"one is emitted in the optional group and lands in the wrong argument "
        f"position. Move '{requiredParam}' ahead of '{optionalParam}' in "
        f"{sourceFile}.")


def hdlparam_error(sourceFile, interfaceType, hdlparam, value, reason):
    """The message an author sees. It has to be enough on its own.

    It names the file to edit, the hdlparam, the parameter it evaluates and why
    that parameter cannot be the one it names.
    """
    return (
        f"{sourceFile}: interface_defs '{interfaceType}' hdlparam '{hdlparam}' "
        f"evaluates '{value}', which {reason}. An isEval hdlparam supplies the "
        f"width of a signal the interface always declares, and there is no way "
        f"to omit that signal, so the parameter it evaluates must always be "
        f"bound: it must be a required struct parameter. Fix the hdlparam, or "
        f"the parameter it names, in {sourceFile}.")


def modport_error(sourceFile, interfaceType, modport, signal):
    """The message an author sees. It has to be enough on its own.

    It names the file to edit, the modport that is short a signal, the signal it
    omits, and what the generator does with a signal no group mentions.
    """
    return (
        f"{sourceFile}: interface_defs '{interfaceType}' declares signal "
        f"'{signal}', which modport '{modport}' lists in neither its inputs nor "
        f"its outputs group. Every modport must list every declared signal in "
        f"one of its groups. The generator gives a blasted boundary port its "
        f"direction by asking whether the signal is in that modport's inputs "
        f"group and calling it an output otherwise, so a signal no group "
        f"mentions is emitted as an output of every modport, and on the modport "
        f"where it should have been an input the wrapper declares an output and "
        f"drives the assignment backwards. Add '{signal}' to modport "
        f"'{modport}' in {sourceFile}.")


def hdlparam_value_error(sourceFile, interfaceType, hdlparam, value, separators):
    """The message an author sees. It has to be enough on its own.

    It names the file to edit, the hdlparam, the value that cannot be read, and
    the shape the generator requires of it.
    """
    return (
        f"{sourceFile}: interface_defs '{interfaceType}' hdlparam '{hdlparam}' "
        f"has isEval value '{value}', which has {separators} '.' separator(s). "
        f"An isEval value must be spelled '<struct parameter>.<expression>', "
        f"with exactly one separator: the generator evaluates it with the "
        f"parameter bound to a receiver that measures its payload, so it must "
        f"call one method on one parameter, and any other shape aborts "
        f"generation with a bare Python error that names neither this "
        f"interface nor this file. Fix the value of '{hdlparam}' in "
        f"{sourceFile}.")


def default_width_error(sourceFile, interfaceType, param, defaultWidth):
    """The message an author sees. It has to be enough on its own.

    It names the file to edit, the parameter, the defaultWidth it declares, and
    why a required parameter never reaches the code that reads it.
    """
    return (
        f"{sourceFile}: interface_defs '{interfaceType}' required struct "
        f"parameter '{param}' declares defaultWidth: {defaultWidth}. "
        f"defaultWidth names the width a parameter's signals fall back to when "
        f"the parameter is left unbound, and a required parameter is bound by "
        f"every declaring interface, so it is never in that state and the "
        f"generator never reads its defaultWidth. Remove defaultWidth from "
        f"'{param}', or declare it optional, in {sourceFile}.")


def present_when_bound_error(sourceFile, interfaceType, param, reason):
    """The message an author sees for a presentWhenBound or defaultType
    misdeclaration. It names the file, the interface, the parameter and the
    rule, with the reason the generator needs it."""
    return (
        f"{sourceFile}: interface_defs '{interfaceType}' parameter '{param}' "
        f"{reason} Fix '{param}' in {sourceFile}.")


def check_present_when_bound(interfaceDefs, sourceFiles):
    """presentWhenBound and defaultType errors for every interface definition
    in sourceFiles. A presentWhenBound parameter is optional and declared after
    every other parameter, because the C++ templates take it, and its
    Verilated bridge type, after all other arguments, so a trailing unbound
    one is left out with nothing shifting. defaultType names the C++ type a
    two-argument `type` slot is spelled with, so only an optional `type`
    parameter declares it."""
    errors = []
    for row in interfaceDefs.values():
        interfaceType = row['interface_type']
        if interfaceType not in sourceFiles:
            continue
        presentSeen = None
        for param, paramInfo in (row['parameters'] or {}).items():
            if paramInfo['presentWhenBound']:
                if not paramInfo['optional']:
                    errors.append(present_when_bound_error(
                        sourceFiles[interfaceType], interfaceType, param,
                        "declares presentWhenBound: true but is required; a "
                        "required parameter is always bound, so its signals "
                        "are always present."))
                presentSeen = presentSeen or param
            elif presentSeen is not None:
                errors.append(present_when_bound_error(
                    sourceFiles[interfaceType], interfaceType, param,
                    f"is declared after the presentWhenBound parameter "
                    f"'{presentSeen}'; the C++ templates take presentWhenBound "
                    f"parameters after every other argument, so they are "
                    f"declared last."))
            if paramInfo['defaultType'] and not (paramInfo['optional'] and paramInfo['datatype'] == 'type'):
                errors.append(present_when_bound_error(
                    sourceFiles[interfaceType], interfaceType, param,
                    f"declares defaultType: {paramInfo['defaultType']}; only an "
                    f"optional 'type' parameter is spelled as a (type, width) "
                    f"pair when unbound, so no other parameter reads it."))
    return errors


def signal_type_error(sourceFile, interfaceType, signal, signalType):
    """The message an author sees. It has to be enough on its own.

    It names the file to edit, the signal, its signalType, and where the
    generator looks for that signal's width.
    """
    return (
        f"{sourceFile}: interface_defs '{interfaceType}' signal '{signal}' has "
        f"signalType '{signalType}', which is not bool, a declared parameter, "
        f"an isEval hdlparam, or a type visible from the definition's file or "
        f"the system files. The generator sizes the SV boundary port and the "
        f"simulator boundary pin from that type's width, so a literal SV "
        f"spelling such as 'bit [7:0]' carries no width. Declare a type "
        f"with the width and name it as the signalType in {sourceFile}.")


def unused_hdlparam_error(sourceFile, interfaceType, hdlparam):
    """The message an author sees. It has to be enough on its own.

    It names the file to edit, the hdlparam, and why the generator needs a
    signal typed by it.
    """
    return (
        f"{sourceFile}: interface_defs '{interfaceType}' isEval hdlparam "
        f"'{hdlparam}' types no signal. The Verilated bridge takes one type per "
        f"isEval hdlparam and reads it from the signal that hdlparam types, so "
        f"generation stops with a bare KeyError. Name '{hdlparam}' as the "
        f"signalType of the signal it sizes, or remove it, in {sourceFile}.")


def timing_backpressure_error(sourceFile, interfaceType, timing):
    """The message an author sees. It has to be enough on its own.

    It names the file to edit, the timing the definition declares, and why the
    backpressure group must match it.
    """
    if timing == 'fixed':
        return (
            f"{sourceFile}: interface_defs '{interfaceType}' has timing: fixed "
            f"and declares backpressure:. A fixed-timing interface has no "
            f"handshake to stall, so the generator never reads the group and a "
            f"reader would take it to mean the consumer can stall the producer. "
            f"Remove backpressure: from '{interfaceType}', or declare it "
            f"timing: elastic, in {sourceFile}.")
    return (
        f"{sourceFile}: interface_defs '{interfaceType}' has timing: elastic "
        f"and declares no backpressure:. A port that sets no override takes the "
        f"definition's backpressure default, so generation stops with a bare "
        f"TypeError that names neither this interface nor this file. Add "
        f"backpressure: {{ default: <bool>, overridable: <bool> }} to "
        f"'{interfaceType}' in {sourceFile}.")


def check_timing_backpressure(interfaceDefs, sourceFiles):
    """timing/backpressure pairing errors for every definition in sourceFiles."""
    errors = []
    for row in interfaceDefs.values():
        interfaceType = row['interface_type']
        if interfaceType not in sourceFiles:
            continue
        if (row['backpressure'] is not None) != (row['timing'] == 'elastic'):
            errors.append(timing_backpressure_error(sourceFiles[interfaceType],
                                                    interfaceType, row['timing']))
    return errors


def reg_bus_front_end_error(sourceFile, interfaceType, addressBus, frontEnd):
    """The message an author sees. It has to be enough on its own."""
    if not addressBus:
        return (
            f"{sourceFile}: interface_defs '{interfaceType}' sets "
            f"svRegBusFrontEnd: {frontEnd} but not addressBus: true. Only a "
            f"register bus has a front end. Remove svRegBusFrontEnd: from "
            f"'{interfaceType}', or mark it addressBus: true, in {sourceFile}.")
    return (
        f"{sourceFile}: interface_defs '{interfaceType}' has addressBus: true "
        f"and svRegBusFrontEnd: '{frontEnd}', which names no module under "
        f"templates/systemVerilog/regBus/. The generated router and register "
        f"handler RTL take every protocol signal from that module, so "
        f"generation stops at the first one. Write the front end, as "
        f"templates/systemVerilog/regBus/apb.py does for apb, and name it in "
        f"'{interfaceType}' in {sourceFile}.")


def check_reg_bus_front_end(interfaceDefs, sourceFiles):
    """svRegBusFrontEnd errors for every definition in sourceFiles."""
    errors = []
    for row in interfaceDefs.values():
        interfaceType = row['interface_type']
        if interfaceType not in sourceFiles:
            continue
        frontEnd = row['svRegBusFrontEnd']
        if row['addressBus']:
            ok = bool(frontEnd) and importlib.util.find_spec(
                f"templates.systemVerilog.regBus.{frontEnd}") is not None
        else:
            ok = not frontEnd
        if not ok:
            errors.append(reg_bus_front_end_error(sourceFiles[interfaceType], interfaceType,
                                                  row['addressBus'], frontEnd))
    return errors


def check_hdlparam_usage(interfaceDefs, sourceFiles):
    """Unused isEval hdlparam errors for every definition in sourceFiles."""
    errors = []
    for row in interfaceDefs.values():
        interfaceType = row['interface_type']
        if interfaceType not in sourceFiles:
            continue
        typed = {signalInfo['signalType'] for signalInfo in row['signals'].values()}
        for hdlparam, hdlparamInfo in (row['hdlparams'] or {}).items():
            if hdlparamInfo['isEval'] and hdlparam not in typed:
                errors.append(unused_hdlparam_error(sourceFiles[interfaceType],
                                                    interfaceType, hdlparam))
    return errors


def check_signal_types(proj, sourceFiles):
    """signalType errors for every interface definition in sourceFiles.

    Names the width helpers do not cover are resolved through the generator's
    own projectOpen.signalTypeWidth.
    """
    errors = []
    for row in proj.data['interface_defs'].values():
        interfaceType = row['interface_type']
        if interfaceType not in sourceFiles:
            continue
        named = set(row['parameters'] or {})
        named |= {h for h, info in (row['hdlparams'] or {}).items() if info['isEval']}
        for signal, signalInfo in row['signals'].items():
            signalType = signalInfo['signalType']
            if signalType == 'bool' or signalType in named:
                continue
            try:
                proj.signalTypeWidth(row, signalType)
            except KeyError:
                errors.append(signal_type_error(sourceFiles[interfaceType],
                                                interfaceType, signal, signalType))
    return errors


def check_modport_coverage(interfaceDefs, sourceFiles):
    """Modport coverage errors for every interface definition in sourceFiles.

    Modport groups are read as the generator reads them, through
    `modports -> modportGroups -> groups`, so a group named anything other than
    inputs/outputs still covers the signals it lists. A group declared as an
    empty list carries no `groups` rows at all, which the generator spells the
    same way (`... or {}` in `sv_gen_modport_signal_blast`).
    """
    errors = []
    for row in interfaceDefs.values():
        interfaceType = row['interface_type']
        if interfaceType not in sourceFiles:
            continue
        for modport, modportInfo in row['modports'].items():
            covered = set()
            for groupInfo in modportInfo['modportGroups'].values():
                covered.update(groupInfo['groups'] or {})
            for signal in row['signals']:
                if signal in covered:
                    continue
                errors.append(modport_error(sourceFiles[interfaceType],
                                            interfaceType, modport, signal))
    return errors


def check_hdlparam_values(interfaceDefs, sourceFiles):
    """isEval hdlparam value shape errors for every definition in sourceFiles.

    Only an isEval value is evaluated by the generator, so only an isEval value
    has to carry the separator.
    """
    errors = []
    for row in interfaceDefs.values():
        interfaceType = row['interface_type']
        if interfaceType not in sourceFiles:
            continue
        for hdlparam, hdlparamInfo in (row['hdlparams'] or {}).items():
            if not hdlparamInfo['isEval']:
                continue
            value = hdlparamInfo['value']
            separators = value.count('.')
            if separators == 1:
                continue
            errors.append(hdlparam_value_error(sourceFiles[interfaceType],
                                               interfaceType, hdlparam, value,
                                               separators))
    return errors


def check_default_widths(interfaceDefs, sourceFiles):
    """defaultWidth errors for every interface definition in sourceFiles."""
    errors = []
    for row in interfaceDefs.values():
        interfaceType = row['interface_type']
        if interfaceType not in sourceFiles:
            continue
        for param, paramInfo in (row['parameters'] or {}).items():
            if paramInfo['optional']:
                continue
            defaultWidth = int(paramInfo['defaultWidth'])
            if defaultWidth == 1:
                continue
            errors.append(default_width_error(sourceFiles[interfaceType],
                                               interfaceType, param,
                                               defaultWidth))
    return errors


def check_hdlparam_parameters(interfaceDefs, sourceFiles):
    """isEval hdlparam errors for every interface definition in sourceFiles.

    An hdlparam `value:` is a small expression whose leading token names the
    struct parameter it reads; it is read here exactly as the generator reads it
    in `pysrc/intf_gen_utils.py`.
    """
    errors = []
    for row in interfaceDefs.values():
        interfaceType = row['interface_type']
        if interfaceType not in sourceFiles:
            continue
        parameters = row['parameters'] or {}
        for hdlparam, hdlparamInfo in (row['hdlparams'] or {}).items():
            if not hdlparamInfo['isEval']:
                continue
            value = hdlparamInfo['value']
            referenced = value.split('.')[0]
            paramInfo = parameters.get(referenced)
            if paramInfo is None:
                reason = (f"names '{referenced}', which is not a parameter of "
                          f"that interface")
            elif paramInfo['datatype'] != 'struct':
                reason = (f"names '{referenced}', a '{paramInfo['datatype']}' "
                          f"parameter; the SystemC bridge sizes the signal as "
                          f"the payload's S<Config>::_byteWidth, which only a "
                          f"struct declares")
            elif paramInfo['optional']:
                reason = (f"names struct parameter '{referenced}', which is "
                          f"declared optional and so may be left unbound")
            else:
                continue
            errors.append(hdlparam_error(sourceFiles[interfaceType],
                                         interfaceType, hdlparam, value, reason))
    return errors


def check_parameter_order(interfaceDefs, sourceFiles):
    """Order errors for every interface definition in sourceFiles.

    interfaceDefs is the schema-loaded `interface_defs` data, so parameters are
    read as rows through the same contract the generator reads (declaration
    order, `datatype`, `optional`) rather than by re-reading the YAML text.
    """
    errors = []
    for row in interfaceDefs.values():
        interfaceType = row['interface_type']
        if interfaceType not in sourceFiles:
            continue
        optionalSeen = None
        for param, paramInfo in (row['parameters'] or {}).items():
            if paramInfo['optional']:
                if optionalSeen is None:
                    optionalSeen = param
            elif optionalSeen is not None:
                errors.append(order_error(sourceFiles[interfaceType],
                                          interfaceType, param, optionalSeen))
    return errors


def test_shipped_interface_defs(proj, sourceFiles):
    interfaceDefs = proj.data['interface_defs']
    print("\n[library] every shipped interface definition is discovered and loaded")
    check(bool(sourceFiles), "interface definition files are discovered on disk")

    loaded = {row['interface_type'] for row in interfaceDefs.values()}
    missing = sorted(set(sourceFiles) - loaded)
    check(not missing,
          "every discovered interface definition is loaded and therefore "
          f"validated (not loaded: {missing})")
    print(f"  validated {len(sourceFiles)} interface definition(s): "
          f"{', '.join(sorted(sourceFiles))}")

    print("\n[order] optional struct parameters are declared last")
    errors = check_parameter_order(interfaceDefs, sourceFiles)
    for error in errors:
        print(f"  {error}")
    check(not errors,
          "no shipped interface declares a required struct parameter after an "
          "optional one")

    print("\n[hdlparam] every isEval hdlparam evaluates a required struct parameter")
    errors = check_hdlparam_parameters(interfaceDefs, sourceFiles)
    for error in errors:
        print(f"  {error}")
    check(not errors,
          "no shipped interface has an isEval hdlparam evaluating a parameter "
          "that may be left unbound")

    print("\n[modport] every modport lists every declared signal")
    errors = check_modport_coverage(interfaceDefs, sourceFiles)
    for error in errors:
        print(f"  {error}")
    check(not errors,
          "no shipped interface leaves a declared signal out of one of its "
          "modports")

    print("\n[hdlparam] every isEval hdlparam value has exactly one separator")
    errors = check_hdlparam_values(interfaceDefs, sourceFiles)
    for error in errors:
        print(f"  {error}")
    check(not errors,
          "no shipped interface has an isEval hdlparam value the generator "
          "cannot evaluate")

    print("\n[defaultWidth] defaultWidth other than 1 is declared only on an "
          "optional parameter")
    errors = check_default_widths(interfaceDefs, sourceFiles)
    for error in errors:
        print(f"  {error}")
    check(not errors,
          "no shipped interface declares a non-default defaultWidth on a "
          "required parameter")

    print("\n[presentWhenBound] presentWhenBound parameters are optional and "
          "last; defaultType only on an optional type parameter")
    errors = check_present_when_bound(interfaceDefs, sourceFiles)
    for error in errors:
        print(f"  {error}")
    check(not errors,
          "every shipped presentWhenBound parameter is optional and declared "
          "last, and every defaultType is on an optional type parameter")

    print("\n[signalType] every signalType is bool, a parameter, an isEval "
          "hdlparam, or a type in scope")
    errors = check_signal_types(proj, sourceFiles)
    for error in errors:
        print(f"  {error}")
    check(not errors,
          "every shipped interface signal names a width the generator can "
          "resolve")

    print("\n[hdlparam] every isEval hdlparam types at least one signal")
    errors = check_hdlparam_usage(interfaceDefs, sourceFiles)
    for error in errors:
        print(f"  {error}")
    check(not errors,
          "every shipped isEval hdlparam types a signal of its interface")

    print("\n[timing] backpressure is declared exactly when timing is elastic")
    errors = check_timing_backpressure(interfaceDefs, sourceFiles)
    for error in errors:
        print(f"  {error}")
    check(not errors,
          "every shipped interface declares backpressure exactly when its "
          "timing is elastic")

    print("\n[regBus] an addressBus definition names its SV register-bus front end")
    errors = check_reg_bus_front_end(interfaceDefs, sourceFiles)
    for error in errors:
        print(f"  {error}")
    check(not errors,
          "every shipped addressBus interface names a front end that exists, "
          "and no other interface names one")


def test_misdeclared_interface_is_reported():
    """The check fires, and its message stands on its own."""
    print("\n[negative] a required parameter after an optional one is reported")
    try:
        dbPath, tmpdir = build_database(BAD_ARCH_YAML, 'badOrder')
    except RuntimeError as exc:
        check(False, f"mis-declared fixture must build a database: {exc}")
        return
    try:
        proj = projectOpen(dbPath)
        archPath = os.path.join(tmpdir, 'proj', 'arch.yaml')
        errors = check_parameter_order(proj.data['interface_defs'],
                                       {'bad_order': archPath})
        for error in errors:
            print(f"  {error}")
        if len(errors) != 1:
            check(False, f"exactly one order error is reported, got {len(errors)}")
            return
        message = errors[0]
        check(archPath in message, "the message names the file to edit")
        check("'bad_order'" in message, "the message names the interface")
        check("'p_b'" in message, "the message names the misplaced required parameter")
        check("'p_opt'" in message,
              "the message names the optional parameter it must move ahead of")
    finally:
        remove_tree(tmpdir)


def test_hdlparam_on_optional_is_reported():
    """The check fires, and its message stands on its own."""
    print("\n[negative] an isEval hdlparam on an optional parameter is reported")
    try:
        dbPath, tmpdir = build_database(BAD_HDLPARAM_ARCH_YAML, 'badHdlparam')
    except RuntimeError as exc:
        check(False, f"mis-declared fixture must build a database: {exc}")
        return
    try:
        proj = projectOpen(dbPath)
        archPath = os.path.join(tmpdir, 'proj', 'arch.yaml')
        errors = check_hdlparam_parameters(proj.data['interface_defs'],
                                           {'bad_hdlparam': archPath})
        for error in errors:
            print(f"  {error}")
        if len(errors) != 1:
            check(False, f"exactly one hdlparam error is reported, got {len(errors)}")
            return
        message = errors[0]
        check(archPath in message, "the message names the file to edit")
        check("'bad_hdlparam'" in message, "the message names the interface")
        check("'p_ustrb'" in message, "the message names the hdlparam")
        check("'p_u'" in message,
              "the message names the optional parameter it evaluates")
        check("must always be bound" in message,
              "the message states why the parameter must be a required one")
    finally:
        remove_tree(tmpdir)


def test_hdlparam_on_type_is_reported():
    """The check fires, and its message stands on its own."""
    print("\n[negative] an isEval hdlparam on a type parameter is reported")
    try:
        dbPath, tmpdir = build_database(BAD_TYPE_HDLPARAM_ARCH_YAML, 'badTypeHdlparam')
    except RuntimeError as exc:
        check(False, f"mis-declared fixture must build a database: {exc}")
        return
    try:
        proj = projectOpen(dbPath)
        archPath = os.path.join(tmpdir, 'proj', 'arch.yaml')
        errors = check_hdlparam_parameters(proj.data['interface_defs'],
                                           {'bad_type_hdlparam': archPath})
        for error in errors:
            print(f"  {error}")
        if len(errors) != 1:
            check(False, f"exactly one hdlparam error is reported, got {len(errors)}")
            return
        message = errors[0]
        check(archPath in message, "the message names the file to edit")
        check("'bad_type_hdlparam'" in message, "the message names the interface")
        check("'p_tstrb'" in message, "the message names the hdlparam")
        check("'p_t', a 'type' parameter" in message,
              "the message names the type parameter it evaluates")
        check("_byteWidth" in message,
              "the message states why the parameter must be a struct")
    finally:
        remove_tree(tmpdir)


def test_uncovered_signal_is_reported():
    """The check fires, and its message stands on its own."""
    print("\n[negative] a signal no modport group lists is reported")
    try:
        dbPath, tmpdir = build_database(BAD_MODPORT_ARCH_YAML, 'badModport')
    except RuntimeError as exc:
        check(False, f"mis-declared fixture must build a database: {exc}")
        return
    try:
        proj = projectOpen(dbPath)
        archPath = os.path.join(tmpdir, 'proj', 'arch.yaml')
        errors = check_modport_coverage(proj.data['interface_defs'],
                                        {'bad_modport': archPath})
        for error in errors:
            print(f"  {error}")
        if len(errors) != 1:
            check(False, f"exactly one modport error is reported, got {len(errors)}")
            return
        message = errors[0]
        check(archPath in message, "the message names the file to edit")
        check("'bad_modport'" in message, "the message names the interface")
        check("'dst'" in message, "the message names the modport that is short a signal")
        check("'sig_a'" in message, "the message names the uncovered signal")
        check("assignment backwards" in message,
              "the message states what the generator does with an uncovered signal")
    finally:
        remove_tree(tmpdir)


def test_unsplittable_hdlparam_value_is_reported():
    """The check fires, and its message stands on its own."""
    print("\n[negative] an isEval value the generator cannot evaluate is reported")
    try:
        dbPath, tmpdir = build_database(BAD_HDLPARAM_VALUE_ARCH_YAML,
                                        'badHdlparamValue')
    except RuntimeError as exc:
        check(False, f"mis-declared fixture must build a database: {exc}")
        return
    try:
        proj = projectOpen(dbPath)
        archPath = os.path.join(tmpdir, 'proj', 'arch.yaml')
        errors = check_hdlparam_values(proj.data['interface_defs'],
                                       {'bad_hdlparam_value': archPath})
        for error in errors:
            print(f"  {error}")
        if len(errors) != 1:
            check(False, f"exactly one value error is reported, got {len(errors)}")
            return
        message = errors[0]
        check(archPath in message, "the message names the file to edit")
        check("'bad_hdlparam_value'" in message, "the message names the interface")
        check("'p_astrb'" in message, "the message names the hdlparam")
        check("'p_a'" in message, "the message quotes the value it cannot read")
        check("<struct parameter>.<expression>" in message,
              "the message states the shape an isEval value must have")
    finally:
        remove_tree(tmpdir)


def test_unrecognised_parameter_datatype_is_reported():
    """A parameter datatype other than struct/type fails the build.

    This is a schema `_validate: values:` constraint, so unlike the other
    negative cases here the fixture project is expected to fail to build; the
    build's own console error is what a project author sees, not a
    hand-rolled check run afterwards on already-loaded (and therefore already
    valid) data.
    """
    print("\n[negative] a parameter with an unrecognised datatype is reported")
    tmpdir = tempfile.mkdtemp(prefix='intf_def_contract_')
    try:
        projDir = os.path.join(tmpdir, 'proj')
        os.makedirs(projDir)
        with open(os.path.join(projDir, 'arch.yaml'), 'w') as f:
            f.write(BAD_DATATYPE_ARCH_YAML)
        projectPath = os.path.join(projDir, 'badDatatypeProject.yaml')
        with open(projectPath, 'w') as f:
            f.write(PROJECT_YAML.format(name='badDatatype'))
        dbPath = os.path.join(tmpdir, 'badDatatype.db')
        env = os.environ.copy()
        env['NO_COLOR'] = '1'
        result = subprocess.run(
            [sys.executable, os.path.join(base_dir, 'arch2code.py'),
             '--yaml', projectPath, '--db', dbPath],
            capture_output=True, text=True, timeout=300, cwd=base_dir, env=env)
        if result.returncode == 0:
            check(False, "a parameter datatype other than struct/type must fail the build")
            return
        message = result.stdout
        print(f"  {message.strip()}")
        check("arch.yaml" in message, "the message names the file to edit")
        check("p_b" in message, "the message names the parameter")
        check("strcut" in message, "the message quotes the datatype it rejects")
        check("allowed values" in message,
              "the message states datatype is constrained to an allowed set")
    finally:
        remove_tree(tmpdir)


def test_default_width_on_required_is_reported():
    """The check fires, and its message stands on its own."""
    print("\n[negative] a defaultWidth other than 1 on a required parameter is "
          "reported")
    try:
        dbPath, tmpdir = build_database(BAD_DEFAULT_WIDTH_ARCH_YAML,
                                        'badDefaultWidth')
    except RuntimeError as exc:
        check(False, f"mis-declared fixture must build a database: {exc}")
        return
    try:
        proj = projectOpen(dbPath)
        archPath = os.path.join(tmpdir, 'proj', 'arch.yaml')
        errors = check_default_widths(proj.data['interface_defs'],
                                      {'bad_default_width': archPath})
        for error in errors:
            print(f"  {error}")
        if len(errors) != 1:
            check(False, f"exactly one defaultWidth error is reported, got {len(errors)}")
            return
        message = errors[0]
        check(archPath in message, "the message names the file to edit")
        check("'bad_default_width'" in message, "the message names the interface")
        check("'p_a'" in message, "the message names the parameter")
        check("defaultWidth: 4" in message, "the message quotes the declared width")
        check("never reads its defaultWidth" in message,
              "the message states why a required parameter's defaultWidth is "
              "dead data")
    finally:
        remove_tree(tmpdir)


def test_present_when_bound_misdeclaration_is_reported():
    """The check fires on each rule, and each message stands on its own."""
    print("\n[negative] presentWhenBound on a required parameter, a parameter "
          "after a presentWhenBound one, and defaultType on a struct parameter "
          "are reported")
    try:
        dbPath, tmpdir = build_database(BAD_PRESENT_WHEN_BOUND_ARCH_YAML, 'badPresent')
    except RuntimeError as exc:
        check(False, f"mis-declared fixture must build a database: {exc}")
        return
    try:
        proj = projectOpen(dbPath)
        archPath = os.path.join(tmpdir, 'proj', 'arch.yaml')
        errors = check_present_when_bound(proj.data['interface_defs'],
                                          {'bad_present': archPath})
        for error in errors:
            print(f"  {error}")
        if len(errors) != 3:
            check(False, f"exactly three presentWhenBound errors are reported, got {len(errors)}")
            return
        check(all(archPath in e and "'bad_present'" in e for e in errors),
              "each message names the file to edit and the interface")
        check("'p_a' declares presentWhenBound: true but is required" in errors[0],
              "a required presentWhenBound parameter is reported by name")
        check("'p_c' declares defaultType: someT" in errors[1],
              "defaultType on a struct parameter is reported by name")
        check("'p_b' is declared after the presentWhenBound parameter 'p_a'" in errors[2],
              "a parameter after a presentWhenBound one is reported by name")
    finally:
        remove_tree(tmpdir)


def test_untyped_signal_is_reported():
    """The check fires, and its message stands on its own."""
    print("\n[negative] a literal SV signalType is reported")
    try:
        dbPath, tmpdir = build_database(BAD_SIGNAL_TYPE_ARCH_YAML, 'badSignalType')
    except RuntimeError as exc:
        check(False, f"mis-declared fixture must build a database: {exc}")
        return
    try:
        proj = projectOpen(dbPath)
        archPath = os.path.join(tmpdir, 'proj', 'arch.yaml')
        errors = check_signal_types(proj, {'bad_signal_type': archPath})
        for error in errors:
            print(f"  {error}")
        if len(errors) != 1:
            check(False, f"exactly one signalType error is reported, got {len(errors)}")
            return
        message = errors[0]
        check(archPath in message, "the message names the file to edit")
        check("'bad_signal_type'" in message, "the message names the interface")
        check("'sig_w'" in message, "the message names the signal")
        check("'bit [1:0]'" in message, "the message names the signalType")
    finally:
        remove_tree(tmpdir)


def test_unused_hdlparam_is_reported():
    """The check fires, and its message stands on its own."""
    print("\n[negative] an isEval hdlparam that types no signal is reported")
    try:
        dbPath, tmpdir = build_database(BAD_UNUSED_HDLPARAM_ARCH_YAML,
                                        'badUnusedHdlparam')
    except RuntimeError as exc:
        check(False, f"mis-declared fixture must build a database: {exc}")
        return
    try:
        proj = projectOpen(dbPath)
        archPath = os.path.join(tmpdir, 'proj', 'arch.yaml')
        errors = check_hdlparam_usage(proj.data['interface_defs'],
                                      {'bad_unused_hdlparam': archPath})
        for error in errors:
            print(f"  {error}")
        if len(errors) != 1:
            check(False, f"exactly one hdlparam usage error is reported, got {len(errors)}")
            return
        message = errors[0]
        check(archPath in message, "the message names the file to edit")
        check("'bad_unused_hdlparam'" in message, "the message names the interface")
        check("'p_astrb'" in message, "the message names the hdlparam")
        check("types no signal" in message, "the message states the violation")
    finally:
        remove_tree(tmpdir)


def test_timing_backpressure_mismatch_is_reported():
    """The check fires both ways, and its message stands on its own."""
    cases = (
        (BAD_FIXED_BACKPRESSURE_ARCH_YAML, 'badFixedBackpressure', 'bad_fixed_backpressure',
         "has timing: fixed and declares backpressure:"),
        (BAD_ELASTIC_NO_BACKPRESSURE_ARCH_YAML, 'badElasticNoBackpressure',
         'bad_elastic_no_backpressure', "has timing: elastic and declares no backpressure:"),
    )
    for archText, name, interfaceType, violation in cases:
        print(f"\n[negative] {interfaceType} is reported")
        try:
            dbPath, tmpdir = build_database(archText, name)
        except RuntimeError as exc:
            check(False, f"mis-declared fixture must build a database: {exc}")
            continue
        try:
            proj = projectOpen(dbPath)
            archPath = os.path.join(tmpdir, 'proj', 'arch.yaml')
            errors = check_timing_backpressure(proj.data['interface_defs'],
                                               {interfaceType: archPath})
            for error in errors:
                print(f"  {error}")
            if len(errors) != 1:
                check(False, f"exactly one timing error is reported, got {len(errors)}")
                continue
            message = errors[0]
            check(archPath in message, "the message names the file to edit")
            check(f"'{interfaceType}'" in message, "the message names the interface")
            check(violation in message, "the message states the violation")
        finally:
            remove_tree(tmpdir)


def test_missing_reg_bus_front_end_is_reported():
    """The check fires, and its message stands on its own."""
    print("\n[negative] an addressBus definition naming no front end is reported")
    try:
        dbPath, tmpdir = build_database(BAD_REG_BUS_FRONT_END_ARCH_YAML, 'badRegBusFrontEnd')
    except RuntimeError as exc:
        check(False, f"mis-declared fixture must build a database: {exc}")
        return
    try:
        proj = projectOpen(dbPath)
        archPath = os.path.join(tmpdir, 'proj', 'arch.yaml')
        errors = check_reg_bus_front_end(proj.data['interface_defs'],
                                         {'bad_reg_bus_front_end': archPath})
        for error in errors:
            print(f"  {error}")
        if len(errors) != 1:
            check(False, f"exactly one front end error is reported, got {len(errors)}")
            return
        message = errors[0]
        check(archPath in message, "the message names the file to edit")
        check("'bad_reg_bus_front_end'" in message, "the message names the interface")
        check("names no module" in message, "the message states the violation")
    finally:
        remove_tree(tmpdir)


def test_missing_timing_is_reported():
    """A definition with no timing fails the build at the schema."""
    print("\n[negative] a definition with no timing is reported")
    tmpdir = tempfile.mkdtemp(prefix='intf_def_contract_')
    try:
        projDir = os.path.join(tmpdir, 'proj')
        os.makedirs(projDir)
        with open(os.path.join(projDir, 'arch.yaml'), 'w') as f:
            f.write(BAD_NO_TIMING_ARCH_YAML)
        projectPath = os.path.join(projDir, 'badNoTimingProject.yaml')
        with open(projectPath, 'w') as f:
            f.write(PROJECT_YAML.format(name='badNoTiming'))
        env = dict(os.environ, NO_COLOR='1')
        result = subprocess.run(
            [sys.executable, os.path.join(base_dir, 'arch2code.py'),
             '--yaml', projectPath, '--db', os.path.join(tmpdir, 'badNoTiming.db')],
            capture_output=True, text=True, timeout=300, cwd=base_dir, env=env)
        if result.returncode == 0:
            check(False, "a definition with no timing must fail the build")
            return
        message = result.stdout
        print(f"  {message.strip()}")
        check("arch.yaml" in message, "the message names the file to edit")
        check("bad_no_timing" in message, "the message names the interface")
        check("missing required field timing" in message, "the message names the missing field")
    finally:
        remove_tree(tmpdir)


def test_unsignalled_parameter_is_accepted():
    """A required parameter typing no signal breaks no rule."""
    print("\n[positive] a required parameter that only an hdlparam measures is accepted")
    try:
        dbPath, tmpdir = build_database(BYTE_MASK_ARCH, 'unsignalledParam')
    except RuntimeError as exc:
        check(False, f"fixture must build a database: {exc}")
        return
    try:
        proj = projectOpen(dbPath)
        interfaceDefs = proj.data['interface_defs']
        sourceFiles = {'byte_mask': os.path.join(tmpdir, 'proj', 'arch.yaml')}
        available = {'proj': proj, 'interfaceDefs': interfaceDefs, 'sourceFiles': sourceFiles}
        # Every module-level check_* rule, so a new rule is covered unlisted.
        rules = [fn for name, fn in globals().items() if name.startswith('check_')]
        errors = []
        for rule in rules:
            errors += rule(**{arg: available[arg]
                              for arg in inspect.signature(rule).parameters})
        for error in errors:
            print(f"  {error}")
        check(not errors, "byte_mask satisfies every interface definition rule")
    finally:
        remove_tree(tmpdir)


def main():
    print("=" * 72)
    print("TESTING INTERFACE DEFINITION DATA CONTRACTS")
    print("=" * 72)
    sourceFiles = discover_interface_defs()
    try:
        dbPath, tmpdir = build_database(ARCH_YAML, 'intfDefContract')
    except RuntimeError as exc:
        print(f"  FAIL: fixture project must build: {exc}")
        return 1
    try:
        proj = projectOpen(dbPath)
        test_shipped_interface_defs(proj, sourceFiles)
    finally:
        remove_tree(tmpdir)

    test_misdeclared_interface_is_reported()
    test_hdlparam_on_optional_is_reported()
    test_hdlparam_on_type_is_reported()
    test_uncovered_signal_is_reported()
    test_unsplittable_hdlparam_value_is_reported()
    test_unrecognised_parameter_datatype_is_reported()
    test_default_width_on_required_is_reported()
    test_present_when_bound_misdeclaration_is_reported()
    test_untyped_signal_is_reported()
    test_unused_hdlparam_is_reported()
    test_timing_backpressure_mismatch_is_reported()
    test_missing_reg_bus_front_end_is_reported()
    test_missing_timing_is_reported()
    test_unsignalled_parameter_is_accepted()

    print("\n" + "=" * 72)
    if FAILURES:
        print(f"RESULT: {len(FAILURES)} check(s) FAILED")
        return 1
    print("RESULT: all interface definition data contract checks passed")
    return 0


if __name__ == '__main__':
    sys.exit(main())
