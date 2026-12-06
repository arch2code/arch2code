#!/usr/bin/env python3
"""The memory BFMs keep every access across a reset in the middle of traffic (G9).

The BFM bench cannot reach this case: the co-simulation wrapper owns reset
and asserts it only at the start. The probe drives each BFM's hdl_if pins
from a SystemC thread that stands in for the RTL. A memory has no reset, as
memory_sp has none, so an access the memory samples in reset still happens,
and its word survives the reset. rst_n rises at 25 ns, and a second reset
holds it low from 62 ns to 82 ns, over the rising edges at 70 and 80 ns.

- dst: a model requester behind memory_dst_bfm writes words 0 to 7 and reads
  them back, one access per call with no wait, and a stand-in memory with no
  reset serves the pins. Every access must reach the memory once, on 16
  consecutive edges, and every read must return its word.
- src: a stand-in requester with a synchronous reset drives an access after
  each edge where it samples rst_n high, and drives enable low after each
  edge in reset, so its access driven at 60 ns is sampled at 70 ns, in
  reset. Even accesses write 0x200 + j to word (j / 2) % 4; odd ones read
  that word back. A model memory behind memory_src_bfm serves them. The
  model must see every access once and in order, and the stand-in must read
  each word back, including the read data due at 80 ns, in reset.

Neither BFM may make a contract report.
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
#include "memory_bfm.h"
#include <cstdint>
#include <cstdio>
#include <format>
#include <map>
#include <string>

struct wordSt {
    std::uint64_t w = 0;
    static constexpr std::uint16_t _bitWidth = 64;
    static constexpr std::uint16_t _byteWidth = 8;
    typedef std::uint64_t _packedSt;
    static const char* getValueType() { return ""; }
    std::uint64_t getStructValue() const { return w; }
    void pack( _packedSt& v ) const { v = w; }
    void unpack( const _packedSt& v ) { w = v; }
    sc_bv<64> sc_pack() const { sc_bv<64> p; p = w; return p; }
    void sc_unpack( sc_bv<64> p ) { w = p.to_uint64(); }
    std::string prt( bool = false ) const { return std::format( "0x{:x}", w ); }
    bool operator==( const wordSt& o ) const { return w == o.w; }
};

using hdlIf = memory_hdl_if<sc_bv<64>, sc_bv<64>>;

static std::string join( const std::string &a, const std::string &b ) { return a.empty() ? b : a + "," + b; }

SC_MODULE( dstProbe )
{
    sc_in<bool> clk, rst_n;
    memory_channel<wordSt, wordSt> ch;
    memory_out<wordSt, wordSt> out;
    hdlIf hdl;
    memory_dst_bfm<wordSt, wordSt, sc_bv<64>, sc_bv<64>> bfm;
    std::map<std::uint64_t, std::uint64_t> mem;
    std::string accesses, reads;

    SC_HAS_PROCESS( dstProbe );
    dstProbe( sc_module_name n ) : sc_module( n ), ch( "ch", "tb" ), out( "out" ), bfm( "bfm" )
    {
        out( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( requester ); SC_THREAD( memory );
    }
    void requester()
    {
        wait( 32, SC_NS );
        for (std::uint64_t i = 0; i < 8; i++) {
            wordSt a, d;
            a.w = i;
            d.w = 0x100 + i;
            out->request( true, a, d );
        }
        for (std::uint64_t i = 0; i < 8; i++) {
            wordSt a, d;
            a.w = i;
            out->request( false, a, d );
            reads = join( reads, std::format( "0x{:x}", d.w ) );
        }
        std::printf( "reads=%s\n", reads.c_str() );
        std::printf( "accesses=%s\n", accesses.c_str() );
        sc_stop();
    }
    // No reset, as memory_sp: read data registers on the access edge.
    void memory()
    {
        while (true) {
            wait( clk.posedge_event() );
            if (!hdl.enable.read()) { continue; }
            const std::uint64_t addr = hdl.addr.read().to_uint64();
            const bool write = hdl.wr_en.read();
            accesses = join( accesses, std::format( "{}{}@{}", write ? "W" : "R", addr,
                                                    (std::uint64_t)(sc_time_stamp() / sc_time( 1, SC_NS )) ) );
            if (write) {
                mem[addr] = hdl.write_data.read().to_uint64();
            } else {
                hdl.read_data = sc_bv<64>( mem[addr] );
            }
        }
    }
};

SC_MODULE( srcProbe )
{
    sc_in<bool> clk, rst_n;
    memory_channel<wordSt, wordSt> ch;
    memory_in<wordSt, wordSt> in;
    hdlIf hdl;
    memory_src_bfm<wordSt, wordSt, sc_bv<64>, sc_bv<64>> bfm;
    std::map<std::uint64_t, std::uint64_t> mem;
    std::string served, readBack;

    SC_HAS_PROCESS( srcProbe );
    srcProbe( sc_module_name n ) : sc_module( n ), ch( "ch", "tb" ), in( "in" ), bfm( "bfm" )
    {
        in( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( responder ); SC_THREAD( requester );
    }
    void responder()
    {
        while (true) {
            bool write;
            wordSt a, d;
            in->reqReceive( write, a, d );
            served = join( served, std::format( "{}{}@{}", write ? "W" : "R", a.w,
                                                (std::uint64_t)(sc_time_stamp() / sc_time( 1, SC_NS )) ) );
            if (write) {
                mem[a.w] = d.w;
            } else {
                d.w = mem[a.w];
                in->complete( d );
            }
        }
    }
    // Access j goes on the pins after an edge where rst_n is high; read data
    // for a read is checked on the edge after the one that samples it.
    void requester()
    {
        const std::uint64_t accesses = 12;
        std::uint64_t j = 0;
        bool readDue = false;
        while (true) {
            wait( clk.posedge_event() );
            if (readDue) {
                readBack = join( readBack, std::format( "0x{:x}@{}", hdl.read_data.read().to_uint64(),
                                                        (std::uint64_t)(sc_time_stamp() / sc_time( 1, SC_NS )) ) );
            }
            readDue = hdl.enable.read() && !hdl.wr_en.read();
            if (!rst_n.read() || j == accesses) {
                hdl.enable = false;
                hdl.wr_en = false;
                if (j == accesses && !readDue) {
                    std::printf( "served=%s\n", served.c_str() );
                    std::printf( "readBack=%s\n", readBack.c_str() );
                    sc_stop();
                }
                continue;
            }
            hdl.enable = true;
            hdl.wr_en = (j % 2) == 0;
            hdl.addr = sc_bv<64>( (j / 2) % 4 );
            hdl.write_data = sc_bv<64>( 0x200 + j );
            j++;
        }
    }
};

int sc_main( int argc, char *argv[] )
{
    std::string mode = argv[1];
    sc_clock clk( "clk", 10, SC_NS );
    sc_signal<bool> rst_n( "rst_n", false );
    struct resetter : sc_module {
        sc_out<bool> rst_n;
        SC_HAS_PROCESS( resetter );
        resetter( sc_module_name n ) : sc_module( n ), rst_n( "rst_n" ) { SC_THREAD( run ); }
        void run()
        {
            wait( 25, SC_NS ); rst_n = true;
            wait( 37, SC_NS ); rst_n = false;
            wait( 20, SC_NS ); rst_n = true;
        }
    } rst( "rst" );
    rst.rst_n( rst_n );
    if (mode == "dst") {
        dstProbe p( "p" );
        p.clk( clk ); p.rst_n( rst_n );
        sc_start( 1, SC_US );
        std::printf( "exit=%s\n", sc_time_stamp().to_string().c_str() );
    } else {
        srcProbe p( "p" );
        p.clk( clk ); p.rst_n( rst_n );
        sc_start( 1, SC_US );
        std::printf( "exit=%s\n", sc_time_stamp().to_string().c_str() );
    }
    return 0;
}
"""

# dst: the 16 accesses sampled at 40 ns to 190 ns, the reset edges included.
DST_ACCESSES = ','.join([f"W{i}@{40 + 10 * i}" for i in range(8)] + [f"R{i}@{120 + 10 * i}" for i in range(8)])
DST_READS = ','.join(f"0x{0x100 + i:x}" for i in range(8))
# src: accesses 0 to 3 sampled at 40 ns to 70 ns, the last in reset; the
# requester drives none after the edges at 70 and 80 ns, so access 4 is
# sampled at 100 ns.
SRC_EDGES = [40, 50, 60, 70] + [100 + 10 * k for k in range(8)]
SRC_SERVED = ','.join(f"{'W' if j % 2 == 0 else 'R'}{(j // 2) % 4}@{SRC_EDGES[j]}" for j in range(12))
SRC_READ_BACK = ','.join(f"0x{0x200 + j - 1:x}@{SRC_EDGES[j] + 10}" for j in range(1, 12, 2))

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


def test_memory_reset_probe():
    tmpdir = tempfile.mkdtemp(prefix='a2c_memory_reset_probe_')
    try:
        binPath = buildProbe(tmpdir, PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"memory reset probe must build and link: {binPath}")
            return
        expect = {'dst': {'accesses': DST_ACCESSES, 'reads': DST_READS},
                  'src': {'served': SRC_SERVED, 'readBack': SRC_READ_BACK}}
        for mode, fields in expect.items():
            run = subprocess.run([binPath, mode], capture_output=True, text=True, timeout=60,
                                 env=dict(os.environ, LD_LIBRARY_PATH=os.environ['SYSTEMC_LIBDIR']))
            output = run.stdout + run.stderr
            before = len(FAILURES)
            check(run.returncode == 0 and field(output, 'exit') is not None,
                  f"{mode} runs to completion (status {run.returncode})")
            for name, value in fields.items():
                check(field(output, name) == value, f"{mode} {name} is {value}, got {field(output, name)}")
            check('p.bfm:' not in output, f"{mode} BFM makes no contract report")
            if len(FAILURES) > before:
                print(output)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    print("=" * 72)
    print("TESTING MEMORY BFMS ACROSS A RESET IN THE MIDDLE OF TRAFFIC")
    print("=" * 72)
    test_memory_reset_probe()
    if FAILURES:
        print(f"\nRESULT: {len(FAILURES)} check(s) FAILED")
        sys.exit(1)
    print("\nRESULT: all memory reset probe checks passed")
    sys.exit(0)
