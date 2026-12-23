#!/usr/bin/env python3
"""Generated struct constructors leave the fields uninitialised.

Hardware does not clear a register or a memory row, so a model must not get
zero for free either. The generated default constructor is user-provided, so
value-initialisation (T(), T{}) runs it and leaves the fields as they were.
Code that needs zero clears the fields itself. A defaulted constructor would
zero every field under value-initialisation and hide a read of data the code
never wrote.

The test renders structs of several widths, nested and signed, through the
structures template in its module flavour, places each over storage filled
with a known byte pattern, value-initialises it there with T() and with T{},
and checks that every byte still holds the pattern. It builds at -O0 with the
build's compiler, so nothing but the constructor decides the bytes.
"""

import os
import subprocess
import sys
import tempfile

test_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.dirname(test_dir)
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

from templates.systemc import includes

from _addrctl_helpers import build_database, cleanup, projectOpen
from _tmp_helpers import remove_tree
from test_sc_pack_word_path import _contextData, _renderStructs, toolchain_env

COMMON_SC = os.path.join(base_dir, 'common', 'systemc')

ARCH_YAML = """types:
    u1T:  { width: 1,  desc: "Bit" }
    u3T:  { width: 3,  desc: "Three" }
    u12T: { width: 12, desc: "Twelve" }
    u40T: { width: 40, desc: "Forty" }
    s5T:  { width: 5,  isSigned: true, desc: "Signed five" }

structures:
    narrowSt:
        x: { varType: u3T, desc: "high" }
        y: { varType: s5T, desc: "low, signed" }
    mixedSt:
        flag: { varType: u1T, desc: "high" }
        mid:  { varType: u12T, desc: "middle" }
        wide: { varType: u40T, desc: "low" }
    outerSt:
        arr:  { varType: u12T, arraySize: 3, desc: "array" }
        n:    { subStruct: narrowSt, desc: "nested" }

blocks:
    top:
        desc: "Top container"
        hasMdl: true

instances:
    uTop: { container: top, instanceType: top }
"""

STRUCTS = ('narrowSt', 'mixedSt', 'outerSt')

PROBE_MAIN = r"""
#include <cstdio>
#include <cstring>
#include <new>

void q_assert_body(bool, const char *, int, std::string, std::string, std::string) {}

static int failures = 0;

template <typename T, typename Init>
static void probe(const char *name, const char *form, Init init)
{
    alignas(T) unsigned char buf[sizeof(T)];
    std::memset(buf, 0xA5, sizeof(buf));
    init(buf);
    size_t changed = 0;
    for (size_t i = 0; i < sizeof(buf); i++) {
        changed += buf[i] != 0xA5;
    }
    printf("%s %s %s: %zu of %zu bytes changed\n", changed ? "FAIL" : "PASS", name, form, changed, sizeof(buf));
    failures += changed != 0;
}

#define PROBE(T) \
    probe<T>(#T, "T()", [](unsigned char *b) { new (b) T(); }); \
    probe<T>(#T, "T{}", [](unsigned char *b) { new (b) T{}; });

int sc_main(int, char **)
{
%PROBES%
    return failures ? 1 : 0;
}
"""


def render_source():
    db_path, project_path, arch_paths = build_database(ARCH_YAML)
    try:
        prj = projectOpen(db_path)
        data = _contextData(prj)
        args = type('Args', (), dict(mode='model', section='types', template='includes', namespace=''))
        typesText = includes.render(args, prj, data)
        structText = _renderStructs(prj, data, 'module', 'header')
    finally:
        cleanup([project_path, db_path] + arch_paths)
    probes = '\n'.join(f'    PROBE({name})' for name in STRUCTS)
    return '\n'.join([
        '#include "systemc.h"',
        '#include "logging.h"',
        '#include <algorithm>',
        '#include <format>',
        '#include "bitTwiddling.h"',
        '#include "q_assert.h"',
        typesText,
        structText,
        PROBE_MAIN.replace('%PROBES%', probes),
    ])


def main():
    env = toolchain_env()
    source = render_source()
    work = tempfile.mkdtemp(prefix='a2c_struct_ctor_')
    try:
        src = os.path.join(work, 'probe.cpp')
        binary = os.path.join(work, 'probe')
        with open(src, 'w') as f:
            f.write(source)
        # The build's compiler (include/make/a2c-common.mk): A2C_CLANG, else clang++.
        cmd = [os.environ.get('A2C_CLANG') or 'clang++', '-std=c++23', '-O0', '-Wfatal-errors',
               '-DSC_CPLUSPLUS=201703L', '-DSC_INCLUDE_DYNAMIC_PROCESSES', '-DBOOST_STACKTRACE_LINK',
               '-I' + env['BOOST_INCLUDE'], '-I' + env['SYSTEMC_INCLUDE'], '-I' + COMMON_SC,
               src, os.path.join(COMMON_SC, 'bitTwiddling.cpp'), '-o', binary,
               '-L' + env['SYSTEMC_LIBDIR'], '-lsystemc', '-pthread']
        build = subprocess.run(cmd, capture_output=True, text=True)
        if build.returncode != 0:
            print(f"FAIL: probe did not build:\n{' '.join(cmd)}\n{build.stdout}\n{build.stderr}")
            return 1
        run = subprocess.run([binary], capture_output=True, text=True, timeout=60,
                             env=dict(os.environ, LD_LIBRARY_PATH=env['SYSTEMC_LIBDIR']))
    finally:
        remove_tree(work)
    print(run.stdout + run.stderr, end='')
    if run.returncode != 0:
        print("FAIL: generated struct constructors must not zero fields under value-initialisation; "
              "code that needs zero must clear it explicitly.")
        return 1
    print("ALL TESTS PASSED")
    return 0


if __name__ == '__main__':
    sys.exit(main())
