#!/usr/bin/env python3
"""The apb src BFM drives PREADY in the clock the model completes a transfer.

The probe drives the src BFM's hdl_if pins from a SystemC thread that stands
in for an RTL APB requester making back-to-back reads. The model completer
takes each read at the edge that samples its setup phase and completes it
after a delay within the access clock:

- answerHigh: 3 ns after that edge, while the clock is still high, as a model
  relay whose own send returned at a dst BFM's sample point. The BFM must
  drive PREADY at once, so the HDL completes the read at the next edge.
- answerLow: 7 ns after it, in the low phase. The BFM drives PREADY one step
  after the next edge, so the HDL completes the read an edge later.

Each expects the HDL to get every read's answer, each read to complete that
many clocks after the model took it, and no BFM contract report.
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
#include <cstdint>
#include <cstdio>
#include <format>
#include <string>
#include <vector>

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
using srcBfmT = apb_src_bfm<wordSt, wordSt, sc_bv<32>, sc_bv<32>>;

constexpr int BEATS = 6;

std::uint64_t nowNs() { return sc_time_stamp().value() / 1000; }

std::string join( const std::vector<std::uint64_t> &v )
{
    std::string s;
    for (auto x : v) { s += std::format( "{},", x ); }
    return s;
}

SC_MODULE( srcAnswer )
{
    sc_in<bool> clk, rst_n;
    apb_channel<wordSt, wordSt> ch;
    sc_port<apb_in_if<wordSt, wordSt>> in;
    hdlT hdl;
    srcBfmT bfm;
    std::uint64_t delayNs;
    std::vector<std::uint64_t> taken, times, rdatas;

    SC_HAS_PROCESS( srcAnswer );
    srcAnswer( sc_module_name n, std::uint64_t delayNs_ )
      : sc_module( n ), ch( "ch", "tb" ), in( "in" ), bfm( "bfm" ), delayNs( delayNs_ )
    {
        in( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( model ); SC_THREAD( hdlThread );
    }
    void model()
    {
        while (true) {
            bool isWrite;
            wordSt addr, data;
            in->reqReceive( isWrite, addr, data );
            taken.push_back( nowNs() );
            wait( sc_time( delayNs, SC_NS ) );
            data.w = addr.w + 1000;
            in->complete( data );
        }
    }
    void hdlThread()
    {
        int sent = 0;
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) { continue; }
            const bool access = hdl.psel && hdl.penable;
            if (hdl.psel && !hdl.penable) { hdl.penable = 1; continue; }
            if (access && !hdl.pready) { continue; }
            if (access) {
                times.push_back( nowNs() );
                rdatas.push_back( hdl.prdata.read().to_uint64() );
                sent++;
            }
            hdl.psel = sent < BEATS; hdl.penable = 0; hdl.pwrite = 0;
            sc_bv<32> a;
            a = sent;
            hdl.paddr = a;
        }
    }
    void print() { std::printf( "rec %s taken=%s times=%s rdata=%s\\n", name(), join( taken ).c_str(), join( times ).c_str(), join( rdatas ).c_str() ); }
};

SC_MODULE( probe )
{
    sc_clock clk;
    sc_signal<bool> rst;
    srcAnswer answerHigh, answerLow;

    SC_HAS_PROCESS( probe );
    probe( sc_module_name n )
      : sc_module( n ), clk( "clk", 10, SC_NS ), answerHigh( "answerHigh", 3 ), answerLow( "answerLow", 7 )
    {
        for (srcAnswer *s : { &answerHigh, &answerLow }) { s->clk( clk ); s->rst_n( rst ); }
        SC_THREAD( run );
    }
    void run()
    {
        rst = 0;
        wait( 25, SC_NS );
        rst = 1;
        wait( 1, SC_US );
        answerHigh.print(); answerLow.print();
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

BEATS = 6
# Clocks from the edge the model takes a read to the edge the HDL completes it.
CLOCKS = {'answerHigh': 1, 'answerLow': 2}


def main():
    check = Checker()
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix='a2c_apb_answer_')
    try:
        binPath = buildProbe(tmpdir, PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"probe must build and link: {binPath}")
        else:
            try:
                run = subprocess.run([binPath], capture_output=True, text=True, timeout=60,
                                     env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
                output = run.stdout + run.stderr
            except subprocess.TimeoutExpired:
                run, output = None, ''
                check(False, "probe finishes within 60 s")
            if run is not None:
                check(run.returncode == 0 and 'probe done' in output,
                      f"probe runs to completion (status {run.returncode})")
                records = parseRecords(output)
                for scenario, clocks in CLOCKS.items():
                    rec = records.get(scenario, {})
                    want = [i + 1000 for i in range(BEATS)]
                    check(rec.get('rdata') == want, f"{scenario}: the HDL gets rdata {want} (got {rec.get('rdata')})")
                    taken, times = rec.get('taken', []), rec.get('times', [])
                    gaps = [t - k for k, t in zip(taken, times)]
                    check(len(times) == BEATS and gaps == [10 * clocks] * BEATS,
                          f"{scenario}: each read completes {clocks} clock(s) after the model took it "
                          f"(taken={taken} times={times})")
                    check(bfmLines(output, scenario) == [],
                          f"{scenario}: logs no BFM contract report (got {bfmLines(output, scenario)})")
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
