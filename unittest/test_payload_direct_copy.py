#!/usr/bin/env python3
"""C++ definition compatibility at a thunked junction.

A cross-interface adapter always bridges two DIFFERENT payload declarations. When
those two declarations happen to emit identical member storage, the adapter can
transfer the payload whole instead of packing every field to its bit position and
unpacking it again. `projectOpen.structureStorageSignature()` decides that, and
`buildThunkerView` records one `payloadCopy` mode per payload pair, 'direct',
'fields' or 'packed', which the SystemC layer spells as a `payloadCopy` template argument on
the emitted thunker member, after the required payloads and before any optional
ones. The thunker's copy sites pass that mode to the shared `copyPayload()`
helper.

Three things are pinned here:

- The storage descriptor against the emitted declaration. The predicate is only
  as sound as its agreement with what `templates/systemc/includes.py::includeTypes`
  actually emits; if the two ever disagree the verdict is silently wrong and a
  direct copy scrambles data. The descriptor is therefore spelled back into a C++
  declaration and matched against the rendered output, for every type of two
  example projects, with all four storage arms required to be exercised.
- The four labelled verdict classes of `examples/xprojParam/cppAxis`. Every one of
  its four junctions is bit-layout compatible and reaches the adapter; they differ
  only in emitted C++ member storage. `make xproj-param` runs real data through
  all four and checks every field, so this suite pins the verdicts and the modes
  emitted onto the member declaration while the example pins the observable
  behaviour.
- Slot-to-mode correspondence where a protocol carries more than one payload slot.
  Every multi-slot junction in the tree is apb with both slots eligible, so the
  emitted text cannot distinguish a correct mode order from a swapped one; the
  correspondence is pinned instead by rendering the real view under each verdict
  assignment, mixed ones included.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import types

test_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.dirname(test_dir)
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

from pysrc.processYaml import projectOpen
import pysrc.intf_gen_utils as intf_gen_utils
from pysrc.systemcGen import genSystemC
from templates.systemc import includes, moduleScaffold, structures
from templates.systemc.includes import includeTypes

from _addrctl_helpers import build_database, cleanup, run_arch2code
from _tmp_helpers import remove_tree

CPP_AXIS_PROJECT = os.path.join(
    base_dir, 'examples', 'xprojParam', 'cppAxis', 'prj', 'yaml',
    'xpCppAxisProject.yaml')
IP_TEST_PROJECT = os.path.join(
    base_dir, 'examples', 'ip_test', 'prj', 'yaml', 'ip_testProject.yaml')
SIMPLE_IP_PROJECT = os.path.join(
    base_dir, 'examples', 'simple_ip', 'prj', 'yaml', 'project.yaml')

# The four cppAxis junctions and the verdict each must produce. See the
# "C++ definitions at a thunked junction" section of the example's README for the
# declarations behind each one.
EXPECTED_VERDICTS = {
    # Corresponding storage: (uint64_t, uint8_t) on both sides, sizeof 16/16.
    'uLeafEq':    'direct',
    # Reversed member storage order: {uint8_t, uint64_t} against
    # {uint64_t, uint8_t}. Equal sizeof and trivially copyable, and a byte copy
    # would still scramble the payload. The field names match, so assignFrom()
    # copies by name.
    'uLeafOrder': 'fields',
    # Differing signedness only. The storage differs, the field names match.
    'uLeafSign':  'fields',
    # Nested against flat: three members against four, sizeof 24 against 16,
    # because the nested header's trailing padding is elided when inlined. The
    # field names differ too, so only the packed copy is safe.
    'uLeafNest':  'packed',
}

# The thunker member declarations the four junctions must emit. Payload types are
# spelled qualified by their owning context's namespace (a composed container may
# import several same-named payloads from different projects). push_ack carries
# one payload pair, so each declaration carries exactly one trailing payloadCopy
# mode.
EXPECTED_MEMBERS = [
    'push_ack_port_thunker<xpCppAxis_xpCppWrap_ns::wrapEqSt<Config>, xpCppLeaf_ns::leafEqSt<xpCppAxis_xpCppLeafEqV0Config>, payloadCopy::direct>'
    ' thunker_uLeafEq;',
    'push_ack_port_thunker<xpCppAxis_xpCppWrap_ns::wrapOrderSt<Config>, xpCppLeaf_ns::leafOrderSt<xpCppAxis_xpCppLeafOrderV0Config>,'
    ' payloadCopy::fields> thunker_uLeafOrder;',
    'push_ack_port_thunker<xpCppAxis_xpCppWrap_ns::wrapSignSt<Config>, xpCppLeaf_ns::leafSignSt<xpCppAxis_xpCppLeafSignV0Config>,'
    ' payloadCopy::fields> thunker_uLeafSign;',
    'push_ack_port_thunker<xpCppAxis_xpCppWrap_ns::wrapNestSt<Config>, xpCppLeaf_ns::leafNestSt<xpCppAxis_xpCppLeafNestV0Config>,'
    ' payloadCopy::packed> thunker_uLeafNest;',
]


# simple_ip's apb register bus is a multi-slot junction: apb carries two payload
# slots, addr_t then data_t, so its adapter takes two parent types, two child types
# and two trailing payloadCopy modes. The block holds exactly one such member.
MULTI_SLOT_BLOCK = 'simple_ip'
MULTI_SLOT_MEMBER = 'thunker_apbReg_uIp_uIp'

# The declaration the multi-slot member must emit for each (slot 0, slot 1) verdict
# assignment. Both live verdicts are direct, so only the two mixed rows distinguish a
# correct mode order from a swapped one.
EXPECTED_MULTI_SLOT = {
    ('direct', 'direct'):
        'apb_port_thunker<common_shared_types_ns::apbAddrSt, common_shared_types_ns::apbDataSt, ip_ns::ipRegAddrSt, ip_ns::ipRegDataSt, '
        'payloadCopy::direct, payloadCopy::direct> thunker_apbReg_uIp_uIp;',
    ('direct', 'packed'):
        'apb_port_thunker<common_shared_types_ns::apbAddrSt, common_shared_types_ns::apbDataSt, ip_ns::ipRegAddrSt, ip_ns::ipRegDataSt, '
        'payloadCopy::direct, payloadCopy::packed> thunker_apbReg_uIp_uIp;',
    ('packed', 'direct'):
        'apb_port_thunker<common_shared_types_ns::apbAddrSt, common_shared_types_ns::apbDataSt, ip_ns::ipRegAddrSt, ip_ns::ipRegDataSt, '
        'payloadCopy::packed, payloadCopy::direct> thunker_apbReg_uIp_uIp;',
    ('packed', 'packed'):
        'apb_port_thunker<common_shared_types_ns::apbAddrSt, common_shared_types_ns::apbDataSt, ip_ns::ipRegAddrSt, ip_ns::ipRegDataSt, '
        'payloadCopy::packed, payloadCopy::packed> thunker_apbReg_uIp_uIp;',
}


def _build_db(project_path, label):
    db_path = tempfile.mktemp(suffix='.db', dir=test_dir)
    result = run_arch2code(project_path, db_path, timeout=180)
    if result.returncode != 0:
        cleanup([db_path])
        raise RuntimeError(
            f"arch2code.py failed on {label}:\n"
            f"STDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}")
    return db_path


def _pair_verdicts(blockData):
    """{mapped instance name: payloadCopy} over every adapted connectionMap."""
    verdicts = dict()
    for value in blockData['connectionMaps'].values():
        for end in value.get('crossInterfaceEnds', []):
            pairs = end['thunker']['payloadPairs']
            assert len(pairs) == 1, \
                f"push_ack carries one payload pair, got {len(pairs)}"
            verdicts[end['instance']] = pairs[0]['payloadCopy']
    return verdicts


def _block_data(prj, blockName):
    key = next(key for key, row in prj.data['blocks'].items()
               if row['block'] == blockName)
    return prj.getBlockData(key)


def _multi_slot_ends(blockData):
    """Every flagged end whose protocol carries more than one payload slot."""
    ends = []
    for byChannelType in blockData['connectDouble'].values():
        for value in byChannelType.values():
            ends += value.get('crossInterfaceEnds', [])
    for value in blockData['connectionMaps'].values():
        ends += value.get('crossInterfaceEnds', [])
    return [end for end in ends if len(end['thunker']['payloadPairs']) > 1]


def _declaration_from_descriptor(prj, typeKey, typeRow, storage):
    """Spell the C++ declaration includeTypes must emit for this storage.

    A parameterizable type's primary declaration is value-keyed (`name_v`,
    one template value parameter per root parameter), with the `<Config>`
    spelling emitted as an alias derived from it.
    """
    _kind, storageBits, isSigned, wordCount = storage
    container = f"{'int' if isSigned else 'uint'}{storageBits}_t"
    name = typeRow['type']
    if typeRow['isParameterizable']:
        args = prj.paramTemplateArgs('type', typeKey)
        argList = ', '.join(f"{intf_gen_utils.configType(row)} {row['constant']}" for row in args)
        if wordCount == 1:
            return f"template<{argList}> using { name }_v = {container};"
        return (f"template<{argList}> struct { name }_v "
                f"{{ uint64_t word[ {wordCount} ]; }};")
    if wordCount == 1:
        return f"typedef { container } { name };"
    return f"struct { name } {{ { container } word[ {wordCount} ]; }};"


def _storage_arm(typeRow, storage):
    return ('parameterizable' if typeRow['isParameterizable'] else 'literal',
            'word array' if storage[3] > 1 else 'scalar')


def _header(name):
    print("\n" + "=" * 70)
    print(f"Test: {name}")
    print("=" * 70)


def test_storage_descriptor_matches_emitted_declaration():
    """The descriptor the predicate compares must spell the type the emitter emits.

    Renders includeTypes for every context of two example projects and requires
    the descriptor's own spelling to appear verbatim in the rendered text. All
    four storage arms must be exercised, so a fixture that stops covering one
    fails here rather than leaving the arm silently unpinned.
    """
    _header("storage descriptor agrees with the emitted type declaration")
    ok = True
    seenArms = set()
    dbs = []
    try:
        for project, label in ((CPP_AXIS_PROJECT, 'cppAxis'),
                               (IP_TEST_PROJECT, 'ip_test')):
            db = _build_db(project, label)
            dbs.append(db)
            prj = projectOpen(db)
            args = types.SimpleNamespace(mode='model', section='')
            for context in prj.yamlContext:
                if context.startswith('_'):
                    # Framework contexts carry no user type declarations.
                    continue
                data = prj.getContextData([context], genSystemC.dataTypeMappings)
                rendered = includeTypes(args, prj, data)
                for typeKey, typeRow in data['types'].items():
                    storage = prj.typeStorage(typeRow)
                    seenArms.add(_storage_arm(typeRow, storage))
                    expected = _declaration_from_descriptor(prj, typeKey, typeRow, storage)
                    if expected not in rendered:
                        ok = False
                        print(f"  FAIL: {label} type '{typeRow['type']}' "
                              f"storage {storage} spells\n"
                              f"        {expected}\n"
                              f"        which the emitter did not produce")
        for arm in (('literal', 'scalar'), ('literal', 'word array'),
                    ('parameterizable', 'scalar'),
                    ('parameterizable', 'word array')):
            if arm not in seenArms:
                ok = False
                print(f"  FAIL: no example type exercised the {arm} storage arm")
    finally:
        cleanup(dbs)
    if ok:
        print(f"  PASS: every type's descriptor matched its emitted declaration "
              f"across {len(seenArms)} storage arms")
    return ok


def test_cpp_axis_pair_verdicts():
    """The four labelled cppAxis junctions get the verdicts the fixture records."""
    _header("cppAxis payload pairs get the recorded C++ compatibility verdicts")
    ok = True
    db = _build_db(CPP_AXIS_PROJECT, 'cppAxis')
    try:
        verdicts = _pair_verdicts(_block_data(projectOpen(db), 'xpCppWrap'))
        if set(verdicts) != set(EXPECTED_VERDICTS):
            print(f"  FAIL: adapted junctions are {sorted(verdicts)}, "
                  f"expected {sorted(EXPECTED_VERDICTS)}")
            return False
        for instance, expected in EXPECTED_VERDICTS.items():
            if verdicts[instance] != expected:
                ok = False
                print(f"  FAIL: {instance} payloadCopy is {verdicts[instance]}, "
                      f"expected {expected}")
    finally:
        cleanup([db])
    if ok:
        print("  PASS: direct on corresponding storage; fields on reversed order "
              "and differing signedness; packed on nesting")
    return ok


def test_cpp_axis_member_flag_emission():
    """The verdict reaches C++ as a trailing template argument on the member."""
    _header("cppAxis spells each junction's verdict onto its thunker member")
    ok = True
    db = _build_db(CPP_AXIS_PROJECT, 'cppAxis')
    try:
        prj = projectOpen(db)
        blockData = _block_data(prj, 'xpCppWrap')
        members = intf_gen_utils.sc_declare_thunkers(blockData, prj, '', blockData)
        if members != EXPECTED_MEMBERS:
            ok = False
            print("  FAIL: emitted thunker members differ from the expected set")
            for line in members:
                print(f"    got:      {line}")
            for line in EXPECTED_MEMBERS:
                print(f"    expected: {line}")
    finally:
        cleanup([db])
    if ok:
        print("  PASS: each member carries its junction's payloadCopy mode")
    return ok


def test_multi_slot_flag_slot_correspondence():
    """Mode i belongs to payload slot i, on a protocol carrying more than one slot.

    Two properties, both invisible in the emitted tree. Every multi-slot junction
    that exists is apb with both slots eligible, so a generator that emitted the
    modes in the wrong order would produce byte-identical output; and apb's four
    payload declarations are all the same size, so the adapters' sizeof
    static_assert backstop would not fire on a swap either.

    So the pairing is checked structurally - pair i must join payload i to payload
    i+N and the two must be the same protocol slot - and the emission is checked by
    driving the real renderer over the real view four times, once per verdict
    assignment, with only the verdict field overridden. The two mixed assignments
    are the ones a swapped mode order cannot survive.
    """
    _header("multi-slot thunker modes follow payload slot order")
    ok = True
    db = _build_db(SIMPLE_IP_PROJECT, 'simple_ip')
    try:
        prj = projectOpen(db)
        blockData = _block_data(prj, MULTI_SLOT_BLOCK)
        ends = _multi_slot_ends(blockData)
        if len(ends) != 1:
            print(f"  FAIL: expected one multi-slot junction in {MULTI_SLOT_BLOCK}, "
                  f"found {len(ends)}; the slot-order coverage has no fixture")
            return False
        thunker = ends[0]['thunker']
        payloads = thunker['payloads']
        pairs = thunker['payloadPairs']
        slots = len(pairs)
        if slots != 2 or len(payloads) != 2 * slots:
            print(f"  FAIL: apb must carry two payload slots on each side, got "
                  f"{slots} pairs over {len(payloads)} payloads")
            return False

        # Pair i joins the parent and child declarations of the SAME protocol slot,
        # held at view positions i and i+N. A pairing swap compares an address
        # declaration against a data declaration, which this catches whatever the
        # verdicts happen to be.
        for index, pair in enumerate(pairs):
            if (pair['parent'] is not payloads[index]
                    or pair['child'] is not payloads[slots + index]):
                ok = False
                print(f"  FAIL: pair {index} is not payloads[{index}] against "
                      f"payloads[{slots + index}]")
            if pair['parent']['structureType'] != pair['child']['structureType']:
                ok = False
                print(f"  FAIL: pair {index} joins protocol slot "
                      f"'{pair['parent']['structureType']}' to "
                      f"'{pair['child']['structureType']}'")
        if len({pair['parent']['structureType'] for pair in pairs}) != slots:
            ok = False
            print("  FAIL: the slots do not carry distinct protocol payloads, so a "
                  "swapped pairing would be undetectable here")

        # Emission: each assignment must reach the member in slot order.
        for assignment, expected in sorted(EXPECTED_MULTI_SLOT.items()):
            for index, verdict in enumerate(assignment):
                pairs[index]['payloadCopy'] = verdict
            members = [line for line
                       in intf_gen_utils.sc_declare_thunkers(blockData, prj, '', blockData)
                       if line.endswith(f" {MULTI_SLOT_MEMBER};")]
            if members != [expected]:
                ok = False
                print(f"  FAIL: verdicts {assignment} emitted")
                for line in members:
                    print(f"    got:      {line}")
                print(f"    expected: {expected}")
    finally:
        cleanup([db])
    if ok:
        print("  PASS: slot 0 and slot 1 modes track their own payload pair, "
              "including both mixed assignments")
    return ok


# `constructor()` closes its emitted parameter list by appending a terminator
# (") :" or ")") after the last param/initializer, never by searching the
# emitted text for a comma. A field parameterized on two root parameters - a
# value-keyed template argument list such as `pixels_st_v<A_W, N>` - carries a
# comma inside its own spelling, so a search-based terminator can splice the
# wrong one. Mirrors the product shape that hit this (`debayer.yaml`'s
# `bayer_pixels_per_clock_t`): a structure with one array field over a
# parameterizable type, nested as the lone field of a second structure.
TWO_PARAM_FIELD_ARCH_YAML = """ipParameters:
  constants:
    A_W: {value: 8, maxValue: 16, desc: "Pixel width"}
    N:   {value: 4, maxValue: 8,  desc: "Pixel count"}
  types:
    pix_t: {width: A_W, desc: "Pixel"}

structures:
  pixels_st:
    data: {varType: pix_t, arraySize: N, desc: "Pixel row"}
  frame_st:
    pixels: {subStruct: pixels_st, desc: "Frame"}

blocks:
  top: {desc: "Top block"}
  ip:
    desc: "Two-root-parameter payload IP"
    params: [A_W, N]

instances:
  uTop: {container: top, instanceType: top}
  uIp:  {container: top, instanceType: ip, variant: variant0}

parameters:
  ip:
    variant0:
      A_W: 8
      N: 4
"""

EXPECTED_CONSTRUCTOR_LINE = 'pixels_st_v<A_W, N> pixels_) :'

CXX = 'clang++'
STD = '-std=c++23'
COMMON_SC = os.path.join(base_dir, 'common', 'systemc')


def _render_two_param_module(prj):
    """Render the whole includes module - moduleScaffold preamble, types,
    structures - the way the generator assembles `<context>Includes.cppm`, so
    the rendered text carries every #include it needs to compile standalone."""
    ipCtx = prj.data['blocks'][prj.getQualBlock('ip')]['_context']
    data = prj.getContextData([ipCtx], genSystemC.dataTypeMappings)
    genSystemC.calcStructure(genSystemC, data, prj)

    moduleArgs = types.SimpleNamespace(mode='module', section='moduleHeader',
                                       template='moduleScaffold', namespace='')
    typesArgs = types.SimpleNamespace(mode='module', section='types',
                                      template='includes', namespace='')
    structArgs = types.SimpleNamespace(mode='module', section='header',
                                       template='structures', namespace='')
    moduleHeader = moduleScaffold.render(moduleArgs, prj, data)
    typesSection = includes.render(typesArgs, prj, data)
    structSection = structures.render(structArgs, prj, data)
    fullModule = moduleHeader + "\n" + typesSection + "\n" + structSection + "\n"
    return fullModule, structSection


def test_two_param_field_constructor_avoids_comma_splice():
    """A field parameterized on two root parameters must not splice its own
    template-argument comma into the constructor's parameter terminator.

    `frame_st`'s constructor takes one parameter, `pixels_st_v<A_W, N> pixels_`,
    whose own spelling carries a comma - the exact shape a first-comma text
    search corrupts. Checked three ways: the exact emitted line, that no ') :'
    lands inside a template argument list anywhere in the section, and that the
    whole rendered module actually compiles.
    """
    _header("two-root-parameter field constructor: no comma-splice, real clang++ compile")
    ok = True
    db_path, project_path, arch_paths = build_database(TWO_PARAM_FIELD_ARCH_YAML)
    try:
        prj = projectOpen(db_path)
        fullModule, structSection = _render_two_param_module(prj)

        lines = [line.strip() for line in structSection.splitlines()]
        if EXPECTED_CONSTRUCTOR_LINE in lines:
            print(f"  PASS: constructor parameter line reads "
                  f"'{EXPECTED_CONSTRUCTOR_LINE}'")
        else:
            ok = False
            print(f"  FAIL: expected constructor line '{EXPECTED_CONSTRUCTOR_LINE}' "
                  f"not found verbatim in the rendered structures section")

        splicedSpans = [m.group(0) for m in re.finditer(r'<([^<>]*)>', structSection)
                        if ') :' in m.group(1)]
        if splicedSpans:
            ok = False
            print(f"  FAIL: ') :' spliced inside a template argument list: {splicedSpans}")
        else:
            print("  PASS: no ') :' appears between '<' and '>' anywhere in the "
                  "rendered section")

        if shutil.which(CXX) is None:
            raise RuntimeError(f"{CXX} is not on PATH; it is the compiler this "
                                f"proof relies on to check the rendered module")
        env = os.environ.copy()
        missing = [name for name in ('SYSTEMC_INCLUDE', 'BOOST_INCLUDE') if not env.get(name)]
        if missing:
            raise RuntimeError(f"{', '.join(missing)} not set; required to compile "
                                f"the rendered module against real SystemC/Boost headers")

        workDir = tempfile.mkdtemp(dir=test_dir)
        try:
            source = os.path.join(workDir, 'two_param_field.cppm')
            with open(source, 'w') as f:
                f.write(fullModule)
            compiled = subprocess.run(
                [CXX, STD, '-fsyntax-only',
                 '-I' + env['BOOST_INCLUDE'], '-I' + env['SYSTEMC_INCLUDE'], '-I' + COMMON_SC,
                 '-DSC_CPLUSPLUS=201703L', '-DSC_INCLUDE_DYNAMIC_PROCESSES',
                 '-DBOOST_STACKTRACE_LINK', source],
                capture_output=True, text=True, timeout=60)
            if compiled.returncode != 0:
                ok = False
                print(f"  FAIL: rendered module did not compile:\n{compiled.stderr}")
            else:
                print("  PASS: rendered module compiles clean under clang++ -fsyntax-only")
        finally:
            remove_tree(workDir)
    finally:
        cleanup([project_path, db_path] + arch_paths)
    return ok



# One `datatype: type` payload over a local protocol, bound three ways the
# cppAxis fixture above does not cover: two `types` rows of equal storage,
# two of differing storage, and two enums. The differing pair varies
# signedness, not bitwidth, because validatePorts rejects a bitwidth mismatch
# before any verdict is computed. Same build_arch shape as
# test_thunker_view.py (child interface on the consumer's port, parent
# interface on the connection), so the bind goes through buildThunkerView.
TYPE_PAIR_ARCH_YAML = """interface_defs:
  type_pair_proto:
    timing: elastic
    backpressure: {default: true, overridable: false}
    parameters:
      p_ty: {datatype: type}
    signals:
      valid: bool
      ready: bool
      sig_ty: p_ty
    modports:
      src:
        inputs: ['ready']
        outputs: ['valid', 'sig_ty']
      dst:
        inputs: ['valid', 'sig_ty']
        outputs: ['ready']
    sc_channel:
      type: 'type_pair_proto'
      multicycle_types: []

types:
  eqTypeA: {width: 8, desc: "8-bit type, parent side of the equal-storage pair"}
  eqTypeB: {width: 8, desc: "8-bit type, child side of the equal-storage pair, a distinct declaration"}
  diffTypeUnsigned: {width: 8, desc: "8-bit unsigned type, parent side of the differing-storage pair"}
  diffTypeSigned: {width: 8, isSigned: true, desc: "8-bit signed type, child side of the differing-storage pair"}
  enumModeA:
    desc: "Enum type, parent side of the enum pair"
    enum:
      - {enumName: PAIR_A_OFF, value: 0, desc: "Off"}
      - {enumName: PAIR_A_ON,  value: 1, desc: "On"}
  enumModeB:
    desc: "Enum type, child side of the enum pair, a distinct declaration with the same members"
    enum:
      - {enumName: PAIR_B_OFF, value: 0, desc: "Off"}
      - {enumName: PAIR_B_ON,  value: 1, desc: "On"}

interfaces:
  eqParentIf:
    interfaceType: type_pair_proto
    desc: "Parent side of the equal-typeStorage pair"
    structures:
      - {structure: eqTypeA, structureType: p_ty}
  eqChildIf:
    interfaceType: type_pair_proto
    desc: "Child side of the equal-typeStorage pair"
    structures:
      - {structure: eqTypeB, structureType: p_ty}
  diffParentIf:
    interfaceType: type_pair_proto
    desc: "Parent side of the differing-typeStorage pair"
    structures:
      - {structure: diffTypeUnsigned, structureType: p_ty}
  diffChildIf:
    interfaceType: type_pair_proto
    desc: "Child side of the differing-typeStorage pair"
    structures:
      - {structure: diffTypeSigned, structureType: p_ty}
  enumParentIf:
    interfaceType: type_pair_proto
    desc: "Parent side of the enum pair"
    structures:
      - {structure: enumModeA, structureType: p_ty}
  enumChildIf:
    interfaceType: type_pair_proto
    desc: "Child side of the enum pair"
    structures:
      - {structure: enumModeB, structureType: p_ty}

blocks:
  top: {desc: "Top block"}
  producer: {desc: "Producer block"}
  consumer:
    desc: "Consumer block"
    ports:
      inEq:   {interface: eqChildIf,   direction: dst}
      inDiff: {interface: diffChildIf, direction: dst}
      inEnum: {interface: enumChildIf, direction: dst}

instances:
  uTop: {container: top, instanceType: top}
  uProducer: {container: top, instanceType: producer}
  uConsumer: {container: top, instanceType: consumer}

connections:
  - {interface: eqParentIf,   src: uProducer, srcport: outEq,   dst: uConsumer, dstport: inEq}
  - {interface: diffParentIf, src: uProducer, srcport: outDiff, dst: uConsumer, dstport: inDiff}
  - {interface: enumParentIf, src: uProducer, srcport: outEnum, dst: uConsumer, dstport: inEnum}
"""

# buildThunkerView's payloadSignature() (pysrc/processYaml.py) compares a
# `types` payload by typeStorage(), so eqTypeA/eqTypeB compare equal despite
# being two distinct declarations. Direct copy follows storage, not type
# identity, so diffTypeUnsigned/diffTypeSigned, equal in bitwidth but not in
# signedness, compare unequal. An enum payload's signature is
# ('enum', structureKey), so enumModeA and enumModeB compare unequal even
# though they declare identical members. An enum pair copies directly only
# when both ends bind the same declared row.
TYPE_PAIR_EXPECTED_VERDICTS = {
    'inEq':   'direct',
    'inDiff': 'packed',
    'inEnum': 'packed',
}


def _connect_double_verdicts(blockData):
    """{consumer port name: payloadCopy} over every connectDouble cross-interface end."""
    verdicts = dict()
    for byChannelType in blockData['connectDouble'].values():
        for value in byChannelType.values():
            for end in value.get('crossInterfaceEnds', []):
                pairs = end['thunker']['payloadPairs']
                assert len(pairs) == 1, \
                    f"type_pair_proto carries one payload pair, got {len(pairs)}"
                verdicts[end['portName']] = pairs[0]['payloadCopy']
    return verdicts


def test_type_and_enum_pair_verdicts():
    """`types` and enum payload pairs get the verdict buildThunkerView computes.

    test_cpp_axis_pair_verdicts only covers structure payload pairs
    (structureStorageSignature). This pins the other two payload kinds
    buildThunkerView.payloadSignature() handles: a plain `types` pair, equal
    and differing storage, and an enum pair.
    """
    _header("types and enum payload pairs get the recorded C++ compatibility verdicts")
    ok = True
    db_path, project_path, arch_paths = build_database(TYPE_PAIR_ARCH_YAML)
    try:
        prj = projectOpen(db_path)
        verdicts = _connect_double_verdicts(_block_data(prj, 'top'))
        if set(verdicts) != set(TYPE_PAIR_EXPECTED_VERDICTS):
            print(f"  FAIL: adapted junctions are {sorted(verdicts)}, "
                  f"expected {sorted(TYPE_PAIR_EXPECTED_VERDICTS)}")
            return False
        for port, expected in TYPE_PAIR_EXPECTED_VERDICTS.items():
            if verdicts[port] != expected:
                ok = False
                print(f"  FAIL: {port} payloadCopy is {verdicts[port]}, "
                      f"expected {expected}")
    finally:
        cleanup([project_path, db_path] + arch_paths)
    if ok:
        print("  PASS: equal-storage types pair copies directly, differing-storage "
              "does not, and the enum pair never does despite identical members")
    return ok


def run_all_tests():
    print("=" * 70)
    print("TESTING: C++ definition compatibility at a thunked junction")
    print("=" * 70)
    tests = [
        test_storage_descriptor_matches_emitted_declaration,
        test_cpp_axis_pair_verdicts,
        test_cpp_axis_member_flag_emission,
        test_multi_slot_flag_slot_correspondence,
        test_type_and_enum_pair_verdicts,
        test_two_param_field_constructor_avoids_comma_splice,
    ]
    results = []
    for test_func in tests:
        try:
            results.append((test_func.__name__, test_func()))
        except Exception as e:
            print(f"\n  EXCEPTION in {test_func.__name__}: {e}")
            import traceback
            traceback.print_exc()
            results.append((test_func.__name__, False))

    print("\n" + "=" * 70 + "\nTEST SUMMARY\n" + "=" * 70)
    passed = sum(1 for _, ok in results if ok)
    for name, ok in results:
        print(f"  {'PASS' if ok else 'FAIL'}: {name}")
    print(f"\n  Passed: {passed}/{len(results)}")
    if passed == len(results):
        print("\n  ALL TESTS PASSED!")
        return 0
    print("\n  SOME TESTS FAILED")
    return 1


if __name__ == '__main__':
    try:
        sys.exit(run_all_tests())
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
