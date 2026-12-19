#!/usr/bin/env python3
"""The fields verdict at a thunked junction.

`buildThunkerView` records one `payloadCopy` mode per payload pair. Two
structures that do not share member storage, but have the same field names,
nesting and array extents where each connection end types them, get 'fields':
the adapter calls the destination's generated assignFrom() on the source. Every
other unequal pair gets 'packed'. These cases pin that verdict on one small
project per shape: a non-parameterizable producer drives a consumer whose port
interface carries a different structure, so the bind goes through the
thunker view.
"""

import os
import sys

test_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.dirname(test_dir)
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

from pysrc.processYaml import projectOpen

from _addrctl_helpers import build_database, cleanup


ARCH_TEMPLATE = """ipParameters:
    constants:
        PIXELS_PER_CLOCK: { value: 2, maxValue: 8, desc: "Consumer pixels per clock" }
        PROD_PIXELS_PER_CLOCK: { value: 2, maxValue: 8, desc: "Producer pixels per clock" }

constants:
    ROOT_PIXELS_PER_CLOCK: { value: 4, desc: "Root pixels per clock" }
    BD_WIDTH: { value: 32, desc: "Declared backdoor width" }

types:
    pixT:   { width: 8,  desc: "8-bit pixel" }
    pix16T: { width: 16, desc: "16-bit pixel" }
    bdT:    { width: BD_WIDTH, desc: "Backdoor handle as declared" }

structures:
    hdrSt:
        hdr: { varType: pixT, desc: "Header byte" }
__STRUCTURES__
interfaces:
    parentIf:
        desc: "Producer side"
        interfaceType: push_ack
        structures:
            - { structure: __PARENT__, structureType: data_t }
    childIf:
        desc: "Consumer side"
        interfaceType: push_ack
        structures:
            - { structure: __CHILD__, structureType: data_t }

blocks:
    top: { desc: "Top block", hasRtl: false }
    producer:
        desc: "Producer block"
        hasRtl: false
__PRODUCER_PARAMS__
        ports:
            outData: { interface: parentIf, direction: src }
    consumer:
        desc: "Consumer block"
        hasRtl: false
        params: [PIXELS_PER_CLOCK]
        ports:
            inData: { interface: childIf, direction: dst }

instances:
    uTop: { container: top, instanceType: top }
    uProducer: { container: top, instanceType: producer__PRODUCER_VARIANT__ }
    uConsumer: { container: top, instanceType: consumer, variant: consVar }

connections:
    - { interface: parentIf, src: uProducer, srcport: outData, dst: uConsumer, dstport: inData }

parameters:
    consumer:
        consVar:
            PIXELS_PER_CLOCK: 4
__PRODUCER_VARIANT_BINDING__
"""


def _arch(structures, parent, child, parameterizedProducer=False):
    text = (ARCH_TEMPLATE
            .replace('__STRUCTURES__', structures)
            .replace('__PARENT__', parent)
            .replace('__CHILD__', child))
    if parameterizedProducer:
        return (text
                .replace('__PRODUCER_PARAMS__', '        params: [PROD_PIXELS_PER_CLOCK]')
                .replace('__PRODUCER_VARIANT__', ', variant: prodVar')
                .replace('__PRODUCER_VARIANT_BINDING__',
                         '    producer:\n        prodVar:\n            PROD_PIXELS_PER_CLOCK: 4'))
    return (text
            .replace('__PRODUCER_PARAMS__\n', '')
            .replace('__PRODUCER_VARIANT__', '')
            .replace('__PRODUCER_VARIANT_BINDING__', ''))


# Each case: (structures YAML, parent structure, child structure,
# parameterized producer, expected verdict). The consumer is always bound to
# four pixels per clock.
CASES = {
    # The ISP root shape: a non-parameterizable root's pixels[4], spelled
    # through a root constant, against a parameterizable child variant's
    # pixels[PIXELS_PER_CLOCK] bound to 4. The default of 2 is never the
    # value compared.
    'root against bound variant': ("""    rootPixSt:
        pixels: { varType: pixT, arraySize: ROOT_PIXELS_PER_CLOCK, desc: "Pixels" }
    childPixSt:
        pixels: { varType: pixT, arraySize: PIXELS_PER_CLOCK, desc: "Pixels" }
""", 'rootPixSt', 'childPixSt', False, 'fields'),
    # Both ends parameterizable, different root parameters each bound to 4.
    'both bound equal': ("""    prodPixSt:
        pixels: { varType: pixT, arraySize: PROD_PIXELS_PER_CLOCK, desc: "Pixels" }
    childPixSt:
        pixels: { varType: pixT, arraySize: PIXELS_PER_CLOCK, desc: "Pixels" }
""", 'prodPixSt', 'childPixSt', True, 'fields'),
    # The same widths in the same positions under a different field name.
    'names differ': ("""    rootPixSt:
        px: { varType: pixT, arraySize: 4, desc: "Pixels" }
    childPixSt:
        pixels: { varType: pixT, arraySize: PIXELS_PER_CLOCK, desc: "Pixels" }
""", 'rootPixSt', 'childPixSt', False, 'packed'),
    # A nested structure against a scalar of the same name and width.
    'nested against scalar': ("""    rootNestSt:
        head: { subStruct: hdrSt, desc: "Nested header" }
        pixels: { varType: pixT, arraySize: 4, desc: "Pixels" }
    childNestSt:
        head: { varType: pixT, desc: "Flat header" }
        pixels: { varType: pixT, arraySize: PIXELS_PER_CLOCK, desc: "Pixels" }
""", 'rootNestSt', 'childNestSt', False, 'packed'),
    # Equal total width under one name, but 8b[4] against 16b[2]: copying
    # element by element would move the wrong bits.
    'scalar array extents differ': ("""    rootPixSt:
        pixels: { varType: pixT, arraySize: 4, desc: "Pixels" }
    childWideSt:
        pixels: { varType: pix16T, arraySize: 2, desc: "Wide pixels" }
""", 'rootPixSt', 'childWideSt', False, 'packed'),
    # Otherwise the ISP root shape, with a datapath field on both sides.
    'datapath field': ("""    rootDpSt:
        bd: { varType: bdT, generator: datapath, desc: "Datapath backdoor" }
        pixels: { varType: pixT, arraySize: ROOT_PIXELS_PER_CLOCK, desc: "Pixels" }
    childDpSt:
        bd: { varType: bdT, generator: datapath, desc: "Datapath backdoor" }
        pixels: { varType: pixT, arraySize: PIXELS_PER_CLOCK, desc: "Pixels" }
""", 'rootDpSt', 'childDpSt', False, 'packed'),
    # Two fixed declarations with identical storage copy whole.
    'identical storage': ("""    rootPixSt:
        pixels: { varType: pixT, arraySize: 4, desc: "Pixels" }
    otherPixSt:
        samples: { varType: pixT, arraySize: 4, desc: "Pixels" }
""", 'rootPixSt', 'otherPixSt', False, 'direct'),
}


def _verdict(db_path):
    prj = projectOpen(db_path)
    key = next(key for key, row in prj.data['blocks'].items() if row['block'] == 'top')
    blockData = prj.getBlockData(key)
    verdicts = []
    for byChannelType in blockData['connectDouble'].values():
        for value in byChannelType.values():
            for end in value.get('crossInterfaceEnds', []):
                verdicts += [pair['payloadCopy'] for pair in end['thunker']['payloadPairs']]
    assert len(verdicts) == 1, f"expected one adapted payload pair, got {verdicts}"
    return verdicts[0]


def test_case(name):
    structures, parent, child, parameterizedProducer, expected = CASES[name]
    print(f"\nTesting the payloadCopy verdict: {name}")
    db_path, project_path, arch_paths = build_database(
        _arch(structures, parent, child, parameterizedProducer))
    try:
        verdict = _verdict(db_path)
        if verdict != expected:
            print(f"  FAIL: {parent} -> {child} is {verdict}, expected {expected}")
            return False
        print(f"  PASS: {parent} -> {child} is {verdict}")
        return True
    finally:
        cleanup([project_path, db_path] + arch_paths)


# push_ack with a data_t that binds either a structure or a type, so one end
# of a pair can be a structure and the other a type.
TYPE_STRUCT_PROTOCOL = """interface_defs:
    ts_push_ack:
        timing: elastic
        backpressure: { default: true, overridable: false }
        parameters:
            data_t: { datatype: typeStruct }
        signals:
            push: bool
            data: data_t
            ack: bool
        modports:
            src: { inputs: ['ack'], outputs: ['push', 'data'] }
            dst: { inputs: ['push', 'data'], outputs: ['ack'] }
        sc_channel:
            type: 'ts_push_ack'
            multicycle_types: []

"""


def test_mixed_kinds():
    # buildThunkerView reads one kind for both ends of a pair, because make db
    # rejects a structure paired with a type.
    results = []
    for parent, child in (('rootByteSt', 'pix16T'), ('pix16T', 'rootByteSt')):
        print(f"\nTesting that make db rejects {parent} -> {child} on a typeStruct parameter")
        structures = '    rootByteSt:\n        hdr: { varType: pixT, desc: "Header byte" }\n'
        arch = TYPE_STRUCT_PROTOCOL + _arch(structures, parent, child).replace(
            'interfaceType: push_ack', 'interfaceType: ts_push_ack')
        db_path, project_path, arch_paths, result = build_database(arch, expect_success=False)
        try:
            rejected = 'must be the same kind of declaration on both sides' in result.stdout
            print(f"  {'PASS' if rejected else 'FAIL'}: {parent} -> {child} "
                  f"{'is rejected' if rejected else 'failed for another reason:' + result.stdout}")
            results.append(rejected)
        finally:
            cleanup([project_path, db_path] + arch_paths)
    return results


def run_all_tests():
    results = [test_case(name) for name in CASES] + test_mixed_kinds()
    print(f"\n  Passed: {sum(results)}/{len(results)}")
    return 0 if all(results) else 1


if __name__ == '__main__':
    sys.exit(run_all_tests())
