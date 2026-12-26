#!/usr/bin/env python3
"""Optional interface parameters: binding resolution and emitted spelling.

An interface parameter declared `optional: true` in interface_defs may be left
unbound by a declaring interface. `projectOpen.getIntfParamBindings()` still
returns one entry per struct parameter, in interface_defs declaration order, so
an unbound optional payload holds its own slot instead of letting a bound
payload shift left.

The language layers emit that list in the order it was declared, and apply the
emission rule:
  * a trailing run of unbound optional payloads is dropped, so an interface that
    binds nothing optional is spelled exactly as it was before the parameters
    existed (byte identity with the pre-feature generator);
  * an unbound optional payload that still precedes a bound one is a gap and is
    spelled with the C++ absence sentinel `std::monostate`;
  * SystemVerilog associates parameters by name, so it omits every unbound
    optional payload regardless of position.

Where a hand-written template splices another argument group into the payload
list - the Verilated bridge/hdlparam types in a BFM declaration, the whole child
(Down) group in a thunker declaration - the payloads are split at the boundary
between the required group and the optional tail. Optional parameters are
declared last (enforced across the shipped libraries by
test_interface_def_contracts.py), so that boundary is a prefix/suffix cut and
no declared parameter is reordered. The `tail_opt` fixture below exercises that
split with an interface of its own, bound and unbound.
"""

import os
import subprocess
import sys
import tempfile


test_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.dirname(test_dir)
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

from pysrc.processYaml import projectOpen
from _tmp_helpers import temp_dir
import pysrc.intf_gen_utils as intf_gen_utils


# One fixture drives every check. `awNone` binds no optional payload,
# `awGap` binds only the last of axi_write's three (awuser_t, wuser_t,
# buser_t), so the first two are gaps. `awHead` binds only the first
# (awuser_t), leaving wuser_t and buser_t as a trailing unbound run for the
# payload list, but not for the BFM's bridge group, which still needs a bridge
# type per optional ahead of awuser_t's own payload slot. `streamPlain` /
# `streamUser` leave axi4_stream's tuser_t unbound / bound; tuser_t types the
# `tuser` signal, so the unbound case is the one that used to reach the
# boundary width helper with an empty structureKey. The last connection binds
# parent `awGap` to child
# `awNone`, which is a cross-interface bind whose only difference is an optional
# payload bound on one end and unbound on the other.
#
# `tail_opt` is a locally declared interface with the shape the split relies on:
# the required parameters p_a and p_b first, the optional p_opt last. Its
# optional payload types a signal, so it also contributes a Verilated bridge
# type, which is what makes the BFM's spliced argument group visible.
#
# `width4_opt` is a second locally declared interface whose optional parameter
# p_w4 declares `defaultWidth: 4`, so `w4Unbound` exercises the width an
# unbound optional falls back to when that default is not 1.
ARCH_YAML = """interface_defs:
  tail_opt:
    timing: elastic
    backpressure: {default: true, overridable: false}
    parameters:
      p_a: {datatype: struct}
      p_b: {datatype: struct}
      p_opt: {datatype: struct, optional: true}
    signals:
      valid: bool
      ready: bool
      sig_a: p_a
      sig_b: p_b
      sig_opt: p_opt
    modports:
      src:
        inputs: ['ready']
        outputs: ['valid', 'sig_a', 'sig_b', 'sig_opt']
      dst:
        inputs: ['valid', 'sig_a', 'sig_b', 'sig_opt']
        outputs: ['ready']
    sc_channel:
      type: 'tail_opt'
      multicycle_types: []
  width4_opt:
    timing: elastic
    backpressure: {default: true, overridable: false}
    parameters:
      p_a: {datatype: struct}
      p_w4: {datatype: struct, optional: true, defaultWidth: 4}
    signals:
      valid: bool
      ready: bool
      sig_a: p_a
      sig_w4: p_w4
    modports:
      src:
        inputs: ['ready']
        outputs: ['valid', 'sig_a', 'sig_w4']
      dst:
        inputs: ['valid', 'sig_a', 'sig_w4']
        outputs: ['ready']
    sc_channel:
      type: 'width4_opt'
      multicycle_types: []
  type_opt:
    timing: elastic
    backpressure: {default: true, overridable: false}
    parameters:
      p_a: {datatype: struct}
      p_ty: {datatype: type, optional: true, defaultWidth: 4}
    signals:
      valid: bool
      ready: bool
      sig_a: p_a
      sig_ty: p_ty
    modports:
      src:
        inputs: ['ready']
        outputs: ['valid', 'sig_a', 'sig_ty']
      dst:
        inputs: ['valid', 'sig_a', 'sig_ty']
        outputs: ['ready']
    sc_channel:
      type: 'type_opt'
      multicycle_types: []
  typeStruct_opt:
    timing: elastic
    backpressure: {default: true, overridable: false}
    parameters:
      p_a: {datatype: struct}
      p_ts: {datatype: typeStruct}
    signals:
      valid: bool
      ready: bool
      sig_a: p_a
      sig_ts: p_ts
    modports:
      src:
        inputs: ['ready']
        outputs: ['valid', 'sig_a', 'sig_ts']
      dst:
        inputs: ['valid', 'sig_a', 'sig_ts']
        outputs: ['ready']
    sc_channel:
      type: 'typeStruct_opt'
      multicycle_types: []

constants:
  ADDR_WIDTH: {value: 32, desc: "Address width"}
  DATA_WIDTH: {value: 32, desc: "Data width"}
  STRB_WIDTH: {value: 4, desc: "Write strobe width"}
  USER_WIDTH: {value: 8, desc: "User sideband width"}
  ID_WIDTH: {value: 4, desc: "Stream id width"}

types:
  addrT: {width: ADDR_WIDTH, desc: "Address"}
  dataT: {width: DATA_WIDTH, desc: "Data"}
  strbT: {width: STRB_WIDTH, desc: "Strobe"}
  userT: {width: USER_WIDTH, desc: "User sideband"}
  idT: {width: ID_WIDTH, desc: "Stream id"}
  idType9: {width: 9, desc: "A 9-bit datatype: type payload"}
  qosT: {width: 4, desc: "AXI4 QoS identifier"}

variables:
  addr: {type: addrT, desc: "Address"}
  data: {type: dataT, desc: "Data"}
  strb: {type: strbT, desc: "Strobe"}
  user: {type: userT, desc: "User sideband"}
  id: {type: idT, desc: "Stream id"}
  qos: {type: qosT, desc: "QoS identifier"}

structures:
  awAddrSt: {addr: {}}
  awDataSt: {data: {}}
  awStrbSt: {strb: {}}
  userSt: {user: {}}
  idSt: {id: {}}
  qosSt: {qos: {}}

interfaces:
  awNone:
    interfaceType: axi_write
    desc: "axi_write binding no optional payload"
    structures:
      - {structure: awAddrSt, structureType: addr_t}
      - {structure: awDataSt, structureType: data_t}
      - {structure: awStrbSt, structureType: strb_t}
  awGap:
    interfaceType: axi_write
    desc: "axi_write binding only the last optional payload"
    structures:
      - {structure: awAddrSt, structureType: addr_t}
      - {structure: awDataSt, structureType: data_t}
      - {structure: awStrbSt, structureType: strb_t}
      - {structure: userSt, structureType: buser_t}
  awHead:
    interfaceType: axi_write
    desc: "axi_write binding only the first optional payload"
    structures:
      - {structure: awAddrSt, structureType: addr_t}
      - {structure: awDataSt, structureType: data_t}
      - {structure: awStrbSt, structureType: strb_t}
      - {structure: userSt, structureType: awuser_t}
  arNone:
    interfaceType: axi_read
    desc: "axi_read binding no optional payload"
    structures:
      - {structure: awAddrSt, structureType: addr_t}
      - {structure: awDataSt, structureType: data_t}
  arQos:
    interfaceType: axi_read
    desc: "axi_read binding only arqos_t, so id_t is a gap"
    structures:
      - {structure: awAddrSt, structureType: addr_t}
      - {structure: awDataSt, structureType: data_t}
      - {structure: qosSt, structureType: arqos_t}
  streamPlain:
    interfaceType: axi4_stream
    desc: "axi4_stream leaving tuser unbound"
    structures:
      - {structure: awDataSt, structureType: tdata_t}
      - {structure: idSt, structureType: tid_t}
      - {structure: idSt, structureType: tdest_t}
  streamUser:
    interfaceType: axi4_stream
    desc: "axi4_stream binding tuser"
    structures:
      - {structure: awDataSt, structureType: tdata_t}
      - {structure: idSt, structureType: tid_t}
      - {structure: idSt, structureType: tdest_t}
      - {structure: userSt, structureType: tuser_t}
  tailBound:
    interfaceType: tail_opt
    desc: "tail_opt binding its optional tail"
    structures:
      - {structure: awAddrSt, structureType: p_a}
      - {structure: awDataSt, structureType: p_b}
      - {structure: userSt, structureType: p_opt}
  tailUnbound:
    interfaceType: tail_opt
    desc: "tail_opt leaving its optional tail unbound"
    structures:
      - {structure: awAddrSt, structureType: p_a}
      - {structure: awDataSt, structureType: p_b}
  w4Unbound:
    interfaceType: width4_opt
    desc: "width4_opt leaving its defaultWidth: 4 optional unbound"
    structures:
      - {structure: awAddrSt, structureType: p_a}
  typeStructBoundToStruct:
    interfaceType: typeStruct_opt
    desc: "typeStruct_opt binding its typeStruct payload to a structure"
    structures:
      - {structure: awAddrSt, structureType: p_a}
      - {structure: userSt, structureType: p_ts}
  typeStructBoundToType:
    interfaceType: typeStruct_opt
    desc: "typeStruct_opt binding its typeStruct payload to a type"
    structures:
      - {structure: awAddrSt, structureType: p_a}
      - {structure: idType9, structureType: p_ts}
  typeBound:
    interfaceType: type_opt
    desc: "type_opt binding its datatype: type payload to a 9-bit type"
    structures:
      - {structure: awAddrSt, structureType: p_a}
      - {structure: idType9, structureType: p_ty}
  typeUnbound:
    interfaceType: type_opt
    desc: "type_opt leaving its datatype: type payload unbound"
    structures:
      - {structure: awAddrSt, structureType: p_a}

blocks:
  top: {desc: "Top block"}
  producer: {desc: "Producer block"}
  consumer:
    desc: "Consumer block"
    ports:
      inAwGap: {interface: awGap, direction: dst}
      inAwHead: {interface: awHead, direction: dst}
      inAwNone: {interface: awNone, direction: dst}
      inArNone: {interface: arNone, direction: dst}
      inArQos: {interface: arQos, direction: dst}
      inStreamPlain: {interface: streamPlain, direction: dst}
      inStreamUser: {interface: streamUser, direction: dst}
      inAwCross: {interface: awNone, direction: dst}
      inTailBound: {interface: tailBound, direction: dst}
      inTailUnbound: {interface: tailUnbound, direction: dst}
      inW4Unbound: {interface: w4Unbound, direction: dst}
      inTypeBound: {interface: typeBound, direction: dst}
      inTypeUnbound: {interface: typeUnbound, direction: dst}
      inTypeStructBoundToStruct: {interface: typeStructBoundToStruct, direction: dst}
      inTypeStructBoundToType: {interface: typeStructBoundToType, direction: dst}

instances:
  uTop: {container: top, instanceType: top}
  uProducer: {container: top, instanceType: producer}
  uConsumer: {container: top, instanceType: consumer}

connections:
  - {interface: awGap, src: uProducer, srcport: outAwGap, dst: uConsumer, dstport: inAwGap}
  - {interface: awHead, src: uProducer, srcport: outAwHead, dst: uConsumer, dstport: inAwHead}
  - {interface: awNone, src: uProducer, srcport: outAwNone, dst: uConsumer, dstport: inAwNone}
  - {interface: arNone, src: uProducer, srcport: outArNone, dst: uConsumer, dstport: inArNone}
  - {interface: arQos, src: uProducer, srcport: outArQos, dst: uConsumer, dstport: inArQos}
  - {interface: streamPlain, src: uProducer, srcport: outStreamPlain, dst: uConsumer, dstport: inStreamPlain}
  - {interface: streamUser, src: uProducer, srcport: outStreamUser, dst: uConsumer, dstport: inStreamUser}
  - {interface: awGap, src: uProducer, srcport: outAwCross, dst: uConsumer, dstport: inAwCross}
  - {interface: tailBound, src: uProducer, srcport: outTailBound, dst: uConsumer, dstport: inTailBound}
  - {interface: tailUnbound, src: uProducer, srcport: outTailUnbound, dst: uConsumer, dstport: inTailUnbound}
  - {interface: w4Unbound, src: uProducer, srcport: outW4Unbound, dst: uConsumer, dstport: inW4Unbound}
  - {interface: typeBound, src: uProducer, srcport: outTypeBound, dst: uConsumer, dstport: inTypeBound}
  - {interface: typeUnbound, src: uProducer, srcport: outTypeUnbound, dst: uConsumer, dstport: inTypeUnbound}
  - {interface: typeStructBoundToStruct, src: uProducer, srcport: outTypeStructBoundToStruct, dst: uConsumer, dstport: inTypeStructBoundToStruct}
  - {interface: typeStructBoundToType, src: uProducer, srcport: outTypeStructBoundToType, dst: uConsumer, dstport: inTypeStructBoundToType}
"""


PROJECT_YAML = """projectName: optional_intf_params_test
yamlFormat: 2
topInstance: uTop

dirs:
  root: ..

projectFiles:
  - {arch_name}
"""


FAILURES = []


def check(condition, message):
    if condition:
        print(f"  PASS: {message}")
    else:
        print(f"  FAIL: {message}")
        FAILURES.append(message)


def check_equal(actual, expected, message):
    check(actual == expected, f"{message}: expected {expected!r}, got {actual!r}")


def create_test_files():
    arch_fd, arch_path = tempfile.mkstemp(
        suffix='.yaml', prefix='optional_params_', dir=test_dir)
    os.close(arch_fd)
    with open(arch_path, 'w') as f:
        f.write(ARCH_YAML)

    project_fd, project_path = tempfile.mkstemp(
        suffix='_project.yaml', prefix='optional_params_proj_', dir=test_dir)
    os.close(project_fd)
    with open(project_path, 'w') as f:
        f.write(PROJECT_YAML.format(arch_name=os.path.basename(arch_path)))

    return project_path, arch_path


def build_database():
    """Build the fixture database. Returns (db_path, project_path, arch_path)."""
    project_path, arch_path = create_test_files()
    db_path = tempfile.mktemp(suffix='.db', dir=test_dir)
    try:
        env = os.environ.copy()
        env['NO_COLOR'] = '1'
        result = subprocess.run(
            [sys.executable, os.path.join(base_dir, 'arch2code.py'),
             '--yaml', project_path, '--db', db_path],
            capture_output=True, text=True, timeout=120, cwd=base_dir, env=env)
        if result.returncode != 0:
            raise RuntimeError(
                f"Failed to build database:\n"
                f"STDOUT: {result.stdout}\nSTDERR: {result.stderr}")
        return db_path, project_path, arch_path
    except Exception:
        cleanup((project_path, arch_path, db_path))
        raise


def cleanup(paths):
    for path in paths:
        if path and os.path.exists(path):
            os.unlink(path)


def interface_row(proj, name):
    for row in proj.data['interfaces'].values():
        if row['interface'] == name:
            return row
    raise KeyError(name)


def bindings_for(proj, name):
    """The ordered payload bindings of the named interface.

    getIntfParamBindings is a pure function of the interface definition and the
    declared payload list, both of which a caller already holds.
    """
    row = interface_row(proj, name)
    return proj.getIntfParamBindings(
        proj.data['interface_defs'][row['interfaceTypeKey']], row['structures'])


def binding_tuples(bindings):
    return [(b['structureType'], b['structure'],
             bool(b['isOptional']), bool(b['isNull']))
            for b in bindings]


def template_args(decl):
    """The positional template arguments of an emitted declaration.

    An `sc_bv<N>` argument carries its own angle brackets, so mask them before
    splitting the argument list on commas.
    """
    args = decl.split('<', 1)[1].rsplit('>', 1)[0]
    return [a.strip() for a in args.replace('sc_bv<', 'sc_bv@').split(',')]


def cross_interface_end(top):
    """The single flagged cross-interface end of the fixture's connections."""
    ends = []
    for conns in top['connectDouble'].values():
        for conn in conns.values():
            ends.extend(conn.get('crossInterfaceEnds') or [])
    return ends[0] if len(ends) == 1 else None


def port_data(block_data, port_name):
    for port_group in block_data['ports'].values():
        if port_name in port_group:
            return port_group[port_name]
    raise KeyError(port_name)


def sc_mp(proj, block_data, port_name):
    return intf_gen_utils.sc_gen_modport_signal_blast(
        port_data(block_data, port_name), proj, block_data)


def sv_mp(proj, block_data, port_name):
    return intf_gen_utils.sv_gen_modport_signal_blast(
        port_data(block_data, port_name), proj, block_data)


def test_binding_list_shape(proj):
    """Resolution is full length: an unbound optional keeps its own slot."""
    print("\n[bindings] getIntfParamBindings returns every struct parameter")

    check_equal(
        binding_tuples(bindings_for(proj, 'awGap')),
        [('addr_t', 'awAddrSt', False, False),
         ('data_t', 'awDataSt', False, False),
         ('strb_t', 'awStrbSt', False, False),
         ('awuser_t', '', True, True),
         ('wuser_t', '', True, True),
         ('buser_t', 'userSt', True, False),
         ('id_t', '', True, True),
         ('awqos_t', '', True, True)],
        "awGap bindings keep the two unbound optionals ahead of the bound one")

    check_equal(
        binding_tuples(bindings_for(proj, 'awNone')),
        [('addr_t', 'awAddrSt', False, False),
         ('data_t', 'awDataSt', False, False),
         ('strb_t', 'awStrbSt', False, False),
         ('awuser_t', '', True, True),
         ('wuser_t', '', True, True),
         ('buser_t', '', True, True),
         ('id_t', '', True, True),
         ('awqos_t', '', True, True)],
        "awNone bindings still carry all three unbound optionals")

    check_equal(
        binding_tuples(bindings_for(proj, 'streamPlain')),
        [('tdata_t', 'awDataSt', False, False),
         ('tid_t', 'idSt', False, False),
         ('tdest_t', 'idSt', False, False),
         ('tuser_t', '', True, True)],
        "streamPlain bindings mark the unbound tuser_t isNull")

    # An unbound optional names no structure, so nothing downstream may index
    # prj.data['structures'] with its structureKey.
    unbound = [b for b in bindings_for(proj, 'awGap')
               if b['isNull']]
    check(all(b['structureKey'] == '' for b in unbound),
          "unbound optional bindings carry an empty structureKey")


def test_declaration_order_is_the_view_contract(proj):
    """The view returns one entry per declared parameter, in declared order."""
    print("\n[order] bindings come back in interface_defs declaration order")

    check_equal(
        binding_tuples(bindings_for(proj, 'tailBound')),
        [('p_a', 'awAddrSt', False, False),
         ('p_b', 'awDataSt', False, False),
         ('p_opt', 'userSt', True, False)],
        "tailBound bindings come back in declaration order p_a, p_b, p_opt")

    check_equal(
        binding_tuples(bindings_for(proj, 'tailUnbound')),
        [('p_a', 'awAddrSt', False, False),
         ('p_b', 'awDataSt', False, False),
         ('p_opt', '', True, True)],
        "tailUnbound keeps the unbound optional in its declared position")

    check_equal(
        [b['structureType']
         for b in bindings_for(proj, 'tailUnbound')
         if b['isNull']],
        ['p_opt'],
        "the unbound optional tail is the only isNull entry")


def test_optional_tail_split_by_consumers(proj, consumer):
    """The consumers split the payload list at the required/optional boundary.

    A channel or port emits the declared order unchanged. A BFM splices its
    whole Verilated bridge group at the boundary, which is the only reason the
    split exists; nothing is reordered on either side of it.
    """
    print("\n[split] the BFM splices its bridge group at the optional boundary")
    bound = sc_mp(proj, consumer, 'inTailBound')

    check_equal(bound['port_decl'],
                'tail_opt_in<awAddrSt, awDataSt, userSt> inTailBound;',
                "the port emits the declared payload order")
    check_equal(bound['channel_decl'],
                'tail_opt_channel<awAddrSt, awDataSt, userSt> inTailBound;',
                "the channel emits the declared payload order")
    check_equal(bound['hdl_if_decl'],
                'tail_opt_hdl_if<sc_bv<32>, sc_bv<32>, sc_bv<8>> inTailBound_hdl_inst;',
                "the bridge types follow the same declared order")
    check_equal(bound['bfm_decl'],
                'tail_opt_dst_bfm<awAddrSt, awDataSt, sc_bv<32>, sc_bv<32>, '
                'sc_bv<8>, userSt> inTailBound_bfm_inst;',
                "the BFM emits required payloads, the bridge group, then the "
                "optional tail")

    # The split is a prefix/suffix cut of the declared list: dropping the
    # spliced bridge group from the BFM leaves the channel's argument order.
    bfm_args = template_args(bound['bfm_decl'])
    check_equal([a for a in bfm_args if not a.startswith('sc_bv')],
                template_args(bound['channel_decl']),
                "the BFM payload arguments are the channel's, in the same order")

    # The unbound optional is a trailing unbound run of one, so it is dropped
    # rather than sentinel-filled in the port and channel argument lists.
    unbound = sc_mp(proj, consumer, 'inTailUnbound')
    check_equal(unbound['port_decl'],
                'tail_opt_in<awAddrSt, awDataSt> inTailUnbound;',
                "an unbound optional tail is dropped from the port")
    check_equal(unbound['channel_decl'],
                'tail_opt_channel<awAddrSt, awDataSt> inTailUnbound;',
                "an unbound optional tail is dropped from the channel too")
    check_equal(unbound['bfm_decl'],
                'tail_opt_dst_bfm<awAddrSt, awDataSt, sc_bv<32>, sc_bv<32>, '
                'bool> inTailUnbound_bfm_inst;',
                "an unbound optional tail still occupies its bridge slot in "
                "the BFM")
    check(intf_gen_utils.SC_NULL_PAYLOAD_TYPE not in unbound['port_decl'],
          "a trailing unbound optional needs no absence sentinel")

    # SystemVerilog associates by name, so it follows the same order and omits
    # the unbound optional entirely.
    check_equal(sv_mp(proj, consumer, 'inTailBound')['intf_decl'],
                'tail_opt_if #(.p_a(awAddrSt), .p_b(awDataSt), .p_opt(userSt)) '
                'inTailBound();',
                "named association follows declaration order")
    check_equal(sv_mp(proj, consumer, 'inTailUnbound')['intf_decl'],
                'tail_opt_if #(.p_a(awAddrSt), .p_b(awDataSt)) inTailUnbound();',
                "an unbound optional gets no named association")


def test_gap_filled_with_sentinel(proj, consumer):
    """An unbound optional before a bound one is spelled std::monostate.

    Each of axi_write's three optional payloads types an interface signal, so
    each also contributes a Verilated bridge type to the spliced group. A gap
    holds its slot in both groups: as the absence sentinel among the payloads,
    and as the one-bit placeholder among the bridge types.
    """
    print("\n[gap] unbound optional preceding a bound one fills its slot")
    sc = sc_mp(proj, consumer, 'inAwGap')

    check_equal(
        sc['port_decl'],
        'axi_write_in<awAddrSt, awDataSt, awStrbSt, std::monostate, '
        'std::monostate, userSt> inAwGap;',
        "awGap SystemC port fills awuser_t/wuser_t with the absence sentinel")
    check_equal(
        sc['channel_decl'],
        'axi_write_channel<awAddrSt, awDataSt, awStrbSt, std::monostate, '
        'std::monostate, userSt> inAwGap;',
        "awGap SystemC channel fills the same two slots")
    check_equal(
        sc['hdl_if_decl'],
        'axi_write_hdl_if<sc_bv<32>, sc_bv<32>, sc_bv<4>, bool, bool, '
        'sc_bv<8>> inAwGap_hdl_inst;',
        "awGap bridge carries a placeholder bit per gap and buser_t's width")
    check_equal(
        sc['bfm_decl'],
        'axi_write_dst_bfm<awAddrSt, awDataSt, awStrbSt, sc_bv<32>, sc_bv<32>, '
        'sc_bv<4>, bool, bool, sc_bv<8>, sc_bv<4>, std::monostate, '
        'std::monostate, userSt> inAwGap_bfm_inst;',
        "awGap BFM fills the gaps after the Verilated bridge group")

    # Both AXI4 USER sidebands of a read interface reach the HDL boundary the
    # same way the stream's TUSER does.
    plain = sv_mp(proj, consumer, 'inAwNone')
    check('input bit inAwNone_awuser' in plain['ports'],
          "an unbound awuser_t blasts to a single-bit placeholder port")
    check('output bit inAwNone_buser' in plain['ports'],
          "an unbound buser_t blasts to a single-bit placeholder port on the "
          "response channel, which travels the other way")
    user = sv_mp(proj, consumer, 'inAwGap')
    check('output bit [7:0] inAwGap_buser' in user['ports'],
          "a bound buser_t blasts to its structure width")


def test_trailing_optional_omitted(proj, consumer):
    """A trailing run of unbound optionals is dropped, not sentinel-filled.

    The port and channel argument lists are the exact ones the generator
    produced before axi_write gained its three optional user payloads; the
    BFM's bridge group still carries a placeholder per unbound optional,
    because that group precedes the payload group in its declaration.
    """
    print("\n[trailing] unbound trailing optionals are omitted entirely")
    sc = sc_mp(proj, consumer, 'inAwNone')

    check_equal(sc['port_decl'],
                'axi_write_in<awAddrSt, awDataSt, awStrbSt> inAwNone;',
                "awNone SystemC port is spelled as it was pre-feature")
    check_equal(sc['channel_decl'],
                'axi_write_channel<awAddrSt, awDataSt, awStrbSt> inAwNone;',
                "awNone SystemC channel is spelled as it was pre-feature")
    check_equal(sc['bfm_decl'],
                'axi_write_dst_bfm<awAddrSt, awDataSt, awStrbSt, sc_bv<32>, '
                'sc_bv<32>, sc_bv<4>, bool, bool, bool, sc_bv<4>> '
                'inAwNone_bfm_inst;',
                "awNone BFM carries a placeholder for each unbound sideband "
                "bridge")
    check(intf_gen_utils.SC_NULL_PAYLOAD_TYPE not in sc['port_decl'],
          "no absence sentinel appears when every unbound optional is trailing")

    stream = sc_mp(proj, consumer, 'inStreamPlain')
    check_equal(stream['port_decl'],
                'axi4_stream_in<awDataSt, idSt, idSt> inStreamPlain;',
                "streamPlain SystemC port omits the trailing tuser_t")
    check_equal(stream['hdl_if_decl'],
                'axi4_stream_hdl_if<sc_bv<32>, sc_bv<4>, sc_bv<4>, sc_bv<4>, '
                'sc_bv<4>> inStreamPlain_hdl_inst;',
                "streamPlain bridge omits the trailing tuser_t bridge type")


def test_head_bound_keeps_bfm_bridge_group_whole(proj, consumer):
    """Binding only the FIRST optional payload still fills the whole bridge group.

    awHead binds awuser_t and leaves wuser_t/buser_t unbound, so the trimmed
    payload tail is just awuser_t: the SystemC port/channel are spelled exactly
    as awNone's trailing-trim rule would spell them, one payload longer. The
    BFM is different: trimming the bridge group the same way would leave it one
    argument short, which would shift awuser_t's own VL_ bridge slot onto
    wuser_t's, so the BFM must carry a bridge type for every optional, bound or
    not, ahead of the payload.
    """
    print("\n[head] binding only the first optional keeps the bridge group whole")
    sc = sc_mp(proj, consumer, 'inAwHead')

    check_equal(sc['port_decl'],
                'axi_write_in<awAddrSt, awDataSt, awStrbSt, userSt> inAwHead;',
                "awHead SystemC port keeps the trailing trim, one payload longer")
    check_equal(sc['channel_decl'],
                'axi_write_channel<awAddrSt, awDataSt, awStrbSt, userSt> '
                'inAwHead;',
                "awHead SystemC channel keeps the same trailing trim")
    check_equal(sc['bfm_decl'],
                'axi_write_dst_bfm<awAddrSt, awDataSt, awStrbSt, sc_bv<32>, '
                'sc_bv<32>, sc_bv<4>, sc_bv<8>, bool, bool, sc_bv<4>, '
                'userSt> inAwHead_bfm_inst;',
                "awHead BFM carries the complete bridge group before the "
                "payload, placeholders and all")


def test_unbound_optional_signal_blast(proj, consumer):
    """A signal typed by an unbound optional never reaches the width helper.

    axi4_stream's `tuser` signal is typed by the optional `tuser_t`. When that
    parameter is unbound the binding names no structure, so the boundary blast
    must spell the signal as the one-bit placeholder rather than looking a
    structure up by an empty structureKey.
    """
    print("\n[structureKey] signal typed by an unbound optional stays one bit")
    try:
        plain = sv_mp(proj, consumer, 'inStreamPlain')
    except KeyError as exc:
        # A structure lookup on the unbound payload's empty structureKey.
        check(False, "unbound tuser_t must not be looked up as a structure "
                     f"(KeyError {exc})")
        return
    user = sv_mp(proj, consumer, 'inStreamUser')

    check('input bit inStreamPlain_tuser' in plain['ports'],
          "unbound tuser_t blasts to a single-bit placeholder port")
    check('input bit [7:0] inStreamUser_tuser' in user['ports'],
          "bound tuser_t blasts to its structure width")

    # The SystemC bridge takes the same decision for the same signal.
    check_equal(sc_mp(proj, consumer, 'inStreamUser')['hdl_if_decl'],
                'axi4_stream_hdl_if<sc_bv<32>, sc_bv<4>, sc_bv<4>, sc_bv<4>, '
                'sc_bv<4>, sc_bv<8>> inStreamUser_hdl_inst;',
                "bound tuser_t contributes its width to the Verilated bridge")


def test_optional_tail_after_hdlparam_group(proj, consumer):
    """The BFM splices the whole Verilated group at the optional boundary.

    axi4_stream declares two hdlparams (tstrb_t, tkeep_t) that contribute
    positional bridge arguments of their own, so the spliced group is wider than
    the payloads it is derived from and the boundary is unambiguous.
    """
    print("\n[split] optional payloads follow the hdlparam group in a BFM")
    sc = sc_mp(proj, consumer, 'inStreamUser')

    check_equal(
        sc['bfm_decl'],
        'axi4_stream_dst_bfm<awDataSt, idSt, idSt, sc_bv<32>, sc_bv<4>, '
        'sc_bv<4>, sc_bv<4>, sc_bv<4>, sc_bv<8>, userSt> inStreamUser_bfm_inst;',
        "streamUser BFM emits userSt after both hdlparam bridge types")

    args = template_args(sc['bfm_decl'])
    check_equal(args[-1], 'userSt',
                "the optional payload is the last BFM template argument")
    check_equal(args[:3], ['awDataSt', 'idSt', 'idSt'],
                "the required payloads remain the leading BFM arguments")


def test_thunker_split_and_gap(proj, top):
    """A thunker emits up-required, down-required, the direct-copy verdicts,
    up-optional, down-optional.

    The cross-interface bind pairs parent `awGap` with child `awNone`. The view
    hands each side its own full-length binding list in declaration order; the
    SystemC layer splits both at their optional boundary and splices them into
    the order the hand-written template declares, then drops only the trailing
    unbound run, so the parent's bound buser_t keeps its slot behind two
    sentinels while the child's three unbound optionals fall off the end. One
    verdict bool per required pair sits between the required and optional
    groups; both sides bind the same three declarations here, so every verdict
    is true. Every bound payload is spelled qualified by its context namespace.
    """
    print("\n[thunker] each side is split at its own optional boundary")
    flagged = cross_interface_end(top)
    if flagged is None:
        check(False, "exactly one cross-interface bind is flagged on the fixture")
        return

    # The view keeps both sides full length and in declared order; the emitted
    # spelling below is what proves the split and the interleave.
    payloads = [(p['side'], p['structureType'], p['isOptional'], p['isNull'])
                for p in flagged['thunker']['payloads']]
    check_equal(
        payloads,
        [('parent', 'addr_t', False, False), ('parent', 'data_t', False, False),
         ('parent', 'strb_t', False, False), ('parent', 'awuser_t', True, True),
         ('parent', 'wuser_t', True, True), ('parent', 'buser_t', True, False),
         ('parent', 'id_t', True, True), ('parent', 'awqos_t', True, True),
         ('child', 'addr_t', False, False), ('child', 'data_t', False, False),
         ('child', 'strb_t', False, False), ('child', 'awuser_t', True, True),
         ('child', 'wuser_t', True, True), ('child', 'buser_t', True, True),
         ('child', 'id_t', True, True), ('child', 'awqos_t', True, True)],
        "thunker view carries each side's full binding list in declared order")
    check_equal([pair['directCopy'] for pair in flagged['thunker']['payloadPairs']],
                [True, True, True],
                "one direct-copy verdict per required pair, true for identical declarations")

    # Bound payloads are spelled qualified by the namespace of the context that
    # declares them (the fixture's single arch file).
    context = proj.data['structures'][flagged['thunker']['payloads'][0]['structureKey']]['_context']
    ns = intf_gen_utils.cpp_namespace_name(proj.contextModuleIdentity[context])
    decls = intf_gen_utils.sc_declare_thunkers(top, proj, '', top)
    check_equal(
        decls,
        [f'axi_write_port_thunker<{ns}::awAddrSt, {ns}::awDataSt, {ns}::awStrbSt, '
         f'{ns}::awAddrSt, {ns}::awDataSt, {ns}::awStrbSt, true, true, true, '
         f'std::monostate, std::monostate, {ns}::userSt> '
         'thunker_outAwCross_uConsumer;'],
        "the emitted thunker is up-required, down-required, verdicts, up-optional, "
        "with the child's trailing unbound run dropped")

    # The interleave is a prefix/suffix cut of each side's declared list: the
    # emitted arguments are the parent's required group, then the child's, then
    # the verdicts, then the parent's optional group. Reading the groups back
    # off the declaration keeps this coupled to the spelling the C++ template
    # requires.
    args = template_args(decls[0])
    check_equal(args[:3], [f'{ns}::awAddrSt', f'{ns}::awDataSt', f'{ns}::awStrbSt'],
                "the up-side required payloads lead the thunker arguments")
    check_equal(args[3:6], [f'{ns}::awAddrSt', f'{ns}::awDataSt', f'{ns}::awStrbSt'],
                "the down-side required payloads follow, before any optional")
    check_equal(args[6:9], ['true', 'true', 'true'],
                "the direct-copy verdicts follow the required groups")
    check_equal(args[9:], ['std::monostate', 'std::monostate', f'{ns}::userSt'],
                "the up-side optional group follows the verdicts, with "
                "its gaps sentinel-filled")


def test_default_width_four_optional(proj, consumer):
    """An unbound optional's defaultWidth types the signals it defaults to.

    width4_opt declares p_w4 with defaultWidth: 4; w4Unbound leaves it unbound.
    The bridge and boundary port take that four-bit width instead of the
    width-1 fallback the other fixtures exercise, while the payload lists it
    would otherwise appear in still drop the trailing unbound run exactly as
    the width-1 case does.
    """
    print("\n[defaultWidth] an unbound optional with defaultWidth: 4 types its "
          "signals four bits wide")
    sc = sc_mp(proj, consumer, 'inW4Unbound')

    check_equal(sc['port_decl'],
                'width4_opt_in<awAddrSt> inW4Unbound;',
                "the trailing unbound optional is still dropped from the port")
    check_equal(sc['channel_decl'],
                'width4_opt_channel<awAddrSt> inW4Unbound;',
                "and from the channel")
    check_equal(sc['bfm_decl'],
                'width4_opt_dst_bfm<awAddrSt, sc_bv<32>, sc_bv<4>> '
                'inW4Unbound_bfm_inst;',
                "the BFM bridge group carries defaultWidth's sc_bv<4>, not the "
                "width-1 placeholder")

    sv = sv_mp(proj, consumer, 'inW4Unbound')
    check('input bit [3:0] inW4Unbound_sig_w4' in sv['ports'],
          "the boundary port is defaultWidth wide")
    check('.p_w4(' not in sv['intf_decl'],
          "the unbound optional gets no named association")


def test_type_datatype_optional_payload(proj, consumer):
    """A `datatype: type` payload spells its width as a second template argument.

    type_opt's p_ty is a datatype: type parameter, optional, defaultWidth: 4,
    bound to the 9-bit type idType9. Bound, it is spelled as a (name, width)
    pair rather than the single name a struct payload spells; unbound, it is
    the interface's only optional parameter and therefore trailing, so it is
    dropped from the port/channel exactly as a struct payload would be, while
    the BFM's bridge group still carries its defaultWidth: 4.
    """
    print("\n[type] a datatype: type payload spells (name, width)")
    bound = sc_mp(proj, consumer, 'inTypeBound')
    check_equal(bound['port_decl'],
                'type_opt_in<awAddrSt, idType9, 9> inTypeBound;',
                "a bound type payload is spelled as its name and width")
    check_equal(bound['channel_decl'],
                'type_opt_channel<awAddrSt, idType9, 9> inTypeBound;',
                "the channel spells the same two arguments")
    check_equal(bound['hdl_if_decl'],
                'type_opt_hdl_if<sc_bv<32>, sc_bv<9>> inTypeBound_hdl_inst;',
                "the bridge carries the type's own width")

    unbound = sc_mp(proj, consumer, 'inTypeUnbound')
    check_equal(unbound['port_decl'],
                'type_opt_in<awAddrSt> inTypeUnbound;',
                "an unbound trailing type payload is dropped, not sentinel-filled")
    check_equal(unbound['channel_decl'],
                'type_opt_channel<awAddrSt> inTypeUnbound;',
                "and from the channel")
    check_equal(unbound['bfm_decl'],
                'type_opt_dst_bfm<awAddrSt, sc_bv<32>, sc_bv<4>> inTypeUnbound_bfm_inst;',
                "the BFM bridge group still carries the parameter's defaultWidth: 4")

    sv_bound = sv_mp(proj, consumer, 'inTypeBound')
    check_equal(sv_bound['intf_decl'],
                'type_opt_if #(.p_a(awAddrSt), .p_ty(idType9)) inTypeBound();',
                "the bound type payload is associated by name, like a struct payload")
    check('input bit [8:0] inTypeBound_sig_ty' in sv_bound['ports'],
          "the boundary port is the bound type's own 9-bit width")

    sv_unbound = sv_mp(proj, consumer, 'inTypeUnbound')
    check('.p_ty(' not in sv_unbound['intf_decl'],
          "an unbound type payload gets no named association")
    check('input bit [3:0] inTypeUnbound_sig_ty' in sv_unbound['ports'],
          "an unbound type payload's boundary port falls back to defaultWidth: 4")


def test_typestruct_datatype_arity_follows_datatype_not_kind(proj, consumer):
    """A `datatype: typeStruct` payload always spells two arguments.

    typeStruct_opt's p_ts declares `datatype: typeStruct`, so it accepts a
    binding to either a structures row or a types row. Bound to a structure
    (typeStructBoundToStruct), it is named and widthed exactly as a struct
    payload would be, just paired with that structure's own width as a second
    argument; bound to a type (typeStructBoundToType), it spells like any
    other type payload. Arity is two either way, driven by the parameter's
    declared datatype, not by which kind it happens to be bound to.
    """
    print("\n[typeStruct] a datatype: typeStruct payload always spells two "
          "arguments, whichever kind it is bound to")
    toStruct = sc_mp(proj, consumer, 'inTypeStructBoundToStruct')
    check_equal(toStruct['port_decl'],
                'typeStruct_opt_in<awAddrSt, userSt, 8> inTypeStructBoundToStruct;',
                "bound to a structure, the payload is spelled as the "
                "structure's name and its own width")
    check_equal(toStruct['channel_decl'],
                'typeStruct_opt_channel<awAddrSt, userSt, 8> inTypeStructBoundToStruct;',
                "the channel spells the same two arguments")

    toType = sc_mp(proj, consumer, 'inTypeStructBoundToType')
    check_equal(toType['port_decl'],
                'typeStruct_opt_in<awAddrSt, idType9, 9> inTypeStructBoundToType;',
                "bound to a type, the payload is spelled as the type's name "
                "and its own width")
    check_equal(toType['channel_decl'],
                'typeStruct_opt_channel<awAddrSt, idType9, 9> inTypeStructBoundToType;',
                "the channel spells the same two arguments")

    check_equal(sv_mp(proj, consumer, 'inTypeStructBoundToStruct')['intf_decl'],
                'typeStruct_opt_if #(.p_a(awAddrSt), .p_ts(userSt)) '
                'inTypeStructBoundToStruct();',
                "SystemVerilog associates a typeStruct payload by name like "
                "any other payload")


def test_typestruct_datatype_rejects_mismatched_kind():
    """A `datatype: struct`/`datatype: type` parameter still rejects the
    other kind; only `typeStruct` accepts either.

    `interfaces.structures.structure` is declared `typeStruct(field,
    parameterDatatype)`, so binding a type to a struct-only parameter is
    rejected by the typeStruct primitive itself (resolveTypeStruct), not by a
    post hook: the build fails with the primitive's own "accepts only a
    structure" message.
    """
    print("\n[negative] a type bound to a datatype: struct parameter is rejected")
    with temp_dir(prefix='optional_params_negative_') as tmpdir:
        projDir = os.path.join(tmpdir, 'proj')
        os.makedirs(projDir)
        with open(os.path.join(projDir, 'arch.yaml'), 'w') as f:
            f.write("""interface_defs:
  bad_struct_datatype:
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
        inputs: ['valid', 'sig_a']
        outputs: ['ready']
    sc_channel:
      type: 'bad_struct_datatype'
      multicycle_types: []

types:
  badIdType9: {width: 9, desc: "9-bit probe type"}

interfaces:
  badBind:
    interfaceType: bad_struct_datatype
    desc: "binds a type to a struct-only parameter"
    structures:
      - {structure: badIdType9, structureType: p_a}

blocks:
  top: {desc: "Top block"}

instances:
  uTop: {container: top, instanceType: top}
""")
        projectPath = os.path.join(projDir, 'badBindProject.yaml')
        with open(projectPath, 'w') as f:
            f.write("""projectName: badBind
yamlFormat: 2
topInstance: uTop

dirs:
  root: ..

projectFiles:
  - arch.yaml
""")
        dbPath = os.path.join(tmpdir, 'badBind.db')
        env = os.environ.copy()
        env['NO_COLOR'] = '1'
        result = subprocess.run(
            [sys.executable, os.path.join(base_dir, 'arch2code.py'),
             '--yaml', projectPath, '--db', dbPath],
            capture_output=True, text=True, timeout=120, cwd=base_dir, env=env)
        if result.returncode == 0:
            check(False, "a type bound to a struct-only parameter must fail the build")
            return
        message = result.stdout
        print(f"  {message.strip()}")
        check("arch.yaml" in message, "the message names the file to edit")
        check("field structure" in message, "the message names the typeStruct field")
        check("accepts only a structure" in message,
              "the message states what datatype: struct accepts")
        check("'badIdType9' is a type" in message,
              "the message names the value and the kind it was actually bound to")


PARAM_TYPE_ARCH_YAML = """interface_defs:
  ts_proto:
    timing: elastic
    backpressure: {{default: true, overridable: false}}
    parameters:
      p_ts: {{datatype: typeStruct}}
      p_ty: {{datatype: type, optional: true, defaultWidth: 4}}
    signals:
      valid: bool
      ready: bool
      sig_ts: p_ts
      sig_ty: p_ty
    modports:
      src:
        inputs: ['ready']
        outputs: ['valid', 'sig_ts', 'sig_ty']
      dst:
        inputs: ['valid', 'sig_ts', 'sig_ty']
        outputs: ['ready']
    sc_channel:
      type: 'ts_proto'
      multicycle_types: []

constants:
  PW: {{value: 6, isParameterizable: true, maxValue: 12, desc: "backing width"}}

types:
  lT: {{widthLog2: 40, desc: "log2 type"}}
  pT: {{width: PW, isParameterizable: true, desc: "parameterizable type"}}

interfaces:
  ifA:
    interfaceType: ts_proto
    desc: "type parameter carried point-to-point"
    structures:
      - {{structure: lT, structureType: p_ts}}
      - {{structure: pT, structureType: p_ty}}

blocks:
  top: {{desc: "Top block", hasRtl: false}}
  producer: {{desc: "Producer block", params: [{producer_params}]}}
  consumer:
    desc: "Consumer block"
    params: [{consumer_params}]
    ports:
      inA: {{interface: ifA, direction: dst}}

instances:
  uTop: {{container: top, instanceType: top}}
  uProducer: {{container: top, instanceType: producer, variant: v0}}
  uConsumer: {{container: top, instanceType: consumer, variant: v0}}

connections:
  - {{interface: ifA, src: uProducer, srcport: outA, dst: uConsumer, dstport: inA}}

parameters:
  producer:
    v0: {{{producer_params}: 6}}
  consumer:
    v0: {{{consumer_params}: 6}}
"""


def _build_param_type_project(tmpdir, producer_params, consumer_params):
    projDir = os.path.join(tmpdir, 'proj')
    os.makedirs(projDir)
    with open(os.path.join(projDir, 'arch.yaml'), 'w') as f:
        f.write(PARAM_TYPE_ARCH_YAML.format(
            producer_params=producer_params, consumer_params=consumer_params))
    projectPath = os.path.join(projDir, 'paramTypeProject.yaml')
    with open(projectPath, 'w') as f:
        f.write("""projectName: paramType
yamlFormat: 2
topInstance: uTop

dirs:
  root: ..

projectFiles:
  - arch.yaml
""")
    dbPath = os.path.join(tmpdir, 'paramType.db')
    env = os.environ.copy()
    env['NO_COLOR'] = '1'
    result = subprocess.run(
        [sys.executable, os.path.join(base_dir, 'arch2code.py'),
         '--yaml', projectPath, '--db', dbPath],
        capture_output=True, text=True, timeout=120, cwd=base_dir, env=env)
    return result, projectPath, dbPath


def test_param_type_payload_builds_and_generates():
    """A parameterizable `type` payload (structureType p_ty bound via
    `datatype: type` to a `types` row marked `isParameterizable`) no longer
    crashes `projectCreate`, and the resulting port renders through the SV
    and SC modport blasts with the backing parameter threaded through.

    Regression for fix 1: `calcBlockConfigInfo`'s `add_interface` indexed
    every interface payload key into a `structures`-only dict, raising
    `KeyError` on a `'types'`-kind payload (a plain type bound to a
    `datatype: type`/`typeStruct` parameter, not wrapped in a structure)."""
    print("\n[positive] a parameterizable type payload builds and generates")
    with temp_dir(prefix='optional_params_param_type_') as tmpdir:
        result, _projectPath, dbPath = _build_param_type_project(
            tmpdir, producer_params='PW', consumer_params='PW')
        if result.returncode != 0:
            check(False, "parameterizable type payload build must succeed:\n"
                          f"STDOUT: {result.stdout}\nSTDERR: {result.stderr}")
            return
        check(True, "parameterizable type payload build succeeds")

        proj = projectOpen(dbPath)
        block_data = proj.getBlockData(proj.getQualBlock('consumer'))
        sv = sv_mp(proj, block_data, 'inA')
        check('.p_ty(pT)' in sv['intf_decl'],
              "the SV modport declaration threads the parameterizable type through")
        sc = sc_mp(proj, block_data, 'inA')
        check('Config::PW' in sc['hdl_if_decl'],
              "the SC modport declaration threads the backing parameter through")


PARAM_TYPE_VARIANT_ARCH_YAML = """interface_defs:
  ts_proto_variant:
    timing: elastic
    backpressure: {default: true, overridable: false}
    parameters:
      p_ts: {datatype: typeStruct}
      p_ty: {datatype: type, optional: true, defaultWidth: 4}
    signals:
      valid: bool
      ready: bool
      sig_ts: p_ts
      sig_ty: p_ty
    modports:
      src:
        inputs: ['ready']
        outputs: ['valid', 'sig_ts', 'sig_ty']
      dst:
        inputs: ['valid', 'sig_ts', 'sig_ty']
        outputs: ['ready']
    sc_channel:
      type: 'ts_proto_variant'
      multicycle_types: []

constants:
  PW: {value: 6, isParameterizable: true, maxValue: 12, desc: "backing width"}

types:
  lT: {widthLog2: 40, desc: "log2 type"}
  pT: {width: PW, isParameterizable: true, desc: "parameterizable type"}

interfaces:
  ifAVariant:
    interfaceType: ts_proto_variant
    desc: "parameterizable type payload carried point-to-point at a variant"
    structures:
      - {structure: lT, structureType: p_ts}
      - {structure: pT, structureType: p_ty}

blocks:
  top: {desc: "Top block", hasRtl: false}
  producer:
    desc: "Producer block"
    params: [PW]
    ports:
      outA: {interface: ifAVariant, direction: src}
  consumer:
    desc: "Consumer block"
    params: [PW]
    ports:
      inA: {interface: ifAVariant, direction: dst}

instances:
  uTop: {container: top, instanceType: top}
  uProducer: {container: top, instanceType: producer, variant: v0}
  uConsumer: {container: top, instanceType: consumer, variant: v0}

connections:
  - {interface: ifAVariant, src: uProducer, srcport: outA, dst: uConsumer, dstport: inA}

parameters:
  producer:
    v0: {PW: 9}
  consumer:
    v0: {PW: 9}
"""


def _build_param_type_variant_project(tmpdir):
    projDir = os.path.join(tmpdir, 'proj')
    os.makedirs(projDir)
    with open(os.path.join(projDir, 'arch.yaml'), 'w') as f:
        f.write(PARAM_TYPE_VARIANT_ARCH_YAML)
    projectPath = os.path.join(projDir, 'paramTypeVariantProject.yaml')
    with open(projectPath, 'w') as f:
        f.write("""projectName: paramTypeVariant
yamlFormat: 2
topInstance: uTop

dirs:
  root: ..

projectFiles:
  - arch.yaml
""")
    dbPath = os.path.join(tmpdir, 'paramTypeVariant.db')
    env = os.environ.copy()
    env['NO_COLOR'] = '1'
    result = subprocess.run(
        [sys.executable, os.path.join(base_dir, 'arch2code.py'),
         '--yaml', projectPath, '--db', dbPath],
        capture_output=True, text=True, timeout=120, cwd=base_dir, env=env)
    return result, projectPath, dbPath


def test_param_type_variant_channel_width():
    """A parameterizable `type` payload's channel width, in a non-templated
    parent (`top`) whose two children are each instantiated at a declared
    variant (`v0`).

    Regression for the sc_type_payload_name / _type_width_expr_cpp defect: the
    payload's own name was already qualified against the connected child's
    per-variant Config (`pT<consumerV0Config>`), via config_override, but its
    width always spelled the bare `Config::PW` scope regardless, through
    `_type_width_expr_cpp`'s hard-coded `useConfig=True`. `Config` is
    undeclared in a non-templated `top`, so the generated channel referenced
    an unknown type."""
    print("\n[positive] a parameterizable type payload's channel width follows "
          "the same per-variant Config as its own name")
    with temp_dir(
            prefix='optional_params_param_type_variant_') as tmpdir:
        result, _projectPath, dbPath = _build_param_type_variant_project(tmpdir)
        if result.returncode != 0:
            check(False, "parameterizable type payload variant build must "
                          f"succeed:\nSTDOUT: {result.stdout}\n"
                          f"STDERR: {result.stderr}")
            return
        check(True, "parameterizable type payload variant build succeeds")

        proj = projectOpen(dbPath)
        top = proj.getBlockData(proj.getQualBlock('top'))
        conns = [conn for conns in top['connectDouble'].values()
                 for conn in conns.values()]
        check_equal(len(conns), 1, "the fixture wires exactly one channel")
        channel = intf_gen_utils.sc_gen_block_channels(conns[0], proj, top)
        check_equal(
            channel['channel_decl'],
            'ts_proto_variant_channel<lT, clog2(40+1), pT<paramTypeVariant_consumerV0Config>, '
            'paramTypeVariant_consumerV0Config::PW> outA;',
            "the channel spells the payload's width against the same "
            "per-variant Config as its own name, not the unqualified Config "
            "scope of the non-templated top")
        check('Config::PW' not in
              channel['channel_decl'].replace('paramTypeVariant_consumerV0Config::PW', ''),
              "the width never falls back to the bare, undeclared Config "
              "scope")


def test_param_type_payload_missing_backing_param():
    """The same parameterizable type payload, but the consumer endpoint
    declares an unrelated param instead of the payload's actual backing
    parameter: must fail with the same "does not declare the required
    parameter(s)" error a struct payload gets, not build silently.

    Regression for fix 2: `_validateParameterizedConnectionEndpoints` keyed
    its `declInfo` lookup on `('structure', structureKey)`, so a
    `'types'`-kind payload was never found, `needed` stayed empty, and the
    endpoint backing-parameter check was silently skipped."""
    print("\n[negative] a type payload endpoint missing its backing parameter is rejected")
    with temp_dir(prefix='optional_params_param_type_missing_') as tmpdir:
        projDir = os.path.join(tmpdir, 'proj')
        os.makedirs(projDir)
        # An unrelated backing constant/param on the consumer only, in place
        # of PW, so the consumer is parameterized (and its variant binds that
        # unrelated param) but cannot size the type payload.
        arch = PARAM_TYPE_ARCH_YAML.format(
            producer_params='PW', consumer_params='OTHER_W')
        arch = arch.replace(
            'constants:\n  PW: {value: 6, isParameterizable: true, maxValue: 12, desc: "backing width"}\n',
            'constants:\n  PW: {value: 6, isParameterizable: true, maxValue: 12, desc: "backing width"}\n'
            '  OTHER_W: {value: 6, isParameterizable: true, maxValue: 12, desc: "unrelated backing param"}\n')
        with open(os.path.join(projDir, 'arch.yaml'), 'w') as f:
            f.write(arch)
        projectPath = os.path.join(projDir, 'paramTypeMissingProject.yaml')
        with open(projectPath, 'w') as f:
            f.write("""projectName: paramTypeMissing
yamlFormat: 2
topInstance: uTop

dirs:
  root: ..

projectFiles:
  - arch.yaml
""")
        dbPath = os.path.join(tmpdir, 'paramTypeMissing.db')
        env = os.environ.copy()
        env['NO_COLOR'] = '1'
        result = subprocess.run(
            [sys.executable, os.path.join(base_dir, 'arch2code.py'),
             '--yaml', projectPath, '--db', dbPath],
            capture_output=True, text=True, timeout=120, cwd=base_dir, env=env)
        if result.returncode == 0:
            check(False, "a type payload endpoint missing its backing "
                          "parameter must fail the build")
            return
        message = result.stdout
        print(f"  {message.strip()}")
        check("ifA" in message, "the message names the interface")
        check("uConsumer" in message, "the message names the endpoint instance")
        check("does not declare the required parameter" in message,
              "the message states the same reason a struct payload gets")
        check("missing PW" in message,
              "the message names the missing backing parameter")


PARAM_TYPE_CONNMAP_ARCH_YAML = """interface_defs:
  ts_proto:
    timing: elastic
    backpressure: {default: true, overridable: false}
    parameters:
      p_ts: {datatype: typeStruct}
      p_ty: {datatype: type, optional: true, defaultWidth: 4}
    signals:
      valid: bool
      ready: bool
      sig_ts: p_ts
      sig_ty: p_ty
    modports:
      src:
        inputs: ['ready']
        outputs: ['valid', 'sig_ts', 'sig_ty']
      dst:
        inputs: ['valid', 'sig_ts', 'sig_ty']
        outputs: ['ready']
    sc_channel:
      type: 'ts_proto'
      multicycle_types: []

constants:
  PW: {value: 6, isParameterizable: true, maxValue: 12, desc: "backing width"}
  OTHER_W: {value: 6, isParameterizable: true, maxValue: 12, desc: "unrelated backing param"}

types:
  lT: {widthLog2: 40, desc: "log2 type"}
  pT: {width: PW, isParameterizable: true, desc: "parameterizable type"}

interfaces:
  ifA:
    interfaceType: ts_proto
    desc: "type parameter carried through a connectionMap"
    structures:
      - {structure: lT, structureType: p_ts}
      - {structure: pT, structureType: p_ty}

blocks:
  top: {desc: "Top block", hasRtl: false}
  producer: {desc: "Producer block", params: [PW]}
  mid: {desc: "Container surfacing its child's port at its own boundary", params: [PW]}
  consumer:
    desc: "Consumer block"
    params: [OTHER_W]
    ports:
      inA: {interface: ifA, direction: dst}

instances:
  uTop: {container: top, instanceType: top}
  uProducer: {container: top, instanceType: producer, variant: v0}
  uMid: {container: top, instanceType: mid, variant: m0}
  uConsumer: {container: mid, instanceType: consumer, variant: v0}

connections:
  - {interface: ifA, src: uProducer, srcport: outA, dst: uMid, dstport: inA}

connectionMaps:
  - {interface: ifA, block: mid, port: inA, direction: dst, instance: uConsumer, instancePort: inA}

parameters:
  producer:
    v0: {PW: 6}
  mid:
    m0: {PW: 6}
  consumer:
    v0: {OTHER_W: 6}
"""


def test_param_type_payload_connectionmap_missing_backing_param():
    """A connectionMap child that lacks the type payload's backing parameter
    is rejected. The container sizes the payload from PW and the mapped child
    declares only OTHER_W. The connectionMaps loop of
    `_validateParameterizedConnectionEndpoints` must reach the `types`-kind
    payload the same way the connection loop does."""
    print("\n[negative] a connectionMap child missing a type payload's backing parameter is rejected")
    with temp_dir(prefix='optional_params_param_type_connmap_') as tmpdir:
        projDir = os.path.join(tmpdir, 'proj')
        os.makedirs(projDir)
        with open(os.path.join(projDir, 'arch.yaml'), 'w') as f:
            f.write(PARAM_TYPE_CONNMAP_ARCH_YAML)
        projectPath = os.path.join(projDir, 'paramTypeConnMapProject.yaml')
        with open(projectPath, 'w') as f:
            f.write("""projectName: paramTypeConnMap
yamlFormat: 2
topInstance: uTop

dirs:
  root: ..

projectFiles:
  - arch.yaml
""")
        dbPath = os.path.join(tmpdir, 'paramTypeConnMap.db')
        env = os.environ.copy()
        env['NO_COLOR'] = '1'
        result = subprocess.run(
            [sys.executable, os.path.join(base_dir, 'arch2code.py'),
             '--yaml', projectPath, '--db', dbPath],
            capture_output=True, text=True, timeout=120, cwd=base_dir, env=env)
        if result.returncode == 0:
            check(False, "a connectionMap child missing the type payload's backing "
                          "parameter must fail the build")
            return
        message = result.stdout
        print(f"  {message.strip()}")
        check("connectionMap" in message, "the message names the connectionMap")
        check("ifA" in message, "the message names the interface")
        check("uConsumer" in message, "the message names the mapped child instance")
        check("does not declare the required parameter" in message,
              "the message states the same reason a connection end gets")
        check("missing PW" in message,
              "the message names the missing backing parameter")


PARAM_TYPE_THUNKER_ARCH_YAML = """interface_defs:
  ty_proto:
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
      type: 'ty_proto'
      multicycle_types: []

constants:
  FW: {value: 8, desc: "fixed type width"}
  PW: {value: 6, isParameterizable: true, maxValue: 12, desc: "backing width"}

types:
  fT: {width: FW, desc: "fixed type whose width names a constant"}
  pT: {width: PW, isParameterizable: true, desc: "parameterizable type"}

interfaces:
  ifFixed:
    interfaceType: ty_proto
    desc: "fixed type payload, the connection's interface"
    structures:
      - {structure: fT, structureType: p_ty}
  ifParam:
    interfaceType: ty_proto
    desc: "parameterizable type payload, the consumer port's interface"
    structures:
      - {structure: pT, structureType: p_ty}

blocks:
  top: {desc: "Top block", hasRtl: false}
  producer:
    desc: "Producer block"
    ports:
      outA: {interface: ifFixed, direction: src}
  consumer:
    desc: "Consumer block"
    params: [PW]
    ports:
      inA: {interface: ifParam, direction: dst}

instances:
  uTop: {container: top, instanceType: top}
  uProducer: {container: top, instanceType: producer}
  uConsumer: {container: top, instanceType: consumer, variant: v0}

connections:
  - {interface: ifFixed, src: uProducer, srcport: outA, dst: uConsumer, dstport: inA}

parameters:
  consumer:
    v0: {PW: 8}
"""


def test_param_type_payload_thunker_spelling():
    """A thunker member spells both arms of `_qualified_payload_type_name` for
    a `type` payload. The connection binds the fixed `fT` (width FW) and the
    consumer port binds the parameterizable `pT` (width PW), so the
    non-templated `top` adapts them. The fixed side spells its resolved
    literal width, not the constant name, which is as ambiguous across
    imported contexts as the type name. The parameterizable side spells the
    alias template and its width against the consumer's per-variant Config."""
    print("\n[thunker] a type payload spells the fixed and the parameterizable arm")
    with temp_dir(prefix='optional_params_param_type_thunker_') as tmpdir:
        projDir = os.path.join(tmpdir, 'proj')
        os.makedirs(projDir)
        with open(os.path.join(projDir, 'arch.yaml'), 'w') as f:
            f.write(PARAM_TYPE_THUNKER_ARCH_YAML)
        projectPath = os.path.join(projDir, 'paramTypeThunkerProject.yaml')
        with open(projectPath, 'w') as f:
            f.write("""projectName: paramTypeThunker
yamlFormat: 2
topInstance: uTop

dirs:
  root: ..

projectFiles:
  - arch.yaml
""")
        dbPath = os.path.join(tmpdir, 'paramTypeThunker.db')
        env = os.environ.copy()
        env['NO_COLOR'] = '1'
        result = subprocess.run(
            [sys.executable, os.path.join(base_dir, 'arch2code.py'),
             '--yaml', projectPath, '--db', dbPath],
            capture_output=True, text=True, timeout=120, cwd=base_dir, env=env)
        if result.returncode != 0:
            check(False, "type payload thunker build must succeed:\n"
                          f"STDOUT: {result.stdout}\nSTDERR: {result.stderr}")
            return

        proj = projectOpen(dbPath)
        top = proj.getBlockData(proj.getQualBlock('top'))
        flagged = cross_interface_end(top)
        if flagged is None:
            check(False, "exactly one cross-interface bind is flagged on the fixture")
            return
        context = proj.data['types'][flagged['thunker']['payloads'][0]['structureKey']]['_context']
        ns = intf_gen_utils.cpp_namespace_name(proj.contextModuleIdentity[context])
        config = 'paramTypeThunker_consumerV0Config'
        check_equal(
            intf_gen_utils.sc_declare_thunkers(top, proj, '', top),
            [f'ty_proto_port_thunker<{ns}::fT, 8, {ns}::pT<{config}>, {config}::PW, '
             'false> thunker_outA_uConsumer;'],
            "the fixed type spells its literal width and the parameterizable "
            "type spells its alias and width against the bound Config")


def test_cross_interface_bind_kind_mismatch():
    """A cross-interface bind where the same structureType is bound to a
    `types` row on one interface and a `structures` row on the other must
    report the kind mismatch by name, before any resolver call.

    Regression for fix 3: `checkInterfacePair` read `structureKind` from the
    parent side only and applied it to both, so this case reached
    `structPackedFields`/`typeWidth` with the wrong assumption and reported
    an internal error instead of a user-facing one."""
    print("\n[negative] cross-interface bind with mismatched structureKind is rejected")
    with temp_dir(prefix='optional_params_kind_mismatch_') as tmpdir:
        projDir = os.path.join(tmpdir, 'proj')
        os.makedirs(projDir)
        with open(os.path.join(projDir, 'arch.yaml'), 'w') as f:
            f.write("""interface_defs:
  ts_proto:
    timing: elastic
    backpressure: {default: true, overridable: false}
    parameters:
      p_a: {datatype: struct}
      p_ts: {datatype: typeStruct}
    signals:
      valid: bool
      ready: bool
      sig_a: p_a
      sig_ts: p_ts
    modports:
      src:
        inputs: ['ready']
        outputs: ['valid', 'sig_a', 'sig_ts']
      dst:
        inputs: ['valid', 'sig_a', 'sig_ts']
        outputs: ['ready']
    sc_channel:
      type: 'ts_proto'
      multicycle_types: []

types:
  idType9: {width: 9, desc: "9-bit type"}

variables:
  addr: {type: idType9, desc: "Address"}

structures:
  awAddrSt: {addr: {}}
  idSt: {addr: {}}

interfaces:
  ifA:
    interfaceType: ts_proto
    desc: "type side"
    structures:
      - {structure: awAddrSt, structureType: p_a}
      - {structure: idType9, structureType: p_ts}
  ifB:
    interfaceType: ts_proto
    desc: "struct side"
    structures:
      - {structure: awAddrSt, structureType: p_a}
      - {structure: idSt, structureType: p_ts}

blocks:
  top: {desc: "Top block"}
  producer: {desc: "Producer block"}
  consumer:
    desc: "Consumer block"
    ports:
      inA: {interface: ifA, direction: dst}

instances:
  uTop: {container: top, instanceType: top}
  uProducer: {container: top, instanceType: producer}
  uConsumer: {container: top, instanceType: consumer}

connections:
  - {interface: ifB, src: uProducer, srcport: outB, dst: uConsumer, dstport: inA}
""")
        projectPath = os.path.join(projDir, 'kindMismatchProject.yaml')
        with open(projectPath, 'w') as f:
            f.write("""projectName: kindMismatch
yamlFormat: 2
topInstance: uTop

dirs:
  root: ..

projectFiles:
  - arch.yaml
""")
        dbPath = os.path.join(tmpdir, 'kindMismatch.db')
        env = os.environ.copy()
        env['NO_COLOR'] = '1'
        result = subprocess.run(
            [sys.executable, os.path.join(base_dir, 'arch2code.py'),
             '--yaml', projectPath, '--db', dbPath],
            capture_output=True, text=True, timeout=120, cwd=base_dir, env=env)
        if result.returncode == 0:
            check(False, "a cross-interface bind with mismatched "
                          "structureKind must fail the build")
            return
        message = result.stdout
        print(f"  {message.strip()}")
        check("ifA" in message, "the message names one interface")
        check("ifB" in message, "the message names the other interface")
        check("p_ts" in message, "the message names the parameter")
        check("'structures' entry" in message and "'types' entry" in message,
              "the message names the two kinds")
        check("Internal error" not in message,
              "the message is user-facing, not the internal-error fallback")


def test_present_when_bound_qos(proj, consumer):
    """arqos_t is presentWhenBound (AXI4 QOS_Present). Unbound, the port is
    spelled exactly as before the parameter existed and has no arqos pin.
    Bound, the payload and its bridge type follow every other argument, the
    unbound id_t ahead of it is spelled with its defaultType, and the 4-bit
    pin is on the boundary."""
    print("\n[presentWhenBound] AXI4 QoS is on the boundary only when bound")
    none = sc_mp(proj, consumer, 'inArNone')
    check_equal(none['port_decl'], 'axi_read_in<awAddrSt, awDataSt> inArNone;',
                "an axi_read port binding no optional is spelled as before arqos_t existed")
    check_equal(none['hdl_if_decl'], 'axi_read_hdl_if<sc_bv<32>, sc_bv<32>> inArNone_hdl_inst;',
                "its Verilated bridge has no arqos type")
    check_equal(none['bfm_decl'],
                'axi_read_dst_bfm<awAddrSt, awDataSt, sc_bv<32>, sc_bv<32>, bool, bool, sc_bv<4>> '
                'inArNone_bfm_inst;',
                "its BFM keeps the pre-arqos argument list")
    noneSv = sv_mp(proj, consumer, 'inArNone')
    check('arqos' not in noneSv['ports'] and not any('arqos' in a for a in noneSv['assign']),
          "an unbound arqos_t has no boundary pin and no assign")
    check(not any('arqos' in line for line in none['dut_ports_decl']),
          "an unbound arqos_t has no Verilated port binding")

    qos = sc_mp(proj, consumer, 'inArQos')
    check_equal(qos['port_decl'],
                'axi_read_in<awAddrSt, awDataSt, std::monostate, std::monostate, _axiIdT, 4, qosSt> inArQos;',
                "a bound arqos_t follows id_t, whose gap is spelled with its defaultType")
    check_equal(qos['hdl_if_decl'],
                'axi_read_hdl_if<sc_bv<32>, sc_bv<32>, bool, bool, sc_bv<4>, sc_bv<4>> inArQos_hdl_inst;',
                "the bridge carries arqos's 4-bit type last")
    check_equal(qos['bfm_decl'],
                'axi_read_dst_bfm<awAddrSt, awDataSt, sc_bv<32>, sc_bv<32>, bool, bool, sc_bv<4>, '
                'std::monostate, std::monostate, _axiIdT, 4, sc_bv<4>, qosSt> inArQos_bfm_inst;',
                "the BFM takes arqos's bridge type and payload after every other argument")
    qosSv = sv_mp(proj, consumer, 'inArQos')
    check('input bit [3:0] inArQos_arqos' in qosSv['ports'],
          "a bound arqos_t is a 4-bit input pin of the dst boundary")
    check_equal(qosSv['intf_decl'],
                'axi_read_if #(.addr_t(awAddrSt), .data_t(awDataSt), .arqos_t(qosSt)) inArQos();',
                "the SV interface instance associates arqos_t by name")


def test_sv_omits_unbound_by_name(proj, consumer):
    """SystemVerilog associates by name, so it omits every unbound optional."""
    print("\n[sv] unbound optionals produce no named parameter association")

    check_equal(
        sv_mp(proj, consumer, 'inAwGap')['intf_decl'],
        'axi_write_if #(.addr_t(awAddrSt), .data_t(awDataSt), '
        '.strb_t(awStrbSt), .buser_t(userSt)) inAwGap();',
        "awGap omits .awuser_t/.wuser_t even though buser_t follows them")
    check_equal(
        sv_mp(proj, consumer, 'inAwNone')['intf_decl'],
        'axi_write_if #(.addr_t(awAddrSt), .data_t(awDataSt), '
        '.strb_t(awStrbSt)) inAwNone();',
        "awNone omits all three optional associations")
    check_equal(
        sv_mp(proj, consumer, 'inStreamUser')['intf_decl'],
        'axi4_stream_if #(.tdata_t(awDataSt), .tid_t(idSt), .tdest_t(idSt), '
        '.tuser_t(userSt)) inStreamUser();',
        "a bound optional is associated by name")
    check(
        '.tuser_t(' not in sv_mp(proj, consumer, 'inStreamPlain')['intf_decl'],
        "an unbound optional produces no .tuser_t association")


def main():
    print("=" * 72)
    print("TESTING OPTIONAL INTERFACE PARAMETERS")
    print("=" * 72)
    try:
        db_path, project_path, arch_path = build_database()
    except RuntimeError as exc:
        print(f"  FAIL: fixture project must build: {exc}")
        return 1
    try:
        proj = projectOpen(db_path)
        consumer = proj.getBlockData(proj.getQualBlock('consumer'))
        top = proj.getBlockData(proj.getQualBlock('top'))

        test_binding_list_shape(proj)
        test_declaration_order_is_the_view_contract(proj)
        test_optional_tail_split_by_consumers(proj, consumer)
        test_gap_filled_with_sentinel(proj, consumer)
        test_trailing_optional_omitted(proj, consumer)
        test_head_bound_keeps_bfm_bridge_group_whole(proj, consumer)
        test_unbound_optional_signal_blast(proj, consumer)
        test_optional_tail_after_hdlparam_group(proj, consumer)
        test_thunker_split_and_gap(proj, top)
        test_default_width_four_optional(proj, consumer)
        test_type_datatype_optional_payload(proj, consumer)
        test_typestruct_datatype_arity_follows_datatype_not_kind(proj, consumer)
        test_sv_omits_unbound_by_name(proj, consumer)
        test_present_when_bound_qos(proj, consumer)
    finally:
        cleanup((db_path, project_path, arch_path))

    test_typestruct_datatype_rejects_mismatched_kind()
    test_param_type_payload_builds_and_generates()
    test_param_type_variant_channel_width()
    test_param_type_payload_missing_backing_param()
    test_param_type_payload_connectionmap_missing_backing_param()
    test_param_type_payload_thunker_spelling()
    test_cross_interface_bind_kind_mismatch()

    print("\n" + "=" * 72)
    if FAILURES:
        print(f"RESULT: {len(FAILURES)} check(s) FAILED")
        return 1
    print("RESULT: all optional interface parameter checks passed")
    return 0


if __name__ == '__main__':
    sys.exit(main())
