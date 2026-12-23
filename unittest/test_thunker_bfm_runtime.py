#!/usr/bin/env python3
"""An HDL BFM works behind a port thunker, and a thunked port keeps a
single-beat child working where its parent channel differs.

A co-simulation run that replaces a thunked child instance with its Verilated
RTL binds the child's port to a BFM. The BFM resolves the channel of its own
payload type from that port, but behind a thunker the port reaches the
thunker's adapter. The BFM switches the adapter to relay mode
(`common/systemc/thunkRelayAdapter.h`), and the run must move every
transaction end to end. This suite builds and runs
`fixtures/thunker-runtime/thunker_bfm_runtime.cpp`, which covers under the
SystemC kernel:

- `rdy_vld`, `axi4_stream` and `apb` with the real src and dst BFMs on a
  thunked child port, in all four construction shapes, and an SC_METHOD on the
  BFM's pins playing the RTL with stalls or wait states. `apb` reads return
  the stored word with bit 0 flipped and PSLVERR on odd addresses, so a read
  that echoed its request or lost PSLVERR fails.
- A single-beat `rdy_vld` model child on a multicycle parent channel of 4-beat
  `fixed_size` bursts, in both directions. The adapter switches to relay mode
  on its first call, and the relay splits bursts into beats and packs beats
  into bursts.
- An `axi4_stream` model child that calls `setCycleTransaction()` and then
  `receiveInfoCycle()` or `sendInfoCycle()` through the adapter.

Every value is checked where it lands and every count after the kernel drains,
so a dropped or duplicated transaction fails even when every value matched.
Pro's `unittest/test_lmmi_thunker_bfm_runtime.py` covers `lmmi` the same way.

The build reuses `test_thunker_runtime.build_and_run`, so the toolchain and
warning set are the same as that suite's.
"""

import os
import shutil
import sys
import tempfile
from _tmp_helpers import remove_tree
from test_thunker_runtime import CXX, build_and_run, test_dir, toolchain_env

FIXTURE = os.path.join(test_dir, 'fixtures', 'thunker-runtime', 'thunker_bfm_runtime.cpp')
# Twelve beat harnesses of eight beats (four rdy_vld and four axi4_stream behind
# a BFM, two rdy_vld on a multicycle parent, two axi4_stream on the per-beat
# calls) and four apb harnesses behind a BFM. Pinned so a harness that stopped
# being constructed fails here rather than reducing the evidence silently.
EXPECTED_CHECKS = 440


def test_bfms_and_single_beat_children_behind_thunkers():
    """Build and run the harness; every asserted payload and count must match."""
    env = toolchain_env()
    assert shutil.which(CXX), f"{CXX} not found on PATH"
    build_dir = tempfile.mkdtemp(prefix='a2c_thunker_bfm_rt_')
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
    print(f"  {count} payload and count checks across 16 harnesses, 0 failures")


def run_all_tests():
    tests = [
        test_bfms_and_single_beat_children_behind_thunkers,
    ]
    print("=" * 70)
    print("THUNKER RELAY BEHIND HDL BFM RUNTIME TESTS")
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
