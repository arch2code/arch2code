#!/usr/bin/env python3
"""The push_ack BFMs recover from a reset in the middle of a transfer (G9).

The BFM bench cannot reach this case: the co-simulation wrapper owns reset
and asserts it only at the start. The probe drives each BFM's hdl_if pins
from a SystemC thread that stands in for the RTL. Each stand-in honours
reset as RTL does: a sender drops push in reset and pushes the same request
again after it, and a receiver holds ack low in reset and counts no transfer
there. The receiver acks registered, one transfer per 2 clocks. The model
side has no reset (SIMULATOR_INTEGRATION.md section 10.1), so it keeps its
place in the sequence.

A second reset asserts while a transfer is outstanding:

- dstStalled: a model pusher behind a dst BFM, its request on the pins and
  the HDL receiver holding ack low across the reset;
- srcAway: an HDL sender behind a src BFM whose model receiver is away
  across the reset, so the BFM is inside the model's push() when reset
  asserts;
- srcPoll: the same with a receiver that polls isActive().

Each expects every request to reach the other side once and in order, no
transfer on an edge in reset, and no BFM contract report. In dstStalled the
BFM keeps push high in reset, which the probe checks.

BFM defect, pinned until it is fixed: in srcAway and srcPoll the src BFM
reports "HDL dropped or changed a request" at 100 ns, the first edge out of
the reset. Its held-request check skips the edges in reset, but at the first
edge after release the HDL has not raised the request again yet, as RTL
coming out of reset cannot, so the check reads the request it took before
the reset as dropped. The check only logs, and every request still moves
once. The probe expects exactly those two lines in each src scenario.

test_notify_ack_reset_probe.py runs the same probe on notify_ack.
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
#include <cstdint>
#include <cstdio>
#include <format>
#include <string>
#include <vector>

#ifdef NOTIFY
#include "notify_ack_bfm.h"
using chanT = notify_ack_channel<bool>;
using inT = notify_ack_in<bool>;
using outT = notify_ack_out<bool>;
using hdlT = notify_ack_hdl_if<bool>;
using srcBfmT = notify_ack_src_bfm<bool>;
using dstBfmT = notify_ack_dst_bfm<bool>;
// An event carries no data, so the k-th event stands for request k.
std::uint64_t take( inT &in, std::size_t k ) { in->waitNotify(); return k; }
void send( outT &out, int ) { out->notify(); }
sc_signal<bool> &reqOf( hdlT &h ) { return h.notify; }
void setData( hdlT &, int ) {}
std::uint64_t dataOf( hdlT &, std::size_t k ) { return k; }
#else
#include "push_ack_bfm.h"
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
    std::string prt( bool = false ) const { return std::format( "0x{:016x}", w ); }
    bool operator==( const wordSt& o ) const { return w == o.w; }
};
using chanT = push_ack_channel<wordSt>;
using inT = push_ack_in<wordSt>;
using outT = push_ack_out<wordSt>;
using hdlT = push_ack_hdl_if<sc_bv<64>>;
using srcBfmT = push_ack_src_bfm<wordSt, sc_bv<64>>;
using dstBfmT = push_ack_dst_bfm<wordSt, sc_bv<64>>;
std::uint64_t take( inT &in, std::size_t ) { wordSt v; in->pushReceive( v ); return v.w; }
void send( outT &out, int k ) { wordSt v; v.w = k; out->push( v ); }
sc_signal<bool> &reqOf( hdlT &h ) { return h.push; }
void setData( hdlT &h, int k ) { h.data = sc_bv<64>( k ); }
std::uint64_t dataOf( hdlT &h, std::size_t ) { return sc_bv<64>( h.data.read() ).to_uint64(); }
#endif

constexpr int BEATS = 8;

std::uint64_t nowNs() { return sc_time_stamp().value() / 1000; }

std::string join( const std::vector<std::uint64_t> &v )
{
    std::string s;
    for (auto x : v) { s += std::format( "{},", x ); }
    return s;
}

// A model sender behind a dst BFM. The HDL receiver acks registered: ack
// rises the clock after the request and drops for a clock after each
// transfer. It takes `stallAfter` requests, holds ack low from then until the
// first edge out of the second reset, and acks every request after. In reset
// ack is low and nothing transfers.
SC_MODULE( dstReset )
{
    sc_in<bool> clk, rst_n;
    chanT ch;
    outT out;
    hdlT hdl;
    dstBfmT bfm;
    int stallAfter;
    std::vector<std::uint64_t> times, vals, reqInReset;

    SC_HAS_PROCESS( dstReset );
    dstReset( sc_module_name n, int stallAfter_ )
      : sc_module( n ), ch( "ch", "tb" ), out( "out" ), bfm( "bfm" ), stallAfter( stallAfter_ )
    {
        out( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( model ); SC_THREAD( hdlThread );
    }
    void model()
    {
        for (int i = 0; i < BEATS; i++) { send( out, i ); }
    }
    void hdlThread()
    {
        bool released = false, resetSeen = false;
        hdl.ack = 0;
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) {
                if (!times.empty()) { resetSeen = true; reqInReset.push_back( reqOf( hdl ).read() ); }
                hdl.ack = 0;
                continue;
            }
            if (reqOf( hdl ) && hdl.ack) {
                times.push_back( nowNs() );
                vals.push_back( dataOf( hdl, vals.size() ) );
            }
            released = released || resetSeen;
            hdl.ack = reqOf( hdl ) && !hdl.ack.read() && (released || (int)vals.size() < stallAfter);
        }
    }
    void print() { std::printf( "rec %s times=%s recv=%s reqInReset=%s\\n", name(), join( times ).c_str(), join( vals ).c_str(), join( reqInReset ).c_str() ); }
};

// An HDL sender behind a src BFM. It holds each request until the edge that
// takes it and raises the next one at once, drops the request in reset and
// raises the same one again after it. The model receiver takes `awayAfter`
// requests, then is away until `backNs`. With poll it takes a request only
// while isActive() is true, and the probe samples isActive() in reset.
SC_MODULE( srcReset )
{
    sc_in<bool> clk, rst_n;
    chanT ch;
    inT in;
    hdlT hdl;
    srcBfmT bfm;
    bool poll;
    int awayAfter;
    std::uint64_t backNs;
    sc_event offered;
    std::vector<std::uint64_t> times, recv, activeInReset;

    SC_HAS_PROCESS( srcReset );
    srcReset( sc_module_name n, bool poll_, int awayAfter_, std::uint64_t backNs_ )
      : sc_module( n ), ch( "ch", "tb" ), in( "in" ), bfm( "bfm" ), poll( poll_ ), awayAfter( awayAfter_ ), backNs( backNs_ )
    {
        in( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        if (poll) { ch.setExternalEvent( &offered ); }
        SC_THREAD( model ); SC_THREAD( hdlThread ); SC_THREAD( activeMonitor );
    }
    void model()
    {
        while (true) {
            if ((int)recv.size() == awayAfter && nowNs() < backNs) { wait( sc_time( backNs, SC_NS ) - sc_time_stamp() ); }
            while (poll && !ch.isActive()) { wait( offered ); }
            recv.push_back( take( in, recv.size() ) );
            in->ack();
        }
    }
    void hdlThread()
    {
        int sent = 0;
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) { reqOf( hdl ) = 0; continue; }
            if (reqOf( hdl ) && hdl.ack) { times.push_back( nowNs() ); sent++; }
            reqOf( hdl ) = sent < BEATS;
            setData( hdl, sent );
        }
    }
    // isActive() at the falling edge after each rising edge in the second
    // reset, where the BFM and the HDL have both seen it.
    void activeMonitor()
    {
        while (true) {
            wait( clk.posedge_event() );
            const bool inReset = !rst_n && nowNs() > 30;
            wait( clk.negedge_event() );
            if (inReset) { activeInReset.push_back( ch.isActive() ); }
        }
    }
    void print() { std::printf( "rec %s times=%s recv=%s activeInReset=%s\\n", name(), join( times ).c_str(), join( recv ).c_str(), join( activeInReset ).c_str() ); }
};

SC_MODULE( probe )
{
    sc_clock clk;
    sc_signal<bool> rst;
    dstReset dstStalled;
    srcReset srcAway;
#ifndef NOTIFY
    srcReset srcPoll;
#endif

    SC_HAS_PROCESS( probe );
    probe( sc_module_name n )
      : sc_module( n ), clk( "clk", 10, SC_NS ),
        dstStalled( "dstStalled", 3 ), srcAway( "srcAway", false, 3, 120 )
#ifndef NOTIFY
        , srcPoll( "srcPoll", true, 3, 120 )
#endif
    {
        dstStalled.clk( clk ); dstStalled.rst_n( rst );
        srcAway.clk( clk ); srcAway.rst_n( rst );
#ifndef NOTIFY
        srcPoll.clk( clk ); srcPoll.rst_n( rst );
#endif
        SC_THREAD( run );
    }

    // The boot reset lasts to 25 ns. The second reset asserts from 75 to
    // 95 ns, over the 80 and 90 ns edges.
    void run()
    {
        rst = 0;
        wait( 25, SC_NS );
        rst = 1;
        wait( 50, SC_NS );
        rst = 0;
        wait( 20, SC_NS );
        rst = 1;
        wait( 1, SC_US );
        dstStalled.print(); srcAway.print();
#ifndef NOTIFY
        srcPoll.print();
#endif
        sc_stop();
    }
};

int sc_main( int, char *[] )
{
    // A BFM reads the default verbosity when it is built, as sc_main does in a real run.
    logging::GetInstance().setDefaultVerbosity( VERBOSITY_MEDIUM );
    probe p( "p" );
    sc_start();
    std::printf( "probe done\\n" );
    return 0;
}
"""

BEATS = 8
IN_ORDER = list(range(BEATS))
RESET_EDGES = (80, 90)
# The src BFM's report of the BFM defect in the docstring.
DROPPED = ["HDL dropped or changed a request between the edge the BFM took it and the edge it completed at 100 ns",
           "HDL dropped or changed a request between the edge the BFM took it and the edge it completed, "
           "1 clock edges in total"]


def parseRecords(output):
    def ints(s):
        return [int(v) for v in s.split(',') if v]
    return {m.group(1): {k: ints(v) for k, v in re.findall(r'(\w+)=([\d,]*)', m.group(2))}
            for m in re.finditer(r'^rec p\.(\w+) (.*)$', output, re.M)}


def bfmLines(output, scenario):
    return [line for line in output.splitlines() if line.startswith(f'p.{scenario}.bfm:')]


def runAckProbe(kind, src, scenarios, check):
    """Builds and runs `src`, then checks each scenario. `kind` names the
    request pin in messages."""
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix=f'a2c_{kind}_reset_')
    try:
        binPath = buildProbe(tmpdir, src)
        if not os.path.isfile(binPath):
            check(False, f"reset probe must build and link: {binPath}")
            return
        try:
            run = subprocess.run([binPath], capture_output=True, text=True, timeout=60,
                                 env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
        except subprocess.TimeoutExpired:
            check(False, "reset probe finishes within 60 s")
            return
        output = run.stdout + run.stderr
        check(run.returncode == 0 and 'probe done' in output, f"reset probe runs to completion (status {run.returncode})")
        records = parseRecords(output)

        for scenario in scenarios:
            rec = records.get(scenario, {})
            check(rec.get('recv') == IN_ORDER, f"{scenario} delivers all {BEATS} requests once and in order ({rec})")
            times = rec.get('times', [])
            check(len(times) == BEATS and not any(t in RESET_EDGES for t in times),
                  f"{scenario} transfers {BEATS} requests, none on an edge in reset (times={times})")
            want = [f"p.{scenario}.bfm:{line}" for line in DROPPED] if scenario.startswith('src') else []
            check(bfmLines(output, scenario) == want,
                  f"{scenario} logs {'only the pinned defect report' if want else 'no BFM contract report'} "
                  f"(got {bfmLines(output, scenario)})")

        # The model, its channels and its BFMs have no mid-run reset
        # (SIMULATOR_INTEGRATION.md section 10.1), so the dst BFM keeps the
        # outstanding request on the pins in reset. The receiver ignores it
        # there, and it transfers once after.
        rec = records.get('dstStalled', {})
        check(rec.get('reqInReset') == [1, 1],
              f"dstStalled: the dst BFM keeps {kind} high on both edges of a mid-run reset "
              f"({kind} on the edges in reset: {rec.get('reqInReset')})")

        # The src BFM is inside the model's call when reset asserts, so the
        # request stays offered to the model across the reset.
        if 'srcPoll' in scenarios:
            rec = records.get('srcPoll', {})
            check(rec.get('activeInReset') == [1, 1],
                  f"srcPoll: the request the src BFM took before the reset stays active in the channel "
                  f"(isActive() at the falling edges in reset: {rec.get('activeInReset')})")
        if not all(check.passed):
            print(output)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


class Checker:
    def __init__(self):
        self.passed = []
        self.failures = []

    def __call__(self, condition, message):
        print(f"  {'PASS' if condition else 'FAIL'}: {message}")
        self.passed.append(bool(condition))
        if not condition:
            self.failures.append(message)


def main(kind, src, scenarios):
    check = Checker()
    runAckProbe(kind, src, scenarios, check)
    if check.failures:
        print(f"\n  SOME TESTS FAILED ({len(check.failures)})")
        sys.exit(1)
    print("\n  ALL TESTS PASSED!")
    sys.exit(0)


if __name__ == '__main__':
    main('push', PROBE_SRC, ['dstStalled', 'srcAway', 'srcPoll'])
