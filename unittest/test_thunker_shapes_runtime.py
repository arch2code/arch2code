#!/usr/bin/env python3
"""A thunker must bridge a payload whichever way the generator constructs it.

Each port thunker has four constructors: the child is a consumer or a producer,
and the parent side is a bound channel or a parent port resolved after
elaboration. `test_thunker_runtime.py` covers some of these shapes per protocol.
This suite builds and runs `fixtures/thunker-runtime/thunker_shapes_runtime.cpp`,
which covers the rest under the SystemC kernel:

- `req_ack` and `push_ack` in all four shapes, at both `payloadCopy` modes.
- `pop_ack`, `memory` and `apb` with a parent port on both child sides, at
  both modes.
- `push_ack` and `pop_ack` producers through the non-blocking call and
  `waitAck()` as well as the blocking call.
- The `memory` request observer, set through the child or on the parent
  channel, firing once per request.

What makes the run evidence:

- The payload declares a 16-bit `_bitWidth` over 32-bit storage and every value
  sent sets bits above bit 15. The packed copy drops them and the direct copy
  keeps them, so each payload check fails if the other mode ran.
- `memory` and `apb` reads return the written data with bit 0 flipped, so a
  read that echoed the request fails.
- `push_ack` acks are checked at the simulation time the child acked.
- Sinks loop forever and count. The counts are checked after the kernel drains,
  so a dropped or duplicated transaction fails even when every value matched.

The build reuses `test_thunker_runtime.build_and_run`, so the toolchain and
warning set are the same as that suite's.
"""

import os
import shutil
import sys
import tempfile
from _tmp_helpers import remove_tree
from test_thunker_runtime import CXX, build_and_run, test_dir, toolchain_env

FIXTURE = os.path.join(test_dir, 'fixtures', 'thunker-runtime', 'thunker_shapes_runtime.cpp')
# 26 handshake harnesses (8 req_ack, 12 push_ack, 6 pop_ack), 8 memory and apb
# harnesses and the memory observer. Pinned so a harness that stopped being
# constructed fails here rather than reducing the evidence silently.
EXPECTED_CHECKS = 376


def test_thunkers_bridge_in_every_construction_shape():
    """Build and run the harness; every asserted payload, time and count must match."""
    env = toolchain_env()
    assert shutil.which(CXX), f"{CXX} not found on PATH"
    build_dir = tempfile.mkdtemp(prefix='a2c_thunker_shapes_rt_')
    try:
        result, _ = build_and_run(build_dir, env, FIXTURE)
    finally:
        remove_tree(build_dir)

    output = result.stdout + result.stderr
    assert result.returncode == 0, f"harness exited {result.returncode}:\n{output}"
    summary = [line for line in output.splitlines() if line.startswith('checks:')]
    assert len(summary) == 1, f"expected one summary line, got {summary!r}:\n{output}"
    checks, failures = summary[0].split()
    assert failures == 'failures:0', f"{output}"
    count = int(checks.split(':')[1])
    assert count == EXPECTED_CHECKS, f"expected {EXPECTED_CHECKS} checks, got {count}:\n{output}"
    print(f"  {count} payload, timing and count checks across 35 harnesses, 0 failures")


def run_all_tests():
    tests = [
        test_thunkers_bridge_in_every_construction_shape,
    ]
    print("=" * 70)
    print("THUNKER CONSTRUCTION SHAPE RUNTIME TESTS")
    print("=" * 70)
    results = []
    for test_func in tests:
        print(f"\n{test_func.__name__}:")
        try:
            test_func()
            results.append((test_func.__name__, True))
        except Exception as e:
            print(f"\n  EXCEPTION in {test_func.__name__}: {e}")
            import traceback
            traceback.print_exc()
            results.append((test_func.__name__, False))

    print("\n" + "=" * 70 + "\nTEST SUMMARY\n" + "=" * 70)
    passed = sum(1 for _, ok in results if ok)
    for name, ok in results:
        print(f"  {'PASS' if ok else 'FAIL'}: {name}")
    print(f"\n  Passed: {passed}/{len(results)}")
    if passed == len(results):
        print("\n  ALL TESTS PASSED!")
        return 0
    print("\n  SOME TESTS FAILED")
    return 1


if __name__ == '__main__':
    try:
        sys.exit(run_all_tests())
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
