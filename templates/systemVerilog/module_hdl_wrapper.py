import pysrc.intf_gen_utils as intf_gen_utils
from pysrc.systemVerilogGeneratorHelper import importPackages
from templates.systemVerilog.package import parameterizedDeclLines
import textwrap

# args from generator line
# prj object
# data set dict
def render(args, prj, data):

    return textwrap.indent(render_sv(args, prj, data), ' '*args.sectionindent)


def pair_registrations(prj, data, parent, variant):
    if parent:
        view = prj.getRegistrarConfigView(data['qualBlock'], parent)
    else:
        owner = prj.config.getConfig('PROJECTNAME')
        pairs = [
            pair for (_pairParent, child), pair in prj.registrarPairs.items()
            if child == data['qualBlock'] and pair['ownerProject'] == owner]
        if not pairs:
            return []
        view = prj.getRegistrarConfigView(
            data['qualBlock'], pairs[0]['parent'])
    registrations = []
    seen = set()
    for registration in view['verifRegistrations']:
        if not registration['pairSpecific'] \
                or registration['variant'] != variant \
                or registration['topModule'] in seen:
            continue
        seen.add(registration['topModule'])
        registrations.append(registration)
    return registrations


def render_sv(args, prj, data):

    # ports blaster
    mp_sig = dict()
    for port_type in data['ports']:
        for port in data['ports'][port_type]:
            mp_sig[port] = intf_gen_utils.sv_gen_modport_signal_blast(data['ports'][port_type][port], prj, data)

    blk_name = data['blockName']

    # The parameterizable wrapper is emitted in two pieces: one canonical
    # default-less parameterized body (the .svh, --section=body) that owns the
    # typedefs, interface reconstruction, and DUT instantiation, plus one tiny
    # top-module trampoline per variant (the .sv, --variant=...) that binds the
    # variant's parameter values and wires the flattened ports through by name.
    # Non-parameterizable blocks have no variants and emit a single
    # self-contained wrapper body.
    if args.section == 'body':
        return render_body(args, prj, data, mp_sig, blk_name)
    if args.section != '':
        raise ValueError(f"Unknown section '{args.section}' for template '{args.template}'. Valid values are body or empty")
    # --parent marks the owner-qualified top for a label this build declares of
    # another project's block; a bare file renders one of the owner's own
    # labels.
    if args.mode == 'pair':
        return ''.join(
            render_trampoline(args, prj, data, mp_sig,
                              registration=registration)
            for registration in pair_registrations(
                prj, data, args.parent, args.variant))
    if args.parent:
        return render_trampoline(args, prj, data, mp_sig, foreign=True)
    pairRegs = pair_registrations(prj, data, args.parent, args.variant)
    if args.variant and args.variant in data['standaloneVariants']:
        ordinary = render_trampoline(args, prj, data, mp_sig)
        concrete = ''.join(
            render_trampoline(args, prj, data, mp_sig,
                              registration=registration)
            for registration in pairRegs)
        return ordinary + concrete
    # A container-sourced variant has no standalone top, so its wrapper is the pair-specific concrete tops alone.
    if pairRegs:
        return ''.join(
            render_trampoline(args, prj, data, mp_sig,
                              registration=registration)
            for registration in pairRegs)
    return render_non_parameterizable(args, prj, data, mp_sig, blk_name)

def param_names(data):
    # Default-less DUT parameter names, from the block's declared params on the
    # view (data['blockInfo'] is the block row). The parameter set is a property
    # of the block (identical across variants) and is present whether the block
    # is reached by an explicit variant: selector or by inheritContainerParam
    # (which leaves the instantiated-variant view empty).
    return [p['param'] for p in data['blockInfo']['params']]

def parameterized_decls(prj, data):
    # Split the block's module-local parameterized declaration set into the
    # eval-derived constant localparams and the type/struct declarations. The
    # flattened port widths reuse the constants, so they go in the parameter
    # port list; the typedefs follow the port list in module scope.
    if not data['parameterizedDecls']:
        return [], []
    entries = parameterizedDeclLines(
        data['parameterizedDecls'], prj, data['blockInfo']['params'])
    constDecls = [e for e in entries if e['declKind'] == 'constant']
    typeDecls = [e for e in entries if e['declKind'] != 'constant']
    return constDecls, typeDecls

def sc_bv_pins(prj, data, top_module):
    # Pins of a Verilated top that need Verilator's sc_bv marker: vector pins
    # one bit wide at that top, which Verilator would otherwise bind as bool.
    # --pins-bv 2 already binds the wider ones as sc_bv.
    return {pin['pin'] for pin in prj.getVlTopBoundaryPins(data, top_module)
            if pin['vector'] and pin['width'] == 1}

def port_intf(prj, data, port_data):
    # The port's interfaces row and its interface type, with register aliases
    # such as reg_ro resolved to the type they map to.
    intf_data = intf_gen_utils.get_intf_data(port_data['connection'], prj)
    return intf_data, intf_gen_utils.get_intf_type(intf_data['interfaceType'], data)

def port_decl_block(prj, data, mp_sig, sc_bv):
    # ANSI flattened port list shared by the canonical body and the Verilated
    # tops; pins named in sc_bv carry the marker.
    groups = []
    for port_type in data['ports']:
        for port, port_data in data['ports'][port_type].items():
            intf_type = intf_gen_utils.sv_intf_name(port_intf(prj, data, port_data)[1], prj.data['interface_defs'])
            intf_dir = port_data['direction']
            groups.append(f"// {intf_type}.{intf_dir}{mp_sig[port]['array_suffix']}\n"
                          + ',\n'.join(f"{decl} /*verilator sc_bv*/" if name in sc_bv else decl
                                       for decl, name in zip(mp_sig[port]['ports'], mp_sig[port]['names'])))
    # A block with no clock has no clock/reset group.
    if data['clocks']:
        groups.append(intf_gen_utils.sv_clock_reset_input_lines(data))
    return ',\n\n'.join(groups) + '\n'

def boundary_include(mp_sig):
    # The port assigns name `A2C_HDL_BOUNDARY_DLY; a wrapper without them skips the header.
    if any(sig['assign'] for sig in mp_sig.values()):
        return '`include "hdlBoundary.svh"\n\n'
    return ''

def intf_reconstruction(prj, data, mp_sig):
    # Interface declarations and the port<->interface assigns.
    s = ''
    for port_type in data['ports']:
        for port, port_data in data['ports'][port_type].items():
            intf_type = intf_gen_utils.sv_intf_name(port_intf(prj, data, port_data)[1], prj.data['interface_defs'])
            intf_dir = port_data['direction']
            s += f"// {intf_type}.{intf_dir}{mp_sig[port]['array_suffix']}\n"
            s += mp_sig[port]['intf_decl'] + '\n'*2
            s += '\n'.join(mp_sig[port]['assign'])
            s += '\n'
            s += '\n'
    return s

def dut_instantiation(prj, data, mp_sig, blk_name, blk_param):
    s = f"{data['blockSvModuleName']}{blk_param} dut (\n"
    binds = []
    for port_type in data['ports']:
        for port, port_data in data['ports'][port_type].items():
            intf_name = port_data['name']
            intf_type = intf_gen_utils.sv_intf_name(port_intf(prj, data, port_data)[1], prj.data['interface_defs'])
            intf_dir = port_data['direction']
            binds.append((f".{intf_name}({intf_name})", f" // {intf_type}.{intf_dir}{mp_sig[port]['array_suffix']}"))
    binds += [(bind, '') for bind in intf_gen_utils.sv_clock_reset_binds(data)]
    s_1 = ''.join(f"{bind}{',' if index < len(binds) - 1 else ''}{comment}\n"
                  for index, (bind, comment) in enumerate(binds))
    s_1 = textwrap.indent(s_1, ' '*4)
    s += s_1 + ');'

    s += '''\n
`ifdef VCS_DEBUG
// Module scope, so %m names this module and not the initial block.
string a2c_waves_scope;
initial if ($test$plusargs("fsdbTrace")) begin
    if (!$value$plusargs("a2c_waves_scope=%s", a2c_waves_scope)) a2c_waves_scope = $sformatf("%m");
    $fsdbDumpvars(0, "instance=", a2c_waves_scope, "+all");
end
`endif'''
    return s

def xcheck_instances(prj, data):
    # One X/Z checker per port whose interface type ships a UVM agent, or per
    # element of an interface-array port, on the port's own clock and reset. A signal typed by an optional payload gets a
    # CHECK_<SIGNAL> parameter, on only when the port binds that payload: an
    # unbound one is an undriven placeholder. The checkers use four-state
    # values, so the Verilated wrapper leaves them out. They are simulation
    # checkers (DPI, initial blocks), so synthesis and the static tools, which
    # define SYNTHESIS, leave them out too. A block with no clock has no clock
    # pin to check on, so it gets none.
    if not data['clocks']:
        return ''
    lines = []
    for port_type in data['ports']:
        for port_data in data['ports'][port_type].values():
            intf_data, intf_type = port_intf(prj, data, port_data)
            intf_def = data['interface_defs'][intf_type]
            if not intf_def['uvmAgent']:
                continue
            bound = {binding['structureType']: not binding['isNull']
                     for binding in prj.getIntfParamBindings(intf_def, intf_data['structures'])
                     if binding['isOptional']}
            checks = [f".CHECK_{signal.upper()}(1'b{int(bound[signalDef['signalType']])})"
                      for signal, signalDef in intf_def['signals'].items()
                      if signalDef['signalType'] in bound]
            params = f" #({', '.join(checks)})" if checks else ''
            for prefix, intf_ref in intf_gen_utils.sv_pin_prefixes(port_data, port_data['name']):
                lines.append(f"{intf_type}_xcheck{params} {prefix}_xcheck (.clk({port_data['domainClock']}), "
                             f".rst_n({port_data['domainReset']}), .intf({intf_ref}));")
    if not lines:
        return ''
    return '\n`ifndef VERILATOR\n`ifndef SYNTHESIS\n' + '\n'.join(lines) + '\n`endif\n`endif\n'

def render_body(args, prj, data, mp_sig, blk_name):
    # Canonical default-less parameterized wrapper body (include-only .svh). The
    # parameters precede the ports, so the Stage-1 active-width expressions are
    # legal in the ANSI port list. The typedefs reference the #() parameters
    # directly, and the DUT parameters are passed through by name.
    module_name = data['svWrapper']['bodyModule']
    out = '\n'
    out += boundary_include(mp_sig)
    out += f'module {module_name}\n'

    startingContext = data['blockInfo']['_context']
    out += textwrap.indent(importPackages(args, prj, startingContext, data), ' '*4)

    params = param_names(data)
    constDecls, typeDecls = parameterized_decls(prj, data)

    # Eval-derived localparams that a flattened port width references (e.g. a
    # grid width used as an array size) must be in scope in the port list, so
    # they are declared as localparams in the parameter port list after the
    # #() parameters they depend on.
    param_list = [f'parameter {p}' for p in params]
    param_list += [f"localparam {c['name']} = {c['rhs']}" for c in constDecls]
    out += '\n#(\n'
    out += textwrap.indent(',\n'.join(param_list), ' '*4)
    out += '\n) (\n'
    out += textwrap.indent(port_decl_block(prj, data, mp_sig, set()), ' '*4)
    out += ');\n'

    # Module-local parameterizable type/struct declarations. C3.1 moved the
    # parameterized boundary types/structs out of the package into module
    # scope, so the wrapper cannot resolve them through its package import.
    # They follow the port list (typedefs cannot live in the parameter port
    # list) and resolve the #() parameters and the localparams declared above.
    if typeDecls:
        s = ''.join(decl['line'] + '\n' for decl in typeDecls)
        out += textwrap.indent(s, ' '*4) + '\n'

    out += textwrap.indent(intf_reconstruction(prj, data, mp_sig), ' '*4)

    blk_param = ' #(' + ", ".join([f".{p}({p})" for p in params]) + ')'
    out += textwrap.indent(dut_instantiation(prj, data, mp_sig, blk_name, blk_param), ' '*4) + '\n'
    out += textwrap.indent(xcheck_instances(prj, data), ' '*4)

    out += f'\nendmodule : {module_name}\n'
    return out

def render_trampoline(args, prj, data, mp_sig, foreign=False, registration=None):
    # Variant top trampoline (.sv). The canonical body is made visible by the
    # `include in the scaffold. The trampoline declares the variant's concrete
    # parameter values as localparams, reuses the Stage-1 symbolic port widths,
    # and wires every flattened port through to the canonical body by name.
    #
    # `foreign`: the top is qualified by the declaring project so it stays a
    # distinct Verilator design unit; the body is the child's canonical .svh
    # either way.
    variant_name = args.variant
    if registration is not None:
        module_name = registration['topModule']
    elif foreign:
        module_name = data['svWrapper']['foreignVariantTops'][variant_name]
    else:
        module_name = data['svWrapper']['variantTops'][variant_name]
    body_module = data['svWrapper']['bodyModule']

    out = '\n'
    out += f'`include "{data["svWrapper"]["bodyInclude"]}"\n\n'
    out += f'module {module_name}\n'
    # Import the block's packages so a binding value written as a project
    # constant (e.g. bob bound to BOB0) resolves by name in the parameter port
    # list. The parent instantiation and the canonical body already import
    # these; the trampoline names the bound values directly, so it needs them
    # in scope too.
    startingContext = data['blockInfo']['_context']
    out += textwrap.indent(importPackages(args, prj, startingContext, data), ' '*4)
    # Bind the variant's concrete parameter values as localparams in the
    # parameter port list, then declare the eval-derived constant localparams
    # the flattened port widths reuse (e.g. a grid width used as an array
    # size). Both precede (and are in scope for) the port list; the derived
    # constants follow the bound root parameters they depend on.
    constDecls, _unusedTypeDecls = parameterized_decls(prj, data)
    # Resolved values for this top, keyed by the block's declared parameter names.
    if registration is not None:
        values = registration['values']
    elif foreign:
        values = data['foreignVariants'][variant_name]
    else:
        values = data['standaloneVariants'][variant_name]
    variant_params = [{'param': param, 'resolvedValue': values[param]}
                      for param in param_names(data)]
    # The per-variant wrapper is a standalone Verilator top with no parent
    # scope, so bind the resolved concrete value: a symbol binding such as
    # value: OUT0_DATA_WIDTH would otherwise leak an out-of-scope parent symbol.
    param_list = [f"localparam {var_data['param']} = {var_data['resolvedValue']}" for var_data in variant_params]
    param_list += [f"localparam {c['name']} = {c['rhs']}" for c in constDecls]
    out += '\n#(\n'
    out += textwrap.indent(',\n'.join(param_list), ' '*4)
    out += '\n)(\n'
    out += textwrap.indent(port_decl_block(prj, data, mp_sig, sc_bv_pins(prj, data, module_name)), ' '*4)
    out += ');\n'

    inst = f'{body_module} #(\n'
    inst += textwrap.indent(',\n'.join([f".{var_data['param']}({var_data['param']})" for var_data in variant_params]), ' '*4)
    inst += '\n) u_wrapper (\n'
    names = []
    for port_type in data['ports']:
        for port in data['ports'][port_type]:
            names += mp_sig[port]['names']
    conns = [f".{name}({name})" for name in names]
    conns += intf_gen_utils.sv_clock_reset_binds(data)
    inst += textwrap.indent(',\n'.join(conns), ' '*4) + '\n'
    inst += ');\n'
    out += textwrap.indent(inst, ' '*4)

    out += f'\nendmodule : {module_name}\n'
    return out

def render_non_parameterizable(args, prj, data, mp_sig, blk_name):
    # Single self-contained wrapper body for a non-parameterizable block: no
    # parameters and no variants, so the wrapper instantiates the DUT directly.
    module_name = data['svWrapper']['bodyModule']

    out = '\n'
    out += boundary_include(mp_sig)
    out += f'module {module_name}\n'

    # packages
    startingContext = data['blockInfo']['_context']
    out += textwrap.indent(importPackages(args, prj, startingContext, data), ' '*4)
    out += '\n(\n'

    out += textwrap.indent(port_decl_block(prj, data, mp_sig, sc_bv_pins(prj, data, module_name)), ' '*4)
    out += ');\n'

    out += textwrap.indent(intf_reconstruction(prj, data, mp_sig), ' '*4)

    out += textwrap.indent(dut_instantiation(prj, data, mp_sig, blk_name, ''), ' '*4) + '\n'
    out += textwrap.indent(xcheck_instances(prj, data), ' '*4)

    out += f'\nendmodule : {module_name}\n'
    return out
