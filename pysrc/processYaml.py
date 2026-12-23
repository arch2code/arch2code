from typing import Dict, OrderedDict
from collections import namedtuple
import pysrc.arch2codeGlobals as g
import pysrc.artifactPaths as artifactPaths
import pysrc.variantSelection as variantSelection
from pysrc.yamlInclude import YAML
from pysrc.arch2codeHelper import printError, printWarning, printTracebackStack, warningAndErrorReport, printIfDebug, roundup_pow2min4, clog2, convert_value
from pysrc.schema import Schema
import ruamel.yaml as YAMLRAW
import sqlite3
import os
import io
import re
import pickle
import math
import importlib
import importlib.util

from pysrc.merge_utils import merge_with_spec
from pysrc.valueResolver import ValueResolver
import pysrc.evalExpr as evalExpr
import pysrc.yamlReadCache as yamlReadCache
import pysrc.clockTree as clockTree
from pysrc.memoryPortAccess import memoryRegisterPort
from pysrc.regAccessTypes import ACCESS_TYPES

# Current user-YAML authoring format. A migrated project carries a single
# top-level `yamlFormat:` field in its project.yaml equal to this value; its
# absence marks a pre-migration (legacy) project that projectCreate refuses to
# build until `make migrate` (migrate-project skill) brings it current.
CURRENT_YAML_FORMAT = 2

# Bytes the register bus moves per access. The model's cpu_write is 32 bits wide
# to match.
REG_BUS_WIDTH_BYTES = 4

# uvm_reg_data_t's width in a default UVM build, the widest register or
# memory row a UVM register model holds.
UVM_REG_DATA_WIDTH = 64

# DRIVE_SKEW of common/systemVerilog/uvm/a2c_clk_if.sv. A UVM agent drives
# this long after a rising edge, and a SystemC BFM reads the agent's pins from
# the offer point on, halfway through the clock's high phase. On a clock with
# a 50% duty cycle the offer point is period // 4 ps after the edge, so the
# shortest period that puts it after the skew is 4 * (skew + 1).
UVM_DRIVE_SKEW_PS = 100
UVM_MIN_PERIOD_PS = 4 * (UVM_DRIVE_SKEW_PS + 1)
PS_PER_TIME_UNIT = {'ps': 1, 'ns': 1000, 'us': 1000000}

# Names a register, memory or field of the generated register model cannot
# take. A field is a member of its uvm_reg subclass, and a register or memory a
# member of the uvm_reg_block subclass, so each would hide the base class
# member of the same name. Both classes are uvm_objects, and the generated
# class adds build() and the utils macro's type_id and type_name.
UVM_OBJECT_MEMBER_NAMES = frozenset((
    'build', 'type_id', 'type_name', 'get_name', 'set_name', 'get_full_name', 'get_inst_id',
    'get_inst_count', 'get_type', 'get_object_type', 'get_type_name', 'create', 'clone',
    'print', 'sprint', 'convert2string', 'record', 'copy', 'compare', 'pack', 'pack_bytes',
    'pack_ints', 'unpack', 'unpack_bytes', 'unpack_ints', 'do_print', 'do_record', 'do_copy',
    'do_compare', 'do_pack', 'do_unpack', 'set_int_local', 'set_string_local',
    'set_object_local', 'reseed', 'get_uvm_seeding', 'set_uvm_seeding', 'randomize',
    'srandom', 'get_randstate', 'set_randstate', 'pre_randomize', 'post_randomize',
    'rand_mode', 'constraint_mode'))
UVM_REG_MEMBER_NAMES = UVM_OBJECT_MEMBER_NAMES | frozenset((
    'configure', 'set_offset', 'set_parent', 'add_field', 'add_map', 'get_parent', 'get_regfile',
    'get_block', 'get_n_maps', 'is_in_map', 'get_maps', 'get_local_map', 'get_default_map',
    'get_rights', 'get_access', 'get_n_bits', 'get_n_bytes', 'get_max_size', 'get_fields',
    'get_field_by_name', 'get_offset', 'get_address', 'get_addresses', 'set_frontdoor',
    'get_frontdoor', 'set_backdoor', 'get_backdoor', 'clear_hdl_path', 'add_hdl_path',
    'add_hdl_path_slice', 'has_hdl_path', 'get_hdl_path', 'get_hdl_path_kinds',
    'get_full_hdl_path', 'backdoor_read', 'backdoor_write', 'backdoor_read_func',
    'backdoor_watch', 'set', 'get', 'get_mirrored_value', 'needs_update', 'reset', 'get_reset',
    'has_reset', 'set_reset', 'write', 'read', 'poke', 'peek', 'update', 'mirror', 'predict',
    'do_predict', 'is_busy', 'include_coverage', 'build_coverage', 'add_coverage',
    'has_coverage', 'set_coverage', 'get_coverage', 'sample', 'sample_values', 'pre_write',
    'post_write', 'pre_read', 'post_read', 'do_write', 'do_read'))
UVM_REG_BLOCK_MEMBER_NAMES = UVM_OBJECT_MEMBER_NAMES | frozenset((
    'configure', 'create_map', 'set_default_map', 'get_default_map', 'default_map',
    'default_path', 'lock_model', 'is_locked', 'get_parent', 'get_root_blocks', 'find_blocks',
    'find_block', 'get_blocks', 'get_maps', 'get_registers', 'get_fields', 'get_memories',
    'get_virtual_registers', 'get_virtual_fields', 'get_block_by_name', 'get_map_by_name',
    'get_reg_by_name', 'get_field_by_name', 'get_mem_by_name', 'get_vreg_by_name',
    'get_vfield_by_name', 'include_coverage', 'build_coverage', 'add_coverage', 'has_coverage',
    'set_coverage', 'get_coverage', 'sample', 'sample_values', 'get_default_path', 'reset',
    'needs_update', 'update', 'mirror', 'write_reg_by_name', 'read_reg_by_name',
    'write_mem_by_name', 'read_mem_by_name', 'readmemh', 'writememh', 'set_backdoor',
    'get_backdoor', 'clear_hdl_path', 'add_hdl_path', 'has_hdl_path', 'get_hdl_path',
    'get_full_hdl_path', 'set_default_hdl_path', 'get_default_hdl_path', 'set_hdl_path_root',
    'is_hdl_path_root', 'set_lock', 'add_block', 'add_reg', 'add_vreg', 'add_mem', 'add_map',
    # The generated build()'s map variable.
    'a2c_map'))

def uvmModelNames(flatData, blockKey):
    """The registers, fields and memories a block's register model declares,
    as (kind, name, register) in declaration order. A memory's structure
    members become no fields."""
    names = list()
    for row in flatData['registers'].values():
        if row['blockKey'] != blockKey:
            continue
        if row['regType'] == 'memory':
            names.append(('memory', row['register'], None))
            continue
        names.append(('register', row['register'], None))
        names += [('field', name, row['register'])
                  for name in flatData['structures'][row['structureKey']]['vars']]
    names += [('memory', row['memory'], None) for row in flatData['memories'].values()
              if row['blockKey'] == blockKey and row['regAccess']]
    return names

def uvmRegisterTreeLeaves(node):
    """The nodes of a UVM register tree that own register rows."""
    if node['registerWidths']:
        yield node
    for child in node['children']:
        yield from uvmRegisterTreeLeaves(child)

def describeUvmTreeNode(node):
    variant = f", variant '{node['variant']}'" if node['variant'] else ''
    return f"instance '{'.'.join(node['path'])}' (block '{node['block']}'{variant})"

def worstCaseBitwidth(width, maxBitwidth, isParameterizable):
    """Firmware reaches a register or memory row of every variant through one
    address range, so the range is sized for the widest variant."""
    return maxBitwidth if isParameterizable else width

def rowFootprintBytes(bitwidth):
    """Address stride between the rows of a memory whose rows are `bitwidth`
    bits wide, as the address map allocates it."""
    return roundup_pow2min4((bitwidth + 7) >> 3)

def memoryRowBytes(struct):
    """The decoder's stride between the rows of a memory of structure
    `struct`, which the RTL, the model and the UVM register model share."""
    return rowFootprintBytes(worstCaseBitwidth(struct['width'], struct['maxBitwidth'], struct['isParameterizable']))

def registerBytes(struct):
    """The bytes a register of structure `struct` spans at its default
    width, not its worst-case span."""
    return (struct['width'] + 7) >> 3

# yaml = YAML(typ='safe', pure=True)
yaml = YAMLRAW.YAML(typ='rt')

def dict_factory(cursor, row):
    d = {}
    for idx, col in enumerate(cursor.description):
        d[col[0]] = row[idx]
    return d

def basePathRelative(fileName, existsError = True):
    modFile = os.path.join(g.yamlBasePath, fileName)
    if existsError:
        if not os.path.exists(modFile):
            printError(f"Unable to find {fileName}, {os.path.abspath(modFile)}")
            exit(warningAndErrorReport())
    return modFile


def existsLoad(myFile):
    if not os.path.exists(myFile):
        modFile = basePathRelative(myFile)
    else:
        modFile = myFile

    # Read via the shared byte cache so a closure file the scan-all pre-pass
    # already read parses from memory instead of a second disk read; the parse
    # is identical to reading from disk.
    try:
        return yaml.load(io.BytesIO(yamlReadCache.read(modFile)))
    except YAMLRAW.constructor.DuplicateKeyError as e:
        printError(f"In file {modFile}:{e.problem_mark.line + 1}, {e.problem}, in the mapping that "
                   f"starts at line {e.context_mark.line + 1}. A key appears once in a mapping; rename "
                   f"or remove one of the two.")
        exit(warningAndErrorReport())

dirMacros = None
# Normalized layout-keyed directory representation (fileGeneration.layout). Built
# in projectCreate (buildLayout), persisted as config LAYOUT, restored in
# projectOpen. The seam reads layoutConfig['segments'][basePathKey]['path'];
# the same segment record carries buildGroup for manifest discovery.
layoutConfig = None


def _expand_with_macros(path, macros):
    """Expand a single leading $macro in path using the provided macros dict."""
    if not path or not macros:
        return path
    if path[0] != '$':
        return path

    pathKey = path[1:].split('/', 1)[0]
    if pathKey in macros:
        return path.replace(f"${pathKey}", macros[pathKey])
    return path


def expandDirMacros(myFile):
    global dirMacros
    if not dirMacros:
        return myFile
    return _expand_with_macros(myFile, dirMacros)

def sanitizeIdentifierToken(name):
    # Maps the characters illegal in a C++ identifier segment to underscore.
    # Module names, `_ns` namespaces and foreign Config struct names all share
    # this rule, so tightening it for one changes the spelling of all three.
    return name.replace('-', '_').replace('.', '_')

def configStructName(stem, variant):
    # stem is the declaring project's CONFIGMODULES stub, so a reused block's
    # own variants and another project's variants of it are distinct C++ types.
    if variant == '':
        return f'{stem}Config'
    return f'{stem}{variant[0].upper()}{variant[1:]}Config'

def rejectSharedName(names, kind, entity, describe, remedy):
    # Two keys sharing one emitted name would clobber each other's output.
    keyByName = {}
    for key, name in names.items():
        prior = keyByName.get(name)
        if prior is not None:
            printError(f"{kind} '{name}' is used by two distinct {entity}: "
                       f"{describe(prior)} and {describe(key)}. Names must be "
                       f"unique across all {entity} in a build; {remedy}.")
            exit(warningAndErrorReport())
        keyByName[name] = key

# A plain SystemVerilog identifier (IEEE 1800 5.6) without '$', because every
# SV name is also a filename stem.
SV_IDENTIFIER = re.compile(r'[A-Za-z_][A-Za-z0-9_]*')

# The characters a filename prefix may use.
FILE_PREFIX_CHARS = re.compile(r'[A-Za-z0-9_]*')

# The reserved keywords of IEEE 1800-2017 Annex B, none of which an identifier
# may spell.
SV_KEYWORDS = frozenset({
    'accept_on', 'alias', 'always', 'always_comb', 'always_ff', 'always_latch',
    'and', 'assert', 'assign', 'assume', 'automatic', 'before', 'begin', 'bind',
    'bins', 'binsof', 'bit', 'break', 'buf', 'bufif0', 'bufif1', 'byte', 'case',
    'casex', 'casez', 'cell', 'chandle', 'checker', 'class', 'clocking', 'cmos',
    'config', 'const', 'constraint', 'context', 'continue', 'cover', 'covergroup',
    'coverpoint', 'cross', 'deassign', 'default', 'defparam', 'design', 'disable',
    'dist', 'do', 'edge', 'else', 'end', 'endcase', 'endchecker', 'endclass',
    'endclocking', 'endconfig', 'endfunction', 'endgenerate', 'endgroup',
    'endinterface', 'endmodule', 'endpackage', 'endprimitive', 'endprogram',
    'endproperty', 'endspecify', 'endsequence', 'endtable', 'endtask', 'enum',
    'event', 'eventually', 'expect', 'export', 'extends', 'extern', 'final',
    'first_match', 'for', 'force', 'foreach', 'forever', 'fork', 'forkjoin',
    'function', 'generate', 'genvar', 'global', 'highz0', 'highz1', 'if', 'iff',
    'ifnone', 'ignore_bins', 'illegal_bins', 'implements', 'implies', 'import',
    'incdir', 'include', 'initial', 'inout', 'input', 'inside', 'instance', 'int',
    'integer', 'interconnect', 'interface', 'intersect', 'join', 'join_any',
    'join_none', 'large', 'let', 'liblist', 'library', 'local', 'localparam',
    'logic', 'longint', 'macromodule', 'matches', 'medium', 'modport', 'module',
    'nand', 'negedge', 'nettype', 'new', 'nexttime', 'nmos', 'nor',
    'noshowcancelled', 'not', 'notif0', 'notif1', 'null', 'or', 'output', 'package',
    'packed', 'parameter', 'pmos', 'posedge', 'primitive', 'priority', 'program',
    'property', 'protected', 'pull0', 'pull1', 'pulldown', 'pullup',
    'pulsestyle_ondetect', 'pulsestyle_onevent', 'pure', 'rand', 'randc',
    'randcase', 'randsequence', 'rcmos', 'real', 'realtime', 'ref', 'reg',
    'reject_on', 'release', 'repeat', 'restrict', 'return', 'rnmos', 'rpmos',
    'rtran', 'rtranif0', 'rtranif1', 's_always', 's_eventually', 's_nexttime',
    's_until', 's_until_with', 'scalared', 'sequence', 'shortint', 'shortreal',
    'showcancelled', 'signed', 'small', 'soft', 'solve', 'specify', 'specparam',
    'static', 'string', 'strong', 'strong0', 'strong1', 'struct', 'super',
    'supply0', 'supply1', 'sync_accept_on', 'sync_reject_on', 'table', 'tagged',
    'task', 'this', 'throughout', 'time', 'timeprecision', 'timeunit', 'tran',
    'tranif0', 'tranif1', 'tri', 'tri0', 'tri1', 'triand', 'trior', 'trireg',
    'type', 'typedef', 'union', 'unique', 'unique0', 'unsigned', 'until',
    'until_with', 'untyped', 'use', 'uwire', 'var', 'vectored', 'virtual', 'void',
    'wait', 'wait_order', 'wand', 'weak', 'weak0', 'weak1', 'while', 'wildcard',
    'wire', 'with', 'within', 'wor', 'xnor', 'xor'
})

def rejectIllegalSvName(names, kind, describe, remedy):
    # SV names are spelled from block names, yaml file names and prefixes,
    # which allow characters and keywords an SV identifier does not.
    for key, name in names.items():
        if not SV_IDENTIFIER.fullmatch(name):
            printError(f"SystemVerilog {kind} name '{name}' of {describe(key)} is not a "
                       f"legal SystemVerilog identifier. The name is also a filename, so '$' "
                       f"is not allowed even though SystemVerilog permits it; {remedy}.")
            exit(warningAndErrorReport())
        if name in SV_KEYWORDS:
            printError(f"SystemVerilog {kind} name '{name}' of {describe(key)} is a "
                       f"SystemVerilog keyword (IEEE 1800-2017 Annex B); {remedy}.")
            exit(warningAndErrorReport())

def leadsWithProject(name, projectName):
    # The '_' boundary keeps 'fooBar' from counting as led by 'foo'.
    name = sanitizeIdentifierToken(name)
    projectName = sanitizeIdentifierToken(projectName)
    return name == projectName or name.startswith(projectName + '_')

def qualifyModuleIdentity(name, projectName):
    # Project-qualify a C++ module, namespace or Config identifier so two
    # projects' same-named blocks and contexts stay distinct. A name that already
    # leads with its owning project is returned unchanged. The owner is the
    # intrinsic CONTEXTOWNINGPROJECT, so a child IP spells the same identity
    # standalone and composed. Both tokens are sanitized, so a project name such
    # as 'my-project' still yields a legal identifier.
    if leadsWithProject(name, projectName):
        return sanitizeIdentifierToken(name)
    return f'{sanitizeIdentifierToken(projectName)}_{sanitizeIdentifierToken(name)}'

def addressGroupLabel(groupKey):
    # Diagnostic spelling of an AddressGroups registry key. The registry is keyed
    # on the tuple (owning projectName, authored group name) so two independently
    # authored projects may each name a group 'top'; diagnostics spell that key
    # 'project::group'. Formatting only - the tuple is the lookup key.
    return f'{groupKey[0]}::{groupKey[1]}'

    # if yaml file exists load it, otherwise return empty dict
def loadIfExists(myFile):
    if not os.path.exists(myFile):
        return {}
    with open(myFile) as f:
        ret = yaml.load(f)
    return ret

def mergeProjectConfig(projFile):
    """Merge base/pro/user project config exactly as projectCreate does during
    create and return (a2cRoot, baseProj, proProj, a2cProj, proj), without
    opening the database or running schema/address processing.

    projectCreate.__init__ calls this so create has a single merge flow; it is
    also the seam a text-only maintenance tool (the layout migration) uses to
    read the same merged fileGeneration.fileMap / dirs the generator sees, since
    a project file declares only a subset of the merged fileMap."""
    a2cRoot = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    # Only promote a2cRoot to the parent (so pro/config is merged) when the user
    # project does NOT live inside the current (base) a2cRoot. A project under
    # builder/base/ is base-only; promoting would silently pull in a sibling pro
    # tree on disk (e.g. base examples sitting next to a checked-out pro).
    baseRootAbs = os.path.abspath(a2cRoot)
    userProjAbs = os.path.abspath(projFile)
    userIsUnderBase = (userProjAbs == baseRootAbs or
                       userProjAbs.startswith(baseRootAbs + os.sep))
    if (os.path.exists(os.path.join(a2cRoot, "../pro")) and
            not userIsUnderBase):
        a2cRoot = os.path.join(a2cRoot, "../")
    a2cRoot = os.path.abspath(a2cRoot)
    proProj = loadIfExists(os.path.join(a2cRoot, "pro/config/project.yaml"))
    baseProj = loadIfExists(os.path.join(a2cRoot, "config/project.yaml"))
    userProj = existsLoad(projFile)
    # merge pro with base, then user over that, shallow dict merge by default and
    # configurable behaviour per path via MERGE_SPEC.
    a2cProj = merge_with_spec(baseProj, proProj, projectCreate.MERGE_SPEC, path=())
    proj = merge_with_spec(a2cProj, userProj, projectCreate.MERGE_SPEC, path=())
    return a2cRoot, baseProj, proProj, a2cProj, proj

def resolveFilePath(userDict, a2cDict, key, basePath):
    filePath = ''
    if key in userDict:
        filePath = userDict[key]
    elif key in a2cDict:
        filePath = a2cDict[key]
    filePath = expandDirMacros(filePath)
    return filePath

def camelCase(*words):
    # convert to camelCase leaving first letter
    out = words[0] # we dont want to capitalize the first word by force
    if len(words) > 1:
        for word in words[1:]:
            wordStr = str(word) # make sure input is a string
            if len(wordStr) > 1:
                out = out + wordStr[0].upper() + wordStr[1:]
            elif len(wordStr) == 1:
                out = out + wordStr[0].upper()
            #no need for empty sting case
    return out

def getKeyPriority(data, prioritylist):
    for key in prioritylist:
        ret = data.get(key, None)
        # filter out empty strings or missing values
        if ret:
            return key, ret
    return None, None

def connectionChannelName(row):
    # The channel a connection between two children declares in their container.
    _, name = getKeyPriority(row, ['interfaceName', 'srcport', 'name', 'interface'])
    return name

def memoryChannelName(memory, port):
    # The channel a memory's owning block declares for one memory port; the
    # register handler's port is 'reg'.
    return f"{memory}_{port}"

def getPortChannelName(row, portKeyName = 'port'):
    _, value = getKeyPriority(row, [portKeyName, 'name', 'interface'])
    return value

def getTypeWidthContext(typeInfo):
    """Return (mode, key) for active width field."""
    mode, _ = getKeyPriority(typeInfo, ['widthLog2', 'widthLog2minus1', 'width'])
    if not mode:
        mode = 'width'

    key = typeInfo.get(f"{mode}Key", None)
    if not key:
        key = None
    return mode, key

def splitQualifiedKey(qualifiedKey, label):
    if not qualifiedKey or '/' not in qualifiedKey:
        printError(f"Internal error: malformed {label} key '{qualifiedKey}' "
                   f"(expected 'name/yamlFile').")
        exit(warningAndErrorReport())
    return qualifiedKey.split('/', 1)

def qualifiedKeyContext(name, qualifiedKey, label):
    prefix = f"{name}/"
    if not name or not qualifiedKey or not qualifiedKey.startswith(prefix):
        printError(f"Internal error: {label} key mismatch: unqualified "
                   f"name '{name}' does not match qualified key "
                   f"'{qualifiedKey}'.")
        exit(warningAndErrorReport())
    context = qualifiedKey[len(prefix):]
    if not context:
        printError(f"Internal error: {label} key '{qualifiedKey}' has no "
                   f"context suffix.")
        exit(warningAndErrorReport())
    return context

def loadModule(filename):
    module = None
    if not os.path.exists(filename):
        printError(f"Unable to find {filename}")
        exit(warningAndErrorReport())
    else:
        # we are importing a python lib
        spec = importlib.util.spec_from_file_location(os.path.splitext(filename)[0], filename)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    return module

# all the project specific stuff is handled in the config class
# this is stored in database during projectCreate and retrieved later by projectOpen
# useful stuff for the generators are stored here
class config:
    data = dict()
    modeRO = True
    def __init__(self, RO = True) -> None:
        self.modeRO = RO
        if not g.cur:
            g.cur = g.db.cursor()
        if not self.modeRO:
            sql = "CREATE TABLE IF NOT EXISTS _config (item, value BLOB, context, bin integer)"
            g.cur.execute(sql)
        sql = "SELECT * from _config"
        g.cur.execute(sql)
        data = g.cur.fetchall()
        for row in data:
            if row['bin']:
                self.data[row['item']] = pickle.loads(row['value'])
            else:
                self.data[row['item']] = row['value']

    # allows storing of strings or binary objects
    def setConfig(self, item, value, bin=False):
        if self.modeRO:
            printError(f"Attempt to write {item} in config in RO mode")
            exit(warningAndErrorReport())
        if isinstance(value, dict) or isinstance(value, list):
            bin = True
        if not bin:
            self.data[item] = value
            sql = f"INSERT OR REPLACE INTO _config (item, value, context, bin) VALUES ('{item}', '{value}', '', FALSE)"
            g.cur.execute(sql)
        else:
            # binary objects are 'pickled' to store them
            # Keep in-memory cache in sync so later stages in the same run
            # (generators) can access the config without reopening the DB.
            self.data[item] = value
            pdata = pickle.dumps(value, pickle.HIGHEST_PROTOCOL)
            g.cur.execute(f"INSERT OR REPLACE INTO _config (item, value, context, bin) values ('{item}', ?, '', TRUE)", (sqlite3.Binary(pdata), ))

    def getConfig(self, item, failOk = False):
        if item not in self.data:
            if failOk:
                return None
            printError(f"Invalid config item {item} not found, or its a binary object")
            value=None
        else:
            value = self.data[item]
        return value


    def delConfig(self, item):
        if self.modeRO:
            printError(f"Attempt to delete {item} in config in RO mode")
            exit(warningAndErrorReport())
        self.data.pop(item)
        sql = f"DETELE FROM _config where item = '{item}'"
        g.cur.execute(sql)

    def clearConfig(self):
        if self.modeRO:
            printError(f"Attempt to clear config in RO mode")
            exit(warningAndErrorReport())
        self.data=dict()
        sql = f"DROP TABLE IF EXISTS _config"
        g.cur.execute(sql)

# hierarchy is defined by who contains who, or who is my parent
# this prevents the need for nested definition
def generateHierarchy(inputInstances, inputBlocks, withContext = False ):
    instances = dict()
    blocks = dict()
    hier = dict()
    hierKey = dict()
    instanceContainer = dict()
    if not withContext:
        # if we are being called from projectCreate, the input dictionaries do not have additional context depth
        # so we need to make it compatible to avoid a bunch of conditionals, and then operate as if it is the nested case
        instanceLoop = {"dummy": inputInstances}
        blockLoop = {"dummy": inputBlocks}
    else:
        instanceLoop = inputInstances
        blockLoop = inputBlocks
    for context, contextInstances in instanceLoop.items():
        for qualInst, row in contextInstances.items():
            container = row['container']
            containerKey = row['containerKey']
            instance = row['instance']
            instanceType = row['instanceType']
            instanceTypeKey = row['instanceTypeKey']
            # the two calling use cases (withContext) are slightly different so use get with fallback to loop key
            instanceKey = row.get('instanceKey', qualInst)
            if instance in instances:
                # duplicate name
                if not isinstance(instances[instance], dict):
                    # this entry is not a dict, so convert it to one
                    temp = instances[instance]
                    instances[instance] = { temp: None}
                instances[instance][instanceKey] = None
            else:
                instances[instance] = instanceKey
            #ensure both parent and child are in the map
            if instanceType not in hier:
                hier[instanceType] = OrderedDict()
            if instanceTypeKey not in hierKey:
                hierKey[instanceTypeKey] = OrderedDict()
            # topInstance is a special case that does not have a container as it is the root of the hierarchy
            if container != "_topInstance":
                if container not in hier:
                    hier[container] = OrderedDict()
                if containerKey not in hierKey:
                    hierKey[containerKey] = OrderedDict()
                hier[container][instance] = row
                hierKey[containerKey][instanceKey] = row
                blocks[container] = containerKey
                instanceContainer[instanceKey] = containerKey
    # create block to blockKey mapping
    for context, contextBlocks in blockLoop.items():
        for qualBlock, row in contextBlocks.items():
            block = row['block']
            # the two calling use cases are slightly different
            blockKey = row.get('blockKey', qualBlock)
            if block in blocks:
                if blocks[block] != blockKey:
                    if not isinstance(blocks[block], dict):
                        blocks[block] = {blocks[block]: None}
                    blocks[block][blockKey] = None
            else:
                blocks[block] = blockKey
    return (hier, hierKey, instances, instanceContainer, blocks)

# Storage buckets ordered by ascending maxSize: the platform container an emitted
# value of a given resolved bit width occupies. storageBits is the container's own
# width; an arrayElementSize entry spills the value into an array of that many bits
# per element. The per-language dataTypeMapping tables the generators pass to
# getContextData carry the same bucket boundaries and add only the spelling.
storageBuckets = [
    {'maxSize': 1,    'storageBits': 8,  'arrayElementSize': 0},
    {'maxSize': 8,    'storageBits': 8,  'arrayElementSize': 0},
    {'maxSize': 16,   'storageBits': 16, 'arrayElementSize': 0},
    {'maxSize': 32,   'storageBits': 32, 'arrayElementSize': 0},
    {'maxSize': 64,   'storageBits': 64, 'arrayElementSize': 0},
    {'maxSize': 1024, 'storageBits': 64, 'arrayElementSize': 64},
]

# The Verilated SystemC wrapper class is `<block>` plus this suffix, whatever
# name the vlScWrap fileMap entry gives its header.
SC_WRAPPER_CLASS_SUFFIX = '_hdl_sc_wrapper'

# project open is the class that loads the database and provides access to the data
# it is used by the generators to access the data
# it additionaly provides some helper functions to make the generators easier to write
# the database contents are stored in the data dict in manner similar to the schema
class intfEvalDSL:
    # Receiver of an interface hdlparam `eval` expression (`<struct param>.<method>`),
    # evaluated against the width of the structure bound to that parameter.

    def __init__(self, width):
        self.width = width

    def to_bytes(self):
        return self.width // 8 + (1 if self.width % 8 != 0 else 0)

class intfEvalPayload:
    # to_bytes names the payload it measures, because that payload's width
    # differs per top.

    def __init__(self, binding):
        self.binding = binding

    def to_bytes(self):
        return {'kind': 'bytes', 'binding': self.binding}

class intfEvalUnbound:
    # Receiver for an unbound optional parameter, which has no width to measure.

    def __init__(self, intfDef, hdlparam, param):
        self.intfDef = intfDef
        self.hdlparam = hdlparam
        self.param = param

    def __getattr__(self, method):
        printError(f"Interface '{self.intfDef['interface_type']}' hdlparam '{self.hdlparam}' evaluates "
                   f"optional parameter '{self.param}', which is unbound and does not name a "
                   f"structure, so it supplies no width.")
        exit(warningAndErrorReport())

class projectOpen:
    data = dict() # all database derived data lives here. key = table name. Format corresponds to the schema
    data_by_parent = dict() # nested tables indexed by parent storage key for efficient child lookup
    tables = None
    config = None
    schema = None
    specialContexts = {"_global", "_a2csystem"} # special contexts that should be excluded from includes
    hier = dict()
    hierKey = dict()
    instances = dict() # mapping of instance names (user friendly) to qualified instance names (unique)
    blocks = dict() # mapping of block names (user friendly) to qualified block names (unique)
    rangeOfInstances = dict() # mapping of instance names (user friendly) of only a selected range
    connections = dict() # mapping of connections between the rangeOfInstances
    connectionMaps = dict() # mapping of connectionMaps in rangeOfInstances
    blockContainedConnection = dict()
    yamlContext = dict()
    includeName = dict()
    instanceContainer = None
    filemap = None
    def __init__(self, dbFile) -> None:
        if not os.path.exists(dbFile):
            printError(f"{dbFile} does not exist")
            exit(warningAndErrorReport())
        # for open we open the database read only to allow concurrency via makefile
        openString = f"file:{dbFile}?mode=ro"
        # Close the connection this replaces. Once unreferenced it stays open
        # until the cyclic garbage collector runs, keeping its file open (on
        # NFS that blocks removing the file's directory).
        if g.db is not None:
            g.db.close()
        g.db = sqlite3.connect(openString, uri = True)
        if g.debug:
            # in debug mode, dont use the sqlite optimized row factory as its a pain in the debugger
            g.db.row_factory = dict_factory
        else:
            g.db.row_factory = sqlite3.Row
        g.cur = g.db.cursor()
        self.config = config()
        self.schema = Schema()
        self.tables = self.schema.get_table_names()
        g.yamlBasePath = self.config.getConfig('BASEYAMLPATH')
        self.yamlContext = self.config.getConfig('YAMLCONTEXT')
        self.includeName = self.config.getConfig('INCLUDENAME')
        self.contextOwningProject = self.config.getConfig('CONTEXTOWNINGPROJECT')
        self.contextNodeDir = self.config.getConfig('CONTEXTNODEDIR')
        self.reachableInstances = self.config.getConfig('REACHABLEINSTANCES')
        self.variantSourceBlocks = self.config.getConfig('VARIANTSOURCEBLOCKS')
        self.variantConfigDescriptors = self.config.getConfig('VARIANTCONFIGDESCRIPTORS')
        self.defaultConfigDescriptors = self.config.getConfig('DEFAULTCONFIGDESCRIPTORS')
        self.instanceVariantDeclarers = self.config.getConfig('INSTANCEVARIANTDECLARERS')
        self.registrarPairs = self.config.getConfig('REGISTRARPAIRS')
        self.tandemStatusPolicy = self.config.getConfig('TANDEMSTATUSPOLICY')
        self.tandemRegisterReads = self.config.getConfig('TANDEMREGISTERREADS')
        self.vlTops = self.config.getConfig('VLTOPS')
        self.pairFactoryProjects = self.config.getConfig('PAIRFACTORYPROJECTS')
        self.structureParamDeps = self.config.getConfig('STRUCTUREPARAMDEPS')
        self.typeParamDeps = self.config.getConfig('TYPEPARAMDEPS')
        self.contextModuleIdentity = self.config.getConfig('CONTEXTMODULEIDENTITY')
        self.contextSvPackageName = self.config.getConfig('CONTEXTSVPACKAGENAME')
        self.blockModuleName = self.config.getConfig('BLOCKMODULENAME')
        self.blockSvModuleName = self.config.getConfig('BLOCKSVMODULENAME')
        self.svWrapperNames = self.config.getConfig('SVWRAPPERNAMES')
        self.uvmNames = self.config.getConfig('UVMNAMES')
        self.portTransferSizes = self.config.getConfig('PORTTRANSFERSIZES')
        self.filemap = self.config.getConfig('FILEMAP')
        global dirMacros
        dirMacros = self.config.getConfig('DIRS')
        global layoutConfig
        layoutConfig = self.config.getConfig('LAYOUT')
        # Per-owning-project layouts, keyed by projectName (same keys as
        # contextOwningProject). Consumers select PROJECTLAYOUT[owner] to resolve
        # an object's path under the segments of the project that owns it.
        self.projectLayout = self.config.getConfig('PROJECTLAYOUT')
        self.compileContexts = self.config.getConfig('COMPILECONTEXTS')
        self.contextRtlDir = self._contextRtlDirs(self.compileContexts)
        printIfDebug("Data Loaded")
        self.loadData()
        self.rtlOutputContexts = self._rtlOutputContexts()
        self.generateHierarchy()
        # Memoization for the per-block config bundle. Read repeatedly per
        # parent block during view assembly; identical for the lifetime of
        # the open database.
        self._blockConfigBundleCache = dict()
        printIfDebug("Project loaded")

    def getSchemaNode(self, table_name):
        """
        Get the schema Node object for a given table name.

        Args:
            table_name: Full table name (e.g., 'interface_defs', 'interface_defsmodports')

        Returns:
            Node object or None if not found
        """
        return self.schema.get_node(table_name)

    def loadData(self):
        # loop through the schema loading all the tables
        for table in self.schema.tables:
            printIfDebug("Loading table: "+table)
            # we need the key for the table
            if table in self.schema.data['comboKey']:
                # if the table was defined using a combo key, then use the key field as is
                # this prevents the issue of additional context making the same key not match - eg for connectionMaps we want matches
                # with connection even if the connection and connectionMap were defined in different files (common case)
                keyName = self.schema.data['key'][table]
            else:
                # otherwise use the context version to ensure uniqueness of entries
                keyName = self.schema.data['key'][table] + 'Key'

            # Load subtables recursively (depth-first) before loading the parent table
            if table in self.schema.data['subTable']:
                self._loadSubTablesRecursive(table, self.schema.data['schema'][table], keyName)

            self.loadTable(table, self.schema.data['schema'][table], keyName)

        self._loadDerivedTables()

    def _loadDerivedTables(self):
        """Load the six persisted-but-not-schema tables into self.data, grouped
        by the column each getBD* helper keys on: blockClocksResets,
        blockParameterizedDecls, portDomains and containerLocalNets by
        blockKey, instanceClockResetBinds by instanceKey, memoryClocks by
        memoryBlockKey. blockParameterizedDecls is derived by
        projectCreate.deriveParameterizedDeclSets(); the others are derived by
        clockTree.build() and persisted by projectCreate._persistClockTree().
        """
        derivedTables = {
            'blockClocksResets': ('blockKey', 'kind, orderIndex'),
            'instanceClockResetBinds': ('instanceKey', 'orderIndex'),
            'memoryClocks': ('memoryBlockKey', None),
            'blockParameterizedDecls': ('blockKey', 'orderIndex'),
            'portDomains': ('blockKey', 'orderIndex'),
            'containerLocalNets': ('blockKey', 'orderIndex'),
        }
        for table, (groupKey, orderBy) in derivedTables.items():
            sql = f"SELECT * FROM {table}"
            if orderBy:
                sql += f" ORDER BY {orderBy}"
            g.cur.execute(sql)
            grouped = OrderedDict()
            for row in g.cur.fetchall():
                grouped.setdefault(row[groupKey], []).append(dict(row))
            self.data[table] = grouped

    def _loadSubTablesRecursive(self, parentTable, parentSchema, parentKeyName, parent_key_chain=None):
        """Recursively load all subtables depth-first

        Args:
            parent_key_chain: List of parent qualified key field names (e.g., ['interface_typeKey', 'modportKey'])
        """
        if parentTable not in self.schema.data['subTable']:
            return

        for subTable in self.schema.data['subTable'][parentTable]:
            printIfDebug(f"  Loading sub table: {subTable}")

            # Get the field name that holds this subtable in the parent schema
            subTableFieldName = self.schema.data['subTable'][parentTable][subTable]
            subTableSchema = parentSchema[subTableFieldName]

            # Get the key for this subtable
            subTableKey = self.schema.data['key'][subTable]

            # Build the extended parent key chain for this subtable
            # Use the auto-derived parent_key_chain from schema (should always be available after _finalize_schema)
            extended_chain = self.schema.data.get('parentKeyChain', {}).get(subTable, [])

            # Recursively load any nested subtables first (depth-first)
            self._loadSubTablesRecursive(subTable, subTableSchema, subTableKey, extended_chain)

            # Now load this subtable with the full parent key chain
            self.loadTable(subTable, subTableSchema, subTableKey, parent_key_chain=extended_chain)

    # when parent_key_chain is None we are just creating a simple dictionary
    # when parent_key_chain is not none then the records should be grouped under composite parent key for later reassembly
    def loadTable(self, tableName, schema, keyName, parent_key_chain=None):
        """
        Load table from database and build dict structure

        Args:
            tableName: Name of the table to load
            schema: Schema definition for this table
            keyName: The anchor field name (e.g., 'interface_type')
            parent_key_chain: List of qualified parent key fields for composite grouping
                             (e.g., ['interface_typeKey', 'modportKey'])
        """

        attrib = self.schema.data['attrib'].get(tableName, [])
        columns = schema.copy()
        # figure out which mode to use
        if 'list' in attrib:
            listMode = True
        else:
            listMode = False
        innerKey = ''
        if 'multiple' in attrib:
            multi = True
            # for multi case we are adding as a dict, so need to figure out how to group the records ie what is the dict key
            # Query the schema directly instead of searching through columns
            innerKey = self.schema.data['key'].get(tableName, '')
            if innerKey == '':
                printError(f"For table {tableName} inner key not specified in schema")
                exit(warningAndErrorReport())

        else:
            multi = False
        myTable = OrderedDict()

        node = self.getSchemaNode(tableName)
        if not node:
            printError(f"Table {tableName} has no Node object in schema - this should not happen")
            exit(warningAndErrorReport())
        storage_key_field_qualified = node.get_storage_key_field_name_qualified()
        storage_key_field = node.get_storage_key_field_name()
        sql = f'SELECT * from {tableName} ORDER BY rowid'
        # Get parent storage key field name for data_by_parent indexing (only for nested tables)
        parent_key_field = node.get_parent_storage_key_field_name()
        if not node or not node.storage_key_field_qualified:
            raise ValueError(
                f"Cannot lookup children for table '{tableName}': "
                f"node.storage_key_field_qualified not configured. "
                f"This indicates a schema configuration error."
            )

        g.cur.execute(sql)
        data = g.cur.fetchall()
        firstRow = True
        previousKey = ''
        myList = list()
        myMulti = OrderedDict()
        myRow = dict()

        for row in data:
            # Build the composite key for storing this row

            # Use Node's method to build storage key for nested tables with parent chains
            # For top-level tables (parent_key_chain is None), use simple key
            newKey = node.build_storage_key(row)

            #to deal with lists/nested dicts we need to create record only when the key changes
            if newKey != previousKey:
                if not firstRow:
                    if listMode:
                        myTable[previousKey] = myList
                        myList = list()
                    elif multi:
                        # Multi-entry: individual entries stored per-row, no grouping needed
                        pass
                    else:
                        myTable[previousKey] = myRow
                else:
                    firstRow = False
                myRow = dict()
                previousKey = newKey
            # now go through the row and create the dict
            for col in columns:
                if isinstance(columns[col], dict):
                    # this is a subtable - need to look it up from the already-loaded subtable data
                    subtable_name = tableName + col

                    # Use parent-indexed structure if available
                    if subtable_name in self.data_by_parent:
                        # data_by_parent is always indexed by the qualified parent storage key
                        # Use the precomputed qualified field name from the node
                        lookup_key = row[node.storage_key_field_qualified]
                        myRow[col] = self.data_by_parent[subtable_name].get(lookup_key, None)
                    else:
                        # Top-level tables - use primary data structure
                        subtable_node = self.getSchemaNode(subtable_name)
                        if not subtable_node:
                            printError(f"Subtable {subtable_name} has no Node object in schema - this should not happen")
                            exit(warningAndErrorReport())
                        subtable_lookup_key = subtable_node.build_storage_key(row)
                        myRow[col] = self.data[subtable_name].get(subtable_lookup_key, None)
                else:
                    myRow[col] = row[col]

            # For multi-entry tables, ensure the innerKey is in myRow
            # (it might have been excluded from columns if it was myKeyName)
            if multi and innerKey and innerKey not in myRow:
                myRow[innerKey] = row[innerKey]

            if listMode:
                myList.append(myRow)
                myRow = dict()
            if multi:
                # For multi-entry tables, store individual entries in myTable using qualified keys
                # and also build grouped structure for nested access

                # Determine the qualified key for top-level storage (use row, not myRow)
                top_level_key = row[node.storage_key_field_qualified]

                # Store individual entry in top-level table
                myTable[top_level_key] = myRow

                # Also build parent-indexed structure if this is a nested table
                if parent_key_field:
                    # Check if the parent key field exists in the row (try-except for sqlite3.Row compatibility)
                    try:
                        parent_storage_key = row[parent_key_field]

                        if tableName not in self.data_by_parent:
                            self.data_by_parent[tableName] = {}
                        if parent_storage_key not in self.data_by_parent[tableName]:
                            self.data_by_parent[tableName][parent_storage_key] = {}

                        # Index by anchor field for user-friendly nested access (e.g., 'src', 'dst')
                        # or by storage key for combo/collapsed tables (e.g., 'blockAaStuffIf')
                        if node and node.anchor_field:
                            nested_index_key = myRow[node.anchor_field]
                        else:
                            # For tables without anchor (combo/collapsed), use storage key value
                            nested_index_key = myRow[innerKey]
                        self.data_by_parent[tableName][parent_storage_key][nested_index_key] = myRow
                    except (KeyError, IndexError) as e:
                        # Parent key field not in this row (shouldn't happen for properly configured nested tables)
                        raise ValueError(
                            f"Failed to build data_by_parent for table '{tableName}': {e}. "
                            f"parent_key_field='{parent_key_field}', "
                            f"This indicates a schema configuration error or missing parent key in row."
                        )

                myRow = dict()
        # the last record may need to be added
        if not firstRow:
            if listMode:
                myTable[previousKey] = myList
            elif multi:
                # Multi-entry: already stored individual entries, nothing to do
                pass
            else:
                myTable[previousKey] = myRow

        self.data[tableName] = myTable

    # hierarchy is defined by who contains who, or who is my parent
    # this prevents the need for nested definition
    def generateHierarchy(self):
        (hier, hierKey, qualInstances, instanceContainer, blocks) = generateHierarchy(self.data['instances'], self.data['blocks'])
        self.hier = hier
        self.hierKey = hierKey
        self.instances = qualInstances
        self.instanceContainer = instanceContainer
        self.blocks = blocks

    def getQualTop(self, instanceTop):
        if instanceTop==g.defaultInstance:
            instanceTop = self.config.getConfig('TOPINSTANCE')
        # top instance may be a fully qualified name already - check

        return self.getQualInstance(instanceTop)

    # instance maybe qualified or not, make sure it is
    def getQualInstance(self, instance):
        # top instance may be a fully qualified name already - check
        if instance in self.data['instances']:
            qual = instance
        else:
            #its not a fully qualified name so lets try and convert
            qual = self.qualInstance(instance)
            if isinstance(qual, dict):
                printError(f"The instance specified: {instance} is not a unique instance in the design.\nPlease use a unique instance or a fully qualified instance name instead. Possible fully qualified names for specified instance are:")
                for inst in qual:
                    printWarning(inst)
                exit(warningAndErrorReport())
        return qual

    # convert map of instances
    def getQualInstances(self, instances):
        ret = dict()
        for inst in instances:
            ret[self.getQualInstance(inst)] = 0
        return ret

    # instance maybe qualified or not, make sure it is
    def getQualBlock(self, block, project=None, filePath=None):
        # top instance may be a fully qualified name already - check
        if block in self.data['blocks']:
            return block
        if block not in self.blocks:
            printError(f"The block specified: {block} does not exist in the design")
            exit(warningAndErrorReport())
        #its not a fully qualified name so lets try and convert
        if not isinstance(self.blocks[block], dict):
            return self.blocks[block]
        # A composed database parses every child project's blocks, so a bare
        # name such as `cpu` may be declared by several projects while unique
        # within each. Block-mode stamps carry the bare name, so resolve by
        # owner: a build renders only files it owns, so the candidate owned by
        # PROJECTNAME, or by `--project` when the stamp names one, is the block meant.
        candidates = list(self.blocks[block])
        wanted = project or self.config.getConfig('PROJECTNAME')
        ownerOf = {key: self.contextOwningProject[self.data['blocks'][key]['_context']]
                   for key in candidates}
        owned = [key for key in candidates if ownerOf[key] == wanted]
        if len(owned) == 1:
            qual = owned[0]
            root = self.projectLayout[wanted]['root']
            if filePath and os.path.isabs(filePath):
                # The derived owner must also own the file's location, so a
                # foreign file hosted through EXTRA_*_GEN_FILES cannot bind to
                # this project's same-named block silently.
                realRoot = os.path.realpath(root)
                if not os.path.realpath(filePath).startswith(realRoot + os.sep):
                    printError(f"In {filePath}, the block {block} resolved to {qual} (owned by project "
                               f"'{wanted}') but the file is not under that project's root {root}. "
                               f"Add --project=<owner> to its GENERATED_CODE_PARAM line to name the owner.")
                    exit(warningAndErrorReport())
            return qual
        printError(f"The block specified: {block} is not a unique instance in the design and "
                   f"{len(owned)} of its declarations are owned by project '{wanted}'.\n"
                   f"Please use a fully qualified block name, or add --project=<owner> to the "
                   f"GENERATED_CODE_PARAM line of the file. Possible fully qualified names are:")
        for myBlock in candidates:
            printWarning(f"{myBlock}  (project {ownerOf[myBlock]})")
        exit(warningAndErrorReport())

    def resolveFileOwner(self, params):
        # Absolute ownership resolution for the generator gate. A generated file's
        # owning context is named by the params on its GENERATED_CODE_PARAM line;
        # the owning project is that context's entry in contextOwningProject, which
        # holds each context's declared owning projectName identically whether that
        # project is the current build root or a referenced child. Returns the
        # owning projectName, or None for files that name no owning context
        # (hierarchy/scope framework scaffolds), which are always generated.
        #
        # Branch order is load-bearing: --project MUST be checked before
        # --parent/--block/--context and must not be "simplified" into them.
        # yamlContext keys are build-root-relative, so a child project's
        # standalone build stamps its context files with a child-relative
        # --context spelling that a composed parent build cannot resolve
        # (resolveContextKey exits on a non-exact key rather than falling back to
        # a basename match). --project is the only token that lets the parent
        # identify a child-owned file and skip it.
        if params.project:
            # Project-mode artifact (e.g. rtl.f): the owning projectName is named
            # directly on the GENERATED_CODE_PARAM line, so no context resolution
            # is needed. projectLayout is keyed by projectName (same keys as
            # contextOwningProject values), so an unknown name is a corrupt stamp.
            if params.project not in self.projectLayout:
                printError("The project specified in GENERATED_CODE_PARAM: {} is not a known project.\n"
                    "Possible valid projects are: {}".format(params.project, list(self.projectLayout.keys())))
                exit(warningAndErrorReport())
            return params.project
        if params.parent:
            # Registrar trampoline: parent-owned (lands under the assembler block).
            context = self.data['blocks'][self.getQualBlock(params.parent)]['_context']
        elif params.block:
            context = self.data['blocks'][self.getQualBlock(params.block)]['_context']
        elif params.context:
            # A migrated context file carries --project and resolves through the
            # branch above; this --context branch is the un-migrated fallthrough for
            # an old-form stamp that names only its context (every context listed on
            # one file shares an owner, so the first resolves it). The build-root/
            # basename round-trip was retired, so resolveContextKey requires an exact
            # yamlContext key: an old stamp resolves only when its context spelling
            # already matches this build's key, i.e. `make migrate` is the
            # prerequisite for stamps predating --project.
            context = self.resolveContextKey(params.context[0])
        else:
            return None
        return self.contextOwningProject[context]

    def getModuleFilename(self, filekey, module, fileType):
        # The artifact belongs to the block, so the block owner's fileMap names it.
        blockContext = self.data['blocks'][self.getQualBlock(module)]['_context']
        layout = self.projectLayout[self.contextOwningProject[blockContext]]
        fileDefinition = layout['fileMap'].get(filekey, None)
        if not fileDefinition:
            printError(f"File type {filekey} not defined in project file filemap section")
            exit(warningAndErrorReport())
        extension = fileDefinition['ext'].get(fileType, None)
        if not extension:
            printError(f"File type {fileType} not defined in filemap->ext")
            exit(warningAndErrorReport())
        return f"{artifactPaths.fileStem(fileDefinition, module, layout)}.{extension}"

    def _build_enum_lookup(self):
        """Build a lookup dictionary for enum values (lazy initialization)"""
        if hasattr(self, '_enum_lookup'):
            return

        self._enum_lookup = {}

        # Build lookup from typesenum table
        # typesenum is organized as: {'enumType/file.yaml': [list of enum entries]}
        # Each enum entry has 'enumName' and 'value' fields
        if 'typesenum' in self.data:
            for enum_type_key, enum_list in self.data['typesenum'].items():
                if isinstance(enum_list, list):
                    for enum_entry in enum_list:
                        if isinstance(enum_entry, dict):
                            enum_name = enum_entry.get('enumName')
                            enum_value = enum_entry.get('value')
                            context = enum_entry.get('_context', '')

                            if enum_name and context and enum_value is not None:
                                qual_enum_name = f"{enum_name}/{context}"
                                self._enum_lookup[qual_enum_name] = enum_value

    def getConst(self, value, require_int=False, context_msg=None):
        try:
            ret = int(value)
        except (ValueError, TypeError):
            ret = None

            # Try float literal
            try:
                ret = float(value)
            except (ValueError, TypeError):
                pass

            # Look up in constants table using qualified key
            if ret is None and 'constants' in self.data and value in self.data['constants']:
                const_data = self.data['constants'][value]
                if isinstance(const_data, dict):
                    ret = const_data.get('value', None)

            # If not found in constants, look up in enum lookup dictionary
            if ret is None:
                self._build_enum_lookup()
                ret = self._enum_lookup.get(value, None)

            if ret is None:
                printError(f"Unknown constant '{value}'")
                exit(warningAndErrorReport())

        if require_int and isinstance(ret, float):
            msg = f"Constant '{value}' resolves to floating-point value ({ret})"
            if context_msg:
                msg += f", but {context_msg} requires an integer"
            printError(msg)
            exit(warningAndErrorReport())

        return ret

    def getRegisterAddressRows(self):
        """Every register row, with countValue for the firmware address header."""
        return [dict(row, countValue=self.registerArrayValue(row, 'count'))
                for row in self.data['registers'].values()]

    @staticmethod
    def baseAddrDefine(instance):
        """The firmware header define of an instance's base address."""
        return f"BASE_ADDR_{instance.upper()}"

    @staticmethod
    def regAddrDefine(block, name):
        """The firmware header define of a register's or memory's offset in
        its block, or of a register array's _STRIDE or _COUNT."""
        return f"REG_{block.upper()}_{name.upper()}"

    def getRegSpecView(self):
        """The firmware-visible registers and memories of the design and the
        windows that hold them, for the register specification, from the
        address map and layouts projectCreate stores (calcRegisterSpec). A
        register or memory carries one layout per distinct result over its
        block's windows, with the instances that have it, and each field its
        share of the register's defaultValue. Every row keeps declaration
        order.
        """
        spec = self.config.getConfig('REGISTERSPEC')
        if spec is None:
            printError(f"Project '{self.config.getConfig('PROJECTNAME')}' has no topInstance (a definitions-only "
                       f"project), so it has no design tree and no address map.")
            exit(warningAndErrorReport())
        top = self.data['instances'][spec['top']]
        windows = [dict(w, block=self.data['blocks'][w['blockKey']]['block'],
                        baseDefines=[self.baseAddrDefine(name) for name in w['headerPath']])
                   for w in spec['windows']]

        def fieldRow(field, reset):
            typeRow = self.data['types'][field['typeKey']] if field['typeKey'] else None
            return {'name': field['name'], 'base': field['base'], 'index': field['index'], 'msb': field['msb'],
                    'lsb': field['lsb'], 'width': field['width'], 'reserved': field['reserved'],
                    'desc': field['desc'] or (typeRow['desc'] if typeRow else ''),
                    'type': typeRow['type'] if typeRow else '',
                    'enum': [{'name': item['enumName'], 'value': item['value'], 'desc': item['desc']}
                             for item in (typeRow['enum'] if typeRow else None) or []],
                    'reset': (reset >> field['lsb']) & ((1 << field['width']) - 1)}

        def layouts(blockWindows, objKey, reset):
            # One entry per distinct resolved layout, with the instances at it
            # in window order.
            found = dict()
            for w in blockWindows:
                obj = w['objects'][objKey]
                signature = (obj['width'], obj['depth'], tuple((f['name'], f['msb'], f['lsb']) for f in obj['fields']))
                entry = found.setdefault(signature, {
                    'width': obj['width'], 'depth': obj['depth'], 'reset': reset & ((1 << obj['width']) - 1),
                    'fields': [fieldRow(f, reset) for f in obj['fields']], 'instances': []})
                entry['instances'].append({'instance': w['instance'], 'path': w['path'], 'values': w['values']})
            return list(found.values())

        blocks = list()
        for blockKey, blockRow in self.data['blocks'].items():
            # A block outside this build's design tree has no window.
            blockWindows = [w for w in windows if w['blockKey'] == blockKey]
            if not blockWindows:
                continue
            registers = list()
            for key, row in self.data['registers'].items():
                if row['blockKey'] != blockKey:
                    continue
                reset = self.getConst(row['defaultValue'], require_int=True, context_msg="a register defaultValue")
                registers.append({
                    'name': row['register'], 'regType': row['regType'], 'accessType': row['accessType'],
                    'desc': row['desc'],
                    'define': self.regAddrDefine(blockRow['block'], row['register']),
                    'strideDefine': self.regAddrDefine(blockRow['block'], row['register'] + '_STRIDE'),
                    'offset': int(row['offset']), 'decodeSize': int(row['decodeSize']), 'stride': int(row['stride']),
                    'count': self.registerArrayValue(row, 'count'), 'countName': row['count'],
                    'structure': self.data['structures'][row['structureKey']]['structure'],
                    'isParameterizable': bool(row['isParameterizable']), 'depthName': row['wordLines'],
                    'layouts': layouts(blockWindows, key, reset),
                })
            memories = list()
            for key, row in self.data['memories'].items():
                if row['blockKey'] != blockKey or not row['regAccess']:
                    continue
                struct = self.data['structures'][row['structureKey']]
                memories.append({
                    'name': row['memory'], 'access': row['regAccess'], 'desc': row['desc'],
                    'define': self.regAddrDefine(blockRow['block'], row['memory']),
                    'offset': int(row['offset']), 'size': int(row['decodeSize']),
                    'rowBytes': memoryRowBytes(struct), 'structure': struct['structure'], 'depthName': row['wordLines'],
                    'isParameterizable': bool(row['isParameterizable']),
                    'layouts': layouts(blockWindows, key, 0),
                })
            blocks.append({'blockKey': blockKey, 'block': blockRow['block'], 'desc': blockRow['desc'],
                           'context': blockRow['_context'], 'registers': registers, 'memories': memories,
                           'windows': blockWindows})

        return {'project': self.config.getConfig('PROJECTNAME'),
                'top': {'instance': top['instance'], 'block': top['instanceType'],
                        'desc': self.data['blocks'][top['instanceTypeKey']]['desc']},
                'baseDefinePattern': self.baseAddrDefine('<instance>'),
                'windows': windows, 'blocks': blocks}

    def registerArrayValue(self, row, field):
        """The integer a register's count or a registerConnections row's index
        resolves to, or None when the row leaves the field out."""
        if row[field] == '':
            return None
        return self.getConst(row[field + 'Key'] or row[field], require_int=True)

    def resolveTypeWidth(self, typeInfo):
        """Resolve type width to integer from whichever width field is present.

        Handles width, widthLog2, widthLog2minus1, and isSigned adjustment.
        Uses getConst for resolution (projectOpen context).
        Schema validation guarantees all width fields exist in typeInfo.
        """
        isSigned = typeInfo['isSigned']
        mode, key = getTypeWidthContext(typeInfo)
        rawValue = self.getConst(key, require_int=True, context_msg="type width") if key else typeInfo[mode]
        n = int(rawValue)

        if mode == 'widthLog2':
            width = n.bit_length()
            if isSigned:
                width += 1
        elif mode == 'widthLog2minus1':
            width = int(n - 1).bit_length()
            if isSigned:
                width += 1
        else:
            width = n
        return width

    def storageBucket(self, bitwidth):
        """Select the platform container a value of this resolved bit width occupies.

        Returns (storageBits, wordCount): the container's own width in bits and how
        many of them the value needs. Ordered by ascending maxSize so the smallest
        container that holds the value wins; the final bucket spills into an array
        of 64-bit words. This is the neutral half of the per-language
        dataTypeMapping tables the generators hand to getContextData, which differ
        from it only in how they spell the selected container.
        """
        for bucket in storageBuckets:
            if bitwidth <= bucket['maxSize']:
                arrayElementSize = bucket['arrayElementSize']
                if arrayElementSize:
                    wordCount = bitwidth // arrayElementSize + (bitwidth % arrayElementSize > 0)
                else:
                    wordCount = 1
                return bucket['storageBits'], wordCount
        printError(f"No storage bucket holds a {bitwidth} bit value.")
        exit(warningAndErrorReport())

    def typeStorage(self, typeInfo):
        """Neutral description of the storage an emitted member of this type occupies.

        Returns ('int', storageBits, isSigned, wordCount). Mirrors the four arms of
        templates/systemc/includes.py::includeTypes: a parameterizable type is a
        container sized from its DECLARED maxBitwidth (never a variant's resolved
        width), and a word-array container is always unsigned because only the
        element type carries a sign; a non-parameterizable type is bucketed from its
        resolved width and keeps its declared signedness. Type names are not part of
        storage, so two distinct typedefs of the same container compare equal.
        """
        if typeInfo['isParameterizable']:
            maxBitwidth = typeInfo['maxBitwidth']
            if maxBitwidth <= 64:
                return ('int', 64, bool(typeInfo['isSigned']), 1)
            return ('int', 64, False, maxBitwidth // 64 + (maxBitwidth % 64 > 0))
        storageBits, wordCount = self.storageBucket(self.resolveTypeWidth(typeInfo))
        return ('int', storageBits, bool(typeInfo['isSigned']), wordCount)

    def structureStorageSignature(self, structureKey):
        """Nesting-respecting description of a structure's emitted member storage.

        Two structures whose signatures compare equal have declaration-identical
        emitted definitions - equal member count at every nesting level, positionally
        corresponding members over identical storage including signedness, and equal
        array extents - so a value of one may be copied directly onto the other.
        Members are taken positionally; names are never compared. Nested structures
        recurse rather than flatten, because a nested structure's trailing padding
        survives as part of a member and is elided where the same fields are inlined.

        Returns None when a member's storage is not statically decidable, which makes
        every comparison against it refuse the pair and fall back to pack/unpack.
        """
        members = []
        for variable, varData in self.data['structures'][structureKey]['vars'].items():
            if varData['generator'] == 'datapath':
                # A datapath member is emitted as a uint8_t* backdoor rather than
                # as its declared type, so the declared storage does not describe
                # what is emitted and no comparison against this structure holds.
                return None
            arraySizeKey = varData['arraySizeKey']
            if arraySizeKey:
                if self.data['constants'][arraySizeKey]['isParameterizable']:
                    # The emitted extent is a Config:: reference, so it is a
                    # property of the instantiation rather than the declaration.
                    return None
                extent = self.getConst(arraySizeKey, require_int=True,
                                       context_msg="a structure array extent")
            else:
                extent = int(varData['arraySize'])
            entryType = varData['entryType']
            if entryType == 'NamedStruct':
                storage = self.structureStorageSignature(varData['subStructKey'])
            elif entryType == 'Reserved':
                # A reserved field is emitted as one unsigned container of its
                # width, never as a word array.
                storageBits, _ = self.storageBucket(varData['width'])
                storage = ('int', storageBits, False, 1)
            else:
                typeInfo = self.data['types'][varData['varTypeKey']]
                if typeInfo['enum']:
                    # An enumeration's underlying type is implementation-defined,
                    # so only the same declaration is provably the same storage.
                    storage = ('enum', varData['varTypeKey'])
                else:
                    storage = self.typeStorage(typeInfo)
            if storage is None:
                return None
            members.append((extent, storage))
        return ('struct', tuple(members))
    def structureFieldSignature(self, structureKey, configSelection):
        """Field names, nesting and array extents of a structure as one
        connection end types it, for the fields copy verdict.

        Two structures whose signatures compare equal at their ends have a field
        of the same name at every position, a nested structure where the other
        has one, and equal array extents, so a generated assignFrom() can copy
        one onto the other name by name. Widths are not part of it: projectCreate
        has already rejected a junction whose positional widths differ.

        Returns None when an extent is not decidable at this end, which makes
        every comparison against it refuse the pair.
        """
        members = []
        for variable, varData in self.data['structures'][structureKey]['vars'].items():
            arraySizeKey = varData['arraySizeKey']
            extent = (self._constValueAtEnd(configSelection, arraySizeKey) if arraySizeKey
                      else int(varData['arraySize']))
            if extent is None:
                return None
            if varData['entryType'] == 'NamedStruct':
                nested = self.structureFieldSignature(varData['subStructKey'], configSelection)
                if nested is None:
                    return None
                members.append((variable, extent, nested))
            else:
                members.append((variable, extent, None))
        return tuple(members)

    def _constValueAtEnd(self, configSelection, constantKey):
        # A constant's value where one connection end types it: a fixed
        # constant's own value, a root parameter's through _paramValueAtEnd, a
        # derived one evaluated over those. None when a root parameter is still
        # generic there (a container-sourced token).
        row = self.data['constants'][constantKey]
        if not row['isParameterizable']:
            return self.getConst(constantKey, require_int=True, context_msg="a structure array extent")
        if not row['evalCanonical']:
            value = self._paramValueAtEnd(configSelection, constantKey)
            return None if isinstance(value, tuple) else value
        node = evalExpr.parse(row['evalCanonical'], qualify=None)
        values = {key: self._constValueAtEnd(configSelection, key) for key in evalExpr.symbolKeys(node)}
        if None in values.values():
            return None
        return evalExpr.evaluate(node, values.__getitem__)

    def structureHasDatapath(self, structureKey):
        """A structure carries a datapath field, directly or in a nested
        structure, and so a uint8_t* backdoor in place of payload bits."""
        for varData in self.data['structures'][structureKey]['vars'].values():
            if varData['generator'] == 'datapath':
                return True
            if varData['entryType'] == 'NamedStruct' and self.structureHasDatapath(varData['subStructKey']):
                return True
        return False
    def datatypeRef(self, kind, key):
        """Dereference a `typeStruct` field's stored (kind, key) pair.

        `kind` is 'types' or 'structures', the value processSimple stored in
        a schema field's `<field>Kind` column. `key` is that field's
        `<field>Key` column, the qualified 'name/context' string.

        Returns a dict:
          kind              - as passed in
          name              - the type/structure's storage key value
          key               - the qualified key, unchanged
          context           - row['_context'], the file that declares it
          isParameterizable - the row's isParameterizable column
          width             - the resolved bit width; only a plain int when
                              isParameterizable is False
          row               - the underlying types/structures row

        This is the one sanctioned way a consumer dereferences a typeStruct
        field; do not read self.data['types']/self.data['structures']
        directly for one.
        """
        row = self.data[kind][key]
        storageField = self.schema.data['key'][kind]
        # A structures row's 'width' column is always the resolved integer
        # (structWidth sums resolved field widths). A types row's 'width'
        # column instead holds whatever the author wrote there verbatim - a
        # named constant, or empty when widthLog2/widthLog2minus1 was used
        # instead - so it is resolved here the same way any other type width
        # is resolved (resolveTypeWidth), not read as a stored column.
        width = row['width'] if kind == 'structures' else self.resolveTypeWidth(row)
        return {
            'kind': kind,
            'name': row[storageField],
            'key': key,
            'context': row['_context'],
            'isParameterizable': row['isParameterizable'],
            'width': width,
            'row': row,
        }

    # based on a block get the sub hier tree
    def getSubHier(self, topBlock):
        startBlock = self.getQualBlock(topBlock)
        ret = dict()
        nextLoop = dict()
        ret[startBlock] = 0
        nextLoop[startBlock] = self.hierKey[startBlock]
        while nextLoop:
            todo = nextLoop
            nextLoop = dict()
            for block,instances in todo.items():
                for instance, instanceValue in instances.items():
                    if instanceValue['instanceTypeKey'] not in ret:
                        nextLoop[instanceValue['instanceTypeKey']] = self.hierKey[instanceValue['instanceTypeKey']]
                        ret[instanceValue['instanceTypeKey']] = 0

        #for block in
        return ret

    # based on the list of contexts provided generate easy accessable structure for jinja
    # dataTypeMapping is a list ordered by maxSize which is used to map into platform specific types
    # each list entry should be a dict having the following required and optional keys
    #          'maxSize' : required - field indicating the largest bit width supported
    #             'type' : required - platform specific type string eg bool
    #            'array' : optional - if bitwidth needs to be in an array eg pc largest size = 64 bit so an array is used intead
    # 'arrayElementSize' : optional - if array is used, how many bits per array
    def resolveContextKey(self, name):
        # A context name on a GENERATED_CODE_PARAM line is the canonical
        # yamlContext key, and also indexes includeName and contextOwningProject
        # (a superset: it also holds project-scoped bucket keys, which never come
        # out of here). newModule/migration stamp --context with the canonical
        # key, so an exact match always succeeds and no basename/build-root
        # reconciliation is needed; owner comes from --project via
        # resolveFileOwner, not from here.
        if name in self.yamlContext:
            return name
        printError("The context specified in GENERATED_CODE_PARAM: {} is not a known context.\n"
            "A generated file stamped before --project names its context relative to the build root\n"
            "that scaffolded it, which this build root cannot resolve. Run `make migrate` to re-stamp\n"
            "the existing artifacts with --project and the canonical context key.\n"
            "Possible valid contexts are: {}".format(name, list(self.yamlContext.keys())))
        exit(warningAndErrorReport())

    def getContextData(self, contexts, dataTypeMapping):
        ret = dict()
        enums = dict()
        ret['includeContext'] = dict()
        ret['compileContexts'] = self.compileContexts
        includes = self.config.getConfig('INCLUDEFILES')
        ret['includeFiles'] = includes
        # Canonicalize each context name (as it may appear on a
        # GENERATED_CODE_PARAM line) to its yamlContext key before use.
        for i, context in enumerate(contexts):
            contexts[i] = self.resolveContextKey(context)
        for context in contexts:
            for k in self.yamlContext[context]:
                ret['includeContext'][k] = 0
        objects = ['constants', 'types', 'structures', 'encoders']
        for object in objects:
            ret[object] = OrderedDict()
            for key, value in self.data[object].items():
                if value['_context'] in contexts:
                    if object=='structures':
                        ret[object][key] = value
                    if object=='constants':
                        ret[object][key] = value
                        safeValue = self.getConst(value["value"])
                        declaredType = value['valueType']
                        loc = f"{value['_context']}:{value['lc'].line + 1}" if 'lc' in value else value.get('_context', '?')

                        if declaredType == 'real':
                            if isinstance(safeValue, int):
                                safeValue = float(safeValue)
                                ret[object][key]['value'] = safeValue
                            elif not isinstance(safeValue, float):
                                printError(f"In {loc}, constant '{key}': valueType is 'real' but value is not numeric")
                                exit(warningAndErrorReport())
                        elif declaredType in ('int', 'uint'):
                            if isinstance(safeValue, float):
                                printError(f"In {loc}, constant '{key}': valueType is '{declaredType}' but eval produced a float ({safeValue}). "
                                           f"Use // for integer division, or set valueType: real")
                                exit(warningAndErrorReport())
                            if not isinstance(safeValue, int):
                                printError(f"In {loc}, constant '{key}': valueType is '{declaredType}' but value is not an integer")
                                exit(warningAndErrorReport())
                            if declaredType == 'uint' and safeValue < 0:
                                printError(f"In {loc}, constant '{key}': valueType is 'uint' but value is negative ({safeValue}). "
                                           f"Use valueType: int for signed constants")
                                exit(warningAndErrorReport())
                        ret[object][key]['valueType'] = declaredType
                    if object=='types':
                        if value['enum']:
                            enums[key] = value
                            enums[key]['descSpaces'] = max(0, 20-len(value['type']))
                            enums[key]['realwidth'] = self.resolveTypeWidth(value)
                            for myEnum in value['enum']:
                                enumLen = len(myEnum['enumName'])+len(str(myEnum['value']))
                                myEnum['descSpaces'] = max(0, 20-enumLen)
                        else:
                            ret[object][key] = value
                            bitwidth = self.resolveTypeWidth(value)
                            isSigned = value['isSigned']
                            # loop through ordered list
                            thisType = None
                            typeArraySize = 1
                            for myType in dataTypeMapping:
                                if bitwidth <= myType['maxSize']:
                                    arrayElementSize = myType.get('arrayElementSize', 0)
                                    if arrayElementSize > 0:
                                        # round up to the nearest multiple using integer div, plus one if there is a modulo non zero
                                        typeArraySize = bitwidth // arrayElementSize + (bitwidth % arrayElementSize > 0)
                                    # Select signed or unsigned type based on isSigned flag
                                    thisType = myType['signedType'] if isSigned else myType['unsignedType']
                                    #if we found something terminate the list as we want the smallest type
                                    break
                            if thisType is None:
                                printError(f"Unknown Bitwidth for {key}")
                                exit(warningAndErrorReport())
                            ret[object][key]['platformDataType'] = thisType
                            ret[object][key]['typeArraySize'] = typeArraySize
                            ret[object][key]['realwidth'] = bitwidth
                    if object=='encoders':
                        ret[object][key] = value
                        bits = int(value["totalBits"])
                        for itemKey, itemVal in value['items'].items():
                            if itemVal["numBitsKey"] !="":
                                entryBits = self.getConst(itemVal["numBitsKey"])
                            else:
                                entryBits = int(itemVal["numBits"])
                            encodingMask = ((1 << bits) - 1) ^ ((1 << entryBits) - 1)
                            itemVal['numBitsInt'] = entryBits
                            itemVal['encodingMask'] = encodingMask


        ret['enums'] = enums
        ret['context'] = context
        # Language-neutral identity of the context being rendered. Emitters apply
        # their own spelling: SystemC module/namespace names come from
        # `contextModuleIdentity` (the project-owned C++ linkage identity), the SV
        # package name comes from `includeName` (the raw include stem), while the
        # legacy default-Config struct name and the structure-test class name come
        # from `contextStem` (the context file basename), preserving their
        # existing file-basename source.
        ret['contextModuleIdentity'] = self.contextModuleIdentity[context]
        ret['contextStem'] = os.path.splitext(os.path.basename(context))[0]
        # RTL directory per compile-closure context, relative to rtl.f. A
        # context another project owns resolves under that project's rtl
        # segment.
        ret['contextRtlDir'] = self.contextRtlDir
        ret['rtlOutputContexts'] = self.rtlOutputContexts
        # True when a type reachable from this context derives its width from a
        # log2, which makes the generated width expressions call clog2(). The
        # SystemC emitters use it to decide whether the artifact needs
        # bitTwiddling.h. Scoped to the accessible contexts, not just the rendered
        # one, because an emitted expression may name an included context's type.
        ret['usesClog2'] = any(value['_context'] in ret['includeContext']
                               and (value['widthLog2'] != '' or value['widthLog2minus1'] != '')
                               for value in self.data['types'].values())
        ret['sampleConfigConstants'] = self._sampleConfigConstants(ret['constants'], ret['structures'])
        return ret

    def _sampleConfigConstants(self, ownConstants, structures):
        """The root parameters a sample Config for this context needs: its own
        parameterizable base constants plus every root parameter its structures
        depend on. Eval-derived constants are left out because the struct
        templates read only root knobs through Config; the block Base class
        computes derived values."""
        constants = self.data['constants']
        merged = {key: row for key, row in ownConstants.items()
                  if row['isParameterizable'] and not row['evalCanonical']}
        for structKey in structures:
            for key in self.structureParamDeps[structKey]:
                merged.setdefault(key, constants[key])
        return merged

    def paramTemplateArgs(self, declKind, declKey):
        """Ordered template value-parameter list for a value-keyed structure or
        type: one constant row per root parameter in its dependency set."""
        deps = self.structureParamDeps[declKey] if declKind == 'structure' else self.typeParamDeps[declKey]
        constants = self.data['constants']
        return [constants[key] for key in deps]

    def _rtlOutputContexts(self):
        # Only a package or a block's RTL lands in a context's RTL directory.
        packages = self.config.getConfig('INCLUDEFILES').get('package_sv', dict())
        owners = {v['_context'] for v in self.data['blocks'].values()}
        return {c for c in self.compileContexts if c in packages or c in owners}

    def _contextRtlDirs(self, contexts):
        # Directory of each context's generated RTL, relative to the root
        # rtl.f. Functional layouts mirror the yaml subdir inside the owning
        # project's rtl segment; hierarchical layouts resolve rtl.f and each
        # package through expandNewModulePath against their node dirs. rtl.f
        # follows this build's fileMap, each package its owner's.
        rootName = self.config.getConfig('PROJECTNAME')
        rootLayout = self.projectLayout[rootName]
        fileMap = rootLayout['fileMap']
        rtlSegKey = fileMap['package']['basePath']
        # A project without an rtl segment emits no rtl.f, so nothing consumes
        # this map; return empty rather than fabricating a directory.
        if rtlSegKey not in rootLayout['segments']:
            return dict()
        rootYaml = rootLayout['yaml']
        ret = dict()
        if rootLayout['mode'] == 'hierarchical':
            topContext = self.config.getConfig('TOPCONTEXT')
            if topContext is None:
                # A definitions-only project (no topInstance) emits no rtl.f, so
                # this map has no consumer; the functional branch tolerates the
                # same case by never anchoring on a topInstance.
                return dict()
            rtlDotFdir = os.path.dirname(artifactPaths.expandNewModulePath(
                fileMap['rtlDotF'], self.contextNodeDir[topContext], '', '',
                rootLayout, missingDirOk=True))
            for context in contexts:
                ownerLayout = self.projectLayout[self.contextOwningProject[context]]
                includeName = self.includeName[context]
                pkgDir = os.path.dirname(artifactPaths.expandNewModulePath(
                    ownerLayout['fileMap']['package'], self.contextNodeDir[context], includeName,
                    includeName, ownerLayout, missingDirOk=True))
                ret[context] = os.path.relpath(pkgDir, rtlDotFdir)
            return ret
        rtlDotFdir = rootLayout['segments'][rtlSegKey]['path']
        for context in contexts:
            owner = self.contextOwningProject[context]
            ownerLayout = self.projectLayout[owner]
            absYaml = os.path.normpath(os.path.join(rootYaml, context))
            subdir = os.path.dirname(os.path.relpath(absYaml, ownerLayout['yaml']))
            ownerSegKey = ownerLayout['fileMap']['package']['basePath']
            absRtlDir = os.path.normpath(
                os.path.join(ownerLayout['segments'][ownerSegKey]['path'], subdir))
            ret[context] = os.path.relpath(absRtlDir, rtlDotFdir)
        return ret

    # do some preproccessing to assemble subset of data easily accessed by templates
    # from perspective of qualBlock
    # subBlocks will be referenced if in the set of instances
    # this would be easier in SQL..
    def getBlockData(self, qualBlock, trimRegLeafInstance=False, excludeInstances=set()):
        blockDataSet = {'connections','memoryConnections', 'registerConnections', 'connectionMaps', 'connectionPorts', 'memoryPorts',
                        'registerPorts', 'connectionMapPorts', 'ports', 'connectDouble', 'connectSingle', 'subBlocks', 'includeContext',
                        'classIncludeContext',
                        'containerTypedChildModules',
                        'addressDecode', 'standaloneVariants', 'standaloneVariantConfigs', 'foreignVariants', 'interfaceTypes', 'prunedConnections', 'interface_defs', 'interface_type_mappings'}
        ret = dict()
        # create some of the simple returns
        ret['includeFiles'] = self.config.getConfig('INCLUDEFILES')
        ret['qualBlock'] = qualBlock
        ret['blockInfo'] = self.data['blocks'][qualBlock]
        # Tandem status-compare policy by port name, for the ports that set one
        ret['tandemStatusPolicy'] = self.tandemStatusPolicy.get(qualBlock, dict())
        ret['temp'] = dict()
        ret['temp']['structs'] = dict()
        ret['temp']['typeContexts'] = dict()
        ret['temp']['consts'] = dict()
        ret['temp']['registerInterfaceTypes'] = dict()
        # Variant LABELS this block's instances select. A label alone names no
        # value: one label can be bound at different values by different
        # declaring projects, so value consumers select a descriptor instead.
        ret['variants'] = set()
        # C++ Config module names this block's instances import.
        ret['configModules'] = set()
        for k in blockDataSet:
            ret[k] = dict()
        ret['addressDecode']['hasDecoder'] = False
        # assemble the instance information. This is the instances of the qualBlock and any contained instances
        self.getBDInstances(qualBlock, ret, trimRegLeafInstance, excludeInstances)
        # get all the register and memory information
        self.getBDRegistersMemories(qualBlock, ret)
        # getBDUvm models the block's own register rows, which the register
        # connections below clear from ret['registers'].
        ret['temp']['blockRegisters'] = ret['registers']
        # based on memories and registers, do we need address decoding etc
        self.getBDAddressDecode(ret)
        # address bus info
        self.getBDAddressBus(ret)
        self.getBDTandemRegisterReads(ret)
        # memory connections
        self.getBDMemoryConnections(ret)
        # register connections
        if ret['enableRegConnections']:
            self.getBDRegisterConnections(ret)
            if not ret['blockInfo']['isRegHandler']:
                ret['registers'] = dict()
        # connection maps
        self.getBDConnectionMaps(ret)
        # regular connections
        self.getBDConnections(ret, allowSingleEnded=(len(excludeInstances)!=0))
        # annotate cross-interface binds in the language-agnostic view
        self.getBDCrossInterfaceBinds(ret)
        # pre-resolve per-channel Config override for SystemC channel
        # typing so template utilities do not perform cross-block lookups
        self.getBDChannelConfigOverrides(ret)
        # build final connection info
        self.getBDConnectionsFinal(ret)
        # Zero-instance exported / library leaf: no design connection sourced the
        # boundary ports, so synthesise them from the block's declared `ports:`
        # before port dedup / includes / interface-def collection run.
        if not ret['instances'] and self.data['blocks'][qualBlock].get('ports'):
            self.getBDDefinitionPorts(ret, qualBlock)
        # the block's clock and reset domains. Resolved before getBDPorts so each
        # boundary port can be annotated with the block clock it lies in.
        self.getBDClocksResets(ret)
        self.getBDBusClockReset(ret)
        ret['localNets'] = self.getBDLocalNets(qualBlock)
        # deduplicate the ports
        self.getBDPorts(ret)
        # module-local parameterized declaration set, derived and persisted by
        # projectCreate.deriveParameterizedDeclSets(). Resolved before getBDIncludes
        # so the include computation can pull in contexts transitively referenced
        # by the emitted decl set.
        self.getBDParameterizedDecls(ret)
        # Before getBDIncludes, which imports the context of each count constant.
        self.getBDTimeouts(ret)
        # figure out includes
        self.getBDIncludes(ret)
        # collect interface definitions for all interface types used in the block
        self.getBDInterfaceDefs(ret)
        # Tandem ports whose tee is a module the wrapper builds, not a thread: the external_reg ports
        self.getBDTandemModuleTees(ret)
        # which generated channels ignore setTimed
        self.getBDEffectiveBackpressure(ret)
        self.getBDConfigInfo(ret)
        # Surface the router block's authored addressBlock row on the view.
        self.getBDAddressBlockView(ret)
        # Verilated SV wrapper design-unit names, single-sourced from the fileMap.
        self.getBDSvWrapperNames(ret)
        self.getBDUvm(ret)
        ret.pop('temp') # remove temp data

        return ret

    def _socketRawInterfaceType(self, port_data):
        # Connection ports store the qualified interfaceKey on the merged
        # `connection` dict (and often also at the top level). Declared /
        # register ports may only have one of those, or a raw interfaceType.
        conn = port_data.get('connection') or {}
        interface_key = conn.get('interfaceKey') or port_data.get('interfaceKey') or ''
        if interface_key:
            iface = self.data.get('interfaces', {}).get(interface_key)
            if iface:
                return iface.get('interfaceType')
        return port_data.get('interfaceType') or conn.get('interfaceType')

    def _socketCanonicalInterfaceType(self, port_data, block_data):
        raw = self._socketRawInterfaceType(port_data)
        if not raw:
            return None
        mappings = block_data.get('interface_type_mappings') or {}
        return mappings.get(raw, raw)

    def getSocketCatalogView(self, qualBlock, block_data=None):
        # Per-block socket catalog. A connection is named per shell instance:
        # the instance path followed by the row's nameSuffix (`.{port}`), or by
        # observeSuffix (`.{port}_obs`) where the helper pushes observe
        # traffic. listenSuffixes lists the drive suffixes, then the observe
        # ones. pysocket_sync is not a YAML port; syncNames carries it when any
        # helper row has lockstep: true. cycleDecl marks a drive row whose
        # port_socket() moves beats one at a time (axi_read, axi_write), which
        # the shell declares in end_of_elaboration(), as the channel asserts.
        if block_data is None:
            block_data = self.getBlockData(qualBlock)
        block_name = block_data['blockName']
        ports = []
        uses_lockstep = False
        for source_type in block_data.get('ports') or {}:
            for port, port_data in (block_data['ports'][source_type] or {}).items():
                interface_type = self._socketCanonicalInterfaceType(port_data, block_data)
                direction = port_data.get('direction') or 'src'
                helper = None
                if interface_type:
                    socket_rows = block_data['interface_defs'][interface_type].get('socket')
                    if socket_rows:
                        helper = socket_rows.get(direction)
                name_suffix = f'.{port}'
                observe_suffix = f'{name_suffix}_obs' if helper and helper['observe'] else None
                if helper and helper['lockstep']:
                    uses_lockstep = True
                ports.append({
                    'port': port,
                    'nameSuffix': name_suffix,
                    'interfaceType': interface_type,
                    'direction': direction,
                    'role': helper['kind'] if helper else None,
                    'hasPortSocket': helper is not None,
                    'observeSuffix': observe_suffix,
                    'block': block_name,
                    'sourceType': source_type,
                    # The interfaces whose port_socket_declare() exists; a schema field
                    # on the interface definition would be the clean source.
                    'cycleDecl': helper is not None and helper['kind'] != 'observe'
                                 and interface_type in ('axi_read', 'axi_write'),
                })
        listen_suffixes = [row['nameSuffix'] for row in ports if row['role'] == 'drive']
        listen_suffixes.extend(row['observeSuffix'] for row in ports if row['observeSuffix'])
        sync_names = ['pysocket_sync'] if uses_lockstep else []
        return {
            'block': block_name,
            'qualBlock': qualBlock,
            'ports': ports,
            'listenSuffixes': listen_suffixes,
            'syncNames': sync_names,
            'usesLockstep': uses_lockstep,
        }

    def getBDParameterizedDecls(self, ret):
        # Per-block module-local parameterized declaration set, from the
        # blockParameterizedDecls table, joined here to the types / structures
        # rows for the declaration bodies. A block with no parameterized decls is a
        # legitimate optional relationship, so an absent key reads as none.
        # Emission order is the persisted orderIndex (types/sub-structures
        # before the structures that use them) for emitters that declare
        # these module-local.
        qualBlock = ret['qualBlock']
        decls = list()
        blockUsesClog2 = False
        for row in self.data['blockParameterizedDecls'].get(qualBlock, []):
            declKey = row['declKey']
            if row['declKind'] == 'type':
                body = self.data['types'][declKey]
            elif row['declKind'] == 'structure':
                body = self.data['structures'][declKey]
            else:  # constant: eval-derived parameterizable constant (module-local localparam)
                body = self.data['constants'][declKey]
                blockUsesClog2 = blockUsesClog2 or bool(row['usesClog2'])
            decls.append({'declKind': row['declKind'], 'declKey': declKey, 'body': body})
        ret['parameterizedDecls'] = decls
        ret['blockUsesClog2'] = blockUsesClog2

    def getBDClocksResets(self, ret):
        # The block's declared clocks then resets, in declaration order, from
        # the blockClocksResets table. A block declaring clocks: {} has no row
        # and no register-bus role.
        ret['clocks'] = list()
        ret['resets'] = list()
        ret['defaultClock'] = None
        ret['defaultReset'] = None
        ret['registerClock'] = None
        ret['registerReset'] = None
        ret['registerBusPort'] = None
        ret['busClockPort'] = None
        ret['busResetPort'] = None
        for row in self.data['blockClocksResets'].get(ret['qualBlock'], []):
            # The register-bus fields are block-level, repeated on every row.
            ret['registerClock'] = row['registerClock']
            ret['registerReset'] = row['registerReset']
            ret['registerBusPort'] = row['registerBusPort']
            ret['busClockPort'] = row['busClockPort']
            ret['busResetPort'] = row['busResetPort']
            if row['kind'] == 'clock':
                # period/timeUnit are the resolved standalone values.
                entry = {'clock': row['itemKey'], 'desc': row['desc'],
                         'direction': row['direction'], 'default': bool(row['isDefault']),
                         'period': row['period'], 'timeUnit': row['timeUnit'],
                         'selectedReset': row['selectedReset']}
                ret['clocks'].append(entry)
                if entry['default']:
                    ret['defaultClock'] = entry['clock']
                    ret['defaultReset'] = entry['selectedReset']
            else:
                # An asynchronous reset belongs to no clock, so it counts
                # its release cycles on the block default clock.
                ret['resets'].append({'reset': row['itemKey'], 'desc': row['desc'],
                                      'direction': row['direction'],
                                      'default': bool(row['isDefault']),
                                      'clock': row['clock'] or ret['defaultClock'],
                                      'async': bool(row['async']),
                                      'releaseCycles': row['releaseCycles']})
        # The clocks and resets the co-simulation wrapper declares and drives.
        # A block with no clock gets the default testbench clock and reset of
        # its own project, which only its BFMs sample.
        if ret['clocks']:
            ret['wrapperClocks'] = ret['clocks']
            ret['wrapperResets'] = ret['resets']
        else:
            owner = self.contextOwningProject[ret['blockInfo']['_context']]
            clockRow = next(row for row in self.data['clocks'].values()
                            if row['_context'] == owner and row['default'])
            resetRow = next(row for row in self.data['resets'].values()
                            if row['_context'] == owner and row['default'])
            ret['wrapperClocks'] = [{'clock': clockRow['clock'], 'direction': 'input',
                                     'period': clockRow['period'], 'timeUnit': clockRow['timeUnit']}]
            ret['wrapperResets'] = [{'reset': resetRow['reset'], 'direction': 'input',
                                     'clock': clockRow['clock'],
                                     'releaseCycles': resetRow['releaseCycles']}]

    def getBDBusClockReset(self, ret):
        # Called for every block. busClock is the block's register-bus
        # clock, None for a block with no register-bus role.
        ret['busClock'] = ret['registerClock']

    def getBDInstanceClockResetBinds(self, instanceKey):
        # The clock and reset binds a container emits for one child instance,
        # from the instanceClockResetBinds table. 'port' is the child module's
        # own port name and 'signal' is the container's signal for the same
        # clock or reset; the two differ whenever the child's project and the
        # container's project name that domain differently, or the container
        # declares nothing of that name and its own default drives the port
        # instead. An instance with no binds is a legitimate optional
        # relationship, so an absent key reads as none. Read in the persisted
        # order - the CHILD's canonical order, clocks then resets - so the bind
        # list reads position for position against the child's port list.
        return [{'port': row['childPort'], 'signal': row['parentSignal']}
                for row in self.data['instanceClockResetBinds'].get(instanceKey, [])]

    def getBDMemoryClock(self, memoryBlockKey):
        # The clock of the memory's block-side port, from the memoryClocks
        # table. It is always one the owning block declares, so the emitted
        # bind names a port of the module the memory sits in.
        return self.data['memoryClocks'][memoryBlockKey][0]['clock']

    def getBDLocalNets(self, blockKey):
        # A container's own local nets: one internal wire per net a child
        # instance's output drives under a name the container itself does
        # not declare, in declaration order, from the containerLocalNets
        # table. A block with no local nets is a legitimate optional
        # relationship, so an absent key reads as none.
        return [{'name': row['netName']}
                for row in self.data['containerLocalNets'].get(blockKey, [])]

    def getBDSvWrapperNames(self, ret):
        # Verilated wrapper design-unit names (projectCreate.deriveSvWrapperNames),
        # plus the SC wrapper's class shape. One standalone SV top per label,
        # each scaffolded and verilated as a fixed-width model: the owner's
        # declarations under the block's name, the labels this build declares
        # of a block another project owns under this build's Config stub.
        blockName = ret['blockName']
        ownerLayout = self.projectLayout[self.contextOwningProject[ret['blockInfo']['_context']]]
        fileMap = ownerLayout['fileMap']
        names = self.svWrapperNames[ret['qualBlock']]
        bodyModule = names['bodyModule']
        variantTops = names['variantTops']
        foreignVariantTops = names['foreignVariantTops'][self.config.getConfig('PROJECTNAME')] \
            if ret['foreignVariants'] else dict()
        scWrapperFile = artifactPaths.fileStem(fileMap['vlScWrap'], blockName, ownerLayout)
        ret['svWrapper'] = {
            'bodyModule': bodyModule,
            'bodyInclude': f"{bodyModule}.{fileMap['vlSvWrapBody']['ext']['svh']}",
            'variantTops': variantTops,
            'foreignVariantTops': foreignVariantTops,
            # The SystemC Verilated wrapper class this block's VlRegistrar
            # instantiates, and the vlScWrap header that declares it.
            'scWrapperModule': f"{blockName}{SC_WRAPPER_CLASS_SUFFIX}",
            'scWrapperInclude': f"{scWrapperFile}.{fileMap['vlScWrap']['ext']['hdr']}",
            # True when the SystemC wrapper is a reusable `<DUT_T, Config>` class
            # template, one wrapper serving every concrete top selected by an
            # ordinary block variant or a parent-child registration pair.
            'scWrapperConfigTemplated': bool(
                ret['hasOwnParams'] and (
                    ret['standaloneVariants']
                    or any(childKey == ret['qualBlock']
                           and pair['verifRegistrations']
                           for (_parentKey, childKey), pair
                           in self.registrarPairs.items()))),
            # Verilated DUT class + header for each SV top. Verilator's fixed
            # V<top>[.h] output convention applied to the view-sourced top name.
            'dutClass': f'V{bodyModule}',
            'dutHeader': f'V{bodyModule}.h',
            'variantDutClasses': {v: f'V{t}' for v, t in variantTops.items()},
            'variantDutHeaders': {v: f'V{t}.h' for v, t in variantTops.items()},
            # VCS `vlogan -sc_model <top>` names the SystemC shell class and its
            # header after the SV top itself.
            'vcsDutHeader': f'{bodyModule}.h',
            'variantVcsDutHeaders': {v: f'{t}.h' for v, t in variantTops.items()},
            # Xcelium foreign-module shell: class named after the SV top, header
            # <top>_xcelium.h (a2c-owned name; Xcelium generates nothing here).
            'xceliumDutHeader': f'{bodyModule}_xcelium.h',
            'variantXceliumDutHeaders': {v: f'{t}_xcelium.h' for v, t in variantTops.items()},
            # Questa foreign-module shell: the same class name, header
            # <top>_questa.h (a2c-owned name; Questa generates nothing here).
            'questaDutHeader': f'{bodyModule}_questa.h',
            'variantQuestaDutHeaders': {v: f'{t}_questa.h' for v, t in variantTops.items()},
        }

    def getBDUvm(self, ret):
        # The UVM testbench of a hasUvm block, None for any other block: the
        # names projectCreate.deriveUvmNames gives it, with its tops keyed by
        # variant, one agent per boundary port in port order, and the register
        # model rows. Each agent class is parameterized by its interface's
        # payload parameters, by name.
        import pysrc.intf_gen_utils as intf_gen_utils
        if ret['qualBlock'] not in self.uvmNames:
            ret['uvm'] = None
            return
        tops = self.uvmNames[ret['qualBlock']]['tops']
        # A port's reset, like a clock's, is None when it is not a port of
        # the block.
        resetPorts = {row['reset'] for row in ret['resets']}
        # One a2c_clk_if per clock, released by the clock's selected reset
        # when that reset is a port of the block, else never held in reset.
        clocks = [{'clock': row['clock'], 'vif': f"{row['clock']}_vif",
                   'reset': row['selectedReset'] if row['selectedReset'] in resetPorts else None}
                  for row in ret['clocks']]
        clockVifs = {clock['clock']: clock['vif'] for clock in clocks}
        ports = list()
        for portGroup in ret['ports'].values():
            for portData in portGroup.values():
                intfData = intf_gen_utils.get_intf_data(portData['connection'], self)
                intfType = intf_gen_utils.get_intf_type(intfData['interfaceType'], ret)
                intfDef = ret['interface_defs'][intfType]
                paramBindings = self.getIntfParamBindings(intfDef, intfData['structures'])
                elastic = intfDef['timing'] == 'elastic'
                isOutput = portData['direction'] == 'src'
                maxTransferBytes = None
                if intfDef['uvmMaxTransferBytes']:
                    sizes = self.portTransferSizes[(ret['qualBlock'], portData['name'])]['bytes']
                    maxTransferBytes = {variant: sizes[variant] for variant in tops}
                ports.append({
                    'name': portData['name'],
                    'agent': f"{portData['name']}_agent",
                    'interfaceType': intfType,
                    'role': portData['direction'],
                    'clock': portData['domainClock'],
                    'clockVif': clockVifs[portData['domainClock']],
                    'reset': portData['domainReset'] if portData['domainReset'] in resetPorts else None,
                    'backpressure': portData['effectiveBackpressure'],
                    # The agent config carries a no_backpressure knob when a
                    # port may lower the default.
                    'backpressureOverridable': self.backpressureOverridable(intfDef),
                    # A DUT data output with a handshake delivers a countable
                    # number of transactions, so the env counts them.
                    'counter': f"{portData['name']}_counter"
                               if isOutput and elastic
                               and not self.isRegisterBusPort(ret['qualBlock'], portData['name']) else None,
                    # Every port's monitors feed a transaction digest.
                    'digest': f"{portData['name']}_digest",
                    'maxTransferBytes': maxTransferBytes,
                    # A DUT src port of a type with no handshake, on a block
                    # with a model: its responder's model lane waits on the
                    # port's credit pins in paired mode. validateUvmBlocks
                    # reserves the pin names under the same hasMdl rule.
                    'modelCredit': (bool(intfDef['uvmModelCredit']) and portData['direction'] == 'src'
                                    and bool(ret['blockInfo']['hasMdl'])),
                    # A DUT src port whose BFM, the model's dst BFM, keeps
                    # the model's program order across ports.
                    'writeOrder': bool(intfDef['bfmWriteOrder']) and portData['direction'] == 'src',
                    # A port that binds no ID parameter carries no ID in the
                    # design, so its agent sends every burst with ID 0.
                    'idUnbound': bool(intfDef['uvmIdParam']) and any(
                        b['isNull'] for b in paramBindings if b['structureType'] == intfDef['uvmIdParam']),
                    'paramBindings': paramBindings,
                    # Per variant, the bound payloads with their declaring
                    # packages, for package-scoped references.
                    'paramTypes': {variant: [{'param': b['structureType'],
                                              'type': self.uvmTypeRef(b['kind'], b['structureKey'], top['pkgName'])}
                                             for b in paramBindings if not b['isNull']]
                                   for variant, top in tops.items()},
                })
        internalMonitors, unmonitored = self.getUvmInternalMonitors(ret, clocks, {port['name'] for port in ports})
        names = self.uvmNames[ret['qualBlock']]
        block = ret['blockInfo']['block']
        registers, memories = self.getUvmRegisterModel(
            ret['qualBlock'], {variant: top['registerWidths'] for variant, top in tops.items()}, block)
        # The register model's bus: the block's register-bus port, whose
        # interface package ships the <type>_reg_adapter. For a register tree
        # it is the port projectCreate chose for the tree.
        registerBlocks = [{'className': names['regBlockClass'], 'registers': registers, 'memories': memories,
                           'children': [], 'a2cMap': bool(memories), 'isRoot': True}]
        busPortName = ret['registerBusPort']
        hasTree = any(top['registerTree'] for top in tops.values())
        if hasTree:
            registerBlocks = self.getUvmRegisterTree(tops, block, names['regBlockClass'])
            busPortName = names['registerTreeBusPort']
        registerBus = None
        if registers or memories or hasTree:
            (busPort,) = [port for port in ports if port['name'] == busPortName]
            registerBus = {'port': busPort['name'], 'agent': busPort['agent'],
                           'adapterClass': f"{busPort['interfaceType']}_reg_adapter"}
        # The fail test expects more transactions than the first counted
        # output delivers, so a block with none has no fail test, and no
        # rt-fire test, whose real-time checkers judge a counted output. The
        # model mismatch test injects on that port's comparator, so it also
        # needs the both DUT.
        counted = [port for port in ports if port['counter']]
        failTest = None
        rtFireTest = None
        modelMismatchTest = None
        if counted:
            failTest = {'className': names['failTestClass'], 'counter': counted[0]['counter']}
            rtFireTest = {'className': names['rtFireTestClass']}
            if 'both' in names['duts']:
                modelMismatchTest = {'className': names['modelMismatchTestClass'], 'agent': counted[0]['agent']}
        ret['uvm'] = {**names, 'ports': ports, 'clocks': clocks,
                      'agentPackages': list(dict.fromkeys(f"{port['interfaceType']}_uvm_pkg"
                                                          for port in ports + internalMonitors)),
                      'registerBlocks': registerBlocks,
                      'registerBus': registerBus,
                      'internalMonitors': internalMonitors, 'unmonitored': unmonitored,
                      'failTest': failTest, 'rtFireTest': rtFireTest, 'modelMismatchTest': modelMismatchTest}

    @staticmethod
    def backpressureOverridable(intfDef):
        """True when a port or connection of this interface type may lower the
        default backpressure, so its UVM agent config carries a
        no_backpressure knob."""
        return intfDef['timing'] == 'elastic' and intfDef['backpressure']['overridable']

    def isRegisterBusPort(self, blockKey, portName):
        """A port of an address-bus type can carry data as well as registers.
        It carries the register bus when its block is a router, every port
        of which is on the bus, or when it is the register-bus port a leaf or
        a passthrough container is given."""
        if self.data['blocks'][blockKey].get('addressBlock'):
            return True
        return any(row['registerBusPort'] == portName for row in self.data['blockClocksResets'].get(blockKey, []))

    def isRegisterBusConnection(self, connVal):
        """A connection between two children carries the register bus when
        either end is a register-bus port of its child."""
        return any(self.isRegisterBusPort(self.data['instances'][instKey]['instanceTypeKey'], port)
                   for instKey, port in ((connVal['srcKey'], connVal['srcport']),
                                         (connVal['dstKey'], connVal['dstport'])))

    def getUvmInternalMonitors(self, ret, clocks, portNames):
        """The connections between a block's children that its env watches
        with a passive agent on the RTL's own interface instance, named as
        the RTL names it. A connection is watched when its type has a UVM
        agent and it does not carry the register bus, which the register
        model covers.
        Returns the watched ones and, with a reason, the ones it cannot
        watch: a payload local to the block's module, which no package
        declares, a clock that is not one of the block's clock ports, or a
        name a boundary port already takes. A connection's clock is its
        clock:, else its source port's clock as the source instance binds it.
        """
        import pysrc.intf_gen_utils as intf_gen_utils
        monitors = list()
        unmonitored = list()
        clockVifs = {clock['clock']: clock['vif'] for clock in clocks}

        def connectionClock(connVal):
            # The block's clock a connection runs on: its clock:, else the
            # source port's own clock bound through the source instance, or
            # None when the source block has no clock.
            if connVal['clock']:
                return connVal['clock']
            childKey = self.data['instances'][connVal['srcKey']]['instanceTypeKey']
            childClock = self.portDomainClock(childKey, connVal['srcport'])
            binds = {bind['port']: bind['signal'] for bind in self.getBDInstanceClockResetBinds(connVal['srcKey'])}
            return binds.get(childClock)

        for connVal in ret['connectDouble']['connections'].values():
            intfData = intf_gen_utils.get_intf_data(connVal, self)
            intfType = intf_gen_utils.get_intf_type(intfData['interfaceType'], ret)
            intfDef = ret['interface_defs'][intfType]
            if not intfDef['uvmAgent'] or self.isRegisterBusConnection(connVal):
                continue
            name = intf_gen_utils.get_channel_name(connVal)
            paramBindings = self.getIntfParamBindings(intfDef, intfData['structures'])
            reason = None
            clock = connectionClock(connVal)
            if any(self.datatypeRef(b['kind'], b['structureKey'])['isParameterizable']
                   for b in paramBindings if not b['isNull']):
                reason = 'its payload is local to the module'
            elif clock is None:
                reason = 'its source block has no clock'
            elif clock not in clockVifs:
                reason = 'its clock is not a clock port of the block'
            elif name in portNames:
                reason = 'a boundary port has its name'
            if reason:
                unmonitored.append({'name': name, 'reason': reason})
                continue
            monitors.append({
                'name': name, 'agent': f"{name}_agent", 'interfaceType': intfType,
                'clockVif': clockVifs[clock], 'digest': f"{name}_digest",
                'paramBindings': paramBindings,
                # As on a boundary port, the agent config carries a
                # no_backpressure knob when the connection may lower the
                # default, so the monitor checks the rule the channel has.
                'backpressure': connVal['effectiveBackpressure'],
                'backpressureOverridable': self.backpressureOverridable(intfDef),
            })
        return monitors, unmonitored

    def getUvmRegisterModel(self, blockKey, widths, classPrefix):
        """A block's firmware-visible registers and memories at the
        addresses fw/<block>RegAddresses.h gives them, for the register model.

        registers: one per registers: row other than regType memory, with its
        structure's members as fields, the first declared member most
        significant. The decoder flops the padding members alignment adds
        like any other, so they are fields too. Each field carries its share
        of defaultValue as reset. memories: one per memories: row with
        regAccess, and one rw memory per regType memory register. width is
        the row's n_bits and rowBytes the decoder's stride between rows, which
        is sized for the widest variant's row. widths are keyed by testbench
        variant, and so are the rows' widths and depths. Each register's class
        is <classPrefix>_reg_<register>.

        uvm_mem takes only RW or RO, so a wo memory is RW with WO map rights,
        which UVM reports as RW when there is one map. excludeTests keeps the
        built-in memory sequences off it.
        """
        def width(section, key):
            return {variant: sum(member['width'] for member in layout[section][key]['fields'])
                    for variant, layout in widths.items()}

        def fields(key, defaultValue):
            perVariant = dict()
            for variant, layout in widths.items():
                members = layout['registers'][key]['fields']
                lsb = sum(member['width'] for member in members)
                perVariant[variant] = list()
                for member in members:
                    lsb -= member['width']
                    reset = (defaultValue >> lsb) & ((1 << member['width']) - 1)
                    perVariant[variant].append({**member, 'lsb': lsb, 'reset': reset})
            return perVariant

        def memory(section, key, row, name, access):
            return {'name': name, 'offset': int(row['offset']),
                    'uvmAccess': 'RO' if access == 'ro' else 'RW', 'mapRights': access.upper(),
                    'rowBytes': memoryRowBytes(self.data['structures'][row['structureKey']]),
                    'count': {variant: layout[section][key]['wordLines'] for variant, layout in widths.items()},
                    'width': width(section, key), 'excludeTests': ['NO_MEM_TESTS'] if access == 'wo' else []}

        registers = list()
        memories = list()
        for key, row in self.data['registers'].items():
            if row['blockKey'] != blockKey:
                continue
            if row['regType'] == 'memory':
                memories.append(memory('registers', key, row, row['register'], 'rw'))
                continue
            defaultValue = self.getConst(row['defaultValue'], require_int=True,
                                         context_msg="a register defaultValue")
            registers.append({'name': row['register'], 'className': f"{classPrefix}_reg_{row['register']}",
                              'offset': int(row['offset']),
                              'uvmAccess': 'RO' if row['regType'] == 'ro' else 'RW',
                              # The design drives an ro or ext register.
                              'volatile': row['regType'] != 'rw',
                              'width': width('registers', key),
                              'fields': fields(key, defaultValue)})
        for key, row in self.data['memories'].items():
            if row['blockKey'] == blockKey and row['regAccess']:
                memories.append(memory('memories', key, row, row['memory'], row['regAccess']))
        return registers, memories

    def getUvmRegisterTree(self, tops, block, rootClass):
        """The register blocks of a model that reaches its registers through
        the instances projectCreate.deriveUvmRegisterTree found, children
        before their parent so each class precedes its use, the root last.
        Each block names its child blocks with the offset of each in its own
        map. A block's map is an a2c_reg_map when a memory sits in it or below
        it, because an a2c_reg_map may only be a submap of another one. An
        instance that reuses its block's UVM package is named by that
        package's register block class, and its subtree emits no class.
        """
        trees = {variant: top['registerTree'] for variant, top in tops.items()}
        blocks = list()

        def visit(nodes, emit):
            node = next(iter(nodes.values()))
            prefix = f"{block}_{'_'.join(node['path'])}" if node['path'] else block
            entry = {'className': f"{prefix}_reg_block" if node['path'] else rootClass,
                     'registers': [], 'memories': [], 'children': [], 'isRoot': not node['path']}
            if node['reuse'] is not None:
                names = self.uvmNames[node['blockKey']]
                entry['className'] = f"{names['tops'][node['reuse']]['pkgName']}::{names['regBlockClass']}"
                emit = False
            if node['registerWidths']:
                entry['registers'], entry['memories'] = self.getUvmRegisterModel(
                    node['blockKey'], {variant: n['registerWidths'] for variant, n in nodes.items()}, prefix)
            childA2c = False
            for i, child in enumerate(node['children']):
                childEntry = visit({variant: n['children'][i] for variant, n in nodes.items()}, emit)
                childA2c |= childEntry['a2cMap']
                entry['children'].append({'name': child['instance'], 'className': childEntry['className'],
                                          'offset': child['offset']})
            entry['a2cMap'] = bool(entry['memories']) or childA2c
            if emit:
                blocks.append(entry)
            return entry
        visit(trees, True)
        return blocks

    def uvmTypeRef(self, kind, key, variantPkg):
        # A type or structure as the UVM testbench names it: the variant
        # package declares the block's parameterizable types, and the type's
        # own file package every other one.
        ref = self.datatypeRef(kind, key)
        pkg = variantPkg if ref['isParameterizable'] else self.contextSvPackageName[ref['context']]
        return {'name': ref['name'], 'pkg': pkg}

    def getBDConfigInfo(self, ret):
        # View assembly: read persisted truths and derive view-side fields.
        # Persisted by projectCreate.calcBlockConfigInfo().
        qualBlock = ret['blockInfo']['blockKey']
        bundle = self.getBlockConfigView(qualBlock)
        ret['isParameterizable'] = bundle['isParameterizable']
        ret['hasOwnParams'] = bundle['hasOwnParams']
        ret['defaultConfig'] = bundle['defaultConfig']
        ret['variantConfigs'] = bundle['variantConfigs']
        # The own-Config import exists exactly when the fileMap scaffolds the
        # owner-qualified Config module for this block.
        condData = self.getBlockCondRow(qualBlock)
        owner = self.contextOwningProject[ret['blockInfo']['_context']]
        configDef = artifactPaths.configModuleFileDef(self.projectLayout[owner]['fileMap'])
        ret['ownConfigModule'] = self.config.getConfig('CONFIGMODULES')[(owner, qualBlock)]['moduleName'] \
            if artifactPaths.fileMapCondMatch(configDef, condData) else None

    def getBlockConfigView(self, qualBlock):
        cached = self._blockConfigBundleCache.get(qualBlock)
        if cached is not None:
            return cached
        block_row = self.data['blocks'][qualBlock]
        defaultConfig = block_row['defaultConfig']
        is_parameterizable = bool(block_row['isParameterizable'])
        has_own_params = bool(block_row.get('params'))
        variant_configs = self.variantConfigDescriptors[qualBlock] \
            if is_parameterizable else []
        bundle = {
            'isParameterizable': is_parameterizable,
            'hasOwnParams':      has_own_params,
            'defaultConfig':     defaultConfig,
            'variantConfigs':    variant_configs,
        }
        self._blockConfigBundleCache[qualBlock] = bundle
        return bundle

    def getBlockCondRow(self, qualBlock):
        # fileMap cond/condAnd row: the block row plus its own params: relationship.
        row = dict(self.data['blocks'][qualBlock])
        row['hasOwnParams'] = int(self.getBlockConfigView(qualBlock)['hasOwnParams'])
        return row

    def instanceVariantDescriptor(self, instanceData):
        # One descriptor per (project, label); resolveInstanceVariantDeclarers chose the project.
        variant = instanceData['variant']
        if not variant:
            return None
        declaringProject = self.instanceVariantDeclarers[instanceData['instanceKey']]
        (descriptor,) = [d for d in self.variantConfigDescriptors[instanceData['instanceTypeKey']]
                         if d['variant'] == variant and d['declaringProject'] == declaringProject]
        return descriptor

    def _resolveInstanceConfigFields(self, instanceData, bundle=None):
        # Neutral per-instance Config selection for a child instance: the
        # selected per-variant descriptor (or None), the child block's config
        # flags, and its persisted default Config name. This is the language-
        # neutral currency; the C++ struct-name / template-argument spelling is
        # done in the template layer (cpp_config_struct_name / cpp_config_arg)
        # from these components.
        #
        # Behavioral limitation: the descriptor is resolved from the child's own
        # variant binding (frozen here), not from the parent's `Config`
        # template parameter. A contained child's Config does NOT follow the
        # parent's Config, so a Config-strict interface link from a
        # multi-variant parent to a parameterized child is unsupported. Use a
        # single-variant child, a Config-agnostic interface, or a thunker bind.
        #
        # `descriptor` is None when the block is not parameterizable, or when it
        # binds no per-variant override (its emitted type collapses onto
        # `defaultConfig`).
        if bundle is None:
            bundle = self.getBlockConfigView(instanceData['instanceTypeKey'])
        is_parameterizable = bundle['isParameterizable']
        has_own_params     = bundle['hasOwnParams']
        default_config     = bundle['defaultConfig']

        if instanceData['inheritContainerParam']:
            # Contained-block config inheritance: type this instance with the
            # CONTAINER block's active Config template symbol (`Config`) rather
            # than the child's own variant/default. Because a contained child
            # renders inside the container's templated class scope, C++ template
            # instantiation resolves the concrete struct (including the
            # transitive variant case) at the container's own site; no config
            # value is plumbed. The child keeps its own params/DefaultConfig for
            # standalone use. Preconditions are enforced at db-create in
            # calcBlockConfigInfo (validate_inherit_container_params). The
            # template layer spells `Config` off the contracted inheritContainer
            # flag.
            return {
                'isParameterizable':   is_parameterizable,
                'hasOwnParams':        has_own_params,
                'defaultConfig':       default_config,
                'descriptor':          None,
                'configModule':        None,
                'inheritContainer':    True,
                'containerTyped':      True,
                'containerSourcedKeys': {},
                # This site names the child at its container's active Config, so
                # non-model replacement lookup uses that container's label.
                'forwardsContainerVariant': True,
            }

        descriptor = None
        config_module = None
        # A block parameterizable only through a contained child has no concrete
        # Config type and needs no import.
        if is_parameterizable and has_own_params:
            descriptor = self.instanceVariantDescriptor(instanceData)
            config_module = descriptor['configModule']

        # The child's Config is a function of the CONTAINER's, making the child a
        # family of C++ types the factory key cannot select from; the container
        # names the class at the createInstance site and imports its module.
        container_typed = descriptor is not None and bool(descriptor['containerSourced'])
        # Per container-sourced param, the backing constant of the parameter
        # of THIS instance's container that supplies it.
        container_sourced_keys = dict()
        if container_typed:
            containerParams = {row['param']: row['paramSourceKey'] for row in
                               self.data['blocks'][instanceData['containerKey']]['params']}
            container_sourced_keys = {param: containerParams[source] for param, source
                                      in descriptor['containerSourced'].items()}

        return {
            'isParameterizable': is_parameterizable,
            'hasOwnParams':      has_own_params,
            'defaultConfig':     default_config,
            'descriptor':        descriptor,
            'configModule':      config_module,
            'inheritContainer':  False,
            'containerTyped':    container_typed,
            'containerSourcedKeys': container_sourced_keys,
            'forwardsContainerVariant': container_typed,
        }

    def _narrowVariantValues(self, qualBlock, descriptorsByVariant):
        # A descriptor from a container source carries the container's params;
        # keep this block's own.
        blockParams = self.data['blocks'][qualBlock]['params']
        ownParams = [row['param'] for row in blockParams] if blockParams else []
        return {
            variant: {param: descriptor['values'][param] for param in ownParams}
            for variant, descriptor in descriptorsByVariant.items()
        }

    def getStandaloneVariants(self, qualBlock):
        # {variant: {param: value}} for the labels the bare per-label artefacts
        # are built at; see variantSelection.standaloneVariantDescriptors.
        descriptorsByVariant = variantSelection.standaloneVariantDescriptors(self.config, qualBlock)
        return self._narrowVariantValues(qualBlock, descriptorsByVariant)

    def getForeignVariants(self, qualBlock):
        # {variant: {param: value}} for the labels this build declares of a
        # block another project owns; the owner-qualified top and Config serve them.
        key = (self.config.getConfig('PROJECTNAME'), qualBlock)
        headers = self.config.getConfig('FOREIGNCONFIGHEADERS')
        if key not in headers:
            return dict()
        vlVariants = headers[key]['vlVariants']
        descriptorsByVariant = {
            descriptor['variant']: descriptor
            for sourceBlock in self.variantSourceBlocks[qualBlock]
            for descriptor in self.variantConfigDescriptors[sourceBlock]
            if descriptor['declaringProject'] == key[0]
            and descriptor['variant'] in vlVariants
        }
        return self._narrowVariantValues(qualBlock, descriptorsByVariant)

    def declaredVariantRows(self, qualBlock):
        # The block's declared variant rows, empty for the usual block that
        # declares none and so has no `parameters` row at all.
        row = self.data['parameters'].get(qualBlock)
        return row['variants'] if row is not None else {}

    def getRegistrarConfigView(self, childQualBlock, parentBlock):
        # A physical registrar keeps the established child-only basename. It
        # aggregates every pair for that child in the owning project. Model rows
        # keep each pair's factory domain; `_verif` rows do only when the child
        # has its own params, else they use the child owner. Literal child
        # Configs also keep the child owner's established domain: standalone
        # testbenches and other non-pair construction sites still ask for that
        # key. Container-sourced Configs cannot use that alias because two
        # parents may bind the same variant label to different values.
        parentQual = self.getQualBlock(parentBlock)
        ownerProject = self.contextOwningProject[
            self.data['blocks'][parentQual]['_context']]
        projectPairs = [
            entry for (_pairParent, pairChild), entry in self.registrarPairs.items()
            if pairChild == childQualBlock
            and entry['ownerProject'] == ownerProject]
        if not projectPairs:
            raise ValueError(
                f"Registrar aggregate for block "
                f"'{self.data['blocks'][childQualBlock]['block']}' has no "
                f"registrations owned by project '{ownerProject}'")
        # A user-authored `--parent=` stamp can still name a pair the design has
        # retired; any pair for this child seeds the child/owner identity.
        pair = self.registrarPairs.get((parentQual, childQualBlock))
        if pair is None:
            pair = min(projectPairs, key=lambda entry: (entry['parentModuleIdentity'],
                                                        entry['childModuleIdentity']))
        childOwner = self.contextOwningProject[
            self.data['blocks'][childQualBlock]['_context']]
        childHasOwnParams = self.getBlockConfigView(childQualBlock)['hasOwnParams']
        model = list()
        verif = list()
        variantDescriptors = dict()
        for entry in projectPairs:
            for variant, descriptor in entry['variantDescriptors'].items():
                prior = variantDescriptors.get(variant)
                if prior is not None and prior != descriptor:
                    raise ValueError(
                        f"Registrar aggregate for block "
                        f"'{self.data['blocks'][childQualBlock]['block']}' maps "
                        f"variant '{variant}' to more than one descriptor")
                variantDescriptors[variant] = descriptor
            for registration in entry['modelRegistrations']:
                aggregate = {**registration,
                             'factoryProject': entry['factoryProject']}
                if aggregate not in model:
                    model.append(aggregate)
                ownerAggregate = {**registration,
                                  'factoryProject': childOwner}
                if ownerAggregate not in model:
                    model.append(ownerAggregate)
            # The `_verif` key the container's createInstance lookup targets
            # (mirrors createInstanceProjectName).
            verifFactoryProject = entry['factoryProject'] if childHasOwnParams else childOwner
            for registration in entry['verifRegistrations']:
                aggregate = {**registration,
                             'factoryProject': verifFactoryProject}
                if aggregate not in verif:
                    verif.append(aggregate)
                if not registration['pairSpecific']:
                    ownerAggregate = {**registration,
                                      'factoryProject': childOwner}
                    if ownerAggregate not in verif:
                        verif.append(ownerAggregate)
        model.sort(key=lambda entry: (entry['variant'], entry['factoryProject']))
        verif.sort(key=lambda entry: (entry['variant'], entry['factoryProject']))
        # The socket shell binds the same Config the model does, so its
        # registrations are the model rows under the `_socket` kind.
        socket = list(model) if self.data['blocks'][childQualBlock]['hasSkt'] else []
        return {**pair,
                'modelRegistrations': model,
                'verifRegistrations': verif,
                'socketRegistrations': socket,
                'variantDescriptors': variantDescriptors,
                'defaultConfig': self.data['blocks'][childQualBlock]['defaultConfig'],
                'registeredVariants': list(dict.fromkeys(
                    entry['variant'] for entry in model if entry['variant'])),
                'defaultRegistration': any(not entry['variant'] for entry in model),
                'verifDefaultRegistration': any(not entry['variant'] for entry in verif),
                'hasRegistrations': bool(model),
                'configModules': self._configExpressionModules(
                    entry['config'] for entry in model),
                'verifConfigModules': self._configExpressionModules(
                    entry['config'] for entry in verif)}

    def _configExpressionModules(self, expressions):
        # C++ Config module names the expressions' structs live in.
        modules = set()
        def collect(expression):
            if expression is None:
                return
            if expression['kind'] == 'default':
                if expression['configModule'] is not None:
                    modules.add(expression['configModule'])
                return
            modules.add(expression['descriptor']['configModule'])
            if expression['kind'] == 'template':
                collect(expression['container'])
        for expression in expressions:
            collect(expression)
        return sorted(modules)

    def getConfigModuleData(self, childQualBlock, parentBlock):
        parentQual = self.getQualBlock(parentBlock)
        ownerProject = self.contextOwningProject[self.data['blocks'][parentQual]['_context']]
        childOwner = self.contextOwningProject[self.data['blocks'][childQualBlock]['_context']]
        variantDescriptors = [
            desc for desc in self.variantConfigDescriptors[childQualBlock]
            if desc['declaringProject'] == ownerProject]
        descriptors = list()
        if ownerProject == childOwner:
            default = self.defaultConfigDescriptors[childQualBlock]
            # An owner-declared 'default' variant is already the default
            # descriptor; only a synthetic default is added here.
            if default not in variantDescriptors:
                descriptors.append(default)
        descriptors.extend(variantDescriptors)
        return {'descriptors': descriptors}

    def _resolveConnectionConfigOverride(self, connVal):
        # Pre-resolve the per-connection Config override used by SystemC
        # channel emission. Returns the winning end's neutral Config selection
        # (or None); the channel template spells the struct name from it. The
        # choice prefers a leaf-parameterizable end (a block with its own
        # `params:`); on ties prefer dst; fall back to a non-leaf
        # parameterizable end. Cross-interface consumer ends are excluded
        # because the thunker resolves the consumer Config separately.
        ends = connVal['ends']
        cross_keys = {
            flagged['endKey']
            for flagged in (connVal.get('crossInterfaceEnds') or [])
        }
        leaf_choice = None
        transit_choice = None
        for end_key, end_data in ends.items():
            if end_key in cross_keys:
                continue
            inst_key = end_data.get('instanceKey')
            if not inst_key:
                continue
            inst_data = self.data['instances'][inst_key]
            configSelection = self._resolveInstanceConfigFields(inst_data)
            if not configSelection['isParameterizable']:
                continue
            if configSelection['hasOwnParams']:
                if leaf_choice is None or end_data['direction'] == 'dst':
                    leaf_choice = configSelection
            elif transit_choice is None:
                transit_choice = configSelection
        return leaf_choice or transit_choice

    def _lookupInterfaceTypeKey(self, intf_type):
        """Simple lookup for interface type qualified key when not from interfaces table
        For types like 'memory' etc. that are constructed, not from interfaces table.
        """
        all_interface_defs = self.data.get('interface_defs', {})

        if intf_type in all_interface_defs:
            return intf_type
        for parent_key, mappings_dict in all_interface_defs.items():
            if mappings_dict['interface_type'] == intf_type:
                return parent_key
        return None

    def getBlockDataHier(self, qualBlock, trimRegLeafInstance=False, excludeInstances=set()):
        def recurse_block(block, trimRegLeafInstance, excludeInstances, visited=None):
            if visited is None:
                visited = set()
            if block in visited:
                return None  # Prevent infinite recursion on cyclic references
            visited.add(block)
            data = self.getBlockData(block, trimRegLeafInstance, excludeInstances)
            for subBlockKey in list(data['subBlocks'].keys()):
                subData = recurse_block(subBlockKey, trimRegLeafInstance, excludeInstances, visited)
                data['subBlocks'][subBlockKey] = subData
            return data
        return recurse_block(qualBlock, trimRegLeafInstance, excludeInstances)

    def getIntfParamBindings(self, intfDef, structures):
        """Payload bindings for one interface, in interface_defs order.

        `intfDef` is the interface_defs row the interface is typed by and
        `structures` its declared payload list, the `structureType`-keyed rows an
        interfaces row carries or the equivalent list a register or memory row
        spells from its own fields.

        Every parameter of the definition contributes exactly one entry, in the
        order the parameter is declared, whatever its datatype (`struct`,
        `type`, or `typeStruct`). A parameter the declaring interface leaves
        unbound names no structure and is marked isNull; projectCreate's
        interface-structure validation has already rejected an unbound
        required parameter, so an isNull entry is always an unbound optional
        one. A consumer that associates payloads by name drops every isNull
        entry; a positional consumer keeps an isNull entry that still holds a
        slot and spells it with that language's name for an absent payload.

        Whether a parameter types an interface signal is a property of the
        definition, not of any one language: the definition's `signals:` name it
        as their signalType, so the HDL boundary carries a port for it whether or
        not the declaring interface binds it. It is resolved here as typesSignal
        so no rendering layer re-derives the set.

        Contract, per entry:
            structureType  parameter name from interface_defs
            datatype       the parameter's declared datatype ('struct' |
                           'type' | 'typeStruct'). Spelling arity follows this,
                           not kind: a 'struct' payload is one positional
                           argument; a 'type' or 'typeStruct' payload is two,
                           name and width, bound or isNull alike.
            structure      structure/type name to emit, '' for an isNull entry
            structureKey   qualified datatypeRef key, '' for an isNull entry
            kind           'structures' | 'types': the bound row's
                           structureKind. Only meaningful when the entry is
                           bound (picks which datatypeRef table names and
                           widths a 'type'/'typeStruct' payload's second
                           argument); '' for an isNull entry, which has no row
                           to pick a table from.
            isOptional     True when the parameter is declared optional
            isNull         True when the parameter is optional and unbound
            typesSignal    True when a signal of the definition is declared with
                           this parameter as its signalType
            defaultWidth   width the signals typed by this parameter carry when
                           the entry is isNull (from interface_defs, schema
                           default 1)
        """
        bound = {s['structureType']: s for s in (structures or [])}
        signalTypes = {sig['signalType'] for sig in intfDef['signals'].values()}
        bindings = []
        for param, paramInfo in (intfDef['parameters'] or {}).items():
            payload = bound.get(param)
            bindings.append({'structureType': param,
                             'datatype':      paramInfo['datatype'],
                             'structure':     payload['structure'] if payload else '',
                             'structureKey':  payload['structureKey'] if payload else '',
                             'kind':          payload['structureKind'] if payload else '',
                             'isOptional':    bool(paramInfo['optional']),
                             'isNull':        payload is None,
                             'typesSignal':   param in signalTypes,
                             'defaultWidth':  int(paramInfo['defaultWidth'])})
        return bindings

    def getBDGetIntfStructs(self, ret, intfData={}, intfKey=''):
        if not intfData:
            intfData = self.data['interfaces'][intfKey]
        if intfData['structures']:
            for structInfo in intfData['structures']:
                # A type payload's context is not reachable through the
                # extractContext walk below (it only knows how to recurse
                # 'structures' rows), so its context is recorded directly.
                if structInfo['structureKind'] == 'types':
                    ret['temp']['typeContexts'][self.datatypeRef('types', structInfo['structureKey'])['context']] = 0
                else:
                    ret['temp']['structs'][structInfo['structureKey']] = 0
        # A maxTransferSize naming a constant is spelled by that name in the
        # channel constructor, so the constant's context is imported even when
        # the block uses nothing else of it.
        if intfData['maxTransferSizeKey']:
            ret['temp']['consts'][intfData['maxTransferSizeKey']] = 0
        # Store qualified interface type key for direct lookup later. The parser
        # validates interfaceType against interface_defs and writes the
        # qualified key onto every interfaces row, so it is always present.
        intf_type = intfData['interfaceType']
        ret['interfaceTypes'][intf_type] = intfData['interfaceTypeKey']

    def getBDDeclaredPortInterfaceKey(self, instanceKey, portName):
        # The interface key the parser resolved in the declaring block's own
        # include scope. Two projects may declare a same-named interface, so only
        # the persisted key names the one this block reaches.
        instData = self.data['instances'][instanceKey]
        blockData = self.data['blocks'][instData['instanceTypeKey']]
        declaredPorts = blockData['ports']
        if declaredPorts and portName in declaredPorts:
            return declaredPorts[portName]['interfaceKey']
        registerPort = (blockData.get('registerPorts') or {}).get(portName)
        if registerPort:
            return registerPort['interfaceKey']
        return ''

    def _resolveSvInstanceParams(self, instanceData, parentParamNames, consts):
        # Param-override list for a sub-block instance's SV #(...). A constant
        # named by a binding is recorded in consts so its package is imported.
        childTypeKey = instanceData['instanceTypeKey']
        childBlock = self.data['blocks'][childTypeKey]
        if not childBlock['params']:
            return []
        if instanceData['inheritContainerParam']:
            # Every child param is a validated subset of the container's, so
            # each is spelled as that same-named parent parameter.
            return [{'param': paramRow['param'], 'spelling': paramRow['param'],
                     'isEnumMember': False, 'paramSourceKey': paramRow['paramSourceKey']}
                    for paramRow in childBlock['params']]
        descriptor = self.instanceVariantDescriptor(instanceData)
        containerSourced = descriptor['containerSourced']
        valueSymbols = descriptor['valueSymbols']
        values = descriptor['values']
        result = []
        for paramRow in childBlock['params']:
            paramName = paramRow['param']
            isEnumMember = False
            if paramName in containerSourced:
                # The container's parameter, whose name need not match, so the
                # parent-name test below cannot find it.
                spelling = containerSourced[paramName]
            elif paramName in parentParamNames:
                spelling = paramName
            elif paramName in valueSymbols:
                spelling = valueSymbols[paramName]['spelling']
                isEnumMember = valueSymbols[paramName]['isEnumMember']
                consts[valueSymbols[paramName]['key']] = 0
            else:
                spelling = str(values[paramName])
            result.append({'param': paramName, 'spelling': spelling,
                           'isEnumMember': isEnumMember,
                           'paramSourceKey': paramRow['paramSourceKey']})
        return result

    def getBDInstances(self, qualBlock, ret, trimRegLeafInstance, excludeInstances):
        qualBlockInstances = dict()
        containedInstances = dict()
        containerBlocks = dict()
        excluded = dict()
        hasExcluded = 0
        for inst_key, inst_data in self.data['instances'].items():
            if inst_data.get('containerKey') == qualBlock:
                if inst_data['instance'] in excludeInstances:
                    hasExcluded = 1
                    excluded[inst_key] = inst_data
                    continue
                containedInstances[inst_key] = inst_data
                if self.data['blocks'][inst_data['instanceTypeKey']]['isRegHandler']:
                    ret['regHandler'] = inst_key
            if inst_data.get('instanceTypeKey') == qualBlock:
                qualBlockInstances[inst_key] = inst_data
                containerBlocks[inst_data['containerKey']] = 0
                if inst_data['variant'] != '':
                    ret['variants'].add(inst_data['variant'])
        # Per-label values and Config struct, independent of what an instance
        # selects; see variantSelection.standaloneVariantDescriptors.
        standalone = variantSelection.standaloneVariantDescriptors(self.config, qualBlock)
        ret['standaloneVariants'] = self._narrowVariantValues(qualBlock, standalone)
        ret['standaloneVariantConfigs'] = {v: d['structName'] for v, d in standalone.items()}
        # Labels this build declares for a block it does not own; see
        # getForeignVariants.
        ret['foreignVariants'] = self.getForeignVariants(qualBlock)
        # A block with zero instances is a valid render target for an exported /
        # library leaf that its owning project never instantiates (projectCreate
        # gates which blocks are allowed to be uninstantiated). The rest of this
        # function tolerates the empty case: subBlockInstances/containerBlocks
        # stay empty and the boundary ports are synthesised from the block
        # definition later (getBDDefinitionPorts).
        ret['instances'] = qualBlockInstances
        ret['enableRegConnections'] = True
        if trimRegLeafInstance and 'regHandler' in ret:
            # if the only contained instance is the regHandler then remove it
            if (len(containedInstances) + hasExcluded) == 1:
                containedInstances = dict()
                ret['enableRegConnections'] = False
        ret['subBlockInstances'] = containedInstances
        ret['containerBlocks'] = containerBlocks
        ret['blockName'] = self.data['blocks'][qualBlock]['block']
        # Emit-only names; blockName stays the lookup key. blockModuleName is the
        # C++ identity, blockSvModuleName the SV module.
        ret['blockModuleName'] = self.blockModuleName[qualBlock]
        ret['blockSvModuleName'] = self.blockSvModuleName[qualBlock]
        # Sibling view: per child block type, surface the config facts
        # templates need for forward-declaring child Base classes
        # (`hasOwnParams`) and for resolving per-instance Config struct
        # names. Indexed by the child block's qualified key.
        ret['subBlockTypes'] = dict()
        # Parent-module param names in scope at this instantiation site. A child
        # instance param whose name matches a parent param forwards the parent
        # SYMBOL (.CHILD_PARAM(PARENT_PARAM)); the parent variant supplies the
        # value at the parent's own instantiation. Only params with no matching
        # parent param fall back to the child's bound literal value.
        parentParamNames = {p['param'] for p in (self.data['blocks'][qualBlock]['params'] or [])}
        # The assembling project's name scopes the generated createInstance
        # factory lookup for every child (see below).
        assemblerProject = self.config.getConfig('PROJECTNAME')
        for inst, instInfo in containedInstances.items():
            childTypeKey = instInfo['instanceTypeKey']
            ret['subBlocks'][childTypeKey] = instInfo['instanceType']
            # Emit-only C++ and SV names of the instantiated block (instanceType
            # stays the lookup key).
            instInfo['instanceTypeModuleName'] = self.blockModuleName[childTypeKey]
            instInfo['instanceTypeSvModuleName'] = self.blockSvModuleName[childTypeKey]
            instInfo['svInstanceParams'] = self._resolveSvInstanceParams(
                instInfo, parentParamNames, ret['temp']['consts'])
            instInfo['clockResetBinds'] = self.getBDInstanceClockResetBinds(inst)
            if childTypeKey not in ret['subBlockTypes']:
                bundle = self.getBlockConfigView(childTypeKey)
                ret['subBlockTypes'][childTypeKey] = {
                    'instanceType':      instInfo['instanceType'],
                    'blockModuleName':   self.blockModuleName[childTypeKey],
                    'isParameterizable': bundle['isParameterizable'],
                    'hasOwnParams':      bundle['hasOwnParams'],
                    'defaultConfig':     bundle['defaultConfig'],
                }
            # Pre-resolve per-instance Config fields so templates do not
            # call back into project-level helpers during rendering.
            childBundle = self.getBlockConfigView(childTypeKey)
            configFields = self._resolveInstanceConfigFields(instInfo, bundle=childBundle)
            instInfo['instanceConfigSelection']          = configFields
            instInfo['instanceTypeIsParameterizable'] = configFields['isParameterizable']
            instInfo['instanceTypeHasOwnParams']   = configFields['hasOwnParams']
            instInfo['instanceTypeDefaultConfig']  = configFields['defaultConfig']
            # When the child binds a foreign (assembler-declared) variant, its
            # owner-qualified Config lives in a registrar-domain module the
            # container TU must import; collect the module names for this block
            # (deduped, one module per owning project).
            configModule = configFields['configModule']
            if configModule:
                ret['configModules'].add(configModule)
            # A child typed by this container's Config has no concrete C++ type
            # until this container is instantiated, so the container names its
            # implementation class at the createInstance site rather than reaching
            # it through a registration made ahead of time. Record the child's
            # block module so the container imports the class it spells.
            if configFields['containerTyped']:
                ret['containerTypedChildModules'][childTypeKey] = \
                    self.blockModuleName[childTypeKey]
            # projectName the generated createInstance lookup must target; the
            # factory key is (blockType, variant, projectName). A child that
            # declares its own params is a class template with no registration of
            # its own, and the parent-owned trampoline registers it under the
            # ASSEMBLER's projectName. Every other child self-registers under its
            # owner.
            childOwner = self.contextOwningProject[self.data['blocks'][childTypeKey]['_context']]
            if configFields['hasOwnParams']:
                instInfo['createInstanceProjectName'] = \
                    self.pairFactoryProjects[(qualBlock, childTypeKey)]
            elif childOwner != assemblerProject:
                instInfo['createInstanceProjectName'] = childOwner
            else:
                instInfo['createInstanceProjectName'] = assemblerProject
        if hasExcluded == 0 and len(excludeInstances) > 0:
            printError(f"--excludeInst={excludeInstances} did not find any of the instances to exclude in block {qualBlock}")
            exit(warningAndErrorReport())
        # Pre-resolve per-instance Config fields for the excluded DUT
        # instance(s) too. The tbExternal template inherits
        # `<DUT>Inverted<Config>`, whose template argument is the DUT's
        # per-instance Config, not the (possibly param-less) testbench-top
        # block's. Mirror the contained-instance resolution above.
        for inst, instInfo in excluded.items():
            childBundle = self.getBlockConfigView(instInfo['instanceTypeKey'])
            configFields = self._resolveInstanceConfigFields(instInfo, bundle=childBundle)
            instInfo['instanceConfigSelection']             = configFields
            instInfo['instanceTypeIsParameterizable'] = configFields['isParameterizable']
            instInfo['instanceTypeHasOwnParams']      = configFields['hasOwnParams']
            instInfo['instanceTypeDefaultConfig']     = configFields['defaultConfig']
            configModule = configFields['configModule']
            if configModule:
                ret['configModules'].add(configModule)
            if configFields['containerTyped']:
                ret['containerTypedChildModules'][instInfo['instanceTypeKey']] = \
                    self.blockModuleName[instInfo['instanceTypeKey']]
            # Emit-only project-qualified module name of the excluded DUT block
            # (instanceType stays the lookup key). The tbExternal template's
            # `<DUT>.base` import must match the DUT's own qualified export.
            instInfo['instanceTypeModuleName'] = self.blockModuleName[instInfo['instanceTypeKey']]
        ret['excludedInstances'] = excluded

    def getBDRegistersMemories(self, qualBlock, ret):
        # figure out which memories are either in this block or accessible through registers
        block = qualBlock
        isRegHandler = ret['blockInfo']['isRegHandler']
        if isRegHandler:
            # for register handler blocks we want the registers from the parent block
            block = ret['instances'][next(iter(ret['instances']))]['containerKey'] # note there should be a 1:1 relationship for reg handler
            decodeBlock = block
            # figure out an instance of the parent block
            # we will use this to get the address group for the address decode
            for k, v in self.data['instances'].items():
                if v['instanceTypeKey'] == decodeBlock:
                    addressGroup = v['addressGroup']
                    break
        else:
            decodeBlock = qualBlock
            if ret['instances']:
                instanceInfo = ret['instances'][next(iter(ret['instances']))] # we only need one instance for the info as all instances must have similar config.. TODO add more checks
                addressGroup = instanceInfo['addressGroup']
            else:
                # Zero-instance exported leaf: there is no instance to sample an
                # addressGroup from. It is only consumed below when hasDecoder,
                # and such a leaf has no FW-accessible registers/memories.
                addressGroup = None

        for designObject in ['registers', 'memories']:
            data = dict()
            for obj, objInfo in self.data[designObject].items():
                if objInfo['blockKey'] == block:
                    data[obj] = dict(objInfo)
                    ret['temp']['structs'][objInfo['structureKey']] = 0
                    struct = self.data['structures'][objInfo['structureKey']]
                    data[obj]['worstBitwidth'] = worstCaseBitwidth(struct['width'], struct['maxBitwidth'], struct['isParameterizable'])
                    if designObject == 'memories' or objInfo['regType'] == 'memory':
                        data[obj]['rowBytes'] = memoryRowBytes(struct)
                    # handle any object specific special cases
                    if (designObject == 'memories'):
                        ret['temp']['consts'][objInfo['wordLinesKey']] = 0
                        data[obj]['domainClock'] = self.getBDMemoryClock(obj)
                        data[obj]['regPort'], data[obj]['portAccess'] = memoryRegisterPort(
                            objInfo['memoryType'], objInfo['regAccess'])
                        # The register handler's port runs on the owning
                        # block's register clock, every other port on the
                        # memory's own clock.
                        registerClock = self.data['blockClocksResets'][block][0]['registerClock']
                        data[obj]['portClock'] = {
                            port: registerClock if port == data[obj]['regPort'] else data[obj]['domainClock']
                            for port in data[obj]['portAccess']}
                        if objInfo['regAccess']:
                            ret['addressDecode']['hasDecoder'] = True # we have memories that need FW access
                        else:
                            if isRegHandler:
                                # for a regHandler we only want memories that have regAccess
                                data.pop(obj)

                    else:  # registers
                        data[obj]['bytes'] = registerBytes(struct)
                        data[obj]['countValue'] = self.registerArrayValue(objInfo, 'count')
                        if objInfo['countKey']:
                            ret['temp']['consts'][objInfo['countKey']] = 0
                        # Check if this is a memory register
                        if objInfo.get('regType') == 'memory':
                            if objInfo.get('wordLinesKey'):
                                ret['temp']['consts'][objInfo['wordLinesKey']] = 0
                            if objInfo.get('addressStructKey'):
                                ret['temp']['structs'][objInfo['addressStructKey']] = 0
                        ret['addressDecode']['hasDecoder'] = True #register = AddressDecoder
            ret[designObject] = data

        if ret['addressDecode']['hasDecoder']:
            ret['addressDecode']['addressBits'] = (self.data['blocks'][decodeBlock]['maxAddress']).bit_length()
            ret['addressDecode']['addressGroup'] = addressGroup

    def getBDTandemModuleTees(self, ret):
        import pysrc.intf_gen_utils as intf_gen_utils
        ret['tandemModuleTees'] = [
            portData['name'] for ports in ret['ports'].values() for portData in ports.values()
            if intf_gen_utils.get_intf_type(intf_gen_utils.get_intf_data(portData['connection'], self)['interfaceType'],
                                            ret) == 'external_reg']
        # The tees that move beats one at a time: those of an interface with
        # multicycle types. The Tandem wrapper declares their ports in
        # end_of_elaboration(), before the run starts, as the channels assert.
        ret['tandemCycleDeclTees'] = [
            portData['name'] for ports in ret['ports'].values() for portData in ports.values()
            if ret['interface_defs'][intf_gen_utils.get_intf_type(
                intf_gen_utils.get_intf_data(portData['connection'], self)['interfaceType'], ret)
            ]['sc_channel']['multicycle_types']]

    def getBDTandemRegisterReads(self, ret):
        # The registers whose firmware reads a Tandem run compares by their
        # tandem: policy, at the offsets and address mask the block's register
        # handler decodes (blockRegs.py), or None when the block has none.
        # Each element of an array register is its own entry, <reg>[k].
        policies = self.tandemRegisterReads.get(ret['qualBlock'])
        if policies is None:
            ret['tandemRegisterReads'] = None
            return
        registers = []
        for reg in ret['registers'].values():
            if reg['register'] not in policies:
                continue
            if reg['countValue'] is None:
                elements = [(reg['register'], reg['offset'])]
            else:
                elements = [(f"{reg['register']}[{k}]", reg['offset'] + k * reg['stride'])
                            for k in range(reg['countValue'])]
            registers.extend({'register': name, 'offset': offset, 'size': reg['maxBytes'],
                              'policy': policies[reg['register']]} for name, offset in elements)
        ret['tandemRegisterReads'] = {
            'port': ret['addressDecode']['registerBusPort'],
            'addressMask': (1 << ret['addressDecode']['addressBits']) - 1,
            'registers': registers}

    def getBDAddressDecode(self, ret):
        # Is this block an apbDecode router that performs APB bus routing?
        # The router's own block row carries `addressBlock:`. The router
        # instance is resolved by post-parse container-locality (see
        # postParseRegisterPorts.py) and is the single instance of this
        # block type, so any element of ret['instances'] identifies it.
        isRegBusRouter = False
        qualBlock = ret['qualBlock']
        blockRow = self.data['blocks'][qualBlock]
        addressBlock = blockRow.get('addressBlock')
        if addressBlock:
            qualDecoder = next(iter(ret['instances']))
            instanceWithRegApb = self.config.getConfig('INSTANCES_WITH_REGAPB')
            isRegBusRouter = True
            ret['addressDecode']['addressGroupData'] = dict(addressBlock)
            ret['addressDecode']['addressGroup'] = addressBlock['addressGroup']
            ret['addressDecode']['containerBlock'] = self.instanceContainer[qualDecoder]
            ret['addressDecode']['instanceWithRegApb'] = instanceWithRegApb
            # Instances this router dispatches to, ordered by the address slot
            # (addressID) each was allocated. A group name is owned by the project
            # owning the declaring YAML file, so the group this router dispatches
            # is (owner of the router block's own context, group name); an
            # instance joins it only when its own context resolves to the same
            # pair. Two independently authored projects may therefore each
            # declare a group named 'top' without folding into one decoder.
            # Restrict to this build's design tree; a referenced child project's
            # standalone harness instances are parsed into the same database but
            # do not descend from the active topInstance.
            groupKey = (self.contextOwningProject[blockRow['_context']],
                        addressBlock['addressGroup'])
            routed = [instanceData
                      for instanceKey, instanceData in self.data['instances'].items()
                      if instanceKey in self.reachableInstances
                      and instanceData['addressGroup']
                      and (self.contextOwningProject[instanceData['_context']],
                           instanceData['addressGroup']) == groupKey]
            routed.sort(key=lambda instanceData: instanceData['addressID'])
            # A referenced child project's standalone harness router is outside
            # this build's tree; its view renders with no channels.
            ret['addressDecode']['routedInstances'] = routed
        ret['addressDecode']['isRegBusRouter'] = isRegBusRouter

    # memory connections
    def getBDMemoryConnections(self, ret):
        # go through memory connections and collect if either src or dest
        qualBlock = ret['qualBlock']
        qualBlockInstances = ret['instances']
        isRegHandler = ret['blockInfo']['isRegHandler']
        containedInstances = ret['subBlockInstances']
        for memConn, val in self.data['memoryConnections'].items():
            if val['blockKey'] == qualBlock and val['instanceKey'] in containedInstances:
                # the connection is to a memory inside the target block so we will need a channel and bindings
                ret['memoryConnections'][memConn] = dict(val)
                ret['memoryConnections'][memConn]['interfaceName'] = memoryChannelName(val['memory'], val['port'])
                if (val['instance'] != ''):
                    # we are connecting to an instance so lets add the instance type for the template
                    ret['memoryConnections'][memConn]['instanceTypeKey'] = self.data['instances'][val['instanceKey']]['instanceType']
                else:
                    # for local mode where we are not connecting to an instance ensure we dont get a key missing error
                    ret['memoryConnections'][memConn]['instanceTypeKey'] = ''
                ret['temp']['structs'][self.data['memories'][val['memoryBlockKey']]['structureKey']] = 0
                ret['temp']['consts'][self.data['memories'][val['memoryBlockKey']]['wordLinesKey']] = 0
            if val['instanceKey'] in qualBlockInstances:
                # we are the instance getting a memory connection so this means we have a port
                memInfo = self.data['memories'][val['memoryBlockKey']]
                ret['memoryPorts'][memConn] = dict(memInfo, **val) # merge the two dicts
                ret['memoryPorts'][memConn]['interfaceName'] = val['memory']
                ret['memoryPorts'][memConn]['direction'] = 'src'
                ret['memoryPorts'][memConn]['interfaceType'] = 'memory'
                if (val['instance'] != ''):
                    ret['memoryPorts'][memConn]['instanceTypeKey'] = self.data['instances'][val['instanceKey']]['instanceType']
                else:
                    ret['memoryPorts'][memConn]['instanceTypeKey'] = ''
                ret['temp']['structs'][self.data['memories'][val['memoryBlockKey']]['structureKey']] = 0
                ret['temp']['consts'][self.data['memories'][val['memoryBlockKey']]['wordLinesKey']] = 0

        for mem, memInfo in ret['memories'].items():
            # we also need to create a port for any memory that has regAccess as the register block will need to connect to it
            if memInfo['regAccess']:
                interfaceName = memoryChannelName(memInfo['memory'], 'reg')
                ret['temp']['structs'][memInfo['structureKey']] = 0
                if isRegHandler:
                    ret['memoryPorts'][interfaceName] = dict(memInfo)
                    ret['memoryPorts'][interfaceName]['interfaceName'] = interfaceName
                    ret['memoryPorts'][interfaceName]['direction'] = 'src'
                    ret['memoryPorts'][interfaceName]['interfaceType'] = 'memory'
                else:
                    if ret['enableRegConnections']:
                        # we also need to create a memory connection for the register block to connect to the memory
                        ret['memoryConnections'][interfaceName] = dict(memInfo)
                        ret['memoryConnections'][interfaceName]['interfaceName'] = interfaceName
                        ret['memoryConnections'][interfaceName]['instanceKey'] = ret['regHandler']
                        ret['memoryConnections'][interfaceName]['instance'] = ret['subBlockInstances'][ret['regHandler']]['instance']
                        ret['memoryConnections'][interfaceName]['instanceTypeKey'] = ret['subBlockInstances'][ret['regHandler']]['instanceType']
                        ret['memoryConnections'][interfaceName]['direction'] = 'src'
        if isRegHandler:
            ret['memoriesParent'] = ret['memories']
            ret['memories'] = dict()

        # Add memory interface type if we have any memory ports or connections
        if ret['memoryPorts'] or ret['memoryConnections']:
            ret['interfaceTypes']['memory'] = self._lookupInterfaceTypeKey('memory')

    # register connections
    regMapReg   = { 'rw': 'src', 'ro': 'dst', 'ext': 'src', 'memory': 'src' } # mapping of the register type to the registerBlock port direction
    regMapBlock = { 'rw': 'dst', 'ro': 'src', 'ext': 'dst', 'memory': 'dst' } # mapping of the register type to the block port direction
    def getBDRegisterConnections(self, ret):
        block = ret['qualBlock']
        qualBlockInstances = ret['instances']
        containedInstances = ret['subBlockInstances']
        isRegHandler = ret['blockInfo']['isRegHandler']
        regHandlerKey = ret.get('regHandler', None)
        regHandler = ''
        connected_regs = dict()
        excludedRegisterEnds = dict()
        portRowKeys = dict()
        portCountKeys = dict()
        if regHandlerKey:
            regHandler = self.data['instances'][regHandlerKey]['instance']
        if isRegHandler:
            # for a register handler the registerConnections are in the parent
            block = ret['instances'][next(iter(ret['instances']))]['containerKey']
        for regConn, val in self.data['registerConnections'].items():
            # A merged row stands for every instance it reaches, so the
            # per-instance index lives only in ends[*]['indexValue'].
            connRow = {k: v for k, v in val.items() if k not in ('index', 'indexKey')}
            if val['blockKey'] == block and val['instanceKey'] in containedInstances:
                reg_name = val['register']
                connected_regs[reg_name] = 0
                regType =  ret['registers'][val['registerBlockKey']]['regType']
                ifType = 'reg_' + regType
                regInfo = ret['registers'][val['registerBlockKey']]
                ret['temp']['structs'][regInfo['structureKey']] = 0
                # Track register-based interface types for later processing
                ret['temp']['registerInterfaceTypes'][ifType] = 0
                if isRegHandler:
                    ret['registerPorts'][regConn] = dict(regInfo, **connRow)
                    ret['registerPorts'][regConn]['isElementPort'] = False
                    ret['registerPorts'][regConn]['direction'] = self.regMapReg.get(ret['registers'][val['registerBlockKey']]['regType'], None)
                    ret['registerPorts'][regConn]['interfaceType'] = ifType
                else:
                    connKey = regInfo['register']
                    if connKey not in ret['registerConnections']:
                        output = dict(regInfo, **connRow)
                        inst = val['instance']
                        output['ends'] = dict()
                        output['ends'][inst] =          {'instance': inst,       'portName': reg_name, 'direction': self.regMapBlock[regType], 'indexValue': self.registerArrayValue(val, 'index')}
                        output['ends'][regHandlerKey] = {'instance': regHandler, 'portName': reg_name, 'direction': self.regMapReg[regType], 'indexValue': None}
                        output['interfaceType'] = ifType
                        output['interfaceName'] = reg_name
                        ret['registerConnections'][connKey] = output
                    else:
                        inst = val['instance']
                        ret['registerConnections'][connKey]['ends'][inst] = {'instance': inst, 'portName': reg_name, 'direction': self.regMapBlock[regType], 'indexValue': self.registerArrayValue(val, 'index')}
            if val['blockKey'] == block and val['instanceKey'] in ret['excludedInstances'] and not isRegHandler:
                regType = ret['registers'][val['registerBlockKey']]['regType']
                excludedRegisterEnds.setdefault(val['register'], dict())[val['instance']] = {
                    'instance': val['instance'], 'portName': val['register'], 'direction': self.regMapBlock[regType],
                    'indexValue': self.registerArrayValue(val, 'index')}
            if val['instanceKey'] in qualBlockInstances:
                portName = val['register']
                connected_regs[portName] = 0
                regInfo = self.data['registers'][val['registerBlockKey']]
                portCountKeys.setdefault(portName, set()).add(regInfo['countKey'])
                # Several rows, from one owner or more, can reach one port. The
                # row with the lowest key describes it, so row order never
                # changes the port.
                if portName in portRowKeys and portRowKeys[portName] < regConn:
                    continue
                portRowKeys[portName] = regConn
                ret['registerPorts'][portName] = dict(regInfo, **connRow) # merge the two dicts
                ret['registerPorts'][portName]['countValue'] = self.registerArrayValue(regInfo, 'count')
                # One row stands for every instance of the block, and every
                # row reaching the block on this port takes the same form.
                ret['registerPorts'][portName]['isElementPort'] = val['index'] != ''
                regType = regInfo['regType']
                ret['registerPorts'][portName]['direction'] = self.regMapBlock.get(regType, None)
                ifType = 'reg_' + regType
                ret['registerPorts'][portName]['interfaceType'] = ifType
                # Track register-based interface types for later processing
                ret['temp']['registerInterfaceTypes'][ifType] = 0
                ret['temp']['structs'][regInfo['structureKey']] = 0
        # A port keeps its count constant only when every owner names the same
        # one. Otherwise it takes the resolved count, which they agree on.
        for portName, countKeys in portCountKeys.items():
            port = ret['registerPorts'][portName]
            if len(countKeys) > 1:
                port['count'] = port['countValue']
                port['countKey'] = ''
            elif port['countKey']:
                ret['temp']['consts'][port['countKey']] = 0
        for connKey, output in ret['registerConnections'].items():
            output['excludedRegisterEnds'] = excludedRegisterEnds.get(connKey, dict())
        # handle implied register connections. These interfaces connect any unconnected registers to the block
        implied_reg = dict()
        for reg_key, reg_data in ret['registers'].items():
            reg = reg_data['register']
            regType = reg_data['regType']

            # Extra memory registers handling
            if regType == 'memory':
                # Track structs and consts for memory registers
                ret['temp']['structs'][reg_data['structureKey']] = 0
                if reg_data.get('addressStructKey'):
                    ret['temp']['structs'][reg_data['addressStructKey']] = 0
                if reg_data.get('wordLinesKey'):
                    ret['temp']['consts'][reg_data['wordLinesKey']] = 0

            # Handle regular registers
            if reg not in connected_regs:
                ifType = 'reg_' + regType
                implied_reg[reg] = dict(reg_data)
                implied_reg[reg]['interfaceType'] = ifType
                if isRegHandler:
                    implied_reg[reg]['direction'] = self.regMapReg[regType]
                    implied_reg[reg]['isElementPort'] = False
                else:
                    implied_reg[reg]['interfaceName'] = reg
                    implied_reg[reg]['ends'] = dict()
                    # The implied register is owned by qualBlock itself (these
                    # rows are filtered by blockKey == qualBlock in
                    # getBDRegistersMemories), routed to the in-container reg
                    # handler. The non-handler end is qualBlock's own register
                    # boundary, NOT a contained child. `qualBlockInstances` is
                    # every instance of this block type project-wide; picking
                    # next(iter(...)) there would name an out-of-scope instance
                    # (a sibling-container reuse, e.g. uBridgeIp0) and leak it
                    # into this module. The boundary end is keyed and named by
                    # the block itself so it stays in-scope and never
                    # impersonates a sibling instance; the in-scope handler
                    # (regHandlerKey, containerKey == qualBlock) is the other
                    # end.
                    boundaryKey = ret['qualBlock']
                    boundaryName = ret['blockName']
                    implied_reg[reg]['ends'][boundaryKey] = {'instance': boundaryName, 'portName': reg, 'direction': self.regMapBlock[regType], 'indexValue': None}
                    implied_reg[reg]['ends'][regHandlerKey] = {'instance': regHandler, 'portName': reg, 'direction': self.regMapReg[regType], 'indexValue': None}
                    implied_reg[reg]['excludedRegisterEnds'] = dict()
                # Track register-based interface types for later processing
                ret['temp']['registerInterfaceTypes'][ifType] = 0
                ret['temp']['structs'][reg_data['structureKey']] = 0
        if isRegHandler:
            ret['registerPorts'].update(implied_reg)
        else:
            ret['registerConnections'].update(implied_reg)
    # connection maps
    def getBDConnectionMaps(self, ret):
        qualBlock = ret['qualBlock']
        qualBlockInstances = ret['instances']
        containedInstances = ret['subBlockInstances']
        for connMapKey, connMap in self.data['connectionMaps'].items():
            # note we check that a valid qualBlock connects to a contained instance in case it was pruned (regBlock)
            if connMap['blockKey'] == qualBlock and connMap['instanceKey'] in containedInstances:
                ret['connectionMaps'][connMapKey] = dict(connMap)
                ret['connectionMaps'][connMapKey]['interfaceName'] = connMap['portName']
                ret['connectionMaps'][connMapKey]['parentPortName'] = connMap['portName']
                self.getBDGetIntfStructs(ret, intfKey=connMap['interfaceKey'])
            if connMap['instanceKey'] in qualBlockInstances:
                # use portName as the key to deduplicate the port definitions
                portName = connMap['instancePortName']
                portView = dict(connMap)
                declaredInterfaceKey = self.getBDDeclaredPortInterfaceKey(connMap['instanceKey'], portName)
                if declaredInterfaceKey:
                    # The child side of a cross-interface connectionMap is
                    # typed by the child's declared port interface. Keeping
                    # the parent interface here leaks parent-only contexts
                    # into reusable leaf block headers.
                    portView['interfaceKey'] = declaredInterfaceKey
                    portView['interface'] = self.data['interfaces'][declaredInterfaceKey]['interface']
                ret['connectionMapPorts'][portName] = portView
                self.getBDGetIntfStructs(ret, intfKey=portView['interfaceKey'])

    # regular connections
    def getBDConnections(self, ret, allowSingleEnded=False):
        # iterate through all the connections for the instances of interest
        ports = dict()
        qualBlockInstances = ret['instances']
        containedInstances = ret['subBlockInstances']
        excludeInstances = ret['excludedInstances']
        connections = dict()
        prunedConnections = dict()
        excludedEnds = dict()
        for conn, connVal in self.data['connections'].items():
            connectionCount = 0
            isPort = False
            tempPorts = dict()
            pop_ends = []
            for end, endVal in connVal['ends'].items():
                if endVal['instanceKey'] in containedInstances:
                    connections[conn] = dict(connVal)
                    connectionCount += 1
                if endVal['instanceKey'] in qualBlockInstances:
                    isPort = True
                    tempPorts[end] = endVal
                if endVal['instanceKey'] in excludeInstances:
                    pop_ends.append(end)
                    # Capture the excluded (DUT) end's Config selection before
                    # the end is popped. A pruned cross-interface boundary needs
                    # it as the up/parent-side Config: once the DUT end is gone
                    # the surviving-end classifier cannot recover the DUT's
                    # typing, so the boundary thunker payload would emit an
                    # unresolved template parameter.
                    prunedConnections[conn] = excludeInstances[endVal['instanceKey']]['instanceConfigSelection']
            # filter out any excluded instances after looping
            excludedEnds[conn] = {end: connVal['ends'].pop(end) for end in pop_ends}
            if isPort:
                # shallow copy
                ports[conn] = dict(connVal)
                # replace ends with our pruned version
                ports[conn]['ends'] = tempPorts
            if connectionCount == 1 and not allowSingleEnded:
                printError(f"Connection {conn} is only connected to one contained instance in block {ret['qualBlock']}. Connections must be between two contained instances")
                exit(warningAndErrorReport())
            if connectionCount > 0 and isPort:
                printError(f"Connection {conn} is connected to both a contained instance and the parent instance in block {ret['qualBlock']}. Connections must be between two contained instances")
                exit(warningAndErrorReport())
            if connectionCount > 1 or isPort:
                # Get interfaceTypeKey from the interfaces table (already has qualified key)
                intfInfo = self.data['interfaces'][connVal['interfaceKey']]
                intf_type = intfInfo['interfaceType']
                ret['interfaceTypes'][intf_type] = intfInfo['interfaceTypeKey']
        for conn, connVal in connections.items():
            # create jinja friendly names
            connVal['interfaceName'] = connectionChannelName(connVal)
            intfInfo = self.data['interfaces'][connVal['interfaceKey']]
            self.getBDGetIntfStructs(ret, intfData=intfInfo)
            # So is a connection's maxTransferSize override, in this block's
            # constructor.
            if connVal['maxTransferSizeKey']:
                ret['temp']['consts'][connVal['maxTransferSizeKey']] = 0
            connVal['interfaceType'] = intfInfo['interfaceType']
            for end, endVal in connVal['ends'].items():
                endVal['name'] = endVal['portName']
        # move all the pruned connections to a separate dict, carrying the
        # excluded (DUT) end's Config selection for boundary-thunker typing
        for conn in prunedConnections:
            connMoved = connections.pop(conn)
            connMoved['excludedEndConfig'] = prunedConnections[conn]
            connMoved['excludedEnds'] = excludedEnds[conn]
            ret['prunedConnections'][conn] = connMoved

        ret['connections'] = connections
        ret['connectionPorts'] = ports

    def getBDDefinitionPorts(self, ret, qualBlock):
        # Zero-instance render path. A hasMdl block that its owning project never
        # instantiates (an exported / library leaf) has no design connection to
        # source its boundary ports from, so getBDConnections leaves
        # ret['connectionPorts'] empty and getBDPorts would emit a portless
        # module. Synthesise, from each declared `ports:` row, the
        # connection-shaped entry getBDConnections produces for an
        # instance-driven port (one 'parent' end), so the unchanged getBDPorts
        # emits the declared boundary. Called only when ret['instances'] is
        # empty, so instantiated blocks are unaffected.
        # SCOPE: connection-interface `ports:` rows only. registerPorts: and
        # memory ports are not synthesised here — those render from the router /
        # register-handler connectivity the post-parse pass builds around a real
        # instance, which does not exist in the zero-instance case.
        blockRow = self.data['blocks'][qualBlock]
        for portName, portRow in blockRow['ports'].items():
            interfaceKey = portRow['interfaceKey']
            intfInfo = self.data['interfaces'][interfaceKey]
            direction = portRow['direction']
            end = {'portName': portName, 'direction': direction, 'name': portName,
                   'instanceKey': 'parent', 'isPort': True}
            ret['connectionPorts'][portName] = {
                'interfaceKey': interfaceKey,
                'interface': intfInfo['interface'],
                'interfaceName': intfInfo['interface'],
                'interfaceType': intfInfo['interfaceType'],
                'direction': direction,
                'ends': {portName: end},
                # No connections: row backs this synthesised entry, so there
                # is no authored clock: to carry; empty matches an ordinary
                # connection row's own unauthored value.
                'clock': '',
            }
            self.getBDGetIntfStructs(ret, intfKey=interfaceKey)

    def _paramValueAtEnd(self, configSelection, constantKey):
        # Resolved value of one root parameter at one connection end: a
        # resolved literal, or a ('container', key) token naming the backing
        # constant of the container parameter that supplies a value still
        # generic where the container is rendered. Equal returns, literal or
        # token, mean the two ends share one emitted type.
        if configSelection is None or configSelection['inheritContainer'] \
                or not configSelection['isParameterizable']:
            return ('container', constantKey)
        descriptor = configSelection['descriptor']
        if descriptor is None:
            return self.data['constants'][constantKey]['value']
        nameByKey = {key: name for name, key in descriptor['paramSourceKeys'].items()}
        name = nameByKey[constantKey]
        if name in configSelection['containerSourcedKeys']:
            return ('container', configSelection['containerSourcedKeys'][name])
        return descriptor['values'][name]

    def bindsDirectly(self, parentInterface, childInterfaceKey,
                       parentConfigSelection, childConfigSelection):
        # Whether the two sides resolve to one emitted payload type, so the
        # child port binds the channel with no adapter. Equal interfaceKeys are
        # one declaration reached twice; a parameterizable payload is one C++
        # type once every root parameter it depends on agrees in value.
        if parentInterface['interfaceKey'] != childInterfaceKey:
            return False
        paramKeys = set()
        interfaceDef = self.data['interface_defs'][parentInterface['interfaceTypeKey']]
        for binding in self.getIntfParamBindings(interfaceDef, parentInterface['structures']):
            # An unbound optional payload names no declaration and so depends
            # on no parameter. A bound one is a structure or a type; each kind
            # keeps its own root-parameter dependency table.
            if binding['isNull']:
                continue
            declKey = binding['structureKey']
            if binding['kind'] == 'types':
                if self.data['types'][declKey]['isParameterizable']:
                    paramKeys |= set(self.typeParamDeps[declKey])
            elif self.data['structures'][declKey]['isParameterizable']:
                paramKeys |= set(self.structureParamDeps[declKey])
        if not paramKeys:
            return True
        return all(self._paramValueAtEnd(parentConfigSelection, key)
                   == self._paramValueAtEnd(childConfigSelection, key)
                   for key in paramKeys)

    def getBDCrossInterfaceBinds(self, ret):
        # projectCreate.validatePorts() performs the expensive structural
        # compatibility checks. This view pass only records already-valid
        # semantic facts so language templates do not need to re-walk raw
        # project tables to discover cross-interface binds.
        def blockHasOwnParams(typeKey):
            return bool(self.data['blocks'][typeKey].get('params'))

        def resolveInstanceConfig(instanceData):
            typeKey = instanceData['instanceTypeKey']
            blockRow = self.data['blocks'][typeKey]
            if not blockRow['isParameterizable']:
                return None
            # Foreign-aware selection (owner-qualified name for the consumer's
            # own assembler-declared variant); the thunker payload must spell the
            # exact same Config type the child instance is cast to. Neutral
            # selection only; the template spells the struct name.
            return self._resolveInstanceConfigFields(instanceData)

        def resolveConnectionConfig(connVal, excludeEndKeys):
            # Elect the Config that types this connection's channel: a
            # leaf-parameterizable end wins over a transit one, and dst wins a
            # tie. The excluded ends are the ones an adapter will bridge, which
            # must not type the channel they are bridged onto.
            leafChoice = None
            transitChoice = None
            for endKey, endData in (connVal.get('ends', {}) or {}).items():
                if endKey in excludeEndKeys:
                    continue
                instKey = endData.get('instanceKey')
                if not instKey:
                    continue
                instData = self.data['instances'].get(instKey)
                if not instData:
                    continue
                typeKey = instData['instanceTypeKey']
                configSelection = resolveInstanceConfig(instData)
                if not configSelection:
                    continue
                if blockHasOwnParams(typeKey):
                    # Match channel typing: prefer dst when both ends are
                    # leaf-parameterizable and therefore disagree.
                    if leafChoice is None or endData.get('direction') == 'dst':
                        leafChoice = configSelection
                elif transitChoice is None:
                    transitChoice = configSelection
            return leafChoice or transitChoice

        def buildThunkerView(parentInterface, childInterface, parentConfigSelection, childConfigSelection):
            # The parser writes the qualified interface_defs key onto every
            # interfaces row, so the definition that types an interface is a
            # direct lookup from either end of the bind.
            interfaceType = parentInterface['interfaceType']
            interfaceDef = self.data['interface_defs'][parentInterface['interfaceTypeKey']]
            channelType = interfaceDef['sc_channel']['type']

            # Each side contributes its own interface's full ordered bindings,
            # tagged with the side it came from and the neutral Config selection
            # that types its structures. Both groups stay in interface_defs
            # declaration order; the argument order a particular thunker template
            # requires is spelled by the language layer that emits it.
            parentBindings = self.getIntfParamBindings(
                interfaceDef, parentInterface['structures'])
            if not parentBindings:
                return None
            childBindings = self.getIntfParamBindings(
                self.data['interface_defs'][childInterface['interfaceTypeKey']],
                childInterface['structures'])

            def payloadEntry(side, binding, configSelection):
                return {
                    'side': side,
                    'structureType': binding['structureType'],
                    'datatype': binding['datatype'],
                    'structure': binding['structure'],
                    'structureKey': binding['structureKey'],
                    'kind': binding['kind'],
                    'isOptional': binding['isOptional'],
                    'isNull': binding['isNull'],
                    'defaultWidth': binding['defaultWidth'],
                    'configSelection': configSelection,
                }

            payloads = ([payloadEntry('parent', b, parentConfigSelection) for b in parentBindings]
                        + [payloadEntry('child', b, childConfigSelection) for b in childBindings])

            def payloadSignature(payload):
                # Neutral storage description of one bound payload; None when
                # unbound or not statically decidable, which refuses the pair.
                if payload['isNull']:
                    return None
                if payload['kind'] == 'types':
                    typeInfo = self.data['types'][payload['structureKey']]
                    if typeInfo['enum']:
                        return ('enum', payload['structureKey'])
                    return self.typeStorage(typeInfo)
                return self.structureStorageSignature(payload['structureKey'])

            def payloadCopy(parentPayload, childPayload):
                # 'direct' when the two declarations emit identical member
                # storage, so the payload crosses whole. 'fields' when two
                # structures without a datapath field have the same field names,
                # nesting and array extents at their own ends, so the generated
                # assignFrom() copies field by field. 'packed' otherwise.
                parentSignature = payloadSignature(parentPayload)
                if parentSignature is not None and parentSignature == payloadSignature(childPayload):
                    return 'direct'
                # make db pairs a type only with a type.
                if parentPayload['kind'] == 'types':
                    return 'packed'
                parentKey = parentPayload['structureKey']
                childKey = childPayload['structureKey']
                if self.structureHasDatapath(parentKey) or self.structureHasDatapath(childKey):
                    return 'packed'
                parentFields = self.structureFieldSignature(parentKey, parentPayload['configSelection'])
                if parentFields is not None and parentFields == self.structureFieldSignature(
                        childKey, childPayload['configSelection']):
                    return 'fields'
                return 'packed'

            # One mode per REQUIRED parameter, in declaration order: the thunker
            # templates take exactly that many positional payloadCopy arguments.
            # The comparisons are structural because the two ends may be the
            # same declaration instantiated at differing Configs. Optional
            # payloads carry no mode; the template decides their copy from the
            # C++ types themselves, since identical spellings on both sides are
            # identical storage.
            parentByType = {p['structureType']: p for p in payloads if p['side'] == 'parent'}
            childByType = {p['structureType']: p for p in payloads if p['side'] == 'child'}
            payloadPairs = []
            for binding in parentBindings:
                if binding['isOptional']:
                    continue
                parentPayload = parentByType[binding['structureType']]
                childPayload = childByType[binding['structureType']]
                payloadPairs.append({
                    'parent': parentPayload,
                    'child': childPayload,
                    'payloadCopy': payloadCopy(parentPayload, childPayload),
                })

            return {
                'protocol': interfaceType,
                'channelType': channelType,
                'payloads': payloads,
                'payloadPairs': payloadPairs,
            }

        addressBusInterfaceTypes = {
            row['interface_type']
            for row in self.data['interface_defs'].values()
            if row['addressBus']
        }

        def registerBusChildBind(childBlockKey, portName):
            # A routed leaf's register-bus ingress is not declared in
            # `ports:`. Its child interface is read from the leaf-to-handler
            # connectionMap the post-parse pass emitted (block: this leaf,
            # port: the leaf-side register-bus port), so projectOpen reads the
            # resolved design rather than the leaf's parse-time `registerPorts:`
            # construct. The addressBus filter keeps a datapath connectionMap on
            # the same leaf from being mistaken for the register bus.
            for cm in self.data['connectionMaps'].values():
                if cm['blockKey'] != childBlockKey or cm['port'] != portName:
                    continue
                interfaceKey = cm['interfaceKey']
                ifaceRow = self.data['interfaces'][interfaceKey]
                if ifaceRow['interfaceType'] in addressBusInterfaceTypes:
                    return interfaceKey
            return None

        def declaredChildInterfaceKey(instanceKey, portName):
            # The interface an end's own block declares for this port. An end that
            # declares none takes the connection's own interface top-down, so the
            # junction has a single payload type.
            instanceData = self.data['instances'][instanceKey]
            return (self.getBDDeclaredPortInterfaceKey(instanceKey, portName)
                    or registerBusChildBind(instanceData['instanceTypeKey'], portName))

        def channelParentConfig(connVal, parentInterfaceKey):
            # The Config the channel is emitted at. An end that declares its own
            # interface is adapted regardless, so only the other ends elect it.
            adapted = set()
            for endKey, endData in (connVal.get('ends') or {}).items():
                childInterfaceKey = declaredChildInterfaceKey(
                    endData['instanceKey'], endData['portName'])
                if childInterfaceKey and childInterfaceKey != parentInterfaceKey:
                    adapted.add(endKey)
            return resolveConnectionConfig(connVal, adapted)

        def annotate(connVal, endKey, instanceKey, portName, instanceName, inferredDirection,
                     parentConfigOverride=None):
            if connVal['_context'] == '_global':
                return None
            parentInterfaceKey = connVal['interfaceKey']
            parentInterface = self.data['interfaces'][parentInterfaceKey]
            parentInterfaceName = parentInterface['interface']
            instanceData = self.data['instances'][instanceKey]
            childBlockKey = instanceData['instanceTypeKey']
            childBlock = self.data['blocks'][childBlockKey]
            # The declared port supplies the end's direction; its interface is
            # resolved through the shared helper so the register-bus ingress of
            # a routed leaf reaches the same answer here as in the election
            # above.
            declaredPort = (childBlock['ports'] or {}).get(portName)
            childInterfaceKey = declaredChildInterfaceKey(instanceKey, portName)
            if not childInterfaceKey:
                return None
            declaredDirection = declaredPort['direction'] if declaredPort else None
            childInterface = self.data['interfaces'][childInterfaceKey]
            childInterfaceName = childInterface['interface']
            childConfigSelection = resolveInstanceConfig(instanceData)
            # For a pruned tb/DUT boundary the up-side (parent) end is the
            # excluded DUT instance, no longer present in connVal['ends']; its
            # Config is supplied explicitly. Otherwise the parent Config is the
            # one the connection's surviving unadapted ends elect.
            if parentConfigOverride is not None:
                parentConfigSelection = parentConfigOverride
            else:
                parentConfigSelection = channelParentConfig(connVal, parentInterfaceKey)
            if self.bindsDirectly(parentInterface, childInterfaceKey,
                                  parentConfigSelection, childConfigSelection):
                return None
            thunkerView = buildThunkerView(
                parentInterface, childInterface, parentConfigSelection, childConfigSelection)
            if not thunkerView:
                return None
            # The thunker member types reference the child interface's
            # structures, so the surrounding container must include the child
            # interface's defining context. getBDConnections only gathers
            # structures from the connection's parent interface; absent this
            # annotation, generated containers carrying cross-interface thunker
            # members would miss the <childContext>Config.h include.
            self.getBDGetIntfStructs(ret, intfData=childInterface)
            return {
                'endKey': endKey,
                'instanceKey': instanceKey,
                'instance': instanceName,
                'childBlockKey': childBlockKey,
                'childBlock': childBlock['block'],
                'portName': portName,
                'direction': declaredDirection or inferredDirection or 'dst',
                'parentInterfaceKey': parentInterfaceKey,
                'parentInterface': parentInterfaceName,
                'parentInterfaceType': parentInterface['interfaceType'],
                'childInterfaceKey': childInterfaceKey,
                'childInterface': childInterfaceName,
                'childInterfaceType': childInterface['interfaceType'],
                'childVariant': instanceData['variant'],
                'thunker': thunkerView,
            }

        for connVal in ret['connections'].values():
            crossInterfaceEnds = []
            for endKey, endVal in connVal.get('ends', {}).items():
                bind = annotate(
                    connVal,
                    endKey,
                    endVal['instanceKey'],
                    endVal['portName'],
                    endVal['instance'],
                    endVal['direction'],
                )
                if bind:
                    endVal['crossInterface'] = bind
                    crossInterfaceEnds.append(bind)
            if crossInterfaceEnds:
                connVal['crossInterfaceEnds'] = crossInterfaceEnds

        # Pruned connections are the tb/DUT boundary connections getBDConnections
        # moved out of `connections` because their DUT end is an excluded
        # instance (--excludeInst). Their surviving (contained) end can still be a
        # cross-interface bind whose declared port interface differs from the
        # connection interface; without classifying it the tbExternal would bind
        # the surviving instance port to the inherited DUT-boundary port unadapted.
        # Classification runs here (after the prune at getBDConnections) over the
        # surviving ends only, attaching the same crossInterfaceEnds annotation the
        # connectDouble path produces so the thunker emission carries to the
        # boundary.
        for connVal in ret['prunedConnections'].values():
            crossInterfaceEnds = []
            for endKey, endVal in connVal.get('ends', {}).items():
                bind = annotate(
                    connVal,
                    endKey,
                    endVal['instanceKey'],
                    endVal['portName'],
                    endVal['instance'],
                    endVal['direction'],
                    parentConfigOverride=connVal['excludedEndConfig'],
                )
                if bind:
                    endVal['crossInterface'] = bind
                    crossInterfaceEnds.append(bind)
            if crossInterfaceEnds:
                connVal['crossInterfaceEnds'] = crossInterfaceEnds

        # Also walk connection-port views so block views whose only
        # exposure to a cross-interface bind is via the boundary port
        # (i.e. the consumer-side end appears only in connectionPorts,
        # not in `connections`) still observe the annotation. Without
        # this pass the consumer's port generation in getBDPorts cannot
        # detect that the port should be typed by the child's declared
        # interface rather than the parent connection's interface.
        for connVal in ret.get('connectionPorts', {}).values():
            crossInterfaceEnds = []
            for endKey, endVal in connVal.get('ends', {}).items():
                if 'crossInterface' in endVal:
                    crossInterfaceEnds.append(endVal['crossInterface'])
                    continue
                bind = annotate(
                    connVal,
                    endKey,
                    endVal['instanceKey'],
                    endVal['portName'],
                    endVal['instance'],
                    endVal['direction'],
                )
                if bind:
                    endVal['crossInterface'] = bind
                    crossInterfaceEnds.append(bind)
            if crossInterfaceEnds and not connVal.get('crossInterfaceEnds'):
                connVal['crossInterfaceEnds'] = crossInterfaceEnds

        for connMap in ret['connectionMaps'].values():
            bind = annotate(
                connMap,
                '',
                connMap['instanceKey'],
                connMap['instancePortName'],
                connMap['instance'],
                connMap['direction'],
            )
            if bind:
                connMap['crossInterface'] = bind
                connMap['crossInterfaceEnds'] = [bind]

    connMapping = { 'connectDouble': ['connections', 'registerConnections'],
                    'connectSingle': ['connectionMaps', 'memoryConnections'] }

    def getBDChannelConfigOverrides(self, ret):
        # Annotate every emitted channel with the SystemC Config override
        # the connected leaf-parameterizable end implies. Templates read
        # `configOverride` directly through `sc_struct_type_name` and do
        # not re-walk instance / variant / parameter tables. Runs after
        # `getBDCrossInterfaceBinds` so cross-interface ends are excluded
        # from the override selection.
        for source in ('connections', 'registerConnections'):
            for connVal in ret[source].values():
                connVal['configOverride'] = self._resolveConnectionConfigOverride(connVal)

    def getBDConnectionsFinal(self, ret):
        # deduplicate the channels
        duplicateCheck = dict()
        duplicateList = []
        for connType, connSources in self.connMapping.items():
            for connSource in connSources:
                ret[connType][connSource] = dict()
                for conn, connVal in ret[connSource].items():
                    channel = connVal['interfaceName']
                    index = 0
                    if channel in duplicateCheck:
                        if connVal['interfaceKey'] != duplicateCheck[channel]['connInfo']['interfaceKey']:
                            printError(f"Connection {conn} in {connSource} has the same channel name {channel} as another connection but different interface types "
                                       f"{self.data['interfaces'][connVal['interfaceKey']]['interfaceType']} and "
                                       f"{self.data['interfaces'][duplicateCheck[channel]['connInfo']['interfaceKey']]['interfaceType']}. Please rename one of the channels")
                            exit(warningAndErrorReport())
                        if connType != duplicateCheck[channel]['connType'] or connSource != duplicateCheck[channel]['connSource']:
                            printError(f"Connection {conn} in {connSource} has the same channel name {channel} as another connection but different connection types "
                                       f"{connType} and {duplicateCheck[channel]['connType']}. Please rename one of the channels")
                            exit(warningAndErrorReport())
                        count = duplicateCheck[channel]['count']
                        if count == 1:
                            duplicateList.append(channel)
                        duplicateCheck[channel]['conns'][conn] = count
                        index = count
                        duplicateCheck[channel]['count'] = count + 1
                    else:
                        duplicateCheck[channel] = {'connType': connType, 'connSource': connSource, 'connInfo': connVal, 'conns': {conn: 0}, 'count': 1}
                    # A register array's channel is an array; a child end
                    # carries the element it binds in indexValue.
                    isArray = connSource == 'registerConnections' and connVal['countValue'] is not None
                    connVal['arrayCount'] = connVal['count'] if isArray else None
                    connVal['arrayCountValue'] = connVal['countValue'] if isArray else None
                    ret[connType][connSource][conn] = dict(connVal)
                    ret[connType][connSource][conn]['channelCount'] = 1
                    ret[connType][connSource][conn]['channelIndex'] = index
        for channel in duplicateList:
            connType = duplicateCheck[channel]['connType']
            connSource = duplicateCheck[channel]['connSource']
            channelCount = duplicateCheck[channel]['count']
            for conn, connDisambiguate in duplicateCheck[channel]['conns'].items():
                ret[connType][connSource][conn]['channelCount'] = channelCount
        for connSource in self.connMapping['connectDouble']:
            for connVal in ret['connectDouble'][connSource].values():
                connVal['endsPerChannel'] = self._endsPerChannel(connVal)
                connVal['srcEndsPerElement'] = self._srcEndsPerElement(connVal)

    @staticmethod
    def _endsPerChannel(connVal):
        """The most ends one channel binds. An end with an indexValue binds
        one element of an array channel and an end without binds every
        element, so an array's elements may each have two ends while the
        array has more."""
        if connVal['arrayCountValue'] is None:
            return len(connVal['ends'])
        return max(sum(1 for end in connVal['ends'].values() if end['indexValue'] in (None, k))
                   for k in range(connVal['arrayCountValue']))

    @staticmethod
    def _srcEndsPerElement(connVal):
        """The src ends of each element of a channel, one entry for a scalar
        channel. An ro array split by index rows has a different child driving
        each element, and a child left out of a testbench External still names
        the source of its element."""
        if connVal['arrayCountValue'] is None:
            return [[end for end in connVal['ends'].values() if end['direction'] == 'src']]
        ends = [*connVal['ends'].values(), *connVal['excludedRegisterEnds'].values()]
        return [[end for end in ends if end['direction'] == 'src' and end['indexValue'] in (None, k)]
                for k in range(connVal['arrayCountValue'])]


    def getBDPorts(self, ret):
        # iterate through the port definitions to deduplicate
        ports = dict()
        newPorts = dict()
        for conn, connVal in ret['connectionPorts'].items():
            for end, endVal in connVal['ends'].items():
                portName = endVal['portName']
                self.getBDAddPort(ports, newPorts, portName, endVal)
                temp = dict(connVal, **ports[portName])
                # When this end has a bottom-up declared port whose interface
                # differs from the connection's (a cross-interface bind), the
                # port itself is typed by the child's declared interface.
                # Channel typing remains the connection's parent interface;
                # the per-protocol thunker bridges the two. Without this swap,
                # the consumer's port would emit with the producer's structure
                # type.
                crossBind = endVal.get('crossInterface')
                if crossBind and crossBind.get('childInterfaceKey'):
                    temp['connection']['interfaceKey'] = crossBind['childInterfaceKey']
                    self.getBDGetIntfStructs(ret, intfKey=crossBind['childInterfaceKey'])
                else:
                    temp['connection']['interfaceKey'] = connVal['interfaceKey']
                    self.getBDGetIntfStructs(ret, intfKey=connVal['interfaceKey'])
                ports[portName] = temp
        for portRow in ports.values():
            self._stampPortArray(portRow, False)
            domainClock = self.getBDPortDomain(ret, portRow['name'])
            self._stampPortDomain(ret, portRow, domainClock)
        ret['ports']['connections'] = dict(ports)
        portTypes = {'connectionMapPorts': {'dest': 'connectionMaps', 'portName': 'instancePortName'},
                     'registerPorts': {'dest': 'registers', 'portName': 'register'},
                     'memoryPorts': {'dest': 'memories', 'portName': 'memory'}}
        for connType, portType in portTypes.items():
            newPorts = dict()
            for conn, connVal in ret[connType].items():
                self.getBDAddPort(ports, newPorts, connVal[portType['portName']], connVal)
            for portRow in newPorts.values():
                self._stampPortArray(portRow, connType == 'registerPorts')
                # A connectionMapPorts row's name is this block's own port
                # name (instancePortName), which is what portDomains is keyed by.
                domainClock = self.getBDPortDomain(ret, portRow['name'])
                self._stampPortDomain(ret, portRow, domainClock)
            ret['ports'][portType['dest']] = dict(newPorts)
        # The size a connection override gives the port's channel in
        # <block>Channels, or None to keep the interface's maxTransferSize.
        for group in ret['ports'].values():
            for portRow in group.values():
                sizes = self.portTransferSizes.get((ret['qualBlock'], portRow['name']))
                portRow['channelTransferSize'] = sizes['channelBytes'] if sizes else None

    def _stampPortArray(self, portRow, isRegisterPort):
        """A port that takes a whole register array is an array of interfaces.
        arrayCount is the count as the YAML spells it when every owner names
        the same count, otherwise the resolved integer. arrayCountValue is
        always the resolved integer. Both are None for any other port. A
        Verilator top pin is a scalar or a packed vector, so pinPrefixes
        names the flat pin set of each interface the port carries: the port
        name, or <port>_<k> for element k of an array."""
        connection = portRow['connection']
        isArray = (isRegisterPort and connection['countValue'] is not None
                   and not connection['isElementPort'])
        portRow['arrayCount'] = connection['count'] if isArray else None
        portRow['arrayCountValue'] = connection['countValue'] if isArray else None
        portRow['pinPrefixes'] = ([f"{portRow['name']}_{k}" for k in range(connection['countValue'])]
                                  if isArray else [portRow['name']])

    def _stampPortDomain(self, ret, portRow, domainClock):
        """Stamp a boundary port's domainClock/domainReset. The block's own
        register-bus port (ret['registerBusPort']) takes
        registerClock/registerReset instead: a registerPorts: reset: picks
        one of several unmarked resets on the bus clock, which the
        clock's shared selectedReset cannot express. A generated router is
        single-clock and runs entirely on its bus clock and reset, so every
        one of its ports takes busClockPort/busResetPort, which honour an
        addressBlock: reset: that differs from the clock's selected reset.
        """
        if ret['addressDecode']['isRegBusRouter']:
            portRow['domainClock'] = ret['busClockPort']
            portRow['domainReset'] = ret['busResetPort']
        elif portRow['name'] == ret['registerBusPort']:
            portRow['domainClock'] = ret['registerClock']
            portRow['domainReset'] = ret['registerReset']
        elif not ret['clocks']:
            portRow['domainClock'] = ret['wrapperClocks'][0]['clock']
            portRow['domainReset'] = ret['wrapperResets'][0]['reset']
        else:
            portRow['domainClock'] = domainClock
            portRow['domainReset'] = self.getBDPortDomainReset(ret, domainClock)

    def getBDPortDomain(self, ret, portName):
        """The block's OWN clock that its port `portName` lies in,
        in rule order:

        1. `ret['qualBlock']`'s own `ports:`/`registerPorts:`/
           `addressBlock:` row for `portName`, when it authors clock:
           explicitly - block-local. A reaching connection's clock: must
           agree with it, and so must a `ports:` boundary port's derived
           clock (rule 2); clockTree.build() rejects either disagreement.
        2. The persisted fact clockTree.build() computed (the non-schema
           portDomains table), keyed by the block's own port name: a
           connectionMaps: boundary port's inside-out derived clock, or a
           top-down port's block clock collected from every connection
           reaching it.
        3. Otherwise the block default clock: a declared port naming no
           clock:, a port reached only through a connectionMaps: row with
           no connection and no declaration, or a register/memory accessor
           port.
        """
        return self.portDomainClock(ret['qualBlock'], portName)

    def portDomainClock(self, blockKey, portName):
        # getBDPortDomain for any block, outside its own view.
        declaredRow = clockTree.declaredPortRow(self.data['blocks'][blockKey], portName)
        if declaredRow is not None and declaredRow['clock']:
            return declaredRow['clock']
        # clockTree.build() reports every boundary port it cannot derive, so
        # a boundary port reaching this view always has a row.
        persistedClocks = {row['portName']: row['domainClock']
                           for row in self.data['portDomains'].get(blockKey, [])}
        if portName in persistedClocks:
            return persistedClocks[portName]
        # A block with no clock has no blockClocksResets row and no default.
        if blockKey not in self.data['blockClocksResets']:
            return None
        return next(row['itemKey'] for row in self.data['blockClocksResets'][blockKey]
                    if row['kind'] == 'clock' and row['isDefault'])

    def getBDPortDomainReset(self, ret, clockName):
        """The selected reset of a boundary port's domain clock.

        A reset belongs to a block, not to a connection, but it is released on
        one clock, so the reset a port's BFM uses is the SELECTED reset of the
        port's own clock - the block's declared default on that clock, or
        its sole candidate - computed once by
        clockTree.build() and carried on the clock row
        itself (getBDClocksResets). clockName is a member of the block's own
        clock set, because getBDPortDomain returns one; that clock may have no
        selected reset (a domain with no reset at all), in which
        case there is none to bind here either. `_stampPortDomain` overrides
        this result for the block's own register-bus port and every router port.
        """
        return next(row['selectedReset'] for row in ret['clocks']
                    if row['clock'] == clockName)

    def getBDAddPort(self, ports, newPorts, portName, connVal):
        instanceKey = connVal.get('instanceKey', 'parent')
        if portName not in ports:
            ports[portName] = dict()
            ports[portName]['connection'] = dict(connVal)
            ports[portName]['instance'] = {instanceKey: 0}
            ports[portName]['name'] = portName
            ports[portName]['direction'] = connVal.get('direction', 'src') # default to src for memory case
            newPorts[portName] = dict(ports[portName])
        else:
            if instanceKey in ports[portName]['instance']:
                printError(f"Duplicate port definition found for {portName} instance {instanceKey}")
                exit(warningAndErrorReport())
            else:
                ports[portName]['instance'][instanceKey] = 0

    def _resolveRouterUpstreamInterface(self, blockRow, upstreamPort):
        # Look up the interface bound to the router's upstream port.
        # New-schema routers do not author `ports:` for their upstream
        # port. The router's addressBlock names the addressBus interface
        # by port convention, and multiple APB-shaped interfaces may be
        # visible in the router's load-time scope.
        ports = blockRow.get('ports') or {}
        portRow = ports.get(upstreamPort)
        if portRow is not None:
            return portRow.get('interface')

        routerContext = blockRow['_context']
        # interface_defs is flat-keyed in projectOpen (keyed by
        # interface_typeKey); each value is the row directly.
        addressBusTypes = set()
        for row in self.data.get('interface_defs', {}).values():
            if isinstance(row, dict) and row.get('addressBus'):
                addressBusTypes.add(row.get('interface_type'))
        for context in self.yamlContext.get(routerContext, {}):
            ifaceRow = self.data.get('interfaces', {}).get(f"{upstreamPort}/{context}")
            if (
                ifaceRow
                and ifaceRow.get('interfaceType') in addressBusTypes
            ):
                return ifaceRow.get('interface')
        ifaceRow = self.data.get('interfaces', {}).get(f"{upstreamPort}/_a2csystem")
        if (
            ifaceRow
            and ifaceRow.get('interfaceType') in addressBusTypes
        ):
            return ifaceRow.get('interface')
        return None

    def _registerBusInterfacePort(self, ret):
        # Returns (interfaceName, portName) for the block's register-bus
        # surface, read from the design projectCreate produced. Routers
        # source the port from addressBlock.upstreamPort. Synthesised
        # register handlers (isRegHandler) and routed leaves both read the
        # leaf-to-handler connectionMap the post-parse pass emitted — the
        # handler from its instance side, the leaf from its block side.
        # `registerPorts:` is a parse-time construct that projectCreate
        # consumes to infer this connectivity; projectOpen does not read it.
        qualBlock = ret['qualBlock']
        blockRow = self.data['blocks'][qualBlock]
        addressBlock = blockRow.get('addressBlock')

        if ret['addressDecode']['isRegBusRouter'] and addressBlock:
            port = addressBlock['upstreamPort']
            interface = self._resolveRouterUpstreamInterface(blockRow, port)
            return interface, port

        if blockRow.get('isRegHandler'):
            # The synthesised handler block does not author
            # `registerPorts:` (that map is reserved for user-authored
            # leaf declarations). Its register-bus interface and port
            # come from the leaf-to-handler connectionMap that the
            # post-parse pass emitted: `block:` names the owning leaf,
            # `instance:` names this handler instance, `interface:`
            # carries the leaf-scoped register-bus interface, and
            # `instancePortName` carries the handler's port name, the
            # leaf's own register-bus port name. The
            # connectionMap's `port:` field is the leaf-side port of the
            # same name, read for the leaf's view, not the handler's.
            for cm in self.data.get('connectionMaps', {}).values():
                instKey = cm.get('instanceKey')
                if not instKey:
                    continue
                instRow = self.data['instances'].get(instKey)
                if instRow is None:
                    continue
                if instRow.get('instanceTypeKey') != qualBlock:
                    continue
                interface = cm.get('interface')
                port = cm.get('instancePortName') or cm.get('instancePort') or interface
                if interface:
                    return interface, port

        # A routed leaf reads its register-bus interface and port from the
        # leaf-to-handler connectionMap the post-parse pass emitted (block:
        # this leaf). This is the same row whether the leaf authored
        # registerPorts: or had its register bus inferred from the serving
        # router — projectOpen reads the resolved design, not the authored
        # construct.
        return self._leafRegisterBusFromHandlerMap(qualBlock)

    def _leafRegisterBusFromHandlerMap(self, qualBlock):
        # Read the (interface, port) the post-parse pass resolved onto a
        # routed leaf's leaf-to-handler connectionMap: the map whose `block:`
        # is this leaf and whose instance is its synthesised register
        # handler. A leaf can also map an address-bus data path to a child,
        # so the handler instance, not the interface type, picks the map.
        # Returns None when the leaf has no synthesised register handler.
        for cm in self.data['connectionMaps'].values():
            if cm['blockKey'] != qualBlock or not cm['instanceKey']:
                continue
            instRow = self.data['instances'][cm['instanceKey']]
            if not self.data['blocks'][instRow['instanceTypeKey']]['isRegHandler']:
                continue
            interface = self.data['interfaces'][cm['interfaceKey']]['interface']
            return interface, cm['port'] or interface
        return None

    def getBDAddressBlockView(self, ret):
        qualBlock = ret['qualBlock']
        blockRow = self.data['blocks'][qualBlock]

        # Router blocks expose their authored addressBlock through this view;
        # isRegBusRouter is true only when the block authors addressBlock:.
        # Non-router blocks see no addressBlock.
        if not ret['addressDecode'].get('isRegBusRouter'):
            return

        ret['addressBlock'] = dict(blockRow['addressBlock'])

    def getBDAddressBus(self, ret):
        if ret['addressDecode']['isRegBusRouter'] or ret['addressDecode']['hasDecoder']:
            ret['addressDecode']['registerBusStructs'] = dict()
            (interfaceName, portName) = self._registerBusInterfacePort(ret)
            # registerBusInterface names the interface definition used
            # for type/structure lookup. registerBusPort names the port
            # object templates bind or read on the block-data view.
            ret['addressDecode']['registerBusInterface'] = interfaceName
            ret['addressDecode']['registerBusPort'] = portName
            interfaceInfo = [x for x in self.data['interfaces'].values() if x.get('interface') == interfaceName]
            if not interfaceInfo:
                printError(f"Register Bus Interface {interfaceName} does not match any yaml"
                           f"defined interface definitions. This is necessary to define what interface type is used for registers")
                exit(warningAndErrorReport())
            for regIf in interfaceInfo:
                for item in regIf['structures']:
                    ret['addressDecode']['registerBusStructs'].update(
                        { item['structureType'] :
                          {'structure': item['structure'], 'structureKey': item['structureKey']} } )
                # The protocol facts the router and handler templates need:
                # the SystemC channel name prefix and the SV front end.
                intfDef = self.data['interface_defs'][regIf['interfaceTypeKey']]
                ret['addressDecode']['registerBusChannelType'] = intfDef['sc_channel']['type']
                ret['addressDecode']['registerBusSvFrontEnd'] = intfDef['svRegBusFrontEnd']

    def getBDTimeouts(self, ret):
        # The block's timeouts: rows, in declaration order. A count that names
        # a constant or exceeds 1 makes the row an array of timers.
        ret['timeouts'] = [dict(row, isArray=row['count'] != '' and (bool(row['countKey']) or row['count'] > 1))
                           for row in (ret['blockInfo']['timeouts'] or {}).values()]

    def getBDIncludes(self, ret):
        sourceContexts = self.extractContext(ret['temp']['structs'], ret['temp']['consts'])
        sourceContexts.update(ret['temp']['typeContexts'])
        for sourceContext in sourceContexts:
            if sourceContext not in self.specialContexts:
                ret['includeContext'][sourceContext] = 0

        # A parameterizable block emits its FULL module-local parameterized-decl
        # set (e.g. video_bayer_t), which can redeclare a context type that
        # transitively references a type in ANOTHER package (video_bayer_t ->
        # video_frame_t in isp_types). That other package is imported, not
        # redeclared, but nothing on the register/port surface references it
        # directly, so it would be dropped from the import/include list. Pull in
        # the contexts reachable from the decl-set struct keys via the same
        # recursive extractContext walk; over-inclusion is a harmless extra import.
        declStructs = dict()
        for decl in ret['parameterizedDecls']:
            if decl['declKind'] == 'structure':
                declStructs[decl['declKey']] = 0
        for sourceContext in self.extractContext(declStructs, dict()):
            if sourceContext not in self.specialContexts:
                ret['includeContext'][sourceContext] = 0

        classStructs = dict()
        classTypeContexts = dict()
        classConsts = dict()

        def addStructKey(structKey):
            if structKey:
                classStructs[structKey] = 0

        def addStructOrTypeKey(kind, structKey):
            # An interface-declared payload's structureKey names either a
            # 'structures' or a 'types' row. extractContext only knows how to
            # recurse a structures row, so a type payload's own context is
            # recorded directly instead of being handed to it.
            if not structKey:
                return
            if kind == 'types':
                classTypeContexts[self.datatypeRef('types', structKey)['context']] = 0
            else:
                addStructKey(structKey)

        def addConstKey(constKey):
            if constKey:
                classConsts[constKey] = 0

        def addInterfaceStructs(intfKey):
            if not intfKey:
                return
            intfData = self.data['interfaces'].get(intfKey)
            if not intfData:
                return
            for structInfo in intfData.get('structures', []) or []:
                addStructOrTypeKey(structInfo['structureKind'], structInfo.get('structureKey'))

        for regData in ret.get('registers', {}).values():
            if regData.get('regType') != 'memory':
                addStructKey(regData.get('structureKey'))
            else:
                addStructKey(regData.get('structureKey'))
                addStructKey(regData.get('addressStructKey'))
                addConstKey(regData.get('wordLinesKey'))

        for memData in ret.get('memories', {}).values():
            addStructKey(memData.get('structureKey'))
            addConstKey(memData.get('wordLinesKey'))

        for memData in ret.get('memoryConnections', {}).values():
            addStructKey(memData.get('structureKey'))
            addStructKey(memData.get('addressStructKey'))

        for timeout in ret['timeouts']:
            addConstKey(timeout['countKey'])

        for channelGroup in ret.get('connectDouble', {}).values():
            for connData in channelGroup.values():
                addInterfaceStructs(connData.get('interfaceKey'))
                addStructKey(connData.get('structureKey'))
                addStructKey(connData.get('addressStructKey'))
                for crossBind in connData.get('crossInterfaceEnds', []):
                    for payload in crossBind['thunker']['payloads']:
                        addStructOrTypeKey(payload['kind'], payload['structureKey'])

        for connMapData in ret.get('connectionMaps', {}).values():
            for crossBind in connMapData.get('crossInterfaceEnds', []):
                for payload in crossBind['thunker']['payloads']:
                    addStructOrTypeKey(payload['kind'], payload['structureKey'])

        if ret['addressDecode'].get('isRegBusRouter') or ret['addressDecode'].get('hasDecoder'):
            # The router's upstream interface determines the register-bus
            # structures pulled into the class declaration. Walk the resolved
            # interface rather than the global table directly.
            regBusInterface = ret['addressDecode'].get('registerBusInterface')
            if regBusInterface:
                for intfData in self.data['interfaces'].values():
                    if intfData.get('interface') == regBusInterface:
                        for item in intfData.get('structures', []) or []:
                            addStructOrTypeKey(item['structureKind'], item.get('structureKey'))

        classContexts = self.extractContext(classStructs, classConsts)
        classContexts.update(classTypeContexts)
        for sourceContext in ret['includeContext']:
            if sourceContext in classContexts and sourceContext not in self.specialContexts:
                ret['classIncludeContext'][sourceContext] = 0
        for sourceContext in classContexts:
            if sourceContext not in ret['classIncludeContext'] and sourceContext not in self.specialContexts:
                ret['classIncludeContext'][sourceContext] = 0

        # The parent's TU names child Configs (`ipLeafBase<...Config>`), so each
        # parameterizable child's context stays in scope.
        for inst_data in (ret.get('subBlockInstances') or {}).values():
            type_key = inst_data.get('instanceTypeKey')
            if not type_key:
                continue
            child_block = self.data.get('blocks', {}).get(type_key)
            if not child_block:
                continue
            if not child_block.get('isParameterizable', False):
                continue
            child_context = child_block['_context']
            if child_context and child_context not in self.specialContexts:
                ret['includeContext'][child_context] = 0

    def getBDInterfaceDefs(self, ret):
        """Collect the interface definition behind every interface type in the block.

        Register rows are typed by an alias (`reg_ro`, `reg_rw`, `reg_ext`,
        `reg_memory`) declared through an interface definition's `mappedFrom`.
        Map each alias to its canonical interface type so 'reg_ro' renders
        through 'status', and add that canonical type to the block's interface
        types so its definition is collected below.
        """
        all_interface_defs = self.data['interface_defs']
        type_mappings = dict()
        for qual_key, intf_def in all_interface_defs.items():
            for mapping in (intf_def['mappedFrom'] or {}).values():
                mapped_type = mapping['mapped_type']
                if mapped_type in ret['temp']['registerInterfaceTypes']:
                    type_mappings[mapped_type] = intf_def['interface_type']
                    ret['interfaceTypes'][intf_def['interface_type']] = qual_key
        ret['interface_type_mappings'] = type_mappings
        for intf_type, qual_key in ret['interfaceTypes'].items():
            ret['interface_defs'][intf_type] = all_interface_defs[qual_key]

    def getBDEffectiveBackpressure(self, ret):
        """Annotate every channel the block's generated code builds, and every
        boundary port, with effectiveBackpressure: true when the interface is
        elastic and every port the channel joins lets the consumer stall the
        producer.

        A boundary port's value, which the <block>Channels constructor uses,
        sees only the block's own port. The peers a testbench or tandem shell
        binds to the other side are not in this view. A pruned connection's
        value counts the excluded DUT end as well as the surviving ends. A
        connectionMap row describes the channel a thunker or a testbench
        External builds between the child port and the parent port.
        """
        for group in ret['connectDouble'].values():
            for connVal in group.values():
                intfDef = self._viewInterfaceDef(ret, connVal)
                # A register connection names an interface type alias and its
                # ends declare no ports, so only the protocol decides.
                endpoints = ([self._endEndpoint(connVal, end) for end in connVal['ends'].values()]
                             if 'interfaceKey' in connVal else [])
                connVal['effectiveBackpressure'] = self._channelBackpressure(intfDef, endpoints)
        for connVal in ret['prunedConnections'].values():
            endpoints = [self._endEndpoint(connVal, end)
                         for end in [*connVal['ends'].values(), *connVal['excludedEnds'].values()]]
            connVal['effectiveBackpressure'] = self._channelBackpressure(self._viewInterfaceDef(ret, connVal), endpoints)
        for connMap in ret['connectionMaps'].values():
            childBlockKey = self.data['instances'][connMap['instanceKey']]['instanceTypeKey']
            connMap['effectiveBackpressure'] = self._channelBackpressure(
                self._viewInterfaceDef(ret, connMap),
                [(childBlockKey, connMap['instancePortName'], connMap['interfaceKey']),
                 (connMap['blockKey'], connMap['portName'], connMap['interfaceKey'])])
        for portGroup in ret['ports'].values():
            for portName, portRow in portGroup.items():
                conn = portRow['connection']
                endpoints = [(ret['qualBlock'], portName, conn['interfaceKey'])] if 'interfaceKey' in conn else []
                portRow['effectiveBackpressure'] = self._channelBackpressure(self._viewInterfaceDef(ret, conn), endpoints)

    def _endEndpoint(self, connVal, end):
        return (self.data['instances'][end['instanceKey']]['instanceTypeKey'], end['portName'], connVal['interfaceKey'])

    def _channelBackpressure(self, intfDef, endpoints):
        """endpoints lists (blockKey, portName, interfaceKey) per port the
        channel joins. A fixed-timing interface has no handshake, and a port
        may only lower the protocol default."""
        if intfDef['timing'] == 'fixed' or not intfDef['backpressure']['default']:
            return False
        return all(self._endpointBackpressure(*endpoint) for endpoint in endpoints)

    def _endpointBackpressure(self, blockKey, portName, interfaceKey):
        """A port's effective backpressure: its ports: row value, else its
        interfaces entry value, else the protocol default. A declared port is
        typed by its own interfaces entry, which a cross-interface bind makes
        differ from the connection's.

        A container binds a same-interface connectionMap child port straight
        to the channel outside it, so a container port is false when the child
        port it maps to is false, at any depth."""
        declaredPorts = self.data['blocks'][blockKey]['ports']
        backpressure = ''
        if declaredPorts and portName in declaredPorts:
            backpressure = declaredPorts[portName]['backpressure']
            interfaceKey = declaredPorts[portName]['interfaceKey']
        if backpressure == '':
            backpressure = self.data['interfaces'][interfaceKey]['backpressure']
        if backpressure == '':
            intfTypeKey = self.data['interfaces'][interfaceKey]['interfaceTypeKey']
            backpressure = self.data['interface_defs'][intfTypeKey]['backpressure']['default']
        if not backpressure:
            return False
        for connMap in self.data['connectionMaps'].values():
            if connMap['blockKey'] == blockKey and connMap['portName'] == portName:
                childBlockKey = self.data['instances'][connMap['instanceKey']]['instanceTypeKey']
                if not self._endpointBackpressure(childBlockKey, connMap['instancePortName'], connMap['interfaceKey']):
                    return False
        return True

    def _viewInterfaceDef(self, ret, row):
        # Register and memory rows name their interface type, an alias such as
        # reg_ro, instead of an interfaces row.
        if 'interfaceKey' in row:
            return self.data['interface_defs'][self.data['interfaces'][row['interfaceKey']]['interfaceTypeKey']]
        intfType = row['interfaceType']
        return ret['interface_defs'][ret['interface_type_mappings'].get(intfType, intfType)]

    def evalHdlParam(self, intfDef, hdlparam, receivers):
        # An eval hdlparam's DSL expression, with each struct parameter name
        # bound to the receiver the caller supplies for it.
        return eval(intfDef['hdlparams'][hdlparam]['value'], {'__builtins__': {}, **receivers})

    def intfBindingClass(self, binding):
        # getIntfSignals classification of a signal this payload binding types:
        # the bound payload, or an unbound one at its defaultWidth.
        if binding['isNull']:
            width = binding['defaultWidth']
            return {'kind': 'fixed', 'width': width, 'vector': width > 1}
        ref = self.datatypeRef(binding['kind'], binding['structureKey'])
        return {'kind': 'payload', 'binding': binding,
                'vector': bool(ref['isParameterizable']) or int(ref['width']) > 1}

    def getIntfSignals(self, intfDef, structures, modport):
        """Per-signal classification of one interface's HDL boundary, in signal
        declaration order, from the given modport's point of view.

        Every row carries signal, signalType, direction ('input' | 'output'),
        kind and vector. vector is True for a signal typed by an eval hdlparam,
        by a bound parameterizable payload, or wider than one bit; such a pin
        stays a bit vector at width 1. kind adds:
            'fixed'    width: the integer width (bool, a type-named signal, an
                       unbound optional payload at its defaultWidth, or an
                       hdlparam over fixed payloads)
            'payload'  binding: the bound payload typing the signal
            'bytes'    binding: the parameterizable payload whose byte count
                       sizes the signal
        """
        bindings = {binding['structureType']: binding
                    for binding in self.getIntfParamBindings(intfDef, structures)}
        hdlparams = intfDef['hdlparams'] or {}
        inputs = intfDef['modports'][modport]['modportGroups'] \
            .get('inputs', {}).get('groups') or {}
        rows = []
        for signal, signalDef in intfDef['signals'].items():
            signalType = signalDef['signalType']
            row = {'signal': signal, 'signalType': signalType,
                   'direction': 'input' if signal in inputs else 'output'}
            if signalType in bindings:
                row.update(self.intfBindingClass(bindings[signalType]))
            elif signalType in hdlparams and hdlparams[signalType]['isEval']:
                receivers = dict()
                for param, binding in bindings.items():
                    if binding['isNull']:
                        receivers[param] = intfEvalUnbound(intfDef, signalType, param)
                        continue
                    ref = self.datatypeRef(binding['kind'], binding['structureKey'])
                    receivers[param] = intfEvalPayload(binding) if ref['isParameterizable'] \
                        else intfEvalDSL(int(ref['width']))
                measure = self.evalHdlParam(intfDef, signalType, receivers)
                if isinstance(measure, int):
                    row.update(kind='fixed', width=measure, vector=True)
                else:
                    row.update(measure, vector=True)
            else:
                width = 1 if signalType == 'bool' else self.signalTypeWidth(intfDef, signalType)
                row.update(kind='fixed', width=width, vector=width > 1)
            rows.append(row)
        return rows

    def signalTypeWidth(self, intfDef, signalType):
        # Integer width of an interface signal whose signalType names a type,
        # resolved in the interface definition's scope, then _a2csystem.
        for qualification in self.yamlContext[intfDef['_context']]:
            key = f"{signalType}/{qualification}"
            if key in self.data['types']:
                return self.datatypeRef('types', key)['width']
        return self.datatypeRef('types', f"{signalType}/_a2csystem")['width']

    def getVlTopBoundaryPins(self, ret, topModule):
        # Pin list of the block's HDL verification wrapper with every width
        # bound at the given top's parameter values: one pin per interface
        # signal of each port, in port then signal order, then the block's
        # clocks and resets in declaration order. A port that is an
        # interface array has one pin set per element, element by element. A
        # port pin names its port and signal, and payload is the binding that
        # types it, None otherwise.
        import pysrc.intf_gen_utils as intf_gen_utils
        structWidths = self.vlTops[topModule]['structWidths']
        typeWidths = self.vlTops[topModule]['typeWidths']

        def payloadWidth(binding):
            ref = self.datatypeRef(binding['kind'], binding['structureKey'])
            if not ref['isParameterizable']:
                return int(ref['width'])
            if binding['kind'] == 'structures':
                return structWidths[binding['structureKey']]
            return typeWidths[binding['structureKey']]

        pins = list()
        for portType in ret['ports']:
            for portData in ret['ports'][portType].values():
                intfData = intf_gen_utils.get_intf_data(portData['connection'], self)
                intfDef = ret['interface_defs'][intf_gen_utils.get_intf_type(intfData['interfaceType'], ret)]
                rows = self.getIntfSignals(intfDef, intfData['structures'], portData['direction'])
                for pinPrefix in portData['pinPrefixes']:
                    for row in rows:
                        match row['kind']:
                            case 'fixed':
                                width = row['width']
                            case 'payload':
                                width = payloadWidth(row['binding'])
                            case 'bytes':
                                binding = row['binding']
                                width = self.evalHdlParam(
                                    intfDef, row['signalType'],
                                    {binding['structureType']: intfEvalDSL(payloadWidth(binding))})
                        pins.append({'pin': f"{pinPrefix}_{row['signal']}",
                                     'direction': row['direction'], 'width': width,
                                     'vector': row['vector'], 'port': portData['name'],
                                     'signal': row['signal'],
                                     'payload': row['binding'] if row['kind'] == 'payload' else None})
        for name, direction in intf_gen_utils.clock_reset_ports(ret):
            pins.append({'pin': name, 'direction': direction, 'width': 1, 'vector': False,
                         'port': None, 'signal': None, 'payload': None})
        return pins

    def getUvmTopBoundaryPins(self, ret, hdlTop):
        # Pin list of the UVM testbench top around the given HDL top. The
        # testbench drives what the DUT samples and samples what it drives,
        # while the SystemC side drives the clocks and resets into both. The
        # credit pins of each port the uvm view marks modelCredit follow, and
        # the pins the SystemC wrapper watches, the end of the run and the
        # test's reset request, come last. kind is port, clockReset, credit
        # or completion. A port pin carries its port's interface type and
        # DUT-side role, and a pin typed by a payload carries the type as
        # uvmTypeRef names it.
        inverse = {'input': 'output', 'output': 'input'}
        variantPkg = {top['hdlTop']: top['pkgName'] for top in self.uvmNames[ret['qualBlock']]['tops'].values()}[hdlTop]
        uvmPorts = {port['name']: port for port in ret['uvm']['ports']}
        pins = list()
        for pin in self.getVlTopBoundaryPins(ret, hdlTop):
            pinType = self.uvmTypeRef(pin['payload']['kind'], pin['payload']['structureKey'], variantPkg) \
                if pin['payload'] else None
            if pin['port'] is None:
                pins.append(dict(pin, kind='clockReset', type=pinType))
                continue
            port = uvmPorts[pin['port']]
            pins.append(dict(pin, kind='port', direction=inverse[pin['direction']], type=pinType,
                             interfaceType=port['interfaceType'], role=port['role']))
        # A credited port's paired-mode rendezvous pins, toward the model's BFM
        # (section 9.12 of specs/SIMULATOR_INTEGRATION.md).
        for port in ret['uvm']['ports']:
            if not port['modelCredit']:
                continue
            credit = {'kind': 'credit', 'port': port['name'], 'signal': None, 'payload': None, 'type': None}
            pins += [{'pin': f"{port['name']}_model_credit", 'direction': 'output', 'width': 32, 'vector': True, **credit},
                     {'pin': f"{port['name']}_model_held", 'direction': 'input', 'width': 1, 'vector': False, **credit}]
        completion = {'kind': 'completion', 'port': None, 'signal': None, 'payload': None, 'type': None}
        return pins + [
            {'pin': 'uvm_done', 'direction': 'output', 'width': 1, 'vector': False, **completion},
            {'pin': 'uvm_errors', 'direction': 'output', 'width': 32, 'vector': True, **completion},
            {'pin': 'rtl_dut', 'direction': 'output', 'width': 1, 'vector': False, **completion},
            {'pin': 'model_dut', 'direction': 'output', 'width': 1, 'vector': False, **completion},
            {'pin': 'uvm_reset_req', 'direction': 'output', 'width': 1, 'vector': False, **completion},
        ]

    def extractContext(self, structs, consts):
        ret = dict()
        todo = structs
        while todo:
            nextLoop = dict()
            for structKey in todo:
                struct = self.data['structures'][structKey]
                ret[struct['_context']] = 0
                for field, fieldData in struct['vars'].items():
                    if fieldData['varTypeKey']:
                        context = qualifiedKeyContext(
                            fieldData['varType'], fieldData['varTypeKey'],
                            f"structure field '{field}' varType")
                        ret[context] = 0
                    elif fieldData['subStructKey']:
                        context = qualifiedKeyContext(
                            fieldData['subStruct'], fieldData['subStructKey'],
                            f"structure field '{field}' subStruct")
                        ret[context] = 0
                        nextLoop[fieldData['subStructKey']] = 0
                    if fieldData['arraySizeKey']:
                        context = qualifiedKeyContext(
                            fieldData['arraySize'], fieldData['arraySizeKey'],
                            f"structure field '{field}' arraySize")
                        ret[context] = 0
            todo = nextLoop
        for const in consts:
            if '/' in const:
                _name, context = splitQualifiedKey(const, 'constant')
                ret[context] = 0
        return ret

    # create dictionary of blocks and the connections that they contain within the scope of instances
    def setContainedConnections(self, top, instances):
        self.blockContainedConnection[self.data['instances'][top]['instanceTypeKey']] = dict()
        for instance in instances:
            self.blockContainedConnection[self.data['instances'][instance]['instanceTypeKey']] = dict()
        for conn,connVal in self.data['connections'].items():
            for end, endVal in connVal['ends'].items():
                if endVal['direction']=='src':
                    src = endVal['instanceKey']
                    srcContainer = self.data['instances'][src]['containerKey']
                else:
                    dst = endVal['instanceKey']
                    dstContainer = self.data['instances'][dst]['containerKey']
            # in context of interest?
            if src in instances and dst in instances:
                if srcContainer != dstContainer:
                    printError(f"Src {src} and dst {dst} for connection {conn} not between peers")
                    exit(warningAndErrorReport())
                self.blockContainedConnection[self.data['instances'][src]['containerKey']][conn] = connVal

    def resolveConnectionEnd(self, end, hier, nestedPort = None):
        ret = None
        # end could be initial real connection or a nested hierarchical mapping
        # try getting port used for real connection
        if nestedPort is None:
            port = end.get('portId', None)
        else:
            port = nestedPort

        this = self.data['connectionMaps'].get(port, None)
        if this:
            # this is a connection that has been mapped (if the hierarchy includes the instance within range limitations)

            # check if we even have more hierarchy to decend down
            moreHier = hier['more']
            if moreHier:
                # we have some nested hier
                nestedHier = moreHier.get(this['instanceKey'], None)
                if nestedHier:
                    if this['instancePort']:
                        nextPort = nestedHier['instanceTypeKey'] + this['instancePort']
                    else:
                        nextPort = nestedHier['instanceTypeKey'] + this['port']
                    # continue down the rabbit hole
                    ret = self.resolveConnectionEnd(this, nestedHier, nestedPort=nextPort)
        # eventually there is no more rabbit hole or no more connection maps, so get the name
        if not ret:
            ret = hier['hierarchyName']
        return ret

    def resolveConnectionEnds(self, parent, hier, connKey, connVal):
        ret = dict()
        for dir, end in connVal['ends'].items():
            # this should always be safe at the top
            subHier = hier['more'][end['instanceKey']]
            ret[end['direction']] = self.resolveConnectionEnd(end, subHier)
        return ret

    def getHierConnections(self, parent, hierInst, flatInstances):
        connections = list()
        # based on the parent instance, what is the parent block type
        parentBlock = self.data['instances'][parent]['instanceTypeKey']
        # there can only be connections if there are contained instances which might be depth limited
        if hierInst['more']:
            # get all the connections contained by parent
            if parentBlock in self.blockContainedConnection:
                for conn, connVal in self.blockContainedConnection[parentBlock].items():
                    ret =  self.resolveConnectionEnds(hierInst['hierarchyName'], hierInst, conn, connVal)
                    ret['structures'] = self.data['interfaces'][connVal['interfaceKey']]['structures']
                    ret['interface']  = self.data['interfaces'][connVal['interfaceKey']]['interface']
                    ret['desc']       = self.data['interfaces'][connVal['interfaceKey']]['desc']
                    connections.append(ret)
            # now recurse the contained instances if there are any

            for inst, subHier in hierInst['more'].items():
                ret = self.getHierConnections(inst, subHier, flatInstances)
                connections = connections + ret
        return connections

    def setRangeOfInstances(self, startInstance, depth):
        # iterativly recurse the structure. Every interation builds set of newInstances the next level down
        toProcess = [startInstance]
        for d in range(depth):
            newInstances = OrderedDict()
            for inst in toProcess:
                newInstances.update( self.getHier(inst) )

            self.rangeOfInstances.update(newInstances)
            toProcess = newInstances

    # Return a dictionary of instances
    #  each instance is a dictionary as well that contains the following keys
    #       instanceType
    #       color
    #       hierarchyName - this is a long hierarchical name in cases of larger depth
    #       more          - this dictionary if None means no more instances contained
    #                         otherwise another dictionary of instances are inside
    #
    # The result is a dictionary of instance keys in heirarchical form
    def setRangeOfInstancesByHier(self, startInstance, depth):
        newInstances = self.addHierEntry(startInstance, '')
        newInstances['more'] = self.recursiveHier(newInstances['hierarchyName'], (self.hierKey[self.data['instances'][startInstance]['instanceTypeKey']]), 0, depth)

        return newInstances

    # Per-instance diagram node segment. An instance is qualified by its
    # declaring file, but the stored _context is a relpath from the project
    # file directory, so it leaks leading ../ segments whenever the project
    # file does not sit alongside the design yaml. Qualify with the context
    # file basename instead so the segment is stable across project layouts.
    def hierNodeName(self, instanceKey):
        instance = self.data['instances'][instanceKey]
        return instance['instance'] + '/' + os.path.basename(instance['_context'])

    def addHierEntry(self, inst, parentName):
        ret = dict()
        ret['instanceType']  = self.data['instances'][inst]['instanceType']
        ret['instanceTypeKey']  = self.data['instances'][inst]['instanceTypeKey']
        ret['color']         = self.data['instances'][inst]['color']
        ret['desc']          = self.data['blocks'][ret['instanceTypeKey']]['desc']
        segment = self.hierNodeName(inst)
        if len(parentName)>0:
            ret['hierarchyName'] = parentName+'.'+segment
        else:
            ret['hierarchyName'] = segment
        return ret

    # This is a helper furnction for setRangeOfInstancesByHier
    # This function helps build the recursive dictionary(s) while managing the depth chosen
    def recursiveHier(self, parentName, instances, currentDepth, depth):
        currentDepth = currentDepth + 1
        newInstances = dict()
        for inst in instances:
            newInstances[inst] = self.addHierEntry(inst, parentName)
            if (len(self.hierKey[self.data['instances'][inst]['instanceTypeKey']]) > 0 and currentDepth != depth):
                newInstances[inst]['more'] = self.recursiveHier(newInstances[inst]['hierarchyName'], (self.hierKey[self.data['instances'][inst]['instanceTypeKey']]), currentDepth, depth)
            else:
                newInstances[inst]['more'] = None

        return newInstances

    # Returns the contexts for a single block / instance
    def getContexts(self, instance):
        contexts = []
        i = self.qualInstance(instance)
        for k, v in self.yamlContext[self.data['instances'][i]['_context']].items():
            contexts.append(k)

        return (contexts)

    # if no instance list provided it will use internal rangeOfInstances
    # create the set of connection and connectionMap
    def initConnections(self, instances=None):
        if instances is None:
            instances = self.rangeOfInstances
        # create instance for connection and block for connectionMap structures from rangeOfInstances
        blocks = dict()
        for instance in instances:
            self.connections[instance] = OrderedDict()
            block = self.data['instances'][instance]['instanceTypeKey']
            blocks[block] = None
            self.connectionMaps[block] = OrderedDict()

        self.connections['_external'] = OrderedDict()
        external = dict()
        previousKey = ""
        for connKey, connection in self.data['connections'].items():
            capture = False
            # there are 4 cases
            # both src and destination are of interest
            # either source or dst are of interest (2 cases)
            # neither are of interest
            # the main problem is that when just 1 is mentioned, it can be of either order
            for dir, dirconn in connection['ends'].items():
                # is a instance of interest mentioned
                if dirconn['instanceKey'] in instances:
                    # put the merge of the two dicts into the connection map
                    self.connections[dirconn['instanceKey']][connKey] = {**dirconn, **connection}
                    # delete the ends as redundant
                    del self.connections[dirconn['instanceKey']][connKey]['ends']
                    # detect if we are on the second part of one sided capture (the not capture ensures the second part)
                    if connKey==previousKey and not capture:
                        self.connections['_external'][connKey] = external[connKey]
                    previousKey = connKey
                    capture = True
                else:
                    if capture:
                        # we are on second part of one sided capture
                        self.connections['_external'][connKey] = dirconn
                    previousKey = connKey
                    external[connKey] = dirconn
        # scan through all the connectionMaps and gather any that are for the set of blocks of interest
        # group by block
        for connMapKey, connMap in self.data['connectionMaps'].items():
            block = connMap['blockKey']
            if block in blocks:
                self.connectionMaps[block][connMapKey] = connMap

    def getHier(self, instance):
        ret = OrderedDict()
        #instance can be qualified or un qualified
        # if its an unqualified name, then convert to qualified or assume its already qualified if not found
        qualInstance = self.instances.get(instance, instance)
        if isinstance(qualInstance, dict):
            printError(f'Unqualified name provided that was not unique:"{instance}" ')
            exit(warningAndErrorReport())

        if qualInstance not in self.data['instances']:
            printError(f'Invalid instance:"{instance}" is not part of design')
            exit(warningAndErrorReport())
        block = self.data['instances'][qualInstance]['instanceTypeKey']
        return (self.hierKey[block].copy())

    def qualInstance(self, instance):
        ret = self.instances.get(instance, None)
        if ret is None:
            printError(f'Invalid instance:"{instance}" is not part of design')
            exit(warningAndErrorReport())
        return ret

    def getQualBlockVariants(self, qualBlock):
        variants = []
        variantData = self.declaredVariantRows(qualBlock)
        for _, data in variantData.items():
            if data['variant'] not in variants:
                variants.append(data['variant'])
        return(variants)

# Where a block's parameters resolve: the block, the project and variant label
# of the declaration binding it (both '' when the instance names no variant or
# inherits its container), and whether it takes the container's whole configuration.
Site = namedtuple('Site', ['blockKey', 'declaringProject', 'variant', 'inheritsContainer'])

# No parameterizable endpoint: resolved at the declared constant defaults.
DEFAULTS_SITE = Site('', '', '', False)


class SiteBindingIndex:
    """What a block's parameters resolve to in each place the design uses it.

    A parameter can inherit its value from the containing block, so a payload
    field sized by one has no width until you know where the block sits. A
    site also carries the project whose declaration binds it, since two
    projects may each declare their own value for the same (block, variant).

    Valid for one pass: post-parse scripts synthesise instances and connections,
    which makes an earlier index stale.
    """

    def __init__(self, project):
        self.project = project
        self.blocks = project.flatData['blocks']
        instances = project.flatData['instances']
        self.declarers = project.config.getConfig('INSTANCEVARIANTDECLARERS')
        # Backing constant per (block, param): a payload's width symbol resolves
        # against the constant, not against the block-scoped parameter name.
        self.paramSource = dict()
        self.blockParams = dict()
        for row in project.flatData['blocksparams'].values():
            self.paramSource[(row['blockKey'], row['param'])] = row['paramSourceKey']
            self.blockParams.setdefault(row['blockKey'], []).append(row['param'])
        # parametersvariantsparams is not a flat section, so it is reached
        # through its context nesting.
        self.paramRows = dict()
        for contextRows in project.data['parametersvariantsparams'].values():
            for row in contextRows.values():
                self.paramRows.setdefault(
                    (row['blockKey'], row['projectName'], row['variant']),
                    list()).append(row)
        self.instanceSitesByType = dict()
        for instRow in instances.values():
            self.instanceSitesByType.setdefault(
                instRow['instanceTypeKey'], set()).add(self.siteOf(instRow))
        # Each Site paired with the Sites of its container. Spans the whole
        # database deliberately: a composed child project's own connections
        # are adjudicated in this same pass and must see that child's own
        # instantiations.
        self.containerSites = dict()
        for instRow in instances.values():
            containerBlockKey = instRow['containerKey']
            if containerBlockKey not in self.blocks:
                continue
            site = self.siteOf(instRow)
            for containerSite in self.sitesOf(containerBlockKey):
                self.containerSites.setdefault(site, set()).add(containerSite)
        self._valueMapMemo = dict()

    def siteOf(self, instRow):
        """The Site an instance's parameters resolve at."""
        declaringProject = ''
        if instRow['variant'] and not instRow['inheritContainerParam']:
            declaringProject = self.declarers[instRow['instanceKey']]
        return Site(instRow['instanceTypeKey'], declaringProject,
                    instRow['variant'], instRow['inheritContainerParam'])

    def sitesOf(self, blockKey):
        """The Sites a block is instantiated at; one never instantiated sits at
        its declared defaults."""
        sites = self.instanceSitesByType.get(blockKey)
        if sites is None:
            return {Site(blockKey, '', '', False)}
        return sites

    def inheritsParams(self, site):
        """True if this site's values are only known where it is used: it
        inherits its container's whole configuration, or a parameter of its
        own declared variant does."""
        return site.inheritsContainer or bool(self.containerSourcedParams(site))

    def containerSourcedParams(self, site):
        """This site's own parameter names whose value comes from a container."""
        return sorted(
            row['param']
            for row in self.paramRows.get(
                (site.blockKey, site.declaringProject, site.variant), ())
            if row['containerParam'])

    def paramValues(self, site, containerValues):
        """This block's {paramName: value}, given what the container resolves to.

        A site that inherits the container's whole configuration takes every
        parameter directly from the container's values. A single containerParam:
        binding takes its container's value the same way.
        """
        if site.inheritsContainer:
            return {param: containerValues[param]
                    for param in self.blockParams[site.blockKey]}
        resolver = ValueResolver(self.project)
        values = dict()
        for row in self.paramRows.get(
                (site.blockKey, site.declaringProject, site.variant), ()):
            if row['containerParam']:
                values[row['param']] = containerValues[row['containerParam']]
                continue
            values[row['param']] = resolver.value(row['valueKey'] or row['value'])
        return values

    def bindings(self, blockKey, values):
        """Re-key resolved values onto their backing constants.

        ValueResolver tests a bare reference against its value map before
        qualifying it, so seeding the parameter name here would shadow any
        same-named symbol visible in the resolver's context.
        """
        return {self.paramSource[(blockKey, name)]: value
                for name, value in values.items()}

    def foreignDeclaredBindings(self, site, bindings):
        """Params of this site whose value is authored outside the block's own
        project, as {param: (value, declaring project, declaring file)}."""
        blockProject = self.project.contextOwningProject[
            self.blocks[site.blockKey]['_context']]
        if site.declaringProject == blockProject:
            return dict()
        return {
            row['param']: (bindings[self.paramSource[(site.blockKey, row['param'])]],
                           site.declaringProject, row['_context'])
            for row in self.paramRows.get(
                (site.blockKey, site.declaringProject, site.variant), ())
            if not row['containerParam']}

    def bindingsAt(self, site, containerValues):
        """One end's bindings at one container configuration."""
        return self.bindings(
            site.blockKey, self.paramValues(site, containerValues))

    def valueMaps(self, site):
        """The distinct resolved {paramName: value} maps a block takes on.

        One entry per configuration the design instantiates it at.
        """
        if site in self._valueMapMemo:
            return self._valueMapMemo[site]
        if not self.inheritsParams(site):
            maps = [self.paramValues(site, dict())]
        else:
            maps = []
            for containerSite in sorted(self.containerSites.get(site, set())):
                for containerValues in self.valueMaps(containerSite):
                    candidate = self.paramValues(site, containerValues)
                    if candidate not in maps:
                        maps.append(candidate)
            if not maps:
                # No site supplies a value: this variant is never instantiated,
                # or only at the design root. The declared defaults are all
                # there is.
                maps = [self.paramValues(site, dict())]
        self._valueMapMemo[site] = maps
        return maps

    def junctionBindings(self, parentSite, childSite, containerBlockKey):
        """The (parentBindings, childBindings, parentContainerSite,
        childContainerSite) tuples one junction is checked at.

        One container configuration must govern both ends; enumerating the two
        sides independently would pair one end's configuration with the other's.
        Both container sites are the same Site here, since a junction always
        has one container governing both ends; it is None when neither end
        takes a value from a container.
        """
        if parentSite.blockKey and parentSite.blockKey == containerBlockKey:
            for parentValues in self.valueMaps(parentSite):
                yield (self.bindings(parentSite.blockKey, parentValues),
                       self.bindingsAt(childSite, parentValues),
                       parentSite, parentSite)
            return
        if (containerBlockKey not in self.blocks
                or not (self.inheritsParams(parentSite)
                        or self.inheritsParams(childSite))):
            yield (self.bindingsAt(parentSite, dict()),
                   self.bindingsAt(childSite, dict()),
                   None, None)
            return
        seen = []
        for containerSite in sorted(self.sitesOf(containerBlockKey)):
            for containerValues in self.valueMaps(containerSite):
                if containerValues in seen:
                    continue
                seen.append(containerValues)
                yield (self.bindingsAt(parentSite, containerValues),
                       self.bindingsAt(childSite, containerValues),
                       containerSite, containerSite)

    def nestedRouterBindings(self, parentSite, siblingSite, childSite):
        """The (parentBindings, childBindings, containerSite, siblingSite)
        tuples a parent-router-to-nested-router junction is checked at.

        The parent router is attributed to the shared container; the nested
        router to the sibling, its own container. Both are None when none of
        the three sites takes a value from a container.
        """
        if not (self.inheritsParams(parentSite)
                or self.inheritsParams(siblingSite)
                or self.inheritsParams(childSite)):
            yield (self.bindingsAt(parentSite, dict()),
                   self.bindingsAt(childSite, dict()),
                   None, None)
            return
        seen = []
        for containerSite in sorted(self.containerSites[siblingSite]):
            for containerValues in self.valueMaps(containerSite):
                if containerValues in seen:
                    continue
                seen.append(containerValues)
                siblingValues = self.paramValues(siblingSite, containerValues)
                yield (self.bindingsAt(parentSite, containerValues),
                       self.bindings(childSite.blockKey,
                                     self.paramValues(childSite, siblingValues)),
                       containerSite, siblingSite)


# this class is used to create the database based on the schema
# it also contains the logic to validate the yaml files against the schema
# it also contains the logic to validate the addressControl file
# it should be noted that the data is held in dictionarys during the parsing process
# but unlilke the user representation, it is held in context form to allow
# input to be scope checked. The context is removed during the save to the database
class projectCreate:
    proj = None
    a2cProj = None
    schemaYaml = None
    schema = None
    data = dict()
    flatData = dict()
    addressControl = None
    topInstance = None
    # Counter state, keyed [sectionKey][groupKey]. The 'AddressGroups' section is
    # keyed on the tuple (owning projectName, authored group name) so two
    # independently authored projects may each declare a group of the same name;
    # 'InstanceGroups' comes from the single root project.yaml and stays keyed on
    # the bare group name.
    counterGroup = OrderedDict() # for counter group current values
    counterGroupControl = OrderedDict() # for counter group control info
    counterData = OrderedDict() # record allocation of values
    counterReverseField = None
    addressObjects = OrderedDict()
    yamlAllFiles = OrderedDict()
    yamlUnread = list()
    yamlRaw = dict()
    yamlDependancies = OrderedDict()
    yamlContext = OrderedDict() #dict containing precalculated contexts by file
    enums = dict() # contains enums by yamlfile scope
    qualEnums = dict() # contains enums by qualified name
    # section are simple, custom or something inbetween.
    #simple sections dont need any special handling - no auto fields
    simpleSections = {"types", "blocks", "variables", "interfaces", "instances", 'connectionMaps', "structures", "memories", "registers", "memoryConnections", "registerConnections", "parameters" }
    #custom section require complete custom section handling including the main loop
    customSections = {"connections", "ipParameters"}
    # any section inbetween has a per entry handler
    # schemaExtensions is listed because a child project file may carry it when the root does not
    ignoreSections = {"include", "flows", "includeName", "blockDir", "svFilePrefix", "scFilePrefix", "fwFilePrefix", "schemaExtensions" } # note all project file field are added later
    generatorTemplates = {"cppConfig", "svConfig", "docConfig" }
    dontValidate = {'_topInstance'} # list of keys that should not be validated if validator is present
    stdFields = {"context"}
    specialContexts = {"_global", "_a2csystem"} # special contexts that should be excluded from includes
    includeName = dict()
    # Per-context owning projectName (see readRaw ownership BFS): root-closure
    # files map to the root PROJECTNAME, a context reached through a referenced
    # child project file maps to that child's projectName. Keyed like includeName
    # plus an identity entry per project-scoped bucket key, so an owner lookup
    # that meets a bucket resolves instead of raising; iterate includeName or
    # yamlContext to get design contexts only.
    contextOwningProject = dict()
    includeValid = dict()
    includeSections = {"types", "structures", "constants"}
    hier = None
    hierKey = None
    instances = None
    instanceContainer = None
    blocks = None
    a2cRoot = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) #parent directory of pysrc
    yamlDir = None
    # Merge behaviour for combining base and pro project defaults.
    # By default, dictionaries are shallow-merged and lists are overridden.
    # Paths can opt into different strategies (see merge_with_spec helper).
    MERGE_SPEC = {
        # fileGeneration is merged shallow by default, but we allow
        # additional depth for specific children via their own spec.
        ("fileGeneration",): "dict_shallow",
        ("dirs",): "dict_shallow",
        # Merge fileMap at the key level (base and pro keys combined),
        # but keep each individual map entry shallow.
        ("fileGeneration", "fileMap"): "dict_shallow",
        # Templates are merged shallow - pro/user can override base templates.
        ("templates",): "dict_shallow",
        ("postProcess",): "list_override",
        ("schemaExtensions",): "list_append",
    }

    # Sections whose rows may not author clock:, because each end's domain is
    # derived from the port, memory or register bus it joins.
    CLOCKLESS_ROW_SECTIONS = {'connectionMaps', 'memoryConnections', 'registerConnections'}

    # Built-in project-scoped declarations, parsed for a project that authors none
    # of that section. Per section and all-or-nothing: a project declaring the
    # section owns it completely, which keeps the exactly-one-default rule trivial
    # and avoids the vestigial rows a base/pro/user merge would leave behind. The
    # names are the ones every hand-written module and flop macro already use, so
    # a project declaring none needs no edits. The reset states no
    # clock: on purpose - an unstated clock: is the project's own default clock,
    # which need not be named clk when the project declares its own clocks.
    IMPLICIT_PROJECT_DECLARATIONS = {
        'clocks': {'clk': {'desc': 'implicit default clock',
                           'default': True, 'period': 1, 'timeUnit': 'ns'}},
        'resets': {'rst_n': {'desc': 'implicit default reset',
                             'default': True}},
    }

    def __init__(self, projFile, dbFile):

        # Start each projectCreate with an empty YAML byte cache so a stale hit
        # never leaks across multiple projectCreate calls in one process (unit
        # tests). Pre-scan reads (project.yaml, schema) then hit disk; the
        # scan-all pre-pass repopulates it for readRaw's closure parse.
        yamlReadCache.clear()

        if os.path.exists(dbFile):
            os.remove(dbFile)

        g.db = sqlite3.connect(dbFile)
        if g.debug:
            g.db.row_factory = dict_factory
        else:
            g.db.row_factory = sqlite3.Row
        g.cur = g.db.cursor()
        #initialize the config object
        self.config = config(RO = False)
        # _parserResolver: parse-time-only ValueResolver, owned by the
        # YAML parser. processSingleFile rebinds it on entry to a resolver
        # bound to the file currently being parsed; the orchestrator
        # methods (processYamls, postYamlExternalScript, generateAddressEnums)
        # null it at the end of each phase. Its purpose is to amortize one
        # resolver per file across the many parse-time call sites (auto
        # handlers, processSimple eval evaluation, _constants finalization).
        # Post-parse code (calcAddresses, future derivations) must construct
        # its own ValueResolver instead of reaching through this attribute;
        # the parser does not own the post-parse lifecycle and the per-file
        # `.context` would be stale / wrong outside a processSingleFile frame.
        self._parserResolver = None
        # Parsed eval IR nodes by (yamlFile, constant name), populated when an
        # eval constant is parsed in processSimple. Read by _constants,
        # deriveParameterizedDeclSets and ValueResolver override evaluation.
        # Transient to this projectCreate; only the canonical string persists.
        self._evalNodes = {}
        # Blocks whose resets: or clocks: was authored as an explicitly empty
        # {} or [], keyed by (yamlFile, block name) the same way _evalNodes
        # is. Populated by _normalizeClockResetShortForm and consumed by
        # clockTree.build(), which is the only reader of "none at all"
        # versus "omitted"; transient to this projectCreate.
        self._blocksDeclaringNoResets = set()
        self._blocksDeclaringNoClocks = set()
        # Per referenced child project file, its raw content and the absolute
        # directory of the child project file (so its dirs: resolve relative to
        # the child file, mirroring the root's relative-to-project-file rule).
        # Keyed by the child's projectName; populated by readRaw and consumed by
        # buildProjectLayout to produce that project's $root-resolved layout.
        self.childProjectRaw = {}
        # Selected provider file (context key) per referenced projectName. A
        # second, lexically-different provider path for the same declared
        # projectName is a duplicate-provider error unless an ancestor
        # projectOverrides entry redirects one of them. Populated by readRaw.
        self.projectProviders = {}
        # Context keys of the child project files the ordinary parser walks; the
        # exemption set for the "projectScope sections only in a project file"
        # check. Populated by readRaw.
        self.projectFileContexts = set()
        # Project file path per projectName, root plus every referenced child.
        # Names the file an author must edit when a scope: project reference does
        # not resolve.
        self.projectFileByName = {}
        # Declaring project file per project-scoped bucket key; membership is the
        # test for "this parse context is a bucket, not a YAML file".
        self.projectScopeBuckets = {}
        global dirMacros
        #load project file from command line
        self._userProjRaw = existsLoad(projFile)
        # Remember the user-supplied project file path so address-policy
        # diagnostics can name it (project.yaml may be renamed per-example).
        self.projFile = projFile
        # Absolute root project path captured before any chdir, so the scan-all
        # pre-pass (run after cwd moves to the project dir) resolves it correctly.
        self._rootProjFileAbs = os.path.abspath(projFile)
        # Merge base/pro/user project config. mergeProjectConfig owns the pro-vs-base
        # a2cRoot promotion and the merge precedence; the raw base/pro inputs are kept
        # so configTemplates() can merge template config files with user > pro > base.
        (self.a2cRoot, self._a2cBaseProj, self._a2cProProj,
         self.a2cProj, self.proj) = mergeProjectConfig(projFile)
        dirMacros = { "a2c" : self.a2cRoot }
        self.config.setConfig('A2CROOT', self.a2cRoot)
        self.config.setConfig('A2CPROJ', self.a2cProj)
        # Absolute path of the root project file. The makefile scaffold needs it
        # to emit A2C_PRJ_YAML, because a2c-common.mk defaults that variable to
        # the functional-layout location (arch/yaml/project.yaml) and every other
        # layout must state it explicitly.
        self.config.setConfig('PRJFILE', self._rootProjFileAbs)
        # Refuse to build an un-migrated project before any address or eval
        # processing runs. This is the sole detector of a pre-migration project.
        self._gateYamlFormat()
        # save the global base path referenced by project file location
        g.yamlBasePath = os.path.dirname(os.path.abspath(projFile))
        os.chdir(os.path.dirname(os.path.abspath(projFile)))
        # Before the schema load, so schemaExtensions: paths can use dirs: macros.
        self.projectDirs()
        schemaFile = resolveFilePath(self.proj, self.a2cProj, "dbSchema", self.a2cRoot )
        # read schema file referenced by project
        self.schemaYaml = existsLoad(schemaFile)
        # The build manifest reads the resolved list.
        self.schemaExtensionFiles = self.resolveSchemaExtensions()
        extensions = []
        for extensionFile in self.schemaExtensionFiles:
            fragment = existsLoad(extensionFile)
            if not isinstance(fragment, dict):
                self.logError(f"Schema extension {extensionFile} must be a mapping of schema sections.")
            extensions.append((extensionFile, fragment))
        self.schema = Schema(self.schemaYaml, schemaFile, extensions=extensions)
        self.counterReverseField = self.schema.counter_reverse_field
        # Top-level sections declared _attribs: [projectScope]: authored in the
        # project file and stored in a bucket keyed by the declaring projectName
        # rather than a file context. Schema validation rejects the attribute on a
        # nested node and mapto aliases carry no policy, so every entry that is
        # True here is already a top-level section name.
        self.projectScopeSections = {section for section, isProjectScope
                                     in self.schema.data['projectScope'].items()
                                     if isProjectScope}

        # Normalize project-level address policy before instance auto fields
        # allocate IDs from those groups.
        self.loadProjectAddressPolicy()
        # A design project names its root instance with topInstance. A
        # definitions-only project (types/interfaces/constants shared across
        # projects, with no instances or blocks of its own) has no root
        # instance; topInstance is then omitted and stays None. Instance-,
        # hierarchy-, and address-driven passes iterate the (empty) instance
        # table and are natural no-ops for such a project.
        if 'topInstance' in self.proj:
            self.topInstance = self.proj['topInstance']
        self.validateLayout()
        self.validateRegBusErrorResponses()
        self.buildLayout()
        self.configTemplates()
        #anything except for specific keys in the project file are all saved to the config for later use
        # this also allows user additions to the project file to make it through to the generators
        self.createProjectConfig()
        # save the base yaml path as well incase needed by the generators
        self.config.setConfig('BASEYAMLPATH', g.yamlBasePath)
        # create all the databases based on the schema
        self.createDatabase(self.schema.data['schema'])
        # Load system files first (from a2cProj - base/pro config)
        systemFiles = []
        if "systemFiles" in self.a2cProj:
            # Use a2cRoot directly as the base path since it's already set correctly
            systemFiles = self.getFileList(self.a2cProj, self.a2cRoot)[0]

        # Then load user project files
        (userFiles, userInclude, userProjectSlot) = self.getFileList(self.proj, g.yamlBasePath)

        # Seed the file-read BFS. Each queue entry is (file, viaProjectFiles,
        # inheritedOverrides): system files and the root project's include
        # closure are not project-file candidates; only the root's
        # projectFiles: entries can open a child project (resolved in readRaw).
        # inheritedOverrides carries the projectOverrides declared by ancestor
        # project files (highest ancestor wins); the root project seeds them.
        # File OWNERSHIP is derived from the scan-all reconcile after readRaw
        # (_deriveOwnershipFromScan), independent of BFS traversal order.
        rootOverrides = self._mergeOverrides(self.proj, '.', {})
        self.yamlUnread = [(f, False, rootOverrides) for f in systemFiles]
        self.yamlUnread += [(f, f in userProjectSlot, rootOverrides) for f in userFiles]
        self.systemFiles = set(systemFiles)  # Track which are system files
        # Scan-all pre-pass (side-effect-free): resolves the full projectFiles:/
        # include: reference closure INCLUDING the own closure of every
        # override-redirected child-project copy, and reconciles physically
        # distinct copies of one logical project onto one master. readRaw
        # consumes its member-level alias so only master copies are parsed, and
        # ownership/logical-key derivation below reads its reconciled result.
        # The scanner populates yamlReadCache during its walk; readRaw's
        # existsLoad parses those bytes from memory instead of a second disk read.
        # Function-local import: projectScan imports processYaml at module scope
        # (it binds projectCreate methods), so a module-scope import here would
        # be circular.
        from pysrc.projectScan import ProjectScanner
        self.scanResult = ProjectScanner(self._rootProjFileAbs).scan()
        #read all the files into project
        self.readRaw()
        # derive per-context ownership and logical key from the scan-all result
        # (the single, multi-copy-reconciled ownership implementation)
        self._deriveOwnershipFromScan()
        # derive the per-owning-project directory layouts (root + any children)
        self.buildProjectLayout()
        # must precede processYamls: design files resolve against these buckets
        self.processProjectScopeSections()
        # process all files
        self.processYamls()
        # reject a block variant declared by more than one file of a project
        self.validateVariantDeclarationUniqueness()
        self.validateBlockParamScopeUniqueness()
        self.resolveInstanceVariantDeclarers()
        self._validateTopInstanceDeclared()
        self._validateChannelStructureNames()
        self._validateTopInstanceBlockNotRouter()
        self._validateTopInstanceBlockNotContained()
        # reject a block that contains itself before anything descends the
        # hierarchy: post-parse scripts and port validation both do, and
        # neither terminates on a loop
        self._validateContainmentAcyclic()
        # hierKey backs reachableInstanceKeys(), which calcAddresses reads
        # before the post-parse rebuild below
        self.generateHierarchy()
        self._validateConnectionContainers()
        self._validateConnectionMapContainers()
        # run any user provided post processing
        self.postYamlExternalScript()
        self._validateRegisterConnectionForms()
        self._validateExtRegisterWrapperPslverr()
        # create database indexes
        self.generateIndexes()
        # perform all address calculations
        self.calcAddresses()
        # derive per-block config info (isParameterizable, defaultConfig)
        # from a one-shot structure walk and persist on the blocks row
        self.calcBlockConfigInfo()
        # derive the per-block module-local parameterized declaration set and
        # persist it into the non-schema blockParameterizedDecls table
        self.deriveParameterizedDeclSets()
        # build the in-memory clock/reset container model (clockTree.py) from the
        # connectivity post-parse synthesis has finished building, then persist the
        # block declarations and the per-instance and per-memory binds its
        # containers emit
        rootProjectName = self.config.getConfig('PROJECTNAME')
        registerBusPassthroughs = self.config.getConfig('REGAPB_PASSTHROUGH')
        tree = clockTree.build(
            self.flatData['blocks'], self.flatData['instances'], self.flatData['connections'],
            self.flatData['memories'], self.flatData['registers'],
            self.flatData['memoryConnections'],
            self.flatData['registerConnections'], self.flatData['connectionMaps'],
            {connKey: connectionChannelName(row) for connKey, row in self.flatData['connections'].items()},
            {key: memoryChannelName(row['memory'], row['port'])
             for key, row in self.flatData['memoryConnections'].items()},
            {key: memoryChannelName(row['memory'], 'reg') for key, row in self.flatData['memories'].items()},
            registerBusPassthroughs,
            self._blocksDeclaringNoResets, self._blocksDeclaringNoClocks,
            self.data['clocks'][rootProjectName], self.data['resets'][rootProjectName],
            self.contextOwningProject, rootProjectName, self)
        # a memory of a block with no default clock must name its own clock
        tree.check()
        self._persistClockTree(tree)
        # derive which blocks' declared variants supply each block's Config.
        # Rebuild the hierarchy so post-parse register-handler instances appear
        # in the containment walk.
        self.generateHierarchy()
        # Persist reachability before any artifact derivation consumes the active
        # composition. Referenced-project standalone harnesses share the flat
        # tables but do not belong to this build.
        self.config.setConfig('REACHABLEINSTANCES', self.reachableInstanceKeys(), bin=True)
        self.deriveModuleIdentities()
        # derive the Config module set the descriptors, build manifest and
        # newModule scaffold read
        self.calcConfigModules()
        self.calcVariantConfigDescriptors()
        self.calcVariantSourceBlocks()
        self.calcPortTransferSizes()
        # reject a testbench on a block whose Config comes from its container
        self.validateContainerSourcedTestbench()
        # reject one variant label declared by two of a block's variant sources
        self.validateVariantSourceLabelCollision()
        # reject a parameterizable socket shell that no registrar would register
        self.validateParameterizedSocketHasModel()
        # reject a hasUvm block the UVM testbench cannot drive
        self.validateUvmBlocks(tree)
        self.calcRegisterSpec()
        self.validateBlockTimeouts(tree)
        self.validateHdlWrapperMemberNames(tree)
        self.calcForeignConfigHeaders()
        self.deriveSvWrapperNames()
        self.deriveUvmNames()
        self.deriveUvmReuse()
        self.calcRegistrarPairs()
        # reject address-enum identity collisions before the enums are emitted
        self.validateAddressGroupEnumIdentity()
        # generate address enums and types
        self.generateAddressEnums()
        # check include files are valid
        self.saveIncludeFiles()
        self.validateSvDesignUnitNames()
        # The project's top context: the defining context of the topInstance's
        # block. Its include chain spans the whole build, so it keys the single
        # per-project (mode: project) artifact, the rtl.f verilator file list.
        # A definitions-only project (no topInstance) has no top context.
        # Persisted before runCreateArtifacts so the build manifest consumes it.
        topContext = None
        if self.topInstance is not None:
            blockByKey = {row['blockKey']: row for row in self.flatData['blocks'].values()}
            for instRow in self.flatData['instances'].values():
                if instRow['container'] == '_topInstance':
                    topContext = blockByKey[instRow['instanceTypeKey']]['_context']
                    break
        self.config.setConfig('TOPCONTEXT', topContext, bin=True)
        self.calcCompileContexts()
        # run late artifact creators that consume the completed project state
        self.runCreateArtifacts()
        # save the schema as well to the config
        self.validatePorts()
        self.calcTandemStatusPolicy()
        self.schema.save()
        self.config.setConfig('YAMLCONTEXT', self.yamlContext, bin=True) # save the structure of the yaml contexts for header usages
        self.config.setConfig('INCLUDENAME', self.includeName, bin=True) # save the structure of the yaml contexts for header usages
        self.config.setConfig('CONTEXTOWNINGPROJECT', self.contextOwningProject, bin=True)
        # Per-context node directory (the seam saveIncludeFiles uses to place each
        # context's generated artifacts), keyed identically to includeName. Covers
        # types-only contexts that have no block, so a projectOpen view can resolve
        # a block-less context's node dir without a data['blocks'] row.
        self.config.setConfig('CONTEXTNODEDIR', {ctx: data['dir'] for ctx, data in self.includeValid.items()}, bin=True)
        # instanceKeys contained (transitively) by this build's topInstance.
        # Consumers that enumerate the whole instance table (address emission)
        # intersect with this set so a referenced child project's standalone
        # harness instances, present in the flat table but outside this build's
        # design tree, are excluded. A single-project build reaches every
        # instance, so the intersection is a no-op. Rebuild the hierarchy so
        # post-parse register-handler instances appear in the containment walk.
        # A design project (one that declares instances) must name its root
        # instance; only a definitions-only project (no instances) may omit
        # topInstance. Checked here, after instances are parsed, so a missing
        # topInstance fails clearly at database creation instead of surfacing
        # late during generation as an obscure "_top is not part of design".
        if self.topInstance is None and self.data['instances']:
            raise ValueError(
                f"Project '{self.proj.get('projectName', '<project>')}' declares "
                f"instances but is missing topInstance:. A design project must name its "
                f"root instance; only a definitions-only project (no instances or "
                f"blocks) may omit topInstance.")
        g.db.commit()
        g.db.close()
        printIfDebug("Process Complete")

    def calcPortTransferSizes(self):
        """The burst size each port's channel and UVM agent take, for the
        blocks whose generated code builds one of each per port: a hasTb
        block, whose <block>Testbench instantiates <block>Channels, a hasUvm
        block, and a block with a fileMap entry that sets buildsChannels, such
        as Pro's tandem wrapper, which instantiates <block>Channels for its
        verif and model sides. A connection's maxTransferSize overrides its
        interface's at every port the connection reaches, through
        connectionMaps too, and all connections reaching one such port at one
        variant must agree where the port uses its size: a multi-cycle port's
        channel, or the agent of a hasUvm block's port whose type sets
        uvmMaxTransferBytes. Other blocks have a channel per connection, sized
        by that connection, so their ports take no single size and are not
        checked.

        An override may name a parameter of the block that holds the
        connection, whose channel for it reads that block's Config. An end
        then takes the holder's binding: at its own variant when it inherits
        the holder's Config, else at each variant the holder is built at.

        Persisted as PORTTRANSFERSIZES: (blockKey, portName) -> {'bytes':
        {variant: bytes}, 'channelBytes': bytes or None}. 'bytes' covers the
        block's standalone variants and the variants its instances are
        reached at. 'channelBytes' is the size <block>Channels takes when an
        override changes it, else None, and the channel keeps the interface's
        own maxTransferSize, a constant name included.
        """
        reachable = self.config.getConfig('REACHABLEINSTANCES')
        instances = self.flatData['instances']
        blocks = self.flatData['blocks']
        interfaces = self.flatData['interfaces']
        constants = self.flatData['constants']
        resolver = ValueResolver(self)
        paramsByBlock = dict()
        for row in self.flatData['blocksparams'].values():
            paramsByBlock.setdefault(row['blockKey'], set()).add(row['paramSourceKey'])
        defaultDescriptors = self.config.getConfig('DEFAULTCONFIGDESCRIPTORS')
        # Why each in-scope block's ports take one size. A fileMap entry with
        # buildsChannels, such as Pro's tandem wrapper, puts the blocks it is
        # made for in scope.
        blocksWithParams = set(paramsByBlock)
        oneChannelPerPort = dict()
        for blockKey, blockRow in blocks.items():
            fileMap = self.projectLayout[self.contextOwningProject[blockRow['_context']]]['fileMap']
            condRow = artifactPaths.blockCondRow(blockRow, blocksWithParams)
            builders = sorted(name for name, fileDef in fileMap.items()
                              if fileDef.get('buildsChannels') and artifactPaths.fileMapCondMatch(fileDef, condRow))
            if blockRow['hasTb'] or blockRow['hasUvm']:
                flag = 'hasTb' if blockRow['hasTb'] else 'hasUvm'
                oneChannelPerPort[blockKey] = (f"has {flag}, so its testbench builds one channel and one "
                                               f"agent for the port")
            elif builders:
                oneChannelPerPort[blockKey] = (f"gets fileMap entry '{builders[0]}', which sets buildsChannels, so "
                                               f"its generated code builds one channel for the port")
        standaloneMemo = dict()

        def standaloneOf(blockKey):
            if blockKey not in standaloneMemo:
                standaloneMemo[blockKey] = variantSelection.standaloneVariantDescriptors(self.config, blockKey)
            return standaloneMemo[blockKey]
        standalone = {blockKey: standaloneOf(blockKey) for blockKey in oneChannelPerPort}
        # A label the block does not declare standalone, such as a foreign
        # one, has its own descriptor; the owner's wins a clash.
        ownValues = dict()
        for blockKey, descriptors in self.variantConfigDescriptors.items():
            for descriptor in sorted(descriptors, key=lambda d: d['isForeign'], reverse=True):
                ownValues.setdefault(blockKey, dict())[descriptor['variant']] = descriptor['values']

        def boundValue(blockKey, variant, sizeKey):
            if variant in standaloneOf(blockKey):
                values = standaloneOf(blockKey)[variant]['values']
            else:
                values = ownValues.get(blockKey, dict()).get(variant, defaultDescriptors[blockKey]['values'])
            return values[constants[sizeKey]['constant']]

        def sizeAt(token, sizeKey, blockKey, variant, what):
            # An optionalConst size: a literal, a constant, or a parameter of
            # the port's block, which takes the variant's binding.
            if not sizeKey:
                try:
                    return int(str(token), 0)
                except ValueError:
                    self.logError(f"{what} sets maxTransferSize '{token}', which is not a whole number of bytes.")
            if sizeKey in paramsByBlock.get(blockKey, ()):
                return int(boundValue(blockKey, variant, sizeKey))
            return int(resolver.lookupNamedRow(sizeKey, 'a maxTransferSize')['value'])

        variantMemo = dict()

        def instanceVariants(instKey):
            # An inheriting instance is built at each variant of its container.
            if instKey not in variantMemo:
                instRow = instances[instKey]
                if not instRow['inheritContainerParam']:
                    variantMemo[instKey] = {instRow['variant']}
                else:
                    variantMemo[instKey] = {variant for key, row in instances.items()
                                            if key in reachable and row['instanceTypeKey'] == instRow['containerKey']
                                            for variant in instanceVariants(key)}
            return variantMemo[instKey]

        def connectionLabel(conn):
            name = f"'{conn['name']}'" if conn['name'] else f"{conn['interface']} from '{conn['src']}' to '{conn['dst']}'"
            return f"connection {name} ({self.diagnosticLocation(conn['_context'], conn.get('lc'))})"

        def holderVariants(holderKey):
            # The variants the block holding a connection is built at.
            return {variant for key, row in instances.items()
                    if key in reachable and row['instanceTypeKey'] == holderKey
                    for variant in instanceVariants(key)} or {''}

        # (blockKey, portName) -> variant -> [(source, interfaceKey, label)].
        # source is None for the interface's own size, the connection row for
        # an override in bytes or a constant, or {'bytes', 'maxTransferSize'}
        # for a holder's parameter already resolved.
        reached = dict()
        portIntf = dict()
        for conn in self.flatData['connections'].values():
            overridden = bool(conn['maxTransferSizeKey']) or str(conn['maxTransferSize']) != '0'
            label = connectionLabel(conn)
            holderKey = next((instances[end['instanceKey']]['containerKey'] for end in conn['ends'].values()), None)
            holderParam = False
            # The holder's channel for the connection spells the override in
            # the holder's scope, so a parameter is one of the holder's.
            if conn['maxTransferSizeKey'] and \
                    resolver.lookupNamedRow(conn['maxTransferSizeKey'], 'a maxTransferSize')['isParameterizable']:
                holderParam = conn['maxTransferSizeKey'] in paramsByBlock.get(holderKey, ())
                if not holderParam:
                    holderName = blocks[holderKey]['block'] if holderKey in blocks else holderKey
                    self.logError(f"The {label} sets maxTransferSize '{conn['maxTransferSize']}', which is a "
                                  f"parameter that block '{holderName}', which holds the connection, does not "
                                  f"take. The channel '{holderName}' builds for the connection reads the "
                                  f"override from its own Config, so an override is a number of bytes, a project "
                                  f"constant, or a parameter of '{holderName}'. Binding the interface's "
                                  f"maxTransferSize to a parameter instead sizes every port of interface "
                                  f"'{conn['interface']}'.")
                    continue
            for end in conn['ends'].values():
                if end['instanceKey'] not in reachable:
                    continue
                blockKey = instances[end['instanceKey']]['instanceTypeKey']
                # An end whose block declares another interface for the port is
                # bridged by an adapter, so the port keeps its own interface's size.
                declared = self._declaredPortInterfaceKey(blocks[blockKey], end['portName'])
                intfKey = declared or conn['interfaceKey']
                portIntf.setdefault((blockKey, end['portName']), intfKey)
                source = conn if overridden and intfKey == conn['interfaceKey'] else None
                inherits = instances[end['instanceKey']]['inheritContainerParam']
                for variant in instanceVariants(end['instanceKey']):
                    items = reached.setdefault((blockKey, end['portName']), dict()).setdefault(variant, list())
                    if source is None or not holderParam:
                        items.append((source, intfKey, label))
                        continue
                    for holderVariant in sorted({variant} if inherits else holderVariants(holderKey)):
                        bytesAt = int(boundValue(holderKey, holderVariant, conn['maxTransferSizeKey']))
                        where = f" at variant '{holderVariant}' of block '{blocks[holderKey]['block']}'" \
                            if holderVariant else ''
                        items.append(({'bytes': bytesAt, 'maxTransferSize': conn['maxTransferSize']}, intfKey,
                                      label + where))

        # A connectionMaps entry hands its block's port to a child's port, so
        # the child port is reached by whatever reaches the block port.
        mapsByChildPort = dict()
        for cm in self.flatData['connectionMaps'].values():
            portIntf.setdefault((cm['blockKey'], cm['portName']),
                                self._declaredPortInterfaceKey(blocks[cm['blockKey']], cm['portName'])
                                or cm['interfaceKey'])
            if cm['instanceKey'] in reachable:
                childKey = instances[cm['instanceKey']]['instanceTypeKey']
                mapsByChildPort.setdefault((childKey, cm['instancePortName']), list()).append(cm)
        resolved = dict()

        def contributions(portKey):
            if portKey in resolved:
                return resolved[portKey]
            ret = {variant: list(items) for variant, items in reached.get(portKey, dict()).items()}
            for cm in mapsByChildPort.get(portKey, ()):
                instRow = instances[cm['instanceKey']]
                declared = self._declaredPortInterfaceKey(blocks[portKey[0]], portKey[1])
                intfKey = declared or cm['interfaceKey']
                portIntf.setdefault(portKey, intfKey)
                where = (f" through connectionMaps entry for port '{cm['portName']}' of block "
                         f"'{cm['block']}' ({self.diagnosticLocation(cm['_context'], cm.get('lc'))})")
                for parentVariant, items in contributions((cm['blockKey'], cm['portName'])).items():
                    variants = {parentVariant} if instRow['inheritContainerParam'] \
                        else instanceVariants(cm['instanceKey'])
                    for variant in variants:
                        ret.setdefault(variant, list()).extend(
                            (source if intfKey == cm['interfaceKey'] else None, intfKey, label + where)
                            for source, _intfKey, label in items)
            resolved[portKey] = ret
            return ret

        sizes = dict()
        errors = False
        for blockKey, why in oneChannelPerPort.items():
            blockRow = blocks[blockKey]
            blockName = blockRow['block']
            portNames = set(blockRow.get('ports', dict())) | set(blockRow.get('registerPorts', dict()))
            portNames |= {portName for (key, portName) in set(reached) | set(mapsByChildPort) | set(portIntf)
                          if key == blockKey}
            for portName in sorted(portNames):
                portKey = (blockKey, portName)
                found = contributions(portKey)
                intf = interfaces[self._declaredPortInterfaceKey(blockRow, portName) or portIntf[portKey]]
                # The port's single size reaches the channel only on a
                # multi-cycle interface, and the agent only on a type with
                # uvmMaxTransferBytes.
                intfDef = self.flatData['interface_defs'][intf['interfaceTypeKey']]
                sizeUsed = bool(intf['multiCycleMode']) or bool(blockRow['hasUvm'] and intfDef['uvmMaxTransferBytes'])
                variants = set(found) | set(standalone[blockKey])
                if not standalone[blockKey]:
                    variants.add('')
                byVariant = dict()
                overrides = list()
                for variant in sorted(variants):
                    interfaceBytes = sizeAt(intf['maxTransferSize'], intf['maxTransferSizeKey'], blockKey, variant,
                                            f"Interface '{intf['interface']}'")
                    bySize = dict()
                    for source, itemIntfKey, label in found.get(variant, ()):
                        if source is None:
                            itemIntf = interfaces[itemIntfKey]
                            bySize.setdefault(sizeAt(itemIntf['maxTransferSize'], itemIntf['maxTransferSizeKey'],
                                                     blockKey, variant, f"Interface '{itemIntf['interface']}'"),
                                              list()).append(f"{label}, the interface's maxTransferSize")
                            continue
                        if 'bytes' in source:
                            size = source['bytes']
                        else:
                            size = sizeAt(source['maxTransferSize'], source['maxTransferSizeKey'], blockKey, variant,
                                          f"The {label}")
                        if size <= 0:
                            self.logError(f"The {label} sets maxTransferSize '{source['maxTransferSize']}', which is "
                                          f"{size} bytes at port '{portName}' of block '{blockName}'. An override is "
                                          f"a positive number of bytes; remove it to keep the interface's size.")
                            continue
                        # An override equal to the interface's size changes nothing.
                        if size != interfaceBytes:
                            overrides.append((variant, label))
                        bySize.setdefault(size, list()).append(f"{label}, its maxTransferSize")
                    variantWords = f" at variant '{variant}'" if variant else ''
                    if len(bySize) > 1 and sizeUsed:
                        listed = '; '.join(f"{size} bytes from {', '.join(labels)}"
                                           for size, labels in sorted(bySize.items()))
                        printError(f"Port '{portName}' of block '{blockName}'{variantWords} is reached by "
                                   f"connections that give it different transfer sizes: {listed}. Block "
                                   f"'{blockName}' {why}, and the port takes one transfer size per variant; "
                                   f"give these connections the same maxTransferSize, or none.")
                        errors = True
                    byVariant[variant] = next(iter(bySize)) if len(bySize) == 1 else interfaceBytes
                channelBytes = None
                if overrides and intf['multiCycleMode']:
                    if len(set(byVariant.values())) > 1:
                        listed = ', '.join(f"{size} bytes at variant '{variant}'"
                                           for variant, size in sorted(byVariant.items()))
                        origins = '; '.join(sorted({f"{label} at variant '{variant}'" for variant, label in overrides}))
                        printError(f"Port '{portName}' of parameterized block '{blockName}' has transfer "
                                   f"size {listed}. The override comes from {origins}; a variant reached by "
                                   f"no override takes the interface's maxTransferSize. {blockName}Channels "
                                   f"is one class template over Config, so its multi-cycle channel takes one "
                                   f"size. Remove the override, or replace it by binding the interface's "
                                   f"maxTransferSize to a parameter of '{blockName}' so each Config carries "
                                   f"its own size; that binding sizes every port of interface "
                                   f"'{intf['interface']}'.")
                        errors = True
                    channelBytes = next(iter(byVariant.values()))
                sizes[portKey] = {'bytes': byVariant, 'channelBytes': channelBytes}
        if errors:
            exit(warningAndErrorReport())
        self.config.setConfig('PORTTRANSFERSIZES', sizes, bin=True)

    def calcVariantSourceBlocks(self):
        # The blocks whose declared variants supply each block's Config, normally
        # the block itself. `inheritContainerParam` gives an instance its
        # container's whole Config, so inherited sites add their containers as
        # sources, transitively when a container inherits too.
        #
        # Only this build's design tree counts, matching getRegistrarConfigView:
        # a referenced child project's standalone harness is in the same flat
        # table but is not built here, and one of its rows would otherwise put a
        # block back on its own variants.
        reachable = self.config.getConfig('REACHABLEINSTANCES')
        containers = dict()
        keyed = set()
        for instanceKey, row in self.flatData['instances'].items():
            if instanceKey not in reachable:
                continue
            if row['inheritContainerParam']:
                containers.setdefault(row['instanceTypeKey'], set()).add(row['containerKey'])
            else:
                keyed.add(row['instanceTypeKey'])

        def sources(blockKey):
            ret = {blockKey} if blockKey in keyed or blockKey not in containers else set()
            for containerKey in containers.get(blockKey, ()):
                ret.update(sources(containerKey))
            return ret

        self.variantSourceBlocks = {row['blockKey']: sorted(sources(row['blockKey']))
                                    for row in self.flatData['blocks'].values()}
        self.config.setConfig('VARIANTSOURCEBLOCKS', self.variantSourceBlocks, bin=True)

    def calcVariantConfigDescriptors(self):
        """Persist the Config descriptors selected by later pair derivations."""
        blocks = {row['blockKey']: row for row in self.flatData['blocks'].values()}
        constants = {row['constantKey']: row for row in self.flatData['constants'].values()}
        rowsByBlock = dict()
        for contextRows in self.data['parametersvariantsparams'].values():
            for row in contextRows.values():
                rowsByBlock.setdefault(row['blockKey'], []).append(row)
        paramsByBlock = dict()
        for row in self.flatData['blocksparams'].values():
            paramsByBlock.setdefault(row['blockKey'], []).append(row)

        resolver = ValueResolver(self)

        def resolvedValue(row):
            # A named binding value is a constant or an enum member.
            valueKey = row['valueKey']
            if valueKey:
                return resolver.lookupNamedRow(valueKey, 'variant binding value')['value']
            return row['value']

        configModules = self.config.getConfig('CONFIGMODULES')
        descriptors = dict()
        defaultDescriptors = dict()
        for blockKey, block in blocks.items():
            if not block['isParameterizable'] or blockKey not in paramsByBlock:
                descriptors[blockKey] = []
                continue
            configContext = block['configContext']
            # Foreignness keys on the block's owner, wherever its ipParameters are declared.
            blockOwnerProject = self.contextOwningProject[block['_context']]
            blockParams = paramsByBlock[blockKey]
            paramConstants = [constants[row['paramSourceKey']] for row in blockParams]
            # Keyed by identity so a consumer reaches this block's own constant,
            # not a same-spelled one another block names in the same context.
            paramSourceKeys = {row['constant']: row['constantKey'] for row in paramConstants}

            rowsByProject = dict()
            for row in rowsByBlock.get(blockKey, ()):
                rowsByProject.setdefault(row['projectName'], []).append(row)
            projectOrder = ([blockOwnerProject] if blockOwnerProject in rowsByProject else []) + \
                sorted(project for project in rowsByProject if project != blockOwnerProject)
            blockDescriptors = list()
            ownerDefault = None
            for project in projectOrder:
                projectRows = rowsByProject[project]
                variants = sorted({row['variant'] for row in projectRows})
                for variant in variants:
                    variantRows = {row['param']: row for row in projectRows
                                   if row['variant'] == variant}
                    values = {row['constant']:
                              resolvedValue(variantRows[row['constant']])
                              if row['constant'] in variantRows else row['value']
                              for row in paramConstants}
                    descriptor = {
                        'variant': variant,
                        'declaringProject': project,
                        'block': block['block'],
                        'configContext': configContext,
                        'isForeign': project != blockOwnerProject,
                        'structName': configStructName(
                            configModules[(project, blockKey)]['stub'], variant),
                        'configModule': configModules[(project, blockKey)]['moduleName'],
                        'values': values,
                        'paramSourceKeys': paramSourceKeys,
                        'containerSourced': {
                            param: row['containerParam']
                            for param, row in variantRows.items()
                            if row['containerParam']},
                        # Params bound by naming a constant, mapped to that
                        # name and its qualified key. A sub-block instantiation
                        # sits inside a parent module and emits the name, so a
                        # parent parameter of that name flows its value down; a
                        # standalone top has no such scope and uses `values`
                        # instead. The key names the context the parent imports.
                        'valueSymbols': {
                            param: {'spelling': row['value'], 'key': row['valueKey'],
                                    'isEnumMember': row['valueKey'] in self.qualEnums}
                            for param, row in variantRows.items()
                            if row['valueKey']},
                    }
                    blockDescriptors.append(descriptor)
                    if project == blockOwnerProject and variant == 'default':
                        ownerDefault = descriptor
            descriptors[blockKey] = blockDescriptors
            # An owner-declared 'default' variant is the block's default Config
            # (configStructName gives both the same name); no synthetic entry is
            # persisted beside it.
            defaultDescriptors[blockKey] = ownerDefault if ownerDefault is not None else {
                'variant': '', 'declaringProject': blockOwnerProject, 'block': block['block'],
                'configContext': configContext,
                'structName': block['defaultConfig'],
                'configModule': configModules[(blockOwnerProject, blockKey)]['moduleName'],
                'values': {row['constant']: row['value'] for row in paramConstants},
                'paramSourceKeys': paramSourceKeys,
                'containerSourced': {}, 'valueSymbols': {},
            }
        self.variantConfigDescriptors = descriptors
        self.config.setConfig('VARIANTCONFIGDESCRIPTORS', descriptors, bin=True)
        self.config.setConfig('DEFAULTCONFIGDESCRIPTORS', defaultDescriptors, bin=True)

    def calcRegistrarPairs(self):
        """Persist the complete registration and VL-top contract per block pair."""
        blocks = {row['blockKey']: row for row in self.flatData['blocks'].values()}
        reachable = self.config.getConfig('REACHABLEINSTANCES')
        instances = {key: row for key, row in self.flatData['instances'].items()
                     if key in reachable
                     and row['containerKey'] in blocks}
        descriptors = self.config.getConfig('VARIANTCONFIGDESCRIPTORS')
        constants = {row['constantKey']: row for row in self.flatData['constants'].values()}
        foreignHeaders = self.config.getConfig('FOREIGNCONFIGHEADERS')

        paramsByBlock = dict()
        for row in self.flatData['blocksparams'].values():
            paramsByBlock.setdefault(row['blockKey'], []).append(row)
        instanceVariantDeclarers = self.config.getConfig('INSTANCEVARIANTDECLARERS')

        def selectedDescriptor(inst):
            # One descriptor per (project, label); resolveInstanceVariantDeclarers chose the project.
            if not inst['variant']:
                return None
            declaringProject = instanceVariantDeclarers[inst['instanceKey']]
            (descriptor,) = [d for d in descriptors[inst['instanceTypeKey']]
                             if d['variant'] == inst['variant']
                             and d['declaringProject'] == declaringProject]
            return descriptor

        configModules = self.config.getConfig('CONFIGMODULES')

        def literalConfig(child, descriptor):
            if descriptor is None:
                # A child parameterizable only through its own children declares
                # no params and has no Config module.
                owner = self.contextOwningProject[child['_context']]
                configModule = configModules[(owner, child['blockKey'])]['moduleName'] \
                    if paramsByBlock.get(child['blockKey']) else None
                return {'kind': 'default', 'name': child['defaultConfig'],
                        'configContext': child['configContext'],
                        'configModule': configModule}
            return {'kind': 'descriptor', 'descriptor': descriptor}

        def appendUnique(entries, entry, parentName, childName):
            for current in entries:
                if current['variant'] != entry['variant']:
                    continue
                if current != entry:
                    raise ValueError(
                        f"Parent-child pair '{parentName}' -> '{childName}' maps "
                        f"factory variant '{entry['variant']}' to more than one "
                        f"concrete Config")
                return
            entries.append(entry)

        def appendConfig(entries, entry):
            if entry not in entries:
                entries.append(entry)

        # (owner project, child) pairs that carry a pair-specific registration in
        # the OWNER's build, over every instance (reachable here or not): the
        # owner's VlRegistrar TU then #includes pair-top headers only that build
        # generates, so a composing build must not compile it.
        pairSpecificChildren = set()
        # A pair's factory domain depends only on its identities, so it exists
        # for every contained instance: block artifacts are rendered for blocks
        # outside this build's tree too, and a build composing one of them
        # registers the pair under this same domain.
        factoryProjects = dict()
        for inst in self.flatData['instances'].values():
            if inst['containerKey'] not in blocks:
                continue
            owner = self.contextOwningProject[blocks[inst['containerKey']]['_context']]
            factoryProjects[(inst['containerKey'], inst['instanceTypeKey'])] = (
                f"{owner}.{self.blockModuleName[inst['containerKey']]}."
                f"{self.blockModuleName[inst['instanceTypeKey']]}")
            if inst['inheritContainerParam']:
                containerSourced = True
            else:
                descriptor = selectedDescriptor(inst)
                containerSourced = descriptor is not None and bool(descriptor['containerSourced'])
            if containerSourced:
                pairSpecificChildren.add((owner, inst['instanceTypeKey']))

        pairs = dict()
        childrenByParent = dict()
        parentsByChild = dict()
        for inst in instances.values():
            childrenByParent.setdefault(inst['containerKey'], []).append(inst)
            parentsByChild.setdefault(inst['instanceTypeKey'], set()).add(inst['containerKey'])

        top = next((row['instanceTypeKey'] for row in self.flatData['instances'].values()
                    if row['container'] == '_topInstance'), None)
        # The project whose harness this build runs; it owns the pairs whose
        # internal Verilated tops are built here.
        topOwner = self.contextOwningProject[blocks[top]['_context']] \
            if top is not None else self.config.getConfig('PROJECTNAME')
        activeConfigs = {top: [{'variant': '', 'config': None, 'values': {}}]} \
            if top is not None else {}
        reachableBlocks = set(activeConfigs)
        for inst in instances.values():
            reachableBlocks.add(inst['containerKey'])
            reachableBlocks.add(inst['instanceTypeKey'])
        for blockKey in reachableBlocks:
            if not paramsByBlock.get(blockKey):
                activeConfigs.setdefault(
                    blockKey, [{'variant': '', 'config': None, 'values': {}}])
        pending = set(reachableBlocks)
        processed = set()
        while pending:
            ready = sorted(blockKey for blockKey in pending
                           if blockKey in activeConfigs
                           and (parentsByChild.get(blockKey, set()) <= processed
                                or not paramsByBlock.get(blockKey)))
            if not ready:
                raise ValueError("Reachable block containment graph could not be ordered")
            for parentKey in ready:
                pending.remove(parentKey)
                processed.add(parentKey)
                parent = blocks[parentKey]
                for inst in childrenByParent.get(parentKey, []):
                    childKey = inst['instanceTypeKey']
                    child = blocks[childKey]
                    pairKey = (parentKey, childKey)
                    parentIdentity = self.blockModuleName[parentKey]
                    childIdentity = self.blockModuleName[childKey]
                    parentSvName = self.blockSvModuleName[parentKey]
                    childSvName = self.blockSvModuleName[childKey]
                    pairOwner = self.contextOwningProject[parent['_context']]
                    childOwner = self.contextOwningProject[child['_context']]
                    pair = pairs.setdefault(pairKey, {
                        'parentKey': parentKey,
                        'childKey': childKey,
                        'parent': parent['block'],
                        'child': child['block'],
                        'ownerProject': pairOwner,
                        'parentModuleIdentity': parentIdentity,
                        'childModuleIdentity': childIdentity,
                        'artifactStem': child['block'],
                        'pairVlStem': (
                            f'p{len(parentSvName)}_{parentSvName}_'
                            f'c{len(childSvName)}_{childSvName}'),
                        'factoryProject': factoryProjects[pairKey],
                        'variantDescriptors': {},
                        'modelRegistrations': [],
                        'verifRegistrations': [],
                        'ownerPairSpecific': (pairOwner, childKey) in pairSpecificChildren,
                    })
                    descriptor = None if inst['inheritContainerParam'] else \
                        selectedDescriptor(inst)
                    if descriptor is not None and inst['variant']:
                        prior = pair['variantDescriptors'].get(inst['variant'])
                        if prior is not None and prior != descriptor:
                            raise ValueError(
                                f"Parent-child pair '{parent['block']}' -> "
                                f"'{child['block']}' selects more than one descriptor "
                                f"for variant '{inst['variant']}'")
                        pair['variantDescriptors'][inst['variant']] = descriptor
                    containerTyped = bool(inst['inheritContainerParam']
                                          or (descriptor is not None
                                              and descriptor['containerSourced']))
                    concrete = list()
                    if inst['inheritContainerParam']:
                        for parentConfig in activeConfigs[parentKey]:
                            concrete.append({
                                'variant': parentConfig['variant'],
                                'config': parentConfig['config'],
                                'values': {param['param']:
                                           parentConfig['values'][param['param']]
                                           for param in paramsByBlock.get(childKey, [])},
                                'pairSpecific': True,
                            })
                    elif containerTyped:
                        for parentConfig in activeConfigs[parentKey]:
                            values = dict(descriptor['values'])
                            for childParam, parentParam in descriptor['containerSourced'].items():
                                values[childParam] = parentConfig['values'][parentParam]
                            concrete.append({
                                'variant': parentConfig['variant'],
                                'config': {'kind': 'template',
                                           'descriptor': descriptor,
                                           'container': parentConfig['config']},
                                'values': values,
                                'pairSpecific': True,
                            })
                    else:
                        config = literalConfig(child, descriptor) \
                            if child['isParameterizable'] else None
                        # descriptor is None only for a params-less child; an unlabelled
                        # instance of a params-declaring block is rejected at parse.
                        values = descriptor['values'] if descriptor is not None else {}
                        concrete.append({'variant': inst['variant'],
                                         'config': config, 'values': values,
                                         'pairSpecific': False})
                        appendUnique(pair['modelRegistrations'],
                                     {'variant': inst['variant'], 'config': config},
                                     parent['block'], child['block'])

                    childConfigs = activeConfigs.setdefault(childKey, [])
                    for config in concrete:
                        appendConfig(childConfigs, config)
                        # An integrator swaps a reused IP whole through its own
                        # foreign top and never Verilates the IP's internal
                        # pairs, whose trampolines only the owner generates.
                        if config['pairSpecific'] and pairOwner != topOwner:
                            continue
                        if child['hasVl']:
                            if paramsByBlock.get(childKey):
                                suffix = sanitizeIdentifierToken(
                                    config['variant'] or 'default')
                                if config['pairSpecific']:
                                    # The pair stem already spells both SV names.
                                    fileStub = f"{pair['pairVlStem']}_{suffix}"
                                    physicalFileStub = f"{child['block']}_{suffix}"
                                    topModule = artifactPaths.unprefixedStem(
                                        self.projectLayout[pairOwner]['fileMap']['vlSvWrapPair'],
                                        fileStub)
                                else:
                                    expression = config['config']
                                    configDescriptor = None if expression is None \
                                        or expression['kind'] == 'default' \
                                        else expression['descriptor']
                                    if configDescriptor is not None \
                                            and configDescriptor['isForeign']:
                                        foreign = foreignHeaders[
                                            (configDescriptor['declaringProject'],
                                             childKey)]
                                        fileStub = f"{foreign['stub']}_{suffix}"
                                        topModule = self.svWrapperNames[childKey][
                                            'foreignVariantTops'][
                                            configDescriptor['declaringProject']][
                                            config['variant']]
                                    else:
                                        fileStub = f"{child['block']}_{suffix}"
                                        topModule = self.svWrapperNames[childKey][
                                            'variantTops'][config['variant']]
                                    physicalFileStub = fileStub
                            else:
                                fileStub = child['block']
                                physicalFileStub = fileStub
                                topModule = self.svWrapperNames[childKey]['bodyModule']
                            appendUnique(pair['verifRegistrations'], {
                                **config,
                                'fileStub': fileStub,
                                'physicalFileStub': physicalFileStub,
                                'topModule': topModule,
                                'dutClass': f'V{topModule}',
                                'dutHeader': f'V{topModule}.h',
                                'vcsDutClass': topModule,
                                'vcsDutHeader': f'{topModule}.h',
                                'xceliumDutClass': topModule,
                                'xceliumDutHeader': f'{topModule}_xcelium.h',
                                'questaDutClass': topModule,
                                'questaDutHeader': f'{topModule}_questa.h',
                            }, parent['block'], child['block'])
        for pair in pairs.values():
            pair['modelRegistrations'].sort(key=lambda entry: entry['variant'])
            pair['verifRegistrations'].sort(key=lambda entry: entry['variant'])
            pair['hasModelRegistrations'] = bool(pair['modelRegistrations'])
        for pair in pairs.values():
            pair['aggregateHasModelRegistrations'] = any(
                entry['hasModelRegistrations']
                for entry in pairs.values()
                if entry['childKey'] == pair['childKey']
                and entry['ownerProject'] == pair['ownerProject'])
        topOwners = dict()
        for pairKey, pair in pairs.items():
            for registration in pair['verifRegistrations']:
                top = registration['topModule']
                owner = topOwners.get(top)
                current = (pairKey, registration['variant'],
                           registration['values'])
                if owner is not None and owner[2] != current[2]:
                    raise ValueError(
                        f"Verilated wrapper top identity '{top}' is shared by "
                        f"{owner} and {current}")
                topOwners[top] = current
        self.config.setConfig('REGISTRARPAIRS', pairs, bin=True)
        self.config.setConfig('PAIRFACTORYPROJECTS', factoryProjects, bin=True)
        self.calcVlTops(pairs, blocks, descriptors, paramsByBlock, foreignHeaders)

    def calcVlTops(self, pairs, blocks, descriptors, paramsByBlock, foreignHeaders):
        # Every HDL verification-wrapper top with the widths of its block's
        # module-local parameterizable structures evaluated at that top's
        # parameter values. The simulator boundary files (VCS port map, Xcelium
        # foreign-module shell) need integer pin widths, which only the create-time
        # resolver can produce; the read-only view pairs them with the pin list.
        # The top set mirrors artifactPaths.artifactRows: pair registrations,
        # the bare per-label tops, the owner-qualified foreign tops, and the
        # single top of a block without params, named as SVWRAPPERNAMES names them.
        vlTops = dict()
        project = self.config.getConfig('PROJECTNAME')

        def record(topModule, blockKey, values):
            if topModule in vlTops:
                return
            # The resolver overrides constants by qualified key; registrations
            # and descriptors carry values by the block's parameter name.
            bindings = {row['paramSourceKey']: values[row['param']]
                        for row in paramsByBlock.get(blockKey, [])}
            resolver = ValueResolver(self, values=bindings, context=blocks[blockKey]['_context'])
            g.cur.execute("SELECT declKind, declKey FROM blockParameterizedDecls "
                          "WHERE blockKey = ? AND declKind IN ('structure', 'type') ORDER BY orderIndex",
                          (blockKey,))
            declKeys = {'structures': set(), 'types': set()}
            for row in g.cur.fetchall():
                declKeys['types' if row['declKind'] == 'type' else 'structures'].add(row['declKey'])
            # getVlTopBoundaryPins sizes a pin for every declared port, so the
            # widths also cover parameterizable payloads a port carries that
            # the block does not declare itself.
            for portRow in blocks[blockKey].get('ports', {}).values():
                for structRow in self.flatData['interfaces'][portRow['interfaceKey']].get('structures', {}).values():
                    kind = structRow['structureKind']
                    if self.flatData[kind][structRow['structureKey']]['isParameterizable']:
                        declKeys[kind].add(structRow['structureKey'])
            vlTops[topModule] = {
                'blockKey': blockKey,
                'structWidths': {key: resolver.structureWidth(key) for key in declKeys['structures']},
                'typeWidths': {key: resolver.typeWidth(key) for key in declKeys['types']},
            }

        def ownValues(blockKey, descriptor):
            return {row['param']: descriptor['values'][row['param']]
                    for row in paramsByBlock[blockKey]}

        for pair in pairs.values():
            for registration in pair['verifRegistrations']:
                record(registration['topModule'], pair['childKey'], registration['values'])
        for blockKey, block in blocks.items():
            if not block['hasVl']:
                continue
            if not paramsByBlock.get(blockKey):
                record(self.svWrapperNames[blockKey]['bodyModule'], blockKey, {})
                continue
            standalone = variantSelection.standaloneVariantDescriptors(self.config, blockKey)
            for variant, descriptor in standalone.items():
                record(self.svWrapperNames[blockKey]['variantTops'][variant], blockKey,
                       ownValues(blockKey, descriptor))
            foreign = foreignHeaders.get((project, blockKey))
            if foreign is None:
                continue
            for sourceBlock in self.variantSourceBlocks[blockKey]:
                for descriptor in descriptors[sourceBlock]:
                    if descriptor['declaringProject'] == project \
                            and descriptor['variant'] in foreign['vlVariants']:
                        record(self.svWrapperNames[blockKey]['foreignVariantTops'][project][
                                   descriptor['variant']],
                               blockKey, ownValues(blockKey, descriptor))
        self.config.setConfig('VLTOPS', vlTops, bin=True)

    def declaredVariantLabels(self):
        # Per block, the variant labels the block itself declares, in the order
        # the YAML declares them. A block that declares none is absent.
        labels = dict()
        for variantRows in self.data['parametersvariants'].values():
            for row in variantRows.values():
                labels.setdefault(row['blockKey'], list()).append(row['variant'])
        return labels

    def validateVariantSourceLabelCollision(self):
        """Reject one variant label declared by two of a block's variant sources.

        A source may be the child itself or a container supplying an inherited
        Config. If two sources declare the same label, the label no longer says
        which Config a site meant.
        """
        variantLabels = self.declaredVariantLabels()
        for qualBlock, blockRow in self.flatData['blocks'].items():
            sourceBlocks = self.variantSourceBlocks[qualBlock]
            if len(sourceBlocks) < 2:
                continue
            declaredBy = dict()
            for sourceBlock in sourceBlocks:
                for label in variantLabels.get(sourceBlock, ()):
                    priorBlock = declaredBy.setdefault(label, sourceBlock)
                    if priorBlock == sourceBlock:
                        continue
                    printError(
                        f"Variant '{label}' is declared by block "
                        f"'{self.flatData['blocks'][priorBlock]['block']}' and by block "
                        f"'{self.flatData['blocks'][sourceBlock]['block']}', and block "
                        f"'{blockRow['block']}' sources its Config from both. '{label}' therefore names "
                        f"two different Configs of '{blockRow['block']}', and the HDL "
                        f"wrapper, the Config selection and the factory registration each "
                        f"pick one on their own. Rename the variant on one of the two "
                        f"declaring blocks.")
                    exit(warningAndErrorReport())

    def validateContainerSourcedTestbench(self):
        """Reject a testbench on a block whose Config comes from its container.

        A testbench builds one DUT at one named variant. A parameterizable block
        every instance of which inherits its container's Config declares no
        variant of its own, so the only labels in reach belong to the container
        and none of them names a Config of this block. Testbenches are not owed
        to every block: a block that wants one declares a variant for the purpose.
        """
        blocksWithParams = {row['blockKey'] for row in self.flatData['blocksparams'].values()}
        variantLabels = self.declaredVariantLabels()
        for qualBlock, blockRow in self.flatData['blocks'].items():
            if not blockRow['isParameterizable'] or qualBlock in variantLabels:
                continue
            fileMap = self.projectLayout[self.contextOwningProject[blockRow['_context']]]['fileMap']
            sourceBlocks = [b for b in self.variantSourceBlocks[qualBlock] if b != qualBlock]
            if not sourceBlocks:
                continue
            condData = artifactPaths.blockCondRow(blockRow, blocksWithParams)
            selected = [key for key, fileDefinition in fileMap.items()
                        if fileDefinition.get('dutVariant', False)
                        and artifactPaths.fileMapCondMatch(fileDefinition, condData)]
            if not selected:
                continue
            selectors = ', '.join(sorted({f"{field}:" for key in selected
                                          for field in fileMap[key].get('cond', {})}))
            sourceNames = ', '.join(f"'{self.flatData['blocks'][b]['block']}'"
                                    for b in sourceBlocks)
            printError(
                f"Block '{blockRow['block']}' carries a testbench (fileMap "
                f"{', '.join(selected)}, selected by {selectors} on the block) but "
                f"declares no variant of its own: every instance of it inherits its "
                f"container's Config, so it sources its Config from {sourceNames}. A "
                f"testbench builds one DUT at one named variant, and a container's label "
                f"names no Config of this block. Declare a variant on "
                f"'{blockRow['block']}' for testbench purposes, or clear {selectors}.")
            exit(warningAndErrorReport())

    def validateParameterizedSocketHasModel(self):
        """A parameterizable socket shell with no model is built but never registered.

        The assembler's registrar (templates/systemc/blockRegistrar.py) registers
        a parameterizable block's socket shell, and it is generated only for a
        block with a model. Rejecting the combination here beats a run-time
        factory miss.
        """
        for blockRow in self.flatData['blocks'].values():
            if not blockRow['hasSkt'] or not blockRow['isParameterizable'] or blockRow['hasMdl']:
                continue
            printError(
                f"Block '{blockRow['block']}' (file {blockRow['_context']}) declares "
                f"hasSkt: true and is parameterizable, but has hasMdl: false. A "
                f"parameterizable socket shell is registered by the registrar "
                f"generated for blocks with a model, so this shell would never be "
                f"registered. Set hasMdl: true on '{blockRow['block']}' or clear hasSkt.")
            exit(warningAndErrorReport())

    def validateBlockTimeouts(self, tree):
        """Checks each timeouts: row of a block. The model declares count
        timers, so count is one integer of at least 1 in every variant. value,
        when given, is a positive integer: a literal, a constant, an enum
        member or one of the block's params, which an ipParameters constant
        backs. A wait counted in cycles names the block clock that counts it,
        and only such a wait names a clock. tree is the project's clockTree: it holds every block's
        clocks, the implicit clk included, and the names the block's generated
        class already declares.
        """
        resolver = ValueResolver(self)
        for blockKey, blockRow in self.flatData['blocks'].items():
            if 'timeouts' not in blockRow:
                continue
            domain = tree.blocks[blockKey]
            for name, row in blockRow['timeouts'].items():
                where = (f"In {self.diagnosticLocation(row['_context'], row.get('lc'))}, timeout "
                         f"'{name}' of block '{blockRow['block']}'")
                if name == 'timeoutLocks':
                    self.logError(f"{where} takes the name of the a2cTimeoutLocks member the "
                                  f"generated class declares for the block's timeouts. Rename the timeout.")
                if name in domain.names:
                    self.logError(f"{where} takes the name of the block's {domain.names[name]} "
                                  f"'{name}', which the generated class also declares. Rename the timeout.")
                if row['count'] != '':
                    self._validateFixedCount(where, blockRow['block'], row, row['_context'],
                                             "The model declares the same number of timers in every variant",
                                             "remove count for one timer")
                value = row['value']
                if value != '':
                    valueKey = resolver.qualifyKey(value, row['_context'], fatal=False)
                    if valueKey is None:
                        self.logError(f"{where} sets value: {value}, which is not a number, a parameter of "
                                      f"block '{blockRow['block']}', or a constant or enum declared in "
                                      f"'{row['_context']}' or any file it includes.")
                    resolved = resolver.lookupNamedRow(valueKey, 'value')['value'] if valueKey else value
                    if isinstance(resolved, bool) or not isinstance(resolved, int) or resolved < 1:
                        self.logError(f"{where} sets value: {value}, which resolves to {resolved!r}. value "
                                      f"must be a positive integer; give a fraction in a smaller timeUnit.")
                clock = row['clock']
                if row['timeUnit'] == 'cycles' and clock == '':
                    self.logError(f"{where} sets timeUnit: cycles but no clock. A wait counted in "
                                  f"cycles names the block clock that counts it; add clock:.")
                if row['timeUnit'] != 'cycles' and clock != '':
                    self.logError(f"{where} sets clock: {clock} with timeUnit: {row['timeUnit']}. Only "
                                  f"a wait counted in cycles names a clock; remove clock:, or set "
                                  f"timeUnit: cycles.")
                if clock != '' and clock not in domain.clocks:
                    self.logError(f"{where} sets clock: {clock}, which is not a clock of block "
                                  f"'{blockRow['block']}'. Its clocks are: "
                                  f"{', '.join(domain.clocks) or 'none'}.")

    # Names the HDL wrapper class (templates/systemc/module_hdl_wrapper.py)
    # declares once, or uses unqualified from its bases, whatever its clocks,
    # resets and ports. reset_driver_clk is reset_driver()'s clock parameter.
    HDL_WRAPPER_MEMBERS = ('dut_hdl', 'vl_trace', 'end_of_simulation', 'clock_step', 'clock_gen_gatable',
                           'toggle_clock', 'clock_gen', 'reset_driver', 'reset_driver_clk',
                           'wait', 'next_trigger', 'name', 'sensitive', 'dont_initialize', 'end_ctor_init',
                           'getAltName')

    @staticmethod
    def hdlWrapperDerivedMembers(clocks, resets, ports):
        """(kind, item, member) for each member the HDL wrapper derives from
        the given (name, direction) clocks and resets and port names."""
        import pysrc.intf_gen_utils as intf_gen_utils
        derived = []
        for c, direction in clocks:
            derived += [('clock', c, member) for member in (
                [c, f'{c}_half_', f'clock_gen_{c}', f'clock_gen_{c}_started_', f'clock_gen_{c}_fall_',
                 f'clock_gen_{c}__m'] if direction == 'input' else [c, f'{c}_edges_', f'{c}_edge_count'])]
        for r, direction in resets:
            derived += [('reset', r, member) for member in (
                [r, f'reset_driver_{r}'] if direction == 'input' else [r, f'{r}_released_', f'{r}_release_track'])]
        for p in ports:
            derived += [('port', p, member) for member in intf_gen_utils.sc_hdl_member_names(p)]
        return derived

    def firstHdlWrapperMemberClash(self, derived):
        """The first (kind, item, member, declaredBy) whose member an earlier
        entry of derived, or the wrapper itself, already declares; None if
        there is none."""
        declaredBy = {member: 'the wrapper itself' for member in self.HDL_WRAPPER_MEMBERS}
        for kind, item, member in derived:
            source = f"{kind} '{item}'"
            first = declaredBy.setdefault(member, source)
            if first != source:
                return kind, item, member, first
        return None

    def validateHdlWrapperMemberNames(self, tree):
        """Clock, reset and port names are free text, and the HDL wrapper of a
        hasVl block derives members from them (clk gives clock_gen_clk__m, as
        does a clock clk__m's clock_gen_<clock>; a clock gatable gives the
        helper clock_gen_gatable; a port p gives p_hdl_inst and p_bfm_inst).
        Each derived member must be distinct from every other and from the
        names the wrapper declares or uses unqualified. A block with no clock
        gets its project's default clock and reset, as the wrapper does: a clash
        between those two is reported once, at the project entry.
        tree is the project's clockTree.
        """
        projectDefaults = dict()
        for blockKey, blockRow in self.flatData['blocks'].items():
            if blockRow['hasVl'] and not tree.blocks[blockKey].clocks:
                projectDefaults.setdefault(self.contextOwningProject[blockRow['_context']], None)
        for project in projectDefaults:
            clockRow = next(row for row in self.data['clocks'][project].values() if row['default'])
            resetRow = next(row for row in self.data['resets'][project].values() if row['default'])
            projectDefaults[project] = ([(clockRow['clock'], 'input')], [(resetRow['reset'], 'input')])
            clash = self.firstHdlWrapperMemberClash(
                self.hdlWrapperDerivedMembers(*projectDefaults[project], []))
            if clash:
                kind, item, member, first = clash
                row = clockRow if kind == 'clock' else resetRow
                self.logError(f"In {self.diagnosticLocation(project, row.get('lc'))} (project '{project}'), "
                              f"default {kind} '{item}' gives the HDL wrapper member '{member}' of each hasVl "
                              f"block with no clock, which {first} also declares. Rename the {kind}.")
        for blockKey, blockRow in self.flatData['blocks'].items():
            if not blockRow['hasVl']:
                continue
            domain = tree.blocks[blockKey]
            if domain.clocks:
                clocks = [(name, decl.direction) for name, decl in domain.clocks.items()]
                resets = [(name, decl.direction) for name, decl in domain.resets.items()]
            else:
                clocks, resets = projectDefaults[self.contextOwningProject[blockRow['_context']]]
            ports = [name for name, kind in domain.names.items() if kind == 'port']
            clash = self.firstHdlWrapperMemberClash(self.hdlWrapperDerivedMembers(clocks, resets, ports))
            if clash:
                kind, item, member, first = clash
                self.logError(f"In {self.diagnosticLocation(blockRow['_context'], blockRow.get('lc'))}, block "
                              f"'{blockRow['block']}': {kind} '{item}' gives the HDL wrapper member '{member}', "
                              f"which {first} also declares. Rename the {kind}.")

    def validateUvmBlocks(self, tree):
        """Rejects a hasUvm block whose boundary the UVM testbench cannot drive.

        The testbench instantiates the block's HDL verification wrapper and
        gives each of its ports an agent of the port's interface type. The
        wrapper has a port for each ports: row, and also for rows ports: does
        not list: each connectionMaps boundary row, the registerPorts: bus, and
        each memoryConnections or registerConnections row naming an instance
        of the block. The testbench drives every clock and reset, and has one
        top per standalone variant. tree is the project's clockTree.
        """
        blocksWithParams = {row['blockKey'] for row in self.flatData['blocksparams'].values()}
        self.uvmRegisterWidths = dict()
        self.uvmRegisterTrees = dict()
        self.uvmRegisterTreeBusPorts = dict()
        # The interface definition key of a memory port and of each register
        # port type alias, reg_<regType>.
        typeKeys = dict()
        for key, row in self.flatData['interface_defs'].items():
            typeKeys[row['interface_type']] = key
            if 'mappedFrom' in row:
                typeKeys.update({alias: key for alias in row['mappedFrom']})

        def interfacePort(name, interfaceKey):
            interfaceRow = self.flatData['interfaces'][interfaceKey]
            return (interfaceRow['interfaceTypeKey'], f" has interface '{interfaceRow['interface']}' of type",
                    f"Use an interface type with an agent for '{name}'")
        # The file that defines each interface type, beside which its agent
        # package <type>_uvm_pkg.sv sits. A system definition's rows carry
        # the _a2csystem context, not the file.
        definitionFiles = {row['interface_type']: row['_context'] for row in self.flatData['interface_defs'].values()}
        for systemFile in self.systemFiles:
            definitionFiles.update({intfType: systemFile for intfType in self.yamlRaw[systemFile].get('interface_defs') or {}})
        failed = False
        # The env sets these agent config fields, so only a type with an
        # agent may ask for them.
        for row in self.flatData['interface_defs'].values():
            where = f"Interface type '{row['interface_type']}' (file {row['_context']})"
            for field in ('uvmMaxTransferBytes', 'uvmIdParam', 'uvmModelCredit'):
                if row[field] and not row['uvmAgent']:
                    printError(f"{where} sets {field} but not uvmAgent: true. The generated env answers "
                               f"{field} with a member of the type's agent config, and only a type with an "
                               f"agent has one; remove {field} or ship the agent.")
                    failed = True
            if row['bfmWriteOrder'] and not row['uvmAgent']:
                printError(f"{where} sets bfmWriteOrder but not uvmAgent: true. Only the UVM SystemC wrapper "
                           f"uses the write order, on the DUT ports of a block with hasUvm: true, which "
                           f"need an agent; remove bfmWriteOrder or ship the agent.")
                failed = True
            if row['uvmIdParam'] and ('parameters' not in row or row['uvmIdParam'] not in row['parameters']):
                printError(f"{where} sets uvmIdParam '{row['uvmIdParam']}', which is not one of its "
                           f"parameters. Name the parameter that carries the transaction ID.")
                failed = True
        for blockRow in self.flatData['blocks'].values():
            if not blockRow['hasUvm']:
                continue
            block = blockRow['block']
            blockKey = blockRow['blockKey']
            where = f"Block '{block}' (file {blockRow['_context']}) declares hasUvm: true"
            if not blockRow['hasVl']:
                printError(
                    f"{where} but has hasVl: false. The UVM testbench drives the "
                    f"block's HDL verification wrapper, which only a hasVl block "
                    f"has. Set hasVl: true on '{block}' or clear hasUvm.")
                failed = True
                continue
            hasTops = blockKey not in blocksWithParams or \
                bool(variantSelection.standaloneVariantDescriptors(self.config, blockKey))
            if not hasTops:
                printError(
                    f"{where} but has no standalone variant, so it would get no UVM "
                    f"testbench top. Each of its variants takes its parameter values "
                    f"from a container or from another project. Declare a variant of "
                    f"'{block}' under parameters: in its own project, or clear hasUvm.")
                failed = True
            if 'ports' not in blockRow:
                printError(
                    f"{where} but declares no ports:. The UVM testbench gives every "
                    f"boundary port an agent, and a hasUvm block declares its boundary "
                    f"so that make db can check each one. Declare every interface port "
                    f"of '{block}' in ports:, and its register bus in registerPorts:.")
                failed = True
                continue
            # A registerConnections row without index gives the block the
            # whole register; for an array register that port is an array of
            # interfaces.
            arrayPorts = sorted({row['register'] for row in self.flatData['registerConnections'].values()
                                 if self.flatData['instances'][row['instanceKey']]['instanceTypeKey'] == blockKey
                                 and row['index'] == ''
                                 and self.flatData['registers'][row['registerBlockKey']]['count'] != ''})
            for name in arrayPorts:
                printError(
                    f"{where} but its port '{name}' takes a whole register array, an array of "
                    f"interfaces. The UVM testbench gives each port one agent on one interface, so "
                    f"it cannot drive an interface-array port. Connect the array element by element "
                    f"with index:, or clear hasUvm.")
                failed = True
            domain = tree.blocks[blockKey]
            outputs = ([f"clock '{name}'" for name, decl in domain.clocks.items() if decl.direction == 'output']
                       + [f"reset '{name}'" for name, decl in domain.resets.items() if decl.direction == 'output'])
            if outputs:
                printError(
                    f"{where} but has output {', '.join(outputs)}. The UVM testbench "
                    f"drives every clock and reset of the block and samples none. "
                    f"Make them inputs of '{block}', or clear hasUvm.")
                failed = True
            if not domain.clocks:
                printError(
                    f"{where} but declares clocks: {{}}, so it has no clock. The UVM testbench "
                    f"drives the block's clock ports and runs each agent on one of them. "
                    f"Give '{block}' a clock, or clear hasUvm.")
                failed = True
            for name in [name for name, decl in domain.clocks.items() if decl.direction == 'input']:
                periodPs = domain.resolvedPeriod[name] * PS_PER_TIME_UNIT[domain.resolvedTimeUnit[name]]
                if periodPs < UVM_MIN_PERIOD_PS:
                    printError(
                        f"{where} but its clock '{name}' has a period of "
                        f"{domain.resolvedPeriod[name]} {domain.resolvedTimeUnit[name]}. A UVM agent "
                        f"drives {UVM_DRIVE_SKEW_PS} ps after each rising edge, and the SystemC BFMs "
                        f"read its pins from halfway through the clock's high phase, so the period "
                        f"must be at least {UVM_MIN_PERIOD_PS} ps. "
                        f"Lengthen the period of '{name}', or clear hasUvm.")
                    failed = True
            # Each boundary port's interface type key, how the agent check
            # names where the port comes from, and the fix it offers.
            boundary = dict()
            for name, row in blockRow['ports'].items():
                boundary[name] = interfacePort(name, row['interfaceKey'])
            for row in self.flatData['connectionMaps'].values():
                if row['blockKey'] == blockKey:
                    boundary.setdefault(row['portName'], interfacePort(row['portName'], row['interfaceKey']))
            for name, row in blockRow.get('registerPorts', {}).items():
                boundary.setdefault(name, interfacePort(name, row['interfaceKey']))
            blockInstances = {key: row['instance'] for key, row in self.flatData['instances'].items()
                              if row['instanceTypeKey'] == blockKey}
            for row in self.flatData['memoryConnections'].values():
                if row['instanceKey'] in blockInstances:
                    boundary.setdefault(row['memory'], (
                        typeKeys['memory'],
                        f", which the memoryConnections row giving instance '{blockInstances[row['instanceKey']]}' "
                        f"access to memory '{row['memory']}' creates, has type",
                        "Remove that row"))
            for row in self.flatData['registerConnections'].values():
                if row['instanceKey'] in blockInstances:
                    regType = self.flatData['registers'][row['registerBlockKey']]['regType']
                    boundary.setdefault(row['register'], (
                        typeKeys[f'reg_{regType}'],
                        f", which the registerConnections row giving instance '{blockInstances[row['instanceKey']]}' "
                        f"access to register '{row['register']}' creates, has type",
                        "Remove that row"))
            for portName, (typeKey, origin, fix) in boundary.items():
                typeRow = self.flatData['interface_defs'][typeKey]
                if not typeRow['uvmAgent']:
                    printError(
                        f"{where} but its port '{portName}'{origin} '{typeRow['interface_type']}', "
                        f"which has no UVM agent: its interface definition does not "
                        f"declare uvmAgent: true. {fix}, or clear hasUvm.")
                    failed = True
            # The testbench module names an interface instance after each
            # port and a pin after each clock and reset, beside these names.
            # srv is the report server the initial block declares, where it
            # would hide a port or the default clock of the same name.
            tbNames = {'dut': "the DUT instance 'dut'",
                       'uvm_done': "the completion pin 'uvm_done'",
                       'uvm_errors': "the completion pin 'uvm_errors'",
                       'rtl_dut': "the completion pin 'rtl_dut'",
                       'model_dut': "the completion pin 'model_dut'",
                       'uvm_reset_req': "the reset request pin 'uvm_reset_req'",
                       'srv': "the report server variable 'srv'"}
            tbNames.update({f"{clock}_if": f"the a2c_clk_if instance '{clock}_if' of clock '{clock}'"
                            for clock in domain.clocks})
            for portName, (typeKey, _origin, _fix) in boundary.items():
                tbNames.update({f"{portName}_{signal}": f"the pin '{portName}_{signal}' of port '{portName}'"
                                for signal in self.flatData['interface_defs'][typeKey]['signals']})
                if blockRow['hasMdl']:
                    tbNames[f"{portName}_model"] = \
                        f"the model DUT's interface instance '{portName}_model' of port '{portName}'"
                    # Reserved whatever the direction, since the ports that
                    # memoryConnections and registerConnections rows give
                    # carry none; only a src port uses them.
                    if self.flatData['interface_defs'][typeKey]['uvmModelCredit']:
                        tbNames.update({f"{portName}_{suffix}": f"the paired-mode {what} '{portName}_{suffix}' of port '{portName}'"
                                        for suffix, what in (('model_credit', 'credit pin'), ('model_held', 'held pin'),
                                                             ('credit', 'a2c_credit_if instance'))})
            named = ([('port', name) for name in boundary]
                     + [('clock', name) for name in domain.clocks]
                     + [('reset', name) for name in domain.resets])
            for kind, name in named:
                if name in tbNames:
                    printError(
                        f"{where} but its {kind} '{name}' has the name of {tbNames[name]} "
                        f"in its UVM testbench module, so the simulator rejects the "
                        f"testbench. Rename the {kind}, or clear hasUvm.")
                    failed = True
            # Names do not vary by variant, so they are checked once per block.
            for kind, name, register in uvmModelNames(self.flatData, blockKey):
                # A register's class is <block>_reg_<register>.
                if kind == 'register' and name == 'block':
                    printError(
                        f"{where} but has a register named 'block', whose generated class "
                        f"would be '{block}_reg_block', the name of the register block class. "
                        f"Rename the register, or clear hasUvm.")
                    failed = True
                if kind == 'field':
                    if name in UVM_REG_MEMBER_NAMES:
                        printError(
                            f"{where} but its register '{register}' field '{name}' has the name of "
                            f"a member of uvm_reg, which the field would hide in the generated "
                            f"register class. Rename it, or clear hasUvm.")
                        failed = True
                elif name in UVM_REG_BLOCK_MEMBER_NAMES:
                    printError(
                        f"{where} but its {kind} '{name}' has the name of a member of "
                        f"uvm_reg_block, which the {kind} would hide in the generated register "
                        f"block. Rename it, or clear hasUvm.")
                    failed = True
            # One resolution per testbench top: each standalone variant, or the
            # parameter defaults for a block without params.
            descriptors = variantSelection.standaloneVariantDescriptors(self.config, blockKey)
            variantValues = {variant: {d['paramSourceKeys'][name]: value for name, value in d['values'].items()}
                             for variant, d in descriptors.items()} or {'': {}}
            self.uvmRegisterWidths[blockKey] = dict()
            for variant, values in variantValues.items():
                widths = self.resolveUvmRegisterWidths(
                    blockKey, ValueResolver(self, values=values, context=blockRow['_context']))
                self.uvmRegisterWidths[blockKey][variant] = widths
                atVariant = f" at variant '{variant}'" if variant else ''
                for section, kind, nameField in (('registers', 'register', 'register'),
                                                 ('memories', 'memory', 'memory')):
                    for key, entry in widths[section].items():
                        width = sum(member['width'] for member in entry['fields'])
                        if width <= UVM_REG_DATA_WIDTH:
                            continue
                        objRow = self.flatData[section][key]
                        printError(
                            f"{where} but its {kind} '{objRow[nameField]}' is {width} bits wide{atVariant}. "
                            f"A UVM register model holds at most {UVM_REG_DATA_WIDTH} bits (UVM_REG_DATA_WIDTH) "
                            f"in a register or memory row. Narrow its structure, or clear hasUvm.")
                        failed = True
            # Without a testbench top the tree has no values to resolve at.
            if hasTops:
                failed |= self.deriveUvmRegisterTrees(blockRow, where, descriptors)
                # The register model's bus, as getBDUvm picks it: the
                # block's own register bus when it owns rows, else the tree's.
                busPort = self.uvmRegisterTreeBusPorts[blockKey]
                if any(w['registers'] or w['memories'] for w in self.uvmRegisterWidths[blockKey].values()):
                    busPort = domain.registerBusPort
                if busPort is not None:
                    typeRow = self.flatData['interface_defs'][boundary[busPort][0]]
                    busType = typeRow['interface_type']
                    pkg = os.path.join(os.path.dirname(definitionFiles[busType]), f"{busType}_uvm_pkg.sv")
                    if not (os.path.isfile(pkg) and
                            re.search(rf'^\s*class\s+{busType}_reg_adapter\b', open(pkg).read(), re.MULTILINE)):
                        printError(
                            f"{where} but its register model's bus '{busPort}' has type '{busType}', whose "
                            f"agent package {pkg} declares no {busType}_reg_adapter. The generated env "
                            f"drives the register model through {busType}_reg_adapter, so the testbench "
                            f"would not compile. Give the register bus a type with an adapter, such as apb, "
                            f"or clear hasUvm.")
                        failed = True
        if failed:
            exit(warningAndErrorReport())

    def deriveUvmRegisterTrees(self, blockRow, where, descriptors):
        """A hasUvm block that owns no registers can still reach some through
        a router it hosts or a container it passes the register bus through.
        Its register model then has one child block per instance on the way,
        so the model mirrors the design's instance hierarchy. Per testbench
        top, the tree of those instances, each leaf's rows resolved at that
        instance's own variant. Returns whether a rule failed.
        """
        blockKey = blockRow['blockKey']
        block = blockRow['block']
        ownsRows = {row['blockKey'] for row in self.flatData['registers'].values()} | \
                   {row['blockKey'] for row in self.flatData['memories'].values() if row['regAccess']}
        topValues = {variant: d['values'] for variant, d in descriptors.items()} or {'': {}}
        self.uvmRegisterTreeBusPorts[blockKey] = None
        if blockKey in ownsRows:
            self.uvmRegisterTrees[blockKey] = {variant: None for variant in topValues}
            return False
        self.uvmRegisterTrees[blockKey] = {variant: self.deriveUvmRegisterTree(blockKey, values, ownsRows)
                                           for variant, values in topValues.items()}

        # Each variant package declares the same register block classes, so an
        # instance reuses a package only when every variant reuses the same one.
        def agreeOnReuse(nodes):
            if len({node['reuse'] for node in nodes}) > 1:
                print(f"Info: the register model of {blockRow['block']} generates its own classes for "
                      f"instance {'.'.join(nodes[0]['path'])}, because its variants reuse different packages "
                      f"of {nodes[0]['block']} or none.")
                for node in nodes:
                    node['reuse'] = None
            for children in zip(*(node['children'] for node in nodes)):
                agreeOnReuse(children)
        if all(self.uvmRegisterTrees[blockKey].values()):
            agreeOnReuse(list(self.uvmRegisterTrees[blockKey].values()))
        failed = False
        if any(self.uvmRegisterTrees[blockKey].values()):
            self.uvmRegisterTreeBusPorts[blockKey] = self.uvmRegisterTreeBusPort(blockRow, where)
            failed = self.uvmRegisterTreeBusPorts[blockKey] is None
        for variant, tree in self.uvmRegisterTrees[blockKey].items():
            if tree is None:
                continue
            atVariant = f" in the testbench top of variant '{variant}'" if variant else ''
            for node in uvmRegisterTreeLeaves(tree):
                for section, kind, nameField in (('registers', 'register', 'register'),
                                                 ('memories', 'memory', 'memory')):
                    for key, entry in node['registerWidths'][section].items():
                        width = sum(member['width'] for member in entry['fields'])
                        if width <= UVM_REG_DATA_WIDTH:
                            continue
                        printError(
                            f"{where} but {kind} '{self.flatData[section][key][nameField]}' of "
                            f"{describeUvmTreeNode(node)}, which its register model reaches, is {width} bits "
                            f"wide{atVariant}. A UVM register model holds at most {UVM_REG_DATA_WIDTH} bits "
                            f"(UVM_REG_DATA_WIDTH) in a register or memory row. Narrow its structure, or "
                            f"clear hasUvm.")
                        failed = True
        # Names and classes follow the instance tree, which no variant changes.
        tree = next(iter(self.uvmRegisterTrees[blockKey].values()))
        if tree is None:
            return failed
        classes = {f"{block}_reg_block": "the root register block class"}

        def claim(className, owner):
            nonlocal failed
            if className in classes:
                printError(
                    f"{where} but its register model would give {classes[className]} and {owner} the "
                    f"same class name '{className}': a class name joins the instance path with '_'. "
                    f"Rename an instance or a register, or clear hasUvm.")
                failed = True
            classes[className] = owner

        def visit(node):
            nonlocal failed
            described = describeUvmTreeNode(node)
            prefix = f"{block}_{'_'.join(node['path'])}"
            if node['instance'] in UVM_REG_BLOCK_MEMBER_NAMES:
                printError(
                    f"{where} but its register model holds {described}, whose name is a member of "
                    f"uvm_reg_block, which the instance's register block would hide in the generated "
                    f"register block of its container. Rename the instance, or clear hasUvm.")
                failed = True
            # A reused register block's classes are in its own package.
            if node['reuse'] is not None:
                return
            claim(f"{prefix}_reg_block", f"the register block class of {described}")
            for kind, name, register in uvmModelNames(self.flatData, node['blockKey']) \
                    if node['registerWidths'] else ():
                if kind == 'register':
                    claim(f"{prefix}_reg_{name}", f"the class of register '{name}' of {described}")
                if kind == 'field':
                    if name in UVM_REG_MEMBER_NAMES:
                        printError(
                            f"{where} but register '{register}' of {described} has a field '{name}' "
                            f"with the name of a member of uvm_reg, which the field would hide in the "
                            f"generated register class. Rename it, or clear hasUvm.")
                        failed = True
                elif name in UVM_REG_BLOCK_MEMBER_NAMES:
                    printError(
                        f"{where} but {kind} '{name}' of {described} has the name of a member of "
                        f"uvm_reg_block, which the {kind} would hide in the generated register block "
                        f"of that instance. Rename it, or clear hasUvm.")
                    failed = True
            for child in node['children']:
                visit(child)
        for child in tree['children']:
            visit(child)
        return failed

    def uvmRegisterTreeBusPort(self, blockRow, where):
        """The boundary port a register tree's model drives, or None after an
        error: the block's registerPorts: port, else the one port the block
        maps onto its router. The router's only boundary-fed port is its
        upstream port, whatever name the map gives it. A passthrough top
        always has registerPorts:, which a served block that declares ports:
        must carry.
        """
        blockKey = blockRow['blockKey']
        if blockRow.get('registerPorts'):
            (port,) = blockRow['registerPorts']
            return port
        blocks = self.flatData['blocks']
        (router,) = [inst for inst in self.flatData['instances'].values()
                     if inst['containerKey'] == blockKey and blocks[inst['instanceTypeKey']].get('addressBlock')]
        ports = sorted({row['portName'] for row in self.flatData['connectionMaps'].values()
                        if row['blockKey'] == blockKey and row['instanceKey'] == router['instanceKey']})
        if len(ports) == 1:
            return ports[0]
        mapped = "maps ports '" + "', '".join(ports) + "'" if ports else "maps no port"
        printError(
            f"{where} and its register model reaches registers through router instance "
            f"'{router['instance']}', but '{blockRow['block']}' declares no registerPorts: and {mapped} "
            f"onto that router in connectionMaps:, so the model has no single bus to drive. Declare the "
            f"bus under registerPorts:, or map exactly one boundary port onto router instance "
            f"'{router['instance']}'.")
        return None

    def deriveUvmRegisterTree(self, topKey, topValues, ownsRows):
        """The instances between a hasUvm block's register port and the blocks
        that own the registers behind it, or None when it reaches none. A
        router host's slots follow the router's address IDs at their slot
        offsets, and a passthrough container holds its one consumer at offset
        0. Slots come from the host's own instances, so a child project's
        standalone harness never enters. Values follow calcRegistrarPairs: an
        instance takes its variant's values, and a containerSourced parameter
        or an inheritContainerParam instance its container's.
        """
        blocks = self.flatData['blocks']
        instances = self.flatData['instances']
        passthroughs = self.config.getConfig('REGAPB_PASSTHROUGH')
        paramsByBlock, childrenOf, instanceValues = self.uvmInstanceTree()

        def slots(blockKey):
            routers = [inst for inst in childrenOf.get(blockKey, [])
                       if blocks[inst['instanceTypeKey']].get('addressBlock')]
            if routers:
                (router,) = routers
                routerRow = blocks[router['instanceTypeKey']]
                group = (self.contextOwningProject[routerRow['_context']],
                         routerRow['addressBlock']['addressGroup'])
                routed = [inst for inst in childrenOf[blockKey] if inst['addressGroup']
                          and (self.contextOwningProject[inst['_context']], inst['addressGroup']) == group]
                return [(inst, int(inst['offset'])) for inst in sorted(routed, key=lambda inst: inst['addressID'])]
            if blockKey in passthroughs:
                return [(instances[passthroughs[blockKey]['innerInstanceKey']], 0)]
            return []

        def node(blockKey, values, inst, path, offset):
            entry = {'instance': inst['instance'] if inst else None, 'path': path, 'blockKey': blockKey,
                     'block': blocks[blockKey]['block'], 'variant': inst['variant'] if inst else '',
                     'offset': offset, 'registerWidths': None, 'children': [],
                     'reuse': self.uvmReusedVariant(blockKey, values) if inst else None}
            if blockKey in ownsRows:
                resolver = ValueResolver(self, values={p['paramSourceKey']: values[p['param']]
                                                       for p in paramsByBlock.get(blockKey, [])},
                                         context=blocks[blockKey]['_context'])
                entry['registerWidths'] = self.resolveUvmRegisterWidths(blockKey, resolver)
                return entry
            for child, childOffset in slots(blockKey):
                childNode = node(child['instanceTypeKey'], instanceValues(child, values), child,
                                 path + (child['instance'],), childOffset)
                if childNode['registerWidths'] or childNode['children']:
                    entry['children'].append(childNode)
            return entry

        tree = node(topKey, topValues, None, (), 0)
        return tree if tree['children'] else None

    def uvmInstanceTree(self):
        """The instance tree a UVM testbench top walks with each instance's
        parameter values, as calcRegistrarPairs resolves them: an instance
        takes its variant's values, and a containerSourced parameter or an
        inheritContainerParam instance its container's. Returns the block
        params, the instances by container, and the value resolver.
        """
        descriptors = self.config.getConfig('VARIANTCONFIGDESCRIPTORS')
        defaults = self.config.getConfig('DEFAULTCONFIGDESCRIPTORS')
        declarers = self.config.getConfig('INSTANCEVARIANTDECLARERS')
        paramsByBlock = dict()
        for row in self.flatData['blocksparams'].values():
            paramsByBlock.setdefault(row['blockKey'], []).append(row)
        childrenOf = dict()
        for row in self.flatData['instances'].values():
            childrenOf.setdefault(row['containerKey'], []).append(row)

        def instanceValues(inst, containerValues):
            if inst['inheritContainerParam']:
                return {p['param']: containerValues[p['param']]
                        for p in paramsByBlock.get(inst['instanceTypeKey'], [])}
            # An instance naming no variant takes its block's default Config,
            # which a block without params does not have.
            if not inst['variant']:
                default = defaults.get(inst['instanceTypeKey'])
                return dict(default['values']) if default else {}
            (descriptor,) = [d for d in descriptors[inst['instanceTypeKey']]
                             if d['variant'] == inst['variant']
                             and d['declaringProject'] == declarers[inst['instanceKey']]]
            values = dict(descriptor['values'])
            for childParam, parentParam in descriptor['containerSourced'].items():
                values[childParam] = containerValues[parentParam]
            return values
        return paramsByBlock, childrenOf, instanceValues

    def uvmReusedVariant(self, blockKey, values):
        """The standalone variant whose UVM package an instance of a hasUvm
        block reuses, or None. Equal values give identical packages up to
        their names, so the first equal variant serves. A block without
        params has one variantless package, which every instance reuses.
        """
        if not self.flatData['blocks'][blockKey]['hasUvm']:
            return None
        variants = variantSelection.standaloneVariantDescriptors(self.config, blockKey)
        if not variants:
            return ''
        for variant in sorted(variants):
            if variants[variant]['values'] == values:
                return variant
        return None

    def deriveUvmReuse(self):
        # Per UVM testbench top, the hasUvm instances below its block whose
        # values match a standalone variant (uvmReusedVariant), each (block,
        # variant) once and below-first, so a package follows those its own
        # code names. The test package is one per block, and its code may name
        # what any of the block's tops reuses, so every top compiles the
        # union, each top's list in variant order. Below-first holds in the
        # union because a package's own reuse is listed before it in every
        # top that reuses it.
        paramsByBlock, childrenOf, instanceValues = self.uvmInstanceTree()
        for blockKey, names in self.uvmNames.items():
            descriptors = variantSelection.standaloneVariantDescriptors(self.config, blockKey)
            union = list()
            unmatched = list()
            for variant, top in sorted(names['tops'].items()):

                def walk(containerKey, values, path):
                    for inst in childrenOf.get(containerKey, []):
                        childKey = inst['instanceTypeKey']
                        childValues = instanceValues(inst, values)
                        walk(childKey, childValues, path + (inst['instance'],))
                        reused = self.uvmReusedVariant(childKey, childValues)
                        if reused is None:
                            if self.flatData['blocks'][childKey]['hasUvm']:
                                unmatched.append((top['stem'], '.'.join(path + (inst['instance'],)),
                                                  self.flatData['blocks'][childKey]['block']))
                            continue
                        entry = {'blockKey': childKey, 'variant': reused,
                                 'pkgName': self.uvmNames[childKey]['tops'][reused]['pkgName']}
                        if entry not in union:
                            union.append(entry)
                walk(blockKey, descriptors[variant]['values'] if variant else {}, ())
            for top in names['tops'].values():
                top['reuse'] = union
            for stem, path, child in unmatched:
                print(f"Info: UVM top {stem} reuses nothing of instance {path}: its parameter values match "
                      f"none of {child}'s standalone variants, so its library cannot be named there.")
        self.config.setConfig('UVMNAMES', self.uvmNames, bin=True)

    def deriveModuleIdentities(self):
        # Two identities per context and per block. The C++ one (module and
        # namespace names) is project-qualified so same-named blocks and contexts
        # from two projects stay apart. The SV one is the stem of the owning
        # project's SV file, so a module or package is named like its file.
        # Owners are intrinsic, so a child IP spells both the same standalone
        # and composed.
        self.contextModuleIdentity = {}
        self.contextSvPackageName = {}
        for context, stem in self.includeName.items():
            owner = self.contextOwningProject[context]
            layout = self.projectLayout[owner]
            self.contextModuleIdentity[context] = qualifyModuleIdentity(stem, owner)
            self.contextSvPackageName[context] = artifactPaths.fileStem(
                layout['fileMap']['package'], stem, layout)
        self.config.setConfig('CONTEXTMODULEIDENTITY', self.contextModuleIdentity, bin=True)
        self.config.setConfig('CONTEXTSVPACKAGENAME', self.contextSvPackageName, bin=True)

        def describeContext(context):
            return f"'{context}' (project '{self.contextOwningProject[context]}')"
        rejectSharedName(self.contextModuleIdentity, "Module/package identity", "contexts",
                         describeContext, "give one context a distinct includeName")

        # blockName and instanceType stay the internal lookup keys; these maps
        # are emit-only.
        blockByKey = {row['blockKey']: row for row in self.flatData['blocks'].values()}
        self.blockModuleName = {}
        self.blockSvModuleName = {}
        for blockKey, blockRow in blockByKey.items():
            owner = self.contextOwningProject[blockRow['_context']]
            layout = self.projectLayout[owner]
            self.blockModuleName[blockKey] = qualifyModuleIdentity(blockRow['block'], owner)
            self.blockSvModuleName[blockKey] = artifactPaths.fileStem(
                layout['fileMap']['rtlModule'], blockRow['block'], layout)
        self.config.setConfig('BLOCKMODULENAME', self.blockModuleName, bin=True)
        self.config.setConfig('BLOCKSVMODULENAME', self.blockSvModuleName, bin=True)

        def describeBlock(blockKey):
            row = blockByKey[blockKey]
            return f"'{row['block']}' (project '{self.contextOwningProject[row['_context']]}')"
        rejectSharedName(self.blockModuleName, "C++ module name", "blocks", describeBlock,
                         "rename one block")

    def deriveSvWrapperNames(self):
        # The Verilated wrapper body and standalone top names of every block,
        # named like the wrapper files that hold them. The registrar pairs and
        # the SV wrapper templates both read this map.
        blocksWithParams = {row['blockKey'] for row in self.flatData['blocksparams'].values()}
        self.svWrapperNames = dict()
        for row in self.flatData['blocks'].values():
            layout = self.projectLayout[self.contextOwningProject[row['_context']]]
            fileMap = layout['fileMap']
            variants = variantSelection.standaloneVariantDescriptors(self.config, row['blockKey'])
            # A parameterized block's body lives in the vlSvWrapBody .svh, any
            # other block's wrapper module in its single vlSvWrap file.
            condRow = artifactPaths.blockCondRow(row, blocksWithParams)
            bodyDef = fileMap['vlSvWrapBody'] \
                if artifactPaths.fileMapCondMatch(fileMap['vlSvWrapBody'], condRow) \
                else fileMap['vlSvWrap']
            self.svWrapperNames[row['blockKey']] = {
                'bodyModule': artifactPaths.fileStem(bodyDef, row['block'], layout),
                'variantTops': {v: artifactPaths.fileStem(fileMap['vlSvWrap'],
                                                          f"{row['block']}_{v}", layout)
                                for v in variants},
                'foreignVariantTops': dict(),
            }
        for (declaringProject, childKey), entry in self.config.getConfig('FOREIGNCONFIGHEADERS').items():
            layout = self.projectLayout[declaringProject]
            self.svWrapperNames[childKey]['foreignVariantTops'][declaringProject] = {
                v: artifactPaths.fileStem(layout['fileMap']['vlSvWrapForeign'],
                                          f"{entry['stub']}_{v}", layout)
                for v in entry['vlVariants']}
        self.config.setConfig('SVWRAPPERNAMES', self.svWrapperNames, bin=True)

    def deriveUvmNames(self):
        # The UVM testbench tops of every hasUvm block, named like the files
        # that hold them: one per standalone variant, or one variantless top
        # for a block without params (validateUvmBlocks rejects a block with
        # params and no standalone variant). Each top's port map and Xcelium
        # shell are written under this build's .gen/vl, and VCS names its
        # shell header after the top. The SystemC wrapper, its run state, the
        # testbench name, the test package, the env and test classes, and the
        # DUTs a top's snapshots can hold are one per block. The first DUT is
        # the default.
        blocksWithParams = {row['blockKey'] for row in self.flatData['blocksparams'].values()}
        genVlDir = os.path.join(self.config.getConfig('DIRS')['root'], '.gen', 'vl')
        self.uvmNames = dict()
        for row in self.flatData['blocks'].values():
            layout = self.projectLayout[self.contextOwningProject[row['_context']]]
            fileMap = layout['fileMap']
            condRow = artifactPaths.blockCondRow(row, blocksWithParams)
            if not artifactPaths.fileMapCondMatch(fileMap['uvmTb'], condRow):
                continue
            wrapperNames = self.svWrapperNames[row['blockKey']]
            variants = sorted(variantSelection.standaloneVariantDescriptors(self.config, row['blockKey']))
            # rtlScope is the block's RTL module under the testbench's dut
            # instance: a variant top wraps the wrapper body as u_wrapper.
            if variants:
                stems = [(v, f"{row['block']}_{v}", wrapperNames['variantTops'][v], 'dut.u_wrapper.dut')
                         for v in variants]
            else:
                stems = [('', row['block'], wrapperNames['bodyModule'], 'dut.dut')]
            tops = dict()
            for variant, stem, hdlTop, rtlScope in stems:
                tbModule = artifactPaths.fileStem(fileMap['uvmTb'], stem, layout)
                xceliumShellHeader = tbModule + '_xcelium.h'
                tops[variant] = {
                    # UVM_TOP and --uvmTop name the top by its stem.
                    'stem':         stem,
                    'tbModule':     tbModule,
                    'pkgName':      artifactPaths.fileStem(fileMap['uvmPkg'], stem, layout),
                    'hdlTop':       hdlTop,
                    'rtlScope':     rtlScope,
                    'portmap':      os.path.join(genVlDir, tbModule + '.portmap'),
                    'xceliumShell':       os.path.join(genVlDir, xceliumShellHeader),
                    'xceliumShellHeader': xceliumShellHeader,
                    'vcsShellHeader':     tbModule + '.h',
                    'registerWidths':     self.uvmRegisterWidths[row['blockKey']][variant],
                    # None when the block's own rows are its whole register
                    # model, or when the block reaches no rows at this variant.
                    'registerTree':       self.uvmRegisterTrees[row['blockKey']][variant],
                }
            scWrapper = artifactPaths.fileStem(fileMap['uvmScWrap'], row['block'], layout)
            testPkg = artifactPaths.fileStem(fileMap['uvmTest'], row['block'], layout)
            block = row['block']
            self.uvmNames[row['blockKey']] = {
                'scWrapperClass':  scWrapper,
                'scWrapperHeader': f"{scWrapper}.{fileMap['uvmScWrap']['ext']['hdr']}",
                'runClass':        f"{block}_uvm_run",
                'testbenchName':   f"{block}_uvm",
                'tops':            tops,
                'duts':            ['model', 'rtl', 'both'] if row['hasMdl'] else ['rtl'],
                'envClass':        f"{block}_env",
                'regBlockClass':   f"{block}_reg_block",
                'registerTreeBusPort': self.uvmRegisterTreeBusPorts[row['blockKey']],
                'testPkgName':     testPkg,
                'testPkgGuard':    f"{testPkg.upper()}_SV",
                'tbEnvClass':      f"{block}_tb_env",
                'baseTestClass':   f"{block}_base_test",
                'smokeTestClass':  f"{block}_smoke_test",
                'failTestClass':   f"{block}_fail_test",
                'rtFireTestClass': f"{block}_rt_fire_test",
                'modelMismatchTestClass': f"{block}_model_mismatch_test",
            }
        self.config.setConfig('UVMNAMES', self.uvmNames, bin=True)

    def resolvedMembers(self, resolver, structKey):
        """Each member of a structure, in declaration order, with its element
        width and array count at the resolver's parameter values."""
        members = dict()
        for name, varRow in self.flatData['structures'][structKey]['vars'].items():
            count = resolver.arraySize(varRow, field_name=f"field '{name}' arraySize")
            members[name] = {'width': resolver.varWidth(varRow, field_name=name) // count, 'count': count}
        return members

    @staticmethod
    def resolvedWordLines(resolver, key, objRow):
        return resolver.value(objRow['wordLinesKey'] or objRow['wordLines'], label=f"wordLines of '{key}'")

    def resolveUvmRegisterWidths(self, blockKey, resolver):
        # A parameter can size a register field or a memory depth, and only
        # the create-time resolver evaluates one at a variant's values. Per
        # register and per memory with regAccess, by qualified key: each
        # structure member in declaration order, and the depth of a memory or
        # regType memory register.
        widths = {'registers': dict(), 'memories': dict()}
        for section, rows in widths.items():
            for key, objRow in self.flatData[section].items():
                if objRow['blockKey'] != blockKey or (section == 'memories' and not objRow['regAccess']):
                    continue
                # A bare block param name resolves through the block's own
                # include chain, which is where its backing constant lives.
                isMemory = section == 'memories' or objRow['regType'] == 'memory'
                fields = [{'name': name, 'width': member['width'] * member['count']}
                          for name, member in self.resolvedMembers(resolver, objRow['structureKey']).items()]
                rows[key] = {
                    'fields': fields,
                    'wordLines': self.resolvedWordLines(resolver, key, objRow) if isMemory else None,
                }
        return widths

    def calcRegisterSpec(self):
        # The register specification's address map, from this build's top
        # instance: one window per instance of a block with registers or
        # regAccess memories, with its base (the sum of the instance offsets on
        # its path), its size (set by the routed instance nearest it) and, per
        # register and memory, the fields at the instance's parameter values.
        # A definitions-only project has no top instance and stores None.
        instances = self.flatData['instances']
        top = next((row for row in instances.values() if row['container'] == '_topInstance'), None)
        if top is None:
            self.config.setConfig('REGISTERSPEC', None, bin=True)
            return
        reachable = self.config.getConfig('REACHABLEINSTANCES')
        blocks = self.flatData['blocks']
        routers = {(self.contextOwningProject[row['_context']], row['addressBlock']['addressGroup']): row['addressBlock']
                   for row in blocks.values() if row.get('addressBlock')}
        owned = dict()
        for section in ('registers', 'memories'):
            for key, row in self.flatData[section].items():
                if section == 'registers' or row['regAccess']:
                    owned.setdefault(row['blockKey'], []).append((section, key, row))
        paramsByBlock, childrenOf, instanceValues = self.uvmInstanceTree()
        windows = list()

        def fields(resolver, structKey, msb, prefix):
            rows = list()
            members = self.resolvedMembers(resolver, structKey)
            for name, var in self.flatData['structures'][structKey]['vars'].items():
                width, count = members[name]['width'], members[name]['count']
                isArray = bool(var['arraySizeKey']) or var['arraySize'] not in (0, '0')
                for index in (range(count - 1, -1, -1) if isArray else [None]):
                    base = prefix + name
                    fullName = base if index is None else f"{base}[{index}]"
                    if var['entryType'] == 'NamedStruct':
                        rows += fields(resolver, var['subStructKey'], msb, fullName + '.')
                    else:
                        rows.append({'name': fullName, 'base': base, 'index': index, 'msb': msb,
                                     'lsb': msb - width + 1, 'width': width, 'desc': var['desc'],
                                     'typeKey': var['varTypeKey'], 'reserved': var['entryType'] == 'Reserved'})
                    msb -= width
            return rows

        def visit(inst, path, base, slot, containerValues):
            values = instanceValues(inst, containerValues)
            blockKey = inst['instanceTypeKey']
            base += int(inst['offset'])
            path = path + [inst['instance']]
            if inst['addressGroup']:
                router = routers[(self.contextOwningProject[inst['_context']], inst['addressGroup'])]
                slot = {'size': router['addressIncrement'] * inst['addressMultiples'],
                        'headerPath': slot['headerPath'] + [inst['instance']] if slot else [inst['instance']]}
            if blockKey in owned:
                resolver = ValueResolver(self, values={p['paramSourceKey']: values[p['param']]
                                                       for p in paramsByBlock.get(blockKey, [])},
                                         context=blocks[blockKey]['_context'])
                objects = dict()
                for section, key, row in owned[blockKey]:
                    members = self.resolvedMembers(resolver, row['structureKey'])
                    width = sum(m['width'] * m['count'] for m in members.values())
                    objFields = fields(resolver, row['structureKey'], width - 1, '')
                    if objFields[-1]['lsb'] != 0:
                        printError(f"Internal error: the fields of structure '{row['structureKey']}' end at bit "
                                   f"{objFields[-1]['lsb']}, not 0.")
                        exit(warningAndErrorReport())
                    isMemory = section == 'memories' or row['regType'] == 'memory'
                    objects[key] = {'width': width, 'fields': objFields,
                                    'depth': self.resolvedWordLines(resolver, key, row) if isMemory else None}
                windows.append({'instance': inst['instance'], 'instanceKey': inst['instanceKey'], 'path': path,
                                'blockKey': blockKey, 'base': base, 'size': slot['size'],
                                'headerPath': slot['headerPath'], 'values': values, 'objects': objects})
            for child in childrenOf.get(blockKey, []):
                # A composed child's own root declaration is kept as an
                # instance its block contains; it is not part of the tree.
                if child['instanceKey'] in reachable and child['instanceTypeKey'] != blockKey:
                    visit(child, path, base, slot, values)

        visit(top, [], 0, None, dict())
        self.config.setConfig('REGISTERSPEC', {'top': top['instanceKey'], 'windows': windows}, bin=True)

    def validateSvDesignUnitNames(self):
        # Every SV module and package a build emits. Verilator keeps modules
        # and packages in one namespace, and each name is also its file's stem,
        # so two of them sharing a name are checked together. Whether a context
        # emits a package is only final once the address enums are added.
        blockByKey = {row['blockKey']: row for row in self.flatData['blocks'].values()}
        blocksWithParams = {row['blockKey'] for row in self.flatData['blocksparams'].values()}
        condRows = {k: artifactPaths.blockCondRow(row, blocksWithParams)
                    for k, row in blockByKey.items()}
        def projectFileMap(project):
            return self.projectLayout[project]['fileMap']
        def ownerFileMap(blockKey):
            return projectFileMap(self.contextOwningProject[blockByKey[blockKey]['_context']])
        modules = dict()
        for blockKey, names in self.svWrapperNames.items():
            fileMap = ownerFileMap(blockKey)
            if artifactPaths.fileMapCondMatch(fileMap['rtlModule'], condRows[blockKey]):
                modules[('block', blockKey)] = self.blockSvModuleName[blockKey]
            if artifactPaths.fileMapCondMatch(fileMap['vlSvWrap'], condRows[blockKey]):
                modules[('wrapper', blockKey)] = names['bodyModule']
                for v, name in names['variantTops'].items():
                    modules[('variantTop', blockKey, v)] = name
        for declaringProject, childKey in self.config.getConfig('FOREIGNCONFIGHEADERS'):
            if artifactPaths.fileMapCondMatch(projectFileMap(declaringProject)['vlSvWrapForeign'],
                                              condRows[childKey]):
                tops = self.svWrapperNames[childKey]['foreignVariantTops'][declaringProject]
                for v, name in tops.items():
                    modules[('foreignTop', declaringProject, childKey, v)] = name
        for (parentKey, childKey), pair in self.config.getConfig('REGISTRARPAIRS').items():
            if not artifactPaths.fileMapCondMatch(ownerFileMap(parentKey)['vlSvWrapPair'],
                                                  condRows[childKey]):
                continue
            for registration in pair['verifRegistrations']:
                if registration['pairSpecific']:
                    modules[('pairTop', parentKey, childKey, registration['variant'])] = \
                        registration['topModule']
        packages = {('package', context): self.contextSvPackageName[context]
                    for context in self.includeValid
                    if self.contextFileEmitted(projectFileMap(self.contextOwningProject[context])['package'],
                                               context)}
        uvmPackages = dict()
        for blockKey, names in self.uvmNames.items():
            for v, top in names['tops'].items():
                modules[('uvmTb', blockKey, v)] = top['tbModule']
                uvmPackages[('uvmPkg', blockKey, v)] = top['pkgName']
            uvmPackages[('uvmTest', blockKey)] = names['testPkgName']

        def describeBlock(blockKey):
            row = blockByKey[blockKey]
            return f"block '{row['block']}' (project '{self.contextOwningProject[row['_context']]}')"
        def describeModule(key):
            if key[0] == 'block':
                return describeBlock(key[1])
            if key[0] == 'wrapper':
                return f"the Verilated wrapper of {describeBlock(key[1])}"
            if key[0] == 'variantTop':
                return f"the variant '{key[2]}' Verilated top of {describeBlock(key[1])}"
            if key[0] == 'foreignTop':
                return (f"the variant '{key[3]}' Verilated top project '{key[1]}' declares "
                        f"of {describeBlock(key[2])}")
            if key[0] == 'uvmTb':
                return f"the {describeUvmVariant(key)} UVM testbench of {describeBlock(key[1])}"
            return (f"the variant '{key[3]}' pair top of {describeBlock(key[1])} "
                    f"containing {describeBlock(key[2])}")
        def describeUvmVariant(key):
            return f"variant '{key[2]}'" if key[2] else "default"
        def describeUvmPackage(key):
            if key[0] == 'uvmTest':
                return f"the UVM test package of {describeBlock(key[1])}"
            return f"the {describeUvmVariant(key)} UVM package of {describeBlock(key[1])}"
        def describeContextFile(key):
            owner = self.contextOwningProject[key[1]]
            prefix = self.projectLayout[owner]['filePrefix']['sv']
            prefixNote = f", svFilePrefix '{prefix}'" if prefix else ''
            return f"context '{key[1]}' (project '{owner}'{prefixNote})"
        def describe(key):
            if key[0] == 'package':
                return (f"the package of context '{key[1]}' "
                        f"(project '{self.contextOwningProject[key[1]]}')")
            if key[0] in ('uvmPkg', 'uvmTest'):
                return describeUvmPackage(key)
            return f"the module of {describeModule(key)}"
        rejectIllegalSvName(modules, "module", describeModule,
                            "rename the block or change its project's svFilePrefix")
        rejectIllegalSvName(packages, "package", describeContextFile,
                            "set includeName in that file or rename the file")
        rejectIllegalSvName(uvmPackages, "package", describeUvmPackage,
                            "rename the block or change its project's svFilePrefix")
        rejectSharedName(modules | packages | uvmPackages, "SystemVerilog module or package name",
                         "design units", describe,
                         "rename one block, give one context a distinct includeName, or "
                         "give one project a distinct svFilePrefix")

    def _resolveDirMacros(self, dirsDict, baseDir):
        # Resolve a project's dirs: block into an absolute macro dict, seeded
        # with the shared a2c root. Paths are relative to baseDir (the project
        # file's directory) exactly as the root project's dirs resolve against
        # its own file location; a child project therefore roots under its own
        # directory. Returns a fresh dict so per-project resolution never
        # aliases the module-global dirMacros.
        macros = {"a2c": self.a2cRoot}
        if not dirsDict:
            return macros
        if 'root' not in dirsDict:
            self.logError("Definition for project root directory missing in project file. This should reflect the root of all generated files and is relative to project file")
        # Build macros in an order-independent way: resolve entries only once
        # their referenced macro (if any) is available.
        pending = dict(dirsDict)
        resolved_this_pass = True
        while pending and resolved_this_pass:
            resolved_this_pass = False
            # Iterate over a *copy* so we can pop items as they are resolved.
            for name, raw_path in list(pending.items()):
                # Use currently known macros (existing + newly resolved)
                expanded = _expand_with_macros(raw_path, macros)
                # If expansion still starts with '$' then we have an unresolved
                # dependency on another macro – skip for now.
                if expanded and expanded[0] == '$':
                    continue
                macros[name] = os.path.abspath(os.path.join(baseDir, expanded))
                pending.pop(name)
                resolved_this_pass = True
        # Any remaining entries could not be resolved because their macro target
        # is missing or circular; keep previous behaviour (store the raw path,
        # abspath'd) but flag an error.
        for name, raw_path in pending.items():
            self.logError(
                f"Could not fully resolve directory macro '{name}' "
                f"with path '{raw_path}' – leaving unresolved macro in path."
            )
            macros[name] = os.path.abspath(os.path.join(baseDir, raw_path))
        return macros

    def resolveSchemaExtensions(self):
        # A fragment listed twice would fail as a redefinition naming the same
        # file twice, so name the layers that list it instead. Paths resolve
        # like postProcess: script paths.
        def resolve(entry):
            return os.path.abspath(basePathRelative(expandDirMacros(entry)))
        if not isinstance(self._userProjRaw.get('schemaExtensions', []), list):
            self.logError(f"schemaExtensions: in {self._rootProjFileAbs} must be a list of schema fragment files.")
        files = [resolve(entry) for entry in self.proj.get('schemaExtensions', [])]
        for extensionFile in sorted({f for f in files if files.count(f) > 1}):
            layers = [layer for layer, proj in (('base', self._a2cBaseProj), ('pro', self._a2cProProj),
                                                ('user', self._userProjRaw))
                      for entry in proj.get('schemaExtensions', []) if resolve(entry) == extensionFile]
            self.logError(f"Schema extension {extensionFile} is listed more than once in schemaExtensions: "
                          f"(by the {', '.join(layers)} project.yaml). List it once.")
        return files

    def projectDirs(self):
        global dirMacros
        # The root project's dirs resolve relative to its project file location,
        # which is the current working directory (chdir'd in __init__).
        dirMacros = self._resolveDirMacros(self.proj.get('dirs'), g.yamlBasePath)
        self.config.setConfig('DIRS', dirMacros)

    # Valid project layout modes (see fileGeneration.layout in config/project.yaml).
    LAYOUT_MODES = ('functional', 'hierarchical')

    def validateLayout(self):
        # fileGeneration.layout selects the directory layout axis ordering. The
        # base config supplies the default ('functional'), so the merged project
        # config always carries it; reject any other value early.
        if 'fileGeneration' in self.proj:
            mode = self.proj['fileGeneration']['layout']
            if mode not in self.LAYOUT_MODES:
                self.logError(
                    f"fileGeneration.layout must be one of {self.LAYOUT_MODES}, "
                    f"got '{mode}'")

    def validateRegBusErrorResponses(self):
        # The base config supplies the default, so the merged config carries it.
        value = self.proj['fileGeneration']['regBusErrorResponses']
        if not isinstance(value, bool):
            self.logError(f"In {self.projFile}, fileGeneration.regBusErrorResponses must be true or false, "
                          f"got '{value}'")

    def _validateExtRegisterWrapperPslverr(self):
        """A model/RTL wrapper drops pslverr, so an ext register owner behind
        one cannot refuse a write (arch2code#222). A registerConnections row
        names a child of the register's block, and register handlers never
        have hasVl, so the connection crosses a wrapper exactly when the
        child's block has hasVl."""
        if not self.proj['fileGeneration']['regBusErrorResponses']:
            return
        flat = self.flatData
        for row in flat['registerConnections'].values():
            register = flat['registers'][row['registerBlockKey']]
            if register['regType'] != 'ext':
                continue
            owner = flat['instances'][row['instanceKey']]
            ownerBlock = flat['blocks'][owner['instanceTypeKey']]
            if not ownerBlock['hasVl']:
                continue
            self.logError(
                f"In {self.diagnosticLocation(row['_context'], row.get('lc'))}, {register['accessType']} register "
                f"'{row['register']}' of block '{row['block']}' goes to instance "
                f"'{row['instance']}' of hasVl block '{ownerBlock['block']}', whose model/RTL "
                f"wrapper does not carry pslverr yet. Set fileGeneration.regBusErrorResponses: "
                f"false, clear hasVl on '{ownerBlock['block']}', or remove the registerConnections "
                f"row so that '{row['block']}' owns the register itself.{self._builtAs(register)}")

    # Keys in hierarchicalDirs that locate project-scope artifacts rather than a
    # fileMap basePath segment: the authored-YAML subdir of a node (yaml), the
    # project container for generated orphan artifacts (prj), the per-project
    # build dir (rundir), and the user-owned build config (include). rundir and
    # include are $root-anchored and stay at the project root (Q-L3 amended).
    LAYOUT_CONVENTION_KEYS = ('yaml', 'prj', 'rundir', 'include')

    # Project-file key per fileMap langDomain, the prefix kind an entry takes
    # (see artifactPaths.fileNamePrefix).
    FILE_PREFIX_KEYS = {'sv': 'svFilePrefix', 'sc': 'scFilePrefix', 'fw': 'fwFilePrefix'}

    # The keys a fileMap entry may set. The generators read each with .get(),
    # so a misspelled key would otherwise turn its flag off without a word.
    FILE_MAP_ENTRY_KEYS = ('basePath', 'blockDir', 'buildsChannels', 'cond', 'condAnd', 'desc', 'dutVariant',
                           'ext', 'langDomain', 'mode', 'name', 'ownerQualified', 'pairVlTop',
                           'requiresRegistrations', 'variant')

    def _filePrefixes(self, proj, projectLabel):
        # An omitted key means no prefix. The SV names a prefix produces are
        # checked as identifiers once they exist (deriveModuleIdentities,
        # validateSvDesignUnitNames).
        prefixes = dict()
        for kind, key in self.FILE_PREFIX_KEYS.items():
            value = proj.get(key, '')
            if not isinstance(value, str):
                self.logError(f"{key} in project '{projectLabel}' must be a string, got {value!r}")
            elif not FILE_PREFIX_CHARS.fullmatch(value):
                self.logError(f"{key} '{value}' in project '{projectLabel}' may contain only "
                              f"letters, digits and '_', because the prefix ends up in filenames")
            prefixes[kind] = value
        return prefixes

    def _buildLayoutFor(self, dirMacros, fileGeneration, filePrefix, projectLabel):
        # Normalize one project's resolved dirs (dirMacros) + fileGeneration into
        # the layout-keyed shape the seam (expandNewModulePath) and build views
        # consume. functional placement is the project's resolved dirs:,
        # hierarchical placement is the fileGeneration.hierarchicalDirs defaults.
        # Selected by layout:. Called once per project (root + each child) so
        # each project's segments root under its own $root.
        mode = fileGeneration['layout']
        buildGroups = fileGeneration['buildGroups']
        fileMapBasePaths = {fileDef['basePath']
                            for fileDef in fileGeneration['fileMap'].values()}
        for key in fileMapBasePaths:
            if key not in buildGroups:
                self.logError(
                    f"fileGeneration.buildGroups must define basePath segment "
                    f"'{key}'")
        langDomains = ', '.join(self.FILE_PREFIX_KEYS)
        for fileType, fileDef in fileGeneration['fileMap'].items():
            for key in fileDef:
                if key not in self.FILE_MAP_ENTRY_KEYS:
                    self.logError(
                        f"fileGeneration.fileMap entry '{fileType}' in project '{projectLabel}' "
                        f"sets '{key}', which is not a fileMap key; the keys are "
                        f"{', '.join(self.FILE_MAP_ENTRY_KEYS)}")
            if 'langDomain' not in fileDef:
                problem = "has no langDomain"
            elif fileDef['langDomain'] not in self.FILE_PREFIX_KEYS:
                problem = f"has langDomain {fileDef['langDomain']!r}"
            else:
                continue
            self.logError(
                f"fileGeneration.fileMap entry '{fileType}' in project '{projectLabel}' "
                f"{problem}; langDomain must be one of {langDomains}. make migrate "
                f"adds the key to project files")

        def buildGroupForSegment(key):
            if key not in buildGroups:
                return None
            return buildGroups[key]

        if mode == 'functional':
            # functional segments ARE the project's resolved $root-rooted dirs,
            # so the seam emits byte-identical paths. Conventions match today's
            # tree: authored YAML under arch/yaml, project artifacts at root.
            segments = {key: {'path': path, 'buildGroup': buildGroupForSegment(key)}
                        for key, path in dirMacros.items()}
            conventions = {
                'yaml':    os.path.join(dirMacros['root'], 'arch', 'yaml'),
                'prj':     dirMacros['root'],
                'rundir':  os.path.join(dirMacros['root'], 'rundir'),
                'include': os.path.join(dirMacros['root'], 'include'),
            }
        else:  # hierarchical
            hdirs = fileGeneration['hierarchicalDirs']
            segments = {}
            conventions = {}
            for key, raw in hdirs.items():
                # $root-anchored conventions (prj, rundir) resolve to absolute;
                # bare node-relative segment names stay relative and are joined
                # onto the node directory at emit time.
                expanded = _expand_with_macros(raw, dirMacros)
                value = os.path.abspath(expanded) if expanded != raw else raw
                if key in self.LAYOUT_CONVENTION_KEYS:
                    conventions[key] = value
                else:
                    segments[key] = {
                        'path': value,
                        'buildGroup': buildGroupForSegment(key),
                    }
            # vl_wrap HDL wrappers are node-relative like every other block
            # segment: mode: block emits each wrapper beside its block. The
            # whole-design verilation build-output dir (obj_dir + lib) is
            # project-scope, derived in createBuildManifest (prj + segment).
        return {
            'mode':        mode,
            'segments':    segments,
            # Project root, layout-agnostic: functional exposes it as a segment,
            # hierarchical does not, so callers read it here in both modes.
            'root':        dirMacros['root'],
            'buildGroups': sorted({group for group in buildGroups.values()
                                   if group is not None}),
            'yaml':        conventions['yaml'],
            'prj':         conventions['prj'],
            'rundir':      conventions['rundir'],
            'include':     conventions['include'],
            # Filename prefix per kind (sv/sc/fw) this project's artifacts take.
            'filePrefix':  filePrefix,
            # The merged fileMap that names and places this project's artifacts.
            'fileMap':     fileGeneration['fileMap'],
        }

    def buildLayout(self):
        # Persist the root project's layout as config LAYOUT so generators read
        # it on projectOpen. This stays the module-global root layout used by
        # parse-time placement; PROJECTLAYOUT (built after readRaw) additionally
        # holds one such layout per owning project for per-owner path selection.
        global layoutConfig
        layoutConfig = self._buildLayoutFor(dirMacros, self.proj['fileGeneration'],
                                            self._filePrefixes(self.proj, self.projFile),
                                            self.projFile)
        self.config.setConfig('LAYOUT', layoutConfig)

    def buildProjectLayout(self):
        # PROJECTLAYOUT: dict(projectName -> layoutConfig), one entry per owning
        # project (the root plus each referenced child project file), keyed by
        # the same projectName stored in CONTEXTOWNINGPROJECT. Each value has the
        # exact shape _buildLayoutFor produces, but with segments resolved under
        # THAT project's own $root, so object path resolution selects the owning
        # project's segments. On a monolithic project there is exactly one entry
        # and PROJECTLAYOUT[rootProjectName] is the root global layoutConfig.
        global layoutConfig
        rootProjectName = self.config.getConfig('PROJECTNAME')
        self.projectLayout = {rootProjectName: layoutConfig}
        for childName, childInfo in self.childProjectRaw.items():
            # Give the child the same merged view the root got (base/pro
            # defaults overlaid by the child's own project file), then resolve
            # its dirs relative to the child project file and build its layout.
            childProj = merge_with_spec(self.a2cProj, childInfo['raw'],
                                        projectCreate.MERGE_SPEC, path=())
            childMacros = self._resolveDirMacros(childProj.get('dirs'),
                                                 childInfo['projectFileDir'])
            self.projectLayout[childName] = self._buildLayoutFor(
                childMacros, childProj['fileGeneration'],
                self._filePrefixes(childProj, childName), childName)
        self.config.setConfig('PROJECTLAYOUT', self.projectLayout, bin=True)

    def processProjectScopeSections(self):
        """Parse the project-scoped sections of every project file in the build.

        Must run before processYamls(): the ROOT project file is never handed to
        processSingleFile (the file-read BFS is seeded from its getFileList
        results, not from the file), and projectFiles: entries create no include:
        edge, so no design file is ordered after its project file even though
        foreign keys are validated at parse time.

        Rows land in the ordinary schema tables under a bucket keyed by the
        declaring projectName - the identity a referring row already holds
        through contextOwningProject. The bucket is deliberately NOT a parse
        context: nothing is registered in yamlContext, includeValid, includeName
        or CONTEXTNODEDIR, so no context-iterating consumer sees it and no
        context header is generated for it. Hence processSection is driven
        directly; processSingleFile owns those registry side effects.
        """
        rootProjectName = self.config.getConfig('PROJECTNAME')
        # (projectName, raw project content, project file path). The RAW root
        # content, not the base/pro/user merged self.proj: a declaration shipped
        # in the a2c base project file must not appear in every project, and the
        # dict_shallow merge default has no removal sentinel. Paths are absolute
        # so one family of diagnostics does not mix a command-line-relative root
        # path with yaml-base-relative child paths.
        projectFiles = [(rootProjectName, self._userProjRaw, self._rootProjFileAbs)]
        projectFiles += [(projName, info['raw'],
                          os.path.normpath(os.path.join(g.yamlBasePath,
                                                        self.projectProviders[projName])))
                         for projName, info in self.childProjectRaw.items()]
        for projectName, raw, projFile in projectFiles:
            # Checked for EVERY project file, not only those that author a
            # project-scoped section: a project needs no declaration of its own
            # to have its references pointed at another project's bucket.
            if projectName in self.projectFileByName:
                printError(f"projectName '{projectName}' is declared by two project "
                           f"files: '{self.projectFileByName[projectName]}' and "
                           f"'{projFile}'. Project-scoped rows are stored in a bucket "
                           f"keyed by projectName, so both projects would share one "
                           f"declaration set. Give each project a unique projectName.")
                exit(warningAndErrorReport())
            # Recorded for every project, bucket or not: a project needs no
            # declaration of its own to be named by a scope: project diagnostic.
            self.projectFileByName[projectName] = projFile
            # Canonical section name -> the bodies declaring it. A project file
            # may spell the section through its _mapto alias, exactly as
            # processSingleFile accepts one, so raw keys resolve through mapto
            # before selection.
            bodiesBySection = OrderedDict()
            for key in raw:
                canonical = self.schema.data['mapto'].get(key, key)
                if canonical in self.projectScopeSections:
                    bodiesBySection.setdefault(canonical, []).append(raw[key])
            # A project authoring none of a built-in section inherits it, which is
            # a reason to own a bucket in its own right.
            for section, body in self.IMPLICIT_PROJECT_DECLARATIONS.items():
                if section not in bodiesBySection:
                    bodiesBySection[section] = [body]
            # Schema declaration order, not the author's key order: foreign keys
            # are validated at parse time, so a referencing section must be
            # parsed after the one it references.
            sections = [s for s in self.schema.data['schema'] if s in bodiesBySection]
            # A bucket and a context file key share the self.data[section]
            # keyspace, so a collision silently merges two declaration sets.
            if projectName in self.yamlAllFiles:
                printError(f"projectName '{projectName}' collides with the YAML "
                           f"context key of the same name. A project's "
                           f"project-scoped declarations are stored under its "
                           f"projectName, so a project must not be named after one "
                           f"of the project's YAML files.")
                exit(warningAndErrorReport())
            self.projectScopeBuckets[projectName] = projFile
            self.contextOwningProject[projectName] = projectName
            self._parserResolver = ValueResolver(self, context=projectName)
            # Each section is checked as soon as it is complete, before the next is
            # parsed: a later section resolves an unstated reference against the
            # earlier section's default entry, so that default must be known to
            # exist by then.
            for section in sections:
                self._impliedProjectScopeDefault(projectName, section, bodiesBySection[section])
                for body in bodiesBySection[section]:
                    self.processSection(section, body, projectName)
                self._validateProjectScopeDefaults(projectName, section)
            self._validateClockResetNames(projectName)
            self._validateDefaultResetClock(projectName)
        g.db.commit()
        # see processYamls for why the parse-time resolver is nulled between phases
        self._parserResolver = None

    def createProjectConfig(self):
        # save anything in project file to config except named items
        # project-scoped sections are parsed into their bucket, not saved to config
        notConfig = {"projectFiles", "dirs", "systemFiles", "templates"} | self.projectScopeSections
        toSave = {'TOPINSTANCE': '_top', "PROJECTNAME": "Nameless"} #initialize to some defaults as appropriate
        for item in self.proj:
            # to allow later processing of nested project files we need to ensure the lower level parser ignores them by adding them to the set
            self.ignoreSections.add(item)
            if item not in notConfig:
                toSave[item.upper()] = self.proj[item]
        for item in toSave:
            self.config.setConfig(item, toSave[item])
        for item in self.a2cProj:
            self.ignoreSections.add(item)
        # A CHILD project file is walked by the ordinary parser, so without this
        # its project-scoped sections are parsed a second time into that file's
        # context; the loop above only covers what the ROOT project declares.
        self.ignoreSections.update(self.projectScopeSections)

    def configTemplates(self):
        # Reject deprecated config file references before template selection.
        deprecated_keys = {'cppConfig', 'svConfig', 'docConfig'}
        found_deprecated = deprecated_keys & self._userProjRaw.keys()
        if found_deprecated:
            self.logError(
                f"Template configuration has changed. The following keys are no longer supported: {', '.join(found_deprecated)}.\n"
                f"Please migrate your template mappings to a unified 'templates:' section in your project.yaml file.\n"
                f"For most projects this means just delete these keys to get the default system template mappings.\n"
                f"Only add user-defined template mappings if you need to add or override the defaults.\n"
                f"See the base config files (builder/base/config/project.yaml or builder/config/project.yaml) for examples.\n"
                f"The 'templates:' section should combine all template mappings from cppConfig, svConfig, and docConfig\n"
                f"into a single dictionary with template name as key and template file path as value."
            )
            return

        # Extract unified templates from merged project config
        # The templates have already been merged via merge_with_spec (base -> pro -> user)
        templates = self.proj.get('templates', {})

        if not templates:
            self.logWarning("No templates defined in project configuration. Code generation may fail.")
            templateConfig = {'templates': {}}
        else:
            # Expand macros in template file paths
            expanded_templates = {}
            for template_name, template_path in templates.items():
                expanded_path = expandDirMacros(template_path)
                expanded_templates[template_name] = os.path.abspath(expanded_path)

            templateConfig = {'templates': expanded_templates}

        self.config.setConfig('TEMPLATES', templateConfig)

    def logError(self, msg):
        printError(msg)
        exit(warningAndErrorReport())

    def logWarning(self, msg):
        printWarning(msg)

    def postYamlExternalScript(self):
        if "postProcess" in self.proj:
            self.generateHierarchy()
            # create 'fake' global context to allow processing
            self.yamlContext['_global'] = {key: None for key in self.yamlContext}
            self.yamlContext['_global']['_global'] = None
            for script in self.proj["postProcess"]:
                fileName = basePathRelative(expandDirMacros(script))
                scriptCode = loadModule(fileName)
                newData = scriptCode.postProcess(self)
                if newData:
                    self.processSingleFile("_global", sections=newData)
            del self.yamlContext['_global']
        g.db.commit()
        # Phase complete; see processYamls() for the rationale.
        self._parserResolver = None

    def runCreateArtifacts(self):
        if "createArtifacts" in self.proj:
            for script in self.proj["createArtifacts"]:
                fileName = basePathRelative(expandDirMacros(script))
                scriptCode = loadModule(fileName)
                scriptCode.create(self)
        g.db.commit()

    def generateIndexes(self):
        for table in self.schema.tables:
            for index in self.schema.data['indexes'][table]:
                sql = f"CREATE INDEX idx_{table}_{index} ON {table} (\"{index}\")"
                g.cur.execute(sql)

    def createDatabase(self, schema, level=""):

        for table, cols in schema.items():
            self.createTable(level+table, cols)

    def createTable(self, table, cols):

        col = comma = ""
        for field in cols:
            if isinstance(cols[field], dict):
                self.createTable(table+field, cols[field])
            else:
                col = f"{col}{comma}\"{field}\"" # field is quoted to allow for sql reserved words
                comma = ", "
        self.schema.data['colsSQL'][table] = col
        sql = f"CREATE TABLE {table} ({col})"
        g.cur.execute(sql)
        self.data[table] = dict()
        if self.schema.data['flat'][table]:
            self.flatData[table] = OrderedDict()

    def addFlatRecord(self, section, row):
        # Incrementally maintained flat index for sections with
        # _attribs: [flat]. Mirrors self.data[section][context][name]
        # keyed by the section's qualified storage key. Duplicate
        # qualified keys are a parse-state bug (the producer should
        # never re-emit the same row, even structurally identical)
        # and are reported.
        if not self.schema.data['flat'][section]:
            return
        node = self.schema.get_node(section)
        keyField = node.get_storage_key_field_name_qualified()
        flatKey = row[keyField]
        flatSection = self.flatData[section]
        if flatKey in flatSection:
            printError(f"Duplicate flat key {flatKey} found in section {section}")
            exit(warningAndErrorReport())
        flatSection[flatKey] = row

    def generateHierarchy(self):
        (hier, hierKey, qualInstances, instanceContainer, blocks) = generateHierarchy(self.data['instances'], self.data['blocks'], withContext=True)
        self.hier = hier
        self.hierKey = hierKey
        self.instances = qualInstances
        self.instanceContainer = instanceContainer
        self.blocks = blocks

    def reachableInstanceKeys(self):
        """Return the set of instanceKeys that participate in this build's
        design hierarchy, i.e. everything contained (transitively) by the
        project's topInstance.

        When a referenced child project is parsed into the same database, its
        own standalone top and the instances beneath it are present in the
        flat instance table but are not contained by this build's topInstance;
        they are excluded here so passes that reason about the design tree see
        only the active build's graph. For a single-project build every
        instance descends from the topInstance, so the result is every
        instance and this filtering is a no-op.

        Reachability follows block containment via hierKey (containerBlockKey
        -> contained instances): the topInstance rows anchor the walk and each
        contained instance's block expands to its own contained instances.
        """
        reachable = set()
        blockQueue = list()
        for instanceKey, instRow in self.flatData['instances'].items():
            if instRow['container'] == '_topInstance':
                reachable.add(instanceKey)
                blockQueue.append(instRow['instanceTypeKey'])
        seenBlocks = set()
        while blockQueue:
            blockKey = blockQueue.pop()
            if blockKey in seenBlocks:
                continue
            seenBlocks.add(blockKey)
            for childInstanceKey, childRow in self.hierKey.get(blockKey, {}).items():
                reachable.add(childInstanceKey)
                blockQueue.append(childRow['instanceTypeKey'])
        return reachable

    def calcCompileContexts(self):
        """The contexts whose generated artefacts this build compiles: every
        reachable block's context, closed under include scope. The top scope is
        seeded first so rtl.f keeps its +incdir order."""
        ret = dict()
        topContext = self.config.getConfig('TOPCONTEXT')
        if topContext is not None:
            ret.update(dict.fromkeys(self.yamlContext[topContext], 0))
        blockByKey = {row['blockKey']: row for row in self.flatData['blocks'].values()}
        reachableInstances = self.config.getConfig('REACHABLEINSTANCES')
        for instanceKey, instRow in self.flatData['instances'].items():
            if instanceKey not in reachableInstances:
                continue
            ret[blockByKey[instRow['instanceTypeKey']]['_context']] = 0
        changed = True
        while changed:
            changed = False
            for context in list(ret):
                for included in self.yamlContext[context]:
                    if included not in ret:
                        ret[included] = 0
                        changed = True
        self.config.setConfig('COMPILECONTEXTS', ret, bin=True)

    def getFileList(self, data, basePath, dependencies=None):
        todoNorm = list()
        incNorm = list()
        # normalized paths that arrived via the projectFiles: slot; the only
        # slot that may introduce a child project (systemFiles/include entries
        # are never treated as project-file candidates by the ownership BFS).
        projectSlotNorm = set()
        dep_set = set()
        if dependencies:
            dep_set = set(sum(dependencies.values(), []))
        if not data:
            return (todoNorm, incNorm, projectSlotNorm)
        # Handle systemFiles (needs macro expansion)
        if "systemFiles" in data:
            systemF = data["systemFiles"]
            for f in systemF:
                # Expand macros like $a2c before resolving path
                expandedPath = expandDirMacros(f)
                todoNorm.append(os.path.relpath(os.path.join(basePath, expandedPath), g.yamlBasePath))
        if "projectFiles" in data:
            todo = data["projectFiles"]
            for f in todo:
                norm = os.path.relpath(os.path.join(basePath, f), g.yamlBasePath)
                todoNorm.append(norm)
                projectSlotNorm.add(norm)
        if "include" in data:
            inc = data["include"]
            for f in inc:
                if os.path.basename(f) == f and f in dep_set:
                    incNorm.append(f)
                else:
                    incNorm.append(os.path.relpath(os.path.join(basePath, f), g.yamlBasePath))
            todoNorm.extend(incNorm)
        return(todoNorm, incNorm, projectSlotNorm)

    def _isChildProjectFile(self, raw):
        # Positive project-file classifier. A referenced file is a child project
        # only when its raw content carries the full project-file sentinel set
        # (projectName + dirs + fileGeneration). The a2c base config carries
        # dirs/fileGeneration but no projectName, and regular design files carry
        # none of these, so neither is misclassified. The caller additionally
        # gates on arrival via the projectFiles: slot.
        if not raw:
            return False
        return all(key in raw for key in ("projectName", "dirs", "fileGeneration"))

    def _mergeOverrides(self, raw, declDir, inherited):
        # Merge the projectOverrides declared by one project file over the map
        # inherited from its ancestors. An ancestor's entry for a projectName is
        # never displaced by a descendant's (highest applicable ancestor wins).
        # Each override path is absolute or relative to the declaring project
        # file and is normalized LEXICALLY to a context key (no symlink deref),
        # mirroring getFileList's include/projectFiles normalization. The value
        # is (targetContextKey, declaringDir) so provider selection and error
        # reporting can name the declaration.
        merged = dict(inherited)
        overrides = raw.get('projectOverrides')
        if not overrides:
            return merged
        for projName, path in overrides.items():
            if projName in merged:
                # Sibling/descendant override of an already-selected projectName
                # is ignored: the highest ancestor's selection is authoritative.
                continue
            targetKey = os.path.relpath(os.path.join(declDir, path), g.yamlBasePath)
            merged[projName] = (targetKey, declDir)
        return merged

    def _selectProvider(self, refKey, projName, inheritedOverrides):
        # Resolve the provider context key for a child-project reference. Absent
        # an ancestor override for projName the referenced file is the provider;
        # otherwise the ancestor override redirects to its target, which MUST
        # itself declare the requested projectName. Owns the missing-target and
        # name-mismatch errors.
        if projName not in inheritedOverrides:
            return refKey
        targetKey, declDir = inheritedOverrides[projName]
        if not os.path.exists(targetKey):
            printError(f"projectOverrides in '{declDir}' selects '{targetKey}' "
                       f"for projectName '{projName}', but that file does not "
                       f"exist.")
            exit(warningAndErrorReport())
        targetRaw = existsLoad(targetKey)
        if not self._isChildProjectFile(targetRaw) or targetRaw['projectName'] != projName:
            declared = targetRaw.get('projectName') if targetRaw else None
            printError(f"projectOverrides in '{declDir}' selects '{targetKey}' "
                       f"for projectName '{projName}', but that file declares "
                       f"projectName '{declared}'.")
            exit(warningAndErrorReport())
        return targetKey

    def readRaw(self):
        # Read files until nothing is left to do. Each queue entry carries
        # whether it arrived via a projectFiles: slot (the only slot that can
        # open a child project) and the provider-override map inherited from its
        # ancestor projects. Ownership is NOT decided here: _deriveOwnershipFromScan()
        # reads it from the scan-all reconcile after every file is read.
        while self.yamlUnread:
            newFiles = list()
            for (f, viaProjectFiles, inheritedOverrides) in self.yamlUnread:
                # Member-level canonicalization: a non-master copy of a
                # projectOverride-unified logical file resolves onto its master
                # member, so only master copies are parsed. Applied both here (to
                # catch any seed entry) and to every getFileList result below (so
                # recorded references and queued files name the master), which is
                # what lets a redirected copy's design members - reached via the
                # including project's include: edges - resolve onto the master's
                # members instead of parsing as the including project's own. The
                # alias map is empty unless an override unifies multiple physical
                # copies, so the monolithic/single-copy case is unchanged.
                f = self.scanResult.aliasMemberToMaster.get(f, f)
                if f in self.yamlAllFiles:
                    continue
                raw = existsLoad(f)
                nextOverrides = inheritedOverrides
                # A project file may only be reached through the projectFiles:
                # slot. Reaching one via an include: edge is a fatal authoring
                # error: a project file provides nothing to include: scoping.
                if self._isChildProjectFile(raw) and not viaProjectFiles:
                    printError(f"'{f}' declares projectName "
                               f"'{raw['projectName']}' and is a project file, "
                               f"but it is referenced via include:. A project "
                               f"file provides nothing to include: scoping and "
                               f"must be referenced only via projectFiles:.")
                    exit(warningAndErrorReport())
                # A projectFiles-slot entry carrying the project sentinel keys
                # opens a child project, subject to provider-override redirection
                # against the ancestor overrides.
                if viaProjectFiles and self._isChildProjectFile(raw):
                    projName = raw["projectName"]
                    selectedKey = self._selectProvider(f, projName, inheritedOverrides)
                    if selectedKey != f:
                        # Redirected by an ancestor override: f is not itself a
                        # context; process the selected provider instead. The
                        # redirect + enqueue below is load-bearing.
                        if selectedKey not in self.yamlAllFiles:
                            newFiles.insert(0, (selectedKey, True, inheritedOverrides))
                        continue
                    # f is the selected provider for projName. A second, lexically
                    # different path claiming the same projectName is ambiguous
                    # unless an ancestor override selects one (which would have
                    # redirected the loser above).
                    prior = self.projectProviders.get(projName)
                    if prior is not None and prior != f:
                        printError(f"Multiple providers declare projectName "
                                   f"'{projName}': '{prior}' and '{f}'. Add a "
                                   f"projectOverrides entry in an ancestor "
                                   f"project to select one.")
                        exit(warningAndErrorReport())
                    self.projectProviders[projName] = f
                    self.projectFileContexts.add(f)
                    # Capture the child's raw project content plus its own file
                    # location, so buildProjectLayout can resolve the child's
                    # dirs: relative to the child project file (not the root). f
                    # is a relpath from g.yamlBasePath and cwd is g.yamlBasePath,
                    # so abspath yields the child project file's directory.
                    self.childProjectRaw[projName] = {
                        'raw': raw,
                        'projectFileDir': os.path.abspath(os.path.dirname(f)),
                    }
                    # A child project's own projectOverrides extend the inherited
                    # map for its subtree (ancestor entries still win).
                    nextOverrides = self._mergeOverrides(raw, os.path.dirname(f),
                                                         inheritedOverrides)
                self.yamlAllFiles[f] = None
                self.yamlRaw[f] = raw
                myBase = os.path.dirname(f)
                (todo, include, projectSlotFiles) = self.getFileList(raw, myBase, self.yamlDependancies)
                # Canonicalize member-level aliases so every recorded reference
                # and queued file names the master copy (see the dequeue
                # canonicalization above). No-op when no override unifies copies.
                alias = self.scanResult.aliasMemberToMaster
                if alias:
                    todo = [alias.get(t, t) for t in todo]
                    include = [alias.get(t, t) for t in include]
                    projectSlotFiles = {alias.get(t, t) for t in projectSlotFiles}
                if raw and "includeName" in raw:
                    self.includeName[f] = raw["includeName"]
                else:
                    self.includeName[f] = os.path.splitext(os.path.basename(f))[0]
                for t in todo:
                    if t not in self.yamlAllFiles:
                        newFiles.insert(0, (t, t in projectSlotFiles, nextOverrides))
                if f in self.yamlDependancies:
                    self.yamlDependancies[f].update(include)
                else:
                    self.yamlDependancies[f] = include

            self.yamlUnread = newFiles
        # Both cache consumers are done: the scan pre-pass has drained and every
        # closure file has been parsed here. Drop the cached bytes so the whole
        # closure does not stay resident for the rest of the process.
        yamlReadCache.clear()

    def _deriveOwnershipFromScan(self):
        # Per-context ownership and logical key derived from the scan-all
        # ScanResult - the single ownership implementation. The scanner walks the
        # full projectFiles:/include: closure INCLUDING every override-redirected
        # child copy's own closure and reconciles physically distinct copies of
        # one logical project onto one master, so each parsed (master) context
        # carries its reconciled owning projectName and logical key
        # (owningProjectName, projRelPath) - the identity two physical copies of
        # one logical IP share. Only system/root-only files (systemFiles, outside
        # the scan's design closure) fall back to the root PROJECTNAME, matching
        # the prior default-to-root behavior; a monolithic project has no child
        # providers so every design context resolves to the root PROJECTNAME. A
        # design context that is not a systemFile yet absent from the scan
        # ownership is a key-mismatch bug (its scanner key spelled differently
        # from its parse key) and is rejected here rather than silently
        # defaulted. The logical key (owningProjectName, projRelPath) is derived
        # only to log the multi-copy signal below; system files carry none.
        rootProjectName = self.config.getConfig('PROJECTNAME')
        logicalGroups = {}
        for f in self.yamlAllFiles:
            owner = self.scanResult.ownership.get(f)
            if owner is None:
                if f not in self.systemFiles:
                    printError(f"context '{f}' is parsed into the project but is "
                               f"absent from the scan-all ownership closure and "
                               f"is not a systemFile; its scan key likely differs "
                               f"from its parse key (ownership key mismatch).")
                    exit(warningAndErrorReport())
                # System file: outside the scan closure, so it carries no
                # logical key either.
                self.contextOwningProject[f] = rootProjectName
                continue
            self.contextOwningProject[f] = owner
            # logicalKey is keyed identically to ownership, so an owned file
            # always carries one.
            logical = self.scanResult.logicalKey[f]
            logicalGroups.setdefault(logical, []).append(f)
            printIfDebug(f"logicalKey: {f} -> {logical[0]}::{logical[1]}")
        # Log physical keys that share one logical key (the multi-copy signal).
        for logical, physicals in logicalGroups.items():
            if len(physicals) > 1:
                printIfDebug(f"logicalKey MULTI-COPY {logical[0]}::{logical[1]}: "
                             + ", ".join(sorted(physicals)))

    def calcAddresses(self):
        # Post-parse derivation: parse-time self._parserResolver is None here.
        # Construct a local resolver for the wordLines lookups; only the
        # context-stateless lookupNamedRow helper is used, so no context
        # binding is needed.
        resolver = ValueResolver(self)
        # maintain a dict of the next available offset in a block
        blockAddressCurrent = dict()
        # loop through address generating objects
        for addressType, addressInfo in self.addressObjects.items():
            sortDescending = addressInfo.get('sortDescending', False)
            allocateOrder = dict()
            # decodeSize: bytes of address-decoded memory range, before any
            # sizeRoundUpPowerOf2/alignment padding. This is the worst-case
            # decoded size templates need for the apb decode case-range; the
            # padded `size` only feeds offset bumping. Non-memory registers
            # have no decode size; their row defaults to 0.
            decodeSizeMap = dict()
            # stride: bytes between the elements of an array register, 0 for
            # a scalar: the element's decoded footprint rounded up to the
            # register alignment. An array is allocated and sorted as one unit
            # of count * stride bytes.
            strideMap = dict()
            # get everything that needs an address, sorted by block type then entry order. Entry order is maintained
            # to allow engineers to keep consistency of address generation and ensure addresses only change when intended
            if addressType == 'memories':
                sql = f"select a.*, a.ROWID, s.width, s.maxBitwidth, s.isParameterizable as structIsParam, a.isParameterizable as rowIsParam from {addressType} as a, structures as s where a.structureKey = s.structureKey and a.regAccess in ('rw', 'ro', 'wo') order by blockKey, a.ROWID"
            else:
                sql = f"select a.*, a.ROWID, s.width, s.maxBitwidth, s.isParameterizable as structIsParam, a.isParameterizable as rowIsParam from {addressType} as a, structures as s where a.structureKey = s.structureKey order by blockKey, a.ROWID"
            g.cur.execute(sql)
            data = g.cur.fetchall()
            currentBlock = ""
            keyField = self.schema.data['key'][addressType] + 'Key' # use the context disambiguated varient of the key for the address object
            for row in data:
                # as data is sorted by block, detect when the block changes
                if row['blockKey'] != currentBlock:
                    currentBlock = row['blockKey']
                    if currentBlock not in blockAddressCurrent:
                        blockAddressCurrent[currentBlock] = 0
                isParam = bool(row['rowIsParam'])
                width = worstCaseBitwidth(row['width'], row['maxBitwidth'], row['structIsParam'])
                stride = 0
                # for register memory type, use the memory objects alignment settings
                if addressType == 'memories' or (addressType == 'registers' and row['regType'] == 'memory'):
                    alignment = convert_value(self.addressObjects['memories'].get('alignment', 1))
                    alignmentModeValue = True if isinstance(alignment, int) else False
                    sizeRoundUpPowerOf2 = self.addressObjects['memories'].get('sizeRoundUpPowerOf2', False)
                    # memories can be aligned to an alignment value or to memory sized boundaries.
                    # memory size is based on the next rounded power of 2 of the data width, due to address decoding requirements.
                    # Worst-case wordLines uses maxValue when constant is parameterizable.
                    wlConst = self._resolveWordLinesConst(self.flatData[addressType][row[keyField]], resolver)
                    if isParam and wlConst and wlConst['isParameterizable'] and wlConst['maxValue']:
                        wordLines = wlConst['maxValue']
                    elif wlConst and wlConst['value'] is not None:
                        wordLines = wlConst['value']
                    else:
                        # _resolveWordLinesConst hard-errors on non-empty
                        # symbolic misses, so this is limited to missing/empty
                        # wordLines on rows that require address sizing.
                        keyField = 'memoryKey' if addressType == 'memories' else 'registerKey'
                        printError(f"Cannot determine wordLines for "
                                   f"{addressType[:-1]} '{row[keyField]}' "
                                   f"(blockKey='{row['blockKey']}', "
                                   f"wordLines='{row['wordLines']}', "
                                   f"wordLinesKey='{row['wordLinesKey']}'). "
                                   f"Address sizing requires a resolvable "
                                   f"wordLines value.")
                        exit(warningAndErrorReport())
                    decodeSize = rowFootprintBytes(width) * wordLines
                    size = decodeSize
                    if sizeRoundUpPowerOf2:
                        size = roundup_pow2min4(size)
                    if alignmentModeValue:
                        size = ((size + alignment - 1) // alignment ) * alignment
                elif addressType == 'registers':
                    alignment = convert_value(self.addressObjects['registers'].get('alignment', 4))
                    alignmentModeValue = True if isinstance(alignment, int) else False
                    # Regular register: width is in bits so convert to bytes and ensure alignment
                    #        bits to bytes              round up to alignment
                    bytesPerRow = (width + 7) >> 3
                    size = ((bytesPerRow + alignment - 1 ) // alignment ) * alignment
                    # Decoded address footprint for a non-memory register: the
                    # SV decoder emits one exact-offset case arm per
                    # REG_BUS_WIDTH_BYTES-wide bus segment of the structure, so
                    # the row occupies ceil(bytes / REG_BUS_WIDTH_BYTES) *
                    # REG_BUS_WIDTH_BYTES bytes of address space (no power-of-2
                    # rounding; that only applies to memory range-match decode).
                    decodeSize = ((bytesPerRow + REG_BUS_WIDTH_BYTES - 1) // REG_BUS_WIDTH_BYTES) * REG_BUS_WIDTH_BYTES
                    if row['count'] != '':
                        stride = ((decodeSize + alignment - 1) // alignment) * alignment
                        size = stride * self._registerArrayConst(self.flatData['registers'][row[keyField]], 'count')['value']
                else:
                    continue
                allocateOrder[row[keyField]] = size
                decodeSizeMap[row[keyField]] = decodeSize
                strideMap[row[keyField]] = stride
            if sortDescending:
                # sort data list in ascending order of size
                data.sort(key=lambda x: allocateOrder[x[keyField]], reverse=True)
            for row in data:
                size = allocateOrder[row[keyField]]
                currentBlock = row['blockKey']
                offset = blockAddressCurrent[currentBlock]
                # Memory registers and memories use similar alignment logic
                if addressType == 'memories' or (addressType == 'registers' and row['regType'] == 'memory'):
                    alignment = convert_value(self.addressObjects['memories'].get('alignment', 1))
                    alignmentModeValue = True if isinstance(alignment, int) else False
                    sizeRoundUpPowerOf2 = self.addressObjects['memories'].get('sizeRoundUpPowerOf2', False)
                    if alignmentModeValue:
                        size = ((size + alignment - 1) // alignment ) * alignment
                        offset = ((offset + alignment - 1) // alignment ) * alignment
                        blockAddressCurrent[currentBlock] = offset + size
                    else:
                        # memory size alignment simplifies HW address decode
                        offset = ((blockAddressCurrent[currentBlock] + size - 1) // size ) * size
                        blockAddressCurrent[currentBlock] = offset + size
                else:
                    blockAddressCurrent[currentBlock] = offset + size
                decodeSize = decodeSizeMap[row[keyField]]
                setStride = f", stride = {strideMap[row[keyField]]}" if addressType == 'registers' else ""
                sql = f"UPDATE {addressType} SET offset = {offset}, decodeSize = {decodeSize}{setStride} WHERE \"{keyField}\" = '{row[keyField]}'" # field is quoted to allow for sql reserved words
                g.cur.execute(sql)

        # once all addresses are calculated we need to perform space checks
        registerBusPassthroughs = self.config.getConfig('REGAPB_PASSTHROUGH')
        reachable = self.reachableInstanceKeys()
        for context in self.data['instances']:
            for instance, instData in self.data['instances'][context].items():
                # not every instance has used any space, so only check the ones that do
                if instData['instanceTypeKey'] not in blockAddressCurrent:
                    continue
                if instData['addressGroup'] is not None:
                    # available is based on the number of size of each address space in that group * addressMultiples
                    # the instance's group is the one its own project declares
                    windows = [((self.contextOwningProject[instData['_context']],
                                 instData['addressGroup']),
                                instData['addressMultiples'])]
                else:
                    # unreachable instances of a referenced project are not in
                    # the blob; a reachable one with no addressGroup is either
                    # a passthrough inner consumer or an authoring error.
                    if instData['instanceKey'] not in reachable:
                        continue
                    passthrough = registerBusPassthroughs.get(instData['containerKey'])
                    if passthrough is None:
                        printError(
                            f"Instance '{instData['instance']}' (block "
                            f"'{self.flatData['blocks'][instData['instanceTypeKey']]['block']}') "
                            f"owns firmware-accessible registers/memories but "
                            f"carries no addressGroup: and is not fed through "
                            f"a single-consumer container; add addressGroup: "
                            f"<router group> to the instance."
                        )
                        exit(warningAndErrorReport())
                    # each slot's group is the one the slot instance's own
                    # project declares
                    windows = []
                    for slotInstanceKey in passthrough['slotInstanceKeys']:
                        slotRow = self.flatData['instances'][slotInstanceKey]
                        windows.append(
                            ((self.contextOwningProject[slotRow['_context']],
                              slotRow['addressGroup']),
                             slotRow['addressMultiples']))
                for groupKey, addressMultiples in windows:
                    availableSpace = self.addressControl['AddressGroups'][groupKey]['addressIncrement'] * addressMultiples
                    if blockAddressCurrent[instData['instanceTypeKey']] > availableSpace:
                        printError(f"Block {instData['instanceKey']} overflowed its address space. Used: {blockAddressCurrent[instData['instanceTypeKey']]}. Available: {availableSpace}")
                        exit(warningAndErrorReport())
        for blockKey, address in blockAddressCurrent.items():
            sql = f"UPDATE blocks SET maxAddress = {address-1} WHERE blockKey = '{blockKey}'"
            g.cur.execute(sql)

        # Nested-decoder address containment. A routed slot whose block contains
        # a nested register decoder must fit that decoder's entire routed
        # footprint (addressIncrement * maxAddressSpaces) inside the per-child
        # window its parent decoder allocates to the slot. The space check above
        # keys on a block's decoded span (blockAddressCurrent) and so covers the
        # bare register-block slot; a router block owns no registers/memories,
        # never enters blockAddressCurrent, and is invisible to that check.
        # A project with no addressBlock: declarations has no AddressGroups.
        if isinstance(self.addressControl, dict) and 'AddressGroups' in self.addressControl:
            addressGroups = self.addressControl['AddressGroups']
            blockByKey = {row['blockKey']: row for row in self.flatData['blocks'].values()}
            # Map each container block key to the nested router group(s) it
            # instances. Resolve every group's router block through its block row
            # (declared name plus declaring file) rather than a raw name compare,
            # so composed builds with same-named blocks in different files stay
            # distinct.
            routerContainerGroups = dict()
            for groupKey, groupRow in addressGroups.items():
                routerBlockKey = None
                for blockKey, blockRow in blockByKey.items():
                    if (blockRow['block'] == groupRow['_declaringBlock']
                            and blockRow['_context'] == groupRow['_declaringFile']):
                        routerBlockKey = blockKey
                        break
                if routerBlockKey is None:
                    continue
                for instRow in self.flatData['instances'].values():
                    if instRow['instanceTypeKey'] == routerBlockKey:
                        routerContainerGroups.setdefault(
                            instRow['containerKey'], list()).append(groupKey)
            for instRow in self.flatData['instances'].values():
                parentGroup = instRow['addressGroup']
                # only routed slots (those carrying an addressGroup) have a
                # parent window; a router at the dispatch-tree root has none.
                if not parentGroup:
                    continue
                # a routed slot's group is the one its own project declares
                parentGroupKey = (self.contextOwningProject[instRow['_context']],
                                  parentGroup)
                for childGroupKey in routerContainerGroups.get(instRow['instanceTypeKey'], list()):
                    childRow = addressGroups[childGroupKey]
                    childFootprint = childRow['addressIncrement'] * childRow['maxAddressSpaces']
                    parentRow = addressGroups[parentGroupKey]
                    parentWindow = parentRow['addressIncrement'] * instRow['addressMultiples']
                    if childFootprint > parentWindow:
                        printError(
                            f"Nested register decoder '{childRow['_declaringBlock']}' "
                            f"(group '{addressGroupLabel(childGroupKey)}') routes a "
                            f"{hex(childFootprint)}-byte footprint "
                            f"(addressIncrement {hex(childRow['addressIncrement'])} x "
                            f"maxAddressSpaces {childRow['maxAddressSpaces']}), which exceeds "
                            f"the {hex(parentWindow)}-byte window that parent decoder "
                            f"'{parentRow['_declaringBlock']}' (group "
                            f"'{addressGroupLabel(parentGroupKey)}') allocates "
                            f"to slot '{instRow['instanceKey']}' (addressIncrement "
                            f"{hex(parentRow['addressIncrement'])} x addressMultiples "
                            f"{instRow['addressMultiples']}). Reduce the nested decoder's "
                            f"increment or maxAddressSpaces, or widen the parent's addressIncrement.")
                        exit(warningAndErrorReport())

        if isinstance(self.addressControl, dict):
            self.config.setConfig("ADDRESS_CONFIG", self.addressControl, bin=True)


    def calcBlockConfigInfo(self):
        # Decides, per block, whether any structure reachable through its
        # registers, memories, connections and connection maps is
        # parameterizable, and persists isParameterizable, defaultConfig and
        # configContext on the blocks row. projectOpen reads these back through
        # getBDConfigInfo() and getBlockConfigView().

        def flat_rows(section):
            if section in self.flatData:
                return list(self.flatData[section].values())
            rows = list()
            for context_rows in self.data.get(section, dict()).values():
                rows.extend(context_rows.values())
            return rows

        structures = {r['structureKey']: r for r in flat_rows('structures')}
        types = {r['typeKey']: r for r in flat_rows('types')}
        interfaces = {r['interfaceKey']: r for r in flat_rows('interfaces')}

        instances_by_type = dict()
        instance_rows_by_type = dict()
        instances_by_container = dict()
        instance_container = dict()
        instance_type_key = dict()
        inherit_instances = list()  # rows using inheritContainerParam (validated below)
        for r in flat_rows('instances'):
            instances_by_type.setdefault(r['instanceTypeKey'], list()).append(r['instanceKey'])
            instance_rows_by_type.setdefault(r['instanceTypeKey'], list()).append(r)
            instance_type_key[r['instanceKey']] = r['instanceTypeKey']
            cont = r['containerKey']
            if cont:
                instances_by_container.setdefault(cont, list()).append(r['instanceKey'])
                instance_container[r['instanceKey']] = cont
            if r['inheritContainerParam']:
                inherit_instances.append(r)

        connections = flat_rows('connections')

        registers_by_block = dict()
        registers_by_key = dict()
        for r in flat_rows('registers'):
            registers_by_block.setdefault(r['blockKey'], list()).append(r)
            registers_by_key[r['registerBlockKey']] = r

        memories_by_block = dict()
        memories_by_key = dict()
        for r in flat_rows('memories'):
            memories_by_block.setdefault(r['blockKey'], list()).append(r)
            memories_by_key[r['memoryBlockKey']] = r

        memory_connections = flat_rows('memoryConnections')
        register_connections = flat_rows('registerConnections')
        connection_maps = flat_rows('connectionMaps')
        block_rows = flat_rows('blocks')

        # The child side of a connectionMap is typed by the child's declared
        # surface, its ports: row, else its registerPorts: row, else the
        # map's interface, as in projectOpen.getBDDeclaredPortInterfaceKey.
        def child_port_interface(block_row, cm):
            portName = cm['instancePortName']
            declaredPort = (block_row.get('ports') or {}).get(portName)
            if declaredPort:
                return declaredPort['interfaceKey']
            registerPort = (block_row.get('registerPorts') or {}).get(portName)
            if registerPort:
                return registerPort['interfaceKey']
            return cm['interfaceKey']

        # A block's config context is where its BACKING ipParameters constants are
        # declared, not the file its `params:` list sits in. The first param's
        # context stands for the block: one Config struct, one context.
        own_params_context = dict()
        params_by_block = dict()
        param_source_key = dict()
        for r in flat_rows('blocksparams'):
            if r['blockKey'] not in own_params_context:
                own_params_context[r['blockKey']] = \
                    self.flatData['constants'][r['paramSourceKey']]['_context']
            params_by_block.setdefault(r['blockKey'], set()).add(r['param'])
            param_source_key[(r['blockKey'], r['param'])] = r['paramSourceKey']

        block_name = {r['blockKey']: r['block'] for r in block_rows}
        block_context = {r['blockKey']: r['_context'] for r in block_rows}
        block_by_key = {r['blockKey']: r for r in block_rows}

        def end_types_channel(conn, end_row):
            # Whether this end can type the connection's channel payload: an end
            # declaring a different interface is bridged by a generated thunker
            # and never names the channel's declaration.
            declared = self._declaredPortInterfaceKey(
                block_by_key[instance_type_key[end_row['instanceKey']]],
                end_row['portName'])
            return declared in ('', conn['interfaceKey'])

        def validate_inherit_container_params():
            # A contained-block instance may declare `inheritContainerParam: true`
            # (schema.yaml instances section) to be typed with the CONTAINER
            # block's active Config template symbol instead of a variant. The
            # subset relationship is load-bearing for the SV parent->child param
            # name-forwarding path.
            seen_pairs = set()
            for inst in inherit_instances:
                childKey = inst['instanceTypeKey']
                containerKey = instance_container[inst['instanceKey']]
                # The container must be a real block (block_name spans every
                # block row; the root top instance's container is `_topInstance`,
                # which is not a block).
                if containerKey not in block_name:
                    self.logError(
                        f"instance {inst['instance']} in file {inst['_context']}: "
                        f"inheritContainerParam requires the instance to be "
                        f"contained in a block")
                    continue
                childName = block_name[childKey]
                containerName = block_name[containerKey]
                if inst['variant'] != '':
                    self.logError(
                        f"instance {inst['instance']} in file {inst['_context']}: "
                        f"variant and inheritContainerParam are mutually exclusive "
                        f"on one instance")
                # The remaining checks depend only on the (container, child) pair;
                # fire them once per distinct pair.
                if (containerKey, childKey) in seen_pairs:
                    continue
                seen_pairs.add((containerKey, childKey))
                childParams = params_by_block.get(childKey, set())
                containerParams = params_by_block.get(containerKey, set())
                containerProj = self.contextOwningProject[block_context[containerKey]]
                childProj = self.contextOwningProject[block_context[childKey]]
                if containerProj != childProj:
                    self.logError(
                        f"instance {inst['instance']} in file {inst['_context']}: "
                        f"inheritContainerParam requires container block "
                        f"'{containerName}' (project '{containerProj}') and child "
                        f"block '{childName}' (project '{childProj}') to be the "
                        f"same owning project")
                if not childParams:
                    self.logError(
                        f"instance {inst['instance']} in file {inst['_context']}: "
                        f"inheritContainerParam requires child block '{childName}' "
                        f"to declare params")
                elif not containerParams:
                    self.logError(
                        f"instance {inst['instance']} in file {inst['_context']}: "
                        f"inheritContainerParam requires container block "
                        f"'{containerName}' to be parameterized (declare params)")
                else:
                    missing = childParams - containerParams
                    if missing:
                        self.logError(
                            f"instance {inst['instance']} in file {inst['_context']}: "
                            f"inheritContainerParam child block '{childName}' "
                            f"param(s) {sorted(missing)} are not a by-name subset of "
                            f"container block '{containerName}' params "
                            f"{sorted(containerParams)}")
                    # Names are forwarded as-is, so a same-named child constant with
                    # its own bound would otherwise go unchecked.
                    for param in sorted(childParams & containerParams):
                        childConst = param_source_key[(childKey, param)]
                        containerConst = param_source_key[(containerKey, param)]
                        if childConst != containerConst:
                            self.logError(
                                f"instance {inst['instance']} in file {inst['_context']}: "
                                f"inheritContainerParam child block '{childName}' "
                                f"parameter '{param}' is backed by constant "
                                f"'{childConst}', but container block '{containerName}' "
                                f"backs it with a different constant '{containerConst}'; "
                                f"each shared parameter must be the container's own "
                                f"declaration. Give the instance a declared variant and "
                                f"bind the parameter with containerParam: if it is meant "
                                f"to differ")
                # An inheriting instance resolves the factory key (child, "",
                # project) - the same key an instance naming no variant resolves -
                # so one registration cannot serve both bindings.
                plain = [r for r in instance_rows_by_type[childKey]
                         if not r['inheritContainerParam'] and r['variant'] == '']
                if plain:
                    self.logError(
                        f"instance {inst['instance']} in file {inst['_context']}: "
                        f"inheritContainerParam child block '{childName}' is also "
                        f"instantiated without a variant by "
                        f"{sorted(r['instance'] for r in plain)}; both resolve the "
                        f"same factory key, which cannot carry two different "
                        f"Configs. Give the other instance(s) a variant, or drop "
                        f"inheritContainerParam and name a variant here")

        def validate_container_sourced_params():
            # A binding names only the container parameter; the container itself
            # comes from the instance row, so existence and the domain relation
            # are decidable only per site. Inheritance is single level: a
            # declaration reaches its immediate container and no further.
            # Keyed by declaring project too: projects composed into one build
            # may each declare the same variant label, and a site is checked
            # only against the declaration it resolves to.
            sourced_rows = dict()
            for r in flat_rows('parametersvariantsparams'):
                if r['containerParam']:
                    sourced_rows.setdefault(
                        (r['blockKey'], r['projectName'], r['variant']), list()).append(r)
            if not sourced_rows:
                return
            variant_declarers = self.config.getConfig('INSTANCEVARIANTDECLARERS')
            # Block-level enclosure aggregated over every site a block is
            # instantiated at: enough to tell an author who reached one level too
            # far from one who named a parameter no enclosing block declares.
            parent_blocks = dict()
            for r in flat_rows('instances'):
                cont = instance_container.get(r['instanceKey'], '')
                if cont in block_name:
                    parent_blocks.setdefault(r['instanceTypeKey'], set()).add(cont)

            def ancestor_blocks(blockKey):
                # Enclosing blocks nearest first, so the closest ancestor that
                # declares a parameter is the one the forwarding advice names.
                seen = set()
                order = list()
                pending = sorted(parent_blocks.get(blockKey, set()))
                while pending:
                    nxt = pending.pop(0)
                    if nxt in seen:
                        continue
                    seen.add(nxt)
                    order.append(nxt)
                    pending.extend(sorted(parent_blocks.get(nxt, set())))
                return order

            for inst in flat_rows('instances'):
                variant = inst['variant']
                if variant == '':
                    continue
                childKey = inst['instanceTypeKey']
                declaringProject = variant_declarers[inst['instanceKey']]
                rows = sourced_rows.get((childKey, declaringProject, variant), list())
                if not rows:
                    continue
                childName = block_name[childKey]
                containerKey = instance_container.get(inst['instanceKey'], '')
                if containerKey not in block_name:
                    self.logError(
                        f"instance {inst['instance']} in file {inst['_context']}: variant "
                        f"'{variant}' of block '{childName}' sources parameter(s) "
                        f"{sorted(r['param'] for r in rows)} from a container parameter, so the "
                        f"instance must be contained in a block")
                    continue
                containerName = block_name[containerKey]
                containerParams = params_by_block.get(containerKey, set())
                ancestors = None
                for r in rows:
                    childParam = r['param']
                    wanted = r['containerParam']
                    childConst = param_source_key[(childKey, childParam)]
                    if wanted not in containerParams:
                        if ancestors is None:
                            # Blocks enclosing THIS instance's actual container,
                            # not ones enclosing the child block: the question is
                            # whether the parameter sits one level too far up
                            # from the container.
                            ancestors = ancestor_blocks(containerKey)
                        reachedPast = next(
                            (k for k in ancestors
                             if wanted in params_by_block.get(k, set())), '')
                        if reachedPast:
                            self.logError(
                                f"instance {inst['instance']} in file {inst['_context']}: variant "
                                f"'{variant}' of child block '{childName}' sources param "
                                f"'{childParam}' from container parameter '{wanted}', which the "
                                f"immediate container '{containerName}' does not declare; '{wanted}' "
                                f"is declared by block '{block_name[reachedPast]}', which encloses "
                                f"'{containerName}' rather than containing this instance directly. "
                                f"Parameter inheritance is single level: declare "
                                f"'{wanted}' on '{containerName}' as well, source it there from "
                                f"'{block_name[reachedPast]}', and source this parameter from "
                                f"'{containerName}'")
                        else:
                            self.logError(
                                f"instance {inst['instance']} in file {inst['_context']}: variant "
                                f"'{variant}' of child block '{childName}' sources param "
                                f"'{childParam}' (backed by constant '{childConst}') from container "
                                f"parameter '{wanted}', but container block '{containerName}' declares "
                                f"no such parameter; it declares {sorted(containerParams) or '[]'}")
                        continue
                    containerConst = param_source_key[(containerKey, wanted)]
                    childMax = self.flatData['constants'][childConst]['maxValue']
                    containerMax = self.flatData['constants'][containerConst]['maxValue']
                    if containerMax > childMax:
                        self.logError(
                            f"instance {inst['instance']} in file {inst['_context']}: variant "
                            f"'{variant}' of child block '{childName}' sources param "
                            f"'{childParam}' from container block '{containerName}' parameter "
                            f"'{wanted}', but the container parameter's backing constant "
                            f"'{containerConst}' allows values up to {containerMax} while the "
                            f"child parameter's backing constant '{childConst}' allows only "
                            f"{childMax}; the container can be bound to a value the child cannot "
                            f"accept")

        validate_inherit_container_params()
        validate_container_sourced_params()

        for block_row in block_rows:
            qualBlock = block_row['blockKey']
            blockName = block_row['block']
            is_reg_handler = bool(block_row['isRegHandler'])

            # For regHandler blocks, registers and memories live on the
            # parent block; mirror getBDRegistersMemories' parent lookup.
            register_block = qualBlock
            if is_reg_handler:
                for inst_key in instances_by_type.get(qualBlock, list()):
                    cont = instance_container.get(inst_key)
                    if cont:
                        register_block = cont
                        break

            qual_block_inst_set = set(instances_by_type.get(qualBlock, list()))
            contained_inst_set = set(instances_by_container.get(qualBlock, list()))

            contexts = list()
            is_parameterizable = False
            # Set when is_parameterizable came from a structure on the block's OWN
            # surface (own registers, memories, or own-port interfaces) rather than
            # one reached through a contained child at a frozen variant.
            own_surface_param = False

            def add_param_source(is_param, ctx, own_surface):
                nonlocal is_parameterizable, own_surface_param
                if not is_param:
                    return
                is_parameterizable = True
                if own_surface:
                    own_surface_param = True
                if ctx and ctx not in contexts:
                    contexts.append(ctx)

            def add_struct(struct_key, own_surface):
                if not struct_key:
                    return
                struct = structures[struct_key]
                add_param_source(bool(struct['isParameterizable']), struct['_context'] or '', own_surface)

            def add_type(type_key, own_surface):
                if not type_key:
                    return
                type_row = types[type_key]
                add_param_source(bool(type_row['isParameterizable']), type_row['_context'] or '', own_surface)

            def add_regmem(row, own_surface):
                add_struct(row['structureKey'], own_surface)
                add_struct(row['addressStructKey'], own_surface)
                add_param_source(bool(row['isParameterizable']), row['_context'] or '', own_surface)

            def add_interface(interface_key, own_surface):
                intf = interfaces[interface_key]
                if not intf['isParameterizable']:
                    return
                for struct_row in intf['structures'].values():
                    if struct_row['structureKind'] == 'types':
                        add_type(struct_row['structureKey'], own_surface)
                    else:
                        add_struct(struct_row['structureKey'], own_surface)

            # 1. Connections touching a port-owner instance of this block. The
            #    surface the block carries is the interface IT declares for that
            #    port; an end declaring no port of that name takes the
            #    connection's interface by top-down inference.
            for conn in connections:
                for end_row in conn['ends'].values():
                    if end_row['instanceKey'] not in qual_block_inst_set:
                        continue
                    declared_key = self._declaredPortInterfaceKey(block_row, end_row['portName'])
                    add_interface(declared_key or conn['interfaceKey'], own_surface=True)

            # 2. Connections contained in this block (connectDouble): these wire
            #    contained children to each other, so a parameterizable interface
            #    is reached through a child at a frozen variant, NOT the block's
            #    own surface (the valid transit/container case).
            for conn in connections:
                if not conn['isParameterizable']:
                    continue
                if not any(end_row['instanceKey'] in contained_inst_set
                           for end_row in conn['ends'].values()):
                    continue
                add_interface(conn['interfaceKey'], own_surface=False)
                if qualBlock in params_by_block:
                    continue
                if block_row['hasRtl']:
                    # The SystemVerilog package declares no parameterizable
                    # payload type; only a params: block declares one locally.
                    printError(
                        f"Block '{blockName}' (file {conn['_context']}) has "
                        f"hasRtl: true and no params:, but assembles channel "
                        f"'{conn['channel']}' on parameterizable interface "
                        f"'{interfaces[conn['interfaceKey']]['interface']}' "
                        f"between {conn['src']} and {conn['dst']}. Its "
                        f"SystemVerilog module cannot declare the payload type. "
                        f"Declare params: on '{blockName}', make the interface "
                        f"fixed-width, or set hasRtl: false."
                    )
                    exit(warningAndErrorReport())
                # With every end adapted, the channel can only carry this
                # container's own template parameter, which needs `params:`.
                if any(end_types_channel(conn, end_row)
                       for end_row in conn['ends'].values()):
                    continue
                printError(
                    f"Block '{blockName}' assembles channel '{conn['channel']}' "
                    f"on parameterizable interface "
                    f"'{interfaces[conn['interfaceKey']]['interface']}' between "
                    f"{conn['src']}.{conn['srcport']} and "
                    f"{conn['dst']}.{conn['dstport']} (file {conn['_context']}), "
                    f"but nothing supplies the Config that channel's payload is "
                    f"typed with: every end declares a different interface and is "
                    f"bridged by a generated adapter, and this block declares no "
                    f"params:. Add a params: declaration to this block so the "
                    f"channel resolves at the block's own Config, or declare one "
                    f"end's port on the connection's own interface so that end "
                    f"types the channel."
                )
                exit(warningAndErrorReport())

            # 3. Connection maps belonging to or terminating at this block: the
            #    map binds the block's own parent-facing port, so a
            #    parameterizable interface is on its own surface.
            for cm in connection_maps:
                if cm['blockKey'] == qualBlock and cm['isParameterizable']:
                    add_interface(cm['interfaceKey'], own_surface=True)
                if cm['instanceKey'] in qual_block_inst_set:
                    add_interface(child_port_interface(block_row, cm), own_surface=True)

            # 4. Registers owned by this block (or parent block when this is
            #    a regHandler).
            for reg in registers_by_block.get(register_block, list()):
                add_regmem(reg, own_surface=True)

            # 5. Memories owned by this block (or parent block when this is
            #    a regHandler).
            for mem in memories_by_block.get(register_block, list()):
                add_regmem(mem, own_surface=True)

            # 6. Memory connections touching this block (container or port).
            for mc in memory_connections:
                if mc['blockKey'] == qualBlock or mc['instanceKey'] in qual_block_inst_set:
                    if mc['isParameterizable']:
                        mem_row = memories_by_key[mc['memoryBlockKey']]
                        add_regmem(mem_row, own_surface=True)

            # 7. Register connections touching this block (container or port).
            for rc in register_connections:
                if rc['blockKey'] == register_block or rc['instanceKey'] in qual_block_inst_set:
                    if rc['isParameterizable']:
                        reg_row = registers_by_key[rc['registerBlockKey']]
                        add_regmem(reg_row, own_surface=True)

            # 8. A block that declares its own `params:` is leaf-parameterizable
            #    even when no structure on its surface is. config.py keys the
            #    per-variant `<block><Variant>Config` structs on this flag, and
            #    the primary context is where the backing constants are declared.
            has_own_params = qualBlock in params_by_block
            if has_own_params and not is_parameterizable:
                is_parameterizable = True
                own_param_context = own_params_context[qualBlock]
                if own_param_context not in contexts:
                    contexts.append(own_param_context)

            # A parameterizable structure on the block's own surface requires the
            # block to declare its own `params:` so it is a template<typename
            # Config> with a Config to instantiate the type with. Otherwise
            # classDecl.py emits a non-templated class naming Type<Config> with no
            # Config in scope.
            if own_surface_param and not has_own_params:
                printError(
                    f"Block '{blockName}' has a parameterizable structure on its "
                    f"own surface (its own register, memory, or own-port "
                    f"interface) but declares no params:. A non-templated block "
                    f"has no Config to instantiate a parameterizable type; add a "
                    f"params: declaration to make it a parameterizable (template) "
                    f"block, or use non-parameterizable structures on its surface."
                )
                exit(warningAndErrorReport())

            # contexts[0] is the config context: the YAML file owning the block's
            # parameterizable declarations. It differs from the block's own
            # _context when the block is declared in a file including the IP root.
            if is_parameterizable:
                config_context = contexts[0] if contexts else ''
                # Identity is the block's own owner, not the config context's,
                # so it does not depend on which params: file sorts first.
                owner_project = self.contextOwningProject[block_row['_context']]
                default_config = f'{qualifyModuleIdentity(blockName, owner_project)}DefaultConfig'
            else:
                config_context = ''
                default_config = ''

            # Later projectCreate stages read these off the dict, not SQL.
            block_row['configContext'] = config_context
            block_row['isParameterizable'] = is_parameterizable
            block_row['defaultConfig'] = default_config

            sql_param = 1 if is_parameterizable else 0
            g.cur.execute("UPDATE blocks SET isParameterizable = ?, "
                          "defaultConfig = ?, configContext = ? WHERE blockKey = ?",
                          (sql_param, default_config, config_context, qualBlock))


    def calcConfigModules(self):
        # One Config-module home per (declaringProject, childBlockKey): the
        # block's owner, plus each other project declaring a variant of it.
        blockByKey = {row['blockKey']: row for row in self.flatData['blocks'].values()}
        blocksWithParams = {row['blockKey'] for row in self.flatData['blocksparams'].values()}
        # Hosting registrar domain: the declaring project's assembler of the
        # child, or the child itself when that project assembles nothing.
        reachable = self.config.getConfig('REACHABLEINSTANCES')
        parentKeys = dict()
        for instanceKey, instRow in self.flatData['instances'].items():
            if instanceKey not in reachable:
                continue
            containerKey = instRow['containerKey']
            # The synthetic project-root container is not a block and owns no
            # registrar domain.
            if containerKey not in blockByKey:
                continue
            anchorKey = (self.contextOwningProject[blockByKey[containerKey]['_context']],
                         instRow['instanceTypeKey'])
            current = parentKeys.get(anchorKey)
            if current is None or containerKey < current:
                parentKeys[anchorKey] = containerKey

        def newEntry(childKey, declaringProject):
            # stub is the Config struct stem and the file stub. A block leading
            # with the declaring project drops the project from the stub and
            # from the C++ module name.
            childBlock = blockByKey[childKey]['block']
            stub = qualifyModuleIdentity(childBlock, declaringProject)
            moduleName = f'{sanitizeIdentifierToken(childBlock)}.config' \
                if leadsWithProject(childBlock, declaringProject) \
                else f'{sanitizeIdentifierToken(declaringProject)}.{sanitizeIdentifierToken(childBlock)}.config'
            layout = self.projectLayout[declaringProject]
            configDef = artifactPaths.configModuleFileDef(layout['fileMap'])
            parentKey = parentKeys.get((declaringProject, childKey), childKey)
            filePath = artifactPaths.expandNewModulePath(configDef, blockByKey[parentKey]['dir'],
                                                         childBlock, stub, layout, missingDirOk=True)
            baseName = os.path.basename(filePath) + "." + configDef['ext']['cppm']
            return {'stub': stub, 'moduleName': moduleName, 'baseName': baseName,
                    'parentKey': parentKey, 'variants': set(), 'containerSourcedVariants': set()}

        modules = dict()
        for blockKey in blocksWithParams:
            ownerProject = self.contextOwningProject[blockByKey[blockKey]['_context']]
            modules[(ownerProject, blockKey)] = newEntry(blockKey, ownerProject)
        for contextRows in self.data['parametersvariantsparams'].values():
            for row in contextRows.values():
                childKey = row['blockKey']
                key = (row['projectName'], childKey)
                if key not in modules:
                    modules[key] = newEntry(childKey, row['projectName'])
                modules[key]['variants'].add(row['variant'])
                if row['containerParam']:
                    modules[key]['containerSourcedVariants'].add(row['variant'])
        for entry in modules.values():
            entry['variants'] = sorted(entry['variants'])
            entry['vlVariants'] = sorted(
                set(entry['variants']) - entry.pop('containerSourcedVariants'))

        def describeDeclaration(key):
            declaringProject, childKey = key
            return (f"block '{blockByKey[childKey]['block']}' as declared by project "
                    f"'{declaringProject}'")
        remedy = "rename one block"
        rejectSharedName({key: entry['stub'] for key, entry in modules.items()},
                         "Config struct and file stem", "Config declarations",
                         describeDeclaration, remedy)
        rejectSharedName({key: entry['moduleName'] for key, entry in modules.items()},
                         "Config C++ module name", "Config declarations",
                         describeDeclaration, remedy)
        self.config.setConfig('CONFIGMODULES', modules, bin=True)

    def calcForeignConfigHeaders(self):
        # CONFIGMODULES entries declared by a project other than the block's owner;
        # the Verilated SV wrapper family scaffolds a standalone top for each.
        blockByKey = {row['blockKey']: row for row in self.flatData['blocks'].values()}
        blocksWithParams = {row['blockKey'] for row in self.flatData['blocksparams'].values()}
        paramConstantContexts = {row['_context'] for row in self.flatData['constants'].values()
                                 if row['isParameterizable'] and row['_context']}
        headers = dict()
        for (declaringProject, childKey), entry in self.config.getConfig('CONFIGMODULES').items():
            if not entry['variants']:
                continue
            if declaringProject == self.contextOwningProject[blockByKey[childKey]['_context']]:
                continue
            configContext = blockByKey[childKey]['configContext']
            if childKey not in blocksWithParams and configContext not in paramConstantContexts:
                continue
            headers[(declaringProject, childKey)] = entry
        self.config.setConfig('FOREIGNCONFIGHEADERS', headers, bin=True)

    def deriveParameterizedDeclSets(self):
        # Derive, per parameterizable block, the parameterizable constants,
        # types, and structures that can be declared local to that block's
        # module: those visible to the block whose backing-parameter closure is
        # satisfiable by the block's own params. Order local dependencies before
        # their users and persist the keys + order into the non-schema
        # blockParameterizedDecls table that getBlockData() reads.
        #
        # Declaration dependencies are recovered from parse-time facts: eval
        # symbol keys for eval-derived constants, type width*Key references, and
        # structure varType/subStruct/arraySizeKey references. Each declaration
        # carries the backing parameter constants required to keep it symbolic
        # plus any module-local declarations that must appear earlier in the
        # same block.
        #
        # Runs immediately after calcBlockConfigInfo() (which set
        # blocks.isParameterizable). All inputs are persisted.

        # All structural inputs are already in memory from parsing as flat
        # qualified-key indexes (self.flatData), so read them from there. Every
        # field used below - the *Key dependency edges and the parse-time
        # isParameterizable - is carried on these rows.
        types = self.flatData['types']
        structures = self.flatData['structures']

        # Backing constants are exactly the block-param sources: a constant whose
        # qualified key is consumed by some block param.
        backingKeys = {row['paramSourceKey'] for row in self.flatData['blocksparams'].values()}
        structVars = dict()
        for row in self.flatData['structuresvars'].values():
            structVars.setdefault(row['structureKey'], list()).append(row)

        constants = self.flatData['constants']
        evalConstSymbols = dict()
        evalConstUsesClog2 = dict()
        for (yamlFile, constName), node in self._evalNodes.items():
            constKey = constName + '/' + yamlFile
            evalConstSymbols[constKey] = evalExpr.symbolKeys(node)
            evalConstUsesClog2[constKey] = evalExpr.usesClog2(node)

        def emptyDeclDeps():
            return {'paramDeps': set(), 'localDeps': set()}

        constMemo = dict()
        typeMemo = dict()
        structMemo = dict()

        def mergeDeps(dst, src):
            dst['paramDeps'] |= src['paramDeps']
            dst['localDeps'] |= src['localDeps']

        def constantRefDeps(constKey, stack):
            deps = emptyDeclDeps()
            if not constKey:
                return deps
            constRow = constants.get(constKey)
            if constRow is None:
                return deps
            if constKey in backingKeys:
                deps['paramDeps'].add(constKey)
            elif constRow['isParameterizable'] and constRow['evalCanonical']:
                localDep = ('constant', constKey)
                deps['localDeps'].add(localDep)
                constDeps = constDeclDeps(constKey, stack)
                deps['paramDeps'] |= constDeps['paramDeps']
                deps['localDeps'] |= constDeps['localDeps']
            elif constRow['isParameterizable']:
                deps['paramDeps'].add(constKey)
            return deps

        def constDeclDeps(constKey, stack):
            cached = constMemo.get(constKey)
            if cached is not None:
                return cached
            if constKey in stack:
                printError(f"Generator bug in deriveParameterizedDeclSets: constant dependency cycle at '{constKey}'")
                exit(warningAndErrorReport())
            stack.add(constKey)
            deps = emptyDeclDeps()
            if constKey not in evalConstSymbols:
                printError(f"Generator bug in deriveParameterizedDeclSets: eval-derived constant '{constKey}' "
                           f"has no parse-time eval node")
                exit(warningAndErrorReport())
            for symKey in evalConstSymbols[constKey]:
                mergeDeps(deps, constantRefDeps(symKey, stack))
            stack.discard(constKey)
            constMemo[constKey] = deps
            return deps

        def typeInfo(typeKey):
            cached = typeMemo.get(typeKey)
            if cached is not None:
                return cached
            row = types[typeKey]
            deps = emptyDeclDeps()
            for key in (row['widthKey'], row['widthLog2Key'], row['widthLog2minus1Key']):
                mergeDeps(deps, constantRefDeps(key, set()))
            typeMemo[typeKey] = deps
            return deps

        def structInfo(structKey, stack):
            cached = structMemo.get(structKey)
            if cached is not None:
                return cached
            if structKey in stack:
                printError(f"Generator bug in deriveParameterizedDeclSets: structure dependency cycle at '{structKey}'")
                exit(warningAndErrorReport())
            stack.add(structKey)
            deps = emptyDeclDeps()
            for var in structVars.get(structKey, list()):
                if var['varTypeKey']:
                    typeDeps = typeInfo(var['varTypeKey'])
                    mergeDeps(deps, typeDeps)
                    if typeDeps['paramDeps'] or typeDeps['localDeps']:
                        deps['localDeps'].add(('type', var['varTypeKey']))
                if var['subStructKey']:
                    structDeps = structInfo(var['subStructKey'], stack)
                    mergeDeps(deps, structDeps)
                    if structDeps['paramDeps'] or structDeps['localDeps']:
                        deps['localDeps'].add(('structure', var['subStructKey']))
                mergeDeps(deps, constantRefDeps(var['arraySizeKey'], set()))
            stack.discard(structKey)
            structMemo[structKey] = deps
            return deps

        # Per-declaration dependency set. declInfo holds only declarations whose
        # closure finds parameter dependence: (declKind, declKey) -> deps/context.
        # The derived flag must agree with the parser's isParameterizable; a
        # disagreement is a generator bug.
        def checkAgreement(kind, key, stored, deps):
            flagged = bool(deps['paramDeps']) or bool(deps['localDeps'])
            if flagged != bool(stored):
                printError(f"Generator bug in deriveParameterizedDeclSets: {kind} '{key}' has "
                           f"isParameterizable={bool(stored)} but the derived parameter "
                           f"dependency disagrees (paramDeps={sorted(deps['paramDeps'])}, "
                           f"localDeps={sorted(deps['localDeps'])})")
                exit(warningAndErrorReport())
            return flagged

        declInfo = dict()
        for constKey, row in self.flatData['constants'].items():
            if not row['isParameterizable'] or not row['evalCanonical'] or constKey in backingKeys:
                continue
            deps = constDeclDeps(constKey, set())
            declInfo[('constant', constKey)] = {
                'declKind': 'constant',
                'declKey': constKey,
                'context': row['_context'],
                'usesClog2': evalConstUsesClog2[constKey],
                'paramDeps': deps['paramDeps'],
                'localDeps': deps['localDeps'],
            }
        typeParamDeps = dict()
        for typeKey, row in types.items():
            deps = typeInfo(typeKey)
            typeParamDeps[typeKey] = sorted(deps['paramDeps'])
            if checkAgreement('type', typeKey, row['isParameterizable'], deps):
                declInfo[('type', typeKey)] = {
                    'declKind': 'type',
                    'declKey': typeKey,
                    'context': row['_context'],
                    'paramDeps': deps['paramDeps'],
                    'localDeps': deps['localDeps'],
                }
        structureParamDeps = dict()
        for structKey, row in structures.items():
            deps = structInfo(structKey, set())
            structureParamDeps[structKey] = sorted(deps['paramDeps'])
            if checkAgreement('structure', structKey, row['isParameterizable'], deps):
                declInfo[('structure', structKey)] = {
                    'declKind': 'structure',
                    'declKey': structKey,
                    'context': row['_context'],
                    'paramDeps': deps['paramDeps'],
                    'localDeps': deps['localDeps'],
                }
        # Persisted per structure/type for projectOpen._sampleConfigConstants
        # and paramTemplateArgs.
        self.config.setConfig('STRUCTUREPARAMDEPS', structureParamDeps, bin=True)
        self.config.setConfig('TYPEPARAMDEPS', typeParamDeps, bin=True)

        # Per-block selection. A declaration can be emitted only when it is
        # visible from the block and its full backing-parameter closure is
        # supplied by that block's params; any local declaration dependencies are
        # recursively selected first.
        blockParams = dict()
        for row in self.flatData['blocksparams'].values():
            blockParams.setdefault(row['blockKey'], set()).add(row['paramSourceKey'])
        # blocks.isParameterizable is computed by calcBlockConfigInfo(), which
        # also mirrors it back onto the in-memory block rows, so read it from
        # there rather than re-querying the DB.
        blockIsParameterizable = {block['blockKey']: bool(block['isParameterizable'])
                                  for block in self.flatData['blocks'].values()}

        # Validate parameterized-interface connection endpoints while the
        # per-declaration paramSet is still in memory, so it need not be persisted.
        self._validateParameterizedConnectionEndpoints(declInfo, blockParams, blockIsParameterizable)

        rows = list()
        for block in self.flatData['blocks'].values():
            blockKey = block['blockKey']
            if not blockIsParameterizable[blockKey]:
                continue
            params = blockParams.get(blockKey, set())
            visible = self.yamlContext.get(block['_context'], OrderedDict())
            selected = OrderedDict()

            def selectDecl(declId, visiting):
                info = declInfo[declId]
                if declId in selected:
                    return True
                if info['context'] not in visible:
                    return False
                if not info['paramDeps'] <= params:
                    return False
                if declId in visiting:
                    printError(f"Generator bug in deriveParameterizedDeclSets: declaration dependency cycle at '{declId}'")
                    exit(warningAndErrorReport())
                visiting.add(declId)
                for depId in sorted(info['localDeps']):
                    if depId not in declInfo:
                        return False
                    if not selectDecl(depId, visiting):
                        return False
                visiting.discard(declId)
                selected[declId] = info
                return True

            for declId in declInfo:
                selectDecl(declId, set())
            for orderIndex, info in enumerate(selected.values()):
                usesClog2 = info['usesClog2'] if info['declKind'] == 'constant' else False
                rows.append((blockKey, info['declKind'], info['declKey'], orderIndex, usesClog2))

        # Explicit non-schema table: create, then bulk insert. Building the row
        # list in memory and inserting via a single executemany keeps creation
        # cheap. projectOpen._loadDerivedTables() reads the whole table in one
        # scan; no index.
        g.cur.execute("DROP TABLE IF EXISTS blockParameterizedDecls")
        g.cur.execute("CREATE TABLE blockParameterizedDecls "
                      "(blockKey TEXT, declKind TEXT, declKey TEXT, orderIndex INTEGER, usesClog2 INTEGER)")
        g.cur.executemany("INSERT INTO blockParameterizedDecls "
                          "(blockKey, declKind, declKey, orderIndex, usesClog2) VALUES (?, ?, ?, ?, ?)", rows)

    def resolveProjectScopedName(self, section, projectName, name):
        """The row a project-scoped name denotes inside one project.

        The project's own row of that name when it declares one, otherwise the row
        it flags default. This is the name-else-default boundary rule in one place:
        a clock or reset reaching a project from outside is respelled in that
        project's own declarations, so nothing downstream can name a domain the
        project does not declare. Total for every project: the pre-pass injects the
        sections a project does not declare and rejects a contributed section
        without a default.
        """
        rows = self.data[section][projectName]
        if name in rows:
            return rows[name]
        return next(row for row in rows.values() if row['default'])

    def _persistClockTree(self, tree):
        """Persist the clockTree's five tables: blockClocksResets,
        instanceClockResetBinds, memoryClocks, portDomains, containerLocalNets.
        The derivation and the checks live in clockTree.py; this is the SQL
        boundary that module never crosses (it does not touch g.cur).
        """
        (blockClocksResetsRows, instanceClockResetBindsRows,
        memoryClocksRows, portDomainsRows, containerLocalNetsRows) = tree.rows()

        # Explicit non-schema tables, in the manner of blockParameterizedDecls:
        # create, then bulk insert. projectOpen._loadDerivedTables() reads
        # the whole table in one scan; no index.
        g.cur.execute("DROP TABLE IF EXISTS blockClocksResets")
        g.cur.execute("CREATE TABLE blockClocksResets "
                      "(blockKey TEXT, kind TEXT, itemKey TEXT, orderIndex INTEGER, "
                      "desc TEXT, direction TEXT, isDefault INTEGER, period INTEGER, "
                      "timeUnit TEXT, clock TEXT, async INTEGER, selectedReset TEXT, "
                      "registerClock TEXT, registerReset TEXT, "
                      "busClockPort TEXT, busResetPort TEXT, releaseCycles INTEGER, "
                      "registerBusPort TEXT)")
        g.cur.executemany("INSERT INTO blockClocksResets (blockKey, kind, itemKey, "
                          "orderIndex, desc, direction, isDefault, period, timeUnit, "
                          "clock, async, selectedReset, registerClock, registerReset, "
                          "busClockPort, busResetPort, releaseCycles, registerBusPort) "
                          "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", blockClocksResetsRows)

        g.cur.execute("DROP TABLE IF EXISTS instanceClockResetBinds")
        g.cur.execute("CREATE TABLE instanceClockResetBinds "
                      "(instanceKey TEXT, childPort TEXT, parentSignal TEXT, "
                      "orderIndex INTEGER)")
        g.cur.executemany("INSERT INTO instanceClockResetBinds "
                          "(instanceKey, childPort, parentSignal, orderIndex) "
                          "VALUES (?, ?, ?, ?)", instanceClockResetBindsRows)

        g.cur.execute("DROP TABLE IF EXISTS memoryClocks")
        g.cur.execute("CREATE TABLE memoryClocks (memoryBlockKey TEXT, clock TEXT)")
        g.cur.executemany("INSERT INTO memoryClocks (memoryBlockKey, clock) "
                          "VALUES (?, ?)", memoryClocksRows)

        g.cur.execute("DROP TABLE IF EXISTS portDomains")
        g.cur.execute("CREATE TABLE portDomains (blockKey TEXT, portName TEXT, "
                      "domainClock TEXT, orderIndex INTEGER)")
        g.cur.executemany("INSERT INTO portDomains (blockKey, portName, domainClock, orderIndex) "
                          "VALUES (?, ?, ?, ?)", portDomainsRows)

        # containerLocalNets: one row per local net inside a container - a
        # clock or reset a child
        # instance's output binding drives under a name the container does
        # not itself declare. getBDLocalNets reads this back for
        # the container's own wire declarations.
        g.cur.execute("DROP TABLE IF EXISTS containerLocalNets")
        g.cur.execute("CREATE TABLE containerLocalNets "
                      "(blockKey TEXT, netName TEXT, orderIndex INTEGER)")
        g.cur.executemany("INSERT INTO containerLocalNets "
                          "(blockKey, netName, orderIndex) "
                          "VALUES (?, ?, ?)", containerLocalNetsRows)

    def _validateParameterizedConnectionEndpoints(self, declInfo, blockParams, blockIsParameterizable):
        # A parameterized interface implies both connected endpoints are
        # parameterized. SV sizes a parameterized payload from the owning module's
        # parameters, so an endpoint block that does not itself declare a required
        # backing parameter cannot declare the payload type - the parameter would
        # have to come from a level the block does not own. For every
        # parameterizable connection or connectionMap, each endpoint instance's
        # block must supply the union of backing parameters of the interface's
        # parameterizable payload structures; a shortfall is a fatal error.
        #
        # Scoped to endpoints that reach the connection's OWN interface: an
        # endpoint declaring a different one is bridged by an adapter and sizes
        # its payload from its own interface's parameters instead.
        blocks = self.flatData['blocks']
        interfaces = self.flatData['interfaces']
        # The flat index of a [flat] section is keyed by its qualified storage
        # key, so constants are already keyed by constantKey.
        constants = self.flatData['constants']

        def checkEndpoint(intf, needed, instRow, portName, whereWords):
            blockKey = instRow['instanceTypeKey']
            childIfaceKey = self._declaredPortInterfaceKey(blocks[blockKey], portName)
            if childIfaceKey and childIfaceKey != intf['interfaceKey']:
                return False
            declared = blockParams.get(blockKey, set())
            missing = needed - declared
            if not missing:
                return False
            # Parameter identity is the declaring file, so name the file on
            # both sides: the required parameter's, and - when the block
            # declares parameters of the same bare name from somewhere else
            # - those, which are the actual disagreement.
            missingNames = ', '.join(
                f"{constants[key]['constant']} (declared in {constants[key]['_context']})"
                for key in sorted(missing))
            missingBareNames = {constants[key]['constant'] for key in missing}
            sameNamed = sorted(
                f"{constants[key]['constant']} (declared in {constants[key]['_context']})"
                for key in declared if constants[key]['constant'] in missingBareNames)
            reason = ('is not parameterized' if not blockIsParameterizable[blockKey]
                      else 'does not declare the required parameter(s)')
            sameNamedNote = (
                f" The block declares same-named parameter(s) from other file(s): "
                f"{', '.join(sameNamed)}; a parameter is identified by the file that "
                f"declares it, so those are different parameters." if sameNamed else '')
            printError(f"Parameterized interface '{intf['interface']}' (declared in "
                       f"{intf['_context']}) {whereWords}, which "
                       f"{reason}: missing {missingNames}. A block reached through a "
                       f"parameterized interface must itself carry the backing "
                       f"parameter(s) so the payload is sized in its own module "
                       f"scope.{sameNamedNote}")
            return True

        errors = False
        for conn in self.flatData['connections'].values():
            if not conn['isParameterizable']:
                continue
            intf = interfaces[conn['interfaceKey']]
            needed = set()
            for structRow in intf['structures'].values():
                declKind = 'type' if structRow['structureKind'] == 'types' else 'structure'
                info = declInfo.get((declKind, structRow['structureKey']))
                if info is not None:
                    needed |= info['paramDeps']
            if not needed:
                continue
            for end in conn['ends'].values():
                whereWords = (f"on the connection '{conn['src']}' -> '{conn['dst']}' connects "
                              f"endpoint instance '{end['instance']}' (block '{end['instanceType']}')")
                if checkEndpoint(intf, needed, end, end['portName'], whereWords):
                    errors = True

        instances = self.flatData['instances']
        for cmKey, cm in self.flatData['connectionMaps'].items():
            if not cm['isParameterizable']:
                continue
            intf = interfaces[cm['interfaceKey']]
            needed = set()
            for structRow in intf['structures'].values():
                declKind = 'type' if structRow['structureKind'] == 'types' else 'structure'
                info = declInfo.get((declKind, structRow['structureKey']))
                if info is not None:
                    needed |= info['paramDeps']
            if not needed:
                continue
            instRow = instances[cm['instanceKey']]
            whereWords = (f"on connectionMap '{cmKey}' in block '{cm['block']}' connects "
                          f"instance '{instRow['instance']}' (block '{instRow['instanceType']}')")
            if checkEndpoint(intf, needed, instRow, cm['instancePortName'], whereWords):
                errors = True
        if errors:
            exit(warningAndErrorReport())

    def validateAddressGroupEnumIdentity(self):
        """Reject two address groups whose generated firmware enum identity
        collides.

        Each group emits `enum <varType>` with `<enumPrefix>`-prefixed members
        holding its address IDs. Group NAMES are project-qualified, so two
        independently authored projects may each declare a group 'top'; their
        emitted enum identity is not qualified, and firmware reads every
        context's names unqualified through fw_ns, so two groups sharing a
        varType or enumPrefix make the enum or its members ambiguous wherever
        firmware names them. Checked build-wide so the collision is reported
        once at database time rather than at each firmware use site.
        """
        for fieldName, description in (('varType', 'enum type name'),
                                       ('enumPrefix', 'enum member prefix')):
            seen = dict()
            for groupKey, groupRow in self.counterGroupControl.get('AddressGroups', {}).items():
                value = groupRow[fieldName]
                if value in seen:
                    (priorKey, priorRow) = seen[value]
                    printError(
                        f"addressBlock: {description} {fieldName}: '{value}' is used by "
                        f"two address groups: '{addressGroupLabel(priorKey)}' "
                        f"(block '{priorRow['_declaringBlock']}' in "
                        f"{priorRow['_declaringFile']}) and "
                        f"'{addressGroupLabel(groupKey)}' "
                        f"(block '{groupRow['_declaringBlock']}' in "
                        f"{groupRow['_declaringFile']}). Every group emits its address "
                        f"enum into one flat firmware namespace shared by all contexts, "
                        f"so a shared {fieldName}: redefines the enum or binds the same "
                        f"enumerator to a different address ID. Give one group a "
                        f"distinct {fieldName}:.")
                    exit(warningAndErrorReport())
                seen[value] = (groupKey, groupRow)

    def validateVariantDeclarationUniqueness(self):
        """Reject one block variant declared by more than one file of a project.

        Build-wide rather than per-include-closure: which of the two
        declarations survives follows parse order, which differs between a
        standalone and a composed build, so a scoped check would accept in one
        and reject in the other.
        """
        seen = dict()
        for context, variantRows in self.data['parametersvariants'].items():
            projectName = self.contextOwningProject[context]
            for row in variantRows.values():
                # blockKey, not the bare name: two projects may each declare a
                # differently-authored block of the same name.
                identity = (row['blockKey'], row['variant'], projectName)
                if identity in seen:
                    printError(
                        f"Variant '{row['variant']}' of block '{row['block']}' is declared "
                        f"twice in project '{projectName}': in {seen[identity]} and in "
                        f"{context}. A variant is identified by (block, variant, project), so "
                        f"the two declarations resolve to one Config and the later silently "
                        f"replaces the earlier's parameter bindings. Declare the variant once, "
                        f"or give one of them a distinct name.")
                    exit(warningAndErrorReport())
                seen[identity] = context

    def validateBlockParamScopeUniqueness(self):
        """A params: name visible through more than one declaration is rejected;
        the include chain would otherwise pick the first match silently. Runs
        after processYamls(), once every included file is parsed."""
        for context, paramRows in self.data['blocksparams'].items():
            for row in paramRows.values():
                declaringFiles = [q for q in self.yamlContext[context]
                                  if row['param'] in self.data['constants'].get(q, {})]
                if len(declaringFiles) > 1:
                    line = row['lc'].line + 1 if row.get('lc') else '?'
                    self.logError(
                        f"In {context}:{line}: block '{row['block']}' param "
                        f"'{row['param']}' has more than one visible declaration; "
                        f"declared in {', '.join(declaringFiles)}")

    def resolveInstanceVariantDeclarers(self):
        """Each labelled instance's variant needs exactly one visible declaration
        in its own file's include scope; zero or several is an error naming the
        files. Persisted as INSTANCEVARIANTDECLARERS for projectOpen."""
        def declaresLabel(rows, blockKey, variant):
            return any(row['blockKey'] == blockKey and row['variant'] == variant
                       for row in rows.values())

        blocksWithParams = {row['blockKey'] for row in self.flatData['blocksparams'].values()}
        declarers = dict()
        for instanceKey, inst in self.flatData['instances'].items():
            if not inst['variant'] or inst['inheritContainerParam']:
                continue
            blockKey = inst['instanceTypeKey']
            context = inst['_context']
            variant = inst['variant']
            declaringFiles = [q for q in self.yamlContext[context]
                              if declaresLabel(self.data['parametersvariants'].get(q, {}),
                                               blockKey, variant)]
            blockRow = self.flatData['blocks'][blockKey]
            projectName = self.contextOwningProject[blockRow['_context']]
            line = inst['lc'].line + 1 if inst.get('lc') else '?'
            if len(declaringFiles) == 1:
                declarers[instanceKey] = self.contextOwningProject[declaringFiles[0]]
                continue
            if len(declaringFiles) > 1:
                self.logError(
                    f"In {context}:{line}: instance '{inst['instance']}' of block "
                    f"'{blockRow['block']}' (project '{projectName}') names variant "
                    f"'{variant}', which has more than one visible declaration: "
                    f"{', '.join(declaringFiles)}")
                continue
            outOfScope = [q for q, rows in self.data['parametersvariants'].items()
                         if declaresLabel(rows, blockKey, variant)]
            if outOfScope:
                self.logError(
                    f"In {context}:{line}: instance '{inst['instance']}' of block "
                    f"'{blockRow['block']}' (project '{projectName}') names variant "
                    f"'{variant}', which no file visible from {context} declares; it "
                    f"is declared in {', '.join(sorted(outOfScope))}, outside this "
                    f"instance's scope. Declare it in {context} or in a file it "
                    f"includes.")
            elif blockKey not in blocksWithParams:
                self.logError(
                    f"In {context}:{line}: instance '{inst['instance']}' of block "
                    f"'{blockRow['block']}' (project '{projectName}') names variant "
                    f"'{variant}', but block '{blockRow['block']}' declares no "
                    f"params:, so no file could ever declare a variant of it.")
            else:
                self.logError(
                    f"In {context}:{line}: instance '{inst['instance']}' of block "
                    f"'{blockRow['block']}' (project '{projectName}') names variant "
                    f"'{variant}', which no file declares. Declare it in {context} "
                    f"or in a file it includes.")
        self.config.setConfig('INSTANCEVARIANTDECLARERS', declarers, bin=True)

    def generateAddressEnums(self):
        self.yamlContext['_global'] = {key: None for key in self.yamlContext}
        # calculate all the enums and types
        typesEnum = dict()
        for groupKey in self.counterGroupControl.get('AddressGroups', []):
            # create a dictionary of all the enums and types for this group.
            # The description carries the authored group name: the emitted type is
            # identified by its varType, which stays exactly as authored.
            typesEnum[groupKey] = {'desc': f'Generated type for addressing {groupKey[1]} instances',   'enum': list()}
        for context in self.data['instances']:
            for instance, instData in self.data['instances'][context].items():
                if instData['addressGroup'] is not None:
                    # this block needs an address space, in the group its own
                    # project declares
                    groupKey = (self.contextOwningProject[instData['_context']],
                                instData['addressGroup'])
                    control = self.counterGroupControl['AddressGroups'][groupKey]
                    typesEnum[groupKey]['enum'].append( { 'enumName': control['enumPrefix'] + instance.upper(), 'desc': instance + ' instance address', 'value': instData['addressID']} )
        #convert the dictionary keys from group to the varType from the addressControl
        for groupKey in typesEnum:
            dataToAdd = {'types': dict()}
            if len(typesEnum[groupKey]['enum']) > 0:
                # varTypeContext scopes varType resolution to the router block's
                # own YAML file; _post_registerAddressBlock always records it.
                control = self.counterGroupControl['AddressGroups'][groupKey]
                context = control['varTypeContext']
                if context not in self.yamlContext:
                    printError(f"addressBlock: group {addressGroupLabel(groupKey)} resolved "
                               f"varTypeContext:{context} which is not a valid context")
                    exit(warningAndErrorReport())
                dataToAdd['types'][control['varType']] = typesEnum[groupKey].copy()
                self.processSingleFile(context, sections=dataToAdd)

        # add to the table

        del self.yamlContext['_global']
        # Phase complete; see processYamls() for the rationale.
        self._parserResolver = None

    def contextFileEmitted(self, fileDef, context):
        # A smartInclude context file exists only when its context has content.
        return not (fileDef['cond']['smartInclude'] and not self.includeValid[context]['valid'])

    def saveIncludeFiles(self):
        if 'fileGeneration' in self.proj:
            if 'fileMap' in self.proj['fileGeneration']:
                self.config.setConfig('FILEMAP', self.proj['fileGeneration']['fileMap'])

        includeFiles = dict()
        for include, includeData in self.includeValid.items():
            includeName = self.includeName[include]
            # The project that owns this context (its defining file) names and
            # places its files. include is the context's file key, keyed
            # identically to contextOwningProject.
            layout = self.projectLayout[self.contextOwningProject[include]]
            for fileType, fileData in layout['fileMap'].items():
                if fileData.get('mode', 'block') != 'context':
                    continue
                if self.contextFileEmitted(fileData, include):
                    fileName = artifactPaths.expandNewModulePath(fileData, includeData['dir'], includeName, includeName, layout, missingDirOk=True)
                    # Sibling header basename, derived from this file type's own
                    # ext map (filespec). A source artifact #includes its paired
                    # header by this name, so templates never reconstruct the
                    # header from the source filename.
                    siblingHeaderName = None
                    if 'hdr' in fileData['ext']:
                        siblingHeaderName = os.path.basename(fileName + "." + fileData['ext']['hdr'])
                    for ext in fileData['ext']:
                        fileNameExt = fileName + "." + fileData['ext'][ext]
                        baseName = os.path.basename(fileNameExt)
                        expandedType = fileType + "_" + ext
                        if not (os.path.exists(fileNameExt)):
                            printWarning(f"File {fileNameExt} does not exist. run arch2code.py with --newmodule option")
                        entry = {'baseName': baseName, 'fileName': fileNameExt, 'stem': fileName}
                        if ext == 'src' and siblingHeaderName is not None:
                            entry['siblingHeaderName'] = siblingHeaderName
                        includeFiles.setdefault(expandedType, {})[include] = entry

        self.config.setConfig('INCLUDEFILES', includeFiles)

    _PROJECT_ADDRESS_GROUP_FIELDS = {'varType': None, 'enumPrefix': None}
    _PROJECT_ADDRESS_OBJECT_FIELDS = {'alignment': None,
                                      'sizeRoundUpPowerOf2': None,
                                      'sortDescending': None}

    def _gateYamlFormat(self):
        """Stop the build unless the project is migrated to the current YAML
        authoring format.

        The sentinel is a single top-level `yamlFormat:` field in the user
        project.yaml. Its absence marks a pre-migration (legacy) project. The
        legacy addressControl loader and Python-syntax eval acceptance are
        already removed, so an un-migrated project must be stopped here, before
        any address or eval processing, with an actionable remediation command
        rather than failing obscurely downstream.
        """
        yamlFormat = self.proj.get('yamlFormat')
        if yamlFormat == CURRENT_YAML_FORMAT:
            return
        if yamlFormat is None:
            printError(
                f"Project '{self.projFile}' is not migrated to yamlFormat: "
                f"{CURRENT_YAML_FORMAT}.\n"
                f"       Run the migration, then rebuild:\n\n"
                f"           make migrate\n"
                f"           make clean && make gen\n"
            )
        else:
            printError(
                f"Project '{self.projFile}' declares yamlFormat: {yamlFormat}, "
                f"but this generator expects yamlFormat: {CURRENT_YAML_FORMAT}. "
                f"Update the project to the current authoring format."
            )
        exit(warningAndErrorReport())

    def loadProjectAddressPolicy(self):
        """Normalize project.yaml instanceGroups:/addressObjects: into the
        in-memory counter state.

        project.yaml is the sole source for these sections; the counter state
        they populate is what the address allocator and the firmware-header
        generator consume. self.addressControl is additionally persisted as the
        ADDRESS_CONFIG blob, which nothing reads back.
        """
        projInstanceGroups = self.proj.get('instanceGroups')
        projAddressObjects = self.proj.get('addressObjects')
        if projInstanceGroups is None and projAddressObjects is None:
            return

        addressConfig = (self.addressControl
                         if isinstance(self.addressControl, dict)
                         else OrderedDict())

        if projInstanceGroups is not None:
            self._mergeProjectAddressGroupSection(
                'InstanceGroups', projInstanceGroups,
                self._PROJECT_ADDRESS_GROUP_FIELDS,
                addressConfig,
            )

        if projAddressObjects is not None:
            self._mergeProjectAddressObjectSection(
                'AddressObjects', projAddressObjects,
                self._PROJECT_ADDRESS_OBJECT_FIELDS,
                addressConfig,
            )

        self.addressControl = addressConfig

    def _validateProjectAddressRows(self, sectionLabel, rows, allowedFields,
                                    rowKindLabel):
        """Reject rows that are not mappings or carry unknown fields."""
        ok = True
        if not isinstance(rows, dict):
            self.logError(
                f"In {self.projFile}, section '{sectionLabel}:' must be "
                f"a mapping of {rowKindLabel} -> "
                f"{sorted(allowedFields)}."
            )
            return False
        for name, settings in rows.items():
            if not isinstance(settings, dict):
                self.logError(
                    f"In {self.projFile}, {sectionLabel} {rowKindLabel} "
                    f"'{name}' must be a mapping of "
                    f"{sorted(allowedFields)}."
                )
                ok = False
                continue
            for setting in settings:
                if setting not in allowedFields:
                    self.logError(
                        f"In {self.diagnosticLocation(self.projFile, settings.lc)}, {sectionLabel} "
                        f"{rowKindLabel} '{name}' has unknown parameter "
                        f"'{setting}'. Allowed: {sorted(allowedFields)}"
                    )
                    ok = False
        return ok

    def _mergeProjectAddressGroupSection(self, sectionKey, projRows,
                                         allowedFields, addressConfig):
        """Normalize a project.yaml 'group'-shaped section (today only
        instanceGroups:) into the counter state and the self.addressControl
        entry."""
        if not self._validateProjectAddressRows(
                'instanceGroups', projRows, allowedFields, 'group'):
            return

        addressConfig[sectionKey] = projRows
        self.counterGroup[sectionKey] = OrderedDict()
        self.counterGroupControl[sectionKey] = OrderedDict()
        self.counterData[sectionKey] = OrderedDict()
        for group, settings in projRows.items():
            self.counterGroup[sectionKey][group] = 0
            self.counterGroupControl[sectionKey][group] = settings
            self.counterData[sectionKey][group] = OrderedDict()

    def _mergeProjectAddressObjectSection(self, sectionKey, projRows,
                                          allowedFields, addressConfig):
        """Normalize project.yaml addressObjects: into the AddressObjects
        self.addressControl entry and in-memory state."""
        if not self._validateProjectAddressRows(
                'addressObjects', projRows, allowedFields, 'object'):
            return
        # The register bus decodes 32-bit words. An alignment that is a
        # multiple of 4 starts every register on a word, since each register
        # takes whole alignment units.
        registers = projRows.get('registers')
        if registers is not None and 'alignment' in registers:
            alignment = registers['alignment']
            if isinstance(alignment, str):
                alignment = convert_value(alignment)
            if isinstance(alignment, bool) or not isinstance(alignment, int) or alignment <= 0 \
                    or alignment % 4:
                self.logError(
                    f"In {self.diagnosticLocation(self.projFile, registers.lc)}, addressObjects "
                    f"registers sets alignment: {alignment!r}. Registers are placed on 32-bit "
                    f"register-bus words, so the register alignment must be an integer that is a "
                    f"multiple of 4. Set alignment: 4, 8 or another multiple of 4, or remove it "
                    f"for the default of 4.")

        addressConfig[sectionKey] = projRows
        self.addressObjects = projRows

    def validateDeclaredPorts(self, blocks_flat, instances_flat, interfaces_flat,
                              connections_flat, connection_maps_flat,
                              memory_connections_flat, register_connections_flat,
                              memories_flat, registers_flat):
        # Keep this create-time so bad YAML fails while building the DB, not
        # later when a generator happens to request a block view.
        instances_by_type = dict()
        for instKey, instRow in instances_flat.items():
            instances_by_type.setdefault(
                instRow['instanceTypeKey'], set()).add(instKey)

        def _addInferred(inferred, portName, sourceType, row, interfaceKey='',
                         direction=''):
            if not portName:
                return
            interfaceName = None
            if interfaceKey != '':
                interfaceName = interfaces_flat[interfaceKey]['interface']
            inferred.setdefault(portName, {
                'sourceType': sourceType,
                'interface': interfaceName,
                'interfaceKey': interfaceKey,
                'direction': direction,
                '_context': row['_context'],
            })

        regMapBlock = {'rw': 'dst', 'ro': 'src', 'ext': 'dst', 'memory': 'dst'}
        projectName = self.config.getConfig('PROJECTNAME')
        repeated = dict()

        for blockKey, blockRow in blocks_flat.items():
            if 'ports' not in blockRow:
                if blockRow['ownsPorts']:
                    self.logError(
                        f"In {self.diagnosticLocation(blockRow['_context'], blockRow.get('lc'))}, "
                        f"block '{blockRow['block']}' sets ownsPorts: true but declares "
                        f"no ports:. ownsPorts keeps a ports: list that repeats the "
                        f"connections, so it means nothing without one. Remove "
                        f"ownsPorts, or declare the block's ports.")
                continue
            declared = blockRow['ports']

            inferred = dict()
            qual_block_instances = instances_by_type.get(blockKey, set())

            # An exported/library block — declared with explicit ports: but never
            # instantiated in its owning project (e.g. a reusable block a
            # definitions-only project exports for other projects to instantiate) —
            # has its declared ports produced at the consumer's instantiation site,
            # not here. Every reconciliation below validates declared ports against
            # bindings inferred locally (all filtered by qual_block_instances), which
            # are empty for an uninstantiated block. Scope this validation to blocks
            # instantiated in this project; an unproduced declared port on an
            # uninstantiated block is not an error.
            if not qual_block_instances:
                continue

            for _connKey, conn in connections_flat.items():
                interfaceKey = conn['interfaceKey']
                for endRow in conn['ends'].values():
                    if endRow['instanceKey'] in qual_block_instances:
                        _addInferred(
                            inferred,
                            endRow['portName'],
                            'connections',
                            conn,
                            interfaceKey,
                            endRow['direction'],
                        )

            for _cmKey, connMap in connection_maps_flat.items():
                if connMap['instanceKey'] in qual_block_instances:
                    _addInferred(
                        inferred,
                        connMap['instancePortName'],
                        'connectionMaps',
                        connMap,
                        connMap['interfaceKey'],
                        connMap['direction'],
                    )
                # A connectionMap also declares a parent-boundary port on
                # `block:`. When the block currently being validated is
                # the parent of this connectionMap, the connectionMap
                # contributes the boundary port name to inferred.
                if connMap['blockKey'] == blockKey:
                    _addInferred(
                        inferred,
                        connMap['portName'],
                        'connectionMaps',
                        connMap,
                        connMap['interfaceKey'],
                        connMap['direction'],
                    )

            for _memConnKey, memConn in memory_connections_flat.items():
                if memConn['instanceKey'] not in qual_block_instances:
                    continue
                _addInferred(
                    inferred,
                    memConn['memory'],
                    'memories',
                    memConn,
                    '',
                    'src',
                )

            for _regConnKey, regConn in register_connections_flat.items():
                if regConn['instanceKey'] not in qual_block_instances:
                    continue
                regInfo = registers_flat[regConn['registerBlockKey']]
                regType = regInfo['regType']
                _addInferred(
                    inferred,
                    regConn['register'],
                    'registers',
                    regConn,
                    '',
                    regMapBlock[regType],
                )

            block = blockRow['block']
            declaringContext = blockRow['_context']

            for portName, portRow in declared.items():
                portContext = portRow['_context']
                if portName not in inferred:
                    printError(
                        f"Block {block} declares port '{portName}' in ports: "
                        f"(file {portContext}) but no connection, connectionMap, "
                        f"register, or memory entry produces port '{portName}'.")
                    exit(warningAndErrorReport())

                portEntry = inferred[portName]
                declaredIfName = portRow['interface']
                inferredIfName = portEntry['interface']
                if (declaredIfName != inferredIfName
                        and portEntry['sourceType'] not in (
                            'connections', 'connectionMaps')):
                    printError(
                        f"Block {block} port '{portName}' declares interface "
                        f"'{declaredIfName}' in ports: (file {portContext}) but is "
                        f"bound by {portEntry['sourceType']} (file "
                        f"{portEntry['_context']}), which does not provide a "
                        f"connection interface for cross-interface validation.")
                    exit(warningAndErrorReport())

                declaredDir = portRow['direction']
                inferredDir = portEntry['direction']
                if declaredDir and inferredDir and declaredDir != inferredDir:
                    printError(
                        f"Block {block} port '{portName}' declares direction "
                        f"'{declaredDir}' in ports: (file {portContext}) but is "
                        f"bound with direction '{inferredDir}' by "
                        f"{portEntry['sourceType']} (file "
                        f"{portEntry['_context']}).")
                    exit(warningAndErrorReport())

            # Completeness covers the interface ports a block owns. Register-bus
            # ports, connectionMap boundary ports, and register or memory
            # connections carry no interface a ports: row can name.
            registerPortNames = set(blockRow.get('registerPorts', dict()).keys())
            connectionMapPortNames = set()
            for _cmKey, connMap in connection_maps_flat.items():
                if connMap['blockKey'] == blockKey:
                    connectionMapPortNames.add(connMap['portName'])
            missing = set()
            for portName in (set(inferred.keys()) - set(declared.keys())):
                if inferred[portName]['_context'] == '_global':
                    continue
                if portName in registerPortNames:
                    continue
                if portName in connectionMapPortNames:
                    continue
                if inferred[portName]['sourceType'] in ('registers', 'memories'):
                    continue
                missing.add(portName)
            if missing:
                for portName in sorted(missing):
                    portEntry = inferred[portName]
                    inferredIfName = portEntry['interface'] or '<unknown>'
                    inferredDir = portEntry['direction'] or '<unknown>'
                    printError(
                        f"Block {block} partial ports: declaration in "
                        f"{declaringContext} omits port '{portName}' (interface "
                        f"{inferredIfName}, direction {inferredDir}), which is "
                        f"implied by {portEntry['sourceType']} at "
                        f"{portEntry['_context']}. Either add '{portName}: "
                        f"{{ interface: {inferredIfName}, direction: "
                        f"{inferredDir} }}' to the ports: map, or remove the "
                        f"partial declaration to fall back to top-down inference.")
                exit(warningAndErrorReport())

            # Inference gives these ports the same interface and direction, so
            # the list adds nothing unless a row sets its own clock or
            # backpressure. validatePorts drops a block whose port binds at
            # another Config, which inference would not adapt. A block another
            # project owns is judged in that project's build. A hasUvm block
            # must declare ports: (validateUvmBlocks), so it owns its port
            # shape whether or not it sets ownsPorts.
            ownedHere = self.contextOwningProject[blockRow['_context']] == projectName
            ownsShape = blockRow['ownsPorts'] or blockRow['hasUvm']
            if ownedHere and not ownsShape and all(
                    portRow['clock'] == '' and portRow['backpressure'] == ''
                    and inferred[portName]['_context'] != '_global'
                    and inferred[portName]['interfaceKey'] == portRow['interfaceKey']
                    for portName, portRow in declared.items()):
                repeated[blockKey] = blockRow
        return repeated

    def validateRtlHierarchy(self, blocks_flat, instances_flat):
        for instName, instRow in instances_flat.items():
            parentBlockKey = instRow.get('containerKey') or ''
            if parentBlockKey == '_topInstance':
                continue
            parentBlock = blocks_flat.get(parentBlockKey)
            if not parentBlock or not bool(parentBlock.get('hasRtl', True)):
                continue

            childBlockKey = instRow.get('instanceTypeKey') or ''
            childBlock = blocks_flat.get(childBlockKey)
            if not childBlock or bool(childBlock.get('hasRtl', True)):
                continue

            instanceName = instRow.get('instance') or instName
            parentName = parentBlock.get('block') or parentBlockKey
            childName = childBlock.get('block') or childBlockKey
            instContext = instRow['_context']
            printError(
                f"In {self.diagnosticLocation(instContext, instRow.get('lc'))}, RTL block '{parentName}' contains "
                f"instance '{instanceName}' of block '{childName}', but "
                f"'{childName}' has hasRtl: false. RTL hierarchy requires every "
                f"subblock of an RTL block to have an RTL implementation. Set "
                f"blocks.{childName}.hasRtl: true, or set "
                f"blocks.{parentName}.hasRtl: false if the parent is model-only.")
            exit(warningAndErrorReport())

    def validateConnectionMapBoundaries(self, connections_flat, connection_maps_flat, instances_flat):
        """A connectionMap surfaces a port that nothing above the block binds.

        An unbound dst port floats with no driver, an unbound src port is an
        output nothing reads, and a port the container spells differently fails
        late in generated code. Ports match on (direction, name) alone because
        the binding may name a different interface (a thunker bind, or a
        register bus dispatched onto an IP's own register interface). The top
        instance is the testbench, so a connectionMap on its block is always an
        error.
        """
        # A definitions-only project declares no top instance.
        topInstance = next((row for row in instances_flat.values()
                            if row['container'] == '_topInstance'), None)
        # Per block, the (direction, port) pairs its containers bind, each with
        # the interface the binding names.
        bound = dict()
        for conn in connections_flat.values():
            for end in conn['ends'].values():
                bound.setdefault(end['instanceTypeKey'], dict())[
                    (end['direction'], end['portName'])] = conn['interface']
        for cm in connection_maps_flat.values():
            innerBlockKey = instances_flat[cm['instanceKey']]['instanceTypeKey']
            bound.setdefault(innerBlockKey, dict())[
                (cm['direction'], cm['instancePortName'])] = cm['interface']
        for cm in connection_maps_flat.values():
            if topInstance and cm['blockKey'] == topInstance['instanceTypeKey']:
                printError(
                    f"In {self.diagnosticLocation(cm['_context'], cm.get('lc'))}, connectionMap for interface "
                    f"'{cm['interface']}' on block '{cm['block']}' surfaces port "
                    f"'{cm['portName']}' of instance '{cm['instance']}' at the "
                    f"boundary of the project's top instance "
                    f"'{topInstance['instance']}'. The top instance is the testbench "
                    f"and has no external connections. Connect the port inside "
                    f"'{cm['block']}', or move the connectionMap to a block "
                    f"instantiated below the top.")
                exit(warningAndErrorReport())
            ports = bound.get(cm['blockKey'], dict())
            if (cm['direction'], cm['portName']) in ports:
                continue
            hazard = ("a floating input with no driver" if cm['direction'] == 'dst'
                      else "an output nothing above reads")
            message = (
                f"In {self.diagnosticLocation(cm['_context'], cm.get('lc'))}, connectionMap for interface "
                f"'{cm['interface']}' on block '{cm['block']}' surfaces port "
                f"'{cm['portName']}' of instance '{cm['instance']}' at the block's "
                f"boundary, but no block containing '{cm['block']}' binds that "
                f"port: it is {hazard}. Connect the port where '{cm['block']}' is "
                f"instantiated, or remove the connectionMap.")
            otherNames = sorted(port for (direction, port), interface in ports.items()
                                if direction == cm['direction'] and interface == cm['interface'])
            if otherNames:
                message += (f" A '{cm['interface']}' {cm['direction']} connection binds "
                            f"'{cm['block']}' under port '{otherNames[0]}'; add "
                            f"port: {otherNames[0]} to the connectionMap.")
            printError(message)
            exit(warningAndErrorReport())

    def _structureRowsForInterface(self, interfaceRow):
        return (interfaceRow.get('structures') or {}).values()

    def _optionalStructParams(self, interfaceType, context):
        # Parameter name (struct or type payload) an interface of this type may
        # leave unbound. `parameters:` is an optional section, so a definition
        # that declares none carries no key at all at this stage, unlike the
        # schema-loaded row a projectOpen view reads.
        (intfDef, _) = self.lookupInScope('interface_defs', context, interfaceType)
        return {param for param, paramInfo in (intfDef.get('parameters') or {}).items()
                if paramInfo['optional']}

    def _junctionSideIdentity(self, label, ifaceRow, ifaceContext, site,
                              siteIndex, bindings, containerSite):
        # One side of a junction for a compatibility diagnostic: the interface with
        # its file and project, then the block and variant the payload was resolved
        # under. A side whose values come from a container also names that
        # container's block and variant; a value another project authored names
        # its own file.
        def siteVariantText(s):
            if s.inheritsContainer:
                return "its container's configuration"
            if s.variant:
                return f"variant '{s.variant}'"
            return "no variant binding"

        text = (f"  {label}: interface '{ifaceRow['interface']}' declared in "
                f"{ifaceContext} "
                f"(project {self.contextOwningProject[ifaceContext]})")
        if site.blockKey:
            blockRow = self.flatData['blocks'][site.blockKey]
            if siteIndex.inheritsParams(site) and site != containerSite:
                containerBlockRow = self.flatData['blocks'][containerSite.blockKey]
                containerBlock = containerBlockRow['block']
                containerProject = self.contextOwningProject[
                    containerBlockRow['_context']]
                containerText = (f"block '{containerBlock}' "
                                 f"(project {containerProject}) at "
                                 f"{siteVariantText(containerSite)}")
                if site.inheritsContainer:
                    variantText = f"its container's configuration: {containerText}"
                else:
                    sourced = ', '.join(siteIndex.containerSourcedParams(site))
                    variantText = (f"variant '{site.variant}', with {sourced} "
                                   f"from container {containerText}")
            else:
                variantText = siteVariantText(site)
            text += (f"\n    resolved for block '{blockRow['block']}' "
                     f"(project "
                     f"{self.contextOwningProject[blockRow['_context']]}) "
                     f"at {variantText}")
            for param, (value, project, context) in sorted(
                    siteIndex.foreignDeclaredBindings(site, bindings).items()):
                text += (f"\n    parameter {param} = {value} comes from "
                         f"project {project} (file {context})")
        else:
            text += "\n    resolved at the declared constant defaults"
        return text

    def checkInterfacePair(self, parentIface, childIface, childSite,
                           locationStr, parentContext,
                           childContext, parentSite,
                           parentBindings, childBindings, siteIndex,
                           parentContainerSite, childContainerSite):
        """Validate that two qualified interfaces share the same packed form.

        The caller passes bindings already resolved at the site the junction
        sits in, so a container-sourced parameter is compared at the value its
        instance resolves, not at its backing constant's default. Each side
        carries its own container site, since the parent and the child are not
        always attributed to the same container.

        An interfaceKey is `<interface>/<declaring context>`, so equal keys mean
        one static declaration: under equal bindings it evaluates identically
        and the junction is skipped, under differing bindings it is one
        declaration at two configurations and must be compared. Differing keys
        may disagree even when the names match, so they are always compared.
        """
        if (parentIface['interfaceKey'] == childIface['interfaceKey']
                and parentBindings == childBindings):
            return

        sidesText = None
        def sides():
            nonlocal sidesText
            if sidesText is None:
                parentSide = self._junctionSideIdentity(
                    'parent side', parentIface, parentContext, parentSite,
                    siteIndex, parentBindings, parentContainerSite)
                childSide = self._junctionSideIdentity(
                    'child side', childIface, childContext, childSite,
                    siteIndex, childBindings, childContainerSite)
                sidesText = f"\n{parentSide}\n{childSide}"
            return sidesText

        parentProto = parentIface['interfaceType']
        childProto = childIface['interfaceType']
        if parentProto != childProto:
            printError(
                f"{locationStr}: the two interfaces at this junction must "
                f"share the same interface meta-protocol, but the parent "
                f"interface has interfaceType '{parentProto}' while the child "
                f"interface has interfaceType '{childProto}'. Use a protocol "
                f"changer block when binding different register-bus "
                f"meta-protocols.{sides()}")
            exit(warningAndErrorReport())

        parentStructs = self._structureRowsForInterface(parentIface)
        childStructs = self._structureRowsForInterface(childIface)
        parentByType = {s['structureType']: s for s in parentStructs}
        childByType = {s['structureType']: s for s in childStructs}
        allTypes = set(parentByType.keys()) | set(childByType.keys())
        # An optional parameter may legally be bound by one interface and left
        # unbound by the other; each declaration is valid on its own, so the pair
        # is only compared over the payloads both ends actually carry.
        optionalTypes = self._optionalStructParams(parentProto, parentContext)
        anyError = False
        for stype in sorted(allTypes):
            if stype in optionalTypes:
                # Skips only the presence check: one end may legally carry an
                # optional payload the other leaves unbound. An optional both
                # ends do carry survives the intersection re-filter below and
                # is still compared in packed form.
                continue
            if stype not in parentByType:
                printError(
                    f"{locationStr}: the two interfaces at this junction must "
                    f"carry the same structureTypes, but the parent interface "
                    f"does not carry structureType '{stype}' that the child "
                    f"interface carries.{sides()}")
                anyError = True
                continue
            if stype not in childByType:
                printError(
                    f"{locationStr}: the two interfaces at this junction must "
                    f"carry the same structureTypes, but the child interface "
                    f"does not carry structureType '{stype}' that the parent "
                    f"interface carries.{sides()}")
                anyError = True
                continue
        if anyError:
            exit(warningAndErrorReport())
        allTypes = {s for s in allTypes if s in parentByType and s in childByType}

        parentResolver = ValueResolver(
            self,
            values=parentBindings,
            context=parentContext,
        )
        childResolver = ValueResolver(
            self,
            values=childBindings,
            context=childContext,
        )
        # Payload fields are compared positionally on (width, offset) only.
        # Field names - leaf names, flattened nested paths and array element
        # spellings alike - are printed so a reader can find the field in the
        # YAML, and are never compared here. A name difference only moves a
        # pair from the fields copy to the packed copy, which moves the same
        # bits.
        for stype in sorted(allTypes):
            parentStructKey = parentByType[stype]['structureKey']
            childStructKey = childByType[stype]['structureKey']
            parentStruct = parentByType[stype]['structure']
            childStruct = childByType[stype]['structure']
            parentStructContext = self.flatData[parentByType[stype]['structureKind']][parentStructKey]['_context']
            childStructContext = self.flatData[childByType[stype]['structureKind']][childStructKey]['_context']
            parentKind = parentByType[stype]['structureKind']
            childKind = childByType[stype]['structureKind']
            if parentKind != childKind:
                printError(
                    f"{locationStr}: the paired payloads for structureType "
                    f"'{stype}' must be the same kind of declaration on both "
                    f"sides, but the parent interface binds it to a "
                    f"'{parentKind}' entry ('{parentStruct}', file "
                    f"{parentStructContext}) while the child interface binds "
                    f"it to a '{childKind}' entry ('{childStruct}', file "
                    f"{childStructContext}).{sides()}")
                anyError = True
                continue
            if parentKind == 'types':
                # A type payload has no fields to pack; it compares as a
                # single field of its own width.
                parentFields = [(stype, parentResolver.typeWidth(parentStructKey), 0)]
                childFields = [(stype, childResolver.typeWidth(childStructKey), 0)]
            else:
                parentFields = parentResolver.structPackedFields(parentStructKey)
                childFields = childResolver.structPackedFields(childStructKey)
            if len(parentFields) != len(childFields):
                printError(
                    f"{locationStr}: the paired structures for structureType "
                    f"'{stype}' must have the same field count, but parent "
                    f"structure '{parentStruct}' (file {parentStructContext}) "
                    f"has {len(parentFields)} fields while child structure "
                    f"'{childStruct}' (file {childStructContext}) has "
                    f"{len(childFields)} fields. Payload fields are compared "
                    f"positionally, so a differing field split is not "
                    f"compatible even at equal total width.{sides()}")
                anyError = True
                continue
            for index, ((pname, pwidth, poff), (cname, cwidth, coff)) in \
                    enumerate(zip(parentFields, childFields)):
                if pwidth != cwidth:
                    printError(
                        f"{locationStr}: per-field _bitWidth must agree at "
                        f"every payload position, but field index {index} of "
                        f"structureType '{stype}' differs: parent field "
                        f"'{pname}' has _bitWidth {pwidth} at bit offset "
                        f"{poff} in structure '{parentStruct}' (file "
                        f"{parentStructContext}) while child field '{cname}' "
                        f"has _bitWidth {cwidth} at bit offset {coff} in "
                        f"structure '{childStruct}' (file "
                        f"{childStructContext}). Fields are compared "
                        f"positionally; the names are shown for reference "
                        f"only and are not compared.{sides()}")
                    anyError = True
                    continue
                if poff != coff:
                    printError(
                        f"{locationStr}: payload bit offsets must agree at "
                        f"every payload position, but field index {index} of "
                        f"structureType '{stype}' differs: parent field "
                        f"'{pname}' sits at bit offset {poff} in structure "
                        f"'{parentStruct}' (file {parentStructContext}) while "
                        f"child field '{cname}' sits at bit offset {coff} in "
                        f"structure '{childStruct}' (file "
                        f"{childStructContext}). Fields are compared "
                        f"positionally; the names are shown for reference "
                        f"only and are not compared.{sides()}")
                    anyError = True
        if anyError:
            exit(warningAndErrorReport())

    def _declaredPortInterfaceKey(self, blockRow, portName):
        # The interface a block declares for one of its own ports, over ports:
        # union registerPorts:. Empty means no declaration, so top-down inference
        # gives the port the connection's own interface.
        portEntry = blockRow.get('ports', dict()).get(portName)
        if portEntry is None:
            portEntry = blockRow.get('registerPorts', dict()).get(portName)
        return portEntry['interfaceKey'] if portEntry is not None else ''

    def validatePorts(self):
        # Interface compatibility barrier: each connection end or connectionMap
        # carrying a bottom-up ports:/registerPorts: declaration is checked for
        # packed-form compatibility against the connection interface, each side
        # resolved in the configuration its own instance is bound at.

        blocks_flat = self.flatData['blocks']
        instances_flat = self.flatData['instances']
        interfaces_flat = self.flatData['interfaces']
        connections_flat = self.flatData['connections']
        connection_maps_flat = self.flatData['connectionMaps']
        memory_connections_flat = self.flatData['memoryConnections']
        register_connections_flat = self.flatData['registerConnections']
        memories_flat = self.flatData['memories']
        registers_flat = self.flatData['registers']

        repeated = self.validateDeclaredPorts(
            blocks_flat,
            instances_flat,
            interfaces_flat,
            connections_flat,
            connection_maps_flat,
            memory_connections_flat,
            register_connections_flat,
            memories_flat,
            registers_flat,
        )
        self.validateRtlHierarchy(blocks_flat, instances_flat)
        self.validateConnectionMapBoundaries(connections_flat, connection_maps_flat, instances_flat)

        def _blockHasOwnParams(blockRow):
            return bool(blockRow.get('params'))

        siteIndex = SiteBindingIndex(self)

        def _containerBindings(containerBlockKey):
            """The Sites the assembling container builds its own payloads at.

            A container is emitted as a class template only when it declares
            its own params:, so one that does not resolves at the declared
            constant defaults, as does one no instance binds a variant for.
            """
            if not _blockHasOwnParams(blocks_flat[containerBlockKey]):
                return [DEFAULTS_SITE]
            return sorted(siteIndex.sitesOf(containerBlockKey))

        def _electConnectionEnd(conn, parentIfaceKey):
            """The end instance whose Config types the connection's channel: a
            leaf-parameterizable end wins over a transit one, dst wins a tie
            between leaf ends, and an end declaring a different interface from
            the connection's is bridged by an adapter and so cannot type it.
            None means no end is eligible.
            """
            leaf_choice = None
            transit_choice = None
            for endRow in conn['ends'].values():
                instRow = instances_flat[endRow['instanceKey']]
                blockRow = blocks_flat[instRow['instanceTypeKey']]
                declaredKey = self._declaredPortInterfaceKey(blockRow, endRow['portName'])
                if declaredKey and declaredKey != parentIfaceKey:
                    continue
                if _blockHasOwnParams(blockRow):
                    if leaf_choice is None or endRow['direction'] == 'dst':
                        leaf_choice = instRow
                elif blockRow['isParameterizable'] and transit_choice is None:
                    transit_choice = instRow
            return leaf_choice or transit_choice

        def _connectionBindings(elected, containerBlockKey):
            """The Sites the connection-side packed form resolves under."""
            if elected is not None:
                return [siteIndex.siteOf(elected)]
            return _containerBindings(containerBlockKey)

        # ------------------------------------------------------------
        # Iterate connections. Every end carrying a bottom-up port
        # declaration is a junction to adjudicate.
        # ------------------------------------------------------------
        for connName, conn in connections_flat.items():
            # Skip synthesised entries.
            connContext = conn['_context']
            if connContext == '_global':
                continue
            parentIfaceKey = conn['interfaceKey']
            elected = _electConnectionEnd(conn, parentIfaceKey)
            for _endDir, endRow in conn['ends'].items():
                instanceKey = endRow['instanceKey']
                instRow = instances_flat[instanceKey]
                instTypeKey = instRow['instanceTypeKey']
                blockRow = blocks_flat[instTypeKey]
                portName = endRow['portName']
                # registerPorts: is part of the block's declared-port
                # surface. A routed leaf's register-bus ingress is declared
                # there rather than in ports:, so cross-interface checking
                # consults the union of both maps.
                portEntry = blockRow.get('ports', dict()).get(portName)
                isRegisterBus = False
                if not portEntry:
                    portEntry = blockRow.get('registerPorts', dict()).get(portName)
                    isRegisterBus = portEntry is not None
                if not portEntry:
                    # Top-down inference: the port takes the connection's interface and
                    # binds its channel directly. A parameterizable end can still
                    # resolve the connection's own interface at differing
                    # configurations, so that payload is compared across sites.
                    if blockRow.get('params') and conn['isParameterizable']:
                        parentIfaceRow = interfaces_flat[parentIfaceKey]
                        parentContext = parentIfaceRow['_context']
                        childSite = siteIndex.siteOf(instRow)
                        parentBindings = _connectionBindings(
                            elected, instRow['containerKey'])
                        locationStr = (
                            f"Block {blockRow['block']} connection "
                            f"'{connName}' (file {connContext}) binds external "
                            f"interface {parentIfaceRow['interface']} to child "
                            f"{instRow['instance']}.{portName}, undeclared and "
                            f"inferred from the connection")
                        for parentSite in parentBindings:
                            for (parentBindingMap, childBindingMap,
                                 parentContainerSite, childContainerSite) in \
                                    siteIndex.junctionBindings(
                                        parentSite, childSite,
                                        instRow['containerKey']):
                                self.checkInterfacePair(
                                    parentIfaceRow, parentIfaceRow,
                                    childSite, locationStr, parentContext,
                                    parentContext, parentSite,
                                    parentBindingMap, childBindingMap,
                                    siteIndex, parentContainerSite,
                                    childContainerSite)
                    continue
                portIface = portEntry['interface']
                parentIfaceRow = interfaces_flat[parentIfaceKey]
                parentIfaceName = parentIfaceRow['interface']
                childIfaceKey = portEntry['interfaceKey']
                childContext = interfaces_flat[childIfaceKey]['_context']
                parentContext = parentIfaceRow['_context']
                childSite = siteIndex.siteOf(instRow)
                if isRegisterBus:
                    # The synthesised register-bus connection links a router
                    # to the routed leaf. Name both instances and the
                    # registerPorts: row, and resolve the parent side from the
                    # router end rather than the leaf-preferring channel rule.
                    otherEnd = next(
                        (e for e in conn['ends'].values()
                         if e['instanceKey'] != instanceKey), None)
                    if otherEnd is not None:
                        otherInst = instances_flat[otherEnd['instanceKey']]
                        parentBindings = [siteIndex.siteOf(otherInst)]
                        srcInstance = otherEnd['instance']
                    else:
                        # Degenerate: no router end to resolve the parent side
                        # from, so the declared constant defaults are the only
                        # configuration available.
                        parentBindings = [DEFAULTS_SITE]
                        srcInstance = instRow['instance']
                    locationStr = (
                        f"Register-bus dispatch from router "
                        f"'{srcInstance}' to leaf instance "
                        f"'{instRow['instance']}' (registerPorts: row "
                        f"'{portName}')")
                else:
                    # Every end of a connection is an instance in the block the
                    # connection is declared in, so the end's containerKey is
                    # that block and never the _topInstance sentinel a root
                    # instance carries.
                    parentBindings = _connectionBindings(
                        elected, instRow['containerKey'])
                    locationStr = (
                        f"Block {blockRow['block']} connection "
                        f"'{connName}' (file {connContext}) binds external "
                        f"interface {parentIfaceName} to child "
                        f"{instRow['instance']}.{portName} declared as "
                        f"{portIface} (file {blockRow['_context']})")
                # A port adapted to another interface or Config needs its
                # declaration.
                if childIfaceKey != parentIfaceKey or (
                        conn['isParameterizable']
                        and any(site != childSite for site in parentBindings)):
                    repeated.pop(instTypeKey, None)
                for parentSite in parentBindings:
                    for (parentBindingMap, childBindingMap, parentContainerSite,
                         childContainerSite) in siteIndex.junctionBindings(
                                parentSite, childSite,
                                instRow['containerKey']):
                        self.checkInterfacePair(
                            parentIfaceRow, interfaces_flat[childIfaceKey],
                            childSite, locationStr, parentContext,
                            childContext, parentSite,
                            parentBindingMap, childBindingMap, siteIndex,
                            parentContainerSite, childContainerSite)

        # ------------------------------------------------------------
        # Iterate connectionMaps. The child port is the local end.
        # ------------------------------------------------------------
        for cmName, cm in connection_maps_flat.items():
            cmContext = cm['_context']
            if cmContext == '_global':
                # Synthesised maps.
                continue
            parentIfaceKey = cm['interfaceKey']
            instanceKey = cm['instanceKey']
            instRow = instances_flat[instanceKey]
            instTypeKey = instRow['instanceTypeKey']
            blockRow = blocks_flat[instTypeKey]
            declaredPorts = blockRow.get('ports', dict())
            instPortName = cm['instancePortName']
            portEntry = declaredPorts.get(instPortName)
            if not portEntry:
                # The up side is the container's own boundary port, typed on its
                # Config. A parameterizable map can still resolve that Config at
                # differing sites, so that payload is compared across them.
                if blockRow.get('params') and cm['isParameterizable']:
                    parentIfaceRow = interfaces_flat[parentIfaceKey]
                    parentContext = parentIfaceRow['_context']
                    childSite = siteIndex.siteOf(instRow)
                    locationStr = (
                        f"Block {cm['block']} connectionMap '{cmName}' "
                        f"(file {cmContext}) binds external interface "
                        f"{parentIfaceRow['interface']} to child "
                        f"{instRow['instance']}.{instPortName}, undeclared and "
                        f"inferred from the connectionMap")
                    for parentSite in _containerBindings(cm['blockKey']):
                        for (parentBindingMap, childBindingMap,
                             parentContainerSite, childContainerSite) in \
                                siteIndex.junctionBindings(
                                    parentSite, childSite, cm['blockKey']):
                            self.checkInterfacePair(
                                parentIfaceRow, parentIfaceRow,
                                childSite, locationStr, parentContext,
                                parentContext, parentSite,
                                parentBindingMap, childBindingMap,
                                siteIndex, parentContainerSite,
                                childContainerSite)
                continue
            portIface = portEntry['interface']
            parentIfaceRow = interfaces_flat[parentIfaceKey]
            parentIfaceName = parentIfaceRow['interface']
            childIfaceKey = portEntry['interfaceKey']
            childContext = interfaces_flat[childIfaceKey]['_context']
            parentContext = parentIfaceRow['_context']
            childSite = siteIndex.siteOf(instRow)
            locationStr = (
                f"Block {cm['block']} connectionMap '{cmName}' "
                f"(file {cmContext}) binds external interface "
                f"{parentIfaceName} to child "
                f"{instRow['instance']}.{instPortName} declared as "
                f"{portIface} (file {blockRow['_context']})")
            # A connectionMap's up side is the container's own boundary port,
            # typed by the container's class template parameter and never by the
            # child instance the map routes to; there are no ends to elect from.
            parentSites = _containerBindings(cm['blockKey'])
            if childIfaceKey != parentIfaceKey or (
                    cm['isParameterizable']
                    and any(site != childSite for site in parentSites)):
                repeated.pop(instTypeKey, None)
            for parentSite in parentSites:
                for (parentBindingMap, childBindingMap, parentContainerSite,
                     childContainerSite) in siteIndex.junctionBindings(
                            parentSite, childSite, cm['blockKey']):
                    self.checkInterfacePair(
                        parentIfaceRow, interfaces_flat[childIfaceKey],
                        childSite, locationStr, parentContext,
                        childContext, parentSite,
                        parentBindingMap, childBindingMap, siteIndex,
                        parentContainerSite, childContainerSite)

        for blockRow in repeated.values():
            printWarning(
                f"In {self.diagnosticLocation(blockRow['_context'], blockRow.get('lc'))}, "
                f"block '{blockRow['block']}' declares ports: "
                f"({', '.join(blockRow['ports'])}) that only repeat what its "
                f"connections give it. Remove ports: so the ports are inferred, "
                f"or set ownsPorts: true if the block owns its port shape or "
                f"another project instantiates it.")

    def processYamls(self):
        # main outer loop for processing
        # to avoid recusion maintain dicts of processed and toProcess
        processed = dict()
        toProcess = self.yamlDependancies.copy() # initialize with the dependencies
        nextProcess = dict()
        # we need to detect circular dependencies. We do this by detecting if we did any work
        didWork = False

        # we loop through everything that needs to be processed, and process anything that has all its dependencies met
        while toProcess:
            didWork = False
            for myYaml, dep in toProcess.items():
                if not dep:
                    # if there are no dependancies, its always safe to process
                    if myYaml in self.systemFiles:
                        # System files go into special _a2csystem context
                        if '_a2csystem' not in self.yamlContext:
                            self.yamlContext['_a2csystem'] = OrderedDict()
                        self.yamlContext['_a2csystem'][myYaml] = None
                        self.processSingleFile(myYaml, contextOverride='_a2csystem')
                    else:
                        self.yamlContext[myYaml] = OrderedDict({myYaml: None})
                        self.processSingleFile(myYaml)
                    processed[myYaml] = None
                    didWork = True
                else:
                    # we have dependencies, need to check if all dependancies are satisfied
                    allDep = True
                    # loop through all the dependencies
                    for f in dep:
                        if f not in processed:
                            # an unmet dependancy, so put this item into the do over list
                            nextProcess[myYaml] = dep
                            allDep = False
                            # no need for additional dependency checks
                            break
                        else:
                            #maybe should delete met dependancies...
                            if myYaml not in self.yamlContext:
                                # add the file itself to its own context
                                self.yamlContext[myYaml] = OrderedDict({myYaml: None})
                            self.yamlContext[myYaml][f] = None
                            # if performance of this is slow, we might want to fix later
                            self.yamlContext[myYaml].update(OrderedDict.fromkeys(self.yamlDependancies[f], None))
                    # exited the loop because everything is checked or we found an unmet dependency
                    if allDep:
                        # yay
                        self.processSingleFile(myYaml)
                        processed[myYaml] = None
                        didWork = True
            toProcess = nextProcess.copy()
            nextProcess = dict()
            if toProcess and not didWork:
                printWarning("Files to process")
                printWarning(toProcess)
                printWarning("files not processed")
                printWarning(processed)
                printError("Circular include dependancy detected")
                exit(warningAndErrorReport())
        g.db.commit()
        # Phase complete; null the parse-time resolver so any post-parse
        # caller that reaches through self._parserResolver AttributeError's
        # at the call site. Post-parse code that needs a resolver should
        # construct its own (see calcAddresses for the pattern).
        self._parserResolver = None

    # process a single previously read file or provided standalone data
    def processSingleFile(self, yamlFile, sections=None, contextOverride=None):
        # loop through the sections and process the section
        if sections is None:
            printIfDebug(f"Processing yaml file {yamlFile}")
            sections = self.yamlRaw[yamlFile]
        # Use contextOverride if provided (for system files in _a2csystem context)
        contextFile = contextOverride if contextOverride else yamlFile
        self._parserResolver = ValueResolver(self, context=contextFile)
        if not sections:
            return
        if "blockDir" in sections:
            self.yamlDir = sections["blockDir"]
        else:
            yamlDir = os.path.dirname(yamlFile)
            if layoutConfig['mode'] == 'hierarchical':
                # hierarchical: a block's authored YAML lives in <node>/<yaml>/,
                # and its generated functional segments are created beside that
                # yaml/ dir. The decomposition anchor is therefore the node
                # directory (the parent of the yaml/ dir), made absolute so the
                # relative functional segment names join onto it at emit time.
                self.yamlDir = os.path.dirname(os.path.abspath(yamlDir))
            else:
                # functional: the object dir is relative to a yaml base which the
                # seam (expandNewModulePath) re-roots under that project's
                # $root/<segment>. When the object's defining context is owned by a
                # referenced CHILD project, a root-relative dir is wrong: the seam
                # would compose the child's own segment with a root-relative prefix.
                # Re-root the dir under the OWNING child's yaml base so the child's
                # segment composes with a child-base-relative dir. Root-owned and
                # system/special contexts own no child base and keep the legacy
                # root-relative value, so monolithic projects are byte-identical.
                self.yamlDir = yamlDir
                if contextFile not in self.specialContexts:
                    owner = self.contextOwningProject[contextFile]
                    if owner in self.childProjectRaw:
                        owningBase = self.childProjectRaw[owner]['projectFileDir']
                        self.yamlDir = os.path.dirname(
                            os.path.relpath(os.path.abspath(yamlFile), owningBase))
        if yamlFile not in self.includeValid and contextFile not in self.specialContexts:
            # check if this is a nested project file
            if 'addressControl' not in sections:
                self.includeValid[yamlFile] = {"dir": self.yamlDir, "valid": False}
        # we are going to go through every section of the input yaml file and process it
        for section, sectData in sections.items():
            sectionLc = self._sectionKeyLc(sections, section)
            if section in self.schema.data['mapto']:
                section = self.schema.data['mapto'][section]
            # ignoreSections is consulted below BEFORE the unknown-section check,
            # so without this a projectScope section authored in a design YAML is
            # dropped with no diagnostic at all.
            if section in self.projectScopeSections and yamlFile not in self.projectFileContexts:
                printError(f"Section '{section}:' found in "
                           f"{self.diagnosticLocation(yamlFile, sectionLc)}. "
                           f"'{section}:' is a project-scoped section: it may only be "
                           f"authored in the project file of the project that declares "
                           f"it, not in design YAML.")
                exit(warningAndErrorReport())
            # some sections need to be ignored (eg in case this is a nested project file)
            if section not in self.ignoreSections:
                # custom sections are checked first - they may not have a schema entry of their own
                # (e.g. ipParameters delegates to the schemas of its sub-sections)
                if section in self.customSections:
                    funct = '_process_'+ section
                    # getattr is used to call the function specified in the string funct in the self object
                    getattr(self, funct)(sectData, contextFile)
                elif (section in self.schema.data['schema']):
                    self.processSection(section, sectData, contextFile)
                else:
                    printError(f"Unknown section: {section} found in "
                               f"{self.diagnosticLocation(yamlFile, sectionLc)}")
                    exit(warningAndErrorReport())
                if section in self.includeSections and contextFile not in self.specialContexts:
                    self.includeValid[yamlFile]["valid"] = True

    # A row of a project-scoped section is parsed with the declaring projectName
    # as its yamlFile, which is a bucket key and not a path, so the declaring
    # project file is named instead. ruamel counts lines from 0; diagnostics
    # report them as an editor shows them. Call this inside the diagnostic rather
    # than into a per-row local: hoisting it builds a location string for every
    # parsed line and discards all but the failing one.
    def diagnosticLocation(self, yamlFile, lc=None):
        path = self.projectScopeBuckets.get(yamlFile, yamlFile)
        return path if lc is None else f"{path}:{lc.line + 1}"

    def _requireSectionBody(self, section, data, yamlFile):
        # A null body (every entry commented out), a scalar, or a list of scalars
        # would crash the item walk in processSection. An empty mapping or list
        # walks cleanly and passes here, though a section's own rules may still
        # reject it: an empty project-scoped section declares no default entry.
        if not isinstance(data, (dict, list)):
            got = 'an empty body' if data is None else f"{type(data).__name__} '{data}'"
            printError(f"In file {self.diagnosticLocation(yamlFile)}, section {section}: expected a mapping of "
                       f"named entries or a list of entries, got {got}")
            exit(warningAndErrorReport())
        if isinstance(data, list):
            for entry in data:
                if not isinstance(entry, dict):
                    printError(f"In file {self.diagnosticLocation(yamlFile)}, section {section}: list entry "
                               f"'{entry}' must be a mapping of fields; a list body "
                               f"declares one mapping per entry")
                    exit(warningAndErrorReport())

    # loop through section handling all items for simple and inbetween sections
    def processSection(self, section, data, yamlFile):
        # print(f'Processing section {section} in {yamlFile}:{data.lc.line}')
        # Three callers funnel here: design YAML, the project-scope pre-pass, and
        # ipParameters sub-sections. The customSections bodies dispatch to
        # _process_<section> instead, so they do not reach this check.
        self._requireSectionBody(section, data, yamlFile)
        # create the context specific data holder for this section
        # during data parsing all data is held in context form to allow dependency checking
        if yamlFile not in self.data[section]:
            self.data[section][yamlFile] = OrderedDict()
        # some sections manage data using a combo key made up of other fields
        comboKey = self.schema.data['comboKey'].get(section, None)
        if comboKey:
            comboKeyName = self.schema.data['key'][section]
        # data input can be lists or dicts in the yaml
        isList = isinstance(data, list)
        if section == 'parameters':
            pass
        # for a given section, loop through all the items and process each item
        # note that this can be dict or list
        for loopitem in data:
            if comboKey is None:
                if isList:
                    # for list case the key is one of the data items
                    itemkey = loopitem[self.schema.data['key'][section]]
                else:
                    # for dict its the anchor of the data items ie loopitem
                    itemkey = loopitem
            else:
                # comboKey can only be handled later after other fields have been parsed
                itemkey = "" # will be filled out during parsing

            if isList:
                item = loopitem
            else:
                item = data[loopitem]
            if yamlFile in self.specialContexts:
                yamlFileOverride = item.get('_yamlFileOverride', yamlFile)
                if yamlFileOverride not in self.data[section]:
                    self.data[section][yamlFileOverride] = OrderedDict()
            else:
                yamlFileOverride = yamlFile
            if section in self.simpleSections:
                # for named simple sections that just contain simple items, go ahead and process
                entry = self.processSimple(section, itemkey, item, yamlFileOverride)
            else:
                #special sections are handled by appropriate class methods
                funct = '_'+ section
                # getattr is used to call the function specified in the string funct in the self object
                try:
                    entry = getattr(self, funct)(itemkey, item, yamlFileOverride)
                except AttributeError:
                    entry = self.processSimple(section, itemkey, item, yamlFileOverride)
                    self.simpleSections.add(section) # for user specific sections outside of default program supplied sections
            if comboKey is not None:
                # ok we have a combo key, so we can finally resolve it
                itemkey = entry[comboKeyName]
            self.data[section][yamlFileOverride][itemkey] = entry
            self.addFlatRecord(section, entry)
            self.addRecord(section, yamlFileOverride, itemkey, entry, self.schema.data['schema'][section])

    def _normalizeClockResetShortForm(self, item, yamlFile, anchor):
        """Rewrite a block's clocks:/resets: short form into the mapping form.

        `clocks: [clkSlow]` means the mapping form with every field defaulted,
        so the schema sees only one shape. A multi-entry clock list normalises
        into several clocks with none marked default, which clockTree rejects.

        An explicitly empty `resets:` means "no reset", distinct from omitting
        it (implicit rst_n), and an explicitly empty `clocks:` means "no clock",
        distinct from omitting it (implicit clk). Generic field processing
        treats both as falsy, so the distinction is recorded in parse-time
        state keyed by (yamlFile, block name).
        """
        if 'resets' in item and not item['resets']:
            self._blocksDeclaringNoResets.add((yamlFile, anchor))
        if 'clocks' in item and not item['clocks']:
            self._blocksDeclaringNoClocks.add((yamlFile, anchor))
        for field in ('clocks', 'resets'):
            value = item.get(field)
            if isinstance(value, list):
                mapped = OrderedDict()
                for index, name in enumerate(value):
                    lc = self._scalarSeqItemLc(value, index)
                    mapped[name] = {'lc': lc} if lc is not None else {}
                item[field] = mapped

    # process a single entry and handle all the trivial cases
    # schema can be provided for sub table use cases
    # note that auto fields are ignored
    def processSimple(self, section, anchor, item, yamlFile, schema = None, context='', outer = None):
        ret = {'_context': yamlFile}
        if isinstance(item, dict) and 'lc' in item:
            ret['lc'] = item['lc']
        elif hasattr(item, 'lc'):
            ret['lc'] = item.lc
        comboKey = self.schema.data['comboKey'].get(context+section, None)
        comboSchema = self.schema.data['comboField'].get(context+section, {})
        if not schema:
            # default schema for non nested uses
            schema = self.schema.get_section(section).get_fields_dict() if self.schema.get_section(section) else {}

        if outer == None:
            # A top-level section entry must be a mapping of fields. Singular
            # scalars are coerced to a dict upstream in processSubTable before
            # dispatch (outer != None), so a non-dict reaching the top-level
            # walk is malformed YAML; report it cleanly instead of crashing on
            # the field iteration below.
            if not isinstance(item, dict):
                printError(f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, section {section}, key:{anchor} must be a mapping of fields but got {type(item).__name__}")
                exit(warningAndErrorReport())
            if section == 'blocks':
                self._normalizeClockResetShortForm(item, yamlFile, anchor)
            # loop through the fields in the item to make sure they are all in the schema
            for field in item:
                if field == 'clock' and section in self.CLOCKLESS_ROW_SECTIONS:
                    self.logError(
                        f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, "
                        f"section {section}{f', key:{anchor}' if anchor else ''}: "
                        f"a row may not author clock:, because each end's domain "
                        f"comes from the port, memory or register bus it joins. "
                        f"Remove the clock: field.")
                elif field == 'reset' and section == 'memories':
                    self.logError(
                        f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, "
                        f"memory '{item.get('memory')}' sets a reset field. A memory "
                        f"has no reset state, so remove the field.")
                elif not isinstance(field, dict) and not isinstance(item[field], dict):
                    if field not in schema and field not in ['eval', 'lc', '_yamlFileOverride']:
                        printWarning(f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, section {section}, key:{anchor} has unknown field {field}")

        # loop through the schema processing the input one field at a time
        for field, ftype in schema.items():
            comboField = comboSchema.get(field, None)
            comboUnstated = False
            if isinstance(ftype, dict):
                #if ftype is a dict, snap off the whole relevant piece as a dict depending on whether required or not
                attrib = self.schema.data['attrib'][context+section+field]
                if 'collapsed' in attrib:
                    # we have a nested entry, but as its collapsed its not actually anchored in the yaml with an varname, the anchor is the actual key
                    nested = item
                else:
                    nested = item.get(field)
                if not nested and 'required' in attrib:
                    self.logError(f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, section {section}, key:{anchor} required sub table {field} is missing")
                if nested:
                    if not isinstance(nested, (dict, list)):
                        printError(f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, section {section}, key:{anchor} required sub table {field} is missing definition")
                        exit(warningAndErrorReport())
                    # recursively process the sub entry
                    ret[field] = self.processSubTable(field, nested, yamlFile, ftype, anchor, context+section, ret)
                continue
            if ftype == 'ignore':
                # while unknown ftypes are ignored anyway, prefer to be explicit in ignoring ignore ftype
                continue
            if comboField:
                # field is created by concatenation of other fields. schema will have enforced ordering to after other fields
                # Use precomputed qualified sources from schema validation
                node = self.schema.get_node(context+section)
                field_obj = node.get_field(field) if node else None
                if not (field_obj and field_obj.combo_sources_qualified):
                    raise RuntimeError(f"Schema validation incomplete: combo field '{field}' in section '{context+section}' missing qualified sources")
                qualified_sources = field_obj.combo_sources_qualified
                comboStr = ""
                for unqualified_source, source_field in zip(field_obj.combo_sources, qualified_sources):
                    value = ret.get(source_field)
                    # An unstated optional source ("" if omitted, None for `~`) leaves a
                    # reference combo unstated; the validator skips it below. A key combo
                    # keeps an empty component as part of its identity (connections name).
                    if (ftype == 'combo' and value in ("", None)
                            and node.get_field(unqualified_source).field_type == 'optional'):
                        comboStr = ""
                        comboUnstated = True
                        break
                    if value is None:
                        self.logError(f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, section {section} {context}, field:{field} is missing required combo source {source_field}")
                        exit(warningAndErrorReport())
                    comboStr = comboStr + value
                ret[field] = comboStr
                # Immediately populate the qualified field if it exists in schema
                qualified_field = field + 'Key'
                if qualified_field in schema and qualified_field not in ret:
                    ret[qualified_field] = comboStr + '/' + yamlFile

            if ftype == 'key':
                if comboKey:
                    # key is created by concatenation of other fields. schema will have enforced ordering to after other fields
                    # Use precomputed qualified sources from schema validation
                    node = self.schema.get_node(context+section)
                    if not (node and node.combo_key_sources_qualified):
                        raise RuntimeError(f"Schema validation incomplete: combo key in section '{context+section}' missing qualified sources")
                    qualified_sources = node.combo_key_sources_qualified
                    keyStr = ""
                    for source_field in qualified_sources:
                        if source_field not in ret or ret[source_field] == None:
                            self.logError(f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, section {section} {context}, key:{anchor} is missing required field {source_field}")
                            exit(warningAndErrorReport())
                        keyStr = keyStr + ret[source_field]
                    ret[field] = keyStr
                elif anchor:
                    # if anchor was supplied then use it
                    ret[field] = anchor
                elif field not in item:
                    # anchor was not supplied and field not in item - this is an error
                    self.logError(f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, section {section}, key:{anchor} is missing required field {field}")
                else:
                    # anchor was not supplied but field is in item - use the item value
                    ret[field] = item.get(field)

                # Immediately populate the qualified key field if it exists in schema
                qualified_field = field + 'Key'
                if qualified_field in schema and qualified_field not in ret and field in ret:
                    ret[qualified_field] = ret[field] + '/' + yamlFile
            else:
                if ftype == 'listkey':
                    # For singleEntryList, the list item value is passed as anchor, not in item dict
                    ret[field] = anchor

                    # Immediately populate the qualified key field if it exists in schema
                    qualified_field = field + 'Key'
                    if qualified_field in schema and qualified_field not in ret and field in ret:
                        ret[qualified_field] = ret[field] + '/' + yamlFile
                if ftype == 'contextKey':
                    # contextKey fields are automatically populated when their corresponding
                    # key/anchor/listkey field is processed (see immediate population after each type)
                    # If not already populated, this is a bug that needs investigation
                    if field not in ret:
                        node = self.schema.get_node(context + section)
                        source_info = node.get_context_key_source(field) if node else None
                        if source_info is not None:
                            base_field, base_ftype = source_info
                        else:
                            base_field, base_ftype = '<unknown>', 'unknown'
                        self.logError(f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, section {context}{section}, contextKey field '{field}' was not pre-populated by its base field '{base_field}' (type={base_ftype}). This is a bug in processYaml.")
                        exit(warningAndErrorReport())
                    # else: correctly pre-populated, no action needed
                if ftype == 'anchor':
                    # anchor: field value comes from YAML anchor, not from item data
                    # Used for collapsed tables where the key is the YAML structure, not a field
                    # For list tables with natural keys, anchor may be None - get value from item
                    if anchor is not None:
                        ret[field] = anchor
                    elif field in item:
                        # List table with natural key - get the key value from item data
                        ret[field] = item[field]

                    # Immediately populate the qualified key field if it exists in schema
                    qualified_field = field + 'Key'
                    if qualified_field in schema and qualified_field not in ret and field in ret:
                        ret[qualified_field] = ret[field] + '/' + yamlFile
                if ftype in {'required', 'subkey'}:
                    if field not in item:
                        self.logError(f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, section {section}, key:{anchor} is missing required field {field}")
                    ret[field] = item.get(field)
                if ftype in {'optional', 'optionalConst'}:
                    # note that its only optional in the input - hence get usage
                    default = self.schema.data['optionalDefault'].get(context+section+field, "")
                    ret[field] = item.get(field, default)
                if ftype=='outerkey' or ftype=='outerkeyKey' or ftype=='outer':
                    # outer key is for the nested case, we want to refer back to the entry we are nested within
                    ret[field] = outer[field]
                if ftype in {'const', 'optionalConst', 'param'}:
                    # Shared shape: ret[field] keeps the user-typed token
                    # (symbol or numeric literal); ret[field+'Key'] gets the
                    # qualified 'name/context' for symbolic references and ''
                    # for literals (and for the param-is-block-parameter case,
                    # where the value resolves per-instance via parameter
                    # bindings rather than a constant-table lookup).
                    qualKey = ""
                    if ftype == 'param':
                        # param accepts: a block parameter name, OR a constant/
                        # enum symbol, OR a numeric literal. The design element
                        # must belong to a block for the block-param path.
                        if field not in item:
                            self.logError(f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, section {section} {context}, key:{anchor} is missing required field {field}")
                        else:
                            ret[field] = item[field]
                            if 'block' in ret and self.checkIsParam(ret['block'], item[field], yamlFile):
                                pass  # block parameter; resolved per-instance, no qualKey
                            else:
                                resolved = self._parserResolver.qualifyKey(
                                    item[field], yamlFile, fatal=False)
                                if resolved is None:
                                    self.logError(
                                        f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, section {section} {context}, "
                                        f"key:{anchor} field {field}: '{item[field]}' is not a parameter "
                                        f"of block '{ret.get('block', '?')}' and is not declared as a "
                                        f"constant or enum in '{yamlFile}' or any file it includes.")
                                else:
                                    qualKey = resolved
                    elif ftype == 'const':
                        if field not in item:
                            self.logError(f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, section {section} {context}, key:{anchor} is missing required field {field}")
                        else:
                            ret[field] = item[field]
                            qualKey = self._parserResolver.qualifyKey(item[field], yamlFile)
                    else:  # optionalConst
                        if field in item:
                            qualKey = self._parserResolver.qualifyKey(ret[field], yamlFile)
                    ret[field+'Key'] = qualKey
                if ftype == 'typeStruct':
                    # Names a types or structures row; the parenthesised form fixes or selects the accepted kinds.
                    # Scoped like a plain foreign key. A list row has no anchor, so its key field identifies it.
                    rowId = anchor if anchor is not None else ret[self.schema.data['key'][context+section]]
                    where = f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, section {section} {context}, key:{rowId} field {field}"
                    ret[field] = item.get(field)
                    kinds = self.typeStructKinds(self.schema.data['typeStructKinds'][context+section+field], ret, where)
                    (ret[field+'Key'], ret[field+'Kind']) = self.resolveTypeStruct(ret[field], yamlFile, kinds, where)
                if ftype=='eval':
                    # value is either provided from eval statement or a named field if present
                    if field in item:
                        # named field is present, so use that
                        ret[field] = item[field]
                    elif 'eval' in item:
                        # Parse once into the resolved IR: bare $symbols become
                        # qualified keys, and unresolved symbols, real literals,
                        # and bad syntax are rejected here. This is the sole
                        # symbol-resolution gate for eval expressions.
                        try:
                            node = evalExpr.parse(
                                item['eval'],
                                qualify=lambda n: self._parserResolver.qualifyKey(n, yamlFile, fatal=False))
                        except evalExpr.EvalParseError as e:
                            self.logError(f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, section {section}, key:{anchor} "
                                          f"eval expression '{item['eval']}' is invalid: {e}")
                        else:
                            try:
                                ret[field] = evalExpr.evaluate(
                                    node,
                                    resolve=lambda k: self._parserResolver.value(
                                        k, label=f"eval token in {self.diagnosticLocation(yamlFile, ret.get('lc'))} key:{anchor}"))
                            except evalExpr.EvalEvalError as e:
                                self.logError(f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, section {section}, key:{anchor} "
                                              f"eval expression '{item['eval']}' failed: {e}")
                            # Persist the canonical IR serialization and stash the
                            # node for _constants (parameterizable detection,
                            # worst-case maxValue). evalCanonical precedes 'value'
                            # in the schema, so the generic optional-field pass has
                            # already defaulted it and will not clobber this write.
                            if 'evalCanonical' in schema:
                                ret['evalCanonical'] = evalExpr.unparse(node)
                                self._evalNodes[(yamlFile, anchor)] = node
                    else:
                        # Neither field nor eval provided - this is an error
                        self.logError(f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, section {section}, key:{anchor} must provide either '{field}' field or 'eval' expression")
                if ftype[:4]=='auto':
                    # auto fields are used to handle all the special cases and prevent processSimple becoming bloated
                    # hopefully this eases maintainance and makes adding new special cases simplier
                    # call the special case:
                    myAutoRet = getattr(self, self.schema.data['fnStr'][context+section+field])(section, anchor, item, field, yamlFile, ret)
                    # the special cases can create signle return field or multiple - detect and handle
                    if isinstance(myAutoRet, dict):
                        # our auto function returned multiple keys so add them all
                        ret.update(myAutoRet)
                    else:
                        # just a single field
                        ret[field] = myAutoRet
            validator = self.schema.data['validator'].get(context+section+field, None)
            if (ftype == 'optional' and ret[field]=="") or comboUnstated:
                # an unstated optional field, or a reference combo built from
                # one, has no value to validate
                validator = None
                # still need to add key field
                if field+'Key' in schema:
                    ret[field+'Key'] = ""
            if validator:
                # if we have a validator, we need to check if the value is valid in this context
                if 'values' in validator:
                    # the validator can be a simple list of valid options
                    if ret[field] not in validator['values']:
                        self.logError(f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, section {section}, key:{anchor} field {field}, {item[field]} is not in the allowed values: {', '.join(str(v).lower() if isinstance(v, bool) else str(v) for v in validator['values'])}")
                else:
                    # more complex validation necessary
                    # however we do have to avoid some special cases (for example _topInstance) which will by definition fail validation
                    if ret[field] not in self.dontValidate:
                        # Read on its own rather than defaulted to yamlFile, so a
                        # design file whose context key spells a scope name is not
                        # mistaken for that scope.
                        declaredScope = validator.get('scope')
                        # search for appropriate value within the yaml context allowed for this file
                        scope = declaredScope if declaredScope is not None else yamlFile
                        targetSection = validator['section']
                        if declaredScope == 'project':
                            # A direct hit in the owning project's bucket, not an
                            # include-chain walk: the bucket is not a context, so
                            # there is no chain and no _a2csystem fallback. A
                            # reference resolves in its own project or not at all,
                            # which lets two composed projects declare one name.
                            if yamlFile in self.specialContexts:
                                # Keyed in neither contextOwningProject nor any
                                # bucket, so the direct hit below would KeyError.
                                self.logError(
                                    f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, section {section}, "
                                    f"key:{anchor} field {field}, value {ret[field]} is referenced "
                                    f"from special context '{yamlFile}', which belongs to no "
                                    f"project. A scope: project reference resolves in the referring "
                                    f"row's owning project, so it cannot be declared on a section "
                                    f"parsed into a special context")
                            else:
                                owningProject = self.contextOwningProject[yamlFile]
                                varInfo = self.data[targetSection][owningProject].get(ret[field])
                                if varInfo:
                                    ret[field+'Key'] = varInfo[validator['field']] + '/' + owningProject
                                else:
                                    self.logError(
                                        f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, section {section}, "
                                        f"key:{anchor} field {field}, value {ret[field]} is not "
                                        f"declared in the {targetSection}: section of project "
                                        f"'{owningProject}' "
                                        f"({self.projectFileByName[owningProject]}); a "
                                        f"scope: project reference resolves only in its own "
                                        f"project's project file")
                        else:
                            (varInfo, varContext) = self.validateForeignKey(ret, context+section, field, scope)
                            if varInfo:
                                # as its valid we also need to capture the context key - ie what file did the referenced value come from
                                ret[field+'Key'] = varInfo[validator['field']] + '/' + varContext
                            else:
                                comboSources = self.schema.get_node(context+section).get_field(field).combo_sources
                                if comboSources:
                                    shown = ', '.join(f"{source}: {ret[source]}" for source in comboSources)
                                    # A combo FK matches component by component (validateForeignKey), so
                                    # name the components and list the target rows sharing all but the
                                    # last one: the names the author could have written.
                                    others = ', '.join(f"{c}: {ret[c]}" for c in comboSources[:-1])
                                    last = comboSources[-1]
                                    candidates = []
                                    for row, _ in self._rowsInScope(targetSection, scope):
                                        if all(row[c] == ret[c] for c in comboSources[:-1]):
                                            candidates.append(row[last])
                                    if candidates:
                                        hint = f"; {targetSection} rows with {others} declare {last}: {', '.join(candidates)}"
                                    else:
                                        hint = f"; no {targetSection} row has {others} at all"
                                else:
                                    shown = ret[field]
                                    # Surface likely include-scope mistakes by naming
                                    # already-loaded contexts that define the symbol.
                                    foundElsewhere = []
                                    for qualification, group in self.data.get(targetSection, {}).items():
                                        if isinstance(group, dict) and ret[field] in group:
                                            foundElsewhere.append(qualification)
                                    if foundElsewhere:
                                        whereDefined = ', '.join(sorted(foundElsewhere))
                                        hint = (f" but is defined in {whereDefined}; "
                                                f"add the defining file to the include: "
                                                f"chain of {scope}")
                                    else:
                                        hint = (f"; no {targetSection} row named '{ret[field]}' "
                                                f"was found in any context processed "
                                                f"before this one")
                                self.logError(f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, section {section}, key:{anchor} field {field}, value {shown} was not valid in context {scope}{hint}")
                    else:
                        # if this is a special value that should not be validated
                        ret[field+'Key'] = ret[field] + '/' + yamlFile
        if context+section in self.schema.data['post']:
            # if there is a post process function for this section, call it now
            funct = self.schema.data['post'][context+section]
            # getattr is used to call the function specified in the string funct in the self object
            ret = getattr(self, funct)(anchor, ret, yamlFile)

        return ret

    # AUTO SECTIONS begin here
    #
    #constants: constant: key, value: eval, desc: required, valueType: optional(uint)
    def _constants(self, itemkey, item, yamlFile):
        ret = self.processSimple('constants', itemkey, item, yamlFile)
        # constants require special section handling as we want to save the const's in dict to allow later
        if 'value' not in ret:
            self.logError(f"Processing constants in {self.diagnosticLocation(yamlFile, ret.get('lc'))} and constant:{itemkey} does not have a 'value' or 'eval' field")
        else:
            # Validate that the value matches the declared valueType
            declaredType = ret['valueType']
            val = ret['value']
            if declaredType == 'uint':
                if isinstance(val, float):
                    self.logError(f"In {self.diagnosticLocation(yamlFile, ret.get('lc'))}, constant '{itemkey}': valueType is 'uint' (default) but eval produced a float ({val}). "
                                  f"Use // for integer division, or set valueType: real")
                elif isinstance(val, int) and val < 0:
                    self.logError(f"In {self.diagnosticLocation(yamlFile, ret.get('lc'))}, constant '{itemkey}': valueType is 'uint' but value is negative ({val}). "
                                  f"Use valueType: int for signed constants")
            elif declaredType == 'int':
                if isinstance(val, float):
                    self.logError(f"In {self.diagnosticLocation(yamlFile, ret.get('lc'))}, constant '{itemkey}': valueType is 'int' but eval produced a float ({val}). "
                                  f"Use // for integer division in eval expressions")
            elif declaredType == 'real':
                # The integer symbolic-eval pipeline does not support real eval
                # expressions; a real constant must carry a literal 'value'.
                if 'eval' in item and 'value' not in item:
                    self.logError(f"In {self.diagnosticLocation(yamlFile, ret.get('lc'))}, constant '{itemkey}': valueType 'real' with an "
                                  f"'eval' expression is not supported; real constants must use a literal 'value'.")
        # Parameterizable constant propagation.
        # Determine if this constant is parameterizable, by:
        #   (a) derived: its eval expression references another parameterizable
        #       constant -> isParameterizable + maxValue auto-derived. This is
        #       the authoritative source whenever it applies; user must NOT
        #       hand-write maxValue on a derived constant.
        #   (b) direct: declared inside an ipParameters block, or user wrote a
        #       non-default maxValue on a literal-valued (non-eval) constant.
        # Referenced constants must already be finalized in self.data['constants'].
        ipActive = getattr(self, '_ipParametersActive', False)
        rawMaxValue = item.get('maxValue', 0)
        # Normalize maxValue to an integer and report malformed values before
        # downstream arithmetic or comparisons.
        userMaxProvided = rawMaxValue not in (0, None, '')
        if userMaxProvided:
            # Reject bool explicitly (bool is a subclass of int in Python).
            if isinstance(rawMaxValue, bool) or not isinstance(rawMaxValue, int):
                # Allow string forms of integers ("16", "0x10") for consistency
                # with how YAML often quotes hex; reject anything else.
                coerced = None
                if isinstance(rawMaxValue, str):
                    try:
                        coerced = int(rawMaxValue, 0)
                    except (TypeError, ValueError):
                        coerced = None
                if coerced is None:
                    self.logError(f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, constant '{itemkey}': "
                                  f"maxValue must be an integer, got "
                                  f"{type(rawMaxValue).__name__}={rawMaxValue!r}")
                    rawMaxValue = 0
                    userMaxProvided = False
                else:
                    rawMaxValue = coerced
        userMaxValue = rawMaxValue if userMaxProvided else 0
        userParamFlag = bool(item.get('isParameterizable', False))

        # The parsed eval IR (if this is an eval constant) was stashed by
        # processSimple keyed by (yamlFile, name).
        node = self._evalNodes.get((yamlFile, itemkey))

        derivedParam = False
        derivedMaxValue = 0
        if node is not None:
            label = f"constant '{itemkey}' in {self.diagnosticLocation(yamlFile, ret.get('lc'))}"
            # Symbol resolution only: if any referenced constant is
            # parameterizable, this constant is derived-parameterizable. No
            # value is computed in this walk.
            for symKey in evalExpr.symbolKeys(node):
                if self._parserResolver.lookupNamedRow(symKey, label)['isParameterizable']:
                    derivedParam = True
                    break
            if derivedParam:
                # Worst-case maxValue: evaluate the same tree, substituting each
                # referent's maxValue (parameterizable) or value (otherwise).
                try:
                    derivedMaxValue = evalExpr.evaluate(
                        node,
                        resolve=lambda k: self._parserResolver.maxValue(k, label))
                except evalExpr.EvalEvalError as e:
                    self.logError(f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, constant '{itemkey}' "
                                  f"maxValue evaluation failed: {e}")
                    derivedMaxValue = 0

        # Direct path applies only when there is no derived path: literal value
        # (no eval) inside ipParameters, user-set isParameterizable: true, or
        # any literal with explicit maxValue.
        directParam = (not derivedParam) and (bool(ipActive) or userParamFlag or userMaxProvided)

        if derivedParam:
            ret['isParameterizable'] = True
            ret['maxValue'] = derivedMaxValue
            if userMaxProvided:
                # Reject: user-supplied maxValue on a derived constant is
                # redundant at best and a likely consistency hazard at worst.
                self.logError(f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, constant '{itemkey}': "
                              f"maxValue is auto-derived from eval expression "
                              f"(=> {derivedMaxValue}); do not hand-write maxValue "
                              f"on derived parameterizable constants")
            if derivedMaxValue <= 0:
                self.logError(f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, constant '{itemkey}': "
                              f"derived maxValue must be > 0, got {derivedMaxValue}")
            if 'value' in ret and isinstance(ret['value'], (int, float)) and ret['value'] > derivedMaxValue:
                self.logError(f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, constant '{itemkey}': "
                              f"value ({ret['value']}) exceeds derived maxValue ({derivedMaxValue})")
        elif directParam:
            ret['isParameterizable'] = True
            # The coerced integer, not the raw field: a quoted YAML form ("0x10")
            # would otherwise reach the downstream sizing comparisons as text.
            ret['maxValue'] = userMaxValue
            if not userMaxProvided:
                # Direct parameterizable constant (ipParameters or explicit
                # isParameterizable: true) MUST declare maxValue. Without it
                # downstream worst-case sizing is meaningless.
                origin = ("declared in ipParameters" if ipActive
                          else "marked isParameterizable: true")
                self.logError(f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, constant '{itemkey}': "
                              f"{origin} but maxValue is missing; maxValue is "
                              f"required for parameterizable constants")
            else:
                # User-provided maxValue is authoritative for direct case.
                if userMaxValue <= 0:
                    self.logError(f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, constant '{itemkey}': "
                                  f"maxValue must be > 0 when parameterizable, got {userMaxValue}")
                if 'value' in ret and isinstance(ret['value'], (int, float)) and ret['value'] > userMaxValue:
                    self.logError(f"In file {self.diagnosticLocation(yamlFile, ret.get('lc'))}, constant '{itemkey}': "
                                  f"value ({ret['value']}) exceeds maxValue ({userMaxValue})")
        else:
            ret['isParameterizable'] = False
            # A non-parameterizable constant keeps no bound; state it as the same
            # integer type the parameterizable paths write, not the schema's
            # string default.
            ret['maxValue'] = 0

        return ret

    def _resolveWordLinesConst(self, row, resolver):
        """Resolve a memory/register row's wordLines constant entry.
        Handles both qualified-key (regular constant) and bare-name block-param
        cases, returning a constant entry dict or None for empty wordLines.
        Accepts a processed project row. `resolver` is supplied by the caller so
        this helper can be invoked both parse-time (passing the per-file
        `self._parserResolver`) and post-parse (passing a caller-owned
        ValueResolver, e.g. from calcAddresses).

        Lookup precedence:
          1. wordLinesKey qualified ('name/file') -> direct constant lookup
          2. wordLines is a literal int           -> synthesized non-param entry
          3. wordLines is a bare block param      -> that row's backing constant
             via blocksparams.paramSourceKey

        Bare-name misses are hard errors; searching every context risks picking
        a same-named constant from an unrelated block and would mask scope/typo
        errors.

        Returns None for empty wordLines only; non-empty symbolic wordLines must
        resolve to a constant row."""
        wlKey = row['wordLinesKey']
        if wlKey != '':
            return resolver.lookupNamedRow(wlKey, 'constant')
        # Bare-name (param) case: use the block-param row's backing constant key.
        wl = row['wordLines']
        if wl == '' or wl == 0:
            # Empty/default wordLines: caller decides (e.g. non-memory registers
            # have wordLines defaulted to 0). Surface as None rather than erroring.
            return None
        try:
            return {'value': int(wl), 'isParameterizable': False, 'maxValue': 0}
        except (TypeError, ValueError):
            pass
        blockKey = row['blockKey']
        blockRow = self.flatData['blocks'][blockKey]
        blockName = blockRow['block']
        ctx = blockRow['_context']
        blockParam = None
        for candidate in self.flatData['blocksparams'].values():
            if candidate['blockKey'] == blockKey and candidate['param'] == wl:
                blockParam = candidate
                break
        if blockParam is None:
            printError(f"In context '{ctx}', block '{blockName}': wordLines references "
                       f"'{wl}' but no block parameter named '{wl}' is declared "
                       f"in this block (typo, missing ipParameters entry, or "
                       f"scope violation).")
            exit(warningAndErrorReport())
        backingKey = blockParam['paramSourceKey']
        if backingKey not in self.flatData['constants']:
            # paramSource is a foreign key onto constants, so a block-param row
            # that exists always carries a resolved backing constant.
            printError(f"In context '{ctx}', block '{blockName}': wordLines param '{wl}' carries "
                       f"unresolved backing constant '{backingKey}'. This is a generator bug in "
                       f"_resolveWordLinesConst.")
            exit(warningAndErrorReport())
        return self.flatData['constants'][backingKey]

    def _post_add_enum(self, itemkey, item, yamlFile):
        if 'enumName' in item:
            if item['enumName'] in self.enums.get(yamlFile, {}):
                self.logError(f"Processing enums in {self.diagnosticLocation(yamlFile, item.get('lc'))} and enum:{itemkey} has duplicate enumName {item['enumName']}")
                exit(warningAndErrorReport())
            # Defensive check - value should have been validated in processSimple (eval field type)
            # If value is missing here, validation failed earlier
            if 'value' not in item:
                # This shouldn't happen if processSimple validation works correctly
                return item  # Skip adding incomplete enum
            if yamlFile not in self.enums:
                self.enums[yamlFile] = dict()
            self.enums[yamlFile][item['enumName']] = {'value': item['value'], 'type': item['type']}
            self.qualEnums[item['enumName']+'/'+yamlFile] = {'value': item['value'], 'type': item['type']}
        return item

    def _validateInterfaceStructures(self, itemkey, item, yamlFile):
        """Validate that every required interface_defs parameter has a
        corresponding structureType.

        A structureType's own validity (is it a declared parameter of the
        definition) and its bound kind (does it match that parameter's
        declared datatype) are both enforced already, by the typeStruct
        primitive resolving `structure:` (typeStruct(field,
        parameterDatatype)) and the `_auto_interfaceParameterDatatype`
        sibling it reads. This hook covers what neither can see: a required
        parameter with no structureType entry at all.
        """
        # Only validate if interface has interfaceType
        if 'interfaceType' not in item:
            return item

        intf_type = item['interfaceType']

        # Get the interface_defs for this interfaceType
        # Use yamlFile as context to allow user-defined interfaces, with _a2csystem as fallback
        (intf_def, intf_context) = self.lookupInScope('interface_defs', yamlFile, intf_type)

        if not intf_def:
            # If interface_defs not found, the interfaceType validation will catch this
            return item

        # Extract valid parameter names from interface_defs
        if 'parameters' not in intf_def:
            # No parameters defined, so no structure types are expected
            if item.get('structures'):
                self.logError(f"In file {self.diagnosticLocation(yamlFile, item.get('lc'))}, interface '{itemkey}' with interfaceType '{intf_type}' "
                            f"has structures defined, but interface_defs '{intf_type}' does not define any parameters")
            return item

        # Parameters marked optional may be left unbound by the declaring interface; they remain
        # valid structureTypes so an interface that does carry the payload is still accepted.
        required_params = {
            param_name for param_name, param_info in intf_def['parameters'].items()
            if not param_info['optional']
        }

        defined_structure_types = {
            struct_data['structureType']
            for struct_data in item.get('structures', {}).values()
            if 'structureType' in struct_data
        }

        missing_params = required_params - defined_structure_types
        if missing_params:
            missing_params_str = "', '".join(sorted(missing_params))
            self.logError(f"In file {self.diagnosticLocation(yamlFile, item.get('lc'))}, interface '{itemkey}' with interfaceType '{intf_type}': "
                        f"missing required structureType(s): '{missing_params_str}'. "
                        f"Every required parameter from interface_defs must have a corresponding structure.")

        return item

    def _post_validateInterface(self, itemkey, item, yamlFile):
        item = self._validateInterfaceStructures(itemkey, item, yamlFile)
        # A failed interfaceType foreign key has already been reported.
        if item['backpressure'] != '' and 'interfaceTypeKey' in item:
            self._validateBackpressureOverride(
                f"interface '{itemkey}'", item, item['interfaceType'],
                self.flatData['interface_defs'][item['interfaceTypeKey']], yamlFile)
        if item['multiCycleMode'] != '' and 'interfaceTypeKey' in item:
            # multicycle_types is optional, and an empty list is stored as absent.
            supported = self.flatData['interface_defs'][item['interfaceTypeKey']]['sc_channel'].get('multicycle_types', [])
            if not supported:
                # The channel of a type with no modes takes no mode argument,
                # so generation drops the setting.
                self.logWarning(f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, interface '{itemkey}' "
                                f"sets multiCycleMode: {item['multiCycleMode']}, which has no effect on "
                                f"interfaceType '{item['interfaceType']}', because it has no multi-cycle modes. "
                                f"Remove the setting.")
            elif item['multiCycleMode'] not in supported:
                self.logError(f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, interface '{itemkey}' "
                              f"sets multiCycleMode: {item['multiCycleMode']}, but interfaceType "
                              f"'{item['interfaceType']}' does not support it. "
                              f"Its multicycle_types are: {', '.join(supported)}.")
            elif item['multiCycleMode'] == 'api_list_tracker' and item['trackerType'] == '':
                # An api_list_tracker channel finds the tracker that holds
                # each burst only through trackerType.
                self.logError(f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, interface '{itemkey}' "
                              f"sets multiCycleMode: {item['multiCycleMode']} with no trackerType. This mode "
                              f"keeps each burst in a tracker's buffers, so it needs trackerType to name the tracker.")
        return item

    def _post_validatePortBackpressure(self, itemkey, item, yamlFile):
        # A failed interface foreign key has already been reported.
        if item['backpressure'] != '' and 'interfaceKey' in item:
            intfInfo = self.flatData['interfaces'][item['interfaceKey']]
            self._validateBackpressureOverride(
                f"block '{item['block']}' port '{itemkey}'", item, intfInfo['interfaceType'],
                self.flatData['interface_defs'][intfInfo['interfaceTypeKey']], yamlFile)
        return item

    def _validateBackpressureOverride(self, where, item, intfType, intfDef, yamlFile):
        """A design may lower an interface's backpressure only where its
        protocol lets the handshake go unused, and never above the protocol
        default."""
        value = item['backpressure']
        location = (f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, {where} "
                    f"sets backpressure: {str(value).lower()}")
        if intfDef['timing'] == 'fixed':
            self.logError(f"{location}, but interfaceType '{intfType}' has timing: fixed. "
                          f"A fixed-timing interface has no handshake to apply backpressure "
                          f"through. Remove backpressure:.")
        elif not intfDef['backpressure']['overridable']:
            self.logError(f"{location}, but interfaceType '{intfType}' declares backpressure "
                          f"overridable: false, so its consumer always honors the handshake. "
                          f"Remove backpressure:.")
        elif value and not intfDef['backpressure']['default']:
            self.logError(f"{location}, but interfaceType '{intfType}' defaults to backpressure: "
                          f"false, and a design may only lower the protocol default. "
                          f"Remove backpressure: or set it to false.")

    def _post_validateBlockAddressDecl(self, itemkey, item, yamlFile):
        """Validate block-level address/register declaration invariants
        that the schema engine cannot express."""
        if item.get('registerPorts') and item.get('addressBlock'):
            self.logError(
                f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, block '{itemkey}' declares both "
                f"registerPorts: and addressBlock:; these are mutually exclusive."
            )
        registerPorts = item.get('registerPorts') or {}
        if len(registerPorts) > 1:
            names = "', '".join(sorted(registerPorts.keys()))
            self.logError(
                f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, block '{itemkey}' declares multiple "
                f"registerPorts: entries ('{names}'). Blocks support exactly "
                f"one register-bus ingress."
            )
        return item

    def _post_validateRegisterPortInterface(self, itemkey, item, yamlFile):
        """Confirm the row's interface resolves to an interface_defs
        entry with addressBus: true."""
        intfInfo = self.flatData['interfaces'][item['interfaceKey']]
        intfDef = self.flatData['interface_defs'][intfInfo['interfaceTypeKey']]
        if not intfDef['addressBus']:
            self.logError(
                f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, registerPorts port "
                f"'{item['port']}' references interface "
                f"'{item['interface']}' whose interfaceType "
                f"'{intfInfo['interfaceType']}' is not marked "
                f"addressBus: true."
            )
        return item

    def _post_registerAddressBlock(self, itemkey, item, yamlFile):
        """Register the per-block addressBlock: declaration into the
        AddressGroups counter state consumed by address allocation and
        firmware-header generation. itemkey is the owning block name
        (passed by processSubTable for dataGroup tables).

        The registry is keyed on (declaring project, group name): a group name is
        owned by the project owning the declaring YAML file, so two independently
        authored projects may each name their group 'top' and still compose.
        Ownership is assigned before processYamls, so it is parse-time safe."""
        group = item['addressGroup']
        projectName = self.contextOwningProject[yamlFile]
        groupKey = (projectName, group)

        if 'AddressGroups' not in self.counterGroup:
            self.counterGroup['AddressGroups'] = OrderedDict()
        if 'AddressGroups' not in self.counterGroupControl:
            self.counterGroupControl['AddressGroups'] = OrderedDict()
        if 'AddressGroups' not in self.counterData:
            self.counterData['AddressGroups'] = OrderedDict()
        if not isinstance(self.addressControl, dict):
            self.addressControl = OrderedDict()
        if 'AddressGroups' not in self.addressControl:
            self.addressControl['AddressGroups'] = OrderedDict()

        if groupKey in self.counterGroupControl['AddressGroups']:
            prior = self.counterGroupControl['AddressGroups'][groupKey]
            self.logError(
                f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, addressGroup '{group}' declared on "
                f"block '{itemkey}' duplicates a prior addressBlock: "
                f"declaration on block '{prior['_declaringBlock']}' "
                f"in {prior['_declaringFile']}, both in project "
                f"'{projectName}'. "
                f"Each addressGroup may have at most one router-block "
                f"declaration within a project."
            )
            return item

        # The model and RTL decoders select a slot from address bits, so a
        # non-power-of-two value aliases or misroutes slots.
        for field, fmt in (('maxAddressSpaces', str), ('addressIncrement', hex)):
            value = item[field]
            if value <= 0 or value & (value - 1):
                suggest = f" Use {fmt(1 << (value - 1).bit_length())}." if value > 0 else ""
                self.logError(
                    f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, addressBlock: "
                    f"of block '{itemkey}' (addressGroup '{group}') sets {field} "
                    f"{fmt(value)}, which is not a power of two. The decoder selects "
                    f"an address space from address bits.{suggest}"
                )

        # varTypeContext = yamlFile scopes varType resolution to the
        # router block's own YAML file.
        groupRow = OrderedDict()
        groupRow['addressIncrement'] = item['addressIncrement']
        groupRow['maxAddressSpaces'] = item['maxAddressSpaces']
        groupRow['varType'] = item['varType']
        groupRow['varTypeContext'] = yamlFile
        groupRow['enumPrefix'] = item['enumPrefix']
        groupRow['upstreamPort'] = item['upstreamPort']
        groupRow['registerDecoderPort'] = item['registerDecoderPort']
        groupRow['_declaringBlock'] = itemkey
        groupRow['_declaringFile'] = yamlFile

        self.counterGroup['AddressGroups'][groupKey] = 0
        self.counterGroupControl['AddressGroups'][groupKey] = groupRow
        self.counterData['AddressGroups'][groupKey] = OrderedDict()
        self.addressControl['AddressGroups'][groupKey] = groupRow

        return item

    #interfaces: interface: key, interfaceType: required, desc: required, structname: subkey,  structureType: auto,
    def _interfaces(self, itemkey, item, yamlFile):
        # handle simple stuff first
        ret = self.processSimple('interfaces', itemkey, item, yamlFile)
        #self.addRecord('interfaces', yamlFile, itemkey, ret, self.schema['interfaces'])
        # handle nested
        intfSchema = self.schema.data['interfaces']['structures']
        attrib = self.schema.data['attrib'].get('interfacesstructures')
        subItems = ret['structures'].copy()
        if ('required' in attrib) and (not subItems):
            self.logError(f"Processing interfaces in {yamlFile} and interface:{itemkey} does not have any structures to define the interface")

        ret['structures'] = OrderedDict()
        for subkey, subItem in subItems.items():
            ret['structures'][subkey] = self.processSimple('interfaces', subkey, subItem, yamlFile, schema=intfSchema)
            #self.addRecord('interfacesstructures', yamlFile, itemkey, ret, self.schema['interfacesstructures'])
        return ret

    def _post_alignStructure(self, itemkey, item, yamlFile):
        # A field with align N starts on a multiple of N counted from bit 0, the
        # last field. Padding goes directly below it, numbered from bit 0 upward.
        varsNode = self.schema.get_node('structuresvars')
        varschema = varsNode.get_fields_dict()
        placed = []
        bitpos = 0
        padCount = 0
        padWidth = 0
        belowIsParameterizable = False
        for var, varData in reversed(item['vars'].items()):
            where = f"In {self.diagnosticLocation(yamlFile, varData.get('lc'))}, structure '{itemkey}' field '{var}'"
            if not str(varData['align']).isdigit():
                self.logError(f"{where}: align {varData['align']!r} must be a non-negative integer bit count.")
            align = int(varData['align'])
            if align > 1:
                if belowIsParameterizable:
                    self.logError(f"{where}: align {align} cannot place this field, because a field below it has a "
                                  f"parameterizable width and moves it with the variant. Declare the "
                                  f"parameterizable fields above this one, or remove align.")
                # A padding field is at most 64 bits, so a wider gap takes several.
                pad = -bitpos % align
                while pad:
                    padName = f"reserved{padCount}"
                    if padName in item['vars']:
                        self.logError(f"{where}: align {align} adds padding field '{padName}', which the structure "
                                      f"already declares. Rename the declared field.")
                    chunk = min(pad, 64)
                    padItem = {'entryType': 'Reserved', 'width': chunk}
                    padRow = self.processSimple('vars', padName, padItem, yamlFile, schema=varschema,
                                                context='structures', outer=item)
                    self.data['structuresvars'][yamlFile][padRow[varsNode.storage_key_field]] = padRow
                    self.addFlatRecord('structuresvars', padRow)
                    placed.append((padName, padRow))
                    padCount += 1
                    padWidth += chunk
                    bitpos += chunk
                    pad -= chunk
            placed.append((var, varData))
            bitpos += self._parserResolver.varWidth(varData, field_name=f"structure '{itemkey}' field '{var}'")
            belowIsParameterizable = (belowIsParameterizable
                                      or self._structVarIsParameterizable(itemkey, var, varData, yamlFile, item))
        if padWidth:
            item['vars'] = OrderedDict(reversed(placed))
            item['width'] += padWidth
            if item['isParameterizable']:
                item['maxBitwidth'] += padWidth
        return item

    def _specialStructures(self, itemkey, item, yamlFile):
        # A copy of the base structure, padding included, under the entry's own name.
        ret = self.processSimple('specialStructures', itemkey, item, yamlFile)
        (varInfo, varContext) = self.lookupInScope('structures', yamlFile, ret['baseStruct'])
        if not varInfo:
            self.logError(f"Processing specialStructures in {yamlFile} and entry:{itemkey} does not reference valid baseStruct")
            exit(warningAndErrorReport())

        newStruct = OrderedDict(varInfo)
        newStruct['_context'] = yamlFile
        newStruct['structure'] = ret['structure']
        newStruct['structureKey'] = ret['structureKey']
        varsNode = self.schema.get_node('structuresvars')
        keyField = varsNode.storage_key_field
        newStruct['vars'] = OrderedDict()
        for var, varRow in varInfo['vars'].items():
            varCopy = dict(varRow, structure=ret['structure'], structureKey=ret['structureKey'])
            varCopy[keyField] = ''.join(varCopy[source] for source in varsNode.combo_key_sources_qualified)
            varCopy[varsNode.storage_key_field_qualified] = varCopy[keyField] + '/' + yamlFile
            newStruct['vars'][var] = varCopy
            self.data['structuresvars'].setdefault(yamlFile, OrderedDict())[varCopy[keyField]] = varCopy
            self.addFlatRecord('structuresvars', varCopy)
        self.data["structures"].setdefault(yamlFile, OrderedDict())[itemkey] = newStruct
        self.addFlatRecord("structures", newStruct)
        self.addRecord("structures", yamlFile, itemkey, newStruct, self.schema.data['schema']["structures"])
        return ret

    def _encoders(self, itemkey, item, yamlFile):
        # process the data entry piece
        ret = self.processSimple('encoders', itemkey, item, yamlFile)
        # handle enum defaults
        if ret['enumType']=="":
            ret['enumType'] = itemkey+"TypeT"
        if ret['enumPrefix'] == "":
            ret['enumPrefix'] = itemkey.upper()+"_TYPE_"
        encoderType = ret['encoderType']
        newEncoderType = OrderedDict()
        newEncoderType['lc'] = ret['lc']
        newEncoderType['desc'] = ret['encoderTypeDesc']
        newEncoderType['width'] = ret['encoderTypeWidth']
        encoderTypeBits = self._parserResolver.value(
            newEncoderType['width'],
            label=f"encoder '{itemkey}' encoderTypeWidth")
        # split off the items for further processing and later adding back in
        encoderItems = ret['items']
        ret['items'] = OrderedDict()

        # sort keys in decending size based on numBits
        numBits = dict() # store the lookups
        for item in encoderItems:
            numBits[item] = self._parserResolver.value(
                encoderItems[item]['numBits'],
                label=f"encoder '{itemkey}' item '{item}' numBits")

        sortedItemKeys = sorted(encoderItems, key=lambda x: (numBits[x]), reverse=True)
        startValue = 0
        itemOrder = 0
        inverter = 0
        if not ret['zeroBased']:
            inverter = (1 << encoderTypeBits) - 1
        for item in sortedItemKeys:
            #copy the item over. note that as we care about the order we are copying the source items one at a time
            ret['items'][item] = encoderItems[item]
            ret['items'][item]['itemOrder'] = itemOrder
            itemOrder = itemOrder + 1
            # encodingValue are the bits above the field based on the number of bits in the field
            # note that we dont know how many bits in total the encoder needs just yet
            ret['items'][item]['encodingValue'] = (startValue ^ inverter) & ~((1 << numBits[item]) - 1)
            startValue = startValue + (1 << numBits[item])
        if startValue > (1 << encoderTypeBits):
            self.logError(f"Processing encoders in {yamlFile} and encoder:{itemkey} need more bits than the encoder type:{ret['encoderType']} can hold")
            exit(warningAndErrorReport())
        ret['totalBits'] = encoderTypeBits
        ret['encodeMax'] = startValue-1
        # generate new type to hold the enum and optional constants
        # iterate through the items to generate dictionary to allow the type to be generated
        newType = OrderedDict()
        newType['lc'] = ret['lc']
        newType['enum'] = list()
        newConstants = OrderedDict()
        addConstants = False
        baseConstPrefix = ret['baseConstPrefix']
        if baseConstPrefix != "":
            addConstants = True
        if ret['enumDesc'] == "":
            newType['desc'] = f"Type of {itemkey} (auto generated from encoder section)"
        else:
            newType['desc'] = ret['enumDesc']

        for item in sortedItemKeys:
            thisEnum = OrderedDict()
            # add the type
            thisEnum['enumName'] = ret['enumPrefix']+item.upper()
            thisEnum['desc'] = ret['items'][item]['desc']
            thisEnum['value'] = ret['items'][item]['itemOrder']
            newType['enum'].append(thisEnum)
            if addConstants:
                newConstants[baseConstPrefix+item.upper()] = {'value': ret['items'][item]['encodingValue'], 'desc': 'base value for ' + ret['items'][item]['desc'], 'lc': ret['lc'] }
        if not ret['zeroBased'] and ret['extendedRangeItem'] != "":
            thisEnum = OrderedDict()
            # add the type
            thisEnum['enumName'] = ret['enumPrefix']+ret['extendedRangeItem'].upper()
            thisEnum['desc'] = ret['extendedRangeDesc']
            thisEnum['value'] = itemOrder
            newType['enum'].append(thisEnum)
        newSections = {'types': {ret['enumType']: newType, encoderType: newEncoderType}}
        if addConstants:
            newSections['constants'] = newConstants
        self.processSingleFile(yamlFile, newSections)
        #newTypeProcessed = self.processSimple('types', ret['enumType'], newType, yamlFile)
        #self.data["types"][yamlFile][ret['enumType']] = newTypeProcessed
        #self.addRecord("types", yamlFile, ret['enumType'], newTypeProcessed, self.schema.data['schema']["types"])



        return ret

    # algorithm for special portname convention
    def _auto_variantProjectName(self, section, itemkey, item, field, yamlFile, processed):
        # Declaring project of a variant binding row: the project that owns the
        # row's context file. Populated from the authoritative ownership map
        # assigned at the end of readRaw (before section auto-fields run), so it
        # is parse-time safe. On a monolithic build every context resolves to the
        # root PROJECTNAME, so this projectName key dimension is uniform.
        return self.contextOwningProject[yamlFile]

    def _auto_portName(self, section, itemkey, item, field, yamlFile, processed):
        return(getPortChannelName(item))

    # algorithm for special portname convention
    def _auto_instancePortName(self, section, itemkey, item, field, yamlFile, processed):
        return(getPortChannelName(item, "instancePort"))

    # handle structure auto sensing of type
    def _auto_entryType(self, section, itemkey, item, field, yamlFile, processed):
        subStruct = item.get("subStruct", "")
        varType = item.get("varType", "")
        entryType = item.get("entryType", "")
        where = (f"In {self.diagnosticLocation(yamlFile, processed.get('lc'))}, "
                 f"structure '{processed['structure']}' field '{itemkey}'")
        if entryType == "Reserved":
            for sizing in ('align', 'varType', 'subStruct', 'arraySize'):
                if sizing in item:
                    self.logError(f"{where}: a Reserved field takes its size from width alone, not {sizing}. "
                                  f"Remove {sizing} and give the bit count in width.")
            width = item.get('width')
            if not isinstance(width, int) or isinstance(width, bool) or width <= 0:
                self.logError(f"{where}: a Reserved field needs width, a positive integer bit count, "
                              f"for example {{entryType: Reserved, width: 4}}.")
            if width > 64:
                self.logError(f"{where}: Reserved width {width} is over 64 bits. Split it into "
                              f"several Reserved fields of at most 64 bits each.")
            return {'entryType': 'Reserved', 'desc': item.get('desc', 'Reserved')}
        if 'width' in item:
            self.logError(f"{where}: width sizes a Reserved field only. Size this field with varType "
                          f"or subStruct, and place it with align.")
        # need to figure out what has been specified
        if subStruct:
            ret = "NamedStruct"
        elif varType:
            ret = "NamedType"
        else:
            # for named var we have to perform the validation as its outside the capabilities of simple section
            (varInfo, varContext) = self.lookupInScope('variables', yamlFile, itemkey)
            if not varInfo:
                #it was neither
                self.logError(f"reference {itemkey} in structure does not reference a valid variable definition in this context {self.diagnosticLocation(yamlFile, item.lc)}")

            ret = { 'varType': varInfo.get('type'),
                    'varTypeKey': varInfo.get('typeKey'),
                    'desc' : varInfo.get('desc'),
                    'entryType': "NamedVar",
                    'lc' : varInfo.get('lc')}
        return ret


    def _auto_paramSource(self, section, itemkey, item, field, yamlFile, processed):
        # A block param names the ipParameters constant it uses, so the source
        # name is the param's own name. The field's foreign key then resolves it
        # through this row's include chain and writes the backing constant's
        # qualified key into paramSourceKey.
        return processed['param']

    def _auto_container(self, section, itemkey, item, field, yamlFile, processed):
        # The root project's topInstance: a child project's instance of the same
        # name is an ordinary instance.
        isTop = (itemkey == self.topInstance
                 and yamlFile not in self.specialContexts
                 and self.contextOwningProject[yamlFile] == self.config.getConfig('PROJECTNAME'))
        if field not in item:
            location = self.diagnosticLocation(yamlFile, processed.get('lc'))
            if isTop:
                self.logError(
                    f"In {location}, topInstance '{itemkey}' declares no container: "
                    f"field. The topInstance is the topmost instance, so its container "
                    f"is its own block (container: {item['instanceType']}).")
            else:
                self.logError(
                    f"In {location}, instance '{itemkey}' declares no container: field. "
                    f"Every instance other than the topInstance names the block that "
                    f"contains it in container:.")
        ret = item[field]
        if not isTop:
            if ret == "_topInstance":
                self.logError(
                    f"In {self.diagnosticLocation(yamlFile, processed.get('lc'))}, instance "
                    f"'{itemkey}' declares container '_topInstance'. '_topInstance' is "
                    f"reserved for the topInstance; name the block that contains "
                    f"'{itemkey}' in container:.")
            return ret
        if ret != item['instanceType']:
            self.logError(
                f"In {self.diagnosticLocation(yamlFile, processed.get('lc'))}, topInstance "
                f"'{itemkey}' declares container '{ret}'. The topInstance is the topmost "
                f"instance, so its container is its own block (container: "
                f"{item['instanceType']}); point topInstance at the root of the hierarchy.")
        # The topInstance's self-reference container becomes the _topInstance root marker.
        return "_topInstance"

    def _auto_addressGroup(self, section, itemkey, item, field, yamlFile, processed):
        # A group reference resolves to the group of that name declared in the
        # project owning the referring file; a group name is never shared across
        # project boundaries. The stored value stays the bare authored name.
        ret=item.get(field, None)
        if ret:
            projectName = self.contextOwningProject[yamlFile]
            groups = self.counterGroup.get('AddressGroups', {})
            if (projectName, ret) not in groups:
                # A declaration registers as its own file is parsed and files are
                # processed in include-dependency order, so this list covers only
                # the declarations parsed so far - it is not a build-wide census
                # and its absence proves nothing.
                declaredSoFar = sorted({key[0] for key in groups if key[1] == ret})
                alsoDeclared = (f" Projects declaring a group named '{ret}' parsed "
                                f"so far in this build: {declaredSoFar}."
                                if declaredSoFar else "")
                self.logError(f"In {self.diagnosticLocation(yamlFile, item.lc)}, '{itemkey}' referenced "
                              f"address group '{ret}', which project "
                              f"'{projectName}' does not declare. An addressGroup: "
                              f"reference resolves only within the project owning the "
                              f"referring file, so the group needs an addressBlock: "
                              f"declaration on a router block in that project."
                              f"{alsoDeclared}")
        return ret

    def _auto_addressID(self, section, itemkey, item, field, yamlFile, processed):
        #note that even if specified in instances section, will be overridden
        addressControlFields = {'addressGroup': None, 'addressID': None, 'addressMultiples': None, 'instanceGroup': None, 'instanceID': None}
        ret = None
        if processed[self.counterReverseField[section+'addressGroup']] is not None:
            group = processed[self.counterReverseField[section+'addressGroup']]
            # the reference resolved within the referring file's own project, so
            # the counter it advances is that project's group
            groupKey = (self.contextOwningProject[yamlFile], group)
            counter = self.counterGroup['AddressGroups'][groupKey]
            base = counter * self.addressControl['AddressGroups'][groupKey]['addressIncrement']
            ret = {
                field: counter,
                'offset': base
            }
            self.counterGroup['AddressGroups'][groupKey] = counter + processed[self.counterReverseField[section+'addressMultiples']]
            if self.counterGroup['AddressGroups'][groupKey] > self.addressControl['AddressGroups'][groupKey]['maxAddressSpaces']:
                self.logError(f"In {self.diagnosticLocation(yamlFile, item.lc)}, '{itemkey}' we ran out of address space, check your maxAddressSpaces: in AddressControl file")
        return ret

    def _auto_instanceGroup(self, section, itemkey, item, field, yamlFile, processed):
         # this field needs to be one of the valid InstanceGroups defined in the addressControl file
        ret=item.get(field, None)
        if not ret:
            # if not specified, use the default group
            ret = 'default'
        if ret not in self.counterGroup.get('InstanceGroups', {}):
            self.logError(f"In {self.diagnosticLocation(yamlFile, item.lc)}, '{itemkey}' referenced a non existant instance group {ret}")
        return ret

    def _auto_instanceID(self, section, itemkey, item, field, yamlFile, processed):
          #note that even if specified in instances section, will be overridde
        if not self.counterGroup.get(section+'InstanceGroups', None):
            group = 'default'
            if not 'InstanceGroups' in self.counterGroup:
                self.counterGroup['InstanceGroups'] = dict()
            self.counterGroup['InstanceGroups'][group] = 0
        else:
            group = item[self.counterReverseField[section+'instanceGroup']]
        ret = self.counterGroup['InstanceGroups'][group]
        self.counterGroup['InstanceGroups'][group] = ret + 1
        return ret

    # def _auto_registerLeafInstance(self, section, itemkey, item, field, yamlFile, processed):
    #     # registerLeafInstance is not enabled by default.
    #     ret = item.get(field, None)
    #     return ret

    def _auto_addressMultiples(self, section, itemkey, item, field, yamlFile, processed):
          #note that even if specified in instances section, will be overridde
        ret=item.get(field, 1)
        return ret

    def _post_validateTypeWidth(self, itemkey, item, yamlFile):
        """Validate type width fields after processing.

        Enforces:
        - Exactly one of width, widthLog2, widthLog2minus1 must be specified (unless enum provides width)
        - Resolved width must be non-zero
        - Float constants are not valid as widths
        - Signed log2-derived widths include sign bit adjustment (+1)
        """
        # Count which width fields are specified (non-empty)
        hasWidth = item['width'] != ''
        hasWidthLog2 = item['widthLog2'] != ''
        hasWidthLog2minus1 = item['widthLog2minus1'] != ''
        widthCount = sum([hasWidth, hasWidthLog2, hasWidthLog2minus1])

        if widthCount > 1:
            self.logError(f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, type '{itemkey}' specifies multiple width fields. "
                          f"Only one of width, widthLog2, widthLog2minus1 may be specified")
            return item

        enum = item.get('enum', None)
        enumMax = 1
        if enum:
            for val, valItem in enum.items():
                if 'value' not in valItem:
                    self.logError(f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, type '{itemkey}' enum entry missing 'value' field")
                    return item
                valActual = self._parserResolver.value(
                    valItem['value'],
                    label=f"enum '{val}' value",
                    source=item)
                if valActual < 0:
                    self.logError(f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, type '{itemkey}' enum '{val}' has negative value ({valActual}), but signed enums are not supported")
                    return item
                enumMax = max(enumMax, valActual)

        if widthCount == 0:
            # No explicit width — derive from enum values if available.
            if enum:
                item['width'] = int(enumMax).bit_length()
            else:
                self.logError(f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, type '{itemkey}' is missing width — must specify one of width, widthLog2, or widthLog2minus1 (or provide an enum)")
                return item

        # Validate the specified width field resolves to a non-zero integer
        if hasWidth:
            widthField = 'width'
        elif hasWidthLog2:
            widthField = 'widthLog2'
        else:
            widthField = 'widthLog2minus1' if hasWidthLog2minus1 else 'width'  # width for enum-derived case

        # Resolve the raw value to an integer
        rawValue = item[widthField]
        n = self._parserResolver.value(
            rawValue,
            label=widthField,
            source=item)

        # Compute the actual bit width
        isSigned = bool(item.get('isSigned', False))
        if hasWidthLog2:
            if n < 0:
                self.logError(f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, type '{itemkey}' widthLog2 resolves to negative value ({n}), which is not valid")
                return item
            computedWidth = n.bit_length()
            if isSigned:
                computedWidth += 1
        elif hasWidthLog2minus1:
            if n <= 0:
                self.logError(f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, type '{itemkey}' widthLog2minus1 resolves to {n}, "
                              f"which is not valid (requires a positive value to index 0..N-1)")
                return item
            computedWidth = (n - 1).bit_length()
            if isSigned:
                computedWidth += 1
        else:
            computedWidth = n

        if computedWidth == 0:
            self.logError(f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, type '{itemkey}' {widthField} resolves to zero width, which is not valid")
        elif enum and computedWidth < int(enumMax).bit_length():
            self.logError(f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, type '{itemkey}' {widthField} resolves to a {computedWidth}-bit width, "
                          f"but its largest enum value {enumMax} needs {int(enumMax).bit_length()} bits")

        # Parameterizable type propagation.
        # Two paths to be parameterizable:
        #   (a) direct: declared inside ipParameters block, user explicitly set
        #       isParameterizable: true, or user wrote a non-default maxBitwidth.
        #   (b) derived: width/widthLog2/widthLog2minus1 references a
        #       parameterizable constant.
        ipActive = getattr(self, '_ipParametersActive', False)
        rawMaxBitwidth = item.get('maxBitwidth', 0)
        userMaxBitwidthProvided = rawMaxBitwidth not in (0, None, '', '0')
        if userMaxBitwidthProvided:
            if isinstance(rawMaxBitwidth, bool):
                self.logError(f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, type '{itemkey}': "
                              f"maxBitwidth must be an integer, got "
                              f"bool={rawMaxBitwidth!r}")
                return item
            try:
                userMaxBitwidth = int(rawMaxBitwidth, 0) if isinstance(rawMaxBitwidth, str) else int(rawMaxBitwidth)
            except (TypeError, ValueError):
                self.logError(f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, type '{itemkey}': "
                              f"maxBitwidth must be an integer, got "
                              f"{type(rawMaxBitwidth).__name__}={rawMaxBitwidth!r}")
                return item
            if isinstance(rawMaxBitwidth, float) and rawMaxBitwidth != userMaxBitwidth:
                self.logError(f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, type '{itemkey}': "
                              f"maxBitwidth must be an integer, got "
                              f"float={rawMaxBitwidth!r}")
                return item
            item['maxBitwidth'] = userMaxBitwidth
        else:
            userMaxBitwidth = 0
        userParamFlag = bool(item.get('isParameterizable', False))
        directParam = bool(ipActive) or userParamFlag or userMaxBitwidthProvided

        # Identify referenced constant. It must already be finalized.
        derivedParam = False
        derivedMaxBitwidth = 0
        widthMode = None
        if hasWidth:
            widthMode = 'width'
        elif hasWidthLog2:
            widthMode = 'widthLog2'
        elif hasWidthLog2minus1:
            widthMode = 'widthLog2minus1'
        if widthMode:
            qualKey = item.get(widthMode + 'Key', '')
            if qualKey:
                refConst = self._parserResolver.lookupNamedRow(qualKey, 'constant')
                if refConst and refConst.get('isParameterizable'):
                    derivedParam = True
                    refMax = refConst.get('maxValue', 0) or 0
                    if widthMode == 'widthLog2':
                        derivedMaxBitwidth = int(refMax).bit_length()
                        if isSigned:
                            derivedMaxBitwidth += 1
                    elif widthMode == 'widthLog2minus1':
                        if refMax > 0:
                            derivedMaxBitwidth = int(refMax - 1).bit_length()
                        else:
                            derivedMaxBitwidth = 0
                        if isSigned:
                            derivedMaxBitwidth += 1
                    else:  # width
                        derivedMaxBitwidth = int(refMax)

        if directParam or derivedParam:
            item['isParameterizable'] = True
            if directParam and userMaxBitwidthProvided:
                # User-provided maxBitwidth takes precedence (worst case).
                # When the width references a parameterizable constant the type
                # can be as wide as that constant's maxValue, so the floor is the
                # worst-case derived width, not just the nominal resolved width;
                # otherwise it must at least cover the resolved width.
                if userMaxBitwidth <= 0:
                    self.logError(f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, type '{itemkey}': "
                                  f"maxBitwidth must be > 0 when parameterizable, got {userMaxBitwidth}")
                requiredFloor = (derivedMaxBitwidth
                                 if (derivedParam and derivedMaxBitwidth > 0)
                                 else computedWidth)
                if userMaxBitwidth < requiredFloor:
                    self.logError(f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, type '{itemkey}': "
                                  f"maxBitwidth ({userMaxBitwidth}) is less than the "
                                  f"worst-case width ({requiredFloor}) implied by its "
                                  f"parameterizable width")
                # already in item['maxBitwidth']
            elif directParam:
                # ipParameters type or user-set isParameterizable: true with no
                # explicit maxBitwidth. Accept only when a derived path supplies
                # one; otherwise hard-error (silently falling back to the nominal
                # width would cause downstream worst-case sizing to under-allocate).
                if derivedParam and derivedMaxBitwidth > 0:
                    item['maxBitwidth'] = derivedMaxBitwidth
                else:
                    origin = ("declared in ipParameters" if ipActive
                              else "marked isParameterizable: true")
                    self.logError(f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, type '{itemkey}': "
                                  f"{origin} but maxBitwidth is missing and "
                                  f"the {widthMode or 'width'} expression does not "
                                  f"reference a parameterizable constant; "
                                  f"explicit maxBitwidth is required")
                    return item
            elif derivedParam:
                # Pure derived case
                item['maxBitwidth'] = derivedMaxBitwidth
                if derivedMaxBitwidth < computedWidth:
                    self.logError(f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, type '{itemkey}': "
                                  f"derived maxBitwidth ({derivedMaxBitwidth}) is less than width ({computedWidth})")
        else:
            item['isParameterizable'] = False
            # leave maxBitwidth as 0

        return item

    def _auto_structWidth(self, section, itemkey, item, field, yamlFile, processed):
        width = 0
        for var, varinfo in processed['vars'].items():
            width = width + self._parserResolver.varWidth(
                varinfo,
                field_name=f"structure '{itemkey}' field '{var}'")
        return (width)

    def _auto_structIsParameterizable(self, section, itemkey, item, field, yamlFile, processed):
        # A structure is parameterizable iff any field references a
        # parameterizable type, sub-structure, or array-size constant.
        return any(self._structVarIsParameterizable(itemkey, var, varinfo, yamlFile, processed)
                   for var, varinfo in processed['vars'].items())

    def _structVarIsParameterizable(self, itemkey, var, varinfo, yamlFile, processed):
        # Type field
        varTypeKey = varinfo['varTypeKey']
        if varTypeKey and '/' in varTypeKey:
            tEntry = self._rowByQualifiedKey('types', varTypeKey)
            if tEntry['isParameterizable']:
                return True
        elif varTypeKey:
            printError(f"Internal error: structure '{itemkey}' in {self.diagnosticLocation(yamlFile, processed.get('lc'))} "
                       f"has malformed varTypeKey '{varTypeKey}' for field '{var}' "
                       f"(expected 'name/yamlFile').")
            exit(warningAndErrorReport())
        # Sub-structure
        subKey = varinfo['subStructKey']
        if subKey and '/' in subKey:
            sEntry = self._rowByQualifiedKey('structures', subKey)
            if sEntry['isParameterizable']:
                return True
        elif subKey:
            printError(f"Internal error: structure '{itemkey}' in {self.diagnosticLocation(yamlFile, processed.get('lc'))} "
                       f"has malformed subStructKey '{subKey}' for field '{var}' "
                       f"(expected 'name/yamlFile').")
            exit(warningAndErrorReport())
        # Array size: arraySizeKey may be qualified ('NAME/file')
        arrKey = varinfo['arraySizeKey']
        if arrKey and '/' in arrKey:
            cEntry = self._parserResolver.lookupNamedRow(arrKey, 'constant')
            if cEntry['isParameterizable']:
                return True
        elif arrKey:
            printError(f"Internal error: structure '{itemkey}' in {self.diagnosticLocation(yamlFile, processed.get('lc'))} "
                       f"has malformed arraySizeKey '{arrKey}' for field '{var}' "
                       f"(expected 'name/yamlFile').")
            exit(warningAndErrorReport())
        return False

    def _rowByQualifiedKey(self, section, qualifiedKey):
        if not qualifiedKey or '/' not in qualifiedKey:
            printError(f"Internal error: malformed {section} key "
                       f"'{qualifiedKey}' (expected 'name/yamlFile').")
            exit(warningAndErrorReport())
        try:
            return self.flatData[section][qualifiedKey]
        except KeyError:
            printError(f"Internal error: {section} key '{qualifiedKey}' is "
                       f"not present in flatData['{section}'].")
            exit(warningAndErrorReport())

    def _auto_intfIsParameterizable(self, section, itemkey, item, field, yamlFile, processed):
        # Interface rows inherit parameterization from any carried structure
        # or type payload.
        for struct_row in (processed.get('structures') or {}).values():
            sEntry = self._rowByQualifiedKey(struct_row['structureKind'], struct_row['structureKey'])
            if sEntry['isParameterizable']:
                return True
        return False

    def _auto_interfaceParameterDatatype(self, section, anchor, item, field, yamlFile, ret):
        # The mode word interfaces.structures.structure's typeStruct(field,
        # parameterDatatype) binding resolves against: structureType names a
        # parameter of the interface's own definition (interfaceType is
        # copied onto this row by the outer field declared just above), and
        # that parameter's own declared datatype ('struct' | 'type' |
        # 'typeStruct') is the word typeStructKindsForMode expects.
        (intfDef, _) = self.lookupInScope('interface_defs', yamlFile, ret['interfaceType'])
        structureType = ret['structureType']
        if 'parameters' not in intfDef or structureType not in intfDef['parameters']:
            self.logError(f"In {self.diagnosticLocation(yamlFile, ret.get('lc'))}, interfaceType '{ret['interfaceType']}': "
                          f"structureType '{structureType}' is not a parameter of interface_defs "
                          f"'{ret['interfaceType']}'.")
        return intfDef['parameters'][structureType]['datatype']

    def _auto_interfaceRefIsParameterizable(self, section, itemkey, item, field, yamlFile, processed):
        intf = self._rowByQualifiedKey('interfaces', processed['interfaceKey'])
        return bool(intf['isParameterizable'])

    def _auto_memoryConnectionIsParameterizable(self, section, itemkey, item, field, yamlFile, processed):
        mem = self._rowByQualifiedKey('memories', processed['memoryBlockKey'])
        return bool(mem['isParameterizable'])

    def _auto_registerConnectionIsParameterizable(self, section, itemkey, item, field, yamlFile, processed):
        reg = self._rowByQualifiedKey('registers', processed['registerBlockKey'])
        return bool(reg['isParameterizable'])

    def _auto_structMaxBitwidth(self, section, itemkey, item, field, yamlFile, processed):
        # Worst-case bit sum across fields. Returns 0 if structure is
        # not parameterizable (callers consult isParameterizable first).
        if not processed['isParameterizable']:
            return 0
        total = 0
        for var, varinfo in processed['vars'].items():
            fieldWidth = self._parserResolver.varWidth(
                varinfo,
                use_max=True,
                field_name=f"structure '{itemkey}' field '{var}'")
            if not isinstance(fieldWidth, int) or fieldWidth <= 0:
                printError(f"Internal error: structure '{itemkey}' in {self.diagnosticLocation(yamlFile, processed.get('lc'))} "
                           f"field '{var}' resolved to invalid field width {fieldWidth!r}.")
                exit(warningAndErrorReport())
            total += fieldWidth
        # Validate: maxBitwidth >= width
        existingWidth = processed['width']
        if total < existingWidth:
            self.logError(f"In {self.diagnosticLocation(yamlFile, processed.get('lc'))}, structure '{itemkey}': "
                          f"computed maxBitwidth ({total}) is less than width ({existingWidth})")
        return total

    def _auto_blockDir(self, section, itemkey, item, field, yamlFile, processed):
        # check if user provided an override
        ret = item.get(field, None)
        if ret:
            return ret
        return self.yamlDir

    def _auto_memIsParameterizable(self, section, itemkey, item, field, yamlFile, processed):
        # Memory is parameterizable iff its structure or wordLines constant is
        # parameterizable.
        structKey = processed['structureKey']
        sEntry = self._rowByQualifiedKey('structures', structKey)
        structIsParam = bool(sEntry['isParameterizable'])
        wlConst = self._resolveWordLinesConst(processed, self._parserResolver)
        wlIsParam = bool(wlConst and wlConst['isParameterizable'])
        return structIsParam or wlIsParam

    def _auto_regAccessType(self, section, itemkey, item, field, yamlFile, processed):
        if 'accessType' in item:
            self.logError(f"In {self.diagnosticLocation(yamlFile, processed.get('lc'))}, register "
                          f"'{processed['register']}' sets accessType. accessType is derived from regType and "
                          f"must not be written; remove it and give the access type in regType.")
        authored = processed['regType']
        return {'accessType': authored, 'regType': ACCESS_TYPES[authored].regType}

    @staticmethod
    def _builtAs(register):
        """A sentence naming the type a register is built as when it differs
        from the regType written, else ''."""
        if register['accessType'] == register['regType']:
            return ''
        return f" The generators build {register['accessType']} registers as {register['regType']}."

    def _auto_regIsParameterizable(self, section, itemkey, item, field, yamlFile, processed):
        # Register is parameterizable iff its structure is parameterizable,
        # plus (for memory-type registers) its wordLines constant.
        structKey = processed['structureKey']
        sEntry = self._rowByQualifiedKey('structures', structKey)
        structIsParam = bool(sEntry['isParameterizable'])
        if processed['regType'] == 'memory':
            wlConst = self._resolveWordLinesConst(processed, self._parserResolver)
            if wlConst and wlConst['isParameterizable']:
                return True
        return structIsParam

    def _regWorstWidth(self, structKey):
        """Worst-case bit width of a register structure: maxBitwidth when parameterizable."""
        sEntry = self._rowByQualifiedKey('structures', structKey)
        return worstCaseBitwidth(sEntry['width'], sEntry['maxBitwidth'], sEntry['isParameterizable'])

    def _auto_regMaxBytes(self, section, itemkey, item, field, yamlFile, processed):
        # Worst-case byte size for a register, derived from its structure.
        # Hard-error on any failure path: a silent 0 propagates downstream as a
        # zero-sized register, corrupting address allocation without warning.
        structKey = processed['structureKey']
        sEntry = self._rowByQualifiedKey('structures', structKey)
        width = self._regWorstWidth(structKey)
        if not isinstance(width, int) or width <= 0:
            paramFlag = sEntry['isParameterizable']
            printError(f"Register '{itemkey}' in {yamlFile}: structure "
                       f"'{structKey}' has invalid width "
                       f"(isParameterizable={paramFlag}, "
                       f"maxBitwidth={sEntry['maxBitwidth']}, "
                       f"width={sEntry['width']}). Cannot derive maxBytes.")
            exit(warningAndErrorReport())
        return (width + 7) >> 3

    def _post_validateMemoryPorts(self, itemkey, item, yamlFile):
        """Normalise a non-string regAccess (true, false, 1, 0) to 'rw' or
        False, then reject a memory whose ports cannot carry the register
        handler and every port the block lists."""
        if not isinstance(item['regAccess'], str):
            item['regAccess'] = 'rw' if item['regAccess'] else False
        where = (f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, memory "
                 f"'{item['memory']}' of block '{item['block']}'")
        regPort, portAccess = memoryRegisterPort(item['memoryType'], item['regAccess'])
        if item['regAccess'] and regPort is None:
            # Only rw gets here: every memoryType has a port that reads and
            # a port that writes.
            self.logError(
                f"{where} has regAccess: rw, which needs a port that can both read "
                f"and write, and no port of a {item['memoryType']} memory does. "
                f"Change memoryType or regAccess.")
            return item
        listed = list(item.get('ports') or {})
        if regPort is not None and 'reg' in listed:
            # The register handler's port already takes the 'reg' channel name.
            self.logError(
                f"{where} lists port 'reg', but with regAccess the register "
                f"handler's port is channel '{memoryChannelName(item['memory'], 'reg')}', "
                f"so the two would share a name. Rename the port.")
            return item
        available = len(portAccess) - (regPort is not None)
        if len(listed) > available:
            def ports(count):
                return f"{count} port{'' if count == 1 else 's'}"
            names = "', '".join(listed)
            handler = " and the register handler takes one" if regPort is not None else ""
            fixes = [f"List at most {ports(available)}" if available else "Remove the ports list"]
            if len(portAccess) == 1 and len(listed) <= 2 - (regPort is not None):
                fixes.append("use a dual-port memoryType")
            if regPort is not None:
                fixes.append("remove regAccess")
            self.logError(
                f"{where} lists {ports(len(listed))} ('{names}') but has {available} free. "
                f"A {item['memoryType']} memory has {ports(len(portAccess))}{handler}. "
                f"{', or '.join(fixes)}.")
        return item

    def _post_registers(self, itemkey, item, yamlFile):
        """Validate memory register constraints after processing"""
        regType = item.get('regType', None)
        registerName = item.get('register', itemkey)

        if regType == 'ext':
            # An ext register reaches its owner as one command, so it must fit one bus access.
            width = self._regWorstWidth(item['structureKey'])
            limit = REG_BUS_WIDTH_BYTES * 8
            if width > limit:
                where = (f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, {item['accessType']} register "
                         f"'{registerName}' of block '{item['block']}'")
                if item['isParameterizable']:
                    self.logError(f"{where} can be up to {width} bits wide, the width of structure "
                                  f"'{item['structure']}' with its parameterizable fields at their maximum, wider "
                                  f"than the {limit}-bit register bus. Narrow its fixed fields, or lower the "
                                  f"maxBitwidth of its field types and the maxValue of any parameterizable "
                                  f"constant that sets their width, so the structure fits in {limit} bits."
                                  f"{self._builtAs(item)}")
                else:
                    self.logError(f"{where} is {width} bits wide, wider than the {limit}-bit register bus. "
                                  f"An ext register must fit one bus access, so narrow it to {limit} bits or "
                                  f"split it into several ext registers.{self._builtAs(item)}")
                return item

        if regType == 'memory':
            # Memory registers must have non-empty wordLines
            if not item.get('wordLines') or item.get('wordLines') == "":
                self.logError(f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, memory register '{registerName}' must have wordLines field")
                return item

            # Validate wordLines resolves to non-zero value
            wlConst = self._resolveWordLinesConst(item, self._parserResolver)
            parsed_val = wlConst['maxValue'] if wlConst['isParameterizable'] and wlConst['maxValue'] else wlConst['value']
            if isinstance(parsed_val, bool) or not isinstance(parsed_val, int) or parsed_val <= 0:
                self.logError(f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, memory register '{registerName}' "
                              f"wordLines must resolve to a positive integer, got {parsed_val!r}")
                return item

            # Memory registers must have addressStruct
            if not item.get('addressStruct') or item.get('addressStruct') == "":
                self.logError(f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, memory register '{registerName}' must have addressStruct field")

        if item['count'] != '':
            self._validateRegisterCount(item, yamlFile)

        return item

    def _registerArrayConst(self, row, field):
        """The constant row behind a register's count or a registerConnections
        index, or a non-parameterizable stand-in carrying a literal."""
        if row[field + 'Key']:
            return ValueResolver(self).lookupNamedRow(row[field + 'Key'], 'constant')
        return {'value': row[field], 'isParameterizable': False}

    def _validateRegisterCount(self, item, yamlFile):
        where = (f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, register "
                 f"'{item['register']}' of block '{item['block']}'")
        if item['regType'] == 'memory':
            self.logError(f"{where} is a regType: memory register and sets count. A memory register "
                          f"already spans wordLines rows; remove count, or use a regType rw, ro or "
                          f"ext register for an array.")
        self._validateFixedCount(where, item['block'], item, yamlFile,
                                 "An array register has one size in every variant",
                                 "remove count for a scalar register")

    def _validateFixedCount(self, where, block, row, yamlFile, sizeRule, scalarFix):
        """A count that sizes an array the generated code declares: an integer
        of at least 1, the same in every variant."""
        count = row['count']
        if self.checkIsParam(block, count, yamlFile):
            self.logError(f"{where} sets count: {count}, a parameter of block '{block}'. "
                          f"{sizeRule}, so count must be an integer or a constant that is not "
                          f"parameterizable.")
        countConst = self._registerArrayConst(row, 'count')
        if countConst['isParameterizable']:
            self.logError(f"{where} sets count: {count}, a parameterizable constant. {sizeRule}, so "
                          f"count must be an integer or a constant that is not parameterizable.")
        value = countConst['value']
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            self.logError(f"{where} sets count: {count}, which resolves to {value!r}. count must "
                          f"resolve to an integer of at least 1; {scalarFix}.")

    def _post_validateRegisterConnection(self, itemkey, item, yamlFile):
        where = (f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, registerConnections "
                 f"entry for register '{item['register']}' of block '{item['block']}' to instance "
                 f"'{item['instance']}'")
        # The storage key carries the declaring file, so a repeat in another file has another key.
        for prior in self.flatData['registerConnections'].values():
            if (prior['registerBlockKey'], prior['instanceKey']) == (item['registerBlockKey'], item['instanceKey']):
                self.logError(f"{where} repeats the entry at "
                              f"{self.diagnosticLocation(prior['_context'], prior.get('lc'))}. An instance "
                              f"takes a register once: the whole register, or one element with "
                              f"index. Remove one of the two entries.")
        if item['index'] == '':
            return item
        register = self._rowByQualifiedKey('registers', item['registerBlockKey'])
        if register['count'] == '':
            self.logError(f"{where} sets index: {item['index']}, but the register declares no "
                          f"count, so it has no elements. Remove index, or give the register a count.")
        count = self._registerArrayConst(register, 'count')['value']
        indexConst = self._registerArrayConst(item, 'index')
        if indexConst['isParameterizable']:
            self.logError(f"{where} sets index: {item['index']}, a parameterizable constant. An "
                          f"element has one position in every variant, so index must be an integer "
                          f"or a constant that is not parameterizable.")
        index = indexConst['value']
        if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < count:
            self.logError(f"{where} sets index: {item['index']}, which resolves to {index!r}. The "
                          f"register has count {count}, so index must be an integer from 0 to "
                          f"{count - 1}.")
        return item

    def _validateRegisterConnectionForms(self):
        """Check every registerConnections row of one register together: each
        row names a child instance of the owner, the instances of one child
        block take the register the same way, and an ro or ext element has one
        consumer. Check the names an array creates: its firmware defines and
        its element names take no other register's, regAccess memory's or
        port's name."""
        rowsByRegister = dict()
        for row in self.flatData['registerConnections'].values():
            self._validateRegisterConnectionInstance(row)
            rowsByRegister.setdefault(row['registerBlockKey'], []).append(row)
        for registerKey, register in self.flatData['registers'].items():
            rows = rowsByRegister.get(registerKey, [])
            if rows:
                self._validateRegisterConnectionRows(register, rows)
            if register['count'] != '':
                self._validateRegisterArrayNames(register, rows)
        self._validateRegisterPortAgreement()

    def _validateRegisterConnectionInstance(self, row):
        """A registerConnections row wires a register to a child instance of
        the register's owner. The generator builds the channel inside the
        owner, so an instance anywhere else keeps its register port unbound."""
        instance = self.flatData['instances'][row['instanceKey']]
        if instance['containerKey'] == row['blockKey']:
            return
        where = (f"In {self.diagnosticLocation(row['_context'], row.get('lc'))}, registerConnections "
                 f"entry for register '{row['register']}' of block '{row['block']}'")
        if instance['container'] == '_topInstance':
            self.logError(
                f"{where} names topInstance '{row['instance']}'. A register connects only to a "
                f"child instance of the block that owns it, and the topInstance, the topmost "
                f"instance, is in no block. Name an instance contained in '{row['block']}'.")
        container = self.flatData['blocks'][instance['containerKey']]['block']
        self.logError(
            f"{where} names instance "
            f"'{row['instance']}', which sits in block '{container}', not in '{row['block']}'. "
            f"A register connects only to a child instance of the block that owns it. Name an "
            f"instance contained in '{row['block']}', or move '{row['instance']}' into "
            f"'{row['block']}'.")

    def _validateRegisterPortAgreement(self):
        """A block's register port, named by the register, is one port for
        every instance of the block, so every owner that gives the block a
        register of that name gives it the same regType, structure, count and
        form, and every instance of the block in a container this project
        builds takes a register of that name from its own container."""
        def describe(register, shape, withFile):
            regType, structureKey, count, isElement = shape
            if count is None:
                form = "a scalar"
            elif isElement:
                form = f"one element of a {count}-element array"
            else:
                form = f"a whole {count}-element array"
            structure = f"structure '{register['structure']}'"
            if withFile:
                _name, structureContext = splitQualifiedKey(structureKey, 'structure')
                structure += f" declared in {self.diagnosticLocation(structureContext)}"
            return f"block '{register['block']}' gives it {form}, regType {regType}, {structure}"

        firstByPort = dict()
        connected = set()
        takenIn = dict()
        for row in self.flatData['registerConnections'].values():
            connected.add((row['instanceKey'], row['register']))
            register = self.flatData['registers'][row['registerBlockKey']]
            count = None if register['count'] == '' else self._registerArrayConst(register, 'count')['value']
            shape = (register['regType'], register['structureKey'], count, row['index'] != '')
            childKey = self.flatData['instances'][row['instanceKey']]['instanceTypeKey']
            takenIn.setdefault((childKey, row['register']), set()).add(row['blockKey'])
            firstRow, firstRegister, firstShape = firstByPort.setdefault(
                (childKey, row['register']), (row, register, shape))
            if firstShape == shape:
                continue
            child = self.flatData['blocks'][childKey]['block']
            # Same-named structures from different files print alike without their files.
            sameName = (firstRegister['structure'] == register['structure']
                        and firstShape[1] != shape[1])
            twoFiles = (f" These are two different structures named '{register['structure']}'."
                        if sameName else "")
            self.logError(
                f"In {self.diagnosticLocation(row['_context'], row.get('lc'))}, block '{child}' "
                f"takes register port '{row['register']}' from two owners that disagree: "
                f"{describe(firstRegister, firstShape, sameName)} ({self.diagnosticLocation(firstRow['_context'], firstRow.get('lc'))}), "
                f"and {describe(register, shape, sameName)}.{twoFiles} A block has one port of that "
                f"name for every instance, so give both registers the same regType, structure and "
                f"count, and connect both the same way, with index or without. Otherwise rename one register.")
        # This project builds every container it declares, instantiated or
        # not. A child project's harness is that project's own build.
        instances = self.flatData['instances']
        blocks = self.flatData['blocks']
        rootProject = self.config.getConfig('PROJECTNAME')
        inScope = self.reachableInstanceKeys() | {
            key for key, inst in instances.items()
            if inst['container'] != '_topInstance'
            and self.contextOwningProject[blocks[inst['containerKey']]['_context']] == rootProject}
        instancesByBlock = dict()
        for key, inst in instances.items():
            if key in inScope:
                instancesByBlock.setdefault(inst['instanceTypeKey'], []).append(key)
        for (childKey, portName), (firstRow, _register, shape) in firstByPort.items():
            missingKeys = [key for key in instancesByBlock.get(childKey, [])
                           if (key, portName) not in connected]
            missing = [instances[key] for key in missingKeys]
            if not missing:
                continue
            child = blocks[childKey]['block']
            where = ', '.join(f"{inst['instance']} in '{inst['container']}' "
                              f"({self.diagnosticLocation(inst['_context'], inst.get('lc'))})"
                              for inst in missing)
            regType, _structureKey, count, isElement = shape
            # A whole ro or ext register has one consumer, so a missing
            # instance beside the one that takes it cannot take it too.
            singleConsumer = regType in ('ro', 'ext') and not isElement
            blockedKeys = [key for key in missingKeys if singleConsumer
                           and instances[key]['containerKey'] in takenIn[(childKey, portName)]]
            addable = [instances[key]['instance'] for key in missingKeys if key not in blockedKeys]
            blocked = [instances[key]['instance'] for key in blockedKeys]
            fixes = []
            if addable:
                fixes.append(f"Add a registerConnections row for {', '.join(addable)} that gives "
                             f"it a register '{portName}' of its own container, with the same "
                             f"regType, structure and count.")
            if blocked:
                if count is None:
                    what = f"An {regType} register"
                    split = (f"Make '{portName}' an array with count and give each instance its "
                             f"own element with an index row")
                else:
                    what = f"A whole {regType} array"
                    split = "Give each instance its own elements with index rows"
                containers = ', '.join(dict.fromkeys(f"'{instances[key]['container']}'"
                                                     for key in blockedKeys))
                fixes.append(f"{what} has one consumer, and in {containers} it is already taken "
                             f"by another instance of '{child}', so {', '.join(blocked)} cannot "
                             f"take it. {split}, or use a separate block for {', '.join(blocked)}.")
            fix = ' '.join(fixes)
            self.logError(
                f"In {self.diagnosticLocation(firstRow['_context'], firstRow.get('lc'))}, "
                f"registerConnections for register '{portName}' of block '{firstRow['block']}' "
                f"gives block '{child}' register port '{portName}' through instance "
                f"'{firstRow['instance']}', but instance(s) {where} of block '{child}' take no "
                f"register '{portName}', so the port stays unbound. Every instance of one block "
                f"has the same ports. {fix}")

    def _validateRegisterConnectionRows(self, register, rows):
        instances = self.flatData['instances']
        name = f"register '{register['register']}' of block '{register['block']}'"

        def where(row):
            return (f"In {self.diagnosticLocation(row['_context'], row.get('lc'))}, "
                    f"registerConnections for {name}")

        rowsByChild = dict()
        for row in rows:
            rowsByChild.setdefault(instances[row['instanceKey']]['instanceTypeKey'], []).append(row)
        for childKey, childRows in rowsByChild.items():
            child = self.flatData['blocks'][childKey]['block']
            indexed = [row['instance'] for row in childRows if row['index'] != '']
            whole = [row['instance'] for row in childRows if row['index'] == '']
            if indexed and whole:
                self.logError(
                    f"{where(childRows[0])}: instances of block '{child}' take it in two forms, "
                    f"with index ({', '.join(indexed)}) and without ({', '.join(whole)}). Every "
                    f"instance of one block takes a register the same way, so give every row "
                    f"for block '{child}' an index, or none.")
        if register['regType'] not in ('ro', 'ext'):
            return
        owner = "drives" if register['regType'] == 'ro' else "answers"
        written = register['accessType']
        article = 'An' if written[0] in 'aefhilmnorsx' else 'A'
        builtAs = self._builtAs(register)
        if register['count'] == '':
            if len(rows) > 1:
                self.logError(
                    f"{where(rows[1])}: instances {', '.join(row['instance'] for row in rows)} "
                    f"each take the {written} register. {article} {written} "
                    f"register has one consumer, which {owner} it. Connect it to one instance.{builtAs}")
            return
        whole = [row for row in rows if row['index'] == '']
        indexed = [row for row in rows if row['index'] != '']
        if whole and indexed:
            self.logError(
                f"{where(whole[0])}: instance '{whole[0]['instance']}' takes the whole "
                f"{written} array and instance '{indexed[0]['instance']}' takes an "
                f"element of it. Each element of {article.lower()} {written} register has one "
                f"consumer, which {owner} it. Connect the whole array to one instance, or "
                f"give each element its own index row.{builtAs}")
        if len(whole) > 1:
            self.logError(
                f"{where(whole[1])}: instances {', '.join(row['instance'] for row in whole)} "
                f"each take the whole {written} array. Each element of "
                f"{article.lower()} {written} register has one consumer, which {owner} it. Connect "
                f"the array to one instance, or give each instance its own elements with index.{builtAs}")
        if not indexed:
            return
        count = self._registerArrayConst(register, 'count')['value']
        byIndex = dict()
        for row in indexed:
            byIndex.setdefault(self._registerArrayConst(row, 'index')['value'], []).append(row)
        for index, indexRows in byIndex.items():
            if len(indexRows) > 1:
                self.logError(
                    f"{where(indexRows[1])}: element {index} goes to instances "
                    f"{', '.join(row['instance'] for row in indexRows)}. Each element of "
                    f"{article.lower()} {written} register has one consumer, which {owner} it. Give "
                    f"element {index} to one instance.{builtAs}")
        uncovered = [str(index) for index in range(count) if index not in byIndex]
        if uncovered:
            self.logError(
                f"{where(indexed[0])}: element(s) {', '.join(uncovered)} of the "
                f"{written} array have no index row. Each element of "
                f"{article.lower()} {written} register has one consumer, which {owner} it. Give each "
                f"of them an index row, or connect the whole array to one instance.{builtAs}")

    def _validateRegisterArrayNames(self, register, rows):
        """The firmware header spells an array's stride and count as
        REG_<BLOCK>_<REG>_STRIDE and _COUNT beside REG_<BLOCK>_<OTHER> for
        every other register and regAccess memory of the block. Element k is
        named <reg>_<k> in the register handler's RTL localparams and locals,
        and it is the prefix of a flat Verilator pin set on every block that
        takes the whole array. So no register or regAccess memory of the
        owner, and no port of those blocks, may carry an element's name."""
        location = self.diagnosticLocation(register['_context'], register.get('lc'))
        array = f"array register '{register['register']}' of block '{register['block']}'"
        others = dict()
        for row in self.flatData['registers'].values():
            if row['blockKey'] == register['blockKey'] and row is not register:
                others.setdefault(row['register'].upper(), f"register '{row['register']}'")
        for row in self.flatData['memories'].values():
            if row['blockKey'] == register['blockKey'] and row['regAccess'] in ('rw', 'ro', 'wo'):
                others.setdefault(row['memory'].upper(), f"memory '{row['memory']}'")
        for suffix in ('_STRIDE', '_COUNT'):
            clash = others.get((register['register'] + suffix).upper())
            if clash is None:
                continue
            define = f"REG_{register['block'].upper()}_{register['register'].upper()}{suffix}"
            self.logError(
                f"In {location}, {array} gets the firmware define {define}, which is also the "
                f"define of {clash} of the same block. Rename one of them.")
        count = self._registerArrayConst(register, 'count')['value']
        elements = [f"{register['register']}_{k}" for k in range(count)]
        for element in elements:
            clash = others.get(element.upper())
            if clash is not None:
                self.logError(
                    f"In {location}, {array} names its element {element[len(register['register']) + 1:]} "
                    f"'{element}', which is also the name of {clash} of the same block. Rename one of them.")
        instances = self.flatData['instances']
        portBlocks = [instances[row['instanceKey']]['instanceTypeKey'] for row in rows if row['index'] == '']
        for blockKey in dict.fromkeys(portBlocks):
            ports = self._blockPortNames(blockKey)
            for element in elements:
                if element in ports:
                    self.logError(
                        f"In {location}, {array} names its element {element[len(register['register']) + 1:]} "
                        f"'{element}', which is also the name of port '{element}' of block "
                        f"'{self.flatData['blocks'][blockKey]['block']}'. Rename one of them.")

    def _blockPortNames(self, blockKey):
        """The port names of a block: declared ports and registerPorts, the
        ends of connections on it, both ends of connectionMaps (its own port,
        and the port a container maps to on its instance), the registers its
        instances take from their container and the memories its instances
        access."""
        blockRow = self.flatData['blocks'][blockKey]
        names = set(blockRow.get('ports', dict())) | set(blockRow.get('registerPorts', dict()))
        for conn in self.flatData['connections'].values():
            names.update(end['portName'] for end in conn['ends'].values() if end['instanceTypeKey'] == blockKey)
        instances = self.flatData['instances']
        for cm in self.flatData['connectionMaps'].values():
            if cm['blockKey'] == blockKey:
                names.add(cm['portName'])
            if instances[cm['instanceKey']]['instanceTypeKey'] == blockKey:
                names.add(cm['instancePortName'])
        names.update(row['register'] for row in self.flatData['registerConnections'].values()
                     if instances[row['instanceKey']]['instanceTypeKey'] == blockKey)
        names.update(row['memory'] for row in self.flatData['memoryConnections'].values()
                     if row['instanceKey'] and instances[row['instanceKey']]['instanceTypeKey'] == blockKey)
        return names

    # connections: connection: key, instance: auto, direction: auto, port: optional, connCount: optional
    # this is a complete custom handler, as the key is derived from other fields
    def _process_connections(self, data, yamlFile):

        # Initialize the per-file dict only if absent. Post-parse scripts
        # may call processSingleFile() repeatedly for the same yamlFile
        # to add synthesized connections; resetting the dict would wipe
        # the user-authored rows processed earlier. The postProcess
        # script list must be authored to avoid running the same script
        # twice (avoid list_append duplication), otherwise duplicate
        # rows would accumulate here.
        self.data['connections'].setdefault(yamlFile, dict())
        # loop through the items in the section
        for item in data:

            dirContext = dict()
            # use process simple with the data schema to extract the info and validate
            row = self.processSimple('connections_dataSchema', 'dummy', item, yamlFile, schema=self.schema.data['dataSchema']['connections'] )
            # the base entry is based on this processing
            entry = row.copy()
            # every connection has a nested table with the source and destination of the connection saved in the ends field
            entry['ends'] = dict()
            myKey = row['connection']
            # if a name is provided use that as the channel name, otherwise use the src port naming
            if row['name'] != '':
                entry['channel'] = row['name']
            else:
                entry['channel'] = ''
            for dir in ['src', 'dst']:
                (instInfo, instContext) = self.lookupInScope('instances', yamlFile, row[dir])
                if not instInfo:
                    printError(f"instances {row[dir]} in file {yamlFile} is unresolved")
                    exit(warningAndErrorReport())
                row['instanceType'] = instInfo['instanceType']
                row['instanceTypeKey'] = instInfo['instanceTypeKey']
                row['instance'] = row[dir]
                row['instanceKey'] = row[dir+'Key']
                row['port'] = row[dir+'port']
                row['direction'] = dir
                portName = getPortChannelName(row, dir+'port') # use naming convention
                row['portName'] = portName
                if 'lc' in instInfo:
                    row['lc'] = instInfo['lc']
                elif hasattr(instInfo, 'lc'):
                    row['lc'] = instInfo.lc
                else:
                    myConnection = instInfo['instance']
                    print(f"Warning: no line number in connections section for {yamlFile}:{myConnection}")

                # the channel is declared based on the src port
                if entry['channel'] == '' and dir=='src':
                    entry['channel'] = portName

                endRow = self.processSimple('ends', 'dummy', row, yamlFile, schema=self.schema.data['schema']['connections']['ends'],context='connections', outer = row )

                # An end is keyed by portId (instanceType + portName), so both
                # ends of ONE connection collide when they are instances of the
                # same block on the same port name.
                if endRow['portId'] in entry['ends']:
                    printError(
                        f"Connection '{myKey}' in file {yamlFile} names both ends "
                        f"on the same port of the same block: instances "
                        f"'{row['src']}' and '{row['dst']}' are both of block "
                        f"'{endRow['instanceType']}' and both resolve to port "
                        f"'{endRow['portName']}', so the two ends are one and the "
                        f"same and the connection has nothing to join. Give the "
                        f"two ends distinct port names with explicit srcport: and "
                        f"dstport: entries.")
                    exit(warningAndErrorReport())
                entry['ends'][endRow['portId']]=endRow

            self.data['connections'][yamlFile][myKey] = entry
            self.addFlatRecord('connections', entry)
            self.addRecord('connections', yamlFile, myKey, entry, self.schema.data['schema']['connections'])

        return

    # ipParameters: container section that delegates to existing section schemas (constants, types).
    # Entries from ipParameters are merged into the same self.data['constants']/self.data['types']
    # dictionaries as regular entries. Per-entry handlers stamp them as parameterizable.
    # Transitive propagation and worst-case sizing are performed by those handlers.
    def _process_ipParameters(self, data, yamlFile):
        # Set a flag so per-section handlers (constants, types) can stamp
        # isParameterizable=True immediately as each entry is processed,
        # preserving finalized referents when later entries reference them.
        prev = getattr(self, '_ipParametersActive', False)
        self._ipParametersActive = True
        try:
            for section, sectData in data.items():
                if section in self.schema.data['mapto']:
                    section = self.schema.data['mapto'][section]
                if section in self.schema.data['schema']:
                    # Process through normal section pipeline - same schema, same validation.
                    # Per-entry handlers consult self._ipParametersActive to stamp isParameterizable.
                    self.processSection(section, sectData, yamlFile)
                else:
                    printError(f"Unknown sub-section '{section}' in ipParameters in {yamlFile}")
                    exit(warningAndErrorReport())
        finally:
            self._ipParametersActive = prev

    def _post_validateBlockParamBacking(self, itemkey, item, yamlFile):
        # The paramSource FK only resolves the row; the plain, parameterizable
        # requirement is checked here.
        backingKey = item['paramSourceKey']
        backingConst = self.flatData['constants'][backingKey]
        line = item['lc'].line + 1 if item.get('lc') else '?'
        if not backingConst['isParameterizable']:
            self.logError(f"In {yamlFile}:{line}: block param '{item['param']}' is backed by a "
                          f"non-parameterizable constant '{backingKey}'; a block param must be backed "
                          f"by an ipParameters constant")
        elif backingConst['evalCanonical']:
            self.logError(f"In {yamlFile}:{line}: block param '{item['param']}' is backed by "
                          f"'{backingConst['constant']}' (declared in {backingConst['_context']}), "
                          f"which is computed with eval:; a block param must be backed by a plain "
                          f"(non-eval) ipParameters constant")
        return item

    def _validateTopInstanceDeclared(self):
        # Only the root project's own declaration of topInstance becomes the
        # _topInstance root (_auto_container); every design pass descends from
        # that row, so a build without it would emit an empty design.
        if self.topInstance is None:
            return
        instances = self.flatData['instances'].values()
        if any(row['container'] == '_topInstance' for row in instances):
            return
        projectName = self.config.getConfig('PROJECTNAME')
        found = next((row for row in instances if row['instance'] == self.topInstance), None)
        where = ("is declared in none of them" if found is None else
                 f"is declared only in {self.diagnosticLocation(found['_context'], found.get('lc'))}, "
                 f"a file of project '{self.contextOwningProject[found['_context']]}'")
        self.logError(
            f"Project '{projectName}' names topInstance '{self.topInstance}', which "
            f"must be declared in the root project's own yaml files, but it {where}. "
            f"Declare the topInstance row '{self.topInstance}' in the yaml of project "
            f"'{projectName}' (container: its own block). Its block may be a testbench "
            f"block from a composed child project.")

    # Payload templates ahb_channel.h declares, which a generated structure of
    # the same name would collide with in the model.
    CHANNEL_STRUCTURE_NAMES = {'ahbAddrSt': 'ahb_channel.h', 'ahbRespSt': 'ahb_channel.h',
                               'ahbXferSt': 'ahb_channel.h'}

    def _validateChannelStructureNames(self):
        for row in self.flatData['structures'].values():
            header = self.CHANNEL_STRUCTURE_NAMES.get(row['structure'])
            if header is None:
                continue
            self.logError(
                f"In {self.diagnosticLocation(row['_context'], row.get('lc'))}, structure "
                f"'{row['structure']}' has the name of a payload template that {header} declares "
                f"for the channel itself, and the generated model would not compile with both. "
                f"Rename the structure.")

    def _validateTopInstanceBlockNotRouter(self):
        # A project's top block is its testbench: nothing contains it, so a
        # decode router there has no container to decode for. A composed
        # child's own root row declares that child's top block. The root
        # project's row is checked first, so its own choice is what is named.
        blockByKey = {row['blockKey']: row for row in self.flatData['blocks'].values()}
        instances = self.flatData['instances'].values()
        tops = ([row for row in instances if row['container'] == '_topInstance']
                + [row for row in instances if self.isComposedChildRootRow(row)])
        for row in tops:
            if not blockByKey[row['instanceTypeKey']].get('addressBlock'):
                continue
            project = self.contextOwningProject[row['_context']]
            self.logError(
                f"In {self.diagnosticLocation(row['_context'], row.get('lc'))}, topInstance "
                f"'{row['instance']}' of project '{project}' has instanceType "
                f"'{row['instanceType']}', which declares addressBlock:. A project's "
                f"topInstance block is its testbench, which no block contains, so it has no "
                f"container to decode for and cannot be a decode router. Instantiate the "
                f"router inside the testbench block instead.")

    def _validateTopInstanceBlockNotContained(self):
        # A second instance of the top block would sit inside another block,
        # above the topInstance or, when reachable from it, recursing forever.
        instances = self.flatData['instances'].values()
        top = next((row for row in instances if row['container'] == '_topInstance'), None)
        if top is None:
            return
        for row in instances:
            # A root row may instantiate a composed child's testbench block,
            # whose own root declaration is then a row of the same block.
            if row is top or self.isComposedChildRootRow(row):
                continue
            if row['instanceTypeKey'] == top['instanceTypeKey']:
                self.logError(
                    f"In {self.diagnosticLocation(row['_context'], row.get('lc'))}, instance "
                    f"'{row['instance']}' in container '{row['container']}' has "
                    f"instanceType '{row['instanceType']}', the block of topInstance "
                    f"'{top['instance']}'. The topInstance is the topmost instance, "
                    f"so its block is not instantiated inside another block. Either "
                    f"give '{row['instance']}' a different instanceType, or point "
                    f"topInstance at the root of the hierarchy.")

    def isComposedChildRootRow(self, row):
        # A composed child project keeps its own topInstance's self-referencing
        # row (only the root project's is rewritten to _topInstance); that row
        # declares the child's root and is no containment edge.
        if (row['containerKey'] != row['instanceTypeKey']
                or row['_context'] in self.specialContexts):
            return False
        child = self.childProjectRaw.get(self.contextOwningProject[row['_context']])
        return child is not None and row['instance'] == child['raw'].get('topInstance')

    def _validateContainmentAcyclic(self):
        # A block may not contain itself, directly or through the blocks it
        # contains. The root topInstance forms no edge, and neither does a
        # composed child's own root declaration.
        edges = dict()
        for row in self.flatData['instances'].values():
            if row['container'] == '_topInstance' or self.isComposedChildRootRow(row):
                continue
            edges.setdefault(row['containerKey'], []).append(row)
        # Depth-first in declaration order; each back edge closes one cycle.
        state = dict()
        path = []
        cycles = []

        def visit(blockKey):
            state[blockKey] = 'open'
            for row in edges.get(blockKey, ()):
                childKey = row['instanceTypeKey']
                if state.get(childKey) == 'open':
                    start = next((i for i, r in enumerate(path) if r['containerKey'] == childKey), len(path))
                    cycles.append(path[start:] + [row])
                elif childKey not in state:
                    path.append(row)
                    visit(childKey)
                    path.pop()
            state[blockKey] = 'closed'

        for blockKey in edges:
            if blockKey not in state:
                visit(blockKey)
        for cycle in cycles:
            closing = cycle[-1]
            chain = f"block '{cycle[0]['container']}' contains '{cycle[0]['instance']}' ({cycle[0]['instanceType']})"
            chain += ''.join(f", which contains '{r['instance']}' ({r['instanceType']})" for r in cycle[1:])
            printError(
                f"In {self.diagnosticLocation(closing['_context'], closing.get('lc'))}, {chain}. "
                f"A block cannot contain itself, directly or through the blocks it contains.")
        if cycles:
            exit(warningAndErrorReport())

    def _validateConnectionContainers(self):
        # A connection joins two instances of one container. The topInstance is
        # in none: its row carries the _topInstance marker, so it is named first.
        instances = self.flatData['instances']

        def where(conn):
            if conn['name']:
                label = f"connection '{conn['name']}'"
            else:
                ends = [f"'{conn[end]}'" + (f" port '{conn[end + 'port']}'" if conn[end + 'port'] else "")
                        for end in ('src', 'dst')]
                label = f"connection {conn['interface']} from {ends[0]} to {ends[1]}"
            return f"In {self.diagnosticLocation(conn['_context'], conn.get('lc'))}, {label}"

        for conn in self.flatData['connections'].values():
            for end in ('src', 'dst'):
                topRow = instances[conn[end + 'Key']]
                if topRow['container'] == '_topInstance':
                    self.logError(
                        f"{where(conn)} has topInstance '{conn[end]}' as its "
                        f"{end}. A connection joins two instances in the same container, "
                        f"and the topInstance, the topmost instance, is in none. The top "
                        f"block has no external connections; connect the sibling instances "
                        f"inside it (container: {topRow['instanceType']}) to each other instead.")
            src, dst = instances[conn['srcKey']], instances[conn['dstKey']]
            if src['containerKey'] != dst['containerKey']:
                self.logError(
                    f"{where(conn)} joins '{conn['src']}' in container "
                    f"'{src['container']}' and '{conn['dst']}' in container '{dst['container']}'. "
                    f"A connection joins two instances in the same container; link a "
                    f"block to its own child with a connectionMaps entry instead.")

    def _validateConnectionMapContainers(self):
        # A connectionMaps entry joins a block to one of its own child
        # instances. A composed child's root row names its own block as its
        # container but is no child of it.
        instances = self.flatData['instances']
        for connMap in self.flatData['connectionMaps'].values():
            instRow = instances[connMap['instanceKey']]
            if (instRow['containerKey'] == connMap['blockKey']
                    and not self.isComposedChildRootRow(instRow)):
                continue
            where = self.diagnosticLocation(connMap['_context'], connMap.get('lc'))
            self.logError(
                f"In {where}, connectionMaps entry for port '{connMap['portName']}' of "
                f"block '{connMap['block']}' names instance '{connMap['instance']}', "
                f"which is not a child instance of '{connMap['block']}'. A "
                f"connectionMaps entry joins a block's own port to a port of one of "
                f"its child instances; name an instance declared with container: "
                f"{connMap['block']}, or join sibling instances with a connections: "
                f"entry instead.")

    TANDEM_STATUS_POLICIES = ('fatal', 'warn', 'final', 'off')

    def _tandemPolicy(self, value, label):
        # A policy word, a level window in ns as a float, or None when unset.
        if value == '':
            return None
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            if value > 0 and math.isfinite(value):
                return float(value)
            self.logError(f"{label} sets tandem: {value}. A level window must be a positive number of ns.")
        if isinstance(value, str) and value in self.TANDEM_STATUS_POLICIES:
            return str(value)
        self.logError(f"{label} sets tandem: {value}, which is not a tandem status-compare policy. "
                      f"Use one of {', '.join(self.TANDEM_STATUS_POLICIES)}, or a positive level window in ns.")

    def calcTandemStatusPolicy(self):
        """A Tandem run compares each status output of a leaf block, and the
        value the leaf publishes on the external_reg port of an ext register
        it owns, by the policy the tandem: key of the row defining that port
        names. The Tandem wrapper is generated once per block, so every row
        that defines one port of a block, across instances and fan-out, must
        agree, set or unset. Persists {blockKey: {portName: policy}} for the
        ports that set one.
        """
        flat = self.flatData
        blocks = flat['blocks']
        children = dict()
        for row in flat['instances'].values():
            if row['container'] == '_topInstance' or self.isComposedChildRootRow(row):
                continue
            if not blocks[row['instanceTypeKey']]['isRegHandler']:
                children.setdefault(row['containerKey'], []).append(row['instance'])

        def notTandem(blockKey):
            # Why the block never runs in Tandem, or None when it can.
            row = blocks[blockKey]
            if not (row['hasMdl'] and row['hasRtl']):
                return "it does not have both hasMdl and hasRtl"
            if blockKey in children:
                return f"it contains instances ({', '.join(children[blockKey])}), and Tandem runs leaf blocks only"
            return None

        def isStatus(interfaceKey):
            return flat['interfaces'][interfaceKey]['interfaceType'] == 'status'

        def where(row):
            return self.diagnosticLocation(row['_context'], row.get('lc'))

        # (blockKey, portName) -> [(policy, row label)] for every row that
        # defines a status output or an ext register port of a block that can
        # run in Tandem
        ports = dict()

        for conn in flat['connections'].values():
            label = (f"In {where(conn)}, connection {conn['interface']} from '{conn['src']}' to '{conn['dst']}'"
                     + (f" named '{conn['name']}'" if conn['name'] else ""))
            policy = self._tandemPolicy(conn['tandem'], label)
            src = next(end for end in conn['ends'].values() if end['direction'] == 'src')
            why = notTandem(src['instanceTypeKey'])
            if policy is not None:
                if not isStatus(conn['interfaceKey']):
                    self.logError(f"{label} sets tandem:, but interface {conn['interface']} is of type "
                                  f"{flat['interfaces'][conn['interfaceKey']]['interfaceType']}. tandem: sets "
                                  f"how a Tandem run compares a status output. On an external_reg port, "
                                  f"the value the owner publishes compares under the run-wide default "
                                  f"(--tandemStatusFatal, --tandemLevelWindow), and only a registers or "
                                  f"registerConnections row of an ext register can set it. Other interfaces "
                                  f"always compare.")
                if why:
                    self.logError(f"{label} sets tandem:, but its src '{conn['src']}' is an instance of block "
                                  f"'{src['instanceType']}', and {why}. tandem: sets how a Tandem run compares "
                                  f"a leaf block's status output, and the dst end is a status input, which is not "
                                  f"compared. For an output a container forwards from a child, set it on the "
                                  f"connectionMaps row that names the child.")
            if isStatus(conn['interfaceKey']) and not why:
                ports.setdefault((src['instanceTypeKey'], src['portName']), []).append((policy, label))

        for connMap in flat['connectionMaps'].values():
            label = (f"In {where(connMap)}, connectionMaps entry for port '{connMap['portName']}' of block "
                     f"'{connMap['block']}' to instance '{connMap['instance']}'")
            policy = self._tandemPolicy(connMap['tandem'], label)
            child = flat['instances'][connMap['instanceKey']]
            why = notTandem(child['instanceTypeKey'])
            if policy is not None:
                if not isStatus(connMap['interfaceKey']):
                    self.logError(f"{label} sets tandem:, but interface {connMap['interface']} is of type "
                                  f"{flat['interfaces'][connMap['interfaceKey']]['interfaceType']}. tandem: sets "
                                  f"how a Tandem run compares a status output. On an external_reg port, "
                                  f"the value the owner publishes compares under the run-wide default "
                                  f"(--tandemStatusFatal, --tandemLevelWindow), and only a registers or "
                                  f"registerConnections row of an ext register can set it. Other interfaces "
                                  f"always compare.")
                if connMap['direction'] != 'src':
                    self.logError(f"{label} sets tandem:, but the entry has direction: dst, so the port of "
                                  f"'{connMap['instance']}' is a status input, which a Tandem run does not compare.")
                if why:
                    self.logError(f"{label} sets tandem:, but '{connMap['instance']}' is an instance of block "
                                  f"'{child['instanceType']}', and {why}.")
            if isStatus(connMap['interfaceKey']) and connMap['direction'] == 'src' and not why:
                ports.setdefault((child['instanceTypeKey'], connMap['instancePortName']), []).append((policy, label))

        registerLabels = dict()
        registerPolicies = dict()
        for regKey, reg in flat['registers'].items():
            label = f"In {where(reg)}, register '{reg['register']}' of block '{reg['block']}'"
            registerLabels[regKey] = label
            registerPolicies[regKey] = self._tandemPolicy(reg['tandem'], label)
            if registerPolicies[regKey] is not None and reg['regType'] not in ('ro', 'ext'):
                self.logError(f"{label} sets tandem:, but it is regType: {reg['regType']}. Only an ro or ext "
                              f"register takes the key. Firmware writes an rw register, so both sides read back "
                              f"the same data, and a Tandem run always compares the reads of a memory register.")
        # An ro or ext register no registerConnections row connects stays inside
        # its own block, so a Tandem run sees it only through firmware reads on
        # the block's register bus. The key sets how the register-bus tee
        # compares those reads.
        connectedRegisters = {rc['registerBlockKey'] for rc in flat['registerConnections'].values()}
        registerReads = dict()
        for regKey, policy in registerPolicies.items():
            if policy is None or regKey in connectedRegisters:
                continue
            reg = flat['registers'][regKey]
            why = notTandem(reg['blockKey'])
            if why:
                self.logError(f"{registerLabels[regKey]} sets tandem:, but block '{reg['block']}' owns it, and "
                              f"{why}. On a register no registerConnections row connects, tandem: sets how a "
                              f"Tandem run of the owning block compares firmware reads of it.")
            else:
                registerReads.setdefault(reg['blockKey'], dict())[reg['register']] = policy
        self.config.setConfig('TANDEMREGISTERREADS', registerReads, bin=True)

        for rc in flat['registerConnections'].values():
            label = (f"In {where(rc)}, registerConnections entry for register '{rc['register']}' of block "
                     f"'{rc['block']}' to instance '{rc['instance']}'")
            policy = self._tandemPolicy(rc['tandem'], label)
            reg = flat['registers'][rc['registerBlockKey']]
            regPolicy = registerPolicies[rc['registerBlockKey']]
            if policy is not None and regPolicy is not None and policy != regPolicy:
                self.logError(f"{label} sets tandem: {rc['tandem']}, but {registerLabels[rc['registerBlockKey']]} "
                              f"sets tandem: {reg['tandem']}. Set it in one place, or give both the same value.")
            if policy is None:
                policy, label = regPolicy, (label if regPolicy is None else
                                            f"{label} (tandem: from register '{reg['register']}')")
            instance = flat['instances'][rc['instanceKey']]
            why = notTandem(instance['instanceTypeKey'])
            if policy is not None:
                if reg['regType'] not in ('ro', 'ext'):
                    self.logError(f"{label} sets tandem:, but register '{reg['register']}' is regType: "
                                  f"{reg['regType']}. Only an ro or ext register reaches a leaf as an output a "
                                  f"Tandem run compares by level: an ro register as a status output, and an ext "
                                  f"register as the value the leaf publishes for firmware to read. An rw register "
                                  f"reaches it as a status input, and a memory register is not a status port.")
                if why:
                    self.logError(f"{label} sets tandem:, but '{rc['instance']}' is an instance of block "
                                  f"'{instance['instanceType']}', and {why}.")
            if reg['regType'] in ('ro', 'ext') and not why:
                ports.setdefault((instance['instanceTypeKey'], reg['register']), []).append((policy, label))

        policies = dict()
        for (blockKey, portName), rows in ports.items():
            values = {policy for policy, _ in rows}
            if values == {None}:
                continue
            if len(values) > 1:
                listing = '\n'.join(f"  {label}: tandem: {'unset' if policy is None else f'{policy:g}' if isinstance(policy, float) else policy}"
                                    for policy, label in rows)
                self.logError(f"Port '{portName}' of block '{blocks[blockKey]['block']}' is defined by rows that "
                              f"disagree on tandem:. A block's Tandem wrapper is shared by all its instances, so "
                              f"every row defining the port must give it the same value, or all leave it unset:\n"
                              f"{listing}")
            policies.setdefault(blockKey, dict())[portName] = values.pop()
        self.config.setConfig('TANDEMSTATUSPOLICY', policies, bin=True)

    def _post_validateVariantBindingSizing(self, itemkey, item, yamlFile):
        # Per-binding-row check: the backing ipParameters const's maxValue must be
        # >= this binding's value, otherwise worst-case address sizing (sourced
        # from maxValue) would under-allocate for that variant. A binding is
        # either a value or container-sourced, and both forms reach this hook, so
        # exclusivity and presence are enforced here too.
        containerParam = item['containerParam']
        hasValue = item['value'] != ''
        hasContainer = bool(containerParam)
        lineNo = item['lc'].line + 1 if item.get('lc') else '?'
        if hasContainer and hasValue:
            self.logError(f"In {yamlFile}:{lineNo}: variant '{item['variant']}' binding of param "
                          f"'{item['param']}' states both a value ({item['value']}) and container "
                          f"source '{containerParam}'; a parameter is either bound to a value or "
                          f"sourced from a container parameter, never both")
            return item
        if not hasContainer and not hasValue:
            self.logError(f"In {yamlFile}:{lineNo}: variant '{item['variant']}' binding of param "
                          f"'{item['param']}' states neither a value nor a container source; every "
                          f"parameter of a declared variant must be bound or container-sourced")
            return item
        blockParam = self.flatData['blocksparams'][item['blockParamKey']]
        backingKey = blockParam['paramSourceKey']
        backing = self.flatData['constants'][backingKey]
        if hasContainer:
            # The container's parameters cannot be resolved here: a parse-time
            # lookup cannot rely on the container block having been parsed yet.
            # Existence, domain containment and container identity are all
            # settled by validate_container_sourced_params after parsing.
            return item
        value = self._resolveVariantBindingValue(item)
        if value is not None and backing['maxValue'] < value:
            self.logError(f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}: variant "
                          f"'{item['variant']}' binds param '{item['param']}' to {value}, exceeding the "
                          f"backing ipParameters constant '{backingKey}' maxValue "
                          f"{backing['maxValue']}; raise the constant's maxValue to cover the worst-case binding")
        return item

    def _post_validateVariantParameterCompleteness(self, itemkey, item, yamlFile):
        # Per-variant-row check: every declared variant must bind EVERY parameter
        # its block declares; the nested variant schema has no default-fill for an
        # omitted parameter. Fires once per (block, variant) row with its nested
        # params children already populated, in the row's own file scope. The
        # variant row's block foreign key orders the block (and its declared
        # params) ahead of this row, so the block resolves by scope here with no
        # global bucket iteration.
        block = item['block']
        blockRow, _q = self.lookupInScope('blocks', yamlFile, block)
        if blockRow is None:
            # An out-of-scope block is already rejected by the leaf binding rows'
            # blockParam foreign-key validation; nothing to add here.
            return item
        reference = set(blockRow.get('params', {}))
        if not reference:
            self.logError(
                f"In {yamlFile}:{item['lc'].line + 1 if item.get('lc') else '?'}: variant "
                f"'{item['variant']}' of block '{block}' (project "
                f"'{self.contextOwningProject[yamlFile]}') binds nothing, because the "
                f"block declares no params:, so it can carry no Config. Give the block "
                f"a params: list or remove the variant.")
            return item
        bound = set(item.get('params', {}))
        missing = reference - bound
        if missing:
            projectName = self.contextOwningProject[yamlFile]
            self.logError(
                f"Variant '{item['variant']}' of block '{block}' (project '{projectName}') "
                f"is missing required parameter(s): {', '.join(sorted(missing))}. "
                f"Every variant must bind all block parameters "
                f"[{', '.join(sorted(reference))}]; there is no default for an "
                f"omitted parameter.")
        return item

    def _post_validateInstanceParameterBinding(self, itemkey, item, yamlFile):
        # The schema default is the string '1'; an authored count is a YAML int.
        if item['count'] not in (1, '1'):
            self.logError(
                f"In {self.diagnosticLocation(yamlFile, item.get('lc'))}, instance "
                f"'{itemkey}' sets count: {item['count']}. Instance replication is "
                f"not supported, so the instance would be generated once. Remove "
                f"count: and declare each instance separately.")
            return item
        # A params-declaring block takes its Config from a variant selector or
        # from inheritContainerParam, and a top can use neither, so a top is
        # never parameterized. The instanceType foreign key orders the block row
        # and its declared params ahead of this row.
        blockRow = self.flatData['blocks'][item['instanceTypeKey']]
        params = blockRow.get('params', {})
        if not params:
            return item
        line = item['lc'].line + 1 if item.get('lc') else '?'
        # The parenthetical names the BLOCK's owner, which a cross-project
        # instantiation makes different from the instance row's own project.
        projectName = self.contextOwningProject[blockRow['_context']]
        declared = ', '.join(sorted(params))
        if item['container'] == '_topInstance':
            self.logError(
                f"In {yamlFile}:{line}: top instance '{itemkey}' is block "
                f"'{blockRow['block']}' (project '{projectName}'), which declares "
                f"params: [{declared}]. A top has no container to source parameters "
                f"from, so the only binding it could carry is one variant of "
                f"literals, which a plain constant expresses without the variant "
                f"machinery. Add an unparameterized root block, move this instance "
                f"into it and point topInstance: at the root, or turn the block's "
                f"params: into constants.")
            return item
        if item['variant'] == '' and not item['inheritContainerParam']:
            self.logError(
                f"In {yamlFile}:{line}: instance '{itemkey}' of block "
                f"'{blockRow['block']}' (project '{projectName}') names neither "
                f"variant: nor inheritContainerParam:, and the block declares "
                f"params: [{declared}], so the instance has no Config. Name a "
                f"variant, or set inheritContainerParam: true to take the "
                f"container's own Config.")
        return item

    def _impliedProjectScopeDefault(self, projectName, section, bodies):
        # A section with exactly one entry makes it the default unless it states
        # default: itself. Set on the raw entry before parsing, because a
        # row is persisted as it is parsed and a later section's row hook
        # resolves an unstated reference against this section's default.
        entries = []
        for body in bodies:
            self._requireSectionBody(section, body, projectName)
            entries += body if isinstance(body, list) else list(body.values())
        if len(entries) == 1 and isinstance(entries[0], dict) and 'default' not in entries[0]:
            entries[0]['default'] = True

    def _validateProjectScopeDefaults(self, projectName, section):
        # Exactly one default entry per project-scoped section a project
        # contributes, both failure modes of the one rule. Neither is visible to a
        # row hook: a row cannot know that no OTHER row claimed the default, and
        # the count is only final once the section is fully parsed. Driven from the
        # pre-pass, the only place that knows which sections a given project
        # contributes, so it runs once per project per section.
        rows = self.data[section][projectName]
        defaults = [name for name, row in rows.items() if row['default']]
        if len(defaults) == 1:
            return
        if not defaults:
            self.logError(
                f"In file {self.diagnosticLocation(projectName)} (project "
                f"'{projectName}'), {section}: no entry declares default: true. "
                f"A project must declare exactly one default entry in its "
                f"{section}: section, because an unstated reference resolves to "
                f"the project default.")
            return
        # The message states what the parsed rows show, never what the file says:
        # default: is not boolean-validated, so an author writing 'no' lands here
        # too. A section is injected whole, so its one row is never the second.
        second = rows[defaults[1]]
        self.logError(
            f"In {self.diagnosticLocation(projectName, second['lc'])} (project "
            f"'{projectName}'), {section}: entry '{defaults[1]}' is a second entry "
            f"taken as the default; '{defaults[0]}' is already the default. A "
            f"project must declare exactly one default entry in its {section}: "
            f"section.")

    def _validateClockResetNames(self, projectName):
        # A clock and a reset are emitted as ports of the same module, so one name
        # cannot serve both. Checked once both sections are parsed; either may be
        # authored or injected.
        collisions = (self.data['clocks'][projectName].keys()
                      & self.data['resets'][projectName].keys())
        for name in sorted(collisions):
            self.logError(
                f"In {self.diagnosticLocation(projectName, self.data['resets'][projectName][name].get('lc'))} "
                f"(project '{projectName}'), '{name}' is declared in both the "
                f"clocks: and resets: sections. A clock and a reset become ports of "
                f"the same module, so one name cannot name both; rename one.")

    def _validateDefaultResetClock(self, projectName):
        # The default reset must belong to the default clock. Both defaults are
        # confirmed unique by now, and an unstated resets.clock is already
        # resolved to the default clock by _post_resolveReset.
        defaultClock = next(row for row in self.data['clocks'][projectName].values()
                            if row['default'])
        defaultReset = next(row for row in self.data['resets'][projectName].values()
                            if row['default'])
        if defaultReset['clock'] == defaultClock['clock']:
            return
        onDefaultClock = [row['reset'] for row in self.data['resets'][projectName].values()
                          if row['clock'] == defaultClock['clock']]
        if onDefaultClock:
            fix = f"mark one of {', '.join(onDefaultClock)} default: true instead"
        else:
            fix = (f"declare a reset on '{defaultClock['clock']}' and mark it "
                   f"default: true instead")
        self.logError(
            f"In {self.diagnosticLocation(projectName, defaultReset.get('lc'))} "
            f"(project '{projectName}'), default reset '{defaultReset['reset']}' "
            f"belongs to clock '{defaultReset['clock']}', but the default clock is "
            f"'{defaultClock['clock']}'. The default reset must belong to the "
            f"default clock; {fix}, or make '{defaultReset['clock']}' the default "
            f"clock.")

    def _resolvePositiveCount(self, section, itemkey, item, context, scopeLabel, field):
        # One rule for the count fields the co-simulation wrapper interpolates
        # verbatim, so authored and defaulted values are indistinguishable
        # downstream. Coercion is not cosmetic: an optional(N) schema default is
        # stored as the string from the schema text while an authored N is an int,
        # so without it one stored fact has two types. Nor is the range: nothing
        # else rejects a value below one or a non-integer.
        value = item[field]
        try:
            count = int(str(value))
        except ValueError:
            count = 0
        if count < 1:
            self.logError(
                f"In {self.diagnosticLocation(context, item.get('lc'))}{scopeLabel}, "
                f"{section}: entry '{itemkey}' declares "
                f"{field}: {value!r}, which is not a positive integer. The "
                f"generated co-simulation wrapper interpolates it verbatim, so "
                f"anything else becomes C++ that silently does the wrong thing - a "
                f"reset never asserted, a clock with no period - or does not "
                f"compile at all.")
            return False
        item[field] = count
        return True

    def _rejectOddPicosecondPeriod(self, itemkey, item, context):
        # The co-simulation wrapper toggles a clock every half period at the
        # 1 ps SystemC time resolution, so a period of an odd number of
        # picoseconds would silently run at another frequency. A period in
        # ns or us is a whole multiple of 1000 ps, so only ps can be odd.
        if item['timeUnit'] != 'ps' or item['period'] % 2 == 0:
            return
        self.logError(
            f"In {self.diagnosticLocation(context, item.get('lc'))}, clocks: "
            f"entry '{itemkey}' declares period: {item['period']} ps, an odd "
            f"number of picoseconds. The simulation clock toggles every half "
            f"period at a 1 ps time resolution, so its period must be an even "
            f"number of picoseconds. Use an even period, such as "
            f"{item['period'] + 1} ps.")

    # projectScope: the hook's context argument is the declaring projectName, not a file
    def _post_resolveClockPeriod(self, itemkey, item, projectName):
        if self._resolvePositiveCount('clocks', itemkey, item, projectName,
                                      f" (project '{projectName}')", 'period'):
            self._rejectOddPicosecondPeriod(itemkey, item, projectName)
        return item

    # A block clock's period (standalone-simulation only): the same
    # positive-integer coercion as the project's own clocks when the block
    # declares one, but unlike the project's this field has no schema default
    # (standalone resolution distinguishes declared from undeclared), so an
    # omitted period, stored as "", is left alone; any authored value,
    # 0 and false included, is checked. This node is also not projectScope,
    # so the hook's context argument is the block's own file.
    def _post_resolveBlockClockPeriod(self, itemkey, item, yamlFile):
        if item['period'] != "" and self._resolvePositiveCount('clocks', itemkey, item, yamlFile, "", 'period'):
            self._rejectOddPicosecondPeriod(itemkey, item, yamlFile)
        return item

    # projectScope: the hook's context argument is the declaring projectName, not a file
    def _post_resolveReset(self, itemkey, item, projectName):
        # A section carries one post hook, looked up by section name, so every
        # per-row rule this section has runs from here.
        self._resolvePositiveCount('resets', itemkey, item, projectName,
                                   f" (project '{projectName}')", 'releaseCycles')
        # An unstated clock: means the project's own default clock. Resolved once
        # here, for authored and injected rows alike, so no consumer re-implements
        # the rule and none sees an empty resets.clock. Total by construction:
        # clocks: is parsed and its default confirmed before resets: is parsed, and
        # a project authoring no clocks: inherits the built-in default.
        if item['clock']:
            return item
        default = next(row for row in self.data['clocks'][projectName].values()
                       if row['default'])
        item['clock'] = default['clock']
        # The clocks row was parsed with the projectName as its context, so its own
        # qualified key is what the scope: project validator would have built.
        item['clockKey'] = default['clockKey']
        return item

    def _resolveVariantBindingValue(self, row):
        # A binding value is either a literal int or the name of a constant the
        # user referenced; in the latter case valueKey is the qualified const key.
        valueKey = row.get('valueKey', '') or ''
        if valueKey:
            constEntry = self._parserResolver.lookupNamedRow(
                valueKey, 'variant binding value')
            return constEntry['value']
        return row['value']

    def checkIsParam(self, block, param, context):
        (varInfo, varContext) = self.lookupInScope('blocks', context, block)
        if varInfo:
            if 'params' in varInfo:
                return param in varInfo['params']

        return False

    def _lookupInGlobal(self, objType, name):
        ret = None
        found = False
        foundContext = None
        for qualification, rows in self.data[objType].items():
            if name in rows:
                if found:
                    printError(f"Duplicate key {name} found in global context during validation of {objType}")
                ret = rows[name]
                found = True
                foundContext = qualification
        return ret, foundContext

    def lookupInScope(self, objType, context, name):
        """Resolve an unqualified row name by walking the include chain of
        `context`. `_a2csystem` rows are visible from every non-global
        context as an implicit fallback.

        `context == 'global'` is the user-authored `scope: global` from
        schema validators: search every loaded qualification and treat
        duplicate matches as an error via `_lookupInGlobal`.

        `context == '_global'` is the internal sentinel populated by
        callers that need to walk every loaded context without duplicate
        diagnostics; the include chain stored in `yamlContext['_global']`
        already covers all of them, so this falls through the normal walk.

        Never interprets a `/` inside `name`. Returns
        (row, qualification) or (None, None)."""
        if context == 'global':
            return self._lookupInGlobal(objType, name)
        for qualification in self.yamlContext[context]:
            rows = self.data[objType].get(qualification, {})
            if name in rows:
                return rows[name], qualification
        sysRows = self.data[objType].get('_a2csystem', {})
        if name in sysRows:
            return sysRows[name], '_a2csystem'
        return None, None

    def _rowsInScope(self, targetSection, scope):
        """(row, qualification) pairs of `targetSection` in scope order: every
        qualification for 'global', else the include chain of `scope`, then
        `_a2csystem`. validateForeignKey and its failure hint share the walk."""
        if scope == 'global':
            qualifications = list(self.data[targetSection])
        else:
            qualifications = list(self.yamlContext[scope])
        if '_a2csystem' not in qualifications:
            qualifications.append('_a2csystem')
        for qualification in qualifications:
            for row in self.data[targetSection].get(qualification, {}).values():
                yield row, qualification

    def validateForeignKey(self, sourceRow, sourceSection, sourceField, context):
        """Validate a schema-declared foreign key on `sourceRow` against
        its declared target. The schema's plain/combo classification of
        the source field selects the branch:

        - Plain FK: resolve `sourceRow[sourceField]` through scoped
          lookup. SCHEMA_SPECIFICATION.md, Foreign-Key Invariants
          guarantees the target section is `flat` and `validator.field`
          names its storage key.
        - Combo FK: walk rows of the target section in scope order and
          match the source row's components against the target's
          component fields. SCHEMA_SPECIFICATION.md, Foreign-Key
          Invariants guarantees the combo sources
          on source and target are identical, so reading the unqualified
          component values on `sourceRow` is safe and the match is
          immune to `is_foreign_key` asymmetry between sections.

        Returns (targetRow, qualification) or (None, None)."""
        validator = self.schema.data['validator'][sourceSection + sourceField]
        targetSection = validator['section']
        targetFieldName = validator['field']
        sourceFieldObj = self.schema.get_node(sourceSection).get_field(sourceField)
        sourceCombo = sourceFieldObj.combo_sources

        if not sourceCombo:
            return self.lookupInScope(targetSection, context, sourceRow[sourceField])

        for row, qualification in self._rowsInScope(targetSection, context):
            if all(row[source] == sourceRow[source] for source in sourceCombo):
                return row, qualification
        return None, None

    def _sectionKeyLc(self, sections, section):
        # ruamel attaches line/col to a mapping's value, so a section's own lc points
        # at its body - the next line down in block style, and nowhere at all when
        # the body is null. Recover the key's position from the parent so a
        # diagnostic names the line the author wrote the section name on. Keyed by
        # the authored spelling, so look up before resolving a _mapto alias.
        if not hasattr(sections, 'lc') or section not in sections.lc.data:
            return None
        keyLine, keyCol = sections.lc.data[section][0], sections.lc.data[section][1]
        lc = type(sections.lc)()
        lc.line = keyLine
        lc.col = keyCol
        return lc

    def typeStructKinds(self, recorded, ret, where):
        """The sections a typeStruct field may resolve against: the tuple
        the schema recorded for a constant spelling, or the tuple selected by
        the sibling field's value for typeStruct(field, <sibling>). A sibling
        value that is absent or not a mode word is an error."""
        if isinstance(recorded, tuple):
            return recorded
        # The sibling is declared earlier, so it is already in the row: the
        # schema rejects a sibling whose type stores no value in the row. A
        # sibling authored `~` stores None.
        word = ret[recorded]
        if word is None:
            self.logError(f"{where}'s mode field '{recorded}' has no value, so the field cannot be resolved.")
        if isinstance(word, (list, dict)):
            self.logError(f"{where}'s mode field '{recorded}' must be a scalar, but got {word!r}.")
        kinds = self.schema.typeStructKindsForMode(word)
        if kinds is None:
            self.logError(f"{where}'s mode field '{recorded}' is '{word}', which is not 'type', 'struct', or 'typeStruct'.")
        return kinds

    def resolveTypeStruct(self, name, yamlFile, kinds, where):
        """Resolve a typeStruct field's name against the sections `kinds`
        allows, in the scope of `yamlFile` (its include chain, plus the
        `_a2csystem` fallback lookupInScope always applies). `name` is the
        row's raw value: None when the field is missing.

        Always looks up both 'types' and 'structures', so a hit in a
        section `kinds` does not allow can be named precisely instead of
        folded into "neither"; ambiguity (more than one allowed hit) is
        therefore reachable only when `kinds` allows both.

        `where` is the caller's already-built "In file ...: section ...,
        key:..., field ..." diagnostic prefix.

        Returns (key, kind): the qualified 'name/context' key and the
        resolved section ('types' or 'structures') on exactly one allowed
        hit. Anything else is an error reported through `where`."""
        if name is None:
            self.logError(f"{where} is missing.")
        if isinstance(name, (list, dict)):
            self.logError(f"{where}'s value must be a scalar, but got {name!r}.")
        noun = {'types': 'type', 'structures': 'structure'}
        hits = []
        for kind in ('types', 'structures'):
            (row, qualification) = self.lookupInScope(kind, yamlFile, name)
            if row:
                hits.append((kind, qualification))
        allowed = [hit for hit in hits if hit[0] in kinds]
        if len(allowed) == 1:
            (kind, qualification) = allowed[0]
            return (name + '/' + qualification, kind)
        if len(allowed) > 1:
            (kind0, context0), (kind1, context1) = allowed[0], allowed[1]
            self.logError(f"{where}, '{name}' is ambiguous: it names both a {noun[kind0]} (in {context0}) and a {noun[kind1]} (in {context1}) visible from this file. Rename one of them.")
        elif hits:
            (wrongKind, wrongContext) = hits[0]
            self.logError(f"{where} accepts only a {noun[kinds[0]]}; '{name}' is a {noun[wrongKind]} (in {wrongContext}).")
        else:
            self.logError(f"{where}, '{name}' is neither a type nor a structure in {yamlFile} or anything it includes.")

    def _scalarSeqItemLc(self, nested, index):
        # ruamel (round-trip) attaches line/col to the parent CommentedSeq, not to
        # scalar list elements (a bare str/int has no .lc). Recover the element's
        # position from the parent so flat-list rows carry a real line for error
        # reporting, mirroring the lc that mapping-style rows already get.
        # Synthesized (non-ruamel) lists have no .lc; those rows carry no line.
        if not hasattr(nested, 'lc'):
            return None
        line, col = nested.lc.item(index)
        lc = type(nested.lc)()
        lc.line = line
        lc.col = col
        return lc

    def _coerceSingular(self, sectionKey, item):
        # A _singular sub-table (e.g. signals.signalType, variants.params.value)
        # authors each entry as `<key>: <scalar>`. Wrap that scalar in a dict
        # keyed by the section's singular field so processSimple sees the normal
        # field mapping. Non-singular sections and dict items pass through
        # unchanged.
        if not isinstance(item, dict) and sectionKey in self.schema.data['singular']:
            return {self.schema.data['singular'][sectionKey]: item}
        return item

    def processSubTable(self, section, nested, yamlFile, nestedSchema, outerItemKey, context, outer = None):
        # Process nested table entries using the schema for the child section.
        ret = dict()
        nestedContext = context+section
        if nestedContext == 'memoriesports':
            pass
        if yamlFile not in self.data[nestedContext]:
            self.data[nestedContext][yamlFile] = OrderedDict()
        attribs = self.schema.data['attrib'].get(nestedContext, {})
        comboKey = self.schema.data['comboKey'].get(nestedContext, None)

        if 'list' in attribs:
            # if nested is a list of dictionaries then we will enumerate and process, however if it just a single enty, then it is just a key on its own
            if isinstance(nested[0], (dict, list)):
                # All list tables now have explicit keys defined in schema
                # The key value comes from item data, not from YAML anchor
                node = self.schema.get_node(nestedContext)

                for index, item in enumerate(nested):
                    # No anchor provided - key will come from item data
                    anchor = None

                    processed = self.processSimple(section, anchor, item, yamlFile, schema=nestedSchema, context=context, outer=outer)

                    # Get the key from the processed item's key field
                    key_field = node.storage_key_field if node else None
                    if not key_field:
                        self.logError(f"In file {self.diagnosticLocation(yamlFile)}, section {context}{section}, list table schema has no storage_key_field defined. This is a schema validation bug.")
                        exit(warningAndErrorReport())
                    if key_field not in processed:
                        self.logError(f"In file {self.diagnosticLocation(yamlFile)}, section {context}{section}, list table key field '{key_field}' not found in processed item. This is a processing bug.")
                        exit(warningAndErrorReport())
                    itemkey = processed[key_field]

                    ret[itemkey] = processed
                    self.data[nestedContext][yamlFile][itemkey] = processed
                    self.addFlatRecord(nestedContext, processed)
            else:
                # Simple list of scalar values; recover each element's line from
                # the parent sequence so the row carries a position for diagnostics.
                for index, item in enumerate(nested):
                    anchor = item
                    lc = self._scalarSeqItemLc(nested, index)
                    processed = self.processSimple(section, anchor, {'lc': lc} if lc is not None else {}, yamlFile, schema=nestedSchema, context=context, outer=outer)
                    itemkey = self.schema.data['key'][nestedContext]
                    itemkey = processed[itemkey]
                    ret[anchor] = processed
                    self.data[nestedContext][yamlFile][itemkey] = processed
                    self.addFlatRecord(nestedContext, processed)

        elif 'singleEntryList' in attribs:
            # Handle singleEntryList separately - items from a list become individual records
            for index, item in enumerate(nested):
                anchor = item
                lc = self._scalarSeqItemLc(nested, index)
                processed = self.processSimple(section, anchor, {'lc': lc} if lc is not None else {}, yamlFile, schema=nestedSchema, context=context, outer=outer)
                itemkey = self.schema.data['key'][nestedContext]
                itemkey = processed[itemkey]
                ret[anchor] = processed
                self.data[nestedContext][yamlFile][itemkey] = processed
                self.addFlatRecord(nestedContext, processed)

        else:
            if isinstance(nested, list):
                if comboKey:
                    itemkeyName = self.schema.data['key'][nestedContext]
                    itemkey = ""
                    for item in nested:
                        listret = self.processSimple(section, itemkey, item, yamlFile, schema=nestedSchema, context=context, outer=outer)
                        ret[listret[itemkeyName]] = listret
                        self.data[nestedContext][yamlFile][listret[itemkeyName]] = listret
                        self.addFlatRecord(nestedContext, listret)
                else:
                    printError(f"{self.diagnosticLocation(yamlFile, nested.lc)} {nested} unexpected in list format in file {context} this is either a schema or file error")
                    exit(warningAndErrorReport())

            else:
                if 'dataGroup' in attribs:
                    ret = self.processSimple(section, outerItemKey, nested, yamlFile, schema=nestedSchema, context=context, outer=outer)
                else:
                    for itemkey, item in nested.items():
                        item = self._coerceSingular(nestedContext, item)
                        processed = self.processSimple(section, itemkey, item, yamlFile, schema=nestedSchema, context=context, outer=outer)
                        storageKey = self.schema.data['key'][nestedContext]
                        storageKey = processed[storageKey]
                        ret[itemkey] = processed
                        self.data[nestedContext][yamlFile][storageKey] = processed
                        self.addFlatRecord(nestedContext, processed)
        return ret

    # add an item to the database
    def addRecord(self, table, yamlFile, itemkey, entry, schema, outerEntry=None):
        if self.schema.data['multiEntry'][table]:
            # for this case we want to iterate over the items
            loop = entry
        else:
            # there is only one item, so pretend its a single entry multi item to allow looping
            loop = {itemkey: entry}
        for myEntryKey, myEntry in loop.items():
            comma = ''
            values = ''
            valueList = list()
            params = ''
            for col in schema:
                value = None
                # detect inner table
                if isinstance(schema[col], dict):
                    if col in myEntry:
                        self.addRecord(table+col, yamlFile, itemkey, myEntry[col], schema[col], outerEntry=entry)
                    continue
                if schema[col] == 'key':
                    value = myEntry.get(col, myEntryKey)
                if schema[col] in ['outerkey', 'outerkeyKey', 'outer']:
                    value = myEntry.get(col, outerEntry.get(col, None))
                    if value is None:
                        self.logError(f"In file {self.diagnosticLocation(yamlFile, myEntry.get('lc'))}, section {table}, key:{itemkey} is missing required field {col}")
                if schema[col] == 'context':
                    value = yamlFile
                if value is None:
                    value = myEntry[col]
                    if value is None:
                        value = ''
                valueList.append(value)
                params = f"{params}{comma} ? "
                comma = ', '

            sql = f"INSERT INTO {table} ({self.schema.data['colsSQL'][table]}) values ({params})"
            # use parameterized sql to finally fix the damn appostrophe
            try:
                g.cur.execute(sql, valueList)
            except sqlite3.InterfaceError as e:
                print(f"ERROR inserting into {table}:")
                print(f"  SQL: {sql}")
                print(f"  Values: {valueList}")
                print(f"  Value types: {[type(v) for v in valueList]}")
                raise
