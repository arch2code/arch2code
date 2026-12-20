#!/usr/bin/env python3
"""The interfaces whose channels move beats one at a time.

An interface with multicycle types has a channel that takes
setCycleTransaction(), and the Tandem wrapper declares the ports of its tees
in end_of_elaboration() (processYaml.py tandemCycleDeclTees). The interface
definitions name them: rdy_vld, axi4_stream, axi_read and axi_write. A new one
needs the late-declaration assert in its channel and a row in
test_cycle_transaction_late_decl.py.
"""

import glob
import os
import sys

import yaml

EXPECTED = {'rdy_vld', 'axi4_stream', 'axi_read', 'axi_write'}

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
found = set()
for path in sorted(glob.glob(os.path.join(base_dir, 'interfaces', '*', '*_if.yaml'))):
    with open(path) as f:
        defs = (yaml.safe_load(f) or {}).get('interface_defs') or {}
    for name, d in defs.items():
        if ((d or {}).get('sc_channel') or {}).get('multicycle_types'):
            found.add(name)

if found == EXPECTED:
    print(f"PASS: interfaces with multicycle types: {', '.join(sorted(found))}")
    print("ALL TESTS PASSED")
    sys.exit(0)
print(f"FAIL: interfaces with multicycle types are {sorted(found)}, expected {sorted(EXPECTED)}")
print("SOME TESTS FAILED")
sys.exit(1)
