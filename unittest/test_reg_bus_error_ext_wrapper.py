#!/usr/bin/env python3
"""make db rejects an ext register whose pslverr would cross a model/RTL wrapper.

With fileGeneration.regBusErrorResponses, the RTL register handler reads the
owner's refusal from pslverr on the ext register's external_reg interface. The
model/RTL wrapper of a hasVl block does not carry pslverr, so projectCreate
rejects an ext register that a registerConnections row wires to an instance of
a hasVl block.

The fixture is leafA behind a router, holding ext register cmd, with a child
instance uOwner. Each case builds the database and checks whether it fails.
"""

import os
import sys

from _addrctl_helpers import APB_PREAMBLE, render_leaf, render_plain_block, render_router
from _tmp_helpers import temp_dir
from test_memory_firmware_access import PROJECT, _arch2code

FAILURES = []


def check(condition, message):
    print(f"  {'PASS' if condition else 'FAIL'}: {message}")
    if not condition:
        FAILURES.append(message)


def design(leafVl, ownerVl, connected):
    """leafA owns ext register cmd and contains uOwner. connected adds the
    registerConnections row that makes uOwner the owner of cmd."""
    text = """include:
    - shared.yaml

blocks:
""" + (render_plain_block('top') + render_plain_block('cpu') + render_router('apbDecode', 'top')
       + render_leaf('leafA', extra_block_lines=f"        hasVl: {leafVl}\n")
       + render_plain_block('owner', extra_block_lines=f"        hasVl: {ownerVl}\n")) + """
instances:
    uTop:       { container: top, instanceType: top }
    uCPU:       { container: top, instanceType: cpu }
    uAPBDecode: { container: top, instanceType: apbDecode }
    uLeafA:     { container: top, instanceType: leafA, addressGroup: top }
    uOwner:     { container: leafA, instanceType: owner }

connections:
    - { interface: apbReg, src: uCPU, dst: uAPBDecode }

registers:
    - { register: cmd, regType: ext, block: leafA, structure: cfgRegSt, desc: "ext register" }
"""
    if connected:
        text += """
registerConnections:
    - { register: cmd, block: leafA, instance: uOwner }
"""
    return text


def build(errorResponses, leafVl, ownerVl, connected):
    """Build the fixture database and return the completed process."""
    with temp_dir(prefix='a2c_ext_wrap_err_') as fixture:
        os.makedirs(os.path.join(fixture, 'prj', 'yaml'))
        os.makedirs(os.path.join(fixture, 'yaml'))
        with open(os.path.join(fixture, 'prj', 'yaml', 'project.yaml'), 'w') as f:
            f.write(PROJECT.replace('fwAccess', 'extWrapErr')
                    + f"    regBusErrorResponses: {str(errorResponses).lower()}\n")
        with open(os.path.join(fixture, 'yaml', 'shared.yaml'), 'w') as f:
            f.write(APB_PREAMBLE)
        with open(os.path.join(fixture, 'yaml', 'top.yaml'), 'w') as f:
            f.write(design(leafVl, ownerVl, connected))
        return _arch2code('--yaml', os.path.join(fixture, 'prj', 'yaml', 'project.yaml'),
                          '--db', os.path.join(fixture, 'extWrapErr.db'), cwd=fixture)


def accepted(label, run):
    check(run.returncode == 0, f"{label}: make db succeeds")
    if run.returncode != 0:
        print(run.stdout + run.stderr)


def main():
    try:
        run = build(errorResponses=True, leafVl=False, ownerVl=True, connected=True)
        output = run.stdout + run.stderr
        check(run.returncode != 0, "owner in a hasVl block: make db fails")
        check("ext register 'cmd'" in output and "'uOwner'" in output
              and "hasVl block 'owner'" in output and "top.yaml:" in output,
              "error names the register, the owner instance, the hasVl block and the file")
        if run.returncode == 0 or "hasVl block 'owner'" not in output:
            print(output)
        accepted("regBusErrorResponses false",
                 build(errorResponses=False, leafVl=False, ownerVl=True, connected=True))
        accepted("ext register with no registerConnections row",
                 build(errorResponses=True, leafVl=False, ownerVl=True, connected=False))
        accepted("hasVl only on the block holding both ends",
                 build(errorResponses=True, leafVl=True, ownerVl=False, connected=True))
    except Exception as exc:
        check(False, str(exc))
    if FAILURES:
        print(f"\n  SOME TESTS FAILED ({len(FAILURES)})")
        return 1
    print("\n  ALL TESTS PASSED!")
    return 0


if __name__ == '__main__':
    sys.exit(main())
