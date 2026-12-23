#!/usr/bin/env python3
"""A reset that asserts and releases between the edge where ahb_src_bfm takes
a write's address and the sample point where it reads HWDATA abandons the
write, so it never goes to the model (SIMULATOR_INTEGRATION.md section 9.11).

A 10 ns clock, a boot reset to 25 ns, and a reset pulse from 92 to 93 ns.
The HDL manager drives a NONSEQ write of address 4 that the 90 ns edge takes,
puts 0x44 on HWDATA at 91 ns and drops it to 0 in the pulse. The BFM reads
HWDATA at the last sample point of that clock, after the pulse. The manager
then writes 0x88 to address 8 at the 110 ns edge. A model subordinate
records each write it receives and answers OKAY at once.

- The model receives only the write of 0x88 to address 8.
- The manager sees that write complete, and no BFM contract report.

behindRead: the manager reads 4 at the 40 ns edge, and the model subordinate
stays in that call until 100 ns. A reset from 52 to 65 ns abandons it. The
manager reads 8 at the 80 ns edge, so the BFM holds that read in wait states
behind the abandoned call, and a reset pulse from 83 to 84 ns, between two
edges, abandons it too. The manager then reads 12 from 105 ns.

- The model receives the reads of 4 and 12, never the read of 8.
- The manager gets 1012 for the read of 12, and no BFM contract report.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile

from test_watchdog_no_terminator import buildProbe

PROBE_SRC = """
#include "systemc.h"
#include "logging.h"
#include "q_assert.h"
#include "ahb_bfm.h"
#include <cstdint>
#include <cstdio>
#include <format>
#include <string>

template <unsigned W>
struct pl
{
    static constexpr unsigned _bitWidth = W;
    static constexpr unsigned _byteWidth = (W + 7) / 8;
    static constexpr unsigned _packedSize = (_byteWidth + 7) >> 3;
    typedef uint64_t _packedSt[_packedSize];
    uint64_t value = 0;
    void pack(_packedSt &v) const { v[0] = value; }
    void unpack(const _packedSt &v) { value = v[0]; }
    static const char *getValueType() { return ""; }
    uint64_t getStructValue() const { return value; }
    std::string prt(bool = false) const { return std::to_string(value); }
    bool operator==(const pl &o) const { return value == o.value; }
    sc_bv<W> sc_pack() const { return sc_bv<W>(value); }
    void sc_unpack(const sc_bv<W> &v) { value = v.to_uint64(); }
};
using A = pl<32>;
using D = pl<32>;
using VA = sc_bv<32>;
using VD = sc_bv<32>;
using pinsT = ahb_hdl_if<VA, VD>;


SC_MODULE( probe )
{
    sc_clock clk;
    sc_signal<bool> rst_n;
    ahb_channel<A, D> ch;
    pinsT hdl;
    ahb_src_bfm<A, D, VA, VD> bfm;
    const std::string mode;
    std::string recv;
    int completed = 0;
    std::uint64_t rdata = 0;
    std::string bad;
    bool dpIdle = true;
    SC_HAS_PROCESS( probe );
    probe( sc_module_name n, const std::string &mode_ )
        : sc_module( n ), clk( "clk", 10, SC_NS ), ch( "ch", "tb" ), bfm( "bfm" ), mode( mode_ )
    {
        bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( resetter ); SC_THREAD( manager ); SC_THREAD( subordinate ); SC_THREAD( run );
        SC_METHOD( followReady ); sensitive << hdl.hreadyout;
        SC_METHOD( h9 ); sensitive << clk.posedge_event() << rst_n.negedge_event(); dont_initialize();
    }
    // H9: every edge out of reset that ends the data phase of an IDLE has
    // HREADYOUT high and HRESP low, the zero-wait OKAY. A reset cancels the
    // manager's transfers, so the data phase after one is an IDLE's. bad
    // lists each edge after 30 ns that breaks this, with HREADYOUT and HRESP.
    void h9()
    {
        if (rst_n.negedge() || !rst_n) { dpIdle = true; return; }
        const bool ready = hdl.hreadyout.read(), resp = hdl.hresp.read();
        if (sc_time_stamp() > sc_time( 30, SC_NS ) && dpIdle && (!ready || resp)) {
            bad += std::format( "{}:{}{},", sc_time_stamp().value() / 1000, (int)ready, (int)resp );
        }
        if (ready) {
            const unsigned t = hdl.htrans.read().to_uint();
            dpIdle = !(hdl.hsel.read() && (t == AHBTRANS_NONSEQ || t == AHBTRANS_SEQ));
        }
    }
    void at( int ns ) { wait( sc_time( ns, SC_NS ) - sc_time_stamp() ); }
    void followReady() { hdl.hready = hdl.hreadyout.read(); }
    void resetter()
    {
        rst_n = 0;
        at( 25 );
        rst_n = 1;
        if (mode == "behindRead") {
            at( 52 );
            rst_n = 0;
            at( 65 );
            rst_n = 1;
            at( 83 );
            rst_n = 0;
            at( 84 );
            rst_n = 1;
            return;
        }
        if (mode == "errLate" || mode == "errMid") {
            at( mode == "errLate" ? 77 : 73 );
            rst_n = 0;
            at( mode == "errLate" ? 79 : 74 );
            rst_n = 1;
            return;
        }
        at( 92 );
        rst_n = 0;
        at( 93 );
        rst_n = 1;
    }
    void address( bool on, unsigned addr, bool write = true )
    {
        hdl.hsel = on; hdl.htrans = on ? AHBTRANS_NONSEQ : AHBTRANS_IDLE; hdl.haddr = VA( addr );
        hdl.hwrite = on && write; hdl.hsize = 2; hdl.hburst = AHBBURST_SINGLE; hdl.hprot = 0; hdl.hmastlock = false;
    }
    void manager()
    {
        if (mode == "behindRead") {
            behindReadManager();
            return;
        }
        if (mode == "errLate" || mode == "errMid") {
            errManager();
            return;
        }
        address( false, 0 );
        hdl.hwdata = VD( 0 );
        at( 85 );
        address( true, 4 );
        at( 91 );
        address( false, 0 );
        hdl.hwdata = VD( 0x44 );
        at( 92 );
        hdl.hwdata = VD( 0 );
        at( 105 );
        address( true, 8 );
        at( 111 );
        address( false, 0 );
        hdl.hwdata = VD( 0x88 );
        do { wait( clk.posedge_event() ); } while (!hdl.hreadyout.read());
        completed++;
        hdl.hwdata = VD( 0 );
    }
    // Reads 4, which the 40 ns edge takes, and 8, which the 80 ns edge takes
    // while the model is still in its call for 4, then reads 12 from 105 ns
    // and records its data.
    void behindReadManager()
    {
        address( false, 0 );
        hdl.hwdata = VD( 0 );
        at( 35 );
        address( true, 4, false );
        at( 41 );
        address( false, 0 );
        at( 75 );
        address( true, 8, false );
        at( 81 );
        address( false, 0 );
        at( 105 );
        address( true, 12, false );
        do { wait( clk.posedge_event() ); } while (!hdl.hready.read());
        wait( 1, SC_NS );
        address( false, 0 );
        do { wait( clk.posedge_event() ); } while (!hdl.hreadyout.read());
        rdata = hdl.hrdata.read().to_uint64();
        completed++;
    }
    // Reads 4, which the 70 ns edge takes, then reads 12 from 105 ns and
    // records its data.
    void errManager()
    {
        address( false, 0 );
        hdl.hwdata = VD( 0 );
        at( 65 );
        address( true, 4, false );
        at( 71 );
        address( false, 0 );
        at( 105 );
        address( true, 12, false );
        do { wait( clk.posedge_event() ); } while (!hdl.hready.read());
        wait( 1, SC_NS );
        address( false, 0 );
        do { wait( clk.posedge_event() ); } while (!hdl.hreadyout.read());
        rdata = hdl.hrdata.read().to_uint64();
        completed++;
    }
    // Answers OKAY at once, a read with its address plus 1000. In behindRead
    // the first call returns only at 100 ns. In errLate the first call
    // returns ERROR at 76 ns, in the low phase, and in errMid at 72 ns, in
    // the high phase, so its first ERROR cycle starts at once.
    void subordinate()
    {
        while (true) {
            ahbAddrSt<A> a;
            D d;
            bool lock;
            ch.receiveAddr( a, d, lock );
            recv += std::format( "{}:0x{:x},", a.haddr.value, d.value );
            const bool first = recv.find( ',' ) == recv.size() - 1;
            if (mode == "behindRead" && first) { at( 100 ); }
            if (mode == "errLate" && first) { at( 76 ); }
            if (mode == "errMid" && first) { at( 72 ); }
            ahbRespSt<D> r;
            r.hrdata.value = a.haddr.value + 1000;
            r.hresp = first && (mode == "errLate" || mode == "errMid");
            ch.sendResp( r );
        }
    }
    void run()
    {
        at( 300 );
        std::printf( "rec recv=%s completed=%d rdata=%llu bad=%s\\n", recv.c_str(), completed, (unsigned long long)rdata,
                     bad.c_str() );
        sc_stop();
    }
};

int sc_main( int argc, char *argv[] )
{
    logging::GetInstance().setDefaultVerbosity( VERBOSITY_MEDIUM );
    probe p( "p", argc > 1 ? argv[1] : "" );
    sc_start();
    std::printf( "errorCode %d %s\\n", errorCode::getExitCode(), errorCode::getErrorString().c_str() );
    std::printf( "probe done\\n" );
    return 0;
}
"""

FAILURES = []


def check(condition, message):
    print(f"  {'PASS' if condition else 'FAIL'}: {message}")
    if not condition:
        FAILURES.append(message)


def test_ahb_short_reset():
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix='a2c_ahb_short_reset_')
    try:
        binPath = buildProbe(tmpdir, PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"probe must build and link: {binPath}")
            return
        for mode, recvWant, rdataWant in [('write', '8:0x88,', 0), ('behindRead', '4:0x0,12:0x0,', 1012),
                                          ('errLate', '4:0x0,12:0x0,', 1012), ('errMid', '4:0x0,12:0x0,', 1012)]:
            try:
                run = subprocess.run([binPath, mode], capture_output=True, text=True, timeout=60,
                                     env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
            except subprocess.TimeoutExpired:
                check(False, f"{mode}: probe finishes within 60 s")
                continue
            output = run.stdout + run.stderr
            before = len(FAILURES)
            check(run.returncode == 0 and 'probe done' in output,
                  f"{mode}: probe runs to completion (status {run.returncode})")
            rec = re.search(r'^rec recv=(\S*) completed=(\d+) rdata=(\d+) bad=(\S*)$', output, re.M)
            check(rec is not None and rec.group(1) == recvWant,
                  f"{mode}: the model receives {recvWant} (got {rec.group(0) if rec else None})")
            check(rec is not None and rec.group(2) == '1' and int(rec.group(3)) == rdataWant,
                  f"{mode}: the manager sees its last transfer complete, with read data {rdataWant} "
                  f"(got {rec.group(0) if rec else None})")
            check(rec is not None and rec.group(4) == '',
                  f"{mode}: every edge out of reset that ends an IDLE's data phase has HREADYOUT high and HRESP "
                  f"low (got {rec.group(0) if rec else None})")
            bfm = [line for line in output.splitlines() if line.startswith('p.bfm:')]
            check(bfm == [], f"{mode}: the BFM logs nothing (got {bfm})")
            code = re.search(r'^errorCode (-?\d+) (.*)$', output, re.M)
            check(code is not None and code.group(1) == '-1',
                  f"{mode}: the exit status stays unset (got {code.group(0) if code else None})")
            if len(FAILURES) > before:
                print(output[-6000:])
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    test_ahb_short_reset()
    if FAILURES:
        print(f"  SOME TESTS FAILED ({len(FAILURES)})")
        sys.exit(1)
    print("  ALL TESTS PASSED!")
