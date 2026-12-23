#!/usr/bin/env python3
"""The payload-carrying protocol port thunkers bridge a payload at runtime, not just at compile time.

A `interfaces/<proto>/<proto>_port_thunker.h` header that compiles but is never
run proves nothing about the adapter: an adapter that deadlocks, drops a
beat, duplicates one, or selects the wrong arm of `copyPayload` compiles
perfectly.

This suite therefore builds and RUNS `fixtures/thunker-runtime/thunker_runtime.cpp`
under the SystemC kernel. That program instantiates each covered template
explicitly and drives real transactions through each, in both forwarding
directions and at both the packed and the direct `payloadCopy` mode, except
`axi_read` and `axi_write`, which run only in the consumer shape at a direct
verdict.

WHAT MAKES THE RUN EVIDENCE RATHER THAN A SMOKE TEST, in the fixture's own words
and pinned here so a future edit that weakens it is visible:

- The two payload declarations have identical storage but a `_bitWidth` narrower
  than that storage, so `copyPayload`'s packed and direct arms disagree - the packed arm drops
  the bits above `_bitWidth`, the direct arm keeps them. Every asserted value
  therefore says WHICH ARM RAN.
- The multi-payload protocols are instantiated at complementary verdict
  subsets, so a flag wired to the wrong payload slot fails.
- Each protocol except `axi_read` and `axi_write` runs with a consumer child
  and with a producer child, and `raw` additionally in the two parent-port
  shapes, where the adapter resolves the parent interface on its first call.
  `axi_read` and `axi_write` run in the consumer shape only.
- Every sink loop runs forever and counts; the totals are asserted after the
  kernel drains, so a duplicated transaction fails even though every value
  matched.
- The bridge is transparent to each protocol's notification semantics: one
  `status` notification per upstream notification (including repeated
  commands), `external_reg` commands that leave the mirror alone, owner mirror
  publications that cross to the driver with their notification in all four
  shapes and never come back to the owner, and
  `memory`/`apb` read data that is never converted before it is filled.
- A `status` bridge hands the child the up side's initial value in every
  shape and through a chain of two bridges without notifying any reader, and
  a child's write before its first `wait()` reaches the parent whichever
  process the kernel runs first.
- `axi_read` and `axi_write` run with the same optional user type on both
  sides and a non-default id width, the combination the AXI harness below
  does not cover.
- `ahb` runs manager and subordinate with one thread for addresses, which
  carry a write's data, and one for responses. The subordinate answers each
  transfer only after the next address has crossed the adapter, and checks
  that it has. Every fourth transfer returns ERROR. The manager locks one
  transfer, so its lock bit, the subordinate's lock level and one release,
  seen before the next transfer, must cross the adapter.

`fixtures/thunker-runtime/axi_thunker_runtime.cpp` does the same for `axi_read` and
`axi_write`. Each case runs one traffic pattern through a thunker and again over a
direct connection, and the thunked run must match the direct one beat for beat and
finish at the same simulation time. The patterns cover cycle-mode and burst-buffer
APIs, 256-beat bursts, several outstanding addresses from one thread, responses out
of order by id, write data before its address, and a user sideband bound on one
side only, in all four construction shapes.

The build is done here rather than by a project makefile because the harness is
not a generated artifact of any project: it needs no database, and no example
design exercises every one of these protocols across a cross-interface bind. The
toolchain, defines, warning set and libraries mirror `include/make/a2c-systemc.mk`,
so a header that trips a warning the real model build treats as an error fails
here too.
"""

import concurrent.futures
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from _tmp_helpers import remove_tree

test_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.dirname(test_dir)

FIXTURE = os.path.join(test_dir, 'fixtures', 'thunker-runtime', 'thunker_runtime.cpp')
AXI_FIXTURE = os.path.join(test_dir, 'fixtures', 'thunker-runtime', 'axi_thunker_runtime.cpp')
COMMON_SC = os.path.join(base_dir, 'common', 'systemc')
# Base interfaces only. The fixture includes no pro header, and a base suite
# must not depend on builder/pro being present in the checkout.
INTERFACE_ROOT = os.path.join(base_dir, 'interfaces')

# Clang only: the module flag spelling for the `a2c.endOfTest` interface unit
# differs under GCC, and the makefiles' Clang path is the default.
CXX = 'clang++'
STD = '-std=c++23'
# a2c-systemc.mk CXX_FLAGS, less the flags that select a target or a debug
# format and have no bearing on what compiles.
WARNINGS = ['-Wall', '-Wextra', '-Wpedantic', '-Wshadow', '-Wno-unused-variable',
            '-Wno-unused-parameter', '-Wfatal-errors']
DEFINES = ['-DSC_CPLUSPLUS=201703L', '-DSC_INCLUDE_DYNAMIC_PROCESSES']
LIBS = ['-ldl', '-lrt', '-lsystemc', '-pthread']

# Fourteen consumer-shape, fourteen producer-shape and two port-shape harnesses,
# twelve notification-semantics and unfilled-read-data harnesses, two APB
# posted-write harnesses, eight
# external_reg mirror-publisher harnesses (four shapes, two verdicts), eight
# status initial-value harnesses in the channel and up-port shapes, four chained
# status initial-value harnesses, four status time-zero write harnesses, and
# two axi_read/axi_write harnesses with the optional parameters, and fourteen
# payloadCopy::fields harnesses (seven protocols, both shapes). Pinned so a
# harness that stopped being constructed fails here rather than reducing the
# evidence silently.
EXPECTED_CHECKS = 1605
# Twenty-eight axi_read and fifty axi_write cases, each with its direct-connection
# control run.
AXI_EXPECTED_CASES = 78
AXI_EXPECTED_CHECKS = 108643


def toolchain_env():
    env = {}
    # Boost is linked from BOOST_LIBS when the environment sets it, else from
    # the LD_BOOST default the makefiles apply.
    required = ('SYSTEMC_INCLUDE', 'SYSTEMC_LIBDIR', 'BOOST_INCLUDE') + (() if os.environ.get('BOOST_LIBS') else ('LD_BOOST',))
    for var in required:
        value = os.environ.get(var)
        if not value:
            raise RuntimeError(f"{var} is not set; the SystemC toolchain variables the "
                               f"arch2code makefiles require must be set to run this suite")
        env[var] = value
    env['BOOST_LIBS'] = shlex.split(os.environ['BOOST_LIBS']) if os.environ.get('BOOST_LIBS') \
        else ['-lboost_program_options', '-L' + env['LD_BOOST']]
    return env


def include_flags(env):
    flags = ['-I' + env['BOOST_INCLUDE'], '-I' + env['SYSTEMC_INCLUDE'], '-I' + COMMON_SC]
    for entry in sorted(os.listdir(INTERFACE_ROOT)):
        path = os.path.join(INTERFACE_ROOT, entry)
        if os.path.isdir(path):
            flags.append('-I' + path)
    return flags


def run(cmd, what):
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"{what} failed:\n{' '.join(cmd)}\n{result.stdout}\n{result.stderr}")
    return result


def build_and_run(build_dir, env, fixture):
    """Compile the endOfTest module, the runtime and the harness; link and run.
    Returns the run's result and the binary path."""
    common = [STD] + WARNINGS + DEFINES + include_flags(env)

    # `q_assert.cpp` and its neighbours import the a2c.endOfTest module, so the
    # interface unit is precompiled first and its object linked in, exactly as
    # a2c-systemc.mk's Clang path does.
    pcm = os.path.join(build_dir, 'a2c.endOfTest.pcm')
    run([CXX] + common + ['--precompile', os.path.join(COMMON_SC, 'endOfTest.cppm'), '-o', pcm],
        'endOfTest precompile')
    module_obj = os.path.join(build_dir, 'endOfTest.o')
    run([CXX, STD, '-c', pcm, '-o', module_obj], 'endOfTest module object')

    module_flag = f'-fmodule-file=a2c.endOfTest={pcm}'
    sources = sorted(os.path.join(COMMON_SC, f) for f in os.listdir(COMMON_SC) if f.endswith('.cpp'))
    sources.append(fixture)

    def compile_one(src):
        obj = os.path.join(build_dir, os.path.basename(src)[:-4] + '.o')
        run([CXX] + common + [module_flag, '-c', src, '-o', obj], f'compile {os.path.basename(src)}')
        return obj

    # The translation units are independent; the fixture's own is the long pole.
    with concurrent.futures.ThreadPoolExecutor(max_workers=os.cpu_count()) as pool:
        objects = [module_obj] + list(pool.map(compile_one, sources))

    binary = os.path.join(build_dir, os.path.basename(fixture)[:-4])
    run([CXX, STD, '-o', binary] + objects +
        env['BOOST_LIBS'] + ['-L' + env['SYSTEMC_LIBDIR']] + LIBS, 'link')

    return subprocess.run([binary], capture_output=True, text=True, timeout=300), binary


def test_thunkers_bridge_payloads_in_both_directions_at_both_verdicts():
    """Build and run the harness; every asserted payload and beat count must match."""
    env = toolchain_env()
    assert shutil.which(CXX), f"{CXX} not found on PATH"
    build_dir = tempfile.mkdtemp(prefix='a2c_thunker_rt_')
    try:
        result, _ = build_and_run(build_dir, env, FIXTURE)
    finally:
        remove_tree(build_dir)

    output = result.stdout + result.stderr
    assert result.returncode == 0, f"harness exited {result.returncode}:\n{output}"
    # The summary line is the harness's own accounting. A run that forwarded
    # nothing would still exit 0 without it, so the count is checked too.
    summary = [line for line in output.splitlines() if line.startswith('checks:')]
    assert len(summary) == 1, f"expected one summary line, got {summary!r}:\n{output}"
    checks, failures = summary[0].split()
    assert failures == 'failures:0', f"{output}"
    count = int(checks.split(':')[1])
    assert count == EXPECTED_CHECKS, f"expected {EXPECTED_CHECKS} checks, got {count}:\n{output}"
    print(f"  {count} payload and beat-count checks across 84 harnesses, 0 failures")


def test_axi_thunkers_match_a_direct_connection():
    """Build and run the AXI harness; every case must match its direct-connection run."""
    env = toolchain_env()
    assert shutil.which(CXX), f"{CXX} not found on PATH"
    build_dir = tempfile.mkdtemp(prefix='a2c_axi_thunker_rt_')
    try:
        result, _ = build_and_run(build_dir, env, AXI_FIXTURE)
    finally:
        remove_tree(build_dir)

    output = result.stdout + result.stderr
    assert result.returncode == 0, f"harness exited {result.returncode}:\n{output}"
    cases = [line for line in output.splitlines() if line.startswith('cases:')]
    assert cases == [f'cases:{AXI_EXPECTED_CASES}'], f"expected {AXI_EXPECTED_CASES} cases, got {cases!r}:\n{output}"
    summary = [line for line in output.splitlines() if line.startswith('checks:')]
    assert len(summary) == 1, f"expected one summary line, got {summary!r}:\n{output}"
    checks, failures = summary[0].split()
    assert failures == 'failures:0', f"{output}"
    count = int(checks.split(':')[1])
    assert count == AXI_EXPECTED_CHECKS, f"expected {AXI_EXPECTED_CHECKS} checks, got {count}:\n{output}"
    print(f"  {count} beat, sideband and timing checks across {AXI_EXPECTED_CASES} AXI cases, 0 failures")


def run_all_tests():
    tests = [
        test_thunkers_bridge_payloads_in_both_directions_at_both_verdicts,
        test_axi_thunkers_match_a_direct_connection,
    ]
    print("=" * 70)
    print("THUNKER RUNTIME TESTS")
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
