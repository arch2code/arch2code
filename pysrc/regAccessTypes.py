"""Register access types. For each name regType accepts, the table gives the
text the register specification legend shows, the regType the generators
build the register as, and whether a firmware read changes the value.

wo, w1 and wo1 are built as rw: the register handler owns the storage and the
block gets the value on a status port. readsZero makes a firmware read return
0, and writeOnce keeps one written flag per field, so a field takes only its
first write after reset. Each other name whose regType is ext is built as ext until
the generators support it natively."""

from collections import namedtuple

AccessType = namedtuple('AccessType', ['behavior', 'regType', 'changesOnRead', 'readsZero', 'writeOnce'],
                        defaults=(False, False))

ACCESS_TYPES = {
    'rw': AccessType('storage in the generated register handler, reset to the register defaultValue', 'rw', False),
    'ro': AccessType('read only, driven by the owning block; the reset shown is the register defaultValue',
                     'ro', False),
    'ext': AccessType('storage in the owning block, which handles every read and write; the reset shown is the '
                      'register defaultValue', 'ext', False),
    'memory': AccessType('a memory-decoded register or a memory with regAccess, read and written through the '
                         'memory port', 'memory', False),
    'wo': AccessType('storage in the generated register handler, as rw; a read returns 0', 'rw', False,
                     readsZero=True),
    'w1c': AccessType('write 1 clears a bit; hardware sets it', 'ext', False),
    'w1s': AccessType('write 1 sets a bit; hardware clears it', 'ext', False),
    'rc': AccessType('read returns the value, then clears it', 'ext', True),
    'w1p': AccessType('write 1 sends a one-cycle pulse; read returns 0', 'ext', False),
    'w1t': AccessType('write 1 toggles a bit', 'ext', False),
    'w0c': AccessType('write 0 clears a bit', 'ext', False),
    'w0s': AccessType('write 0 sets a bit', 'ext', False),
    'w0t': AccessType('write 0 toggles a bit', 'ext', False),
    'wc': AccessType('any write clears all bits', 'ext', False),
    'ws': AccessType('any write sets all bits', 'ext', False),
    'rs': AccessType('read returns the value, then sets all bits', 'ext', True),
    'wrc': AccessType('read and write; a read clears all bits', 'ext', True),
    'wrs': AccessType('read and write; a read sets all bits', 'ext', True),
    'w1': AccessType('storage in the generated register handler, as rw; each field takes only its first write '
                     'after reset, later writes to it are dropped', 'rw', False, writeOnce=True),
    'wo1': AccessType('as w1, and a read returns 0', 'rw', False, readsZero=True, writeOnce=True),
}
