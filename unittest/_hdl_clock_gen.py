"""The generated HDL wrapper's clock code, for unit tests that run it outside a project.

clock_module() returns a C++ module built from templates/systemc/module_hdl_wrapper.py: the
clock declarations, constructor lines and clock_gen_<clock>__m() thunks its section functions
emit, and clock_step(), clock_gen_gatable(), toggle_clock() and clock_gen() cut from the class
template. A test therefore runs the clock code a project's wrapper runs, not a copy of it.
"""

import os
import re
import sys

from _addrctl_helpers import base_dir

sys.path.insert(0, base_dir)
from templates.systemc import module_hdl_wrapper as _mhw  # noqa: E402

_METHODS = ('void clock_step(', 'static bool clock_gen_gatable(', 'void toggle_clock(', 'void clock_gen(')

# Lockstep is off in a unit test: the sync socket is never connected.
_SOCKET_STUBS = '''\
static inline bool socketSyncLockstepEnabled() { return false; }
static inline bool socketSyncSocketConnected() { return false; }
static inline bool socketSyncTimeGated() { return false; }
static inline sc_core::sc_time socketSyncClockHalfPeriod() { return sc_core::SC_ZERO_TIME; }
static inline void socketSyncWaitClockEdge() {}
'''


def _method(text, signature):
    start = text.index(signature)
    start = text.rindex('\n', 0, start) + 1
    depth = 0
    for i in range(text.index('{', start), len(text)):
        if text[i] == '{':
            depth += 1
        elif text[i] == '}':
            depth -= 1
            if depth == 0:
                return text[start:i + 1]
    raise ValueError(f'unbalanced braces after {signature!r} in the wrapper template')


def _start_level_defines(text):
    m = re.search(r'#if defined\(VCS_DUT\)[^\n]*\n#define A2C_HDL_CLOCK_START.*?#endif\n', text, re.S)
    if not m:
        raise ValueError('the wrapper template no longer defines A2C_HDL_CLOCK_START')
    return m.group(0)


def clock_module(cls, clocks, socket_stubs=False):
    """C++ text of sc_module cls driving each clock in clocks, a list of (name, period, unit)
    with unit 'ps', 'ns' or 'us'. The clock signal is member <name>, its bfmDirectFall record
    clock_gen_<name>_fall_."""
    data = {'wrapperClocks': [{'clock': c, 'direction': 'input', 'period': p, 'timeUnit': u}
                              for c, p, u in clocks]}
    tmpl = _mhw.sec_hdl_sc_wrapper_class_template
    ind = lambda s, n: '\n'.join((' ' * n + l) if l else l for l in s.split('\n'))
    init = ',\n'.join(x for x in (_mhw.sec_clock_ctor_init(None, None, data),
                                  _mhw.sec_clock_half_ctor_init(None, None, data)) if x)
    guard = f'A2C_GEN_CLOCK_{cls.upper()}_H'
    return (f'#ifndef {guard}\n#define {guard}\n'
            '// Built by unittest/_hdl_clock_gen.py from templates/systemc/module_hdl_wrapper.py.\n'
            '#include "systemc.h"\n'
            + ('' if socket_stubs else '#include "socketSync.h"\n')
            + '#include "bfmClockEdge.h"\n'
            + (_SOCKET_STUBS if socket_stubs else '')
            + '#ifndef A2C_HDL_CLOCK_START\n' + _start_level_defines(tmpl) + '#endif\n'
            f'struct {cls} : public sc_module {{\n'
            f'    SC_HAS_PROCESS({cls});\n'
            + ind(_mhw.sec_clock_decl(None, None, data), 4) + '\n'
            + ind(_mhw.sec_clock_half_decl(None, None, data), 4) + '\n'
            f'    explicit {cls}(sc_module_name modulename) :\n'
            '        sc_module(modulename),\n'
            + ind(init, 8) + '\n    {\n'
            + ind(_mhw.sec_clock_start(None, None, data, 'A2C_HDL_CLOCK_START'), 8) + '\n'
            + ind(_mhw.sec_clock_threads(None, None, data), 8) + '\n    }\n'
            + '\n'.join(_method(tmpl, s) for s in _METHODS) + '\n'
            + ind(_mhw.sec_clock_gens(None, None, data), 4) + '\n'
            '};\n#endif\n')


def write_clock_header(path, cls, clocks, socket_stubs=False):
    with open(path, 'w') as f:
        f.write(clock_module(cls, clocks, socket_stubs))
    return path


if __name__ == '__main__':
    print(clock_module('a2cGenClock', [('clk', 10, 'ns')]))
