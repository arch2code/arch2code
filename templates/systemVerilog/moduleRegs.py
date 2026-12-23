from pysrc.systemVerilogGeneratorHelper import importPackages
from pysrc.arch2codeHelper import printError, warningAndErrorReport, clog2
from templates.systemVerilog.package import moduleParameterDecl, parameterizedDeclLines
from pysrc.processYaml import REG_BUS_WIDTH_BYTES

import pysrc.intf_gen_utils as intf_gen_utils

from jinja2 import Template

def getParentStructures(prj, d):
    for item in d['structures']:
        if (item['structureType'] == 'addr_t'):
            addrSt = item['structure']
        elif (item['structureType'] == 'data_t'):
            dataSt = item['structure']
        else:
            printError(f"APB address and or data structures do not match template structure {item['structure']} with structureType {item['structureType']}")
            exit(warningAndErrorReport())
    return addrSt, dataSt

# args from generator line
# prj object
# data set dict
def render(args, prj, data):
    global regs_intf, regs_addr_t, regs_data_t, regs_clk, regs_rst, bus_addr, bus_wdata

    # <block>_regs is a register-bus endpoint whose clock/reset ports are
    # named after the leaf nets they bind to. Every flop runs on the declared
    # port carrying the register bus (busClockPort/busResetPort).
    regs_clk = data['busClockPort']
    regs_rst = data['busResetPort']

    regs_intf = data['addressDecode'].get('registerBusPort', None)
    if not regs_intf:
        printError("In your address Config file registerBusPort is not defined")
        exit(warningAndErrorReport())

    error_responses = prj.config.getConfig('FILEGENERATION')['regBusErrorResponses']

    regs_addr_t = data['addressDecode']['registerBusStructs']['addr_t']['structure']
    regs_data_t = data['addressDecode']['registerBusStructs']['data_t']['structure']

    # The front end spells the bus protocol; the sections below decode its
    # neutral access: bus_addr, bus_wdata, wr_select and rd_select.
    front_end = intf_gen_utils.sv_reg_bus_front_end(data)
    access = front_end.handlerAccess(regs_intf, regs_addr_t, section_address_mask(prj, data),
                                     regs_clk, regs_rst, error_responses)
    bus_addr = access['addr']
    bus_wdata = access['wdata']

    # Pre-conditioning of the register data
    for reg_key, reg_data in data['registers'].items():
        row_is_param = reg_data['isParameterizable']
        reg_data['bitwidth'] = reg_data['worstBitwidth']
        # A register is parameterizable iff its storage structure is. Its
        # storage is then the variant-width module-local struct and its
        # per-word data flops/slices are elaborated away per variant via
        # generate, while the worst-case address footprint (segments) stays.
        reg_data['isParameterizable'] = prj.data['structures'][reg_data['structureKey']]['isParameterizable']
        reg_data['segments'] = list(segment_register_gen(reg_data, REG_BUS_WIDTH_BYTES, prj.getConst(reg_data['defaultValue']) if reg_data.get('regType') == 'rw' else 0))
        
        # For memory registers, compute memory-specific fields
        if reg_data.get('regType') == 'memory':
            reg_data['rowwidth'] = clog2(reg_data['rowBytes'])
            # decodeSize is the worst-case decoded address range in bytes,
            # persisted by projectCreate's calcAddresses.
            reg_data['memsize'] = reg_data['decodeSize']
            addr_l = reg_data['offset']
            addr_h = addr_l + reg_data['memsize'] - REG_BUS_WIDTH_BYTES
            reg_data['address_range'] = (addr_l, addr_h)
            reg_data['addr_const_name'] = address_const_name(data, reg_data, 'register')
            reg_data['size_const_name'] = reg_data['addr_const_name'] + '_SIZE'
            reg_data['size_value'] = decode_size_value(reg_data, row_is_param)
        else:
            reg_data['addr_const_name'] = address_const_name(data, reg_data, 'register')
    data['registerElements'] = register_elements(data['registers'])

    # Pre-conditioning of the memory data, when existing
    if 'memoriesParent' in data:
        ctxt_memories = dict()
        for mem_key, mem_data in data['memoriesParent'].items():
            entry = dict(mem_data)
            entry['bitwidth'] = mem_data['worstBitwidth']
            entry['isParameterizable'] = prj.data['structures'][mem_data['structureKey']]['isParameterizable']
            entry['segments'] = list(segment_register_gen(entry, REG_BUS_WIDTH_BYTES, 0))
            entry['rowwidth'] = clog2(mem_data['rowBytes'])
            # decodeSize is the worst-case decoded address range in bytes,
            # persisted by projectCreate's calcAddresses.
            entry['memsize'] = entry['decodeSize']
            entry['address_range'] = ( entry['segments'][0][0], entry['segments'][0][0] + entry['memsize'] - REG_BUS_WIDTH_BYTES )
            entry['addr_const_name'] = address_const_name(data, entry, 'memory')
            entry['size_const_name'] = entry['addr_const_name'] + '_SIZE'
            entry['size_value'] = decode_size_value(entry, mem_data['isParameterizable'])
            ctxt_memories[mem_key] = entry
        data['memories'] = ctxt_memories

    t = Template(regs_module_sv_j2_template)

    return(t.render(
        modulename=data['blockSvModuleName'],
        packages_imports=section_package_imports(args, prj, data),
        module_params=section_module_params(prj, data),
        param_decls=section_param_decls(prj, data),
        needs_genvar=any(r.get('isParameterizable') for r in data['registers'].values())
                     or any(m.get('isParameterizable') for m in data['memories'].values()),
        interfaces_ports=section_intf_ports(prj, data),
        clock_reset_ports=intf_gen_utils.sv_clock_reset_input_lines(data),
        regs_clk=regs_clk,
        regs_rst=regs_rst,
        address_constants=section_address_constants(data),
        access_addr_lines=string_joiner(access['addrLines']),
        access_select_lines=string_joiner(access['selectLines']),
        ready_ws_param=access['readyWaitStateParam'],
        bus_addr=bus_addr,
        bus_name=front_end.BUS_NAME,
        error_name=front_end.ERROR_NAME,
        response_lines=string_joiner(front_end.handlerResponse(
            regs_intf, 'rd_ready | wr_ready', 'rd_data',
            'wr_slverr | rd_slverr' if error_responses else "1'b0")),
        regs_data_t=regs_data_t,
        section_01=section_01(data),
        section_02a=section_02a(data),
        section_02b=section_02b(data, error_responses),
        section_03a=section_03a(data),
        section_03b=section_03b(data),
        error_responses=error_responses
    ))

def register_elements(registers):
    """The registers the decode serves one by one. An array register gives
    one row per element, at base + k * stride, with its own local names
    (<reg>_<k>) and port_ref naming element k of the interface array. The
    element index is a constant, never a variable."""
    elements = dict()
    for reg_key, reg_data in registers.items():
        if reg_data['countValue'] is None:
            elements[reg_key] = dict(reg_data, port_ref=reg_data['register'])
            continue
        for k in range(reg_data['countValue']):
            shift = k * reg_data['stride']
            element = dict(reg_data)
            element['register'] = f"{reg_data['register']}_{k}"
            element['port_ref'] = f"{reg_data['register']}[{k}]"
            element['offset'] = reg_data['offset'] + shift
            element['segments'] = [(o + shift, u, l, w, d) for (o, u, l, w, d) in reg_data['segments']]
            element['addr_const_name'] = f"{reg_data['addr_const_name']}_{k}"
            elements[(reg_key, k)] = element
    return elements

def address_const_name(data, entry, name_field):
    block_name = entry.get('block', data['blockName'])
    return f"REG_{block_name.upper()}_{entry[name_field].upper()}"

def sv_hex(value):
    return f"32'h{value:08x}"

def decode_size_value(mem_data, row_is_param):
    """Bytes of a memory's decoded address range. decodeSize is sized for the
    worst-case depth; a parameterizable memory decodes only its variant's
    rows, and an access past them falls to the default arm."""
    if row_is_param:
        return f"{mem_data['wordLines']} * 32'd{1 << mem_data['rowwidth']}"
    return sv_hex(mem_data['memsize'])

def section_package_imports(args, prj, data):
    startingContext = data['blockInfo']['_context']
    return importPackages(args, prj, startingContext, data)

def section_module_params(prj, data):
    # Inherited module parameters (a reg handler inherits its parent block's
    # params). Emitted byte-identical to the owning module's header so a
    # parameterized handler can declare variant-width module-local storage.
    params = data['blockInfo']['params']
    if not params:
        return ""
    return string_joiner(
        [ f"{moduleParameterDecl(prj, param)}," for param in params ], '\n')

def section_param_decls(prj, data):
    # Module-local parameterizable type/struct declarations, ordered
    # types-before-structs by orderIndex (deriveParameterizedDeclSets). These
    # are the same decls the owning module emits; they are module-local because
    # SV cannot parameterize a package. Empty for a non-parameterized handler
    # block, whose owning block has no params.
    if not data['parameterizedDecls']:
        return ""
    return string_joiner([entry['line'] for entry in parameterizedDeclLines(data['parameterizedDecls'], prj, data['blockInfo']['params'])], '\n')

def section_intf_ports(prj, data):

    out = []
    # Ports
    for sourceType in data['ports']:
        for port, port_data in data['ports'][sourceType].items():
            connectionData = port_data.get('connection', {})
            intf_data = intf_gen_utils.get_intf_data(connectionData, prj)
            intf_type = intf_gen_utils.get_intf_type(intf_data['interfaceType'], data)
            out.append(f"{intf_type}_if.{port_data['direction']} {port_data['name']}{intf_gen_utils.sv_array_suffix(port_data['arrayCount'])},")


    return string_joiner(out, '\n')

def section_address_mask(prj, data):
    mask = (1<<(int(data['addressDecode']['addressBits'])))-1
    return f"32'h{mask:_x}"

def section_address_constants(data):
    # Each entry is a group of (name, value, desc) declarations sorted as one,
    # so an array's element constants follow the base and stride they use.
    entries = []
    for reg_data in data['registers'].values():
        name = reg_data['addr_const_name']
        group = [(name, sv_hex(reg_data['offset']), reg_data.get('desc', ''))]
        if reg_data.get('regType') == 'memory':
            group.append((reg_data['size_const_name'], reg_data['size_value'], 'Decode range size'))
        elif reg_data['countValue'] is not None:
            group.append((f"{name}_STRIDE", sv_hex(reg_data['stride']), f"{reg_data['register']} element stride"))
            group += [(f"{name}_{k}", f"{name} + {k} * {name}_STRIDE", f"{reg_data['register']}[{k}]")
                      for k in range(reg_data['countValue'])]
        entries.append((reg_data['offset'], name, group))
    for mem_data in data['memories'].values():
        entries.append((mem_data['offset'], mem_data['addr_const_name'],
                        [(mem_data['addr_const_name'], sv_hex(mem_data['offset']), mem_data.get('desc', '')),
                         (mem_data['size_const_name'], mem_data['size_value'], 'Decode range size')]))

    out = []
    seen = set()
    for _, _, group in sorted(entries, key=lambda item: (item[0], item[1])):
        for name, value, desc in group:
            if name in seen:
                continue
            seen.add(name)
            comment = f" // {desc}" if desc else ""
            out.append(f"localparam int unsigned {name} = {value};{comment}")
    return string_joiner(out, '\n')

def segment_addr_expr(addr_const_name, base_offset, segment_offset):
    delta = segment_offset - base_offset
    if delta == 0:
        return addr_const_name
    return f"{addr_const_name} + 32'd{delta}"

# Signals declarations, flops and continous assignments
def section_01(data):
    # Separate regular registers from memory registers
    regular_regs = {k: v for k, v in data['registerElements'].items() if v.get('regType') != 'memory'}
    memory_regs = {k: v for k, v in data['registers'].items() if v.get('regType') == 'memory'}
    
    return (string_joiner(
            [section_01_regs(reg_data) for _, reg_data in regular_regs.items()] +
            [section_01_mems(mem_data) for _, mem_data in data['memories'].items()] +
            [section_01_memregs(reg_data) for _, reg_data in memory_regs.items()], '\n\n')
    )

def width_lp_name(intf):
    return intf.upper() + '_W'

def top_lp_name(intf):
    return intf.upper() + '_TOP'

def param_word_generate(reg_intf, struct, width_lp, max_words, flop_macro, flop_src, rword_src, rst_words=None):
    # Emit a generate loop over the worst-case words. Present words get their
    # variant-width data flop when flop_macro is set and their 32-bit read
    # view when rword_src is set; absent words (narrow variant) are
    # elaborated away, and read 0 when rword_src is set. The decode
    # always_comb only ever touches the fixed-width <intf>_rword/_update arrays,
    # so no parameterized part-select appears outside this guard.
    reg_local = reg_intf + '_reg'
    if flop_macro == 'DFFREN':
        assert rst_words, f"rst_words required for DFFREN register {reg_intf}"
        rst_init = ', '.join(f"32'h{d:08x}" for d in rst_words)
        s = [f"localparam logic [31:0] {reg_intf}_rst [0:{max_words-1}] = '{{ {rst_init} }};"]
        full_reset_arg = f", {reg_intf}_rst[gi]"
        partial_reset_arg = f", {reg_intf}_rst[gi][({width_lp}-32*gi-1):0]"
    else:
        s = []
        full_reset_arg = ''
        partial_reset_arg = ''
    s += [ f"generate" ]
    s += [ f"    for (gi = 0; gi < {max_words}; gi++) begin : g_{reg_intf}" ]
    s += [ f"        if ({width_lp} > 32*gi) begin : present" ]
    s += [ f"            if ({width_lp} >= 32*(gi+1)) begin : full" ]
    if flop_macro:
        s += [ f"                `{flop_macro}_DOM({regs_clk}, {regs_rst}, {reg_local}[32*gi +: 32], {flop_src}[31:0], {reg_intf}_update[gi]{full_reset_arg})" ]
    if rword_src:
        s += [ f"                assign {reg_intf}_rword[gi] = {rword_src}[32*gi +: 32];" ]
    s += [ f"            end else begin : partial" ]
    if flop_macro:
        s += [ f"                `{flop_macro}_DOM({regs_clk}, {regs_rst}, {reg_local}[32*gi +: ({width_lp}-32*gi)], {flop_src}[{width_lp}-32*gi-1:0], {reg_intf}_update[gi]{partial_reset_arg})" ]
    if rword_src:
        s += [ f"                assign {reg_intf}_rword[gi] = 32'({rword_src}[32*gi +: ({width_lp}-32*gi)]);" ]
    s += [ f"            end" ]
    if rword_src:
        s += [ f"        end else begin : absent" ]
        s += [ f"            assign {reg_intf}_rword[gi] = '0; // absent word reads 0" ]
    s += [ f"        end" ]
    s += [ f"    end" ]
    s += [ f"endgenerate" ]
    return s

def section_01_regs_param(reg_data):
    reg_intf = reg_data['register']
    reg_local = reg_intf + '_reg'
    struct = reg_data['structure']
    width_lp = width_lp_name(reg_intf)
    max_words = len(reg_data['segments'])

    readsZero = reg_data['readsZero']
    s = [ f"{struct} {reg_local};" ]
    s += [ f"localparam int unsigned {width_lp} = $bits({struct});" ]
    if not readsZero:
        s += [ f"logic [31:0] {reg_intf}_rword [0:{max_words-1}];" ]
    if reg_data['regType'] == 'rw':
        s += [ f"logic [{max_words-1}:0] {reg_intf}_update;" ]
        s += [ f"assign {reg_data['port_ref']}.data = {reg_local};" ]
        rst_words = [d for (o, u, l, w, d) in reg_data['segments']]
        s += param_word_generate(reg_intf, struct, width_lp, max_words, 'DFFREN',
                                 bus_wdata, None if readsZero else reg_local, rst_words=rst_words)
    else: # ro
        s += [ f"assign {reg_local} = {reg_data['port_ref']}.data;" ]
        s += param_word_generate(reg_intf, struct, width_lp, max_words, None,
                                 None, reg_local)
    return string_joiner(s, '\n')

def section_01_regs(reg_data):
    if reg_data['isParameterizable'] and reg_data['regType'] in ('rw', 'ro'):
        return section_01_regs_param(reg_data)

    reg_port = reg_data['port_ref']
    reg_local = reg_data['register'] + '_reg'

    segments_enum = list(enumerate(reg_data['segments']))

    s_1 = [ f"{reg_data['structure']} {reg_local};" ]

    if reg_data['regType'] == 'ro':
        s_2 = [ f"assign {reg_local} = {reg_port}.data;" ]
    elif reg_data['regType'] == 'rw':
        s_2 = [ f"assign {reg_port}.data = {reg_local};" ]
    elif reg_data['regType'] == 'ext':
        s_2 = [ f"assign {reg_local} = {reg_port}.rdata;" ]
    elif reg_data['regType'] == 'memory':
        # Memory registers are handled separately, no assignment needed
        s_2 = []
    else:
        s_2 = []

    s_3, s_4 = [], []
    for seg in segments_enum:
        n, (o, u, l, w, d) = seg
        update_sig = f"{reg_local}_update_{n}"
        if reg_data['regType'] == 'rw':
            s_3 += [ f"logic {update_sig};" ]
            if reg_data['onceFields'] is None:
                s_4 += [ f"`DFFREN_DOM({regs_clk}, {regs_rst}, {reg_local}[{u}:{l}], {bus_wdata}[{w-1}:0], {update_sig}, {w}'h{d:08x})" ]
            else:
                decls, flops = write_once_word(reg_local, reg_data['onceFields'], (o, u, l, w, d), update_sig)
                s_3 += decls
                s_4 += flops

    return string_joiner(s_1 + s_3 + s_2 + s_4, '\n')

def write_once_word(reg_local, fields, seg, update_sig):
    """The flops of one bus word of a w1 or wo1 register. The fields cover
    every bit, and each has a written flag that the first write after reset
    sets; a field takes a write only while its flag is clear."""
    o, u, l, w, d = seg
    decls, flops = [], []
    for i, field in enumerate(fields):
        msb, lsb = field['msb'], field['lsb']
        if not l <= lsb <= u:
            continue
        written = f"{reg_local}_written_{i}"
        decls += [ f"logic {written}; // write-once: field {field['name']} written since reset" ]
        flops += [ f"`DFF_DOM({regs_clk}, {regs_rst}, {written}, {written} | {update_sig})" ]
        rst = (d >> (lsb - l)) & ((1 << (msb - lsb + 1)) - 1)
        flops += [ f"`DFFREN_DOM({regs_clk}, {regs_rst}, {reg_local}[{msb}:{lsb}], {bus_wdata}[{msb-l}:{lsb-l}], {update_sig} & ~{written}, {msb - lsb + 1}'h{rst:08x})" ]
    return decls, flops

def section_01_mem_param(mem_intf, mem_data, mode):
    """Parameterizable memory/memory-register: variant-width line storage,
    per-word data flops elaborated away per variant, worst-case address
    footprint. mem_intf is the channel name ('memory' or 'register'), mode
    the firmware access mode: 'ro' builds only the read path, 'wo' only the
    write path."""
    struct = mem_data['structure']
    addr_struct = mem_data['addressStruct']
    width_lp = width_lp_name(mem_intf)
    top_lp = top_lp_name(mem_intf)
    max_words = len(mem_data['segments'])
    rowwidth = mem_data['rowwidth']
    mem_local = mem_intf + '_reg'
    reads, writes = mode != 'wo', mode != 'ro'

    s = [ f"// {mem_intf}" ]
    if writes:
        s += [ f"{struct} {mem_local};" ]
    s += [ f"localparam int unsigned {width_lp} = $bits({struct});" ]
    if writes:
        s += [ f"localparam int unsigned {top_lp} = ({width_lp}-1)/32; // top present word for this variant" ]
        s += [ f"logic [{max_words-1}:0] {mem_intf}_update;" ]
    if reads:
        s += [ f"logic [31:0] {mem_intf}_rword [0:{max_words-1}];" ]
    s += [ f"{addr_struct} {mem_intf}_addr;" ]
    if reads:
        s += [ f"logic nxt_{mem_intf}_rd_enable, {mem_intf}_rd_enable, {mem_intf}_rd_capture;" ]
    if writes:
        s += [ f"logic {mem_intf}_wr_enable;" ]
    s += [ "" ]
    s += [ f"`DFF_DOM({regs_clk}, {regs_rst}, {mem_intf}_addr, {addr_struct}'(({bus_addr} - {mem_data['addr_const_name']}) >> {rowwidth}))" ]
    if writes:
        s += [ f"`DFF_DOM({regs_clk}, {regs_rst}, {mem_intf}_wr_enable, {mem_intf}_update[{top_lp}])" ]
    if reads:
        s += [ f"`DFF_DOM({regs_clk}, {regs_rst}, {mem_intf}_rd_enable, nxt_{mem_intf}_rd_enable)" ]
        s += [ f"`DFF_DOM({regs_clk}, {regs_rst}, {mem_intf}_rd_capture, {mem_intf}_rd_enable)" ]
    s += [ "" ]
    s += param_word_generate(mem_intf, struct, width_lp, max_words,
                             'DFFEN' if writes else None,
                             bus_wdata if writes else None,
                             f"{mem_intf}.read_data" if reads else None)
    s += [ "" ]
    enables = [f"{mem_intf}_rd_enable"] * reads + [f"{mem_intf}_wr_enable"] * writes
    wr_en = f"{mem_intf}_wr_enable" if writes else "1'b0"
    write_data = mem_local if writes else "'0"
    s += [ f"assign {mem_intf}.enable      = {' | '.join(enables)};" ]
    s += [ f"assign {mem_intf}.wr_en       = {wr_en};" ]
    s += [ f"assign {mem_intf}.addr        = {mem_intf}_addr;" ]
    s += [ f"assign {mem_intf}.write_data  = {write_data};" ]
    return string_joiner(s, '\n')

def section_01_memregs(reg_data):
    """Handle memory register declarations similar to external memories"""
    if reg_data['isParameterizable']:
        return section_01_mem_param(reg_data['register'], reg_data, 'rw')

    mem_intf = reg_data['register']

    t = Template(section_01_mem_j2_template)

    return(t.render(
        mem_intf=mem_intf,
        mem_datatype=reg_data['structure'],
        mem_addrtype=reg_data['addressStruct'],
        segments=reg_data['segments'],
        paddr_l = reg_data['rowwidth'],
        addr_const_name = reg_data['addr_const_name'],
        seg_last = len(reg_data['segments']) - 1,
        regs_clk=regs_clk,
        regs_rst=regs_rst,
        bus_addr=bus_addr,
        reads=True,
        writes=True
    ))

def section_01_mems(mem_data):
    if mem_data['isParameterizable']:
        return section_01_mem_param(mem_data['memory'], mem_data, mem_data['regAccess'])

    t = Template(section_01_mem_j2_template)

    return(t.render(
        mem_intf=mem_data['memory'],
        mem_datatype=mem_data['structure'],
        mem_addrtype=mem_data['addressStruct'],
        segments=mem_data['segments'],
        paddr_l = mem_data['rowwidth'],
        addr_const_name = mem_data['addr_const_name'],
        seg_last = len(mem_data['segments']) - 1,
        regs_clk=regs_clk,
        regs_rst=regs_rst,
        bus_addr=bus_addr,
        reads=mem_data['regAccess'] != 'wo',
        writes=mem_data['regAccess'] != 'ro'
    ))

# write comb case init
def section_02a(data):
    # Separate regular registers from memory registers
    regular_regs = {k: v for k, v in data['registerElements'].items() if v.get('regType') != 'memory'}
    memory_regs = {k: v for k, v in data['registers'].items() if v.get('regType') == 'memory'}
    
    return (string_joiner(
            [section_02a_regs(reg_data) for _, reg_data in regular_regs.items()] +
            [section_02a_mems(mem_data) for _, mem_data in data['memories'].items()] +
            [section_02a_memregs(reg_data) for _, reg_data in memory_regs.items()], '\n')
    )

def section_02a_regs(reg_data):
    reg_intf = reg_data['register']
    reg_local = reg_data['register'] + '_reg'

    if reg_data['isParameterizable'] and reg_data['regType'] == 'rw':
        return f"{reg_intf}_update = '0;"
    if reg_data['isParameterizable'] and reg_data['regType'] == 'ro':
        return ''

    segments_enum = list(enumerate(reg_data['segments']))

    s_1 = []

    if reg_data['regType'] == 'ext':
        s_1 += [ f"{reg_data['port_ref']}.write = '0;" ]
        s_1 += [ f"{reg_data['port_ref']}.wdata = '0;" ]

    for seg in segments_enum:
        n, (o, u, l, w, _) = seg
        update_sig = f"{reg_local}_update_{n}"
        if reg_data['regType'] == 'rw':
            s_1 += [ f"{update_sig} = 1'b0;" ]

    return string_joiner(s_1, '\n')

def section_02a_memregs(reg_data):
    """Init logic for memory registers"""
    mem_intf = reg_data['register']
    data_local = reg_data['register'] + '_data'

    if reg_data['isParameterizable']:
        return f"{mem_intf}_update = '0;"

    segments_enum = list(enumerate(reg_data['segments']))
    
    s_1 = []
    
    for seg in segments_enum:
        n, (o, u, l, w, _) = seg
        update_sig = f"{mem_intf}_update_{n}"
        s_1 += [ f"{update_sig} = 1'b0;" ]
    
    s_1 += [ f"nxt_{data_local} = {data_local};" ]
    
    return string_joiner(s_1, '\n')

def section_02a_mems(mem_data):
    mem_intf = mem_data['memory']
    data_local = mem_data['memory'] + '_data'

    if mem_data['regAccess'] == 'ro':
        return ''
    if mem_data['isParameterizable']:
        return f"{mem_intf}_update = '0;"

    segments_enum = list(enumerate(mem_data['segments']))

    s_1 = []

    for seg in segments_enum:
        n, (o, u, l, w, _) = seg
        update_sig = f"{mem_intf}_update_{n}"
        s_1 += [ f"{update_sig} = 1'b0;" ]

    s_1 += [ f"nxt_{data_local} = {data_local};" ]

    return string_joiner(s_1, '\n')

# write comb case core
def section_02b(data, error_responses):
    # Separate regular registers from memory registers
    regular_regs = {k: v for k, v in data['registerElements'].items() if v.get('regType') != 'memory'}
    memory_regs = {k: v for k, v in data['registers'].items() if v.get('regType') == 'memory'}
    
    return (string_joiner(
            [section_02b_regs(reg_data, error_responses) for _, reg_data in regular_regs.items()] +
            [section_02b_mems(mem_data) for _, mem_data in data['memories'].items()] +
            [section_02b_memregs(reg_data) for _, reg_data in memory_regs.items()], '\n')
    )

def section_02b_regs(reg_data, error_responses):
    reg_intf = reg_data['register']
    reg_local = reg_data['register'] + '_reg'

    segments_enum = list(enumerate(reg_data['segments']))

    if reg_data['isParameterizable']:
        # rw only writes; ro has no write strobes, so a write is silently
        # dropped, by its own empty arm when the default arm raises PSLVERR
        # and by the default arm otherwise. One top-level case
        # entry per worst-case word drives the _update vector; the flop it
        # gates is elaborated away for absent words, so the strobe is harmless.
        s_1 = []
        for seg in segments_enum:
            n, (o, _u, _l, _w, _) = seg
            addr_expr = segment_addr_expr(reg_data['addr_const_name'], reg_data['offset'], o)
            if reg_data['regType'] == 'rw':
                s_1 += [ f"{addr_expr} : begin" ]
                s_1 += [ f"    {reg_intf}_update[{n}] = 1'b1;" ]
                s_1 += [ "end" ]
            elif reg_data['regType'] == 'ro' and error_responses:
                s_1 += [ f"{addr_expr} : ; // read-only: the write is dropped" ]
        return string_joiner(s_1, '\n')

    s_1 = []
    for seg in segments_enum:
        n, (o, u, l, w, _) = seg
        addr_expr = segment_addr_expr(reg_data['addr_const_name'], reg_data['offset'], o)
        if reg_data['regType'] == 'rw':
            s_1 += [ f"{addr_expr} : begin" ]
            s_1 += [ f"    {reg_local}_update_{n} = 1'b1;" ]
            s_1 += [ "end" ]
        elif reg_data['regType'] == 'ext':
            reg_port = reg_data['port_ref']
            s_1 += [ f"{addr_expr} : begin" ]
            s_1 += [ f"    {reg_port}.write = {1<<n};" ]
            if error_responses:
                s_1 += [ f"    nxt_wr_slverr = {reg_port}.pslverr;" ]
            for s_seg in segments_enum:
                _, (_, s_u, s_l, _, _) = s_seg
                if s_seg == seg:
                    s_1 += [ f"    {reg_port}.wdata[{s_u}:{s_l}] = {bus_wdata}[{w-1}:0];" ]
                else:
                    s_1 += [ f"    {reg_port}.wdata[{s_u}:{s_l}] = {reg_port}.rdata[{s_u}:{s_l}];" ]
            s_1 += [ "end" ]
        elif reg_data['regType'] == 'ro' and error_responses:
            s_1 += [ f"{addr_expr} : ; // read-only: the write is dropped" ]

    return string_joiner(s_1, '\n')

def section_02b_mem_param(mem_intf, mem_data):
    """Parameterizable memory write decode: the variant-width data flop reads
    the bus write data directly inside the generate, so the write case only drives the
    per-word _update strobe vector. Absent words ACK via the always-on ready."""
    addr_l, _ = mem_data['address_range']
    rowwidth = mem_data['rowwidth']
    s_1 = []
    s_1 += [ f"[{mem_data['addr_const_name']}:{mem_data['addr_const_name']} + {mem_data['size_const_name']} - 32'd{REG_BUS_WIDTH_BYTES}]: begin" ]
    s_1 += [ f"    case ({rowwidth}'({bus_addr} - {mem_data['addr_const_name']}))" ]
    for seg in list(enumerate(mem_data['segments'])):
        n, (o, _u, _l, _w, _) = seg
        o_rel = o - addr_l
        s_1 += [ f"        {rowwidth}'h{o_rel:x}: {mem_intf}_update[{n}] = 1'b1;" ]
    s_1 += [ f"        default: ;" ]
    s_1 += [ f"    endcase" ]
    s_1 += [ f"end" ]
    return string_joiner(s_1, '\n')

def section_02b_memregs(reg_data):
    """Write case decode for memory registers"""
    mem_intf = reg_data['register']
    data_local = 'nxt_' + reg_data['register'] + '_data'

    segments_enum = list(enumerate(reg_data['segments']))

    addr_l, _ = reg_data['address_range']
    rowwidth = reg_data['rowwidth']

    if reg_data['isParameterizable']:
        return section_02b_mem_param(mem_intf, reg_data)

    s_1 = []

    s_1 += [ f"[{reg_data['addr_const_name']}:{reg_data['addr_const_name']} + {reg_data['size_const_name']} - 32'd{REG_BUS_WIDTH_BYTES}]: begin" ]
    s_1 += [ f"    case ({rowwidth}'({bus_addr} - {reg_data['addr_const_name']}))" ]
    for seg in segments_enum:
        n, (o, u, l, w, _) = seg
        o_rel = o - addr_l  # offset relative to base of mem mod bus width
        s_1 += [ f"        {rowwidth}'h{o_rel:x}: begin" ]
        s_1 += [ f"            {mem_intf}_update_{n} = 1'b1;" ]
        s_1 += [ f"            {data_local}[{u}:{l}] = {bus_wdata}[{w-1}:0];" ]
        s_1 += [ f"        end" ]
    s_1 +=     [ f"        default: ;" ]
    s_1 += [ f"    endcase" ]
    s_1 += [ f"end" ]
    
    return string_joiner(s_1, '\n')

def section_02b_mems(mem_data):
    mem_intf = mem_data['memory']
    data_local = 'nxt_' + mem_data['memory'] + '_data'

    if mem_data['regAccess'] == 'ro':
        return (f"[{mem_data['addr_const_name']}:{mem_data['addr_const_name']} + {mem_data['size_const_name']} "
                f"- 32'd{REG_BUS_WIDTH_BYTES}]: ; // read-only to firmware: the write is dropped")
    if mem_data['isParameterizable']:
        return section_02b_mem_param(mem_intf, mem_data)

    segments_enum = list(enumerate(mem_data['segments']))

    addr_l, _ = mem_data['address_range']

    s_1 = []

    s_1 += [ f"[{mem_data['addr_const_name']}:{mem_data['addr_const_name']} + {mem_data['size_const_name']} - 32'd{REG_BUS_WIDTH_BYTES}]: begin" ]
    s_1 += [ f"    case ({mem_data['rowwidth']}'({bus_addr} - {mem_data['addr_const_name']}))" ]
    for seg in segments_enum:
        n, (o, u, l, w, _) = seg
        o -= addr_l # offset relative to base of mem mod bus width
        s_1 += [ f"        {mem_data['rowwidth']}'h{o:x}: begin" ]
        s_1 += [ f"            {mem_intf}_update_{n} = 1'b1;" ]
        s_1 += [ f"            {data_local}[{u}:{l}] = {bus_wdata}[{w-1}:0];" ]
        s_1 += [ f"        end" ]
    s_1 +=     [ f"        default: ;" ]
    s_1 += [ f"    endcase" ]
    s_1 += [ f"end" ]

    return string_joiner(s_1, '\n')

# read comb case init
def section_03a(data):
    memory_regs = {k: v for k, v in data['registers'].items() if v.get('regType') == 'memory'}
    
    return (string_joiner(
            [section_03a_mems(mem_data) for _, mem_data in data['memories'].items()] +
            [section_03a_memregs(reg_data) for _, reg_data in memory_regs.items()], '\n')
    )

def section_03a_mems(mem_data):
    mem_intf = mem_data['memory']
    if mem_data['regAccess'] == 'wo':
        return ''

    enable_sig = f"nxt_{mem_intf}_rd_enable"

    s_1 = [ f"{enable_sig} = 1'b0;" ]

    return string_joiner(s_1, '\n')

def section_03a_memregs(reg_data):
    """Read init for memory registers"""
    mem_intf = reg_data['register']
    enable_sig = f"nxt_{mem_intf}_rd_enable"
    
    s_1 = [ f"{enable_sig} = 1'b0;" ]
    
    return string_joiner(s_1, '\n')

# read comb case core
def section_03b(data):
    regular_regs = {k: v for k, v in data['registerElements'].items() if v.get('regType') != 'memory'}
    memory_regs = {k: v for k, v in data['registers'].items() if v.get('regType') == 'memory'}
    
    return (string_joiner(
            [section_03b_regs(reg_data) for _, reg_data in regular_regs.items()] +
            [section_03b_mems(mem_data) for _, mem_data in data['memories'].items()] +
            [section_03b_memregs(reg_data) for _, reg_data in memory_regs.items()], '\n')
    )

def section_03b_regs(reg_data):
    reg_intf = reg_data['register']
    reg_local = reg_data['register'] + '_reg'

    segments_enum = list(enumerate(reg_data['segments']))

    if reg_data['isParameterizable']:
        # One top-level case entry per worst-case word, reading the precomputed
        # 32-bit _rword array (absent words read 0). No parameterized slice
        # appears in always_comb.
        s_1 = []
        for seg in segments_enum:
            n, (o, _u, _l, _w, _) = seg
            addr_expr = segment_addr_expr(reg_data['addr_const_name'], reg_data['offset'], o)
            s_1 += [ f"{addr_expr} : begin" ]
            s_1 += [ f"    nxt_rd_ready = 1'b1;" ]
            s_1 += [ f"    nxt_rd_data = {read_data(reg_data, f'{reg_intf}_rword[{n}]')};" ]
            s_1 += [ "end" ]
        return string_joiner(s_1, '\n')

    s_1 = []
    for seg in segments_enum:
        n, (o, u, l, w, _) = seg
        update_sig = f"{reg_local}_update_{n}"
        addr_expr = segment_addr_expr(reg_data['addr_const_name'], reg_data['offset'], o)
        if reg_data['regType'] in [ 'ro', 'rw', 'ext' ]:
            s_1 += [ f"{addr_expr} : begin" ]
            s_1 += [ f"    nxt_rd_ready = 1'b1;" ]
            s_1 += [ f"    nxt_rd_data = {read_data(reg_data, f'{reg_local}[{u}:{l}]')};" ]
            s_1 += [ "end" ]

    return string_joiner(s_1, '\n')

def read_data(reg_data, value):
    """The read data of a register word: '0 for a register whose reads return 0."""
    if reg_data['readsZero']:
        return "'0"
    return f"{regs_data_t}'({value})"

def section_03b_mem_param(mem_intf, mem_data):
    """Parameterizable memory read decode: select the precomputed 32-bit
    _rword views (absent words are '0). Range + inner per-word case."""
    addr_l, _ = mem_data['address_range']
    rowwidth = mem_data['rowwidth']
    word_offsets = []
    s_1 = []
    s_1 += [ f"[{mem_data['addr_const_name']}:{mem_data['addr_const_name']} + {mem_data['size_const_name']} - 32'd{REG_BUS_WIDTH_BYTES}]: begin" ]
    s_1 += [ f"    case ({rowwidth}'({bus_addr} - {mem_data['addr_const_name']}))" ]
    for seg in list(enumerate(mem_data['segments'])):
        n, (o, _u, _l, _w, _) = seg
        o_rel = o - addr_l
        word_offsets.append(f"{rowwidth}'h{o_rel:x}")
        s_1 += [ f"        {rowwidth}'h{o_rel:x}: begin" ]
        s_1 += [ f"            if ({mem_intf}_rd_capture) begin" ]
        s_1 += [ f"                nxt_rd_ready = 1'b1;" ]
        s_1 += [ f"                nxt_rd_data = {regs_data_t}'({mem_intf}_rword[{n}]);" ]
        s_1 += [ f"            end" ]
        s_1 += [ f"        end" ]
    s_1 += [ f"        default: begin" ]
    s_1 += [ f"            nxt_rd_ready = 1'b1;" ]
    s_1 += [ f"            nxt_rd_data = '0;" ]
    s_1 += [ f"        end" ]
    s_1 += [ f"    endcase" ]
    s_1 += [ f"    nxt_{mem_intf}_rd_enable = ({rowwidth}'({bus_addr} - {mem_data['addr_const_name']}) inside {{{', '.join(word_offsets)}}}) & ~{mem_intf}_rd_capture;" ]
    s_1 += [ f"end" ]
    return string_joiner(s_1, '\n')

def section_03b_mems(mem_data):
    mem_intf = mem_data['memory']
    data_local = 'nxt_' + mem_data['memory'] + '_data'

    if mem_data['regAccess'] == 'wo':
        s_1 = [ f"[{mem_data['addr_const_name']}:{mem_data['addr_const_name']} + {mem_data['size_const_name']} - 32'd{REG_BUS_WIDTH_BYTES}]: begin // write-only to firmware: reads return 0" ]
        s_1 += [ f"    nxt_rd_ready = 1'b1;" ]
        s_1 += [ f"    nxt_rd_data = '0;" ]
        s_1 += [ f"end" ]
        return string_joiner(s_1, '\n')
    if mem_data['isParameterizable']:
        return section_03b_mem_param(mem_intf, mem_data)

    segments_enum = list(enumerate(mem_data['segments']))

    addr_l, _ = mem_data['address_range']

    s_1 = []

    s_1 += [ f"[{mem_data['addr_const_name']}:{mem_data['addr_const_name']} + {mem_data['size_const_name']} - 32'd{REG_BUS_WIDTH_BYTES}]: begin" ]
    s_1 += [ f"    case ({mem_data['rowwidth']}'({bus_addr} - {mem_data['addr_const_name']}))" ]
    word_offsets = []
    for seg in segments_enum:
        n, (o, u, l, w, _) = seg
        o -= addr_l # offset relative to base of mem mod bus width
        word_offsets.append(f"{mem_data['rowwidth']}'h{o:x}")
        s_1 += [ f"        {mem_data['rowwidth']}'h{o:x}: begin" ]
        s_1 += [ f"            if ({mem_intf}_rd_capture) begin" ]
        s_1 += [ f"                nxt_rd_ready = 1'b1;" ]
        s_1 += [ f"                nxt_rd_data = {regs_data_t}'({mem_intf}.read_data[{u}:{l}]);" ]
        s_1 += [ f"            end" ]
        s_1 += [ f"        end" ]
    s_1 += [ f"        default: begin" ]
    s_1 += [ f"            nxt_rd_ready = 1'b1;" ]
    s_1 += [ f"            nxt_rd_data = '0;" ]
    s_1 += [ f"        end" ]
    s_1 += [ f"    endcase" ]
    # An offset that is no word of the row completes without a memory read,
    # so no stray rd_capture reaches the next access.
    s_1 += [ f"    nxt_{mem_intf}_rd_enable = ({mem_data['rowwidth']}'({bus_addr} - {mem_data['addr_const_name']}) inside {{{', '.join(word_offsets)}}}) & ~{mem_intf}_rd_capture;" ]
    s_1 += [ f"end" ]

    return string_joiner(s_1, '\n')

def section_03b_memregs(reg_data):
    """Read case decode for memory registers"""
    mem_intf = reg_data['register']

    segments_enum = list(enumerate(reg_data['segments']))

    # Use preprocessed address range and rowwidth
    addr_l, _ = reg_data['address_range']
    rowwidth = reg_data['rowwidth']

    if reg_data['isParameterizable']:
        return section_03b_mem_param(mem_intf, reg_data)

    s_1 = []

    s_1 += [ f"[{reg_data['addr_const_name']}:{reg_data['addr_const_name']} + {reg_data['size_const_name']} - 32'd{REG_BUS_WIDTH_BYTES}]: begin" ]
    s_1 += [ f"    case ({rowwidth}'({bus_addr} - {reg_data['addr_const_name']}))" ]
    word_offsets = []
    for seg in segments_enum:
        _, (o, u, l, w, _) = seg
        o_rel = o - addr_l  # offset relative to base of mem mod bus width
        word_offsets.append(f"{rowwidth}'h{o_rel:x}")
        s_1 += [ f"        {rowwidth}'h{o_rel:x}: begin" ]
        s_1 += [ f"            if ({mem_intf}_rd_capture) begin" ]
        s_1 += [ f"                nxt_rd_ready = 1'b1;" ]
        s_1 += [ f"                nxt_rd_data = {regs_data_t}'({mem_intf}.read_data[{u}:{l}]);" ]
        s_1 += [ f"            end" ]
        s_1 += [ f"        end" ]
    s_1 += [ f"        default: begin" ]
    s_1 += [ f"            nxt_rd_ready = 1'b1;" ]
    s_1 += [ f"            nxt_rd_data = '0;" ]
    s_1 += [ f"        end" ]
    s_1 += [ f"    endcase" ]
    # An offset that is no word of the row completes without a memory read,
    # so no stray rd_capture reaches the next access.
    s_1 += [ f"    nxt_{mem_intf}_rd_enable = ({rowwidth}'({bus_addr} - {reg_data['addr_const_name']}) inside {{{', '.join(word_offsets)}}}) & ~{mem_intf}_rd_capture;" ]
    s_1 += [ f"end" ]
    
    return string_joiner(s_1, '\n')

# generator yields quadruplets segments split at bus_width_bytes
# (addr-offset, bit-upper, bit-lower, bit-width, reset-value)
def segment_register_gen(reg_data, bus_width_bytes, default_value):
    offset = reg_data['offset']
    bitwidth = reg_data['bitwidth']
    bus_width = bus_width_bytes * 8
    (o,u,l,w,r) = (offset, 0, 0, 0, bitwidth)
    while r > 0:
      w = bus_width if r >= bus_width else r
      u = w + l - 1
      d = (default_value >> l) & ((1<<w)-1)
      seg = (o, u, l, w, d)
      l = u + 1
      o += bus_width_bytes
      r -= w
      yield seg


def string_joiner(l:[], join_str='\n', trim_empty=True):
    if trim_empty:
        l = list(filter(lambda x: x != '', l))
    return join_str.join(l)

#------------------------------------------------------------------------------
# Jinja2 templates
#------------------------------------------------------------------------------

# Register access module template
regs_module_sv_j2_template = """\
module {{ modulename }}
{%- if packages_imports %}
    {{ packages_imports | indent(4) }}
{%- endif %}
    #(
        {%- if module_params %}
        {{ module_params | indent(8) }}
        {%- endif %}
        parameter bit {{ ready_ws_param }} = 0
    )
    (
        {{ interfaces_ports | indent(8) }}
        {{ clock_reset_ports | indent(8) }}
    );

    {%- if param_decls %}
    // Module-local parameterizable type/struct declarations (SV cannot
    // parameterize a package, so these live in the owning module).
    {{ param_decls | indent(4) }}
    {%- endif %}

    {{ access_addr_lines | indent(4) }}

    {%- if address_constants %}
    // Register/memory address offsets for decode documentation
    {{ address_constants | indent(4) }}
    {%- endif %}

    {%- if needs_genvar %}

    genvar gi;
    {%- endif %}

    {{ section_01 | indent(4) }}

    {{ access_select_lines | indent(4) }}

    logic nxt_wr_ready, wr_ready;
{%- if error_responses %}
    logic nxt_wr_slverr, wr_slverr;
{%- endif %}
    always_comb begin
        nxt_wr_ready = 1'b0;
{%- if error_responses %}
        nxt_wr_slverr = 1'b0;
{%- endif %}
        {{ section_02a | indent(8) }}
        if (wr_select) begin
            case ({{ bus_addr }}) inside
                {{ section_02b | indent(16) }}
{%- if error_responses %}
                default: nxt_wr_slverr = 1'b1; // unmapped write: dropped, completes with {{ error_name }}
{%- else %}
                default: ; // unmapped/ro write: silently ignored (ACK below)
{%- endif %}
            endcase
            nxt_wr_ready = 1'b1;
        end
    end

    logic nxt_rd_ready, rd_ready;
    {{regs_data_t}} nxt_rd_data, rd_data;
{%- if error_responses %}
    logic nxt_rd_slverr, rd_slverr;
{%- endif %}
    always_comb begin
        nxt_rd_ready = 1'b0;
        nxt_rd_data = '0;
{%- if error_responses %}
        nxt_rd_slverr = 1'b0;
{%- endif %}
        {%- if section_03a %}
        {{ section_03a | indent(8) }}
        {%- endif %}
        if (rd_select) begin
            case ({{ bus_addr }}) inside
                {{ section_03b | indent(16) }}
{%- if error_responses %}
                default: begin // unmapped read: ACK with 32'hBADD_C0DE and {{ error_name }}
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = {{regs_data_t}}'(32'hBADD_C0DE);
                    nxt_rd_slverr = 1'b1;
                end
{%- else %}
                default: begin // unmapped read: ACK with 32'hBADD_C0DE (never stall, never error)
                    nxt_rd_ready = 1'b1;
                    nxt_rd_data = {{regs_data_t}}'(32'hBADD_C0DE);
                end
{%- endif %}
            endcase
        end
    end
{% if error_responses %}
    // Update {{ bus_name }} ready, read data and error. Every access completes,
    // though the front end may add wait states. An unmapped access, or an ext
    // register write its owner refuses, returns {{ error_name }}; unmapped reads
    // also return 32'hBADD_C0DE.
{%- else %}
    // Update {{ bus_name }} ready and read data. Every access completes without
    // error, though the front end may add wait states. Unmapped reads return
    // 32'hBADD_C0DE.
{%- endif %}
    generate if ({{ ready_ws_param }})
        begin
            `DFFR_DOM({{regs_clk}}, {{regs_rst}}, wr_ready,   nxt_wr_ready,   '0)
            `DFFR_DOM({{regs_clk}}, {{regs_rst}}, rd_ready,   nxt_rd_ready,   '0)
            `DFFR_DOM({{regs_clk}}, {{regs_rst}}, rd_data,    nxt_rd_data,    '0)
{%- if error_responses %}
            `DFFR_DOM({{regs_clk}}, {{regs_rst}}, wr_slverr,  nxt_wr_slverr,  '0)
            `DFFR_DOM({{regs_clk}}, {{regs_rst}}, rd_slverr,  nxt_rd_slverr,  '0)
{%- endif %}
        end else begin
            assign wr_ready   = nxt_wr_ready;
            assign rd_ready   = nxt_rd_ready;
            assign rd_data    = nxt_rd_data;
{%- if error_responses %}
            assign wr_slverr  = nxt_wr_slverr;
            assign rd_slverr  = nxt_rd_slverr;
{%- endif %}
        end
    endgenerate

    {{ response_lines | indent(4) }}

endmodule : {{ modulename }}
"""

# Section 01 - Signals declarations, flops and continous assignments for memory access
section_01_mem_j2_template = """\
// {{mem_intf}}
{% if writes -%}
{{mem_datatype}} nxt_{{mem_intf}}_data, {{mem_intf}}_data;
{% endif -%}
{{mem_addrtype}} {{mem_intf}}_addr;

{% if writes -%}
{% for seg in segments -%}
logic {{mem_intf}}_update_{{loop.index0}};
{% endfor -%}
{% endif -%}
{% if reads -%}
logic nxt_{{mem_intf}}_rd_enable, {{mem_intf}}_rd_enable, {{mem_intf}}_rd_capture;
{% endif -%}
{% if writes -%}
logic {{mem_intf}}_wr_enable;
{% endif %}
`DFF_DOM({{regs_clk}}, {{regs_rst}}, {{mem_intf}}_addr, {{mem_addrtype}}'(({{bus_addr}} - {{addr_const_name}}) >> {{paddr_l}}))
{% if writes -%}
`DFF_DOM({{regs_clk}}, {{regs_rst}}, {{mem_intf}}_wr_enable, {{mem_intf}}_update_{{seg_last}})
{% endif -%}
{% if reads -%}
`DFF_DOM({{regs_clk}}, {{regs_rst}}, {{mem_intf}}_rd_enable, nxt_{{mem_intf}}_rd_enable)
`DFF_DOM({{regs_clk}}, {{regs_rst}}, {{mem_intf}}_rd_capture, {{mem_intf}}_rd_enable)
{% endif %}
{% if writes -%}
{% for seg in segments -%}{% set ul %}[{{seg[1]}}:{{seg[2]}}]{% endset -%}
`DFFEN_DOM({{regs_clk}}, {{regs_rst}}, {{mem_intf}}_data{{ul}}, nxt_{{mem_intf}}_data{{ul}}, {{mem_intf}}_update_{{loop.index0}})
{% endfor %}
{% endif -%}
assign {{mem_intf}}.enable      = {% if reads %}{{mem_intf}}_rd_enable{% endif %}{% if reads and writes %} | {% endif %}{% if writes %}{{mem_intf}}_wr_enable{% endif %};
assign {{mem_intf}}.wr_en       = {% if writes %}{{mem_intf}}_wr_enable{% else %}1'b0{% endif %};
assign {{mem_intf}}.addr        = {{mem_intf}}_addr;
assign {{mem_intf}}.write_data  = {% if writes %}{{mem_intf}}_data{% else %}'0{% endif %};
"""
