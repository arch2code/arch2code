#!/usr/bin/env python3
"""An api_list_tracker burst needs a tag from the beat or from push_context().

A beat structure with no tracker field returns -1 from getStructValue(). A
cycle-based writer on an api_list_tracker rdy_vld channel, whose reader has
called no push_context(), would take that -1 as the burst's tag and index the
tracker with it. The channel must stop the run with a message that names the
cause instead.
"""

import os
import shutil
import subprocess
import sys
import tempfile

from test_watchdog_no_terminator import buildProbe

PROBE_SRC = """
#include "systemc.h"
#include "logging.h"
#include "tracker.h"
#include "rdy_vld_channel.h"
#include <cstdint>
#include <cstdio>
#include <format>
#include <string>

// A beat with no tracker field, as the generator writes one.
struct wordSt {
    std::uint64_t w = 0;
    static constexpr std::uint16_t _bitWidth = 64;
    static constexpr std::uint16_t _byteWidth = 8;
    typedef std::uint64_t _packedSt;
    static const char* getValueType() { return ""; }
    std::uint64_t getStructValue() const { return -1; }
    void pack( _packedSt& v ) const { v = w; }
    void unpack( const _packedSt& v ) { w = v; }
    sc_bv<64> sc_pack() const { sc_bv<64> p; p = w; return p; }
    void sc_unpack( sc_bv<64> p ) { w = p.to_uint64(); }
    std::string prt( bool = false ) const { return std::format( "0x{:x}", w ); }
    bool operator==( const wordSt& o ) const { return w == o.w; }
};

SC_MODULE( probe )
{
    rdy_vld_channel<wordSt> ch;
    rdy_vld_out<wordSt> out;
    rdy_vld_in<wordSt> in;
    SC_HAS_PROCESS( probe );
    probe( sc_module_name n ) : sc_module( n ), ch( "ch", "tb", BACKPRESSURE_ALLOWED, "api_list_tracker", 64, "tagT" ),
        out( "out" ), in( "in" )
    {
        out( ch ); in( ch );
        SC_THREAD( writer ); SC_THREAD( reader );
    }
    void writer()
    {
        wordSt v;
        v.w = 7;
        out->writeClocked( v );
        std::printf( "writer took a burst with no tag\\n" );
    }
    void reader()
    {
        wordSt v;
        in->read( v );
    }
};

int sc_main( int, char *[] )
{
    logging::GetInstance().setDefaultVerbosity( VERBOSITY_MEDIUM );
    trackerCollection::GetInstance().addTracker( "tagT",
        std::make_shared<tracker<simpleString>>( 4, "tagT", "T#", [](int tag) { return std::format( " tag:{}", tag ); }, 64 ) );
    probe p( "p" );
    sc_start( 1, SC_US );
    std::printf( "probe done\\n" );
    return errorCode::getExitCode() > 0 ? 1 : 0;
}
"""

FAILURES = []


def check(condition, message):
    print(f"  {'PASS' if condition else 'FAIL'}: {message}")
    if not condition:
        FAILURES.append(message)


def main():
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix='a2c_multicycle_tracker_no_tag_')
    try:
        binPath = buildProbe(tmpdir, PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"the probe builds and links: {binPath}")
            return
        run = subprocess.run([binPath], capture_output=True, text=True, timeout=60,
                             env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
        out = run.stdout + run.stderr
        print("\n[noTag] a cycle-based write with no tag and no push_context()")
        check(run.returncode != 0 and 'no tracker field in the first beat, and no push_context' in out,
              f"the channel stops the run and names the cause (status {run.returncode})\n{out}")
        check('writer took a burst with no tag' not in out, "the write does not go ahead")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)

    if FAILURES:
        print(f"\n{len(FAILURES)} check(s) failed")
        sys.exit(1)
    print("\n  ALL TESTS PASSED!")


if __name__ == '__main__':
    main()
