#!/usr/bin/env python3
"""external_reg_src_bfm takes no strobe in reset and shows the owner's value again after it (G9).

The BFM bench cannot reach this case: the co-simulation wrapper owns reset
and asserts it only at the start. The probe drives the src BFM's hdl_if pins
from a SystemC thread that stands in for the RTL register handler. rst_n
rises at 25 ns, and a second reset holds it low from 72 ns to 92 ns, over
the rising edges at 80 and 90 ns.

The handler has a synchronous reset: after each edge where it samples rst_n
high it drives strobe k with wdata k, cycling the write code through 01, 10
and 11, and after each edge in reset it drives no strobe. So strobe 5,
driven at 70 ns, is still high at the edge at 80 ns, in reset, where an RTL
owner in reset takes no write. The model owner publishes each write plus
0x1000. It has no reset (SIMULATOR_INTEGRATION.md section 10.1), so its
value survives the reset.

The owner must see strobes 1 to 4 and 6 to 10, each once at its edge, and
not strobe 5. rdata must read 0 from the first edge in reset and the
owner's value again from the first edge out of it, and the BFM must not
assert.

The dst BFM's reset cases, a write issued in reset and a reset between
back-to-back writes, are in test_external_reg_dst_bfm.py.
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
#include "q_assert.h"
#include "external_reg_channel.h"
#include "external_reg_bfm.h"
#include <cstdint>
#include <cstdio>
#include <format>
#include <string>

struct regSt {
    std::uint32_t w = 0;
    static constexpr std::uint16_t _bitWidth = 32;
    typedef std::uint32_t _packedSt;
    static const char* getValueType() { return ""; }
    std::uint64_t getStructValue() const { return w; }
    void pack( _packedSt& v ) const { v = w; }
    void unpack( const _packedSt& v ) { w = v; }
    sc_bv<32> sc_pack() const { sc_bv<32> p; p = w; return p; }
    void sc_unpack( sc_bv<32> p ) { w = (std::uint32_t)p.to_uint64(); }
    std::string prt( bool = false ) const { return std::format( "0x{:x}", w ); }
    bool operator==( const regSt& o ) const { return w == o.w; }
};

static std::uint64_t ns() { return (std::uint64_t)(sc_time_stamp() / sc_time( 1, SC_NS )); }

SC_MODULE( probe )
{
    external_reg_channel<regSt> ch;
    external_reg_hdl_if<sc_bv<32>> hdl;
    external_reg_src_bfm<regSt, sc_bv<32>> bfm;
    sc_clock clk;
    sc_signal<bool> rst_n;
    std::string owner, rdata;

    SC_CTOR( probe ) : ch( "ch", "tb" ), bfm( "bfm" ), clk( "clk", 10, SC_NS )
    {
        bfm.if_p( ch );
        bfm.hdl_if_p( hdl );
        bfm.clk( clk );
        bfm.rst_n( rst_n );
        SC_THREAD( resetter );
        SC_THREAD( handler );
        SC_THREAD( ownerThread );
        SC_THREAD( rdataLog );
    }

    void resetter()
    {
        rst_n = false;
        wait( 25, SC_NS ); rst_n = true;
        wait( 47, SC_NS ); rst_n = false;
        wait( 20, SC_NS ); rst_n = true;
    }

    void handler()
    {
        std::uint32_t k = 0;
        while ( true ) {
            wait( clk.posedge_event() );
            if ( !rst_n.read() || k == 10 ) {
                hdl.write = 0;
                if ( k == 10 && ns() >= 170 ) {
                    std::printf( "owner=%s\nrdata=%s\n", owner.c_str(), rdata.c_str() );
                    sc_stop();
                }
                continue;
            }
            k++;
            hdl.write = 1 + ( k - 1 ) % 3;
            hdl.wdata = k;
        }
    }

    void ownerThread()
    {
        while ( true ) {
            regSt w;
            ch.read( w );
            owner += std::format( "{}0x{:x}@{}", owner.empty() ? "" : ",", w.w, ns() );
            regSt r;
            r.w = w.w + 0x1000;
            ch.update_mirror( r );
        }
    }

    // rdata as the handler samples it at each edge from 40 ns.
    void rdataLog()
    {
        while ( true ) {
            wait( clk.posedge_event() );
            if ( ns() >= 40 ) {
                rdata += std::format( "{}0x{:x}", rdata.empty() ? "" : ",", (unsigned)hdl.rdata.read().to_uint64() );
            }
        }
    }
};

int sc_main( int argc, char* argv[] )
{
    probe p( "probe" );
    sc_start( 1, SC_US );
    std::printf( "exit=%s\n", sc_time_stamp().to_string().c_str() );
    return 0;
}
"""

# Strobe k is sampled at 30 + 10 k ns before the second reset and at
# 50 + 10 k ns after it.
OWNER = ','.join([f"0x{k:x}@{30 + 10 * k}" for k in range(1, 5)] + [f"0x{k:x}@{50 + 10 * k}" for k in range(6, 11)])
# The value on rdata at each edge from 40 ns to 170 ns: the owner's value
# after the previous edge's strobe, 0 at 90 ns after the edge in reset at
# 80 ns, and the owner's value again at 110 ns after the edge at 100 ns.
RDATA = ','.join(['0x0'] + [f"0x{0x1000 + k:x}" for k in range(1, 5)] + ['0x0', '0x0', '0x1004']
                 + [f"0x{0x1000 + k:x}" for k in range(6, 11)] + ['0x100a'])

FAILURES = []


def check(condition, message):
    print(f"  {'PASS' if condition else 'FAIL'}: {message}")
    if not condition:
        FAILURES.append(message)


def field(output, name):
    for line in output.splitlines():
        if line.startswith(f"{name}="):
            return line[len(name) + 1:]
    return None


def test_external_reg_reset_probe():
    tmpdir = tempfile.mkdtemp(prefix='a2c_external_reg_reset_probe_')
    try:
        binPath = buildProbe(tmpdir, PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"external_reg reset probe must build and link: {binPath}")
            return
        run = subprocess.run([binPath], capture_output=True, text=True, timeout=60,
                             env=dict(os.environ, LD_LIBRARY_PATH=os.environ['SYSTEMC_LIBDIR']))
        output = run.stdout + run.stderr
        check(run.returncode == 0 and field(output, 'exit') is not None,
              f"the probe runs to completion (status {run.returncode})")
        check(field(output, 'owner') == OWNER, f"the owner sees {OWNER}, got {field(output, 'owner')}")
        check(field(output, 'rdata') == RDATA, f"rdata at the edges is {RDATA}, got {field(output, 'rdata')}")
        check('[Q_ASSERT]' not in output, "the BFM does not assert")
        if FAILURES:
            print(output)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    print("=" * 72)
    print("TESTING EXTERNAL_REG SRC BFM ACROSS A RESET IN THE MIDDLE OF TRAFFIC")
    print("=" * 72)
    test_external_reg_reset_probe()
    if FAILURES:
        print(f"\nRESULT: {len(FAILURES)} check(s) FAILED")
        sys.exit(1)
    print("\nRESULT: all external_reg reset probe checks passed")
    sys.exit(0)
