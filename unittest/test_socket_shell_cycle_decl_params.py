#!/usr/bin/env python3
"""A Config-templated socket shell declares its per-beat ports in
end_of_elaboration().

A socket shell whose port_socket() moves beats one at a time (an axi_read or
axi_write drive row, cycleDecl in the socket catalog view) declares the port
in end_of_elaboration(), before the run starts, as the channel asserts. On a
block with its own parameters the shell is a template<typename Config> class
whose ports live in a dependent base, so the definition needs the template
declaration and this-> port references. The test renders the shell's
constructor section for such a block, checks the definition, and compiles it
into a probe where the ports are members of a templated base: the probe builds
only if both are right, and its run shows the declaration made once per port,
in end_of_elaboration().
"""

import importlib.util
import os
import re
import subprocess
import sys
import tempfile

from test_watchdog_no_terminator import buildProbe

test_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.dirname(test_dir)
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

FAILURES = []


def check(condition, message, detail=''):
    print(f"  {'PASS' if condition else 'FAIL'}: {message}")
    if not condition:
        if detail:
            print(detail)
        FAILURES.append(message)


def load_template(name):
    path = os.path.join(base_dir, 'templates', 'systemc', f'{name}.py')
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def row(port, interface_type, role, cycle_decl):
    return {'port': port, 'nameSuffix': f'.{port}', 'interfaceType': interface_type, 'direction': 'dst',
            'role': role, 'hasPortSocket': True, 'observeSuffix': None, 'block': 'shell',
            'sourceType': 'connections', 'cycleDecl': cycle_decl}


class Project:
    def getSocketCatalogView(self, qualBlock, block_data=None):
        return {'ports': [row('rd', 'axi_read', 'drive', True), row('wr', 'axi_write', 'drive', True),
                          row('irq', 'status', 'observe', False)]}


DATA = {'blockName': 'shell', 'blockModuleName': 'shell', 'qualBlock': 'shellKey', 'hasOwnParams': True}

PROBE = r"""
#include "systemc.h"
#include <cstdio>
#include <string>
#include <string_view>

struct portStub {};
static int declared = 0;
void port_socket_declare(portStub &, const std::string &name)
{
    declared++;
    std::printf("DECLARE %s eoe=%d\n", name.c_str(), sc_get_status() == SC_END_OF_ELABORATION);
}
namespace shellSocketCatalog {
inline std::string name_rd(std::string_view instance) { return std::string(instance) + ".rd"; }
inline std::string name_wr(std::string_view instance) { return std::string(instance) + ".wr"; }
}

template <typename Config>
struct shellBase : sc_module {
    portStub rd, wr, irq;
    explicit shellBase(sc_module_name n) : sc_module(n) {}
};
template <typename Config>
struct shellSocket : shellBase<Config> {
    explicit shellSocket(sc_module_name n) : shellBase<Config>(n) {}
    void end_of_elaboration() override;
};

@@DEFINITION@@

struct cfg {};
int sc_main(int, char *[])
{
    shellSocket<cfg> s("s");
    sc_start(1, SC_NS);
    std::printf("DECLARED %d\n", declared);
    return 0;
}
"""


def test_param_shell_declares_in_end_of_elaboration():
    init = load_template('constructorSocket').constructorInitSocket(None, Project(), DATA)
    m = re.search(r'template<typename Config>\nvoid shellSocket<Config>::end_of_elaboration\(void\) \{\n.*?\n\}\n',
                  init, re.S)
    check(m is not None, "the shell defines a templated end_of_elaboration()", init)
    if not m:
        return
    definition = m.group(0)
    check('    port_socket_declare(this->rd, shellSocketCatalog::name_rd(this->name()));\n' in definition and
          '    port_socket_declare(this->wr, shellSocketCatalog::name_wr(this->name()));\n' in definition and
          'irq' not in definition,
          "it declares each axi_read and axi_write drive port through this->, and no observe port", definition)
    with tempfile.TemporaryDirectory(prefix='a2c_skt_param_decl_') as tmpdir:
        binPath = buildProbe(tmpdir, PROBE.replace('@@DEFINITION@@', definition))
        if not os.path.isfile(binPath):
            check(False, f"the probe with the generated definition must build: {binPath}")
            return
        env = dict(os.environ, LD_LIBRARY_PATH=os.environ.get('SYSTEMC_LIBDIR', ''))
        run = subprocess.run([binPath], capture_output=True, text=True, timeout=60, cwd=tmpdir, env=env)
        out = run.stdout + run.stderr
        check(run.returncode == 0 and 'DECLARE s.rd eoe=1' in out and 'DECLARE s.wr eoe=1' in out and
              'DECLARED 2' in out,
              "the generated definition compiles in a Config-templated shell and declares both ports once, "
              "in end_of_elaboration()", out[-2000:])


if __name__ == '__main__':
    test_param_shell_declares_in_end_of_elaboration()
    if FAILURES:
        print("SOME TESTS FAILED")
        sys.exit(1)
    print("ALL TESTS PASSED")
