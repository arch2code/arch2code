# Interfaces Definition

# FIXME Add extra space in templated instances < > to match existing
# Remove when refactoring
LEGACY_COMPAT_MODE = False

from pysrc.arch2codeHelper import printError, warningAndErrorReport
import pysrc.processYaml as processYaml
import pysrc.emissionUtils as emissionUtils
import importlib

def get_set_intf_types(ifType, block_data):
    """Get set of interface names, resolving any type aliases
    
    Args:
        ifType: Interface type or collection of interface types
        block_data: Block data dict containing interface_type_mappings
    
    Returns:
        Set of canonical interface type names
    """
    return {get_intf_type(intf, block_data) for intf in ifType}

def get_intf_type(ifType, block_data):
    """Resolve interface type alias to canonical interface type
    
    Args:
        ifType: Interface type (may be an alias like 'reg_ro')
        block_data: Block data dict containing interface_type_mappings
    
    Returns:
        Canonical interface type (e.g., 'reg_ro' -> 'status')
    """
    # An alias with no mapping row passes through unchanged: only register
    # interface types are aliased, every other interfaceType is already canonical.
    type_mappings = block_data['interface_type_mappings']
    return type_mappings.get(ifType, ifType)

# svInterfaceNames of a project file that does not set it. The header
# common/systemVerilog/a2c_if_names.svh names the same default, for a compile
# whose rtl.f carries no define.
SV_INTERFACE_NAMES_DEFAULT = 'legacy'

def sv_intf_name(intf_type, interface_defs):
    """The SystemVerilog interface name of an interface type: the definition's
    svInterfaceName when it sets one (a2c_<type>_if for every type a2c ships),
    else <type>_if.

    Args:
        intf_type: Canonical interface type (e.g. 'ahb')
        interface_defs: A block's interface_defs (keyed by type) or the
            project's (keyed by qualified key, each row with interface_type)
    """
    row = interface_defs.get(intf_type)
    if row is None:
        row = next((r for r in interface_defs.values()
                    if isinstance(r, dict) and r.get('interface_type') == intf_type), None)
    return (row or {}).get('svInterfaceName') or f"{intf_type}_if"

def get_intf_data(data, prj_data):
    #ret = data.get('interfaceData', data.get('connection', {}).get('interfaceData', None))
    ret = data.get('interfaceData', None)
    if ret:
        return ret
    else:
        #interfaceKey = data.get('interfaceKey', data.get('connection', {}).get('interfaceKey', None))
        interfaceKey = data.get('interfaceKey', None)
        if interfaceKey:
            return prj_data.data['interfaces'].get(interfaceKey, None)
        else:
            # A register/memory row's own 'structure' field is a plain foreign
            # key into 'structures' (not a typeStruct), so this synthesized
            # payload always names a structure, never a type.
            ret =  {'structures': [{'structureType': 'data_t', 'structure': data['structure'], 'structureKey': data['structureKey'], 'structureKind': 'structures'}],
                    'interfaceType': data['interfaceType'],
                    'desc': data.get('desc', '')}
            # Only add addressStruct if exists
            if data['addressStruct']:
                ret['structures'].append({'structureType': 'addr_t', 'structure': data['addressStruct'], 'structureKey': data['addressStructKey'], 'structureKind': 'structures'})
            return ret
def get_channel_name(data):
    channel_base = data["interfaceName"]
    if data.get('channelCount', 0) > 1:
        channel_base = f"{channel_base}_{data['channelIndex']}"
    return channel_base

def sv_type_width_expression(type_info, prj):
    is_signed = type_info['isSigned']
    signed_extra = '+1' if is_signed else ''

    wl2 = type_info['widthLog2']
    if wl2 != '':
        return f"$clog2({wl2}+1){signed_extra}"

    wl2m1 = type_info['widthLog2minus1']
    if wl2m1 != '':
        return f"$clog2({wl2m1}){signed_extra}"

    return str(type_info['width'])

def _is_one(expr):
    try:
        return int(expr) == 1
    except (TypeError, ValueError):
        return False

def sv_struct_width_expression(struct_key, prj):
    struct = prj.data['structures'][struct_key]
    terms = []
    for _, var_data in reversed(struct['vars'].items()):
        if var_data['entryType'] in ['NamedVar', 'NamedType']:
            type_info = prj.data['types'][var_data['varTypeKey']]
            expr = sv_type_width_expression(type_info, prj)
        elif var_data['entryType'] == 'NamedStruct':
            expr = sv_struct_width_expression(var_data['subStructKey'], prj)
        elif var_data['entryType'] == 'Reserved':
            expr = str(var_data['width'])
        else:
            expr = str(var_data['bitwidth'])

        array_size = str(var_data['arraySize'])
        if array_size != '0' and not _is_one(array_size):
            if '+' in expr or '-' in expr:
                expr = f"({expr})"
            expr = f"{expr}*{array_size}"
        terms.append(expr)
    return ' + '.join(terms) if terms else '0'

def sv_boundary_width_expression(kind, struct_key, prj):
    ref = prj.datatypeRef(kind, struct_key)
    if kind == 'types':
        # A type's width column holds the raw authored token (empty for a
        # widthLog2/widthLog2minus1 type), not a resolved integer, whether or
        # not the type is parameterizable, so this always goes through the
        # same decision tree a structure field of this type uses.
        return sv_type_width_expression(ref['row'], prj)
    if not ref['isParameterizable']:
        return str(ref['width'])
    return sv_struct_width_expression(struct_key, prj)

def sv_packed_bit_type(width_expr):
    if _is_one(width_expr):
        return 'bit'
    try:
        width = int(width_expr)
        return f"bit [{width-1}:0]"
    except (TypeError, ValueError):
        return f"bit [({width_expr})-1:0]"

def sv_signal_type(row, prj):
    # Boundary port type of one classified interface signal (getIntfSignals).
    # A vector keeps a packed range at width 1.
    match row['kind']:
        case 'fixed':
            return f"bit [{row['width']-1}:0]" if row['vector'] else 'bit'
        case 'payload':
            binding = row['binding']
            return sv_packed_bit_type(sv_boundary_width_expression(binding['kind'], binding['structureKey'], prj))
        case 'bytes':
            binding = row['binding']
            width_expr = sv_boundary_width_expression(binding['kind'], binding['structureKey'], prj)
            return f"bit [((({width_expr})+7)/8)-1:0]"

def sv_array_suffix(count):
    # Unpacked dimension of an interface array, empty for a single interface.
    return '' if count is None else f" [{count}]"

def sv_pin_prefixes(port_data, intf_ref):
    # Each flat pin prefix of a port, paired with the reference to the
    # interface it carries, element k of an interface array or the interface.
    if port_data['arrayCountValue'] is None:
        return [(port_data['pinPrefixes'][0], intf_ref)]
    return [(prefix, f"{intf_ref}[{k}]") for k, prefix in enumerate(port_data['pinPrefixes'])]

def sv_gen_modport_signal_blast(port_data, prj, block_data, swap_dir=False):
    out = {}
    connectionData = port_data.get('connection', {})
    intf_data = get_intf_data(connectionData, prj)
    intf_type = get_intf_type(intf_data['interfaceType'], block_data)
    intf_name = port_data['name']
    intf_modp = port_data['direction']

    interface_defs = block_data['interface_defs']
    assert(intf_type in interface_defs and
           intf_modp in interface_defs[intf_type]['modports'])

    intf_def = interface_defs[intf_type]

    if swap_dir :
        intf_modp = inverse_portdir(intf_modp)

    out['description'] = intf_data['desc']

    # Parameter. The view resolves every struct parameter of the definition in
    # declaration order, so each one is present here without this layer
    # re-deriving the set from the interface's declared structures.
    param_bindings = prj.getIntfParamBindings(intf_def, intf_data['structures'])

    # Interface parameters declaration. Parameters are associated by name here,
    # so an unbound optional parameter is omitted: the interface's SystemVerilog
    # declaration has no parameter to bind it to.
    parameters_decl = ', '.join(".{}({})".format(binding['structureType'], binding['structure'])
                                for binding in param_bindings if not binding['isNull'])

    # Interface ports declaration
    intf_ports_decl = ''

    out['array_suffix'] = sv_array_suffix(port_data['arrayCount'])
    out['intf_decl'] = f"{sv_intf_name(intf_type, prj.data['interface_defs'])} #({parameters_decl}) {intf_name}{out['array_suffix']}({intf_ports_decl});"

    out['intf_modp'] = intf_modp

    # Blasted interface ports. 'ports' carries the full ANSI declarations;
    # 'names' carries the bare flattened signal names, parallel to 'ports'.
    out['ports'] = []
    out['names'] = []
    rows = prj.getIntfSignals(intf_def, intf_data['structures'], intf_modp)
    prefixes = sv_pin_prefixes(port_data, intf_name)
    for pin_prefix, _intf_ref in prefixes:
        for row in rows:
            port_name = f"{pin_prefix}_{row['signal']}"
            decl = f"{row['direction']} {sv_signal_type(row, prj)} {port_name}"
            out['ports'].append(decl)
            out['names'].append(port_name)

    # Assignment port <-> interface
    out['assign'] = []
    for pin_prefix, intf_ref in prefixes:
        for row in rows:
            intf_sig = row['signal']
            is_input = row['direction'] == 'input'
            assign_lhs = f"{intf_ref}.{intf_sig}" if is_input else f"{pin_prefix}_{intf_sig}"
            assign_rhs = f"{pin_prefix}_{intf_sig}" if is_input else f"{intf_ref}.{intf_sig}"
            out['assign'].append(f"assign `A2C_HDL_BOUNDARY_DLY {assign_lhs} = {assign_rhs};")

    return out

def clock_reset_port_names(block_data):
    # The block's clock and reset port names, clocks then resets, each set in
    # the persisted declaration order. Clocks and resets share one
    # module port namespace, so one order serves every emission site: a module
    # port list, its instantiation, and the verilated wrapper that
    # reconstructs it must agree name for name and position for position.
    return ([row['clock'] for row in block_data['clocks']]
            + [row['reset'] for row in block_data['resets']])

def clock_reset_ports(block_data):
    # (name, direction) pairs in the same order as clock_reset_port_names, so
    # a port list generator can spell each entry's SystemVerilog port
    # direction (input/output map directly onto the YAML direction values).
    return ([(row['clock'], row['direction']) for row in block_data['clocks']]
            + [(row['reset'], row['direction']) for row in block_data['resets']])

# Two spellings of the same list, both built on clock_reset_ports so they share
# one order. The block module port list joins clocks and resets onto one line;
# the verilated SV wrapper and <block>_regs declare one per line.
def sv_clock_reset_input(block_data):
    # Grouped by consecutive direction, so an all-input block emits one
    # joined 'input clk, rst_n'.
    groups = []
    for name, direction in clock_reset_ports(block_data):
        if groups and groups[-1][0] == direction:
            groups[-1][1].append(name)
        else:
            groups.append((direction, [name]))
    return ', '.join(f"{direction} {', '.join(names)}" for direction, names in groups)

def sv_clock_reset_input_lines(block_data):
    return ',\n'.join(f"{direction} {name}"
                      for name, direction in clock_reset_ports(block_data))

def sv_clock_reset_binds(block_data):
    return [f".{name}({name})" for name in clock_reset_port_names(block_data)]

# The bare flop macros expand to `clk`, and hand-written RTL names `rst_n`, so
# a block with other names aliases them onto its default clock and selected
# reset, when each exists and no declared port already has that name.
def sv_default_domain_aliases(block_data):
    out = []
    defaultClock = block_data['defaultClock']
    if defaultClock and not any(row['clock'] == 'clk' for row in block_data['clocks']):
        out.append(f"wire clk = {defaultClock};")
    defaultReset = block_data['defaultReset']
    if defaultReset and not any(row['reset'] == 'rst_n' for row in block_data['resets']):
        out.append(f"wire rst_n = {defaultReset};")
    return out

def sv_reg_bus_front_end(data):
    """The front end module that spells the block's register-bus protocol in
    the generated router and register handler RTL."""
    return importlib.import_module(
        f"templates.systemVerilog.regBus.{data['addressDecode']['registerBusSvFrontEnd']}")

def sv_gen_ports(data, prj, indent):
    entries = []
    for sourceType in data['ports']:
        for port, port_data in data['ports'][sourceType].items():
            connectionData = port_data.get('connection', {})
            intf_data = get_intf_data(connectionData, prj)
            intf_type = get_intf_type(intf_data['interfaceType'], data)
            entries.append(f"{indent}{sv_intf_name(intf_type, prj.data['interface_defs'])}.{port_data['direction']} {port_data['name']}{sv_array_suffix(port_data['arrayCount'])}")
    # A block with no clock has no clock/reset entry.
    if data['clocks']:
        entries.append(f"{indent}{sv_clock_reset_input(data)}")
    out = [entry + ',' for entry in entries[:-1]] + entries[-1:]
    out.append(");\n")
    return out

def sc_connect_channels(data, indent, block_data, prj=None):
    # Cross-interface child-end binds are annotated in the language-agnostic block view.
    # The thunker emitted in the constructor's initialiser list performs
    # the equivalent bind internally via downPort(m_chDown).
    out = []
    for channelType in data["connectDouble"]:
        out.extend(sc_connect_channel_type(data["connectDouble"][channelType], indent, block_data, prj=prj))
    return out

def sc_connect_channel_type(data, indent, block_data, prj=None):
    out = []
    interface_defs = block_data['interface_defs']
    for key, value in data.items():
        channelBase = get_channel_name(value)
        if value['endsPerChannel'] > 2:
            intf_type = get_intf_type(value['interfaceType'], block_data)
            multiDst = interface_defs[intf_type]['multiDst']
            if not multiDst:
                printError(f"connection {key} has more than 2 ends. Only status interfaces (including ro registers) can have multiple dst connections")
        # Suppress direct child binds already marked by getBDCrossInterfaceBinds().
        suppressed = set()
        for flagged in _resolve_cross_interface_ends(value, prj):
            if flagged['endKey']:
                suppressed.add(flagged['endKey'])
        for end, endvalue in value["ends"].items():
            if end in suppressed:
                continue
            out.append(f'{indent}{sc_channel_bind(value, endvalue, endvalue["instance"] + "->" + endvalue["portName"], channelBase)};')
    return out

def sc_channel_bind(conn_data, end_data, port_ref, channel_ref):
    # A whole array port binds the channel vector; an element port binds one
    # element of it.
    if conn_data['arrayCount'] is None:
        return f'{port_ref}({channel_ref})'
    if end_data['indexValue'] is None:
        return f'{port_ref}.bind({channel_ref})'
    return f'{port_ref}({channel_ref}[{end_data["indexValue"]}])'

def sc_channel_init(member, name_expr, array_count, channel_type, srcs, ctor_args):
    # Member initializer of a channel. srcs holds the source name expression
    # of each element, one entry for a scalar channel. ctor_args follows the
    # source name, each argument with a leading comma. The elements of a
    # channel vector take those arguments too, so a creator builds each one.
    if array_count is None:
        return f'{member}({name_expr}, {srcs[0]}{ctor_args})'
    if len(set(srcs)) == 1:
        return (f'{member}({name_expr}, {array_count}, '
                f'[&](const char * nm, size_t) {{ return new {channel_type}(nm, {srcs[0]}{ctor_args}); }})')
    return (f'{member}({name_expr}, {array_count}, [&](const char * nm, size_t i) {{ '
            f'const char * srcNames[] = {{{", ".join(srcs)}}}; '
            f'return new {channel_type}(nm, srcNames[i]{ctor_args}); }})')

def sc_vector_of(type_name, count):
    # The member type of one interface, or of a register array's interfaces.
    if count is None:
        return type_name
    return f"sc_vector< {type_name} >"

def sc_instance_includes(data, prj):
    out = []
    includes = dict()
    # create a dict of unique includes, keyed by the child's project-qualified
    # module name so the import matches the child's own qualified `.base` export.
    for key, value in data['subBlockInstances'].items():
        includes[value["instanceTypeModuleName"]] = None
    # Each contained instance's Base is a C++20 module interface unit
    # (`<child>Base.cppm`, `export module <child>.base;`); consumers import it.
    # In a classic TU (constructor/testbench .cpp) the import sits at namespace
    # scope; in a block-module GMF caller the import must be placed after
    # `export module` (module purview), not in the global module fragment.
    for include in includes:
        out.append(f'import {cpp_base_module_name(include)};')
    return out

# Class template parameter of a parameterized BLOCK: the Config the block itself
# is instantiated at. Per-instance spellings that defer to the container name
# this symbol, so it resolves wherever they render inside the container's own
# class template.
BLOCK_CONFIG_PARAM = 'Config'

def sc_payload_params(param_bindings):
    # The positional payload arguments of a channel, port or bridge, in the
    # interface_defs declaration order the view hands back, trimmed of its
    # trailing unbound run. A dropped trailing argument takes the sentinel from
    # the C++ template's own default, so the trailing run is spelled by leaving
    # it out. An unbound payload that still precedes a bound one is a gap, not a
    # tail, and is emitted as the absence sentinel so the bound payload keeps
    # its slot.
    payloads = list(param_bindings)
    while payloads and payloads[-1]['isNull']:
        payloads.pop()
    return payloads

def sc_split_payload_params(payload_params):
    # The same payload arguments, split into the required group and the optional
    # tail, for the hand-written templates that splice another argument group
    # between the two: a BFM inserts its whole Verilated bridge group.
    #
    # interface_defs declares every optional struct-typed parameter after every
    # required one, so the required payloads are a prefix and the optional ones
    # are the remaining suffix. This is a split at that boundary, never a
    # reorder: declared order is preserved within both groups and across a
    # declaration that splices nothing between them.
    boundary = next((i for i, b in enumerate(payload_params) if b['isOptional']),
                    len(payload_params))
    return payload_params[:boundary], payload_params[boundary:]

def _config_qualified_name(name, is_parameterizable, config_override=None):
    # config_override: when supplied (and the declaration is parameterizable),
    # the named Config replaces the literal `Config` template parameter in
    # the emitted type. This lets channels use the connected child's
    # per-variant Config without requiring the parent to be a class template.
    # Shared C++ spelling for a parameterizable struct or type payload's own
    # name, whichever the caller is naming.
    if not is_parameterizable:
        return name
    suffix = config_override if config_override else BLOCK_CONFIG_PARAM
    return f"{name}<{suffix}>"

def sc_struct_type_name(struct_name, struct_key, prj, use_config=True, config_override=None):
    # An unbound field reaches here with struct_key '' (sc_structure_field_type
    # passes row.get(key_field_name, '')); it names no row to dereference and
    # is never parameterizable.
    is_parameterizable = use_config and struct_key and prj.datatypeRef('structures', struct_key)['isParameterizable']
    return _config_qualified_name(struct_name, is_parameterizable, config_override)

def sc_structure_field_type(row, field_name, key_field_name, prj, use_config=True, config_override=None):
    return sc_struct_type_name(row[field_name], row.get(key_field_name, ''), prj, use_config, config_override)

def _type_width_expr_cpp(type_row, prj, config_scope):
    # A type's width column holds the literal author wrote (a plain number)
    # only when it was declared as a bare literal; a `width:`/`widthLog2:`/
    # `widthLog2minus1:` naming a constant leaves the symbolic name there
    # instead, resolved through the constant's own qualified key. This is the
    # same decision tree that a structure field of this type uses
    # (templates/systemc/includes.py:typeWidthExpression_cpp), qualified by
    # whatever config_scope the caller is spelling the payload's own name
    # against (see sc_type_payload_name/sc_hdl_bridge_type), not always
    # 'Config': a non-templated parent spells a connected child's payload
    # against that child's own per-variant Config. A parameterizable type's
    # C++ spelling is a `using` alias to a fixed-size container
    # (templates/systemc/includes.py:includeTypes), not a struct template with
    # its own `::_bitWidth`, so its actual width is always this expression,
    # never a `::_bitWidth` reference.
    return emissionUtils.typeWidthExpr(
        type_row, emissionUtils.C,
        constSpelling=lambda key: emissionUtils.constReference_cpp(key, prj, config_scope),
        literalWidth=lambda v: str(prj.resolveTypeWidth(v)))

def sc_type_payload_name(payload, prj, config_override=None):
    # A bound `type`/`typeStruct` payload's positional template argument is a
    # (name, width) pair rather than the single name a `struct` payload
    # spells. A `typeStruct` payload bound to a structure is named exactly as
    # a struct payload would be; its second argument is that structure's own
    # width, spelled the same parameterizable-aware way sc_hdl_bridge_type
    # spells a structure's bridge width.
    kind = payload['kind']
    ref = prj.datatypeRef(kind, payload['structureKey'])
    name = _config_qualified_name(ref['name'], ref['isParameterizable'], config_override)
    if kind == 'types':
        # Mirror _config_qualified_name's own suffix choice: the connected
        # child's per-variant Config when supplied, else the bare `Config`
        # template parameter of a parameterizable parent.
        config_scope = config_override if config_override else BLOCK_CONFIG_PARAM
        width = _type_width_expr_cpp(ref['row'], prj, config_scope)
    elif ref['isParameterizable']:
        width = f"{name}::_bitWidth"
    else:
        width = str(ref['width'])
    return f"{name}, {width}"

# C++ spelling of an absent payload. The protocol templates default their
# optional parameters to this type and test presence against it
# (hasOptionalPayload in common/systemc/optionalPayload.h), so C++ admits
# exactly one name for absence and it
# is spelled here, in the layer that owns C++ spelling.
SC_NULL_PAYLOAD_TYPE = 'std::monostate'

def sc_payload_type_name(payload, prj, config_override=None):
    # Positional template argument(s) for one payload binding. Arity follows
    # the parameter's declared datatype, not the bound kind, so a companion
    # template has a fixed signature regardless of what a `typeStruct`
    # parameter happens to be bound to: `struct` is always one argument,
    # `type`/`typeStruct` are always two, name and width. An unbound optional
    # payload names no structure; when it still holds a slot it is spelled as
    # the absence sentinel, a two-argument payload's slot being the
    # (sentinel, width) pair its arity requires. The trailing unbound run is
    # dropped before here.
    if payload['datatype'] == 'struct':
        if payload['isNull']:
            return SC_NULL_PAYLOAD_TYPE
        return sc_struct_type_name(payload['structure'], payload['structureKey'], prj,
                                   config_override=config_override)
    if payload['isNull']:
        return f"{SC_NULL_PAYLOAD_TYPE}, {payload['defaultWidth']}"
    return sc_type_payload_name(payload, prj, config_override=config_override)

def sc_hdl_bridge_type(row, prj):
    # Verilated bridge type of one classified interface signal (getIntfSignals):
    # bool for a scalar pin, otherwise an sc_bv sized like the SystemC payload.
    if not row['vector']:
        return 'bool'
    match row['kind']:
        case 'fixed':
            return f"sc_bv<{row['width']}>"
        case 'payload':
            binding = row['binding']
            ref = prj.datatypeRef(binding['kind'], binding['structureKey'])
            if binding['kind'] == 'types':
                return f"sc_bv<{_type_width_expr_cpp(ref['row'], prj, BLOCK_CONFIG_PARAM)}>"
            if ref['isParameterizable']:
                return f"sc_bv<{sc_struct_type_name(binding['structure'], binding['structureKey'], prj)}::_bitWidth>"
            return f"sc_bv<{ref['width']}>"
        case 'bytes':
            binding = row['binding']
            return f"sc_bv<{sc_struct_type_name(binding['structure'], binding['structureKey'], prj)}::_byteWidth>"

def sc_boundary_pin_type(pin):
    # SystemC value type of one HDL boundary pin row (getVlTopBoundaryPins).
    return f"sc_bv<{pin['width']}>" if pin['vector'] else 'bool'

def block_config_decl(is_parameterizable):
    return 'template<typename Config>' if is_parameterizable else ''

def block_config_arg(is_parameterizable):
    return f'<{BLOCK_CONFIG_PARAM}>' if is_parameterizable else ''

def resolve_dut_variant_selection(block_data, variant):
    # Map a generated testbench file's `GENERATED_CODE_PARAM --variant=<name>`
    # to the concrete per-variant Config and instanceFactory variant key that
    # the rest of the testbench emission threads through.
    #
    #
    # When the DUT block has own `params:`, a missing variant selects the
    # anonymous/default variant when that descriptor exists. When it has no own
    # params (containers like `ip_top`), `--variant=` is not meaningful and
    # must not be present on the testbench's GENERATED_CODE_PARAM line.
    is_parameterizable = bool(block_data['isParameterizable'])
    default_config = block_data['defaultConfig'] if is_parameterizable else ''
    variant_configs = block_data['variantConfigs']
    has_own_params = bool(block_data['hasOwnParams'])
    if not has_own_params:
        if variant:
            block_name = block_data['blockInfo']['block']
            printError(
                f"Testbench generation for block {block_name!r} requested "
                f"variant {variant!r}, but the block declares no params: its "
                f"testbench GENERATED_CODE_PARAM line must not carry "
                f"--variant=."
            )
            exit(warningAndErrorReport())
        return {
            'configName':     default_config,
            'factoryVariant': '',
        }
    available = [d['variant'] for d in variant_configs]
    # The variant list reported below belongs to the block this VIEW was built
    # for, so the diagnostic names that block. `blockName` is not it on the
    # External path: refactor_tbExternal repoints it at the excluded DUT before
    # any section renders, which would name the DUT while listing the testbench
    # container's variants.
    block_name = block_data['blockInfo']['block']
    variant = variant or ''
    for desc in variant_configs:
        if desc['variant'] != variant:
            continue
        return {'configName': desc['structName'], 'factoryVariant': variant}
    if not variant:
        printError(
            f"Testbench generation for parameterizable block {block_name!r} "
            f"requires a file-level `--variant=<name>` on GENERATED_CODE_PARAM "
            f"because it has no anonymous/default variant. "
            f"Available variants: {available!r}."
        )
        exit(warningAndErrorReport())
    printError(
        f"Testbench generation for block {block_name!r} requested unknown "
        f"variant {variant!r}. Available variants: {available!r}."
    )
    exit(warningAndErrorReport())

def _resolve_cross_interface_ends(conn_data, prj):
    # Cross-interface semantics are part of the block-data view assembled
    # by processYaml.projectOpen.getBDCrossInterfaceBinds(). Keep this
    # accessor intentionally dumb so templates do not duplicate validation
    # or discovery logic.
    return conn_data.get('crossInterfaceEnds', []) or []


def cpp_module_name(includeName):
    # C++20 module name spelling for a context's project-owned include identity.
    # The identity is supplied by projectCreate/projectOpen; this helper only
    # sanitizes it into a legal module-name token. The sanitization primitive is
    # owned by core (processYaml.sanitizeIdentifierToken) so the template layer and
    # the projectCreate foreign-Config stub cannot drift.
    return processYaml.sanitizeIdentifierToken(includeName)

def cpp_block_module_name(blockName):
    # C++20 module name for a parameterizable block's own interface unit
    # (`<block>.cppm`). Spelled `<block>.block` so it stays distinct from the
    # context types module (`<context>`, from `<context>Includes.cppm`) the
    # block imports. The block identity comes from the block view
    # (`data['blockName']`), not from a filename.
    return f'{cpp_module_name(blockName)}.block'

def cpp_base_module_name(blockName):
    # C++20 module name for a block's Base/Inverted/Channels interface unit
    # (`<block>Base.cppm`). Spelled `<block>.base` so it stays distinct from the
    # block impl module (`<block>.block`, from `<block>.cppm`) and the context
    # types module (`<context>`) the base imports.
    return f'{cpp_module_name(blockName)}.base'

def cpp_socket_module_name(blockName):
    # C++20 module name for a block's Python-socket shell interface unit
    # (`<block>Socket.cppm`), distinct from the block impl module
    # (`<block>.block`) the shell stands in for.
    return f'{cpp_module_name(blockName)}.socket'

def cpp_tb_module_name(blockName):
    # C++20 module name for a block's testbench-top interface unit
    # (`<block>Testbench.cppm`). Spelled `<block>.testbench` so it stays distinct
    # from the block impl module (`<block>.block`), the base module
    # (`<block>.base`) and the External unit (`<block>.external`) it imports.
    return f'{cpp_module_name(blockName)}.testbench'

def cpp_tb_external_module_name(blockName):
    # C++20 module name for a block's testbench External interface unit
    # (`<block>External.cppm`). Spelled `<block>.external` so it stays distinct
    # from the testbench top (`<block>.testbench`) that imports it. For an
    # External retargeted at a `_tb` container the block identity is the excluded
    # DUT instance's module name resolved by refactor_tbExternal.
    return f'{cpp_module_name(blockName)}.external'

def cpp_registrar_module_name(projectName, parentBlock, childBlock):
    # C++20 module name for a parent-owned registrar trampoline unit. Spelled
    # `<project>.<parent>.<child>.registrar` so the same child reused under two
    # parents yields two distinct registrar modules. The identity components
    # (project, parent, child) come from persisted data.
    return f'{cpp_module_name(projectName)}.{cpp_module_name(parentBlock)}.{cpp_module_name(childBlock)}.registrar'


def cpp_child_registrar_module_name(projectName, childBlock):
    # Stable C++20 module identity for the one physical registrar aggregate
    # owned by a (project, child) pair. Parent-specific factory domains remain
    # inside the translation unit rather than multiplying physical modules.
    return f'{cpp_module_name(projectName)}.{cpp_module_name(childBlock)}.registrar'

# Template parameter of a Config emitted for a variant that sources parameters
# from its container: the Config of the block the instance sits in.
CONTAINER_CONFIG_PARAM = 'ContainerConfig'

def configType(value):
    # C++ type for a constant's Config struct member (and, value-keyed, its
    # template value-parameter): the narrowest fixed-width int that covers both
    # the constant's default and its declared worst case.
    valueType = value['valueType']
    if valueType == 'uint':
        maxValue = max(value['value'], value['maxValue'])
        return 'uint32_t' if maxValue <= 0xFFFFFFFF else 'uint64_t'
    if valueType == 'int':
        maxAbs = max(abs(value['value']), abs(value['maxValue']))
        return 'int32_t' if maxAbs <= 0x7FFFFFFF else 'int64_t'
    if valueType == 'real':
        return 'double'
    return valueType

def cpp_container_typed_instance_arg(instance):
    # Explicit template argument for `instanceFactory::createInstance<Impl>` when
    # the child is typed by the CONTAINER's Config, empty otherwise. Such a child
    # is a family of C++ types and the factory key carries no Config dimension,
    # so the container names the class directly.
    selection = instance['instanceConfigSelection']
    if not selection['containerTyped']:
        return ''
    return f'<{instance["instanceType"]}{cpp_config_arg(selection)}>'

def sc_instance_config_imports(data):
    out = []
    for moduleName in sorted(data['configModules']):
        out.append(f'import {moduleName};')
    for key, moduleName in sorted(data['containerTypedChildModules'].items()):
        out.append(f'import {cpp_block_module_name(moduleName)};')
    return out

def cpp_config_expression_name(expression):
    # C++ spelling of a persisted Config expression. A containerParam binding
    # composes the child's Config template with the concrete parent Config.
    if expression['kind'] == 'default':
        return expression['name']
    name = expression['descriptor']['structName']
    if expression['kind'] == 'template':
        return f'{name}<{cpp_config_expression_name(expression["container"])}>'
    return name

def cpp_config_struct_name(configSelection):
    # Emitted C++ Config struct name for a neutral per-instance selection from
    # _resolveInstanceConfigFields: '' when the block is not parameterizable, the
    # selected descriptor's struct when it binds a per-variant override, else the
    # block's default Config.
    if configSelection['inheritContainer']:
        # Contained-block config inheritance: spell the container's own template
        # symbol; C++ resolves the concrete struct at the container's site.
        return BLOCK_CONFIG_PARAM
    if not configSelection['isParameterizable']:
        return ''
    desc = configSelection['descriptor']
    if desc is None:
        return configSelection['defaultConfig']
    name = desc['structName']
    if desc['containerSourced']:
        # A variant that sources parameters from its container emits a Config
        # TEMPLATE, so the site names it applied to the container's own Config:
        # the concrete struct is resolved where the container is instantiated.
        # Every such site renders inside a container class template, because a
        # container that declares the sourced parameter always has own params.
        return f'{name}<{BLOCK_CONFIG_PARAM}>'
    return name

def cpp_config_arg(configSelection):
    # SystemC template-argument suffix (`<Config>`) for a neutral per-instance
    # selection: empty when the child block is not a class template (no own
    # params), even if parameterizable, since `<X>` at a cast site would name a
    # non-template class.
    name = cpp_config_struct_name(configSelection)
    return f'<{name}>' if configSelection['hasOwnParams'] and name else ''

# Firmware artifacts of every context share one fixed namespace. Unlike the
# per-context module namespace there is nothing to derive it from, so this is the
# single source: the fw scaffold and the fw region emitters both spell it from here.
FW_NAMESPACE = 'fw_ns'

def cpp_namespace_name(includeName):
    return f'{cpp_module_name(includeName)}_ns'

def cpp_test_namespace_name(includeName):
    # Generated structure tests are exported from a sibling namespace so they
    # stay separate from the functional types in cpp_namespace_name.
    return f'{cpp_module_name(includeName)}_test_ns'

def cpp_context_include_lines(prj, context):
    # The dependency lines for one context's types module: a C++20 `import` plus
    # its `using namespace`. Shared by the SystemC class-decl templates so the
    # import spelling stays consistent across them.
    moduleName = cpp_module_name(prj.contextModuleIdentity[context])
    return [f'import {moduleName};',
            f'using namespace {cpp_namespace_name(prj.contextModuleIdentity[context])};']

def cpp_block_context_include_lines(prj, block_data):
    # The import and using lines for every context module the block's types
    # come from, for a header that names those types unqualified.
    lines = []
    for context in block_data['includeContext']:
        if context in block_data['includeFiles'].get('include_cppm', {}):
            lines.extend(cpp_context_include_lines(prj, context))
    return lines

def sc_channel_header_includes(intf_types, block_data):
    # `#include "<chnl>_channel.h"` for each interface type's channel. Shared by
    # the block Base/class dependency sets and the testbench External, which each
    # supply their own interface-type set.
    return [f'#include "{get_intf_defs(intfType, block_data)["sc_channel"]["type"]}_channel.h"'
            for intfType in sorted(intf_types)]

def cpp_own_config_import(data):
    # Empty for a block parameterizable only through a contained child.
    module = data['ownConfigModule']
    if not module:
        return []
    return [f'import {module};']

def sc_base_dependency_includes(prj, data):
    # Dependency lines a block's Base/Inverted/Channels declaration
    # (baseClassDecl) needs, returned as ordered (kind, text) pairs mirroring
    # sc_class_dependency_includes. kind is 'include' for a textual #include or
    # 'import' for a C++20 module import / using-namespace line.
    #
    # Two rendering contexts share this set so they cannot drift:
    #   * baseClassDecl (classic mode) emits the lines inline ahead of the
    #     classes.
    #   * the base-module GMF scaffold (moduleScaffold.baseModuleHeader) splits
    #     them: 'include' lines go in the global module fragment, 'import' lines
    #     after `export module`.
    out = list()
    # A block-local derived constant may call clog2.
    if data['blockUsesClog2']:
        out.append(('include', '#include "clog2.h"'))
    block_intf_set = get_set_intf_types(data['interfaceTypes'], data)
    # With no interfaces the channel headers (which transitively pull the common
    # factory base) are absent, so include it directly.
    if not block_intf_set:
        out.append(('include', '#include "blockBase.h"'))
    for line in sc_channel_header_includes(block_intf_set, data):
        out.append(('include', line))
    for context in data['includeContext']:
        # INCLUDEFILES carries no include_cppm key at all for a project whose
        # every context is smartInclude-empty, so the file type is optional here.
        if context in data['includeFiles'].get('include_cppm', {}):
            for line in cpp_context_include_lines(prj, context):
                out.append(('import', line))
    return out

def sc_class_dependency_includes(prj, data):
    # The dependency lines a block's class declaration needs, returned as
    # ordered (kind, text) pairs. kind is 'include' for a textual #include or
    # 'import' for a C++20 module import / using-namespace line.
    #
    # Two rendering contexts share this set so they cannot drift:
    #   * classDecl (classic mode) emits the lines inline, in order, ahead of
    #     the class, interleaving the context imports between the config-policy
    #     includes and regBusDecode.h.
    #   * the block-module GMF scaffold (moduleScaffold.blockModuleHeader)
    #     splits them: 'include' lines go in the global module fragment, the
    #     'import' lines after `export module`.
    out = list()
    out.append(('include', '#include "logging.h"'))
    out.append(('include', '#include "instanceFactory.h"'))
    # The block's own Base is a C++20 module interface unit (`<block>Base.cppm`,
    # `export module <block>.base;`), imported rather than textually included.
    # As an 'import' pair it is emitted inline in classic mode (namespace-scope
    # import in a plain header) and, in the block-module GMF, after
    # `export module` alongside the context imports.
    out.append(('import', f'import {cpp_base_module_name(data["blockModuleName"])};'))
    # The class declaration names each port's channel type (e.g.
    # push_ack_channel<...>) directly as a member, so it needs the channel
    # header for every interface the block uses, matching sc_base_dependency_includes.
    for line in sc_channel_header_includes(get_set_intf_types(data['interfaceTypes'], data), data):
        out.append(('include', line))
    if len(data['registers']) > 0 or len(data["memories"]) > 0:
        out.append(('include', '#include "addressMap.h"'))
    if len(data['registers']) > 0:
        out.append(('include', '#include "hwRegister.h"'))
    needsHwMemory = len(data["memories"]) > 0 or len(data.get('memoriesParent', {})) > 0
    registerDecode = data['addressDecode']['hasDecoder'] and (not data['enableRegConnections'] or data['blockInfo']['isRegHandler'])
    if data['blockInfo']['isRegHandler']:
        # A reg-handler's memories are surfaced as memoryPorts or regType:memory
        # registerPorts (blockRegs.get_hwregs emits hwMemoryPort members and
        # addMemory() for both), never as data['memories'], so the scan below
        # never reaches them. Include hwMemory.h whenever any such port exists.
        if data['memoryPorts'] or any(p['regType'] == 'memory' for p in data['registerPorts'].values()):
            needsHwMemory = True
    elif registerDecode:
        for reg, regData in data['registers'].items():
            if regData['regType'] == 'memory':
                needsHwMemory = True
                break
    if needsHwMemory:
        out.append(('include', '#include "hwMemory.h"'))
    # The constructor sizes each memory with the block's word-lines expression
    # inline (wordLinesExpr -> constReference_cpp), which may call clog2.
    if needsHwMemory and data['blockUsesClog2']:
        out.append(('include', '#include "clog2.h"'))
    thunker_protocols = sc_thunker_protocols(data, prj)
    for proto in sorted(thunker_protocols):
        out.append(('include', f'#include "{proto}_port_thunker.h"'))
    # As an 'import' pair each is emitted inline in classic mode and, in a
    # block-module GMF caller, after `export module` alongside the context imports.
    for line in cpp_own_config_import(data):
        out.append(('import', line))
    for line in sc_instance_config_imports(data):
        out.append(('import', line))
    for context in data['classIncludeContext']:
        if context in data['includeFiles'].get('include_cppm', {}):
            for line in cpp_context_include_lines(prj, context):
                out.append(('import', line))
    if data['addressDecode']['isRegBusRouter']:
        out.append(('include', '#include "regBusDecode.h"'))
    if data['timeouts']:
        out.append(('include', '#include "a2cTimeout.h"'))
    return out

def sc_class_module_usings(prj, data):
    # The `using namespace` lines a block's class body needs to spell imported
    # interface-context types unqualified, ordered and deduplicated. A
    # using-directive CLOSES the C++20 module preamble, so these are emitted at
    # the head of the CLASS region (after the `// user imports here` slot) rather
    # than in moduleExport, which keeps that slot a legal preamble slot for
    # hand-authored imports. Shared by classDecl and blockRegs so the two class
    # emitters cannot drift; mirrors moduleExport's own using sources
    # (dependency set + interface-context set).
    out = list()
    seen = set()
    for kind, line in sc_class_dependency_includes(prj, data):
        if line.startswith('using namespace ') and line not in seen:
            out.append(line)
            seen.add(line)
    for context in data['includeContext']:
        if context in data['includeFiles'].get('include_cppm', {}):
            for line in cpp_context_include_lines(prj, context):
                if line.startswith('using namespace ') and line not in seen:
                    out.append(line)
                    seen.add(line)
    return out

def wrap_module_namespace(args, data, lines):
    if args.mode != 'module':
        return lines
    namespaceName = cpp_namespace_name(data['contextModuleIdentity'])
    return [f'export namespace {namespaceName} {{'] + lines + [f'}} // namespace {namespaceName}']

def cpp_fw_namespace_name(contextModuleIdentity):
    # A context's firmware declarations live in their own namespace nested under
    # fw_ns, so two contexts declaring the same type name stay distinct when one
    # firmware header includes both.
    return f'{FW_NAMESPACE}::{cpp_module_name(contextModuleIdentity)}'

def fw_namespace_surface(data):
    # Opens the context's firmware namespace and folds it into fw_ns, so firmware
    # that opens `namespace fw_ns` reads the names unqualified.
    own = cpp_module_name(data['contextModuleIdentity'])
    return [f'namespace {FW_NAMESPACE}::{own} {{}}',
            f'namespace {FW_NAMESPACE} {{ using namespace {own}; }}']

def wrap_fw_namespace(args, data, lines):
    # Each fw header region carries its own complete namespace block rather than
    # sharing one opened outside the regions, so a region that emits nothing
    # leaves no unbalanced brace behind. Adjacent blocks reopen the same
    # namespace, so later regions still see earlier regions' declarations.
    # Emission mode is exclusive, so this and wrap_module_namespace never both fire.
    if args.mode != 'fw':
        return lines
    namespaceName = cpp_fw_namespace_name(data['contextModuleIdentity'])
    return [f'namespace {namespaceName} {{'] + lines + [f'}} // namespace {namespaceName}']

def wrap_module_test_namespace(args, data, lines):
    if args.mode != 'module':
        return lines
    namespaceName = cpp_test_namespace_name(data['contextModuleIdentity'])
    return [f'export namespace {namespaceName} {{'] + lines + [f'}} // namespace {namespaceName}']

def sc_hdl_member_names(intf_name):
    """The HDL wrapper's Verilated bridge and BFM member names for one port.

    A member named like a class hides that class for the rest of the wrapper.
    No class or alias the interface library declares ends in `_inst`, so
    `<port>_hdl_inst` and `<port>_bfm_inst` never name a library type
    (unittest/test_hdl_wrapper_member_names.py checks the shipped library).
    This says nothing about ports colliding with each other: a port named
    `foo_hdl_inst` still clashes with the bridge member of a port `foo`.
    """
    return intf_name + '_hdl_inst', intf_name + '_bfm_inst'

def sc_gen_modport_signal_blast(port_data, prj, block_data, swap_dir=False):

    out = {}
    connectionData = port_data.get('connection', {})
    intf_data = get_intf_data(connectionData, prj)
    intf_type = get_intf_type(intf_data['interfaceType'], block_data)
    intf_name = port_data['name']
    intf_modp = port_data['direction']

    interface_defs = block_data['interface_defs']
    assert(intf_type in interface_defs and
           intf_modp in interface_defs[intf_type]['modports'])

    intf_def = interface_defs[intf_type]


    if swap_dir :
        intf_modp = inverse_portdir(intf_modp)

    out['is_skip'] = intf_def.get('skip', False)
    out['multicycle_types'] = intf_def['sc_channel']['multicycle_types']
    out['backpressure_arg'] = sc_backpressure_arg(intf_def, port_data)
    out['description'] = intf_data['desc']
    out['intf_name'] = intf_name

    # Parameter. The view resolves every struct parameter of the definition in
    # declaration order, so each one is present here without this layer
    # re-deriving the set from the interface's declared structures.
    param_bindings = prj.getIntfParamBindings(intf_def, intf_data['structures'])
    payload_params = sc_payload_params(param_bindings)
    required_params, optional_params = sc_split_payload_params(payload_params)

    # Interface parameters declaration, in declaration order.
    chnl_params = ', '.join(sc_payload_type_name(binding, prj)
                            for binding in payload_params)

    if intf_def['sc_channel']['param_cast']:
        if LEGACY_COMPAT_MODE:
            chnl_params = intf_def['sc_channel']['param_cast'] + ' < ' + chnl_params + ' >'
        else:
            chnl_params = intf_def['sc_channel']['param_cast'] + '<' + chnl_params + '>'

    if LEGACY_COMPAT_MODE:
        if chnl_params == '':
            chnl_params = ' '
        else:
            chnl_params = ' ' + chnl_params + ' '

    chnl_dir = 'in' if intf_modp == 'dst' else 'out'
    chnl_type = intf_def['sc_channel']['type'] + '_channel'
    port_type = intf_def['sc_channel']['type'] + '_' + chnl_dir

    # A port that takes a whole register array is a vector of ports.
    out['array_count'] = port_data['arrayCount']
    #out['channel_decl'] = f"{chnl_type}<{chnl_params}> {intf_name}_chnl;"
    out['channel_type'] = f"{chnl_type}<{chnl_params}>"
    out['channel_decl'] = f"{sc_vector_of(out['channel_type'], out['array_count'])} {intf_name};"
    out['port_decl'] = f"{sc_vector_of(f'{port_type}<{chnl_params}>', out['array_count'])} {intf_name};"
    # The initial-value argument of a channel built for this port, as the
    # connection's own channel takes it.
    initial_value = sc_register_initial_value(intf_def, connectionData, prj)
    typenameKw = 'typename ' if '<Config>' in chnl_params else ''
    out['initial_value_arg'] = ('' if initial_value is None
                                else f", {typenameKw}{chnl_params.strip()}::_packedSt({initial_value})")

    hdl_intf_type = intf_def['sc_channel']['type'] + '_hdl_if'
    hdl_intf_name, bfm_name = sc_hdl_member_names(intf_name)
    out['hdl_inst_name'] = hdl_intf_name
    out['bfm_inst_name'] = bfm_name

    # Verilated bridge types, positional: one per required struct parameter,
    # then one per isEval hdlparam, then the optional tail. A dropped entry here
    # silently retypes every later argument, so no loop may skip.
    #
    # An optional payload contributes a bridge type only when it types an
    # interface signal, because only then does the HDL boundary have a port for
    # it. Such a port exists whether or not the payload is bound, so a
    # gap-filling unbound payload still occupies its slot at its parameter's
    # defaultWidth; the hdl_if declaration below trims its trailing unbound run
    # off optional_params, relying on the bridge template's own defaults there.
    rows = prj.getIntfSignals(intf_def, intf_data['structures'], intf_modp)
    signal_of = {row['signalType']: row for row in rows}
    bridge_prefix = [sc_hdl_bridge_type(prj.intfBindingClass(binding), prj)
                     for binding in required_params]
    bridge_prefix += [sc_hdl_bridge_type(signal_of[hdlparam], prj)
                      for hdlparam, hdlDef in (intf_def['hdlparams'] or {}).items()
                      if hdlDef['isEval']]

    hdl_if_bv_types = bridge_prefix + [sc_hdl_bridge_type(prj.intfBindingClass(binding), prj)
                                       for binding in optional_params
                                       if binding['typesSignal']]

    hdl_if_params = ', '.join(hdl_if_bv_types)

    hdl_if_type = f"{hdl_intf_type}<{hdl_if_params}>"
    if out['array_count'] is None:
        out['hdl_if_decl'] = f"{hdl_if_type} {hdl_intf_name};"
    else:
        out['hdl_if_decl'] = f"std::array<{hdl_if_type}, {out['array_count']}> {hdl_intf_name};"

    # The BFM splices the bridge group before the optional payload group, so
    # every optional bridge slot must stay occupied, an unbound one at its
    # parameter's defaultWidth, or a later payload argument would shift into
    # the wrong slot. The hdl_if declaration's bridge group is last, so it can
    # keep using the trimmed run instead.
    bfm_bridge_types = bridge_prefix + [sc_hdl_bridge_type(prj.intfBindingClass(binding), prj)
                                        for binding in param_bindings
                                        if binding['isOptional'] and binding['typesSignal']]

    # BFM arguments: the payload list split at its required/optional boundary,
    # with the whole Verilated bridge group spliced in between, because that is
    # the order the hand-written BFM template declares.
    chnl_params = ', '.join([sc_payload_type_name(binding, prj)
                             for binding in required_params]
                            + bfm_bridge_types
                            + [sc_payload_type_name(binding, prj)
                               for binding in optional_params])

    chnl_dir = intf_modp
    chnl_type = intf_def['sc_channel']['type'] + '_' + chnl_dir + '_bfm'

    out['bfm_type'] = f"{chnl_type}<{chnl_params}>"
    out['bfm_decl'] = f"{sc_vector_of(out['bfm_type'], out['array_count'])} {bfm_name};"
    if out['array_count'] is None:
        out['bfm_ctor_init'] = f"{bfm_name}(\"" + bfm_name + "\")"
    else:
        out['bfm_ctor_init'] = f"{bfm_name}(\"{bfm_name}\", {out['array_count']})"

    out['intf_modp'] = intf_modp

    # Blasted interface ports, one flat pin set per array element
    out['dut_ports_decl'] = []
    for pin_prefix, hdl_ref in sv_pin_prefixes(port_data, hdl_intf_name):
        for intf_sig in intf_def['signals']:
            out['dut_ports_decl'].append(f"dut_hdl->{pin_prefix}_{intf_sig}({hdl_ref}.{intf_sig});")

    # The SystemC port each boundary pin has on the HDL module that takes this
    # modport, with the bridge type it carries.
    out['hdl_pins'] = [{'pin': f"{pin_prefix}_{row['signal']}", 'signal': row['signal'], 'kind': row['kind'],
                        'scPort': 'sc_in' if row['direction'] == 'input' else 'sc_out',
                        'type': sc_hdl_bridge_type(row, prj)}
                       for pin_prefix in port_data['pinPrefixes'] for row in rows]

    # Assignment port <-> interface
    out['assign'] = []
    for row in rows:
        intf_sig = row['signal']
        is_input = row['direction'] == 'input'
        assign_lhs = f"{intf_name}.{intf_sig}" if is_input else f"{intf_name}_{intf_sig}"
        assign_rhs = f"{intf_name}_{intf_sig}" if is_input else f"{intf_name}.{intf_sig}"
        out['assign'].append(f"assign {assign_lhs} = {assign_rhs};")

    return out

def sc_multicycle_ctor_args(conn_data, multicycle_types, prj, warn=True):
    """Trailing multicycle/tracker arguments for a channel constructor.

    Every emitter that constructs a channel must use this, otherwise the
    channel falls back to the constructor overload that leaves its multicycle
    buffer null and the first burst access segfaults.

    Args:
        conn_data: the connection row naming the interface. Either a
            connectDouble connection row (`maxTransferSize` and `tracker`
            schema-guaranteed), a testbench-synthesized connectionMaps row
            (`_cm_synth_conn` in templates/systemc/testbench.py; carries
            `maxTransferSize` but no `tracker` field, that schema having no
            alloc/dealloc concept for a local-only channel), or a register
            connection row (no `interfaceKey`; contributes no arguments).
        multicycle_types: the interface definition's
            `sc_channel.multicycle_types` flag; when false the channel type
            has no multicycle constructor overload and `extra` stays empty.
        warn: cleared by secondary emitters so a misconfigured interface is
            reported once rather than once per generated hierarchy.

    Returns:
        (extra, autoMode) pair of literal C++ argument text, each already
        carrying its leading comma when non-empty so callers can append both
        unconditionally.
    """
    extra = ''
    # we may have a multicycle interface
    if 'interfaceKey' in conn_data:
        interfaceInfo = prj.data['interfaces'][conn_data['interfaceKey']]
        interfaceSize = interfaceInfo['maxTransferSize']
        # did the connection specify an interface maxTransferSize
        if conn_data['maxTransferSize'] != "0": # check for override
            interfaceSize = conn_data['maxTransferSize'] # override interface setting from connection
        trackerType = interfaceInfo['trackerType']
        multiCycleMode = interfaceInfo['multiCycleMode']
        autoModeMapping = {
            "": "",
            "alloc": ", INTERFACE_AUTO_ALLOC",
            "dealloc": ", INTERFACE_AUTO_DEALLOC",
            "allocReq": ", INTERFACE_AUTO_ALLOC, INTERFACE_AUTO_OFF",
            "deallocReq": ", INTERFACE_AUTO_DEALLOC, INTERFACE_AUTO_OFF",
            "allocAck": ", INTERFACE_AUTO_OFF, INTERFACE_AUTO_ALLOC",
            "deallocAck": ", INTERFACE_AUTO_OFF, INTERFACE_AUTO_DEALLOC"
        }
        autoMode = autoModeMapping.get(conn_data.get('tracker', ""), "")
    else:
        # register interface
        interfaceSize = 0
        trackerType = ''
        multiCycleMode = ''
        autoMode = ''

    if multicycle_types:
        #- fixed_size        #
        #- header_tracker    # for rdyVldBurst tracker tag comes from field in the header (based on field with "generator: tracker(xxx)"" in structures where xxx is the tracker name)
        #- header_size       # for rdyVldBurst size comes from field in the header (based on field with "generator: tracker(length)"" in structures)
        #- api_list_tracker  # tracker tag comes from write api and push_context
        #- api_list_size     # size comes from write api and push_context

        if multiCycleMode != "":
            if trackerType != "":
                trackerType = f'tracker:{trackerType}'
            extra = f', "{multiCycleMode}", {interfaceSize}, "{trackerType}"'
        elif warn and (interfaceSize != "0" or trackerType):
            print(f"warning: interface {conn_data['interfaceKey']} has a maxTransferSize or trackerType but no multiCycleMode")

    return extra, autoMode

def sc_register_initial_value(intf_def, conn_data, prj):
    """A channel that carries a register starts at the register's defaultValue,
    so every channel on the register's path reads the same value before the
    first write. Returns that value as hex, or None when the channel carries no
    register or its type takes no initial value."""
    if not (intf_def['sc_channel']['set_initial_value'] and 'register' in conn_data):
        return None
    return hex(prj.getConst(conn_data['defaultValue']))


def sc_gen_block_channels(conn_data, prj, block_data):

    out = {}

    intf_type = get_intf_type(conn_data['interfaceType'], block_data)
    intf_data = get_intf_data(conn_data, prj)
    chnl_name = get_channel_name(conn_data)

    interface_defs = block_data['interface_defs']
    assert(intf_type in interface_defs)

    intf_def = interface_defs[intf_type]

    out['is_skip'] = intf_def.get('skip', False)
    out['multicycle_types'] = intf_def['sc_channel']['multicycle_types']
    out['backpressure_arg'] = sc_backpressure_arg(intf_def, conn_data)
    out['intf_name'] = chnl_name
    out['chnl_name'] = chnl_name
    out['desc'] = intf_data['desc']
    out['initial_value'] = sc_register_initial_value(intf_def, conn_data, prj)

    # The channel's struct template arguments are typed by the connected
    # child's per-variant Config. `configOverride` is the winning end's neutral
    # Config selection (or None when no end of the connection is
    # parameterizable); spell it here into the C++ struct name. When None,
    # sc_struct_type_name falls back to its `<Config>` placeholder, which is
    # appropriate inside leaf parameterizable parents that remain class
    # templates.
    config_override_selection = conn_data['configOverride']
    config_override = cpp_config_struct_name(config_override_selection) if config_override_selection else None
    out['config_override'] = config_override

    # Interface parameters declaration, in declaration order. A gap-filling
    # absence sentinel still occupies its argument slot.
    param_bindings = prj.getIntfParamBindings(intf_def, intf_data['structures'])
    chnl_params = ', '.join(sc_payload_type_name(binding, prj,
                                                 config_override=config_override)
                            for binding in sc_payload_params(param_bindings))

    if intf_def['sc_channel']['param_cast']:
        if LEGACY_COMPAT_MODE:
            chnl_params = intf_def['sc_channel']['param_cast'] + ' < ' + chnl_params + ' >'
        else:
            chnl_params = intf_def['sc_channel']['param_cast'] + '<' + chnl_params + '>'

    if LEGACY_COMPAT_MODE:
        if chnl_params == '':
            chnl_params = ' '
        else:
            chnl_params = ' ' + chnl_params + ' '

    chnl_type = intf_def['sc_channel']['type'] + '_channel'

    #out['channel_decl'] = f"{chnl_type}<{chnl_params}> {chnl_name}_chnl;"
    out['channel_type'] = f"{chnl_type}<{chnl_params}>"
    out['channel_decl'] = f"{sc_vector_of(out['channel_type'], conn_data['arrayCount'])} {chnl_name};"

    return out


def sc_declare_channels(data, prj, indent, block_data):
    out = []
    for channelType in data["connectDouble"]:
        for key, value in data["connectDouble"][channelType].items():
            chnlInfo = sc_gen_block_channels(value, prj, block_data)
            if not chnlInfo['is_skip']:
                out.append(f'{indent}// {chnlInfo["desc"]}')
                out.append(indent + chnlInfo['channel_decl'])
    return out


def _payload_config_name(payload):
    # Spell the C++ Config struct name for a thunker payload's neutral Config
    # selection. buildThunkerView sets 'configSelection' on every payload; its value
    # is None for a non-parameterizable side, which spells to empty.
    configSelection = payload['configSelection']
    return cpp_config_struct_name(configSelection) if configSelection else ''


def _qualified_payload_type_name(payload, prj):
    """Positional template argument(s) for one thunker payload, its type name
    qualified by its owning context's namespace. A composed container imports
    every child project's types module, and two projects may declare same-named
    payloads, so the bare name can be ambiguous there. An unbound optional
    payload names no declaration and is spelled as the absence sentinel."""
    spelled = sc_payload_type_name(payload, prj,
                                   config_override=(_payload_config_name(payload) or None))
    if payload['isNull']:
        return spelled
    ref = prj.datatypeRef(payload['kind'], payload['structureKey'])
    namespace = cpp_namespace_name(prj.contextModuleIdentity[ref['context']])
    if payload['kind'] == 'types' and not ref['isParameterizable']:
        # A type payload spells as (name, width). A fixed type's width may
        # name a constant, which would be as ambiguous across the imported
        # contexts as the type name itself, so the resolved width is spelled
        # as its literal value instead. A parameterizable type's width is a
        # Config-scoped reference and the Config struct name is already
        # owner-qualified.
        return f"{namespace}::{ref['name']}, {ref['width']}"
    return f"{namespace}::{spelled}"


def _thunker_member_type(flagged, prj):
    # View creation resolves each side's payload bindings, Config ownership and
    # the direct-copy verdicts. Keep this helper limited to SystemC spelling of
    # that already-valid view.
    #
    # The hand-written thunker template fixes its argument order as up-required,
    # down-required, one verdict bool per required payload pair, up-optional,
    # down-optional. Each side is split at its own required/optional boundary and
    # the other side is spliced in between, the same prefix/suffix cut a BFM
    # declaration uses for its Verilated bridge group. Declared order is
    # preserved within every group and no payload is reordered.
    #
    # Each bool tells the thunker's copy sites for that payload pair that the two
    # declarations emit identical member storage, so the value may be transferred
    # whole rather than packed and unpacked field by field. The class template
    # defaults every flag to false, so a false verdict is spelled explicitly only
    # to keep the slots positional. The verdicts sit before the optional group
    # because that group's trailing unbound run is dropped and left to the
    # template's defaults; a trailing bool would then land in a payload slot.
    thunker = flagged['thunker']
    channel_type = thunker['channelType']
    up_required, up_optional = sc_split_payload_params(
        [payload for payload in thunker['payloads'] if payload['side'] == 'parent'])
    down_required, down_optional = sc_split_payload_params(
        [payload for payload in thunker['payloads'] if payload['side'] == 'child'])
    args = [_qualified_payload_type_name(payload, prj)
            for payload in up_required + down_required]
    args += ['true' if pair['directCopy'] else 'false'
             for pair in thunker['payloadPairs']]
    # Every optional group is full length, so a payload one side leaves unbound
    # still holds its slot and no payload shifts into another's; drop the
    # trailing unbound run and let the template's defaults supply the sentinel,
    # exactly as the channel and BFM declarations do.
    args += [_qualified_payload_type_name(payload, prj)
             for payload in sc_payload_params(up_optional + down_optional)]
    return f"{channel_type}_port_thunker<{', '.join(args)}>"


def _thunker_member_name(flagged, conn_data, is_connection_map):
    # Stable thunker member naming:
    #   * connectionMap (one child end per map): thunker_<instanceName>
    #   * connection (peer-to-peer): thunker_<channelName>_<endInstance>
    inst = flagged.get('instance') or ''
    if is_connection_map:
        return f"thunker_{inst}"
    return f"thunker_{get_channel_name(conn_data)}_{inst}"


def _flagged_thunker_ends(data, prj):
    # Every cross-interface end this container adapts, in emission order, as
    # (flagged end, owning connection row, is_connection_map). Three collections
    # carry them: peer-to-peer channel connections, connectionMap binds whose
    # child end is the local end of the map, and testbench External DUT-boundary
    # binds (connections pruned to an excluded DUT instance, a flat dict rather
    # than grouped by channelType, whose surviving end is a contained instance
    # port and so takes the peer-to-peer member naming).
    if prj is None:
        return
    for channelType in data.get("connectDouble", {}):
        for value in data["connectDouble"][channelType].values():
            for flagged in _resolve_cross_interface_ends(value, prj):
                yield flagged, value, False
    for value in data.get("connectionMaps", {}).values():
        for flagged in _resolve_cross_interface_ends(value, prj):
            yield flagged, value, True
    for value in data.get("prunedConnections", {}).values():
        for flagged in _resolve_cross_interface_ends(value, prj):
            yield flagged, value, False


def sc_declare_thunkers(data, prj, indent, block_data):
    # Emit one thunker member declaration per flagged cross-interface end.
    out = []
    for flagged, value, is_connection_map in _flagged_thunker_ends(data, prj):
        member_type = _thunker_member_type(flagged, prj)
        member_name = _thunker_member_name(flagged, value, is_connection_map)
        out.append(f"{indent}{member_type} {member_name};")
    return out


def sc_backpressure_arg(intf_def, conn_data):
    # A definition whose backpressure a design may lower declares channels and
    # thunkers that take the row's effective value as a constructor argument.
    # Every other definition's channel class fixes its own setTimed behaviour.
    if intf_def['timing'] == 'elastic' and intf_def['backpressure']['overridable']:
        return ', BACKPRESSURE_ALLOWED' if conn_data['effectiveBackpressure'] else ', BACKPRESSURE_NONE'
    return ''


def sc_thunker_backpressure_arg(conn_data, prj):
    # The thunker's owned channel carries the traffic of the connection or
    # connectionMap row that flags it.
    intf_def = prj.data['interface_defs'][prj.data['interfaces'][conn_data['interfaceKey']]['interfaceTypeKey']]
    return sc_backpressure_arg(intf_def, conn_data)


def sc_thunker_protocols(data, prj):
    # Return the set of SystemC channel type stems (e.g. 'rdy_vld',
    # 'req_ack') for which this container emits at least one thunker. Callers
    # use the set to emit the matching `<channel_type>_port_thunker.h` include.
    protocols = set()
    for flagged, _value, _is_connection_map in _flagged_thunker_ends(data, prj):
        protocols.add(flagged['thunker']['channelType'])
    return protocols

def inverse_portdir(port):
    assert(port in ['src', 'dst'])
    return 'src' if port == 'dst' else 'dst'

def lookup_struct(struct_key, struct_dict):
    return struct_dict.get(struct_key, None)

def get_struct_width(struct_key, struct_dict):
    # Every caller passes a structureKey the project database resolves. A key
    # that does not resolve is a broken invariant, not a width of zero: zero is
    # a width projectCreate rejects for a type, and returning it here would
    # spell an illegal `sc_bv<0>` or `bit [-1:0]` into the generated file.
    # Stop instead, so the malformed file is never written.
    struct = lookup_struct(struct_key, struct_dict)
    if struct is None:
        printError(f"structureKey '{struct_key}' does not name a structure in the "
                   f"project database, so it supplies no width.")
        exit(warningAndErrorReport())
    return struct['width']

def sc_explicit_row_bytes(row, prj):
    """Address stride between rows that the model spells out for a memory or
    memory register, or None when the structure is not parameterizable.

    hwMemory, hwMemoryPort and addMemory derive a stride from the bound
    variant's width. That matches the address map only when the structure has
    one width."""
    if prj.data['structures'][row['structureKey']]['isParameterizable']:
        return row['rowBytes']
    return None

def get_sorted_memories(data):
    if 'memoriesParent' in data:
        memoryKey = 'memoriesParent'
    else:
        memoryKey = 'memories'
    mems = dict(filter(lambda x: x[1]['regAccess'], data[memoryKey].items()))
    mems = dict(sorted(mems.items(), key=lambda item: item[1]["offset"]))
    return mems

def sc_concrete_dut(sv_wrapper, standalone_variants):
    # Select the non-templated SC wrapper's single DUT top: the first standalone
    # variant's trampoline when the block has any, the body DUT otherwise.
    if standalone_variants:
        v = next(iter(standalone_variants))
        return {
            'svModule':  sv_wrapper['variantTops'][v],
            'dutClass':  sv_wrapper['variantDutClasses'][v],
            'dutHeader': sv_wrapper['variantDutHeaders'][v],
            'vcsDutHeader': sv_wrapper['variantVcsDutHeaders'][v],
            'xceliumDutHeader': sv_wrapper['variantXceliumDutHeaders'][v],
            'questaDutHeader': sv_wrapper['variantQuestaDutHeaders'][v],
        }
    return {
        'svModule':  sv_wrapper['bodyModule'],
        'dutClass':  sv_wrapper['dutClass'],
        'dutHeader': sv_wrapper['dutHeader'],
        'vcsDutHeader': sv_wrapper['vcsDutHeader'],
        'xceliumDutHeader': sv_wrapper['xceliumDutHeader'],
        'questaDutHeader': sv_wrapper['questaDutHeader'],
    }

def get_intf_defs(intf_type, block_data):
    """Get interface definition for given interface type
    
    Args:
        intf_type: Canonical interface type name (resolve aliases with
                   get_intf_type first)
        block_data: Block data dict containing interface_defs

    Returns:
        Interface definition dict. Raises KeyError naming the type when the
        block's view carries no row for it.
    """
    return block_data['interface_defs'][intf_type]
