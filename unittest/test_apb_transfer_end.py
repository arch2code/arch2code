#!/usr/bin/env python3
"""A requester can wait for its APB transfer to leave the pins.

apb_dst_bfm completes the model's call at the sample point of the access
phase and takes the transfer off the pins one step after the edge that takes
it. A requester that resets its completer as soon as a read returns changes
PRDATA before that edge, and the BFM reports "HDL changed read data or PSLVERR
after the sample point". waitTransferEnd() returns once the transfer has left
the pins, so a requester that waits for it first resets the completer after
the transfer.

The probe puts a model requester behind a dst BFM. The HDL completer answers a
read of address a with a + 1000 and no wait state, and its own reset, which the
requester drives, clears PRDATA, PSLVERR and PREADY at once. The BFM's rst_n stays released. Each
scenario reads address 5, resets the completer for 30 ns, then reads address 6:

- dstWait: waitTransferEnd() after the read, then the reset;
- dstNoWait (negative control): the reset at once after the read returns, with
  PREADY left as it is, so the BFM sees PRDATA change;
- dstNoWaitReady (negative control): as dstNoWait with PREADY reset too, so the
  BFM sees PREADY fall;
- dstThunk: as dstWait, through an apb_port_thunker in front of the BFM;
- dstWrite: a posted write of address 5, waitTransferEnd(), then the reset.

m2mRead and m2mWrite put a model completer on the channel, with no BFM: the
transfer ends at complete() (a read) or when the completer takes the posted
write, and waitTransferEnd() returns then.

Expected: dstWait, dstThunk and dstWrite log no BFM contract report, return
from waitTransferEnd() after the call and after the taking edge, before the
next edge, with psel low, and read 1006 after the reset; dstNoWait
logs the response-changed report and dstNoWaitReady the ready-lowered report;
the model-to-model scenarios end at the call's own time (read) and at the
completer's take (write).
"""

import os
import shutil
import subprocess
import sys
import tempfile

from test_watchdog_no_terminator import buildProbe
from test_push_ack_reset_probe import Checker, bfmLines, parseRecords

PROBE_SRC = """
#include "systemc.h"
#include "logging.h"
#include "q_assert.h"
#include "apb_bfm.h"
#include "apb_port_thunker.h"
#include <cstdint>
#include <cstdio>
#include <format>
#include <memory>
#include <string>

struct wordSt {
    std::uint32_t w = 0;
    static constexpr std::uint16_t _bitWidth = 32;
    static constexpr std::uint16_t _byteWidth = 4;
    typedef std::uint32_t _packedSt;
    static const char* getValueType() { return ""; }
    std::uint64_t getStructValue() const { return w; }
    std::uint64_t _getAddress() const { return w; }
    std::uint32_t _getData() const { return w; }
    void _setData( std::uint32_t v ) { w = v; }
    void pack( _packedSt& v ) const { v = w; }
    void unpack( const _packedSt& v ) { w = v; }
    sc_bv<32> sc_pack() const { sc_bv<32> p; p = w; return p; }
    void sc_unpack( sc_bv<32> p ) { w = (std::uint32_t)p.to_uint64(); }
    std::string prt( bool = false ) const { return std::format( "0x{:08x}", w ); }
    bool operator==( const wordSt& o ) const { return w == o.w; }
};

using hdlT = apb_hdl_if<sc_bv<32>, sc_bv<32>>;
using dstBfmT = apb_dst_bfm<wordSt, wordSt, sc_bv<32>, sc_bv<32>>;
using thunkT = apb_port_thunker<wordSt, wordSt, wordSt, wordSt>;

std::uint64_t nowPs() { return sc_time_stamp().value(); }

enum mode { WAIT, NOWAIT, NOWAIT_READY, THUNK, WRITE };

SC_MODULE( dstEnd )
{
    sc_in<bool> clk, rst_n;
    apb_channel<wordSt, wordSt> ch;
    sc_port<apb_out_if<wordSt, wordSt>> out;
    hdlT hdl;
    dstBfmT bfm;
    std::unique_ptr<thunkT> thunk;
    sc_signal<bool> cRst;
    mode m;
    std::uint64_t ret = 0, end = 0, sel = 9, got = 0, got2 = 0, taken = 0, ends = 0;

    SC_HAS_PROCESS( dstEnd );
    dstEnd( sc_module_name n, mode m_ ) : sc_module( n ), ch( "ch", "tb" ), out( "out" ), bfm( "bfm" ), m( m_ )
    {
        out( ch );
        if (m == THUNK) {
            thunk = std::make_unique<thunkT>( "thk", static_cast<apb_in_if<wordSt, wordSt>&>( ch ), bfm.if_p, "tb" );
        } else {
            bfm.if_p( ch );
        }
        bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        cRst.write( true );
        SC_THREAD( model ); SC_THREAD( completer );
    }
    void model()
    {
        wait( 45, SC_NS );
        wordSt addr, data;
        addr.w = 5;
        data.w = 77;
        out->request( m == WRITE, addr, data );
        ret = nowPs();
        got = data.w;
        if (m != NOWAIT && m != NOWAIT_READY) {
            out->waitTransferEnd();
        }
        end = nowPs();
        sel = hdl.psel.read();
        cRst = false;
        wait( 30, SC_NS );
        cRst = true;
        addr.w = 6;
        out->request( false, addr, data );
        got2 = data.w;
        out->waitTransferEnd();
        ends = out->transfersEnded();
    }
    // An HDL APB completer with no wait state. Its reset clears PRDATA and
    // PSLVERR at once and, except in NOWAIT, PREADY too.
    void completer()
    {
        hdl.pready = 0;
        while (true) {
            wait( clk.posedge_event() | cRst.negedge_event() );
            if (!cRst) {
                if (m != NOWAIT) { hdl.pready = 0; }
                hdl.prdata = sc_bv<32>( 0 );
                hdl.pslverr = 0;
                continue;
            }
            if (!clk.posedge()) { continue; }
            if (hdl.psel && hdl.penable && hdl.pready && taken == 0) { taken = nowPs(); }
            const bool setup = hdl.psel && !hdl.penable;
            hdl.pready = setup;
            if (setup) { sc_bv<32> d; d = hdl.paddr.read().to_uint64() + 1000; hdl.prdata = d; }
        }
    }
    void print() { std::printf( "rec %s ret=%llu end=%llu sel=%llu got=%llu got2=%llu taken=%llu ends=%llu\\n", name(),
                                (unsigned long long)ret, (unsigned long long)end, (unsigned long long)sel, (unsigned long long)got,
                                (unsigned long long)got2, (unsigned long long)taken, (unsigned long long)ends ); }
};

// A model requester and a model completer, no BFM. The completer takes the
// request, offered at 45 ns, at 65 ns.
SC_MODULE( m2m )
{
    apb_channel<wordSt, wordSt> ch;
    sc_port<apb_out_if<wordSt, wordSt>> out;
    sc_port<apb_in_if<wordSt, wordSt>> in;
    bool write;
    std::uint64_t ret = 0, end = 0, took = 0, got = 0;

    SC_HAS_PROCESS( m2m );
    m2m( sc_module_name n, bool write_ ) : sc_module( n ), ch( "ch", "tb" ), out( "out" ), in( "in" ), write( write_ )
    {
        out( ch ); in( ch );
        SC_THREAD( model ); SC_THREAD( completer );
    }
    void model()
    {
        wait( 45, SC_NS );
        wordSt addr, data;
        addr.w = 5;
        data.w = 77;
        out->request( write, addr, data );
        ret = nowPs();
        got = data.w;
        out->waitTransferEnd();
        end = nowPs();
    }
    void completer()
    {
        wait( 65, SC_NS );
        while (true) {
            bool isWrite;
            wordSt addr, data;
            in->reqReceive( isWrite, addr, data );
            took = nowPs();
            data.w = addr.w + 1000;
            in->complete( data );
        }
    }
    void print() { std::printf( "rec %s ret=%llu end=%llu took=%llu got=%llu\\n", name(), (unsigned long long)ret,
                                (unsigned long long)end, (unsigned long long)took, (unsigned long long)got ); }
};

SC_MODULE( probe )
{
    sc_clock clk;
    sc_signal<bool> rst;
    dstEnd dstWait, dstNoWait, dstNoWaitReady, dstThunk, dstWrite;
    m2m m2mRead, m2mWrite;

    SC_HAS_PROCESS( probe );
    probe( sc_module_name n )
      : sc_module( n ), clk( "clk", 10, SC_NS ), dstWait( "dstWait", WAIT ), dstNoWait( "dstNoWait", NOWAIT ), dstNoWaitReady( "dstNoWaitReady", NOWAIT_READY ),
        dstThunk( "dstThunk", THUNK ), dstWrite( "dstWrite", WRITE ), m2mRead( "m2mRead", false ), m2mWrite( "m2mWrite", true )
    {
        for (dstEnd *d : { &dstWait, &dstNoWait, &dstNoWaitReady, &dstThunk, &dstWrite }) { d->clk( clk ); d->rst_n( rst ); }
        SC_THREAD( run );
    }
    void run()
    {
        rst = 0;
        wait( 25, SC_NS );
        rst = 1;
        wait( 1, SC_US );
        dstWait.print(); dstNoWait.print(); dstNoWaitReady.print(); dstThunk.print(); dstWrite.print(); m2mRead.print(); m2mWrite.print();
        sc_stop();
    }
};

int sc_main( int, char *[] )
{
    logging::GetInstance().setDefaultVerbosity( VERBOSITY_MEDIUM );
    probe p( "p" );
    sc_start();
    std::printf( "probe done\\n" );
    return 0;
}
"""

PERIOD_PS = 10000
CHANGED = 'HDL changed read data or PSLVERR after the sample point'
LOWERED = 'HDL lowered ready after the sample point'


def main():
    check = Checker()
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix='a2c_apb_end_')
    try:
        binPath = buildProbe(tmpdir, PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"transfer-end probe must build and link: {binPath}")
        else:
            try:
                run = subprocess.run([binPath], capture_output=True, text=True, timeout=60,
                                     env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
                output = run.stdout + run.stderr
            except subprocess.TimeoutExpired:
                run, output = None, ''
                check(False, "transfer-end probe finishes within 60 s")
            if run is not None:
                check(run.returncode == 0 and 'probe done' in output,
                      f"transfer-end probe runs to completion (status {run.returncode})")
                recs = parseRecords(output)
                for sc in ('dstWait', 'dstThunk', 'dstWrite'):
                    r = recs.get(sc, {})
                    ret, end, taken = r.get('ret', [0])[0], r.get('end', [0])[0], r.get('taken', [0])[0]
                    check(bfmLines(output, sc) == [] and not any(sc in l and CHANGED in l for l in output.splitlines()),
                          f"{sc}: resetting the completer after waitTransferEnd() logs no BFM report "
                          f"(got {bfmLines(output, sc)})")
                    check(end > ret and taken < end <= taken + PERIOD_PS // 2,
                          f"{sc}: waitTransferEnd() returns after the call, after the taking edge and before the "
                          f"next one (ret={ret} taken={taken} end={end} ps)")
                    check(r.get('sel') == [0], f"{sc}: psel is low when waitTransferEnd() returns (got {r.get('sel')})")
                    check(r.get('got2') == [1006], f"{sc}: the read after the completer's reset gets 1006 (got {r.get('got2')})")
                    check(r.get('ends') == [2], f"{sc}: transfersEnded() counts both transfers (got {r.get('ends')})")
                for sc in ('dstWait', 'dstThunk'):
                    check(recs.get(sc, {}).get('got') == [1005], f"{sc}: the read gets 1005 (got {recs.get(sc, {}).get('got')})")
                r = recs.get('dstNoWait', {})
                lines = bfmLines(output, 'dstNoWait')
                check(any(CHANGED in l for l in lines),
                      f"dstNoWait (negative control): resetting the completer as soon as the read returns logs "
                      f"'{CHANGED}' (got {lines})")
                check(r.get('end') == r.get('ret'), f"dstNoWait: no wait (ret={r.get('ret')} end={r.get('end')})")
                lines = bfmLines(output, 'dstNoWaitReady')
                check(any(LOWERED in l for l in lines),
                      f"dstNoWaitReady (negative control): a reset that also drops PREADY as soon as the read "
                      f"returns logs '{LOWERED}' (got {lines})")
                r = recs.get('m2mRead', {})
                check(r.get('end') == r.get('ret') and r.get('got') == [1005],
                      f"m2mRead: a read between two models ends at complete(), when the call returns "
                      f"(ret={r.get('ret')} end={r.get('end')} got={r.get('got')})")
                r = recs.get('m2mWrite', {})
                check(r.get('end') == r.get('took') and r.get('ret', [1])[0] < r.get('end', [0])[0],
                      f"m2mWrite: a posted write ends when the completer takes it "
                      f"(ret={r.get('ret')} took={r.get('took')} end={r.get('end')})")
                if not all(check.passed):
                    print(output)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
    if check.failures:
        print(f"\n  SOME TESTS FAILED ({len(check.failures)})")
        sys.exit(1)
    print("\n  ALL TESTS PASSED!")
    sys.exit(0)


if __name__ == '__main__':
    main()
