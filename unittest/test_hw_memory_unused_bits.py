#!/usr/bin/env python3
"""hwMemory rows on reused heap memory.

A generated structure's storage has bits above each field's declared width that
do not exist in hardware. A memory's rows start with whatever the allocation
held, so those bits can be set, and a firmware cpu_write to a row the model
never wrote then asserts in sc_pack(). The harness fills every allocation with
0xA5 and checks that hwMemory clears only those bits: the bits that exist keep
the pattern, and firmware can write and read the rows.
"""

import os
import subprocess
import sys
import tempfile

test_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.dirname(test_dir)

from _tmp_helpers import remove_tree

COMMON_SC = os.path.join(base_dir, 'common', 'systemc')
HARNESS = os.path.join(test_dir, 'fixtures', 'hw-memory-unused-bits', 'hw_memory_unused_bits.cpp')

# The arch2code SystemC flags, as test_memory_firmware_access.py compiles hwMemory.h.
CXX = 'clang++'
CXX_FLAGS = ['-std=c++23', '-Wall', '-Wextra', '-Wpedantic', '-Wshadow', '-Wno-unused-variable',
             '-Wno-unused-parameter', '-Wfatal-errors', '-DSC_CPLUSPLUS=201703L',
             '-DSC_INCLUDE_DYNAMIC_PROCESSES', '-DBOOST_STACKTRACE_LINK']
HARNESS_SOURCES = (HARNESS, os.path.join(COMMON_SC, 'logging.cpp'), os.path.join(COMMON_SC, 'randFactory.cpp'),
                   os.path.join(COMMON_SC, 'bitTwiddling.cpp'))
# Pinned so a fixture edit that drops checks fails here.
EXPECTED = 'checks:56 failures:0'


def check_rows_keep_existing_bits_only():
    env = {var: os.environ.get(var) for var in ('SYSTEMC_INCLUDE', 'SYSTEMC_LIBDIR', 'BOOST_INCLUDE')}
    missing = [var for var, value in env.items() if not value]
    if missing:
        raise AssertionError(f"{missing} not set; the SystemC toolchain variables the arch2code "
                             f"makefiles require must be set to run this check")
    includes = ['-I' + env['BOOST_INCLUDE'], '-I' + env['SYSTEMC_INCLUDE'], '-I' + COMMON_SC]
    includes += ['-I' + os.path.join(base_dir, 'interfaces', d)
                 for d in sorted(os.listdir(os.path.join(base_dir, 'interfaces')))
                 if os.path.isdir(os.path.join(base_dir, 'interfaces', d))]
    build_dir = tempfile.mkdtemp(prefix='a2c_hwmem_unused_')
    try:
        objects = []
        for src in HARNESS_SOURCES:
            obj = os.path.join(build_dir, os.path.basename(src).rsplit('.', 1)[0] + '.o')
            result = subprocess.run([CXX] + CXX_FLAGS + includes + ['-c', src, '-o', obj],
                                    capture_output=True, text=True)
            if result.returncode != 0:
                raise AssertionError(f"compile {src} failed:\n{result.stdout}{result.stderr}")
            objects.append(obj)
        binary = os.path.join(build_dir, 'hw_memory_unused_bits')
        result = subprocess.run([CXX, '-std=c++23', '-o', binary] + objects
                                + ['-L' + env['SYSTEMC_LIBDIR'], '-lsystemc', '-pthread'],
                                capture_output=True, text=True)
        if result.returncode != 0:
            raise AssertionError(f"link failed:\n{result.stdout}{result.stderr}")
        ran = subprocess.run([binary], capture_output=True, text=True, timeout=120,
                             env=dict(os.environ, LD_LIBRARY_PATH=env['SYSTEMC_LIBDIR']))
    finally:
        remove_tree(build_dir)
    output = ran.stdout + ran.stderr
    if ran.returncode != 0 or EXPECTED not in output:
        raise AssertionError(f"harness exited {ran.returncode}, expected '{EXPECTED}':\n{output}")


def main():
    print("=" * 72)
    print("hwMemory rows on reused heap memory")
    print("=" * 72)
    name = "hwMemory clears the row bits that do not exist in hardware and keeps the rest"
    try:
        check_rows_keep_existing_bits_only()
    except AssertionError as e:
        print(f"FAIL: {name}\n{e}")
        print("RESULT: hwMemory unused-bits check failed")
        return 1
    print(f"PASS: {name}")
    print("RESULT: hwMemory unused-bits check passed")
    return 0


if __name__ == '__main__':
    sys.exit(main())
