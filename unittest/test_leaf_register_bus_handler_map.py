#!/usr/bin/env python3
"""A routed leaf's register bus is the port its register handler serves, not
any address-bus port it maps to a child.

ahb and apb are address buses, so a leaf can map an ahb data path to one of
its own children as well as receive its registers on apb. projectOpen reads
the leaf's register-bus interface and port from the connectionMap that joins
the leaf to its synthesised register handler. A copy of `fixtures/uvm-blocks`
gives ubDut, whose registers come in on the APB port ubRegs, a child uMemCtl
that drives ubDut's ahb manager port mem through a connectionMap declared
before the handler's. The block view must still name ubRegs as the register
bus, on the APB interface.
"""

import os
import shutil
import subprocess
import sys
import tempfile

from _addrctl_helpers import base_dir, test_dir
from _tmp_helpers import remove_tree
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
    ('    ubDut:\n        desc: "DUT under the UVM testbench"\n',
     '    ubMemCtl:\n'
     '        desc: "Memory controller inside the DUT"\n'
     '        hasMdl: true\n'
     '        hasTb: false\n'
     '        hasRtl: true\n'
     '        hasVl: false\n'
     '        ports:\n'
     '            mem: { interface: ubAhb, direction: src }\n'
     '    ubDut:\n        desc: "DUT under the UVM testbench"\n'),
    ('            out: { interface: ubStream, direction: src }\n',
     '            out: { interface: ubStream, direction: src }\n'
     '            mem: { interface: ubAhb, direction: src }\n'),
    ('    uDut:    { container: ubTb, instanceType: ubDut,    instGroup: top, addressGroup: top }\n',
     '    uDut:    { container: ubTb, instanceType: ubDut,    instGroup: top, addressGroup: top }\n'
     '    uMemCtl: { container: ubDut, instanceType: ubMemCtl, instGroup: top }\n'),
    ('    - { interface: ubRegs, src: uCpu, dst: uRouter }\n',
     '    - { interface: ubRegs, src: uCpu, dst: uRouter }\n'
     '    - { interface: ubAhb, src: uDut, srcport: mem, dst: uSink, dstport: mem, name: memLink }\n'
     '\nconnectionMaps:\n'
     '    - { interface: ubAhb, block: ubDut, port: mem, direction: src, instance: uMemCtl, instancePort: mem }\n'),
]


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


def run_all_tests():
    failures = []
    tmp = tempfile.mkdtemp(prefix='leaf_register_bus_handler_map_', dir=test_dir)
    try:
        project = os.path.join(tmp, 'prj')
        shutil.copytree(FIXTURE, project)
        edit_fixture(project)
        result = make_db(project)
        if result.returncode != 0:
            print(result.stdout + result.stderr)
            failures.append(f"make db rejected the fixture (rc={result.returncode})")
        else:
            prj = projectOpen(os.path.join(project, DB))
            (blockKey,) = [key for key, row in prj.data['blocks'].items() if row['block'] == 'ubDut']
            decode = prj.getBlockData(blockKey)['addressDecode']
            got = (decode['registerBusInterface'], decode['registerBusPort'])
            print(f"  register bus: interface {got[0]}, port {got[1]}")
            if got != ('ubRegs', 'ubRegs'):
                failures.append(f"ubDut's register bus resolves to {got}, expected the APB port ubRegs")
    finally:
        remove_tree(tmp)
    for failure in failures:
        print(f"  FAIL: {failure}")
    if failures:
        print(f"\n  SOME TESTS FAILED ({len(failures)})")
        return 1
    print("  PASS: the handler's APB port is the register bus, not the ahb data path mapped to a child")
    print("\n  ALL TESTS PASSED!")
    return 0


if __name__ == '__main__':
    sys.exit(run_all_tests())
