#!/usr/bin/env python3
"""The AHB-Lite BFMs and channel put the right cycles on the pins.

Builds and runs `fixtures/ahb-bfm/ahb_bfm_runtime.cpp` under the SystemC kernel.
Each scenario runs a pin-level protocol monitor that samples the pins at every
clock edge and counts violations of these AHB-Lite rules:

- hsel, htrans, haddr and the control signals of a NONSEQ or SEQ address phase
  hold while hready is low, and hwdata holds through a write's data phase;
- an ERROR response is two cycles, hready low then hready high, both with hresp;
- hready is high and hresp OKAY when no transfer is in its data phase, which
  makes IDLE and BUSY zero-wait;
- SEQ and BUSY follow a NONSEQ, stay inside the burst length, keep the burst's
  control signals, and carry the burst's incrementing or wrapping address;
- an incrementing burst ends where its next beat would cross a 1KB boundary;
- IDLE never appears while a fixed-length burst has beats left;
- a locked sequence starts with its first transfer, not with a locked IDLE or
  BUSY. AHB permits a leading locked IDLE but does not recommend it, and
  `ahb_dst_bfm` must never drive one.

The scenarios:

- `loopback`: model manager -> `ahb_dst_bfm` -> pins -> `ahb_src_bfm` -> model
  subordinate. A 23-transfer script covers single, INCR4 and WRAP4 bursts
  (NONSEQ then SEQ, wrap 0x238 -> 0x23c -> 0x230 -> 0x234), read data matching
  written data, wait states, and two back-to-back ERROR responses. The model
  manager runs one thread for addresses, each write carrying its data, and one
  for responses.
- `srcBfm`: a scripted pin manager drives the same transfers with IDLE (hsel
  low and high) and BUSY cycles in between, against `ahb_src_bfm`. Its first
  NONSEQ is on the bus at the edge that releases reset.
- `dstBfm`: the same script through `ahb_dst_bfm` into a scripted pin
  subordinate that inserts the scripted wait states and ERRORs.
- `slowMgr`: a single-thread model manager that finishes each beat and pauses
  two cycles before the next, through `ahb_dst_bfm` into the scripted pin
  subordinate. It runs a locked INCR4 write, a WRAP4 read, an INCR write and
  locked single reads, so the BFM must fill the gaps with BUSY inside each
  burst (9 gaps of 2 cycles). The manager calls `hmastLock()` before each
  locked run and `hmastUnlock()` as the run's last `sendAddr()` returns, so
  every transfer must carry its own lock bit, and a cycle between two
  transfers must be locked exactly when both transfers are. Its last
  burst is an INCR write at 0x3f8 and 0x3fc, after which the next beat would
  cross the 1KB boundary at 0x400, so the BFM must drive IDLE in that gap.
- `selfTest`: scripted illegal traffic. The monitor must report exactly one
  violation of each rule it enforces, so a monitor that stopped detecting
  fails here.
- `errCancel` and `errContinue`: an INCR4 read whose first beat answers ERROR.
  The manager either cancels the burst with IDLE in the second ERROR cycle or
  carries on with the remaining beats. Both are legal, so the monitor must
  report nothing.
- `docWrites` and `docMixed`: a model manager written as the two-thread example
  in `rules/skills/systemc-interfaces.md`, with four writes and with two writes
  then two reads, through `ahb_dst_bfm` into a zero-wait pin subordinate. Each
  address phase must be taken at the edge after the one before, the first at
  the second edge after reset, and each `sendAddr()` must return at the sample
  point, 5 ns and one resolution step, before the edge that takes it.
- `oneThread*`: a single-thread model manager through `ahb_dst_bfm` into a
  zero-wait or a wait-state pin subordinate, six transfers that read back what
  they wrote. Pipelined, it calls `sendAddr()` for transfer N+1 before
  `receiveResp()` for N; sequential, it takes each response before the next
  `sendAddr()`. With no delay, each address phase must be taken at the edge
  that ends the data phase before, the sequential manager's too, as a transfer
  offered in a later delta of the sample point still goes out in that clock.
  The pipelined manager also runs under `chan.setTimed()` fixed (15 ns) and
  random (`TIMED_DELAY_RAND_FULL`, up to 25 ns), the delay set before
  elaboration in some scenarios and at time 0 in others, and so does the
  sequential manager with wait states under the random delay. None may break
  the contract. Every `sendAddr()` must return at the sample point before the
  edge that takes it, and every `receiveResp()` at a sample point, since the
  delay does not apply to the responses `ahb_dst_bfm` sends.
- `lateResp`, `lateRespFixed`, `lateRespRand`: a single-thread manager issues
  three transfers through `ahb_dst_bfm` before it takes any response, with no
  delay, a fixed delay and a random delay. The first data phase ends while it
  is still issuing, so the BFM must report `SystemC was not waiting for a
  response when the HDL ended the data phase` once per scenario and deliver
  every response in order; with no delay it must still take the address phases
  back to back.
- `heldData`, `heldAddr` and `heldRaise`: a pin manager holds a write for two
  wait states against `ahb_src_bfm` and, at the first, changes hwdata, changes
  the pending read's address, or raises the read on a pending IDLE. The first
  two must each report `HDL dropped or changed a request` once; the third is
  legal AHB and must report nothing.
- `casWrite`, `casAbort`, `lateUnlock`, `backToBack`, `backToBackWait`,
  `incrRelease`, `lockDelay` and `timedLock`: a one-thread model manager
  making lock calls, through `ahb_dst_bfm` into a pin subordinate that adds the
  script's wait states, which the monitor must count. The HMASTLOCK of every
  address phase, from the one before the first transfer to two after the last,
  is pinned. A compare-and-set read, a pause and the write hold the lock
  through the IDLE between them and drop it on the IDLE after the write, since
  the manager unlocks as the write's `sendAddr()` returns. One that finds the
  semaphore taken unlocks without writing, and only the IDLE in the read's data
  phase stays locked. An unlock 30 ns after the read's response leaves four
  locked IDLE cycles. Two locked writes in a row, each its own sequence, get
  one unlocked IDLE between them. With two wait states on the first write
  that IDLE still completes with hready high, so the sequences stay apart. A
  locked INCR released after its last beat ends with IDLE, not BUSY, through
  the 30 ns before an unlocked read. `hmastLock()` 30 ns before `sendAddr()`
  locks no cycle before the transfer. A locked INCR4 write and a locked read
  under a 15 ns `--delay` keep every BUSY and IDLE inside the sequence locked.
- `srcLock`: a pin manager drives two locked IDLE cycles, a locked read, a
  locked IDLE, a locked write, an unlocked IDLE, a locked read and then at once
  an unlocked read against `ahb_src_bfm`. The model subordinate must get the
  lock bits 1, 1, 1, 0, the releases at the edges that end the unlocked IDLE
  and the unlocked read's address phase (90 ns and 110 ns), each before the
  next transfer, and a lock level that stays low through the leading locked
  IDLE cycles. The monitor reports those cycles as LOCKIDLE and nothing else.
- `chanLock`: a model manager and subordinate on one channel. An
  `hmastUnlock()` while a locked transfer is still offered releases at the
  take, 5 ns later. An `hmastUnlock()` with no lock held, and a lock and unlock
  with no transfer, release nothing. The subordinate runs the documented
  test-then-wait after every transfer and goes on at once when the manager
  unlocks in the time step its `sendAddr()` returns, and 20 ns later when the
  manager unlocks 20 ns later. Each release, including those between two
  sequences back to back, reaches the subordinate before the next transfer.
- `resetAbandon`, run on its own: reset asserted while a write waits in its
  data phase. `ahb_dst_bfm` must abandon the write with an ERROR response
  rather than return OKAY for a write the subordinate dropped, and the run
  passes. `test_ahb_reset_probe.py` covers the rest of reset.
- `lockSplit` and `relock`, each run on its own for the same reason: a locked
  INCR4 whose second beat follows `hmastUnlock()`, unlocked, or after a fresh
  `hmastLock()`, locked. `ahb_dst_bfm` must assert `ahb hmastLock() or
  hmastUnlock() between the beats of a burst` in both.

Every contract break goes to the UVM queue, so the fixture counts them and no
other scenario may raise one. Under UVM no break fails the run by itself, so
`errorCode` stays unset until `failUntaken()` fails the run on the five
breaks the fixture never took, with exit code 1.

Before the scenarios run, the fixture builds an `ahbRespSt` in storage full of
0xff and checks `hrdata` packs to zero, for generated-style payloads with an
array `_packedSt` (over 64 bits) and a scalar `_packedSt`.

The fixture also pins, edge by edge, that the address phase of transfer N+1 is
taken at the edge that ends the data phase of transfer N, that each data phase
lasts one cycle plus its wait states (plus one for ERROR), and that the
hready-low cycle count equals the scripted wait states plus ERROR cycles.

The build reuses `test_thunker_runtime.py`'s toolchain and flags, so a header
that trips a warning the real model build rejects fails here.
"""

import os
import shutil
import subprocess
import sys
import tempfile

import test_thunker_runtime as thunker_runtime
from _tmp_helpers import remove_tree

test_dir = os.path.dirname(os.path.abspath(__file__))
FIXTURE = os.path.join(test_dir, 'fixtures', 'ahb-bfm', 'ahb_bfm_runtime.cpp')

# The fixture's own accounting, pinned so a scenario or check that stopped
# running fails here instead of shrinking the evidence silently.
EXPECTED_CHECKS = 2368
EXPECTED_SCENARIOS = [
    'scenario loopback transfers:23 pipelined:22 waitCycles:12 errors:2 violations:0',
    'scenario srcBfm transfers:23 pipelined:18 waitCycles:12 errors:2 busy:2 violations:0',
    'scenario dstBfm transfers:23 pipelined:22 waitCycles:12 errors:2 violations:0',
    'scenario slowMgr transfers:16 busy:18 busyZeroWait:18 violations:0',
    'scenario selfTest violations:STABLE,WDATA,ERR1,SEQ,WRAP,CTRL,LEN,BURSTIDLE,LOCKIDLE,ERR2,ERRIDLE,ZEROWAIT,BUSY,STABLE,WRAP',
    'scenario errCancel transfers:1 errors:1 violations:0',
    'scenario errContinue transfers:4 errors:1 violations:0',
    'scenario docWrites edges:2,3,4,5 violations:0',
    'scenario docMixed edges:2,3,4,5 violations:0',
    'scenario oneThreadPipeZero edges:2,3,4,5,6,7 violations:0',
    'scenario oneThreadPipeWait edges:2,4,7,8,12,13 violations:0',
    'scenario oneThreadSeqZero edges:2,3,4,5,6,7 violations:0',
    'scenario oneThreadSeqWait edges:2,4,7,8,12,13 violations:0',
    'scenario oneThreadPipeZeroFixed edges:2,4,6,8,10,12 violations:0',
    'scenario oneThreadPipeWaitFixed edges:2,4,7,9,13,15 violations:0',
    'scenario oneThreadPipeZeroRand edges:2,3,5,6,8,9 violations:0',
    'scenario oneThreadPipeWaitRand edges:2,4,7,9,13,15 violations:0',
    'scenario oneThreadSeqWaitRand edges:2,6,10,13,18,21 violations:0',
    'scenario lateResp responses:3 violations:0',
    'scenario lateRespFixed responses:3 violations:0',
    'scenario lateRespRand responses:3 violations:0',
    'scenario casWrite trace:I0,N1,I1,N1,I0,I0 violations:0',
    'scenario casAbort trace:I0,N1,I1,I0,N0,I0,I0 violations:0',
    'scenario lateUnlock trace:I0,N1,I1,I1,I1,I1,I0,N0,I0,I0 violations:0',
    'scenario backToBack trace:I0,N1,I0,N1,I0,I0 violations:0',
    'scenario backToBackWait trace:I0,N1,I0,N1,I0,I0 violations:0',
    'scenario incrRelease trace:I0,N1,S1,I0,I0,I0,N0,I0,I0 violations:0',
    'scenario lockDelay trace:I0,N1,I1,I0 violations:0',
    'scenario timedLock trace:I0,N1,B1,S1,B1,S1,B1,S1,I1,N1,I0,I0 violations:0',
    'scenario srcLock bits:1110 releasesNs:90,110 levels:001110100000 violations:LOCKIDLE',
    'scenario chanLock transfers:8 releasesNs:10,40,80,100,100,100',
    'scenario contractBreaks lateResp:1 lateRespFixed:1 lateRespRand:1 heldData:1 heldAddr:1 other:0 exitCode:1',
]
RESET_SCENARIO = 'scenario resetAbandon responses:1 hresp:1 exitCode:-1'
RESET_SUMMARY = 'checks:3 failures:0'
LOCK_SPLIT_ASSERT = 'ahb hmastLock() or hmastUnlock() between the beats of a burst'


def test_ahb_bfms_drive_and_answer_the_pins_correctly():
    """Build and run the fixture; every pinned cycle, value and rule must hold."""
    env = thunker_runtime.toolchain_env()
    assert shutil.which(thunker_runtime.CXX), f"{thunker_runtime.CXX} not found on PATH"
    build_dir = tempfile.mkdtemp(prefix='a2c_ahb_bfm_')
    try:
        result, binary = thunker_runtime.build_and_run(build_dir, env, FIXTURE)
        reset = subprocess.run([binary, 'resetAbandon'], capture_output=True, text=True, timeout=300)
        splits = {mode: subprocess.run([binary, mode], capture_output=True, text=True, timeout=300)
                  for mode in ('lockSplit', 'relock')}
    finally:
        remove_tree(build_dir)

    output = result.stdout + result.stderr
    failures = [line for line in output.splitlines() if line.startswith(('FAIL', 'VIOLATION'))]
    assert not failures, "AHB checks failed:\n" + "\n".join(failures[:40]) + f"\n(exit {result.returncode})"
    assert result.returncode == 0, f"fixture exited {result.returncode}:\n{output}"
    lines = output.splitlines()
    for expected in EXPECTED_SCENARIOS:
        assert expected in lines, f"missing line {expected!r}:\n{output}"
    summary = [line for line in lines if line.startswith('checks:')]
    assert len(summary) == 1, f"expected one summary line, got {summary!r}:\n{output}"
    checks, failed = summary[0].split()
    assert failed == 'failures:0', output
    count = int(checks.split(':')[1])
    assert count == EXPECTED_CHECKS, f"expected {EXPECTED_CHECKS} checks, got {count}:\n{output}"
    print(f"  {count} pin, cycle and data checks across 34 scenarios, 0 failures, 0 protocol violations")

    reset_output = reset.stdout + reset.stderr
    reset_lines = reset_output.splitlines()
    assert not any(line.startswith('[Q_ASSERT]') for line in reset_lines), \
        f"ahb_dst_bfm asserted on reset during a transfer:\n{reset_output}"
    for expected in (RESET_SCENARIO, RESET_SUMMARY):
        assert expected in reset_lines, f"missing line {expected!r}:\n{reset_output}"
    assert reset.returncode == 0, f"resetAbandon exited {reset.returncode}:\n{reset_output}"
    print("  reset during a transfer abandons it with one ERROR response")

    for mode, run in splits.items():
        split_output = run.stdout + run.stderr
        split_lines = split_output.splitlines()
        assert any(line.startswith(f'[Q_ASSERT][{mode}.bfm] {LOCK_SPLIT_ASSERT}') for line in split_lines), \
            f"ahb_dst_bfm did not assert on a burst split by {mode}:\n{split_output}"
        for expected in (f'scenario {mode} exitCode:1', 'checks:2 failures:0'):
            assert expected in split_lines, f"missing line {expected!r}:\n{split_output}"
        assert run.returncode == 0, f"{mode} exited {run.returncode}:\n{split_output}"
    print("  a burst whose beats do not share one lock asserts, unlocked and relocked")


def run_all_tests():
    tests = [test_ahb_bfms_drive_and_answer_the_pins_correctly]
    print("=" * 70)
    print("AHB BFM TESTS")
    print("=" * 70)
    results = []
    for test_func in tests:
        print(f"\n{test_func.__name__}:")
        try:
            test_func()
            results.append((test_func.__name__, True))
        except Exception as e:
            print(f"\n  EXCEPTION in {test_func.__name__}: {e}")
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
    sys.exit(run_all_tests())
