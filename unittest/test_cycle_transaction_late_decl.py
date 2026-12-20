#!/usr/bin/env python3
"""setCycleTransaction() is a declaration made before the run starts.

The call can create or drop a channel's multicycle buffer, which a thread
blocked on the channel may be using, so each channel that has one (rdy_vld,
axi_read, axi_write, axi4_stream) takes the call only during elaboration: from
a constructor, before_end_of_elaboration() or end_of_elaboration(). A call from
start_of_simulation(), from a thread at time 0, before or after a delta, or at
5 ns stops the run with exactly one Q_ASSERT that names the channel, the side,
the time, and end_of_elaboration() as the place to declare. From a thread the
assert stops the run 10 ns later (q_assert.cpp), before the probe's 20 ns
limit; from start_of_simulation(), before the run, Q_ASSERT aborts the
process, as every assert outside the run does.
"""

import os
import subprocess
import sys
import tempfile

from test_watchdog_no_terminator import buildProbe

PROBE_SRC = r"""
#include "systemc.h"
#include "rdy_vld_channel.h"
#include "axi_read_channel.h"
#include "axi_write_channel.h"
#include "axi4_stream_channel.h"
#include <cstdint>
#include <cstdio>
#include <format>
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

// One multicycle channel of the kind argv[1] names, declared in the phase argv[2] names.
template <class CH>
struct harness : sc_module
{
    CH ch;
    std::string phase;
    SC_HAS_PROCESS( harness );
    template <class... ARGS>
    harness( sc_module_name n, std::string phase_, ARGS... args ) : sc_module( n ), ch( "ch", args... ), phase( phase_ )
    {
        if (phase == "ctor") declare();
        SC_THREAD( run );
    }
    void declare()
    {
        std::printf( "DECLARE %s at %s\n", phase.c_str(), sc_time_stamp().to_string().c_str() );
        ch.setCycleTransaction( PORTTYPE_IN );
    }
    void before_end_of_elaboration() override { if (phase == "beoe") declare(); }
    void end_of_elaboration() override { if (phase == "eoe") declare(); }
    void start_of_simulation() override { if (phase == "sos") declare(); }
    void run()
    {
        if (phase == "t0") declare();
        if (phase == "t0d") { wait( SC_ZERO_TIME ); declare(); }
        if (phase == "t5") { wait( 5, SC_NS ); declare(); }
    }
};

template <class CH, class... ARGS>
int runCase( const std::string& phase, ARGS... args )
{
    harness<CH> h( "h", phase, args... );
    sc_start( 20, SC_NS );
    std::printf( "RUN_END at %s\n", sc_time_stamp().to_string().c_str() );
    return 0;
}

int sc_main( int argc, char* argv[] )
{
    const std::string kind = argc > 1 ? argv[1] : "rv";
    const std::string phase = argc > 2 ? argv[2] : "eoe";
    const std::string tb = "tb", list = "api_list_size", none = "";
    if (kind == "rv") return runCase<rdy_vld_channel<wordSt>>( phase, tb, BACKPRESSURE_ALLOWED, list, 4, none );
    if (kind == "ar") return runCase<axi_read_channel<wordSt, wordSt>>( phase, tb, list, 4, none );
    if (kind == "aw") return runCase<axi_write_channel<wordSt, wordSt, wordSt>>( phase, tb, list, 4, none );
    return runCase<axi4_stream_channel<wordSt, wordSt, wordSt>>( phase, tb, BACKPRESSURE_ALLOWED, list, 4, none );
}
"""

KINDS = ('rv', 'ar', 'aw', 'as')
EARLY = ('ctor', 'beoe', 'eoe')
# phase -> (the time the message names, the exit status (SIGABRT before the run), where the run ends)
LATE = {'sos': ('at 0 s', -6, None), 't0': ('at 0 s', 0, 'RUN_END at 10 ns'),
        't0d': ('at 0 s', 0, 'RUN_END at 10 ns'), 't5': ('at 5 ns', 0, 'RUN_END at 15 ns')}
ASSERT = '[Q_ASSERT][h.ch]'

FAILURES = []


def check(condition, message, detail=''):
    print(f"  {'PASS' if condition else 'FAIL'}: {message}")
    if not condition:
        if detail:
            print(detail)
        FAILURES.append(message)


def test_cycle_transaction_late_declaration():
    with tempfile.TemporaryDirectory(prefix='a2c_cycle_decl_') as tmpdir:
        binPath = buildProbe(tmpdir, PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"probe must build and link: {binPath}")
            return
        env = dict(os.environ, LD_LIBRARY_PATH=os.environ.get('SYSTEMC_LIBDIR', ''))
        for kind in KINDS:
            for phase in EARLY + tuple(LATE):
                run = subprocess.run([binPath, kind, phase], capture_output=True, text=True, timeout=60,
                                     cwd=tmpdir, env=env)
                out = run.stdout + run.stderr
                asserts = out.count('[Q_ASSERT]')
                declared = f'DECLARE {phase}' in out
                if phase in EARLY:
                    check(declared and asserts == 0 and run.returncode == 0 and 'RUN_END at 20 ns' in out,
                          f"{kind}: a declaration from {phase} is taken", out[-2000:])
                else:
                    line = next((l for l in out.splitlines() if l.startswith(ASSERT)), '')
                    when, status, end = LATE[phase]
                    check(declared and asserts == 1 and run.returncode == status and
                          (end is None and 'RUN_END' not in out or end is not None and end in out) and
                          'setCycleTransaction(PORTTYPE_IN) called after elaboration' in line and
                          when in line and 'in end_of_elaboration()' in line,
                          f"{kind}: a declaration from {phase} stops the run with one assert naming the channel",
                          f"rc={run.returncode} asserts={asserts}\n{out[-2000:]}")


if __name__ == '__main__':
    test_cycle_transaction_late_declaration()
    if FAILURES:
        print(f"\n  SOME TESTS FAILED ({len(FAILURES)})")
        sys.exit(1)
    print("\n  ALL TESTS PASSED!")
    sys.exit(0)
