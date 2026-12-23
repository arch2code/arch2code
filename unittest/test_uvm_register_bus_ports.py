#!/usr/bin/env python3
"""An address-bus port that carries data keeps its UVM checks.

ahb and apb are address buses: either can be a register bus, which the
register model checks, or a data path, which the env checks like any other
port. The view decides by the port's role, not its type. A data-path output
gets a transaction counter, and so feeds wait_for_outputs and the fail,
rt-fire and model-mismatch tests. A data-path link between children gets a
passive monitor. The register bus gets neither: every port of a router, the
register-bus port of a leaf, and any link with one of those at an end.

A copy of `fixtures/uvm-blocks` replaces ubDut's stream output with an ahb
manager port that drives uSink. The view must count that port, build the fail
test on its counter, and still see ubDut's APB registerPorts port and every
port of ubRouter as the register bus. A projectOpen stand-in then checks which
links between children getUvmInternalMonitors watches.
"""

import os
import shutil
import subprocess
import sys
import tempfile

from _addrctl_helpers import base_dir, test_dir
from _tmp_helpers import remove_tree
import pysrc.intf_gen_utils as intf_gen_utils
from pysrc.processYaml import projectOpen


FIXTURE = os.path.join(test_dir, 'fixtures', 'uvm-blocks')
ARCH = os.path.join('yaml', 'uvmBlocks.yaml')
PROJECT = os.path.join('prj', 'yaml', 'uvmBlocksProject.yaml')
DB = 'uvmBlocks.db'

EDITS = [
    ('    ubRegs:\n        desc: "Register bus"\n',
     '    ubAhb:\n'
     '        desc: "AHB data path out of the DUT"\n'
     '        interfaceType: ahb\n'
     '        structures:\n'
     '            - { structure: ubAddrSt, structureType: addr_t }\n'
     '            - { structure: ubWordSt, structureType: data_t }\n'
     '    ubRegs:\n        desc: "Register bus"\n'),
    ('            out: { interface: ubStream, direction: src }\n',
     '            mem: { interface: ubAhb, direction: src }\n'),
    ('    - { interface: ubStream, src: uDut, srcport: out, dst: uSink, dstport: in, name: outLink }\n',
     '    - { interface: ubAhb, src: uDut, srcport: mem, dst: uSink, dstport: mem, name: memLink }\n'),
]

FAILURES = []


def check(condition, message):
    print(f"  {'PASS' if condition else 'FAIL'}: {message}")
    if not condition:
        FAILURES.append(message)


def make_db(project):
    env = os.environ.copy()
    env['NO_COLOR'] = '1'
    cmd = ['make', '-C', project, f'REPO_ROOT={project}', f'A2C_ROOT={base_dir}',
           f'A2C_PRJ_YAML={os.path.join(project, PROJECT)}', 'db']
    return subprocess.run(cmd, capture_output=True, text=True, timeout=600, env=env)


def edit_fixture(project):
    path = os.path.join(project, ARCH)
    with open(path) as f:
        text = f.read()
    for old, new in EDITS:
        if text.count(old) != 1:
            raise RuntimeError(f"fixture no longer carries the single anchor {old!r}")
        text = text.replace(old, new)
    with open(path, 'w') as f:
        f.write(text)


def check_project(project):
    prj = projectOpen(os.path.join(project, DB))
    blockKey = {row['block']: key for key, row in prj.data['blocks'].items()}
    uvm = prj.getBlockData(blockKey['ubDut'])['uvm']
    counters = {port['name']: port['counter'] for port in uvm['ports']}
    check(counters.get('mem') == 'mem_counter',
          f"the ahb data-path output mem gets its counter (ports and counters: {counters})")
    check(uvm['failTest'] is not None and uvm['failTest']['counter'] == 'mem_counter',
          f"the fail test is built on mem's counter (failTest: {uvm['failTest']})")
    check(uvm['rtFireTest'] is not None, "the rt-fire test is generated from the counted ahb port")
    check(uvm['registerBus'] is not None and uvm['registerBus']['port'] == 'ubRegs',
          "the register model still drives the APB registerPorts port")
    check(prj.isRegisterBusPort(blockKey['ubDut'], 'ubRegs'), "ubDut's registerPorts port is the register bus")
    check(not prj.isRegisterBusPort(blockKey['ubDut'], 'mem'), "ubDut's ahb mem port is a data path")
    check(prj.isRegisterBusPort(blockKey['ubRouter'], 'ubRegs'), "a router's upstream port is the register bus")


def check_internal_monitors():
    """Links between children: an ahb and an apb data path, which the env
    watches, and three register-bus links it leaves to the register model:
    into a router's upstream port, out of a router, and straight into a
    leaf's register-bus port."""
    conns = {
        'ahbPath': {'srcKey': 'uDma', 'srcport': 'mem', 'dstKey': 'uMem', 'dstport': 'mem', 'type': 'ahb'},
        'apbPath': {'srcKey': 'uDma', 'srcport': 'cfg', 'dstKey': 'uPeriph', 'dstport': 'cfg', 'type': 'apb'},
        'busIn': {'srcKey': 'uCpu', 'srcport': 'bus', 'dstKey': 'uRouter', 'dstport': 'bus', 'type': 'apb'},
        'busOut': {'srcKey': 'uRouter', 'srcport': 'bus_uLeaf', 'dstKey': 'uLeaf', 'dstport': 'regs', 'type': 'ahb'},
        'busDirect': {'srcKey': 'uCpu', 'srcport': 'bus2', 'dstKey': 'uLeaf2', 'dstport': 'regs', 'type': 'ahb'},
    }
    for name, conn in conns.items():
        conn['name'] = name
        conn['clock'] = 'clk'
        conn['effectiveBackpressure'] = True
    bp = {'timing': 'elastic', 'backpressure': {'default': True, 'overridable': False}}
    defs = {'ahb': {'uvmAgent': True, 'addressBus': True, **bp}, 'apb': {'uvmAgent': True, 'addressBus': True, **bp}}
    saved = (intf_gen_utils.get_intf_data, intf_gen_utils.get_intf_type, intf_gen_utils.get_channel_name)
    intf_gen_utils.get_intf_data = lambda conn, prj: {'interfaceType': conn['type'], 'structures': conn}
    intf_gen_utils.get_intf_type = lambda intfType, ret: intfType
    intf_gen_utils.get_channel_name = lambda conn: conn['name']
    try:
        fake = projectOpen.__new__(projectOpen)
        instances = {'uDma': 'dma', 'uMem': 'mem', 'uPeriph': 'periph', 'uCpu': 'cpu', 'uRouter': 'router',
                     'uLeaf': 'leaf', 'uLeaf2': 'leaf'}
        fake.data = {
            'instances': {key: {'instanceTypeKey': block} for key, block in instances.items()},
            'blocks': {block: {'addressBlock': {'upstreamPort': 'bus'} if block == 'router' else None}
                       for block in instances.values()},
            'blockClocksResets': {'leaf': [{'registerBusPort': 'regs'}], 'periph': [{'registerBusPort': 'regs'}],
                                  'dma': [{'registerBusPort': None}]},
        }
        fake.getIntfParamBindings = lambda intfDef, conn: []
        ret = {'connectDouble': {'connections': conns}, 'interface_defs': defs}
        monitors, unmonitored = projectOpen.getUvmInternalMonitors(
            fake, ret, [{'clock': 'clk', 'vif': 'clk_vif'}], set())
    finally:
        intf_gen_utils.get_intf_data, intf_gen_utils.get_intf_type, intf_gen_utils.get_channel_name = saved
    watched = [m['name'] for m in monitors]
    check(watched == ['ahbPath', 'apbPath'],
          f"the env watches the ahb and apb data-path links and no register-bus link (watched: {watched})")
    check(unmonitored == [], f"no link is left unwatched for a reason (got {unmonitored})")


def run_all_tests():
    tmp = tempfile.mkdtemp(prefix='uvm_register_bus_ports_', dir=test_dir)
    try:
        project = os.path.join(tmp, 'prj')
        shutil.copytree(FIXTURE, project)
        edit_fixture(project)
        result = make_db(project)
        if result.returncode != 0:
            check(False, f"make db accepts the fixture with an ahb data-path port (rc={result.returncode})")
            print(result.stdout + result.stderr)
        else:
            check_project(project)
    finally:
        remove_tree(tmp)
    check_internal_monitors()
    if FAILURES:
        print(f"\n  SOME TESTS FAILED ({len(FAILURES)})")
        return 1
    print("\n  ALL TESTS PASSED!")
    return 0


if __name__ == '__main__':
    sys.exit(run_all_tests())
