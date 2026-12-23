#!/usr/bin/env python3
"""projectCreate rejects a multiCycleMode its interfaceType does not list.

Each interface definition lists the multi-cycle modes its channel implements
in sc_channel.multicycle_types. An interface that names any other mode fails
make db, and the message names the supported modes. A type that lists no
modes ignores the setting, so make db warns and goes on. An api_list_tracker
channel finds the tracker that holds its bursts only through trackerType, so
make db rejects that mode with no trackerType. header_tracker without one
builds, because the channel then uses the tracker the beat's tracker field
names."""

import os
import shutil
import subprocess
import sys
import tempfile


test_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.dirname(test_dir)

ARCH_YAML = """types:
  data_t: {width: 8, desc: "Data type"}
  addr_t: {width: 32, desc: "Address type"}

variables:
  data: {type: data_t, desc: "Data"}
  addr: {type: addr_t, desc: "Address"}

structures:
  data_st:
    data: {}
  addr_st:
    addr: {}

interfaces:
  stream:
    interfaceType: rdy_vld
    desc: "Stream"
    multiCycleMode: MODE_STREAM
    trackerType: TRACKER
    maxTransferSize: 4
    structures:
      - {structure: data_st, structureType: data_t}
  rd:
    interfaceType: axi_read
    desc: "AXI read"
    multiCycleMode: MODE_RD
    maxTransferSize: 4
    structures:
      - {structure: addr_st, structureType: addr_t}
      - {structure: data_st, structureType: data_t}
  axis:
    interfaceType: axi4_stream
    desc: "AXI4-Stream"
    multiCycleMode: MODE_AXIS
    trackerType: TRACKER
    maxTransferSize: 4
    structures:
      - {structure: data_st, structureType: tdata_t}
      - {structure: data_st, structureType: tid_t}
      - {structure: data_st, structureType: tdest_t}
  ctrl:
    interfaceType: push_ack
    desc: "Control"
    multiCycleMode: MODE_CTRL
    structures:
      - {structure: data_st, structureType: data_t}

blocks:
  top: {desc: "Top block"}
  producer: {desc: "Producer"}
  consumer: {desc: "Consumer"}

instances:
  uTop: {container: top, instanceType: top}
  uProducer: {container: top, instanceType: producer}
  uConsumer: {container: top, instanceType: consumer}

connections:
  - {interface: stream, src: uProducer, srcport: outS, dst: uConsumer, dstport: inS}
  - {interface: rd, src: uProducer, srcport: outR, dst: uConsumer, dstport: inR}
  - {interface: axis, src: uProducer, srcport: outA, dst: uConsumer, dstport: inA}
  - {interface: ctrl, src: uProducer, srcport: outC, dst: uConsumer, dstport: inC}
"""

FAILURES = []


def check(condition, message):
    print(f"  {'PASS' if condition else 'FAIL'}: {message}")
    if not condition:
        FAILURES.append(message)


def build(stream, rd, ctrl, axis='', tracker='tagT'):
    """Run projectCreate with the four interfaces' modes and the stream and
    axis interfaces' trackerType. Returns the result."""
    archText = (ARCH_YAML.replace('MODE_STREAM', stream).replace('TRACKER', tracker)
                .replace('MODE_RD', rd).replace('MODE_CTRL', ctrl).replace('MODE_AXIS', axis))
    # An empty mode or tracker means the interface leaves the key out.
    archText = '\n'.join(line for line in archText.splitlines()
                         if line.strip() not in ('multiCycleMode:', 'trackerType:')) + '\n'
    tmpdir = tempfile.mkdtemp(prefix='multicycle_mode_')
    try:
        with open(os.path.join(tmpdir, 'arch.yaml'), 'w') as f:
            f.write(archText)
        projectPath = os.path.join(tmpdir, 'project.yaml')
        with open(projectPath, 'w') as f:
            f.write("projectName: multicycle_mode\nyamlFormat: 2\nmigrateLevel: 1\ntopInstance: uTop\n\n"
                    "dirs:\n  root: .\n\nprojectFiles:\n  - arch.yaml\n")
        env = dict(os.environ, NO_COLOR='1')
        return subprocess.run(
            [sys.executable, os.path.join(base_dir, 'arch2code.py'),
             '--yaml', projectPath, '--db', os.path.join(tmpdir, 'multicycle_mode.db')],
            capture_output=True, text=True, timeout=120, cwd=base_dir, env=env)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def main():
    print("\n[accept] listed modes build")
    result = build('api_list_tracker', 'api_list_size', '', 'api_list_size')
    check(result.returncode == 0, f"rdy_vld api_list_tracker, axi_read and axi4_stream api_list_size build\n"
                                  f"{result.stdout}{result.stderr}")
    result = build('header_tracker', '', '')
    check(result.returncode == 0, f"rdy_vld header_tracker builds\n{result.stdout}{result.stderr}")
    result = build('header_tracker', '', '', tracker='')
    check(result.returncode == 0, f"rdy_vld header_tracker with no trackerType builds\n{result.stdout}{result.stderr}")
    result = build('', '', '', 'api_list_tracker')
    check(result.returncode == 0, f"axi4_stream api_list_tracker builds\n{result.stdout}{result.stderr}")

    print("\n[reject] a mode the interfaceType does not list")
    cases = [
        (('header_size', '', ''),
         "interface 'stream' sets multiCycleMode: header_size, but interfaceType 'rdy_vld' does not support it. "
         "Its multicycle_types are: fixed_size, api_list_tracker, api_list_size, header_tracker.",
         "rdy_vld header_size is reported with the supported modes"),
        (('', 'api_list_tracker', ''),
         "interface 'rd' sets multiCycleMode: api_list_tracker, but interfaceType 'axi_read' does not support it. "
         "Its multicycle_types are: fixed_size, api_list_size.",
         "axi_read api_list_tracker is reported"),
        (('', '', '', 'header_tracker'),
         "interface 'axis' sets multiCycleMode: header_tracker, but interfaceType 'axi4_stream' does not support it. "
         "Its multicycle_types are: fixed_size, api_list_tracker, api_list_size.",
         "axi4_stream header_tracker is reported with the supported modes"),
    ]
    for modes, message, label in cases:
        result = build(*modes)
        out = result.stdout + result.stderr
        check(result.returncode != 0 and message in out, f"{label}\n{out}")

    print("\n[warn] a mode on a type that lists no modes")
    result = build('', '', 'fixed_size')
    out = result.stdout + result.stderr
    check(result.returncode == 0 and "interface 'ctrl' sets multiCycleMode: fixed_size, which has no effect on "
          "interfaceType 'push_ack', because it has no multi-cycle modes." in out,
          f"push_ack, which lists no modes, builds with a warning\n{out}")

    print("\n[reject] api_list_tracker with no trackerType")
    result = build('api_list_tracker', '', '', tracker='')
    out = result.stdout + result.stderr
    check(result.returncode != 0 and "interface 'stream' sets multiCycleMode: api_list_tracker with no trackerType. "
          "This mode keeps each burst in a tracker's buffers, so it needs trackerType to name the tracker." in out,
          f"rdy_vld api_list_tracker with no trackerType is reported\n{out}")

    if FAILURES:
        print(f"\n{len(FAILURES)} check(s) failed")
        sys.exit(1)
    print("\nAll multiCycleMode validation checks passed")


if __name__ == '__main__':
    main()
