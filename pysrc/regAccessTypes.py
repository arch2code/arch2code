"""Register access types. For each name regType accepts, the table gives the
text the register specification legend shows, the regType the generators
build the register as, and whether a firmware read changes the value. A name
whose regType is another name is built as that type until the generators
support it natively."""

from collections import namedtuple

AccessType = namedtuple('AccessType', ['behavior', 'regType', 'changesOnRead'])

ACCESS_TYPES = {
    'rw': AccessType('storage in the generated register handler, reset to the register defaultValue', 'rw', False),
    'ro': AccessType('read only, driven by the owning block; the reset shown is the register defaultValue',
                     'ro', False),
    'ext': AccessType('storage in the owning block, which handles every read and write; the reset shown is the '
                      'register defaultValue', 'ext', False),
    'memory': AccessType('a memory-decoded register or a memory with regAccess, read and written through the '
                         'memory port', 'memory', False),
    'wo': AccessType('write sets the value; read returns 0', 'ext', False),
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
    'w1': AccessType('only the first write after reset takes effect', 'ext', False),
    'wo1': AccessType('only the first write after reset takes effect; reads return 0', 'ext', False),
}
