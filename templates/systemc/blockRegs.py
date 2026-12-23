import textwrap
import pysrc.intf_gen_utils as intf_gen_utils
from pysrc.arch2codeHelper import roundup_multiple
from templates.systemc.constructor import blockRegistrarInitLines, bareParameterizedType, FW_ACCESS_ENUM

from jinja2 import Template

# args from generator line
# prj object
# data set dict

def render(args, prj, data):

    return textwrap.indent(render_sc(args, prj, data), ' '*args.sectionindent)

def render_sc(args, prj, data):


    match args.section:
        case 'header': return render_section_header(args, prj, data)
        case 'init' : return render_section_init(args, prj, data)
        case 'body': return render_section_body(args, prj, data)
        case _ : raise ValueError(f"Unknown section '{args.section}' for template '{args.template}'. Valid values are header, init, body")

    return s

def get_include_deps(prj, data):
    # Classic-mode header include set for the reg-handler. Reuse the shared
    # class-dependency computation so the reg-handler header inherits exactly the
    # same channel headers, framework headers (addressMap/hwRegister/hwMemory),
    # config-policy includes, and context imports as a normal block class
    # (classDecl), preventing include-set drift. Rendered as the flat `line` of
    # each (kind, line) pair. In module mode the block-module global module
    # fragment (moduleScaffold.blockModuleHeader) owns these instead, so
    # render_section_header suppresses this set entirely.
    return [line for (kind, line) in intf_gen_utils.sc_class_dependency_includes(prj, data)]

def get_reghandler_properties(prj, data):
    reghandler = dict()
    rhd = data['addressDecode']
    hasOwnParams = data['hasOwnParams']
    # Out-of-line member body: the bare name is the class-local alias (see
    # bareParameterizedType).
    reghandler = {
        "port_name": rhd['registerBusPort'],
        "addr_type" : bareParameterizedType(intf_gen_utils.sc_structure_field_type(rhd['registerBusStructs']['addr_t'], 'structure', 'structureKey', prj), hasOwnParams),
        "data_type" : bareParameterizedType(intf_gen_utils.sc_structure_field_type(rhd['registerBusStructs']['data_t'], 'structure', 'structureKey', prj), hasOwnParams),
        "addressmask" : f"(1<<({rhd['addressBits']}))-1",
        "error_responses" : prj.config.getConfig('FILEGENERATION')['regBusErrorResponses']
    }
    return reghandler

def address_const_name(data, inst, name_field):
    block_name = inst.get('block', data['blockName'])
    return f"REG_ADDR_{block_name.upper()}_{inst[name_field].upper()}"

def get_hwregs(prj, data):
    hwregs = []
    regs = dict()
    # A templated (own-params) reg-handler re-imports each parameterized type as
    # a bare class-local alias (NAME aliases NAME<Config>). The class member
    # declarations name the type BEFORE that alias, so they use the full
    # NAME<Config> spelling; the out-of-line member bodies (::_packedSt /
    # ::_byteWidth) run AFTER the alias and must drop <Config> so the qualified-id
    # binds the alias rather than the shadowed namespace template. Mirrors
    # constructor.py (bareParameterizedType + the `typename` decision).
    hasOwnParams = data['hasOwnParams']

    sorted_insts = sorted(list(data['memoryPorts'].values()) + list(data['registerPorts'].values()), key=lambda x: x['offset'])

    for inst in sorted_insts:
        if 'memory' in inst or inst.get('regType') == 'memory':
            name_field = 'memory' if 'memory' in inst else 'register'
            const_name = address_const_name(data, inst, name_field)
            datatype = intf_gen_utils.sc_structure_field_type(inst, 'structure', 'structureKey', prj)
            hwregs.append({
                "is_memory": True,
                "name": inst[name_field] + '_adapter',
                "datatype": datatype,
                "datatype_inclass": bareParameterizedType(datatype, hasOwnParams),
                "addresstype": intf_gen_utils.sc_structure_field_type(inst, 'addressStruct', 'addressStructKey', prj),
                "word_lines": inst['wordLines'],
                "row_bytes": intf_gen_utils.sc_explicit_row_bytes(inst, prj),
                "offset": const_name,
                "offset_value": hex(inst['offset']),
                "const_name": const_name,
                "port_name": inst[name_field],
                # A regType: memory register has no regAccess and is always rw.
                "fw_access": FW_ACCESS_ENUM.get(inst['regAccess']) if name_field == 'memory' else None,
                "count": None,
                "descr": inst['desc']
            })
        else:
            const_name = address_const_name(data, inst, 'register')
            port_type = intf_gen_utils.get_intf_type(inst['interfaceType'], data)
            direction = "_out" if inst['direction'] == 'src' else "_in"
            port_type = port_type + direction
            datatype = intf_gen_utils.sc_structure_field_type(inst, 'structure', 'structureKey', prj)
            # A register built as rw takes its reset value, and its name when it is write-once.
            init, element_inits = None, None
            if inst['regType'] == 'rw':
                default = (f"{'typename ' if '<Config>' in datatype else ''}"
                           f"{bareParameterizedType(datatype, hasOwnParams)}::_packedSt({hex(prj.getConst(inst['defaultValue']))})")
                init = ', '.join(intf_gen_utils.sc_reg_init_args(inst, default, inst['register']))
                if inst['countValue'] is not None:
                    element_inits = [', '.join(intf_gen_utils.sc_reg_init_args(inst, default, f"{inst['register']}[{k}]"))
                                     for k in range(inst['countValue'])]
            hwregs.append({
                "is_memory": False,
                "name": inst['register'] + '_reg',
                "datatype": datatype,
                "datatype_inclass": bareParameterizedType(datatype, hasOwnParams),
                "size_rounded": roundup_multiple(inst['maxBytes'], 4),
                "size": inst['maxBytes'],
                # "ro" : 'true' if ( inst['regType'] == 'ro' or port_type == 'external_reg_out' ) else 'false', # FIXME: consider changing this to a more general rule with property in interface definition
                "ro" : 'true' if inst['regType'] == 'ro' else 'false',
                "access_args": intf_gen_utils.sc_reg_access_args(inst),
                "offset": const_name,
                "offset_value": hex(inst['offset']),
                "const_name": const_name,
                "port_type": port_type,
                "port_name": inst['register'],
                "init": init,
                "element_inits": element_inits,
                # An array register holds one hwRegisterIf per element of its port vector.
                "count": inst['count'] if inst['countValue'] is not None else None,
                "elements": range(inst['countValue']) if inst['countValue'] is not None else None,
                "stride_value": hex(inst['stride']) if inst['countValue'] is not None else None,
                "descr": inst['desc']
            })
    return hwregs

def render_section_header(args, prj, data):
    t = Template(block_regs_header_template)
    blockName=data['blockName']
    # Only leaf parameterizable reg-handlers (those that inherit the parent's
    # own `params:`) are class templates; mirror classDecl/constructor's
    # hasOwnParams gate so non-parameterizable reg-handlers stay non-templated.
    hasOwnParams = data['hasOwnParams']
    cfg = intf_gen_utils.block_config_arg(hasOwnParams)
    templatePrefix = intf_gen_utils.block_config_decl(hasOwnParams)
    if templatePrefix:
        templatePrefix += '\n'
    # In module mode the block-module global module fragment
    # (moduleScaffold.blockModuleHeader) owns the framework/context includes and
    # the class is exported from the module; classic mode emits the includes
    # inline ahead of the (non-exported) class.
    moduleMode = (args.mode == 'module')
    exportKw = 'export ' if moduleMode else ''
    include_deps = [] if moduleMode else get_include_deps(prj, data)
    # A using-directive closes the module preamble, so moduleExport emits imports
    # only and the context using-directives ride at this class-region head, exactly
    # as classDecl does for a non-reg-handler block.
    module_usings = intf_gen_utils.sc_class_module_usings(prj, data) if moduleMode else []
    # Re-import inherited parameterized types from the templated base so the
    # reg-handler body uses the bare type name (no <Config>). Two-phase lookup
    # does not search a dependent base, so these using-declarations are what make
    # the bare names resolve; `typename` is required for type re-imports. Mirrors
    # classDecl.py and is emitted AFTER the register/memory members (which declare
    # NAME<Config>), because a same-named alias placed before them would turn NAME
    # into a non-template and break those decls. Only templated (own-params)
    # reg-handlers have a dependent base.
    baseClassName = f'{blockName}Base{cfg}'
    param_reimports = []
    if hasOwnParams and data['parameterizedDecls']:
        for decl in data['parameterizedDecls']:
            name = decl['body'][decl['declKind']]
            if decl['declKind'] == 'constant':
                param_reimports.append(f'using {baseClassName}::{name};')
            else:
                param_reimports.append(f'using typename {baseClassName}::{name};')
    # Pre-rendered as a single block (empty string when there are none) so the
    # generated region is byte-identical to the un-patched output for every
    # non-templated reg-handler; a non-empty block appends the comment + usings
    # after the register-member blank line the loop above leaves.
    if param_reimports:
        param_reimports_block = (
            '\n    // inherited parameterized types usable unqualified (no <Config>)\n'
            + '\n'.join(f'    {line}' for line in param_reimports))
    else:
        param_reimports_block = ''
    s = t.render(blockname=blockName, cfg=cfg, templatePrefix=templatePrefix,
                 hasOwnParams=hasOwnParams, moduleMode=moduleMode, exportKw=exportKw,
                 include_deps=include_deps, module_usings=module_usings,
                 hwregs=get_hwregs(prj, data),
                 param_reimports_block=param_reimports_block)
    return s

def render_section_init(args, prj, data):
    t = Template(block_regs_init_section_template)
    blockName=data['blockName']
    hasOwnParams = data['hasOwnParams']
    cfg = intf_gen_utils.block_config_arg(hasOwnParams)
    templatePrefix = intf_gen_utils.block_config_decl(hasOwnParams)
    if templatePrefix:
        templatePrefix += '\n'
    # In module mode the constructor bodies live in the same TU as the class
    # (the block-module `.cppm`), whose global module fragment owns the class
    # header self-include; a module interface forbids #include after
    # `export module`. Classic mode keeps emitting the self-include here.
    moduleMode = (args.mode == 'module')
    # Reuse the shared registration emission so parameterizable reg-handlers
    # defer factory registration to the per-block trampoline (Registrar TU) and
    # only emit instantiation anchors here, exactly as constructor.py does for
    # leaf parameterizable blocks.
    registration = '\n'.join(blockRegistrarInitLines(
        args, prj, data, blockName, hasOwnParams))
    reghandler = get_reghandler_properties(prj, data)
    # Inherited base ports are dependent names inside a class template, so they
    # must be reached through `this->`; non-templated reg-handlers use the bare
    # name unchanged.
    thisq = 'this->' if hasOwnParams else ''
    # render the template with the variables
    classHeader = None if moduleMode else prj.getModuleFilename("block", blockName, "hdr")
    s = t.render(blockname=blockName, cfg=cfg, templatePrefix=templatePrefix,
                 hasOwnParams=hasOwnParams, moduleMode=moduleMode,
                 class_header=classHeader, registration=registration, thisq=thisq,
                 reghandler=reghandler, hwregs=get_hwregs(prj, data))
    return s.rstrip()

def render_section_body(args, prj, data):
    t = Template(block_regs_body_section_template)
    blockName=data['blockName']
    # render the template with the variables
    s = t.render(blockname=blockName, hwregs=get_hwregs(prj, data))
    return s.rstrip()

block_regs_header_template = '''\
{% if not moduleMode -%}
{% for entry in include_deps -%}
{{entry}}
{% endfor %}
{% endif -%}
{% for entry in module_usings -%}
{{entry}}
{% endfor -%}
{{exportKw}}{{templatePrefix}}SC_MODULE({{blockname}}), public blockBase, public {{blockname}}Base{{cfg}}
{
private:
    void regHandler(void);
    addressMap _a2cRegs;

public:
{% if hasOwnParams %}
    SC_HAS_PROCESS({{blockname}});
{% endif %}
    {{blockname}}(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~{{blockname}}() override = default;

    //registers
    {% for entry in hwregs -%}
    {% if entry.is_memory -%}
    hwMemoryPort< {{entry.addresstype}}, {{entry.datatype}}{% if entry.row_bytes %}, {{entry.row_bytes}}{% endif %} > {{entry.name}}; // {{entry.descr}}
    {% elif entry.count is not none -%}
    std::array< hwRegisterIf< {{entry.datatype}}, {{entry.port_type}}<{{entry.datatype}}>, {{entry.size_rounded}}, {{entry.ro}}{{entry.access_args}}>, {{entry.count}} > {{entry.name}}; // {{entry.descr}}
    {% else -%}
    hwRegisterIf< {{entry.datatype}}, {{entry.port_type}}<{{entry.datatype}}>, {{entry.size_rounded}}, {{entry.ro}}{{entry.access_args}}> {{entry.name}}; // {{entry.descr}}
    {% endif -%}
    {% endfor %}{{param_reimports_block}}'''

block_regs_init_section_template = '''\
{% if not moduleMode -%}
#include "{{class_header}}"
{% endif -%}
{% if not hasOwnParams %}
SC_HAS_PROCESS({{blockname}});
{% endif %}
{{registration}}

{{templatePrefix}}void {{blockname}}{{cfg}}::regHandler(void) { //handle register decode
    registerHandler< {{reghandler.addr_type}}, {{reghandler.data_type}} >(_a2cRegs, {{thisq}}{{reghandler.port_name}}, {{reghandler.addressmask}}{% if reghandler.error_responses %}, true{% endif %});
}

{{templatePrefix}}{{blockname}}{{cfg}}::{{blockname}}(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("{{blockname}}", name(), bbMode)
        ,{{blockname}}Base{{cfg}}(name(), variant)
        ,_a2cRegs(log_)
        {% for entry in hwregs -%}
        {% if entry.is_memory and entry.fw_access -%}
        ,{{entry.name}}({{thisq}}{{entry.port_name}}, {{entry.fw_access}}, std::string(this->name()) + ".{{entry.port_name}}")
        {% elif entry.is_memory -%}
        ,{{entry.name}}({{thisq}}{{entry.port_name}})
        {% elif entry.count is not none -%}
        ,{{entry.name}}{ { {% for k in entry.elements %}{&{{thisq}}{{entry.port_name}}[{{k}}]{% if entry.init %}, {{entry.element_inits[k]}}{% endif %}}{% if not loop.last %}, {% endif %}{% endfor %} } }
        {% elif entry.init -%}
        ,{{entry.name}}(&{{thisq}}{{entry.port_name}}, {{entry.init}})
        {% else -%}
        ,{{entry.name}}(&{{thisq}}{{entry.port_name}})
        {% endif -%}
        {% endfor -%}
'''

block_regs_body_section_template = '''\
{
    {% if hwregs -%}
    // Generated register/memory address offsets
    {% for entry in hwregs -%}
    constexpr uint64_t {{entry.const_name}} = {{entry.offset_value}};
    {% if entry.count is not none -%}
    constexpr uint64_t {{entry.const_name}}_STRIDE = {{entry.stride_value}};
    {% endif -%}
    {% endfor %}
    {% endif -%}
    {% set comments = namespace(memory=false, register=false) -%}
    {% for entry in hwregs -%}
    {% if entry.is_memory -%}
    {% if not comments.memory -%}
    {% set comments.memory = true -%}
    // register memories for FW access
    {% endif -%}
    {% if entry.row_bytes -%}
    _a2cRegs.addMemory({{entry.offset}}, {{entry.row_bytes}} * {{entry.word_lines}}, "{{entry.port_name}}", &{{entry.name}} );
    {% else -%}
    _a2cRegs.addMemory({{entry.offset}}, {{entry.datatype_inclass}}::_byteWidth, {{entry.word_lines}}, "{{entry.port_name}}", &{{entry.name}} );
    {% endif -%}
    {% else -%}
    {% if not comments.register -%}
    {% set comments.register = true -%}
    // register registers for FW access
    {% endif -%}
    {% if entry.count is not none -%}
    for (uint32_t i = 0; i < {{entry.count}}; i++)
        _a2cRegs.addRegister({{entry.offset}} + i * {{entry.offset}}_STRIDE, {{entry.size}}, std::format("{{entry.port_name}}[{}]", i), &{{entry.name}}[i] );
    {% else -%}
    _a2cRegs.addRegister({{entry.offset}}, {{entry.size}}, "{{entry.port_name}}", &{{entry.name}} );
    {% endif -%}
    {% endif -%}
    {% endfor -%}
    SC_THREAD(regHandler);
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
'''
