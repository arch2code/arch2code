#!/usr/bin/env python3
"""A rdy_vld reader waiting in readClocked survives the writer declaring its side cycle based.

A channel built with a burst tracker drops it once both sides have declared
cycle transactions (setCycleTransaction), since beats then pass one per call.
A reader that declared its side and entered readClocked before the writer
declared waits inside the tracker path; when the writer then declares and
writes, the tracker is gone. readClocked must return the beat, not use the
tracker it no longer has. (Keystone FAC: an A2C Pro Tandem data tee enters
readClocked at time 0, and the fac_iee bench declares its AXI ports after its
test starts; the iee_axi_xbar Tandem runs crashed in readClocked.)
"""

import os
import shutil
import subprocess
import sys
import tempfile

from test_watchdog_no_terminator import buildProbe

PROBE_SRC = r"""
#include "systemc.h"
#include "logging.h"
#include "rdy_vld_channel.h"
#include <cstdint>
#include <cstdio>
#include <format>
#include <string>

struct beatSt {
    std::uint64_t w = 0;
    static constexpr std::uint16_t _bitWidth = 32;
    static constexpr std::uint16_t _byteWidth = 4;
    typedef std::uint64_t _packedSt;
    static const char* getValueType() { return ""; }
    std::uint64_t getStructValue() const { return w; }
    void pack( _packedSt& v ) const { v = w; }
    void unpack( const _packedSt& v ) { w = v; }
    std::string prt( bool = false ) const { return std::format( "0x{:x}", w ); }
    bool operator==( const beatSt& o ) const { return w == o.w; }
};

SC_MODULE( probe )
{
    rdy_vld_channel<beatSt> ch;
    rdy_vld_out<beatSt> out;
    rdy_vld_in<beatSt> in;
    SC_CTOR( probe ) : ch( "ch", "tb", BACKPRESSURE_ALLOWED, "api_list_size", 256, "" ), out( "out" ), in( "in" )
    {
        out( ch ); in( ch );
        SC_THREAD( reader ); SC_THREAD( writer );
    }
    void reader()
    {
        in->setCycleTransaction( PORTTYPE_IN );
        beatSt b;
        in->readClocked( b );
        std::printf( "read 0x%llx at %.0f ns\n", (unsigned long long)b.w, sc_time_stamp().to_seconds() * 1e9 );
        sc_stop();
    }
    void writer()
    {
        wait( 10, SC_NS );
        out->setCycleTransaction( PORTTYPE_OUT );
        beatSt b;
        b.w = 0x5a5a;
        out->writeClocked( b );
    }
};

int sc_main( int, char *[] )
{
    setvbuf( stdout, nullptr, _IONBF, 0 );
    logging::GetInstance().setDefaultVerbosity( VERBOSITY_MEDIUM );
    probe p( "p" );
    sc_start( 1, SC_US );
    return 0;
}
"""

FAILURES = []


def check(condition, message):
    print(f"  {'PASS' if condition else 'FAIL'}: {message}")
    if not condition:
        FAILURES.append(message)


def test_rdy_vld_cycle_declared_late():
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix='a2c_rdy_vld_cycle_late_')
    try:
        binPath = buildProbe(tmpdir, PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"the probe must build and link: {binPath[:800]}")
            return
        run = subprocess.run([binPath], capture_output=True, text=True, timeout=60,
                             env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
        out = run.stdout + run.stderr
        check(run.returncode == 0, f"the probe exits with status 0, no crash (got {run.returncode})")
        check('read 0x5a5a at 10 ns' in out, "the waiting reader returns the beat written after the late declaration")
        if FAILURES:
            print(out[-1500:])
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    test_rdy_vld_cycle_declared_late()
    if FAILURES:
        print(f"{len(FAILURES)} check(s) failed")
        sys.exit(1)
    print("all checks passed")
