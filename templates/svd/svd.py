"""CMSIS-SVD spelling of getRegisterMapView: one device with one peripheral
per instance window that holds registers, for svd2rust and other SVD readers.
ACCESS gives the SVD terms for each regType name."""

from collections import namedtuple
from xml.sax.saxutils import escape

from pysrc.regAccessTypes import ACCESS_TYPES

# describe: the register description ends with the type's behavior from
# pysrc/regAccessTypes.py, for a behavior the SVD terms do not state.
SvdAccess = namedtuple('SvdAccess', ['access', 'modifiedWriteValues', 'readAction', 'resetZero', 'describe'])

ACCESS = {
    'rw': SvdAccess('read-write', None, None, False, False),
    'ro': SvdAccess('read-only', None, None, False, False),
    'ext': SvdAccess('read-write', None, None, False, False),
    'wo': SvdAccess('write-only', None, None, False, False),
    'w1c': SvdAccess('read-write', 'oneToClear', None, False, False),
    'w1s': SvdAccess('read-write', 'oneToSet', None, False, False),
    'w1t': SvdAccess('read-write', 'oneToToggle', None, False, False),
    'w0c': SvdAccess('read-write', 'zeroToClear', None, False, False),
    'w0s': SvdAccess('read-write', 'zeroToSet', None, False, False),
    'w0t': SvdAccess('read-write', 'zeroToToggle', None, False, False),
    'wc': SvdAccess('read-write', 'clear', None, False, False),
    'ws': SvdAccess('read-write', 'set', None, False, False),
    'rc': SvdAccess('read-only', None, 'clear', False, True),
    'rs': SvdAccess('read-only', None, 'set', False, True),
    'wrc': SvdAccess('read-write', None, 'clear', False, True),
    'wrs': SvdAccess('read-write', None, 'set', False, True),
    'w1': SvdAccess('read-writeOnce', None, None, False, False),
    'wo1': SvdAccess('writeOnce', None, None, False, False),
    'w1p': SvdAccess('write-only', None, None, True, True),
}

# A register wider than the bus becomes 32-bit words named <register>_0,
# <register>_1, ... at 4-byte steps. On a 32-bit CPU a 64-bit access is two
# 32-bit accesses in no set order, which a register with side effects cannot
# take.
BUS_BITS = 32
# A register array is a dim list (<register>%s), not a dim array
# (<register>[%s]). SVDConv takes a dim array only when its stride equals the
# register size, and register arrays are spaced at the register alignment.
DIM_LIST = '%s'


def identifier(name):
    """A field name such as arr[1] or cfg.mode spelled as an SVD identifier."""
    return name.replace('.', '_').replace('[', '_').replace(']', '')


def hexValue(value):
    return f"0x{value:X}"


def mask(bits):
    return (1 << bits) - 1


def element(indent, tag, text):
    return f"{'  ' * indent}<{tag}>{escape(str(text))}</{tag}>"


def registerWords(reg):
    """(name, byte offset, size in bits, lowest register bit) of each SVD
    register that spells reg."""
    name = reg['name'] + (DIM_LIST if reg['count'] is not None else '')
    if reg['width'] <= BUS_BITS:
        return [(name, 0, BUS_BITS, 0)]
    words = (reg['width'] + BUS_BITS - 1) // BUS_BITS
    return [(f"{name}_{k}", k * BUS_BITS // 8, BUS_BITS, k * BUS_BITS) for k in range(words)]


def fieldLines(indent, reg, lowBit, size):
    access = ACCESS[reg['accessType']]
    out = []
    for f in reg['fields']:
        lo, hi = max(f['lsb'], lowBit), min(f['msb'], lowBit + size - 1)
        if f['reserved'] or lo > hi:
            continue
        whole = (lo, hi) == (f['lsb'], f['msb'])
        part = '' if whole else f"Bits [{hi - f['lsb']}:{lo - f['lsb']}] of field {f['name']}."
        desc = '\n'.join(text for text in (f['desc'], part) if text)
        out.append(f"{'  ' * indent}<field>")
        out.append(element(indent + 1, 'name', identifier(f['name'])))
        if desc:
            out.append(element(indent + 1, 'description', desc))
        out.append(element(indent + 1, 'bitOffset', lo - lowBit))
        out.append(element(indent + 1, 'bitWidth', hi - lo + 1))
        out.append(element(indent + 1, 'access', access.access))
        if access.modifiedWriteValues:
            out.append(element(indent + 1, 'modifiedWriteValues', access.modifiedWriteValues))
        if access.readAction:
            out.append(element(indent + 1, 'readAction', access.readAction))
        if f['enum'] and whole:
            out.append(f"{'  ' * (indent + 1)}<enumeratedValues>")
            for e in f['enum']:
                out.append(f"{'  ' * (indent + 2)}<enumeratedValue>")
                out.append(element(indent + 3, 'name', e['name']))
                if e['desc']:
                    out.append(element(indent + 3, 'description', e['desc']))
                out.append(element(indent + 3, 'value', hexValue(e['value'])))
                out.append(f"{'  ' * (indent + 2)}</enumeratedValue>")
            out.append(f"{'  ' * (indent + 1)}</enumeratedValues>")
        out.append(f"{'  ' * indent}</field>")
    return out


def registerLines(indent, reg):
    access = ACCESS[reg['accessType']]
    reset = 0 if access.resetZero else reg['reset']
    note = f"{reg['accessType']}: {ACCESS_TYPES[reg['accessType']].behavior}." if access.describe else ''
    desc = '\n'.join(text for text in (reg['desc'], note) if text)
    out = []
    for name, offset, size, lowBit in registerWords(reg):
        out.append(f"{'  ' * indent}<register>")
        if reg['count'] is not None:
            out.append(element(indent + 1, 'dim', reg['count']))
            out.append(element(indent + 1, 'dimIncrement', hexValue(reg['stride'])))
        out.append(element(indent + 1, 'name', name))
        if desc:
            out.append(element(indent + 1, 'description', desc))
        out.append(element(indent + 1, 'addressOffset', hexValue(reg['offset'] + offset)))
        out.append(element(indent + 1, 'size', size))
        out.append(element(indent + 1, 'access', access.access))
        out.append(element(indent + 1, 'resetValue', hexValue((reset >> lowBit) & mask(size))))
        out.append(element(indent + 1, 'resetMask', hexValue(mask(size))))
        out.append(f"{'  ' * (indent + 1)}<fields>")
        out += fieldLines(indent + 2, reg, lowBit, size)
        out.append(f"{'  ' * (indent + 1)}</fields>")
        out.append(f"{'  ' * indent}</register>")
    return out


def addressBlocks(inst):
    """(offset, size, usage) in address order: each memory a buffer, and each
    run of registers between memories one registers block."""
    spans = []
    for reg in inst['registers']:
        words = registerWords(reg)
        size = words[-1][1] + words[-1][2] // 8
        if reg['count'] is not None:
            size += (reg['count'] - 1) * reg['stride']
        spans.append((reg['offset'], reg['offset'] + size, 'registers'))
    spans += [(m['offset'], m['offset'] + m['size'], 'buffer') for m in inst['memories']]
    blocks = []
    for start, end, usage in sorted(spans):
        if blocks and usage == 'registers' and blocks[-1][2] == 'registers':
            blocks[-1][1] = max(blocks[-1][1], end)
        else:
            blocks.append([start, end, usage])
    return [(start, end - start, usage) for start, end, usage in blocks]


def peripheralName(inst):
    """The <NAME> of each BASE_ADDR_<NAME> define the firmware header adds up
    to the base address, joined with '_'."""
    return '_'.join(inst['headerPath']).upper()


def peripheralLines(view, inst):
    # An SVD peripheral needs a register; the C headers still give a
    # memory-only instance its base address.
    if not inst['registers']:
        return [f"    <!-- {escape(peripheralName(inst))} at {hexValue(inst['base'])} holds only memories and has "
                f"no peripheral; the C headers give its base address. -->"]
    if inst['sameAs'] is not None:
        base = peripheralName(view['instances'][inst['sameAs']])
        return [f'    <peripheral derivedFrom="{escape(base)}">',
                element(3, 'name', peripheralName(inst)),
                element(3, 'baseAddress', hexValue(inst['base'])),
                '    </peripheral>']
    out = ['    <peripheral>', element(3, 'name', peripheralName(inst))]
    if inst['desc']:
        out.append(element(3, 'description', inst['desc']))
    out += [element(3, 'groupName', inst['block']), element(3, 'baseAddress', hexValue(inst['base']))]
    for offset, size, usage in addressBlocks(inst):
        out += ['      <addressBlock>', element(4, 'offset', hexValue(offset)), element(4, 'size', hexValue(size)),
                element(4, 'usage', usage), '      </addressBlock>']
    out.append('      <registers>')
    for reg in inst['registers']:
        out += registerLines(4, reg)
    out.append('      </registers>')
    out.append('    </peripheral>')
    return out


def render(args, prj, view):
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<device schemaVersion="1.3" xmlns:xs="http://www.w3.org/2001/XMLSchema-instance" '
           'xs:noNamespaceSchemaLocation="CMSIS-SVD.xsd">',
           element(1, 'name', view['project']),
           element(1, 'version', '1.0'),
           element(1, 'description', view['desc']),
           element(1, 'addressUnitBits', 8),
           element(1, 'width', BUS_BITS),
           element(1, 'size', BUS_BITS),
           element(1, 'access', 'read-write'),
           element(1, 'resetValue', hexValue(0)),
           element(1, 'resetMask', hexValue(mask(BUS_BITS))),
           '  <peripherals>']
    for inst in view['instances']:
        out += peripheralLines(view, inst)
    out += ['  </peripherals>', '</device>']
    return '\n'.join(out) + '\n'
