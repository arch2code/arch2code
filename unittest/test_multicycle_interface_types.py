#!/usr/bin/env python3
"""A channel that moves beats one at a time must refuse a late per-beat declaration.

An interface whose sc_channel lists multicycle_types has a channel that takes
setCycleTransaction(). That call can create or drop the channel's burst
buffer, so the channel asserts that the run has not started
(cycleTransactionDeclOpen(), common/systemc/portBase.h), and the Tandem wrapper
declares the ports of such an interface's tees in end_of_elaboration()
(processYaml.py tandemCycleDeclTees). Every interface definition under
interfaces/ is checked; a new multicycle interface passes only with that assert.
"""

import glob
import os
import re
import sys

import yaml

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
failures = []
found = []


def check(ok, message):
    print(f"{'PASS' if ok else 'FAIL'}: {message}")
    if not ok:
        failures.append(message)


for path in sorted(glob.glob(os.path.join(base_dir, 'interfaces', '*', '*_if.yaml'))):
    with open(path) as f:
        defs = yaml.safe_load(f)['interface_defs']
    for name, d in defs.items():
        channel = d['sc_channel']
        if not channel.get('multicycle_types'):
            continue
        found.append(name)
        header = os.path.join(os.path.dirname(path), f"{channel['type']}_channel.h")
        text = open(header).read() if os.path.exists(header) else ''
        m = re.search(r'virtual void setCycleTransaction\(portType type_\) override\n    \{\n(.*?)\n    \}\n',
                      text, re.S)
        body = m.group(1) if m else ''
        # The guard must be the body's first statement (comments may precede it).
        guarded = re.match(r'(?:\s*//[^\n]*\n)*\s*if \(!cycleTransactionDeclOpen\(\)\) \{\s*Q_ASSERT\(false, cycleTransactionLateMsg\(', body)
        check(bool(guarded),
              f"{name}: multicycle_types {channel['multicycle_types']}, so setCycleTransaction() in "
              f"{os.path.relpath(header, base_dir)} must open with "
              f"'if (!cycleTransactionDeclOpen()) {{ Q_ASSERT(false, cycleTransactionLateMsg(...)); ...'")

check(bool(found) and 'rdy_vld' in found,
      f"the interface definitions name multicycle interfaces, rdy_vld among them: {', '.join(found) or 'none'}")

if failures:
    print("SOME TESTS FAILED")
    sys.exit(1)
print("ALL TESTS PASSED")
sys.exit(0)
